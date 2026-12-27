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


def _api(method: str, path: str, payload: dict | None = None, extra_headers: dict | None = None):
    tok = get_access_token()
    headers = {"Authorization": "Bearer " + tok, "Content-Type": "application/json",
               "PayPal-Request-Id": secrets.token_hex(16)}
    if extra_headers:
        headers.update(extra_headers)
    body = json.dumps(payload).encode() if payload is not None else None
    return _http(method, f"{api_base()}{path}", headers=headers, body=body)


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
    st, j = _api("POST", "/v2/checkout/orders", payload)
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
    st, j = _api("POST", f"/v2/checkout/orders/{paypal_order_id}/capture", {})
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
    "PAYMENT.CAPTURE.REFUNDED": "refunded",
    "PAYMENT.CAPTURE.REVERSED": "refunded",
    "CUSTOMER.DISPUTE.CREATED": "dispute",
    "CUSTOMER.DISPUTE.RESOLVED": "dispute_resolved",
}


def handle_webhook_event(event: dict, *, db=None, appmod=None) -> dict:
    """웹훅 이벤트를 orders 에 반영하는 스텁.

    실제 적용 시 `db`(checkout.db) · `appmod`(checkout.app) · `latpeed` 의
    `_enqueue_if_needed`, `_auto_save_to_library` 를 그대로 재사용한다.

    · 멱등: event["id"] 를 `webhook_events.webhook_id` 에 먼저 기록(record_webhook).
    · PAYMENT.CAPTURE.COMPLETED → capture_id 로 주문이 없으면: (capture 응답의
      custom_id=draft_code 로) 주문 생성 → `db.create_order_from_draft(code, fields)`.
    · 이미 있으면 상태만 갱신(paid/refunded/failed).
    """
    etype = (event.get("event_type") or "").upper()
    rid = event.get("id") or ""
    res = event.get("resource") or {}
    capture_id = rid or res.get("id")
    info = {
        "event_id": rid, "event_type": etype, "effect": WEBHOOK_EFFECT.get(etype),
        "payment_id": res.get("id"), "custom_id": res.get("custom_id"),
        "status": res.get("status"),
        "amount": (((res.get("amount") or {}).get("value")) if isinstance(res.get("amount"), dict) else None),
        "currency": (((res.get("amount") or {}).get("currency_code")) if isinstance(res.get("amount"), dict) else None),
    }
    # ↓↓↓ 실제 연결부 (지금은 미실행)
    # if db is not None and rid:
    #     fresh = db.record_webhook("paypal:" + rid, etype, info["payment_id"], "received")
    #     if not fresh: return {"ok": True, "duplicate": True}
    # if etype == "PAYMENT.CAPTURE.COMPLETED":
    #     ...  주문 생성/상태 갱신 → latpeed._enqueue_if_needed(order, appmod)
    # if etype in ("PAYMENT.CAPTURE.REFUNDED", "PAYMENT.CAPTURE.REVERSED"):
    #     db.mark_refunded(...)
    return {"ok": True, "stub": True, "event": info}


# ──────────────────────────────────────────────────────────────────────────
# 6. orders 스키마 마이그레이션 SQL 초안 (실행 안 함 · 승인 후 db._migrate 에 추가)
# ──────────────────────────────────────────────────────────────────────────
PAYPAL_MIGRATION_SQL = """
-- (초안) PayPal 결제 구분용 — 전부 ADD COLUMN, NOT NULL DEFAULT 로 기존 행 영향 0
ALTER TABLE orders ADD COLUMN provider TEXT NOT NULL DEFAULT 'latpeed';   -- latpeed | portone | paypal
ALTER TABLE orders ADD COLUMN amount_minor INTEGER;   -- 통화 최소단위 정수: KRW 990 · JPY 450 · USD 299($2.99)
ALTER TABLE orders ADD COLUMN lang TEXT;               -- ja | en | ko (해외 유입·전환 통계용)
ALTER TABLE orders ADD COLUMN paypal_order_id TEXT;    -- PayPal Orders v2 id (ORDER-XXXX)
ALTER TABLE orders ADD COLUMN paypal_capture_id TEXT;  -- PAYMENT.CAPTURE.COMPLETED capture id
ALTER TABLE orders ADD COLUMN payer_email TEXT;        -- PayPal payer.email — 30일 파기 대상(email_to 와 함께 파기)
ALTER TABLE orders ADD COLUMN dispute_status TEXT;     -- PayPal dispute 최신 상태
CREATE INDEX IF NOT EXISTS idx_orders_provider ON orders(provider);
CREATE INDEX IF NOT EXISTS idx_orders_paypal_order ON orders(paypal_order_id);

-- 기존 컬럼 재사용 규칙
--   currency        : 'JPY' | 'USD'  (기존 KRW 행과 공존, DEFAULT 'KRW' 그대로)
--   amount          : 기존 원화 정수 컬럼 — PayPal 행에서는 amount_minor 와 같게? ✗
--                     → PayPal 행은 amount = amount_minor(=최소단위 정수) 로 저장하고 currency 로 해석
--                       (KRW·JPY 는 소수 없음 so 그대로, USD 는 센트 정수 299)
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
    for k in ("newyear_990", "topic_9900", "topic_19800", "topic_990"):
        for c in ("JPY", "USD"):
            m = price_for(k, c)
            print(f"  {k} {c}:", m, "→", (amount_value(m, c) if m else "— (비활성/미설정)"))
