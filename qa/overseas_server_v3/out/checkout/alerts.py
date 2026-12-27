# -*- coding: utf-8 -*-
"""운영자 알림 훅.

PDF/화면 생성 실패, 1시간 초과 생성 실패·전달 지연(2026-12-23 단축), 자동환불, 메일 발송 실패,
래피드 웹훅 처리 불가(422) 같은 운영 이벤트를 로그( WARNING )와 선택적 웹훅(OPERATOR_ALERT_WEBHOOK)으로
남긴다. 웹훅 URL 이 디스코드 웹훅(/api/webhooks/...)이면 디스코드가 받는
`{"content": "..."}` 형식으로 보낸다(일반 JSON 을 그대로 보내면 디스코드가 400을 낸다).
그 밖의 URL 에는 기존처럼 평면 JSON(payload)을 그대로 보낸다.

알림 본문에는 이름·이메일·생년월일·전화번호 등 개인정보를 담지 않는다.
(실패/보류 이유 · 상품 · 시각 · 금액 · 주문 해시/짧은 코드만)

웹훅 실패는 절대 주문 흐름을 막지 않는다.
"""
import hashlib
import json
import logging
import re
import urllib.error
import urllib.parse
import urllib.request

from . import config

_LOG = logging.getLogger("operator-alert")

_EVENT_LABELS = {
    "latpeed_webhook_unprocessable": "결제 웹훅 처리 보류(422)",
    "pdf_generation_failed": "PDF 생성 실패",
    "screen_generation_failed": "화면 생성 실패",
    "email_send_failed": "메일 발송 실패",
    "email_failed": "메일 발송 실패",
    "refund_sla_exceeded": "1시간 초과 · 생성 실패",
    "delivery_delay_1h": "1시간 초과 · 전달 지연",
    "high_tier_autosend_hold": "고가 상품 자동 발송 잠금(pending_review)",
    "city_unrecognized_hold": "도시 확인 필요(자동 생성 보류 · 수동 확인)",
    "auto_refund_failed": "자동 환불 실패",
    "auto_refunded": "자동 환불 완료",
    "pdf_layout_warning": "PDF 여백 경고",
}

_EMAIL_LIKE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_LIKE = re.compile(r"(?:\+?82[-\s]?)?0?1[016789][-\s.]?\d{3,4}[-\s.]?\d{4}")
_DATE_LIKE = re.compile(r"\b(?:19|20)\d{2}[-./]\s?\d{1,2}[-./]\s?\d{1,2}\b")
_LONG_DIGITS = re.compile(r"\b\d{6,}\b")


def _scrub_text(text: str) -> str:
    """알림 문구에 실수로 섞일 수 있는 이메일·전화·날짜·긴 숫자를 지운다."""
    s = str(text or "")
    s = _EMAIL_LIKE.sub("<email>", s)
    s = _PHONE_LIKE.sub("<phone>", s)
    s = _DATE_LIKE.sub("<date>", s)
    s = _LONG_DIGITS.sub("<num>", s)
    return s


def _is_discord_webhook(url: str) -> bool:
    """디스코드 웹훅 URL 인지(경로에 /api/webhooks/ 가 있으면 디스코드 호환 형식)."""
    try:
        return "/api/webhooks/" in (urllib.parse.urlsplit(url).path or "")
    except Exception:
        return False


def _order_code(payload: dict) -> str:
    """알림에 싣는 주문 짧은 코드. 재열람 링크 토큰(orderToken) 원문은 절대 싣지 않는다."""
    oid = payload.get("orderId")
    if oid:
        return str(oid)[:24]
    ph = payload.get("paymentHash")
    if ph:
        return str(ph)[:12]
    tok = payload.get("orderToken")
    if tok:
        return hashlib.sha256(str(tok).encode("utf-8")).hexdigest()[:8]
    return ""


def _discord_content(payload: dict) -> str:
    """디스코드 웹훅 `content` 본문 — 개인정보 0건(이유·상품·금액·시각·주문 코드만)."""
    kind = str(payload.get("event") or "alert")
    label = _EVENT_LABELS.get(kind, kind)
    lines = [f"🔔 **팔자결 운영알림** · {label} (`{kind}`)"]
    msg = _scrub_text(payload.get("message") or "").strip()
    if msg:
        lines.append(f"사유: {msg[:500]}")
    meta = []
    if payload.get("productId"):
        meta.append(f"상품 {payload.get('productId')}")
    if payload.get("amount") is not None:
        meta.append(f"금액 {payload.get('amount')}원")
    code = _order_code(payload)
    if code:
        meta.append(f"주문코드 {code}")
    if payload.get("status"):
        meta.append(f"상태 {payload.get('status')}")
    if meta:
        lines.append(" · ".join(str(x) for x in meta))
    if payload.get("at"):
        lines.append(f"시각 {payload.get('at')}")
    lines.append("— 자동 운영알림 · 개인정보 미포함")
    return "\n".join(lines)[:1900]


def notify_operator(kind: str, order: dict = None, message: str = "", extra: dict = None) -> dict:
    """운영자 알림 1건. 로그 + (설정 시) 웹훅 POST. 반환값은 기록용 payload."""
    o = order or {}
    payload = {
        "event": kind,
        "at": _now(),
        "message": message,
        "orderToken": o.get("order_token"),
        "orderId": o.get("payment_id"),
        "productId": o.get("product_id"),
        "amount": o.get("amount"),
        "deliverableType": o.get("deliverable_type") or "pdf",
        "status": o.get("status"),
        "pdfStatus": o.get("pdf_status"),
        "screenStatus": o.get("screen_status"),
    }
    if extra:
        payload.update(extra)
    _LOG.warning("[operator-alert] %s", json.dumps(payload, ensure_ascii=False)[:1500])
    url = config.operator_alert_webhook()
    if url:
        try:
            if _is_discord_webhook(url):
                body = {"content": _discord_content(payload)}
            else:
                body = payload
            req = urllib.request.Request(
                url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"), method="POST",
                headers={"Content-Type": "application/json", "User-Agent": "paljagyeol-checkout/1.0"},
            )
            with urllib.request.urlopen(req, timeout=5) as r:
                r.read(256)
            payload["webhookDelivered"] = True
        except urllib.error.HTTPError as e:  # 알림 실패가 주문 처리에 영향을 주면 안 된다
            _LOG.warning("[operator-alert] webhook failed: HTTP %s", e.code)
            payload["webhookDelivered"] = False
        except Exception as e:
            _LOG.warning("[operator-alert] webhook failed: %s", type(e).__name__)
            payload["webhookDelivered"] = False
    else:
        payload["webhookDelivered"] = False
    return payload


def _now() -> str:
    from . import db
    return db.now_iso()
