# -*- coding: utf-8 -*-
"""PortOne V2 REST 연동(결제 단건 조회·취소·웹훅 서명 검증) + 로컬 모의 PG."""
import base64
import hashlib
import hmac
import json
import time
import urllib.error
import urllib.parse
import urllib.request

from . import config, db

API_BASE = config.env("PORTONE_API_BASE", "https://api.portone.io").rstrip("/")


class PortOneError(Exception):
    def __init__(self, code: str, message: str, http_status: int = 502):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


# ---------------------------------------------------------------------------
# 모의 PG (PORTONE_MODE=mock) — PortOne V2 결제 단건 조회 응답과 같은 모양으로 맞춘다.
# ---------------------------------------------------------------------------
MOCK_METHODS = {
    "card": {"type": "PaymentMethodCard", "card": {"approvalNumber": "MOCK-APPROVAL"}},
    "kakaopay": {"type": "PaymentMethodEasyPay", "provider": "KAKAOPAY"},
    "tosspay": {"type": "PaymentMethodEasyPay", "provider": "TOSSPAY"},
    "naverpay": {"type": "PaymentMethodEasyPay", "provider": "NAVERPAY"},
    "mobile": {"type": "PaymentMethodMobile"},
    "virtual_account": {"type": "PaymentMethodVirtualAccount"},
    "transfer": {"type": "PaymentMethodTransfer"},
}


def mock_create_payment(payment_id: str, outcome: str, amount: int, method: str = "card",
                        currency: str = "KRW", easy_pay_provider: str = None) -> dict:
    """모의 PG 결제 결과 저장. outcome: paid | failed | cancelled | ready."""
    m = dict(MOCK_METHODS.get(method, MOCK_METHODS["card"]))
    if easy_pay_provider and m.get("type") == "PaymentMethodEasyPay":
        m["provider"] = easy_pay_provider
    status = {"paid": "PAID", "failed": "FAILED", "cancelled": "CANCELLED", "ready": "READY"}.get(outcome, "FAILED")
    now = db.now_iso()
    payload = {
        "id": payment_id,
        "status": status,
        "currency": currency,
        "amount": {"total": int(amount), "paid": int(amount) if status == "PAID" else 0, "cancelled": 0},
        "method": m,
        "channel": {"type": "TEST", "pgProvider": "MOCK"},
        "orderName": "mock-order",
        "mock": True,
        "requestedAt": now,
        "statusChangedAt": now,
    }
    if status == "PAID":
        payload["paidAt"] = now
    if status == "FAILED":
        payload["failure"] = {"reason": "MOCK_PAYMENT_FAILED", "message": "모의 결제 실패"}
    db.save_mock_payment(payment_id, payload)
    return payload


def mock_cancel_payment(payment_id: str, reason: str):
    p = db.get_mock_payment(payment_id)
    if not p:
        raise PortOneError("PAYMENT_NOT_FOUND", "모의 결제 내역을 찾을 수 없습니다.", 404)
    p["status"] = "CANCELLED"
    p["amount"] = dict(p.get("amount") or {})
    p["amount"]["cancelled"] = p["amount"].get("total", 0)
    p["cancellations"] = [{"id": "mock-cancel-" + payment_id[-8:], "reason": reason, "totalAmount": p["amount"].get("total", 0)}]
    p["statusChangedAt"] = db.now_iso()
    db.save_mock_payment(payment_id, p)
    return p


