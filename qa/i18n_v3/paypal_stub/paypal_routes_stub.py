# -*- coding: utf-8 -*-
"""PayPal REST API v2 연동 스텁 — checkout-server 에 나중에 붙일 코드 (2026-12-27).

━━ 상태 ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
· **스텁(stub)입니다. 라이브 checkout-server · DB · .env 는 건드리지 않았습니다.**
· 실제 PayPal 계정(Client ID/Secret·Webhook ID)이 열리면 이 파일을
  `checkout/paypal.py` 로 옮기고 `checkout/app.py` 에서 `register_paypal_routes(app)` 로 등록.
· 흐름:  (홈) 풀이 번호 발급 `POST /api/drafts` (기존 그대로)
        → ① `POST /api/paypal/orders`      (Orders v2 create)
        → ② PayPal 승인 (JS SDK 버튼)
        → ③ `POST /api/paypal/capture`     (Orders v2 capture)  → orders 행(paid) 생성 → 워커 enqueue
        → ④ `POST /api/paypal/webhook`     (서명 검증 → 상태 동기화·환불·분쟁)
· 책 생성은 PAYMENT.CAPTURE.COMPLETED + 금액 일치일 때만. PENDING 대기(클로드 검수 2026-12-27 반영).
· 금액은 **서버의 PAYPAL_PRICES 만** 신뢰한다(클라이언트 금액 무시) — config.py 원칙 그대로.
· ⛔ APM 금지: Apple Pay·Google Pay·Pay Later·Venmo 등은 쓰지 않는다
  (PayPal APM 약관의 "Psychic or fortune-teller services" 금지 조항 회피 — 표준 PayPal 결제 +
   비회원 카드 결제만). 프론트 SDK 단에서 `disable-funding=paylater,applepay,googlepay,...`
  (PAYPAL_BUTTON_INTEGRATION_SPEC.md).
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
from __future__ import annotations

import base64
import json
import os
import secrets
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))

# ──────────────────────────────────────────────────────────────────────────
# 1. 설정 (환경변수 — paypal_config_example.env)
# ──────────────────────────────────────────────────────────────────────────

def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def mode() -> str:
    return _env("PAYPAL_MODE", "sandbox").lower()


def api_base() -> str:
    if _env("PAYPAL_API_BASE"):
        return _env("PAYPAL_API_BASE").rstrip("/")
    return "https://api-m.paypal.com" if mode() == "live" else "https://api-m.sandbox.paypal.com"


def enabled() -> bool:
    return _env("PAYPAL_ENABLED", "0") in ("1", "true", "yes")


def currencies() -> list[str]:
    return [c.strip().upper() for c in _env("PAYPAL_CURRENCIES", "JPY,USD").split(",") if c.strip()]


# ──────────────────────────────────────────────────────────────────────────
# 2. 가격 매핑 — KO 상품 ID(config.PRODUCTS) × 통화 → **최소단위 정수**
#    JPY: 엔(소수 없음)  ·  USD: 센트(299 = $2.99)
#    기본값은 코드에 안전하게 박아 두고, env 로 덮어쓸 수 있다.
# ──────────────────────────────────────────────────────────────────────────
DEFAULT_PRICES: dict[str, dict[str, int]] = {
    # 형준님 확정 해외 전용 가격표 (2026-12-27) — KO 원화(990/2,990/9,900/19,800원)는 그대로
    "newyear_990":  {"JPY": 680,  "USD": 499},    # 2,990원 → ¥680 / $4.99
    "topic_990":    {"JPY": 300,  "USD": 199},    # 990원 → ¥300 / $1.99 (맛보기)
    "topic_9900":   {"JPY": 1800, "USD": 1299},   # 9,900원 → ¥1,800 / $12.99
    "topic_19800":  {"JPY": 3480, "USD": 2499},   # 19,800원 → ¥3,480 / $24.99
}
PRODUCT_NAMES = {
    "newyear_990": {"ja": "2027年 新年の運勢", "en": "2027 New Year reading"},
    "topic_990":   {"ja": "核心の一枚", "en": "Core one-page reading"},
    "topic_9900":  {"ja": "詳しく見る（一テーマ・PDF）", "en": "Detailed reading (one theme · PDF)"},
    "topic_19800": {"ja": "ひとテーマを深く（3つの悩み・PDF）", "en": "In-depth reading (3 questions · PDF)"},
}


def price_for(product_id: str, currency: str) -> int | None:
    """가격표 조회 (최소단위 정수). env 우선: PAYPAL_PRICE_<product_id>_<CUR>."""
    cur = (currency or "").upper()
    raw = _env(f"PAYPAL_PRICE_{product_id}_{cur}")
    if raw:
        try:
            return int(raw)
        except ValueError:
            return None
    return DEFAULT_PRICES.get(product_id, {}).get(cur)


def amount_value(minor: int, currency: str) -> str:
    """PayPal Orders v2 의 amount.value 문자열. JPY/KRW=소수 없음, 그 밖=2자리."""
    cur = currency.upper()
    if cur in ("JPY", "KRW", "TWD"):
        return str(int(minor))
    return f"{minor // 100}.{minor % 100:02d}"


# ──────────────────────────────────────────────────────────────────────────
# 3. PayPal REST 호출 (stdlib urllib only)
# ──────────────────────────────────────────────────────────────────────────

class PayPalError(RuntimeError):
    def __init__(self, code: str, message: str = "", status: int = 502, detail=None):
        super().__init__(message or code)
        self.code = code
        self.status = status
        self.detail = detail


def _creds() -> tuple[str, str]:
    cid, sec = _env("PAYPAL_CLIENT_ID"), _env("PAYPAL_CLIENT_SECRET")
    if not cid or not sec:
        raise PayPalError("PAYPAL_NOT_CONFIGURED", "PayPal Client ID/Secret 이 없습니다.", 503)
    return cid, sec


def _http(method: str, url: str, headers: dict | None = None, body: bytes | None = None, timeout: int = 25):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace")
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(raw)
        except Exception:
            j = {"raw": raw[:400]}
        return e.code, j


_token_cache = {"token": "", "exp": 0.0}


def get_access_token() -> str:
    """POST /v1/oauth2/token (client_credentials) — 캐시 ~8분."""
    if _token_cache["token"] and time.time() < _token_cache["exp"]:
        return _token_cache["token"]
    cid, sec = _creds()
    basic = base64.b64encode(f"{cid}:{sec}".encode()).decode()
    st, j = _http("POST", f"{api_base()}/v1/oauth2/token",
                  headers={"Authorization": "Basic " + basic,
                           "Content-Type": "application/x-www-form-urlencoded"},
                  body=b"grant_type=client_credentials")
    if st != 200 or "access_token" not in j:
        raise PayPalError("PAYPAL_AUTH_FAILED", "토큰 발급 실패", 502, j)
    _token_cache["token"] = j["access_token"]
    _token_cache["exp"] = time.time() + max(60, int(j.get("expires_in", 32400)) - 120)
    return j["access_token"]


def _api(method: str, path: str, payload: dict | None = None, extra_headers: dict | None = None,
         request_id: str | None = None):
    tok = get_access_token()
    headers = {"Authorization": "Bearer " + tok, "Content-Type": "application/json",
               # 클로드 검수 5: 호출마다 새 난수 대신 결정적(idempotent) PayPal-Request-Id 를 받는다.
               # (호출부 create_order/capture_order 가 draft_code+sku / paypal_order_id 로 만든 값)
               "PayPal-Request-Id": (request_id or secrets.token_hex(16))[:108]}
    if extra_headers:
        headers.update(extra_headers)
    body = json.dumps(payload).encode() if payload is not None else None
    return _http(method, f"{api_base()}{path}", headers=headers, body=body)


def create_request_id(draft_code: str, product_id: str) -> str:
    """클로드 검수 5 — 주문 생성 멱등키: 풀이 번호(8자리) + 상품 ID로 정해진 값."""
    return f"create-{draft_code}-{product_id}"[:108]


def capture_request_id(paypal_order_id: str) -> str:
    """클로드 검수 5 — 캡처 멱등키: PayPal 주문 ID로 정해진 값 (두 번 눌러도 한 번만 받는다)."""
    return f"capture-{paypal_order_id}"[:108]


# ──────────────────────────────────────────────────────────────────────────
# 4. Orders v2 — create → capture
# ──────────────────────────────────────────────────────────────────────────

def create_order(*, draft_code: str, product_id: str, currency: str, lang: str = "ja") -> dict:
    """① POST /v2/checkout/orders — 풀이 번호(draft_code)에 묶인 결제 주문 생성.

    반환: {"paypal_order_id": ..., "approve_url": ..., "currency": ..., "amount_minor": ...}
    """
    cur = (currency or "").upper()
    if cur not in currencies():
        raise PayPalError("PAYPAL_CURRENCY_NOT_ALLOWED", f"{cur} 통화는 꺼져 있습니다.", 400)
    minor = price_for(product_id, cur)
    if minor is None:
        raise PayPalError("PAYPAL_PRODUCT_NOT_PRICED", f"{product_id}/{cur} 가격이 없습니다.", 400)
    if not draft_code or len(draft_code) != 8:
        raise PayPalError("PAYPAL_BAD_DRAFT_CODE", "풀이 번호가 필요합니다.", 400)

    name = (PRODUCT_NAMES.get(product_id) or {}).get(lang) or (PRODUCT_NAMES.get(product_id) or {}).get("ja") or product_id
    invoice_id = f"{draft_code}-{datetime.now(KST).strftime('%Y%m%d')}"[:127]
    payload = {
        "intent": "CAPTURE",
        "purchase_units": [{
            "reference_id": product_id,
            "custom_id": draft_code,                     # capture/webhook 에서 되돌아옴
            "invoice_id": invoice_id,
            "description": name[:127],
            "amount": {"currency_code": cur, "value": amount_value(minor, cur)},
        }],
        "application_context": {
            "brand_name": "Paljagyeol",
            "landing_page": "NO_PREFERENCE",
            "user_action": "PAY_NOW",
            "return_url": _env("PAYPAL_RETURN_URL", "https://paljagyeol.com/done.html?paypal=1"),
            "cancel_url": _env("PAYPAL_CANCEL_URL", "https://paljagyeol.com/?paypal=cancel"),
        },
    }
    st, j = _api("POST", "/v2/checkout/orders", payload, request_id=create_request_id(draft_code, product_id))
    if st not in (200, 201):
        raise PayPalError("PAYPAL_CREATE_FAILED", f"주문 생성 실패 ({st})", 502, j)
    approve = next((l.get("href") for l in j.get("links", []) if l.get("rel") == "approve"), None)
    return {"paypal_order_id": j["id"], "approve_url": approve,
            "currency": cur, "amount_minor": minor, "status": j.get("status")}


def capture_order(paypal_order_id: str) -> dict:
    """③ POST /v2/checkout/orders/{id}/capture — 승인된 주문을 실제로 받는다.

    반환: {"status": "COMPLETED"|..., "capture_id": ..., "custom_id": ..., "amount_minor": ...,
           "currency": ..., "payer_email": ...}
    """
    st, j = _api("POST", f"/v2/checkout/orders/{paypal_order_id}/capture", {},
                 request_id=capture_request_id(paypal_order_id))
    if st not in (200, 201):
        raise PayPalError("PAYPAL_CAPTURE_FAILED", f"캡처 실패 ({st})", 502, j)
    unit = (j.get("purchase_units") or [{}])[0]
    cap = ((unit.get("payments") or {}).get("captures") or [{}])[0]
    amt = cap.get("amount") or {}
    cur = amt.get("currency_code", "")
    val = amt.get("value", "0")
    minor = int(val) if cur in ("JPY", "KRW", "TWD") else int(round(float(val) * 100))
    return {
        "status": "COMPLETED" if cap.get("status") == "COMPLETED" else (cap.get("status") or j.get("status")),
        "capture_id": cap.get("id"),
        "custom_id": (unit.get("custom_id") or cap.get("custom_id") or ""),
        "invoice_id": unit.get("invoice_id"),
        "amount_minor": minor,
        "currency": cur,
        "payer_email": ((j.get("payer") or {}).get("email_address") or ""),
        "raw": j,
    }


# ──────────────────────────────────────────────────────────────────────────
# 5. 웹훅 — 서명 검증 + 상태 동기화 (④ POST /api/paypal/webhook)
#    필요한 헤더: PAYPAL-TRANSMISSION-ID, PAYPAL-TRANSMISSION-TIME,
#                 PAYPAL-TRANSMISSION-SIG, PAYPAL-CERT-URL, PAYPAL-AUTH-ALGO
# ──────────────────────────────────────────────────────────────────────────

def verify_webhook(headers: dict, raw_body: str) -> bool:
    """POST /v1/notifications/verify-webhook-signature → verification_status == SUCCESS."""
    if _env("PAYPAL_WEBHOOK_VERIFY", "1") in ("0", "false"):
        return True  # (권장 안 함 · 테스트 외 끄지 말 것)
    wid = _env("PAYPAL_WEBHOOK_ID")
    if not wid:
        raise PayPalError("PAYPAL_WEBHOOK_NOT_CONFIGURED", "PAYPAL_WEBHOOK_ID 없음", 503)
    h = {k.lower(): v for k, v in (headers or {}).items()}
    need = ["paypal-transmission-id", "paypal-transmission-time", "paypal-transmission-sig",
            "paypal-cert-url", "paypal-auth-algo"]
    if not all(h.get(k) for k in need):
        return False
    body = {
        "auth_algo": h["paypal-auth-algo"],
        "cert_url": h["paypal-cert-url"],
        "transmission_id": h["paypal-transmission-id"],
        "transmission_sig": h["paypal-transmission-sig"],
        "transmission_time": h["paypal-transmission-time"],
        "webhook_id": wid,
        "webhook_event": json.loads(raw_body),
    }
    st, j = _api("POST", "/v1/notifications/verify-webhook-signature", body)
    return st == 200 and j.get("verification_status") == "SUCCESS"


# PayPal 이벤트 → orders.status
WEBHOOK_EFFECT = {
    "PAYMENT.CAPTURE.COMPLETED": "paid",
    "PAYMENT.CAPTURE.DENIED": "failed",
    "PAYMENT.CAPTURE.DECLINED": "failed",
    "PAYMENT.CAPTURE.PENDING": "pending",          # 클로드 검수 4 — PENDING 이면 책 생성 안 함, COMPLETED 알림 대기
    "PAYMENT.CAPTURE.REFUNDED": "refunded",         # 전액/부분은 classify_webhook_event() 의 effect 로 구분
    "PAYMENT.CAPTURE.REVERSED": "reversed",
    "CUSTOMER.DISPUTE.CREATED": "dispute",
    "CUSTOMER.DISPUTE.RESOLVED": "dispute_resolved",
}


def value_to_minor(value, currency: str) -> int | None:
    """PayPal amount.value 문자열 → 최소단위 정수. JPY/KRW/TWD 는 소수 없음, 그 외 2자리."""
    cur = (currency or "").upper()
    try:
        if cur in ("JPY", "KRW", "TWD"):
            return int(str(value).strip())
        return int(round(float(str(value).strip()) * 100))
    except Exception:
        return None


def amount_matches_price(product_id: str, currency: str, value) -> bool:
    """클로드 검수 3 — 받은 금액(amount.value)·통화(currency_code)가 확정 가격표와 같을 때만 True."""
    cur = (currency or "").upper()
    expected = price_for(product_id, cur)
    if expected is None:
        return False
    return value_to_minor(value, cur) == expected


def capture_id_from_up_link(resource: dict) -> str:
    """클로드 검수 2 — 환불(refund) 리소스의 links[rel=up] URL 에서 원래 capture id 를 꺼낸다.

    PAYMENT.CAPTURE.REFUNDED 알림의 resource.id 는 **환불 번호**라 capture id 가 아니다.
    예) https://api-m.paypal.com/v2/payments/captures/5O190127TN364715T → 5O190127TN364715T
    """
    for l in (resource.get("links") or []):
        if (l.get("rel") or "") == "up":
            href = (l.get("href") or "").split("?")[0].rstrip("/")
            parts = href.split("/")
            if "captures" in parts:
                i = parts.index("captures")
                if i + 1 < len(parts):
                    return parts[i + 1]
    return ""


def refund_effect(resource: dict, capture: dict | None = None) -> str:
    """클로드 검수 2 — 부분환불(PARTIALLY_REFUNDED) vs 전액환불(REFUNDED) 구분.

    ① capture 상태가 REFUNDED / PARTIALLY_REFUNDED 면 그대로.
    ② 없으면 환불 금액과 캡처 금액을 비교(같으면 전액, 작으면 부분).
    """
    if capture:
        cst = (capture.get("status") or "").upper()
        if cst == "REFUNDED":
            return "refunded"
        if cst == "PARTIALLY_REFUNDED":
            return "partially_refunded"
        ca = capture.get("amount") or {}
        ra = resource.get("amount") or {}
        if ca.get("value") and ra.get("value"):
            c = value_to_minor(ca.get("value"), ca.get("currency_code") or ra.get("currency_code"))
            r = value_to_minor(ra.get("value"), ra.get("currency_code") or ca.get("currency_code"))
            if c is not None and r is not None:
                return "refunded" if r >= c else "partially_refunded"
    return "refunded"


def classify_webhook_event(event: dict, capture_lookup=None) -> dict:
    """웹훅 이벤트 1건을 orders 반영용 정보로 해석한다 (네트워크 호출 없음).

    클로드 검수 반영:
      1. capture_id 는 알림 번호(event.id)가 아니라 resource["id"] — PAYMENT.CAPTURE.* 의 캡처 ID.
      2. 환불/재역전 알림은 resource.id 가 환불 번호 → links[rel=up] 에서 원래 capture_id 를 꺼낸다.
         effect 는 전액이면 refunded, 부분이면 partially_refunded.
      4. should_fulfill 은 COMPLETED 이고 status==COMPLETED 일 때만 True (PENDING 등은 대기).
    """
    etype = (event.get("event_type") or "").upper()
    rid = event.get("id") or ""
    res = event.get("resource") or {}
    amt = res.get("amount") if isinstance(res.get("amount"), dict) else {}
    out = {
        "event_id": rid, "event_type": etype,
        "payment_id": res.get("id") or "",       # capture id (환불이면 원래 capture id 로 덮어씀)
        "refund_id": "",
        "order_id": ((res.get("supplementary_data") or {}).get("related_ids") or {}).get("order_id") or "",
        "custom_id": res.get("custom_id") or "",
        "status": (res.get("status") or "").upper(),
        "amount": amt.get("value"),
        "currency": (amt.get("currency_code") or "").upper() or None,
        "effect": WEBHOOK_EFFECT.get(etype),
        "should_fulfill": False,
        "refund_partial": False,
    }
    if etype in ("PAYMENT.CAPTURE.REFUNDED", "PAYMENT.CAPTURE.REVERSED"):
        out["refund_id"] = res.get("id") or ""
        cap_id = capture_id_from_up_link(res)
        if cap_id:
            out["payment_id"] = cap_id
        cap = None
        if capture_lookup is not None and cap_id:
            try:
                cap = capture_lookup(cap_id)
            except Exception:
                cap = None
        eff = refund_effect(res, cap)
        out["effect"] = eff
        out["refund_partial"] = (eff == "partially_refunded")
        out["should_fulfill"] = False
    if etype == "PAYMENT.CAPTURE.COMPLETED":
        # 클로드 검수 4 — COMPLETED 이고 상태가 COMPLETED 일 때만 책 생성 가능
        out["should_fulfill"] = (out["status"] == "COMPLETED")
    return out


def can_create_reading(product_id: str, ev: dict) -> bool:
    """클로드 검수 3·4 — 책 생성 조건: COMPLETED 이벤트 + 금액·통화가 가격표와 정확히 일치."""
    return bool(ev.get("should_fulfill")) and amount_matches_price(product_id, ev.get("currency") or "", ev.get("amount"))


def get_capture(capture_id: str) -> dict:
    """GET /v2/payments/captures/{id} — 환불 분류(부분/전액)용 capture 상태 조회."""
    st, j = _api("GET", f"/v2/payments/captures/{capture_id}")
    return j if st == 200 else {}


def get_order(paypal_order_id: str) -> dict:
    """GET /v2/checkout/orders/{id} — purchase_units[0].reference_id(=product_id) 로 금액 검증용."""
    st, j = _api("GET", f"/v2/checkout/orders/{paypal_order_id}")
    return j if st == 200 else {}


def order_product_id(order: dict) -> str:
    return (((order.get("purchase_units") or [{}])[0]).get("reference_id") or "")


def handle_webhook_event(event: dict, *, db=None, appmod=None, capture_lookup=None) -> dict:
    """웹훅 이벤트를 orders 에 반영하는 스텁 (클로드 검수 1~7 반영).

    실제 적용 시 `db`(checkout.db) · `appmod`(checkout.app) · `latpeed` 의
    `_enqueue_if_needed`, `_auto_save_to_library` 를 그대로 재사용한다.

    반영 규칙
      0. 멱등: event["id"] 를 `webhook_events.webhook_id` 에 먼저 기록(record_webhook) → 중복이면 종료.
      1. capture_id = resource["id"] (event.id 아님!).
      2. 환불/재역전: resource.id 는 환불 번호 → links[rel=up] 에서 원래 capture_id 추출,
         effect 는 refunded(전액) / partially_refunded(부분). capture_id 로 주문을 찾는다.
      3. 금액 검증: order_product_id(get_order(order_id)) 로 product_id 를 얻어
         amount_matches_price(product_id, currency, value) 가 True 일 때만 진행.
      4. PENDING: 주문을 pending 으로만 두고 책을 만들지 않는다. PAYMENT.CAPTURE.COMPLETED(그리고 status COMPLETED)
         알림을 받았을 때만 생성.
      5. PayPal-Request-Id: create_request_id(draft_code, product_id) / capture_request_id(order_id)
         — 풀이 번호+상품으로 정해진 값이라 두 번 눌러도 한 번만 처리된다.
      6. 책 발송 메일: PayPal payer_email 이 아니라 **손님이 입력한 메일**(orders.email / draft fields)로 보낸다.
         (payer_email 은 참고·파기 대상으로만 저장)
      7. 가격표: DEFAULT_PRICES / PAYPAL_PRICE_* (199/300 · 499/680 · 1299/1800 · 2499/3480)
    """
    ev = classify_webhook_event(event, capture_lookup=capture_lookup)
    # ↓↓↓ 실제 연결부 (지금은 미실행)
    # if db is not None and ev["event_id"]:
    #     fresh = db.record_webhook("paypal:" + ev["event_id"], ev["event_type"], ev["payment_id"], "received")
    #     if not fresh: return {"ok": True, "duplicate": True}
    # if ev["event_type"] == "PAYMENT.CAPTURE.COMPLETED":
    #     if not ev["should_fulfill"]: return {"ok": True, "pending": True}
    #     order = get_order(ev["order_id"]); product_id = order_product_id(order)
    #     if not can_create_reading(product_id, ev): return {"ok": False, "reason": "AMOUNT_MISMATCH"}
    #     existing = db.find_order_by_payment(ev["payment_id"])
    #     if not existing:
    #         fields = {...draft fields...}
    #         order = db.create_order_from_draft(ev["custom_id"], fields)   # email = 손님이 적은 메일(6)
    #         latpeed._enqueue_if_needed(order, appmod)
    # if ev["effect"] in ("refunded", "partially_refunded", "reversed"):
    #     db.update_refund(ev["payment_id"], ev["effect"], ev["refund_id"])
    return {"ok": True, "stub": True, "event": ev}


# ──────────────────────────────────────────────────────────────────────────
# 6. orders 스키마 마이그레이션 SQL 초안 (실행 안 함 · 승인 후 db._migrate 에 추가)
# ──────────────────────────────────────────────────────────────────────────
PAYPAL_MIGRATION_SQL = """
-- (초안) PayPal 결제 구분용 — 전부 ADD COLUMN, NOT NULL DEFAULT 로 기존 행 영향 0
ALTER TABLE orders ADD COLUMN provider TEXT NOT NULL DEFAULT 'latpeed';   -- latpeed | portone | paypal
ALTER TABLE orders ADD COLUMN amount_minor INTEGER;   -- 통화 최소단위 정수: KRW 990 · JPY 300 · USD 199($1.99) … JPY 680/USD 499 · 1800/1299 · 3480/2499
ALTER TABLE orders ADD COLUMN lang TEXT;               -- ja | en | ko (해외 유입·전환 통계용)
ALTER TABLE orders ADD COLUMN paypal_order_id TEXT;    -- PayPal Orders v2 id (ORDER-XXXX)
ALTER TABLE orders ADD COLUMN paypal_capture_id TEXT;  -- PAYMENT.CAPTURE.COMPLETED capture id
ALTER TABLE orders ADD COLUMN payer_email TEXT;        -- PayPal payer.email(참고용) — 30일 파기. 책 발송 메일은 손님이 입력한 email 사용(클로드 검수 6)
ALTER TABLE orders ADD COLUMN dispute_status TEXT;     -- PayPal dispute 최신 상태
CREATE INDEX IF NOT EXISTS idx_orders_provider ON orders(provider);
CREATE INDEX IF NOT EXISTS idx_orders_paypal_order ON orders(paypal_order_id);

-- 기존 컬럼 재사용 규칙
--   currency        : 'JPY' | 'USD'  (기존 KRW 행과 공존, DEFAULT 'KRW' 그대로)
--   amount          : 기존 원화 정수 컬럼 — PayPal 행에서는 amount_minor 와 같게? ✗
--                     → PayPal 행은 amount = amount_minor(=최소단위 정수) 로 저장하고 currency 로 해석
--                       (KRW·JPY 는 소수 없음 so 그대로, USD 는 센트 정수 199/499/1299/2499)
--   payment_id      : UNIQUE — PayPal capture id (paypal_capture_id 와 동일값)
--   idempotency_key : 'paypal:' || capture_id
--   requested_pay_method : 'paypal'  (주석 card|kakaopay|tosspay 에 paypal 추가)
--   provider='paypal' 행은 pdfgen·worker·mailer 가 기존과 동일하게 처리(행 형태 동일)
"""


# ──────────────────────────────────────────────────────────────────────────
# 7. Flask 라우트 등록 스케치 (app.py 에서 1줄로 붙일 수 있게)
# ──────────────────────────────────────────────────────────────────────────

def register_paypal_routes(app, deps: dict | None = None) -> None:
    """`app.py` 의 create_app() 끝에서 `from .paypal import register_paypal_routes; register_paypal_routes(app)`.

    deps: {"db": checkout.db, "appmod": sys.modules[__name__], "latpeed": checkout.latpeed}
    (스텁 — 실제 등록 전까지 호출 금지)
    """
    from flask import request, jsonify  # noqa: F401  (checkout-server 환경에서만)

    table = {"routed": False, "reason": "STUB — 실제 PayPal 계정 오픈 후 연결"}
    return table


if __name__ == "__main__":
    # 설정 자체 점검 (네트워크 호출 없음)
    print("mode:", mode(), "| api_base:", api_base(), "| enabled:", enabled(), "| currencies:", currencies())
    for k in ("topic_990", "newyear_990", "topic_9900", "topic_19800"):
        for c in ("JPY", "USD"):
            m = price_for(k, c)
            print(f"  {k} {c}:", m, "→", (amount_value(m, c) if m else "— (비활성/미설정)"))

    # ── 클로드 검수 1~7 자체 점검 (offline) ──
    print("\n[selftest] 클로드 검수 1~7")
    assert create_request_id("ABCD2345", "topic_19800") == "create-ABCD2345-topic_19800"
    assert capture_request_id("ORDER-1") == "capture-ORDER-1"
    assert create_request_id("ABCD2345", "topic_19800") == create_request_id("ABCD2345", "topic_19800")
    print("  5 idempotent Request-Id: OK")
    comp = {"id": "EVT-1", "event_type": "PAYMENT.CAPTURE.COMPLETED",
            "resource": {"id": "CAP-1", "status": "COMPLETED", "custom_id": "ABCD2345",
                         "amount": {"value": "24.99", "currency_code": "USD"}}}
    ev = classify_webhook_event(comp)
    assert ev["payment_id"] == "CAP-1" and ev["event_id"] == "EVT-1" and ev["should_fulfill"] is True
    print("  1 capture_id = resource.id (not event id): OK  |  4 COMPLETED → 생성 가능")
    assert can_create_reading("topic_19800", ev) is True and can_create_reading("topic_9900", ev) is False
    pend = {"id": "EVT-2", "event_type": "PAYMENT.CAPTURE.PENDING",
            "resource": {"id": "CAP-2", "status": "PENDING", "amount": {"value": "24.99", "currency_code": "USD"}}}
    assert classify_webhook_event(pend)["should_fulfill"] is False
    print("  3 amount·currency 검증 / 4 PENDING 대기: OK")
    ref = {"id": "EVT-3", "event_type": "PAYMENT.CAPTURE.REFUNDED",
           "resource": {"id": "REFUND-9", "status": "COMPLETED", "amount": {"value": "5.00", "currency_code": "USD"},
                        "links": [{"rel": "up", "href": "https://api-m.paypal.com/v2/payments/captures/CAP-1"}]}}
    ev_r = classify_webhook_event(ref, capture_lookup=lambda cid: {"status": "PARTIALLY_REFUNDED"})
    assert ev_r["payment_id"] == "CAP-1" and ev_r["refund_id"] == "REFUND-9" and ev_r["effect"] == "partially_refunded"
    ev_f = classify_webhook_event(ref, capture_lookup=lambda cid: {"status": "REFUNDED"})
    assert ev_f["effect"] == "refunded"
    print("  2 환불: up-link → 원래 capture, 부분/전액 구분: OK")
    for sku, cur, val in (("topic_990", "USD", "1.99"), ("topic_990", "JPY", "300"),
                          ("newyear_990", "USD", "4.99"), ("newyear_990", "JPY", "680"),
                          ("topic_9900", "USD", "12.99"), ("topic_9900", "JPY", "1800"),
                          ("topic_19800", "USD", "24.99"), ("topic_19800", "JPY", "3480")):
        assert amount_matches_price(sku, cur, val) is True, (sku, cur, val)
    assert amount_matches_price("topic_19800", "USD", "19.99") is False
    print("  7 가격표 199/300 · 499/680 · 1299/1800 · 2499/3480 검증: OK")
    print("[selftest] ALL PASS")