# ---------------------------------------------------------------------------
# 결제 단건 조회 / 취소
# ---------------------------------------------------------------------------
def _api_request(method: str, path: str, body=None):
    secret = config.env("PORTONE_API_SECRET")
    if not secret:
        raise PortOneError("PORTONE_API_SECRET_MISSING", "PORTONE_API_SECRET 환경변수가 없습니다.", 500)
    url = API_BASE + path
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {
        "Authorization": f"PortOne {secret}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read().decode("utf-8") or "{}"
            return json.loads(raw)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(raw)
        except Exception:
            j = {}
        raise PortOneError(
            str(j.get("code") or f"PORTONE_HTTP_{e.code}"),
            str(j.get("message") or raw[:200] or f"PortOne API 오류 {e.code}"),
            e.code if e.code in (400, 401, 403, 404, 409) else 502,
        )
    except Exception as e:
        raise PortOneError("PORTONE_API_ERROR", f"PortOne API 호출 실패: {e}", 502)


def fetch_payment(payment_id: str) -> dict:
    if config.portone_mode() == "mock":
        p = db.get_mock_payment(payment_id)
        if not p:
            raise PortOneError("PAYMENT_NOT_FOUND", "결제 내역을 찾을 수 없습니다(아직 결제 요청 전).", 404)
        return p
    return _api_request("GET", "/payments/" + urllib.parse.quote(payment_id, safe=""))


def cancel_payment(payment_id: str, reason: str) -> dict:
    if config.portone_mode() == "mock":
        return mock_cancel_payment(payment_id, reason)
    return _api_request("POST", "/payments/" + urllib.parse.quote(payment_id, safe="") + "/cancel", {"reason": reason})


# ---------------------------------------------------------------------------
# 검증: 주문(서버 저장 금액)과 PortOne 결제 조회 결과 대조
# ---------------------------------------------------------------------------
def _method_parts(payment: dict):
    m = payment.get("method") or {}
    mtype = (m.get("type") or "").strip()
    provider = m.get("provider") or ((m.get("easyPay") or {}).get("easyPayProvider")) or ""
    if not mtype:
        # 일부 구버전/간략 응답 호환
        if m.get("card"):
            mtype = "PaymentMethodCard"
        elif provider:
            mtype = "PaymentMethodEasyPay"
    return mtype, str(provider).strip().upper()


def normalize_paid_method(payment: dict):
    """허용 3수단 중 어느 것으로 결제됐는지 반환. 허용 외 수단이면 None."""
    mtype, provider = _method_parts(payment)
    if mtype == "PaymentMethodCard" or mtype == "CARD":
        return "card"
    if mtype == "PaymentMethodEasyPay" and provider == "KAKAOPAY":
        return "kakaopay"
    if mtype == "PaymentMethodEasyPay" and provider == "TOSSPAY":
        return "tosspay"
    return None


def verify_payment_for_order(order: dict, payment: dict):
    """(ok, code, message, paid_method) 반환.

    서버가 저장한 주문 금액·통화·paymentId와 PG 조회 결과를 모두 대조한다.
    """
    if not payment:
        return False, "PAYMENT_NOT_FOUND", "결제 내역을 찾을 수 없습니다.", None
    if str(payment.get("id")) != order["payment_id"]:
        return False, "PAYMENT_ID_MISMATCH", "결제 ID가 주문과 일치하지 않습니다.", None

    status = str(payment.get("status") or "").upper()
    if status == "FAILED":
        return False, "PAYMENT_FAILED", "결제가 실패했습니다.", None
    if status in ("CANCELLED", "PARTIAL_CANCELLED"):
        return False, "PAYMENT_CANCELLED", "취소된 결제입니다.", None
    if status != "PAID":
        return False, "PAYMENT_NOT_COMPLETED", f"결제 상태가 완료(PAID)가 아닙니다: {status or 'UNKNOWN'}", None

    amount = payment.get("amount") or {}
    total = amount.get("total")
    if not isinstance(total, (int, float)) or int(total) != int(order["amount"]):
        return False, "AMOUNT_MISMATCH", f"결제 금액 불일치(주문 {order['amount']}원, 결제 {total}원).", None
    paid = amount.get("paid")
    if paid is not None and int(paid) != int(order["amount"]):
        return False, "AMOUNT_MISMATCH", f"실 결제 금액 불일치(주문 {order['amount']}원, 결제 {paid}원).", None

    if str(payment.get("currency") or "").upper() != order["currency"]:
        return False, "CURRENCY_MISMATCH", "결제 통화가 주문과 다릅니다.", None

    paid_method = normalize_paid_method(payment)
    if paid_method is None:
        mtype, provider = _method_parts(payment)
        return False, "METHOD_NOT_ALLOWED", f"허용되지 않은 결제수단입니다({mtype or '?'} {provider or ''}).".strip(), None

    mode = config.portone_mode()
    if mode == "live":
        ch = payment.get("channel") or {}
        ctype = str(ch.get("type") or "").upper()
        if ctype and ctype != "LIVE":
            return False, "TEST_CHANNEL_IN_LIVE", "라이브 모드에서 테스트 채널 결제가 감지되었습니다.", None

    return True, None, None, paid_method


# ---------------------------------------------------------------------------
# 웹훅 Standard Webhooks 서명 검증
# ---------------------------------------------------------------------------
def verify_webhook_signature(secret: str, payload: str, headers: dict, tolerance_sec: int = 300) -> bool:
    """PortOne V2 웹훅(Standard Webhooks) 서명 검증.

    signed_content = "{webhook-id}.{webhook-timestamp}.{raw body}"
    secret = base64 decode(whsec_ 제거값), HMAC-SHA256 → base64 → "v1,<sig>" 비교
    """
    if not secret:
        return False
    def h(name):
        for k, v in headers.items():
            if k.lower() == name:
                return v
        return ""
    wid = h("webhook-id")
    ts = h("webhook-timestamp")
    sig_header = h("webhook-signature")
    if not wid or not ts or not sig_header:
        return False
    try:
        if tolerance_sec and abs(time.time() - int(ts)) > tolerance_sec:
            return False
    except ValueError:
        return False
    s = secret.strip()
    if s.startswith("whsec_"):
        s = s[len("whsec_"):]
    # 일부 콘솔은 평문/URL-safe base64를 섞어 보여 줄 수 있어 패딩을 맞춘다.
    try:
        pad = "=" * (-len(s) % 4)
        key = base64.b64decode(s + pad)
    except Exception:
        key = s.encode("utf-8")
    signed = f"{wid}.{ts}.{payload}".encode("utf-8")
    expected = base64.b64encode(hmac.new(key, signed, hashlib.sha256).digest()).decode("ascii")
    for part in sig_header.replace(",", " ").split():
        part = part.strip()
        if part.startswith("v1,"):
            part = part[3:]
        elif part.startswith("v1a,"):
            continue
        if hmac.compare_digest(part, expected):
            return True
    return False
