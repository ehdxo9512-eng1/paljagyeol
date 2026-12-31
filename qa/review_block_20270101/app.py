# -*- coding: utf-8 -*-
"""팔자결 체크아웃 서버 (Flask).

엔드포인트
  GET  /                              테스트 체크아웃 페이지 (ENABLE_MOCK_CHECKOUT_UI=true 일 때만, 기본 404)
  GET  /api/config                    상품·결제수단·PortOne 공개 설정
  POST /api/orders                    주문 생성 (Idempotency-Key 필수)
  GET  /api/orders/<token>            주문·PDF 상태
  GET  /api/orders/<token>/events     주문 이벤트 로그
  POST /api/payments/complete         결제 검증 후 PDF 생성 시작
  POST /api/payments/fail             결제창 실패·취소 통지(기록용)
  POST /api/webhooks/portone          PortOne V2 웹훅 (서명 검증·중복 방지)
  POST /api/latpeed/webhook           래피드(Latpeed) 결제 완료 웹훅 (?secret= 검증·멱등·즉시 생성/메일 발송)
  POST /api/drafts                    풀이 번호 — 웹에서 입력·검증한 값 24시간 임시 보관 (fix84)
  POST /api/orders/<token>/retry      PDF 생성 재시도
  POST /api/orders/<token>/regenerate 입력 오류 1회 무료 재생성(다운로드 전 또는 오타 수준만)
  POST /api/orders/<token>/cancel     미결제 주문 취소
  POST /api/orders/<token>/refund     환불(취소) 처리
  POST /api/orders/lookup             주문번호+생년월일+결제수단 3요소로 재열람 링크 다시 찾기
  POST /api/latpeed/lookup            풀이 번호(8자리)로 결과 상태·열람 URL 조회 (2026-12-23 fix92, 열람 로그)
  GET  /api/latpeed/result?code=...   위와 같은 조회(GET)
  GET  /report/<token>                재열람 페이지
  GET  /report/<token>/pdf            PDF 다운로드 (9,900·19,800만)
  GET  /report/<token>/screen         화면 열람 페이지 (990원 3종)
  POST /api/mock/payments             모의 PG (PORTONE_MODE=mock 전용)
"""
import hashlib
import json
import logging
import pathlib
import re
import secrets
import sqlite3
import threading
import time
import uuid
from datetime import date, datetime, timedelta, timezone

from flask import Flask, jsonify, render_template, request, send_file

from . import alerts, config, db, latpeed, maintenance, pdfgen, portone, stats

WORKER = None
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def set_worker(worker):
    global WORKER
    WORKER = worker


def _error(code: str, message: str, status: int = 400, extra=None):
    payload = {"error": {"code": code, "message": message}}
    if extra:
        payload.update(extra)
    return jsonify(payload), status


def _body():
    return request.get_json(silent=True) or {}


def _sha(obj) -> str:
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# 입력 검증
# ---------------------------------------------------------------------------
class InputError(ValueError):
    pass


def parse_birth(b) -> dict:
    if not isinstance(b, dict):
        raise InputError("birth(생년월일) 값이 필요합니다.")
    def pick(*keys):
        for k in keys:
            if k in b and b[k] not in (None, ""):
                return b[k]
        return None
    y, m, d = pick("y", "year"), pick("m", "month"), pick("d", "day")
    try:
        y, m, d = int(y), int(m), int(d)
    except Exception:
        raise InputError("생년월일의 년·월·일을 숫자로 넣어 주세요.")
    if not (1921 <= y <= 2026):
        raise InputError("출생 연도는 1921~2026년 사이여야 합니다.")
    try:
        date(y, m, d)
    except ValueError:
        raise InputError("존재하지 않는 생년월일입니다.")
    cal = str(b.get("calendar") or "solar").lower()
    if cal not in ("solar", "lunar"):
        raise InputError("calendar는 solar 또는 lunar만 가능합니다.")
    unknown = bool(b.get("unknownTime") or b.get("unknown_time") or b.get("unknown"))
    t = b.get("time")
    if unknown or t in (None, ""):
        if not unknown:
            raise InputError("태어난 시각(time)을 넣거나 시각을 모른다는 표시(unknownTime)가 필요합니다.")
        t, unknown = None, True
    else:
        t = str(t).strip()
        if not TIME_RE.match(t):
            raise InputError("time은 HH:MM 형식이어야 합니다.")
    leap = bool(b.get("leap")) if cal == "lunar" else False
    city = str(b.get("city") or "서울").strip()[:30] or "서울"
    g = str(b.get("gender") or "female").lower()
    if g in ("m", "male", "남", "남성"):
        g = "male"
    elif g in ("f", "female", "여", "여성"):
        g = "female"
    else:
        raise InputError("gender는 male 또는 female여야 합니다.")
    return {"calendar": cal, "y": y, "m": m, "d": d, "time": t, "unknownTime": unknown,
            "leap": leap, "city": city, "gender": g}


def parse_questions(product: dict, raw) -> list:
    need = product["questions"]
    if need == 0:
        return []
    if not isinstance(raw, list):
        raise InputError(f"이 상품은 질문 {need}개가 필요합니다(questions 배열).")
    qs = [str(q).strip() for q in raw if str(q).strip()]
    if len(qs) != need:
        raise InputError(f"{product['name']} 상품은 질문 {need}개가 필요합니다(지금 {len(qs)}개).")
    if any(len(q) > 120 for q in qs):
        raise InputError("질문은 하나당 120자 이하여야 합니다.")
    return qs


def parse_pay_method(raw) -> str:
    pm = str(raw or "").strip().lower()
    if pm in config.ALLOWED_PAY_METHODS:
        return pm
    if pm:
        raise InputError("결제수단은 카드(card)·카카오페이(kakaopay)·토스페이(tosspay) 3가지만 지원합니다.")
    raise InputError("payMethod(결제수단)가 필요합니다.")


def parse_entry(body: dict) -> dict:
    """유입경로 추적 필드(선택) 파싱·정제 — 없어도 주문은 그대로 생성된다.

    받는 필드(전부 선택): entry_channel, utm_source, utm_medium, utm_campaign,
    referrer_host, gclid, fbclid, ttclid, kclid.
    돌려주는 값: orders에 저장할 entry_channel(판정 결과)·utm_source·utm_campaign·referrer_host.
    개인정보는 받지도 저장하지도 않는다.
    """
    if not isinstance(body, dict):
        body = {}

    def pick(*keys):
        for k in keys:
            v = body.get(k)
            if v not in (None, ""):
                return v
        return None

    utm_source = stats.sanitize_utm(pick("utm_source", "utmSource"))
    utm_medium = stats.sanitize_utm(pick("utm_medium", "utmMedium"))
    utm_campaign = stats.sanitize_utm(pick("utm_campaign", "utmCampaign"))
    referrer_host = stats.sanitize_referrer_host(pick("referrer_host", "referrerHost", "referrer"))
    click_ids = [pick("gclid"), pick("fbclid"), pick("ttclid"), pick("kclid")]
    channel = stats.classify_entry(
        entry_channel=pick("entry_channel", "entryChannel"),
        utm_source=utm_source, utm_medium=utm_medium, utm_campaign=utm_campaign,
        referrer_host=referrer_host, click_ids=click_ids,
    )
    return {"entry_channel": channel, "utm_source": utm_source,
            "utm_campaign": utm_campaign, "referrer_host": referrer_host}


def parse_dream(body) -> dict:
    """꿈해석 심화(990원) 입력값: 꿈 내용 필수, 감정·장소·사람은 선택."""
    raw = body.get("dream")
    if isinstance(raw, dict):
        text = raw.get("text") or raw.get("dreamText") or ""
        emotion = raw.get("emotion") or raw.get("emotionLabel") or ""
        place = raw.get("place") or ""
        person = raw.get("person") or ""
    else:
        text = body.get("dreamText") or (raw if isinstance(raw, str) else "") or ""
        emotion = body.get("dreamEmotion") or ""
        place = body.get("dreamPlace") or ""
        person = body.get("dreamPerson") or ""
    text = str(text).strip()
    if not text:
        raise InputError("꿈 내용(dream.text 또는 dreamText)이 필요합니다.")
    if len(text) > 300:
        raise InputError("꿈 내용은 300자 이하여야 합니다.")
    return {
        "text": text,
        "emotion": (str(emotion).strip()[:30] or None),
        "place": (str(place).strip()[:30] or None),
        "person": (str(person).strip()[:30] or None),
    }


def is_expired(o: dict, now: datetime = None) -> bool:
    """보관 기간 만료 또는 파기됨 → 410 대상.

    2026-12-27 ko_30d_split — 30일 기준 = 처음 받은 때(first_delivered_at, 메일이 처음 나간 시각).
    옛 주문·메일 없는 주문은 first_delivered_at 이 NULL → paid_at → created_at 로 폴백(db.retention_base_iso).
    db.list_purgeable(파기 대상)도 같은 COALESCE(first_delivered_at, paid_at, created_at) 를 쓴다.
    """
    if o.get("purged_at"):
        return True
    days = config.report_retention_days()
    if days <= 0:
        return False
    base = _dt(db.retention_base_iso(o))
    if not base:
        return False
    now = now or datetime.now(timezone.utc)
    return (now - base) >= timedelta(days=days)


def _deliverable(o: dict) -> str:
    return o.get("deliverable_type") or "pdf"


# 2026-12-24 fin9 — 9,900·19,800원 자동 발송 보류(pending_review) 주문은 확인이 끝날 때까지
# 손님에게 PDF·화면을 열어 주지 않는다(메일만 막으면 '콘텐츠 열기'·재열람 링크로 열리므로).
PENDING_REVIEW_MSG = ("지금 리포트를 준비하고 있어요. 준비가 끝나면 이메일로 보내 드려요. "
                      "보내기 전에는 전액 환불돼요.")
PENDING_REVIEW_NOTICE = ("지금은 리포트를 준비하고 있어요. "
                         "준비가 끝나면 이메일로 보내 드려요. "
                         "보내기 전에는 전액 환불돼요.")


def _is_pending_review(o: dict) -> bool:
    """자동 메일 발송이 보류(pending_review)된 고가 상품(9,900·19,800원) 주문인지."""
    ids = getattr(config, "HIGH_TIER_PRODUCT_IDS", ("topic_9900", "topic_19800"))
    return o.get("email_status") == "pending_review" and o.get("product_id") in ids


def _same_name(a, b) -> bool:
    return (str(a or "").strip() == str(b or "").strip())


def _minor_birth_change(old: dict, new: dict) -> bool:
    """무료 재생성 허용 범위: 이름 동일 + 생년월일/시각 오타 수준(작은 차이)만."""
    if old.get("calendar") != new.get("calendar") or old.get("gender") != new.get("gender"):
        return False
    try:
        d1 = date(int(old["y"]), int(old["m"]), int(old["d"]))
        d2 = date(int(new["y"]), int(new["m"]), int(new["d"]))
    except Exception:
        return False
    diff_fields = sum([old["y"] != new["y"], old["m"] != new["m"], old["d"] != new["d"]])
    delta = abs((d2 - d1).days)
    if diff_fields == 0:
        date_ok = True
    elif diff_fields == 1:
        # 연·월·일 중 1항목만 다른 오타 (연도는 ±1년까지만)
        date_ok = (old["y"] == new["y"]) or abs(int(new["y"]) - int(old["y"])) <= 1
    else:
        date_ok = delta <= 7
    if not date_ok:
        return False
    t1, t2 = old.get("time"), new.get("time")
    u1 = bool(old.get("unknownTime") or not t1)
    u2 = bool(new.get("unknownTime") or not t2)
    if u1 or u2:
        return True
    try:
        m1 = int(str(t1)[:2]) * 60 + int(str(t1)[3:5])
        m2 = int(str(t2)[:2]) * 60 + int(str(t2)[3:5])
        return abs(m1 - m2) <= 120
    except Exception:
        return False


# ---------------------------------------------------------------------------
# 직렬화
# ---------------------------------------------------------------------------
def _dt(s):
    try:
        return datetime.fromisoformat(s) if s else None
    except Exception:
        return None


# 2027-01-01 — 결제·열람 후 리뷰 작성 팝업 (형준님 #50619 승인)
# 유료(amount>0)·결제완료·후기 미작성 주문에만 노출한다. 토큰 원문은 템플릿 hidden/JS 로만 쓰고 저장·로그하지 않는다.
_REVIEW_CHIP_LABELS = {
    "newyear": "2027 신년 결", "love": "연애·결혼", "wealth": "재물·돈길",
    "relation": "인연", "work": "일·이직", "today": "오늘 하루 내 결",
    "baby": None, "other": "팔자결",
}


def _review_ctx(o: dict, token: str):
    """리뷰 작성 UI 컨텍스트 — 유료 결제 완료 + 아직 후기 없음일 때만 dict, 아니면 None.

    · amount == 0 (무료 맛보기) → None (실구매 인증 뱃지·팝업 전부 미노출)
    · reviews.order_token_hash 에 이미 존재 → None
    · 2027-01-01 내부 시험 주문(INTERNAL_REVIEW_BLOCK_ORDER_IDS · INTERNAL_TEST_EMAILS) → None
      — POST /api/reviews 와 같은 함수(reviews_api.is_internal_review_blocked)로 막는다.
    · hash = sha256(order_token)[:16] — localStorage 키 전용(토큰 원문 저장 금지)
    """
    try:
        if str(o.get("status") or "").lower() != "paid":
            return None
        if int(o.get("amount") or 0) <= 0:
            return None
        from . import reviews_api as _rv
        if _rv.is_internal_review_blocked(o):
            return None
        h = _rv.order_token_hash(token)
        conn = sqlite3.connect("file:%s?mode=ro" % db.db_path(), uri=True)
        try:
            row = conn.execute(
                "SELECT 1 FROM reviews WHERE order_token_hash=? LIMIT 1", (h,)
            ).fetchone()
        finally:
            conn.close()
        if row is not None:
            return None
        topic = str(o.get("topic") or "").strip().lower()
        return {"orderId": token, "hash": h, "topicLabel": _REVIEW_CHIP_LABELS.get(topic, "팔자결")}
    except Exception:
        return None


def public_order(o: dict) -> dict:
    base = config.public_base_url()
    deliverable = _deliverable(o)
    expired = is_expired(o)
    held = _is_pending_review(o)
    pdf_ready = o["status"] == "paid" and o["pdf_status"] == "ready" and not expired and deliverable == "pdf" and not held
    screen_ready = o["status"] == "paid" and (o.get("screen_status") or "none") == "ready" and not expired and deliverable == "screen" and not held
    out = {
        "orderId": o["payment_id"],
        "paymentId": o["payment_id"],
        "merchantUid": o["payment_id"],
        "orderToken": o["order_token"],
        "productId": o["product_id"],
        "productName": o["product_name"],
        "amount": o["amount"],
        "currency": o["currency"],
        "status": o["status"],
        "payMethod": o["requested_pay_method"],
        "paidMethod": o["paid_method"],
        "topic": o["topic"],
        "customerName": o["customer_name"],
        "questions": json.loads(o["questions_json"] or "[]"),
        "deliverableType": deliverable,
        "pdfIncluded": deliverable == "pdf",
        "pdfStatus": o["pdf_status"],
        "pdfPages": o["pdf_pages"],
        "pdfBytes": o["pdf_bytes"],
        "pdfGenMs": o["pdf_gen_ms"],
        "pdfAttempts": o["pdf_attempts"],
        "pdfError": None,       # 2026-12-22 fix58 — 내부 오류 원문은 손님 응답에 싣지 않는다(DB·이벤트·서버 로그에만)
        "screenStatus": o.get("screen_status") or "none",
        "screenAttempts": o.get("screen_attempts") or 0,
        "screenError": None,
        "screenReady": screen_ready,
        "downloadCount": int(o.get("download_count") or 0),
        "purgedAt": o.get("purged_at"),
        "expired": expired,
        "pendingReview": held,
        "mail": _mail_state(o),
        "failCode": o["fail_code"],
        "failReason": o["fail_reason"],
        "regenCount": o["regen_count"],
        "regenRemaining": max(0, config.free_regenerations() - o["regen_count"]),
        "refundReason": o["refund_reason"],
        "createdAt": o["created_at"],
        "paidAt": o["paid_at"],
        "firstOpenedAt": o.get("first_opened_at"),
        "refundedAt": o["refunded_at"],
        "cancelledAt": o["cancelled_at"],
        "updatedAt": o["updated_at"],
        "reportUrl": f"{base}/report/{o['order_token']}",
        "downloadUrl": f"{base}/report/{o['order_token']}/pdf" if pdf_ready else None,
        "screenUrl": f"{base}/report/{o['order_token']}/screen" if screen_ready else None,
        "retentionDays": config.report_retention_days(),
        "refundSlaHours": config.refund_sla_hours(),
        "alertDelayHours": config.alert_delay_hours(),
        "freeRegenerations": config.free_regenerations(),
        "autoRefundEnabled": config.auto_refund_enabled(),
        "slaAlertedAt": o.get("sla_alerted_at"),
        "delayAlertedAt": o.get("delay_alerted_at"),
        "autoRefundedAt": o.get("auto_refunded_at"),
        "canRetry": (o["status"] == "paid" and not expired and
                     ((deliverable == "pdf" and o["pdf_status"] in ("failed", "none")) or
                      (deliverable == "screen" and (o.get("screen_status") or "none") in ("failed", "none")))),
        "canRefund": (o["status"] == "paid" and not o.get("first_opened_at")
                      and int(o.get("download_count") or 0) == 0
                      and int(o.get("amount") or 0) > 0),   # 2026-12-31: 무료(0원) 맛보기는 환불 대상 아님
        "canRegenerate": o["status"] == "paid" and not expired and o["regen_count"] < config.free_regenerations(),
    }
    # 24시간 SLA 초과 실패 여부(참고 표시용) — PDF·화면 상품 모두
    over_sla = False
    failed_now = (o["status"] == "paid" and not expired and
                  ((deliverable == "pdf" and o["pdf_status"] == "failed") or
                   (deliverable == "screen" and (o.get("screen_status") or "none") == "failed")))
    if failed_now:
        paid_at = _dt(o.get("paid_at")) or _dt(o.get("created_at"))
        if paid_at:
            age_h = (datetime.now(timezone.utc) - paid_at).total_seconds() / 3600.0
            over_sla = age_h >= config.refund_sla_hours()
    out["generationFailedOverSla"] = over_sla
    out["autoRefundDue"] = bool(over_sla and not o.get("auto_refunded_at"))
    return out


# ---------------------------------------------------------------------------
# 풀이 번호 결과 조회 (2026-12-23 fix92) — done.html '내 결과 바로 보기'
# ---------------------------------------------------------------------------
def _mask_email(email):
    """n***@gmail.com 처럼 가린다(이메일 원문은 응답에 싣지 않는다)."""
    e = str(email or "").strip()
    if "@" not in e:
        return None
    local, _, domain = e.partition("@")
    if not local or not domain:
        return None
    return local[0] + "***@" + domain


def _is_open_flag(raw) -> bool:
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, (int, float)):
        return raw == 1
    return str(raw or "").strip().lower() in ("1", "true", "yes", "y", "on")


def _lookup_order_result(o: dict, code: str, open_now: bool = False) -> dict:
    """풀이 번호 조회 응답 — 결제 완료(paid) 주문만 결과 URL을 돌려준다.

    state: ready | generating | pending | failed | refunded | expired
    이름·생년월일·질문·이메일 원문은 넣지 않는다(이메일은 마스킹만).
    open_now=True 이고 결과가 준비됐으면 first_opened_at 을 1회 기록한다.
    """
    base = config.public_base_url()
    deliverable = _deliverable(o)
    token = o["order_token"]
    st = o["status"]
    out = {
        "ok": True,
        "code": code,
        "state": None,
        "status": st,
        "productId": o["product_id"],
        "productName": o["product_name"],
        "amount": o["amount"],
        "deliverableType": deliverable,
        "screenUrl": None,
        "pdfUrl": None,
        "resultUrl": None,
        "emailMasked": _mask_email(o.get("email_to")),
        "emailSent": (o.get("email_status") == "sent"),
        "mail": _mail_state(o),
        "firstOpenedAt": o.get("first_opened_at"),
        "message": "",
    }
    if st == "refunded":
        out["state"] = "refunded"
        out["message"] = "환불된 주문이에요."
        return out
    if st != "paid":
        out["state"] = "pending"
        out["message"] = "결제 확인 중이에요. 10~30초 뒤 다시 눌러 주세요."
        return out
    if is_expired(o):
        out["state"] = "expired"
        out["message"] = "보관 기간이 지난 주문이에요."
        return out

    # 2026-12-24 fin9 — 보류(pending_review) 주문은 PDF·화면 URL을 주지 않는다(열람 기록도 남기지 않음)
    if _is_pending_review(o):
        out["state"] = "pending_review"
        out["message"] = PENDING_REVIEW_MSG
        return out

    if deliverable == "screen":
        sub = o.get("screen_status") or "none"
        if sub == "ready":
            out["state"] = "ready"
            out["screenUrl"] = f"{base}/report/{token}/screen"
            out["resultUrl"] = out["screenUrl"]
            out["message"] = "결과가 준비됐어요."
        elif sub == "failed":
            out["state"] = "failed"
            out["message"] = "결과를 만들지 못했어요. 잠시 뒤 다시 시도하거나 문의해 주세요."
        else:
            out["state"] = "generating"
            out["message"] = "리포트를 만들고 있어요. 보통 10~20초 걸려요."
    else:
        sub = o.get("pdf_status") or "none"
        if sub == "ready":
            out["state"] = "ready"
            out["pdfUrl"] = f"{base}/report/{token}/pdf"
            out["resultUrl"] = out["pdfUrl"]
            out["message"] = "결과가 준비됐어요."
        elif sub == "failed":
            out["state"] = "failed"
            out["message"] = "리포트를 만들지 못했어요. 잠시 뒤 다시 시도하거나 문의해 주세요."
        else:
            out["state"] = "generating"
            out["message"] = "리포트를 만들고 있어요. 보통 10~20초 걸려요."

    if open_now and out["state"] == "ready":
        db.mark_first_opened(token, via="lookup_open")
        fresh = db.get_by_token(token) or o
        out["firstOpenedAt"] = fresh.get("first_opened_at")
    return out


def _pending_draft_result(code: str) -> dict:
    """풀이 번호는 발급됐지만 아직 결제(래피드 웹훅) 전 — '결제 확인 중' 응답."""
    return {
        "ok": True, "code": code, "state": "pending", "status": "pending",
        "productId": None, "productName": None, "amount": None, "deliverableType": None,
        "screenUrl": None, "pdfUrl": None, "resultUrl": None,
        "emailMasked": None, "emailSent": False, "mail": "pending", "firstOpenedAt": None,
        "message": "결제 확인 중이에요. 10~30초 뒤 다시 눌러 주세요.",
    }


# ---------------------------------------------------------------------------
# 카카오 990원 무료 맛보기 (2026-12-31) — FREE_TRIAL_ENABLED=1 & KAKAO_LOGIN_ENABLED=1 일 때만 열린다.
#   GET  /api/kakao/free-trial  → {"state":"open|used|off","hasEmail":bool,"order":{status,openPath}}
#   POST /api/kakao/free-trial  {"code","email"} → 무료 주문(amount=0 · status=paid · screen_status=queued)
#   · 1인 1회: free_trials(user_id PK · kakao_id UNIQUE) INSERT 원자적 잠금
#   · 일일 상한 없음 · 쿠폰 없음 · Option A(2026-12-30): 다섯 갈래 모두 무료 — 임신·육아(baby)는 동의 시각이 있을 때만
#   · 이메일 원문은 응답·로그·이벤트에 싣지 않는다(hasEmail 만)
#   · 생성 실패(screen_status=failed) 시 free_trials 행을 지워 다시 시도 가능(1회 미차감)
# ---------------------------------------------------------------------------
_FT_EMAIL_RE = re.compile(r"^[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}$")
_FT_TOPICS = ("love", "work", "wealth", "relation", "baby")   # Option A: baby 포함 5갈래 — baby는 sensitiveConsentAt 동의 시각 필수
_FT_TRANSIENT = ("Target crashed", "TargetClosedError", "Browser closed", "Browser has been closed")


def _free_trial_clean_email(raw):
    """메일 주소 검증 — 형식·오타 도메인(gmial.com 등)이면 None. 통과하면 정규화 값."""
    s = str(raw or "").strip().lower()
    if not s or len(s) > 254 or ".." in s or not _FT_EMAIL_RE.fullmatch(s):
        return None
    try:
        e = latpeed.normalize_email(s)
        if not e or e != s:
            return None
        if latpeed.detect_email_typo(e):
            return None
    except Exception:
        return None
    return e


def _mail_state(o) -> str:
    """주문 응답용 메일 발송 상태 — "sent" | "failed" | "pending".

    v5/v6 화면 `done()` 은 `mail === "sent"` 일 때만 「메일로도 보내 드렸어요」를 띄운다.
    email_status(sent|failed|not_configured|queued|sending|pending_review|none)를 3값으로 접는다.
    """
    st = str((o or {}).get("email_status") or "none").strip().lower()
    if st == "sent":
        return "sent"
    if st in ("failed", "not_configured"):
        return "failed"
    return "pending"


def _free_order_view(o):
    """무료 주문 → {"status":"queued|ready|failed","openPath":...,"mail":"sent|failed|pending"} / 만료·파기면 None."""
    if not o:
        return None
    token = o["order_token"]
    if o.get("purged_at") or is_expired(o):
        return None
    mail = _mail_state(o)
    if o.get("status") != "paid":
        return {"status": "failed", "openPath": None, "mail": mail}
    ss = o.get("screen_status") or "none"
    if ss == "ready":
        return {"status": "ready", "openPath": f"/report/{token}/screen", "mail": mail}
    if ss == "failed":
        # Chromium 일시 오류로 1회 자동 재시도가 걸린 순간이면 실패로 보지 않는다
        if int(o.get("screen_attempts") or 0) <= 1 and any(m in str(o.get("screen_error") or "") for m in _FT_TRANSIENT):
            return {"status": "queued", "openPath": None, "mail": mail}
        return {"status": "failed", "openPath": None, "mail": mail}
    return {"status": "queued", "openPath": None, "mail": mail}


def _no_store_json(payload, status: int = 200):
    resp = jsonify(payload)
    resp.status_code = status
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["Pragma"] = "no-cache"
    return resp


# ---------------------------------------------------------------------------
# 앱
# ---------------------------------------------------------------------------
def create_app() -> Flask:
    db.init_db()
    app = Flask(__name__, template_folder="templates", static_folder=str(config.BASE_DIR / "static"), static_url_path="/static")
    app.json.ensure_ascii = False
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024
    app.json.sort_keys = False
    allowed_origins = [o.strip().rstrip("/") for o in config.env("ALLOWED_ORIGINS", "").split(",") if o.strip()]

    @app.after_request
    def _cors(resp):
        origin = (request.headers.get("Origin") or "").rstrip("/")
        if origin and origin in allowed_origins:
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Vary"] = "Origin"
            # 2026-12-26 카카오 로그인·보관함(몽실): PUT/DELETE(/api/auth/profile/birth) + 쿠키(credentials) 허용
            resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Idempotency-Key"
            resp.headers["Access-Control-Allow-Credentials"] = "true"
            resp.headers["Access-Control-Max-Age"] = "600"
        return resp

    @app.before_request
    def _gate_checkout_ui():
        # 2026-12-22 fix58 — 테스트 체크아웃 페이지(/ , /checkout, /static/checkout.html)는
        # ENABLE_MOCK_CHECKOUT_UI=true 일 때만 연다. 기본 false → 손님 경로는 404로 차단.
        if request.path in ("/", "/checkout", "/static/checkout.html") and not config.mock_checkout_ui_enabled():
            return render_template("checkout_disabled.html", contact_email=config.CONTACT_EMAIL), 404

    # ---------- 공개 설정 ----------
    @app.get("/healthz")
    def healthz():
        return jsonify({"ok": True, "mode": config.portone_mode()})

    @app.get("/api/config")
    def api_config():
        return jsonify(config.public_config())

    # ---------- 풀이 번호 — 입력값 24시간 임시 보관 (2026-12-23 fix84) ----------
    @app.post("/api/drafts")
    def api_create_draft():
        """웹에서 이미 입력·검증한 값을 8자리 풀이 번호로 24시간 임시 보관한다.

        요청(JSON): productId(edFxr/nmmWR/gm68X/3yJN5 또는 newyear_990/topic_990/topic_9900/topic_19800),
          name(선택), birth{y,m,d}, lunar, leap, time("HH:MM"|null), unknownTime, city, gender,
          topic, babyStatus(임신·아기), worries[최대 3], statusLabel(선택)
        임신·아기(baby)면 동의 창을 거친 뒤에만 이 요청이 오므로 draft_codes.sensitive_consent_at 에 그 시각을 남긴다(fix90).
        응답: {"code": "ABCD2345", "expiresAt": "..."}
        이메일은 받지 않는다(래피드 payment.email 사용). 로그에는 사유 코드만 남긴다(PII 0).
        """
        log = logging.getLogger("drafts")
        limit = config.draft_max_body_bytes()
        if request.content_length is not None and request.content_length > limit:
            return _error("PAYLOAD_TOO_LARGE", "요청이 너무 큽니다.", 413)
        raw = request.get_data(cache=True) or b""
        if len(raw) > limit:
            return _error("PAYLOAD_TOO_LARGE", "요청이 너무 큽니다.", 413)
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            return _error("INVALID_JSON", "요청 본문을 해석할 수 없습니다.", 400)
        try:
            payload = latpeed.parse_draft_input(body)
        except latpeed.DraftInputError as e:
            log.info("[drafts] rejected: %s", e.code)
            return _error(e.code, e.message, e.http_status)
        # Option A(2026-12-30): 임신·아기(baby)는 동의 창 통과 시각(sensitiveConsentAt)이 없으면 400 —
        #   예전처럼 접수 시각으로 채우지 않는다. 동의 시각이 없는 baby 풀이 번호 자체를 만들지 않는다.
        consent_at = None
        if payload.get("topic") == "baby":
            consent_at = str(payload.pop("sensitiveConsentAt", None) or "").strip() or None
            if not consent_at:
                log.info("[drafts] rejected: SENSITIVE_CONSENT_REQUIRED")
                return _error("SENSITIVE_CONSENT_REQUIRED", "임신·아기 풀이는 동의 창에서 동의하고 계속하기를 눌러 주셔야 해요.", 400)
        created = db.create_draft(
            payload, payload["productId"], ttl_hours=config.draft_ttl_hours(),
            sensitive_consent_at=consent_at,
        )  # fix90: 임신·아기만 동의 창 통과 시각 기록(클라이언트 동의 시각 필수)
        # 2026-12-26 보관함 자동 저장 — 카카오 로그인 세션 쿠키(pj_session)가 유효하면 이 풀이 번호의 주인을 기록한다.
        #   비로그인·세션 없음·오류 → 아무 것도 저장하지 않는다(기존과 100% 동일). 응답 형식도 그대로.
        try:
            from . import auto_library
            auto_library.remember_draft_owner(created["code"], logger=log)
        except Exception as e:
            log.warning("[drafts] auto-library remember skipped: %s", type(e).__name__)
        log.info("[drafts] issued product=%s", payload["productId"])
        return jsonify({"code": created["code"], "expiresAt": created["expiresAt"]})

    # ---------- 카카오 990원 무료 맛보기 (2026-12-31) ----------
    @app.get("/api/kakao/free-trial")
    def api_kakao_free_trial_get():
        from . import kakao_auth
        if not config.free_trial_enabled() or not kakao_auth.is_enabled():
            return _no_store_json({"state": "off"})
        u = kakao_auth.current_user()
        if not u:
            return _no_store_json({"state": "open", "hasEmail": False, "order": None})
        has_email = bool(_free_trial_clean_email(u.get("email")))
        ft = db.get_free_trial(u["id"])
        if not ft:
            # 2026-12-31 P0 (형준님 지시): 연동 해제로 free_trials 는 지워졌지만,
            #   같은 카카오 계정이면 복원 불가 해시(free_trial_hashes)로 재수령을 막는다.
            if db.free_trial_hash_used(db.free_trial_hash(str(u["kakaoId"]))):
                return _no_store_json({"state": "used", "hasEmail": has_email, "order": None})
            return _no_store_json({"state": "open", "hasEmail": has_email, "order": None})
        o = db.get_by_token(ft["order_token"])
        view = _free_order_view(o)
        if view is None:
            # 이미 사용했지만 결과가 30일 지나 사라짐 → 주문 없이 used
            return _no_store_json({"state": "used", "hasEmail": has_email, "order": None})
        if view["status"] == "failed":
            # 생성 실패 → 1회 잔금 풀기(재시도 가능). 이번 응답으로 실패를 한 번만 알려 준다.
            db.release_free_trial(u["id"], ft["order_token"])
            db.add_event(o["order_token"], "free_trial_released", {"reason": "screen_failed"})
            return _no_store_json({"state": "open", "hasEmail": has_email, "order": view})
        return _no_store_json({"state": "used", "hasEmail": has_email, "order": view})

    @app.post("/api/kakao/free-trial")
    def api_kakao_free_trial_post():
        from . import kakao_auth
        if not config.free_trial_enabled() or not kakao_auth.is_enabled():
            return _error("FREE_TRIAL_DISABLED", "지금은 무료 맛보기를 받을 수 없어요.", 403)
        if not kakao_auth.csrf_origin_ok():
            return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
        u = kakao_auth.current_user()
        if not u:
            return _error("LOGIN_REQUIRED", "카카오로 로그인하면 무료 맛보기를 받을 수 있어요.", 401)
        body = _body()

        # ① 이미 받은 사람 — 생성 실패로 남은 행이면 풀고 다시 받게 한다
        ft = db.get_free_trial(u["id"])
        if ft:
            prev = db.get_by_token(ft["order_token"])
            prev_view = _free_order_view(prev)
            if prev_view and prev_view["status"] == "failed":
                db.release_free_trial(u["id"], ft["order_token"])
                db.add_event(prev["order_token"], "free_trial_released", {"reason": "screen_failed"})
            else:
                return _error("ALREADY_USED", "무료 맛보기는 한 번이에요. 보관함에서 다시 볼 수 있어요.", 409, {"state": "used"})

        # ①-b 2026-12-31 P0: 연동 해제 후 다시 로그인한 같은 카카오 계정 — 해시 기록으로 차단
        if db.free_trial_hash_used(db.free_trial_hash(str(u["kakaoId"]))):
            return _error("ALREADY_USED", "무료 맛보기는 한 번이에요. 보관함에서 다시 볼 수 있어요.", 409, {"state": "used"})

        # ② 풀이 번호 — 이 세션의 화면이 만든 8자리 번호(미사용·미만료)
        code = str(body.get("code") or "").strip().upper()
        if not re.fullmatch(r"[A-HJ-NP-Z2-9]{8}", code):
            return _error("DRAFT_INVALID", "풀이 번호를 찾을 수 없어요. 처음 화면에서 다시 시도해 주세요.", 400)
        drow = db.get_draft(code)
        dst = latpeed.draft_status(drow)
        if dst == "expired":
            return _error("DRAFT_CODE_EXPIRED", "시간이 지나 풀이 번호가 만료됐어요. 처음 화면에서 다시 시도해 주세요.", 410)
        if dst == "used":
            return _error("DRAFT_CODE_USED", "이미 사용한 풀이 번호예요. 처음 화면에서 다시 시도해 주세요.", 409)
        if dst != "ok":
            return _error("DRAFT_INVALID", "풀이 번호를 찾을 수 없어요. 처음 화면에서 다시 시도해 주세요.", 400)
        try:
            d = json.loads(drow.get("payload_json") or "{}")
        except Exception:
            return _error("DRAFT_INVALID", "풀이 번호를 찾을 수 없어요. 처음 화면에서 다시 시도해 주세요.", 400)
        if not isinstance(d, dict) or d.get("productId") != "topic_990":
            return _error("FREE_PRODUCT_INVALID", "무료 맛보기는 핵심 한 장(990원) 상품만 받을 수 있어요.", 400)
        topic = str(d.get("topic") or "").strip().lower()
        if topic not in _FT_TOPICS:
            return _error("TOPIC_INVALID", "갈래를 다시 골라 주세요.", 400)
        # Option A(2026-12-30): baby 도 무료 맛보기 허용 — 단 동의 창 통과 시각이 없으면 400 + 무료 1회 미차감.
        #   동의 시각은 풀이 번호(draft_codes.sensitive_consent_at)에 기록된 값이 기준이고,
        #   요청 본문의 sensitiveConsentAt(비어 있지 않은 값)도 함께 받는다.
        consent_at = None
        if topic == "baby":
            consent_at = str(drow.get("sensitive_consent_at") or "").strip() or None
            if not consent_at:
                consent_at = str(body.get("sensitiveConsentAt") or "").strip() or None
            if not consent_at:
                return _error("SENSITIVE_CONSENT_REQUIRED", "임신·아기 풀이는 동의 창에 동의해야 무료로 받을 수 있어요.", 400)

        # ③ 메일 — 빈칸이면 저장된 카카오 메일로 보낸다. 그것도 없으면 EMAIL_INVALID
        raw_email = str(body.get("email") or "").strip()
        if raw_email:
            email = _free_trial_clean_email(raw_email)
        else:
            email = _free_trial_clean_email(u.get("email"))
        if not email:
            return _error("EMAIL_INVALID", "메일 주소를 한 번 더 확인해 주세요.", 400)

        # ④ 주문 필드 — 래피드 풀이 번호 경로(_order_from_draft)와 같은 모양 · amount=0
        b = d.get("birth") or {}
        try:
            y, mo, dd = int(b.get("y")), int(b.get("m")), int(b.get("d"))
        except Exception:
            return _error("DRAFT_INVALID", "생년월일을 찾을 수 없어요. 처음 화면에서 다시 적어 주세요.", 400)
        lunar = bool(d.get("lunar"))
        leap = bool(d.get("leap")) and lunar
        time_val = d.get("time") or None
        unknown_time = bool(d.get("unknownTime")) or not time_val
        city, _city_matched = latpeed.parse_city_text(d.get("city") or "서울")
        gender = latpeed.parse_gender_text(d.get("gender")) or "female"
        status_label = status_note = None
        raw_status = str(d.get("statusLabel") or "").strip()
        if raw_status:
            status_label = latpeed._status_label_for(topic, raw_status)
            if status_label is None:
                return _error("STATUS_UNRECOGNIZED", "상황을 다시 골라 주세요.", 400)
            status_note = latpeed._status_note_for(topic, raw_status)
        questions = latpeed._questions_for(topic, "topic_990", d.get("worries") or [], status_label)
        name = str(d.get("name") or "").strip()[:20] or None
        product = config.PRODUCTS["topic_990"]
        now = db.now_iso()
        order_token = secrets.token_urlsafe(24)
        birth_out = {
            "calendar": "lunar" if lunar else "solar", "y": y, "m": mo, "d": dd,
            "time": time_val, "unknownTime": bool(unknown_time or not time_val),
            "leap": leap, "city": city, "gender": gender,
        }
        payload_hash = _sha({
            "source": "kakao-free-trial", "productId": "topic_990", "amount": 0,
            "topic": topic, "birth": birth_out, "name": name, "statusLabel": status_label,
            "questions": questions, "kakaoId": str(u["kakaoId"]),
        })
        fields = {
            "order_token": order_token,
            "payment_id": "free-" + uuid.uuid4().hex[:24],
            "idempotency_key": "kakao_free:%s:%s" % (str(u["kakaoId"]), uuid.uuid4().hex[:8]),
            "payload_hash": payload_hash,
            "product_id": "topic_990",
            "product_name": product["name"],
            "amount": 0,
            "currency": "KRW",
            "status": "paid",
            "requested_pay_method": "free",
            "paid_method": "free",
            "topic": topic,
            "customer_name": name,
            "birth_json": json.dumps(birth_out, ensure_ascii=False),
            "status_label": status_label,
            "status_note": status_note,
            "sensitive_consent_at": consent_at,
            "draft_code": code,
            "questions_json": json.dumps(questions, ensure_ascii=False),
            "answers_json": None,
            "deliverable_type": product["deliverable"],
            "pdf_status": "none",
            "screen_status": "queued",
            "entry_channel": "kakao_free_trial",
            "utm_source": "kakao",
            "utm_campaign": "kakao_free_990",
            "referrer_host": None,
            "email_to": email,
            "email_status": "queued",
            "created_at": now,
            "updated_at": now,
            "paid_at": now,
        }
        res = db.create_free_trial_order(int(u["id"]), str(u["kakaoId"]), code, fields)
        if res["status"] == "already_used":
            return _error("ALREADY_USED", "무료 맛보기는 한 번이에요. 보관함에서 다시 볼 수 있어요.", 409, {"state": "used"})
        if res["status"] != "ok":
            return _error("DRAFT_CODE_USED", "이미 사용한 풀이 번호예요. 처음 화면에서 다시 시도해 주세요.", 409)
        order = res["order"]
        db.add_event(order_token, "free_trial_created", {
            "productId": "topic_990", "amount": 0, "topic": topic,
            "deliverableType": "screen", "kakaoFree": True,
        })
        # 보관함에 자동 저장(claim_method='kakao_free') — 실패해도 주문 열람은 그대로
        try:
            from . import library_api
            library_api._claim_order_for_user(int(u["id"]), order, "kakao_free", code)
        except Exception as e:
            logging.getLogger("free-trial").warning("[free-trial] library save skipped: %s", type(e).__name__)
        if WORKER:
            WORKER.enqueue(order_token)   # 유료 우선 큐 — amount=0 이라 무료 대기열로 들어간다
        view = _free_order_view(db.get_by_token(order_token)) or {"status": "queued", "openPath": None, "mail": "pending"}
        return _no_store_json({"ok": True, "state": "used", "order": view}), 200

    # ---------- 주문 생성 ----------
    @app.post("/api/orders")
    def api_create_order():
        body = _body()
        idem = (body.get("idempotencyKey") or body.get("idempotency_key") or request.headers.get("Idempotency-Key") or "").strip()
        if not idem:
            return _error("IDEMPOTENCY_KEY_REQUIRED", "idempotencyKey(또는 Idempotency-Key 헤더)가 필요합니다.", 400)
        if len(idem) > 200:
            return _error("IDEMPOTENCY_KEY_TOO_LONG", "idempotencyKey가 너무 깁니다.", 400)
        product_id = str(body.get("productId") or body.get("product_id") or "").strip()
        product = config.PRODUCTS.get(product_id)
        if not product:
            return _error("UNKNOWN_PRODUCT", "없는 상품입니다.", 400)
        try:
            pay_method = parse_pay_method(body.get("payMethod") or body.get("pay_method") or body.get("method"))
            dream = None
            if product["kind"] == "newyear":
                topic = "newyear"
                questions = parse_questions(product, [])
            elif product["kind"] == "dream":
                topic = "dream"
                questions = parse_questions(product, [])
                dream = parse_dream(body)
            else:
                topic = str(body.get("topic") or "").strip().lower()
                if topic not in config.ALLOWED_TOPICS:
                    raise InputError("topic은 love·work·baby·wealth·relation 중 하나여야 합니다.")
                questions = parse_questions(product, body.get("questions"))
            birth = parse_birth(body.get("birth"))
            name = str(body.get("customerName") or body.get("name") or "").strip()[:20] or None
            status_label = body.get("statusLabel", body.get("status"))
            if status_label is not None:
                status_label = str(status_label).strip()[:60] or None
            answers = body.get("answers")
            if answers is not None and not isinstance(answers, list):
                raise InputError("answers는 배열이어야 합니다.")
            if answers:
                answers = [str(a) for a in answers][:3]
        except InputError as e:
            return _error("INVALID_INPUT", str(e), 400)

        payload_hash = _sha({
            "productId": product_id, "payMethod": pay_method, "topic": topic,
            "questions": questions, "birth": birth, "customerName": name, "statusLabel": status_label,
            "dream": dream,
        })
        # 유입경로(광고·검색·직접) 추적 — 멱등성 해시(payload_hash)에는 넣지 않는다(재시도 시 409 방지)
        entry = parse_entry(body)

        existing = db.get_by_idempotency(idem)
        if existing:
            if existing["payload_hash"] != payload_hash:
                return _error("IDEMPOTENCY_KEY_REUSED", "같은 idempotencyKey로 다른 주문 내용을 보낼 수 없습니다.", 409)
            resp = jsonify({"order": public_order(existing), "idempotentReplay": True})
            resp.status_code = 200
            resp.headers["Idempotent-Replayed"] = "true"
            return resp

        now = db.now_iso()
        fields = {
            "order_token": secrets.token_urlsafe(24),
            "payment_id": "pj-" + uuid.uuid4().hex[:24],
            "idempotency_key": idem,
            "payload_hash": payload_hash,
            "product_id": product_id,
            "product_name": product["name"],
            "amount": int(product["price"]),          # 서버 가격이 기준
            "currency": "KRW",
            "status": "pending",
            "requested_pay_method": pay_method,
            "topic": topic,
            "customer_name": name,
            "birth_json": json.dumps(birth, ensure_ascii=False),
            "status_label": status_label,
            "questions_json": json.dumps(questions, ensure_ascii=False),
            "answers_json": json.dumps(answers, ensure_ascii=False) if answers else None,
            "dream_json": json.dumps(dream, ensure_ascii=False) if dream else None,
            "deliverable_type": product["deliverable"],
            "pdf_status": "none",
            "screen_status": "none",
            "entry_channel": entry["entry_channel"],
            "utm_source": entry["utm_source"],
            "utm_campaign": entry["utm_campaign"],
            "referrer_host": entry["referrer_host"],
            "created_at": now,
            "updated_at": now,
        }
        order = db.create_order(fields)
        db.add_event(order["order_token"], "order_created", {
            "productId": product_id, "amount": order["amount"], "payMethod": pay_method,
            "topic": topic, "deliverableType": product["deliverable"],
            "clientAmountIgnored": body.get("amount"),
        })
        return jsonify({"order": public_order(order)}), 201

    @app.get("/api/orders/<token>")
    def api_get_order(token):
        o = db.get_by_token(token)
        if not o:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if is_expired(o):
            return _error("REPORT_EXPIRED", "보관 기간이 지나 삭제된 주문입니다.", 410,
                          {"expired": True, "orderToken": token, "purgedAt": o.get("purged_at")})
        return jsonify({"order": public_order(o)})

    @app.get("/api/orders/<token>/events")
    def api_order_events(token):
        o = db.get_by_token(token)
        if not o:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        return jsonify({"orderToken": token, "events": db.list_events(token)})

    # ---------- 결제 완료(서버 검증) ----------
    def _enqueue_deliverable(order):
        """결제 완료 후 결과물 생성 큐에 넣는다(PDF는 pdf_status, 990화면은 screen_status)."""
        token = order["order_token"]
        if _deliverable(order) == "screen":
            if (order.get("screen_status") or "none") == "none":
                db.enqueue_screen(token, only_if_status="none")
                if WORKER:
                    WORKER.enqueue(token)
        else:
            if order["pdf_status"] == "none":
                db.enqueue_pdf(token, only_if_status="none")
                if WORKER:
                    WORKER.enqueue(token)

    def _verify_and_apply(order, payment, source):
        ok, code, msg, paid_method = portone.verify_payment_for_order(order, payment)
        if not ok:
            if code == "PAYMENT_FAILED":
                db.update_order(order["order_token"], status="failed", fail_code=code, fail_reason=msg)
                db.add_event(order["order_token"], "payment_failed", {"source": source, "code": code, "message": msg})
                db.record_payment_stat(order["order_token"], "failed", fail_code=code)
                return "failed", code, msg
            if code == "PAYMENT_CANCELLED":
                db.update_order(order["order_token"], status="cancelled", cancelled_at=db.now_iso(),
                                fail_code=code, fail_reason=msg)
                db.add_event(order["order_token"], "payment_cancelled", {"source": source, "code": code})
                db.record_payment_stat(order["order_token"], "cancelled", fail_code=code)
                return "failed", code, msg
            if code == "PAYMENT_NOT_COMPLETED":
                db.add_event(order["order_token"], "payment_not_completed", {"source": source, "code": code, "message": msg})
                return "pending", code, msg
            # 금액·수단·통화 위변조 의심 → 실패로 기록하고 절대 결과물을 만들지 않는다
            db.update_order(order["order_token"], status="failed", fail_code=code, fail_reason=msg)
            db.add_event(order["order_token"], "payment_rejected", {"source": source, "code": code, "message": msg})
            db.record_payment_stat(order["order_token"], "failed", fail_code=code)
            return "rejected", code, msg

        now = db.now_iso()
        if order["status"] == "paid":
            # 이미 처리됨(멱등) — 결과물이 아직 시작 전이면 큐에 넣는다
            db.record_payment_stat(order["order_token"], "paid")  # 중복은 UNIQUE로 무시됨
            _enqueue_deliverable(order)
            return "paid", None, None

        if order["status"] in ("refunded", "cancelled"):
            return "rejected", "ORDER_CLOSED", "이미 취소·환불된 주문입니다."

        if _deliverable(order) == "screen":
            db.update_order(order["order_token"], status="paid", paid_at=now, paid_method=paid_method,
                            fail_code=None, fail_reason=None, screen_status="queued")
        else:
            db.update_order(order["order_token"], status="paid", paid_at=now, paid_method=paid_method,
                            fail_code=None, fail_reason=None, pdf_status="queued")
        db.add_event(order["order_token"], "payment_verified", {
            "source": source, "amount": (payment.get("amount") or {}).get("total"),
            "currency": payment.get("currency"), "paidMethod": paid_method,
            "transactionId": payment.get("transactionId"),
            "channelType": (payment.get("channel") or {}).get("type"),
            "deliverableType": _deliverable(order),
        })
        db.record_payment_stat(order["order_token"], "paid")
        if WORKER:
            WORKER.enqueue(order["order_token"])
        return "paid", None, None

    @app.post("/api/payments/complete")
    def api_payment_complete():
        body = _body()
        payment_id = str(body.get("paymentId") or body.get("payment_id") or body.get("merchantUid") or "").strip()
        if not payment_id:
            return _error("PAYMENT_ID_REQUIRED", "paymentId가 필요합니다.", 400)
        order = db.get_by_payment_id(payment_id)
        if not order:
            return _error("ORDER_NOT_FOUND", "결제 ID에 해당하는 주문이 없습니다.", 404)
        if order["status"] == "paid":
            db.record_payment_stat(order["order_token"], "paid")  # 중복은 UNIQUE로 무시됨
            _enqueue_deliverable(order)
            return jsonify({"order": public_order(db.get_by_token(order["order_token"])), "alreadyProcessed": True})
        if order["status"] == "refunded":
            return _error("ORDER_REFUNDED", "이미 환불된 주문입니다.", 409, {"order": public_order(order)})

        try:
            payment = portone.fetch_payment(payment_id)
        except portone.PortOneError as e:
            return _error(e.code, e.message, e.http_status)

        state, code, msg = _verify_and_apply(order, payment, "complete")
        fresh = db.get_by_token(order["order_token"])
        if state == "paid":
            return jsonify({"order": public_order(fresh)})
        if state == "pending":
            return _error(code, msg, 409, {"order": public_order(fresh)})
        if code == "PAYMENT_FAILED":
            return _error(code, msg, 402, {"order": public_order(fresh)})
        if code == "PAYMENT_CANCELLED":
            return _error(code, msg, 402, {"order": public_order(fresh)})
        return _error(code, msg, 400, {"order": public_order(fresh)})

    @app.post("/api/payments/fail")
    def api_payment_fail():
        body = _body()
        payment_id = str(body.get("paymentId") or "").strip()
        order = db.get_by_payment_id(payment_id) if payment_id else None
        if not order:
            return _error("ORDER_NOT_FOUND", "결제 ID에 해당하는 주문이 없습니다.", 404)
        if order["status"] == "pending":
            code = str(body.get("code") or "PAYMENT_WINDOW_CLOSED")[:60]
            msg = str(body.get("message") or "결제창이 닫혔거나 결제가 취소되었습니다.")[:200]
            db.update_order(order["order_token"], status="failed", fail_code=code, fail_reason=msg)
            db.add_event(order["order_token"], "payment_failed", {"source": "client", "code": code, "message": msg})
            db.record_payment_stat(order["order_token"], "failed", fail_code=code)
        return jsonify({"order": public_order(db.get_by_token(order["order_token"]))})

    # ---------- PortOne 웹훅 ----------
    @app.post("/api/webhooks/portone")
    def api_webhook_portone():
        raw = request.get_data(as_text=True)
        secret = config.env("PORTONE_WEBHOOK_SECRET")
        headers = {k: v for k, v in request.headers.items()}
        if secret:
            if not portone.verify_webhook_signature(secret, raw, headers):
                return _error("INVALID_WEBHOOK_SIGNATURE", "웹훅 서명이 올바르지 않습니다.", 401)
        elif config.portone_mode() != "mock":
            return _error("WEBHOOK_SECRET_MISSING", "PORTONE_WEBHOOK_SECRET 환경변수가 필요합니다.", 500)
        try:
            event = json.loads(raw or "{}")
        except Exception:
            return _error("INVALID_JSON", "웹훅 본문을 해석할 수 없습니다.", 400)
        etype = str(event.get("type") or "")
        data = event.get("data") or {}
        payment_id = str(data.get("paymentId") or data.get("payment_id") or "")
        webhook_id = (request.headers.get("webhook-id") or event.get("id") or
                      hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32])
        if not payment_id:
            return jsonify({"ok": True, "ignored": "no_payment_id", "type": etype})
        if not db.record_webhook(webhook_id, etype, payment_id, "received"):
            return jsonify({"ok": True, "duplicate": True, "type": etype})
        order = db.get_by_payment_id(payment_id)
        if not order:
            return jsonify({"ok": True, "ignored": "unknown_order", "type": etype})
        token = order["order_token"]

        if etype == "Transaction.Paid":
            if order["status"] == "paid":
                db.record_payment_stat(token, "paid")  # 중복은 UNIQUE로 무시됨
                _enqueue_deliverable(order)
                db.add_event(token, "webhook_paid_already", {"webhookId": webhook_id})
                return jsonify({"ok": True, "alreadyPaid": True})
            try:
                payment = portone.fetch_payment(payment_id)
            except portone.PortOneError as e:
                # 웹훅을 받았어도 실제 결제 조회가 안 되면 실패 응답 → PortOne이 재시도
                return _error("PAYMENT_FETCH_FAILED", e.message, 500)
            state, code, msg = _verify_and_apply(order, payment, "webhook")
            return jsonify({"ok": True, "state": state, "code": code})

        if etype == "Transaction.Failed":
            reason = (data.get("failure") or {}).get("reason") or data.get("failureReason") or "웹훅 Transaction.Failed"
            if order["status"] in ("pending", "failed"):
                db.update_order(token, status="failed", fail_code="PAYMENT_FAILED", fail_reason=str(reason)[:200])
                db.add_event(token, "webhook_failed", {"webhookId": webhook_id, "reason": str(reason)[:200]})
                db.record_payment_stat(token, "failed", fail_code="PAYMENT_FAILED")
            return jsonify({"ok": True, "state": "failed"})

        if etype == "Transaction.Cancelled":
            cid = data.get("cancellationId")
            now = db.now_iso()
            if order["status"] in ("paid", "refunded"):
                db.update_order(token, status="refunded", refunded_at=order.get("refunded_at") or now,
                                refund_reason=order.get("refund_reason") or "PG 취소 웹훅", cancellation_id=cid)
                db.add_event(token, "webhook_cancelled", {"webhookId": webhook_id, "cancellationId": cid})
                db.record_payment_stat(token, "refunded")
            elif order["status"] == "pending":
                db.update_order(token, status="cancelled", cancelled_at=now, cancellation_id=cid)
                db.add_event(token, "webhook_cancelled", {"webhookId": webhook_id, "cancellationId": cid})
                db.record_payment_stat(token, "cancelled")
            return jsonify({"ok": True, "state": "cancelled"})

        if etype == "Transaction.PartialCancelled":
            db.add_event(token, "webhook_partial_cancelled", {"webhookId": webhook_id, "cancellationId": data.get("cancellationId")})
            return jsonify({"ok": True, "state": "partial_cancelled"})

        db.add_event(token, "webhook_ignored", {"webhookId": webhook_id, "type": etype})
        return jsonify({"ok": True, "ignored": etype})

    # ---------- 래피드(Latpeed) 결제 완료 웹훅 ----------
    @app.post("/api/latpeed/webhook")
    def api_latpeed_webhook():
        """래피드 결제 완료 → 주문 생성(paid) → 워커 큐에 넣고 5초 안에 200 응답.

        - ?secret=<LATPEED_WEBHOOK_SECRET> 상수시간 비교(불일치 403)
        - status == SUCCESS 만 처리, 그 외는 200 ignored
        - 처리 실패(예외) → 500 (래피드가 재발송할 수 있도록)
        - ?dry_run=1 은 저장 없이 해석 결과(존재 여부)만 반환(개인정보 값 없음)
        """
        log = logging.getLogger("latpeed-webhook")
        expected = config.latpeed_webhook_secret()
        if not expected:
            return _error("LATPEED_WEBHOOK_NOT_CONFIGURED", "래피드 웹훅이 아직 설정되지 않았습니다.", 503)
        provided = (request.args.get("secret") or request.headers.get("X-Latpeed-Secret") or "").strip()
        if not latpeed.verify_secret(expected, provided):
            log.warning("[latpeed] rejected: invalid secret")
            return _error("INVALID_WEBHOOK_SECRET", "웹훅 비밀 토큰이 올바르지 않습니다.", 403)
        raw = request.get_data(as_text=True)
        try:
            payload = json.loads(raw or "{}")
        except Exception:
            return _error("INVALID_JSON", "웹훅 본문을 해석할 수 없습니다.", 400)
        headers = {k: v for k, v in request.headers.items()}

        if (request.args.get("dry_run") or "").lower() in ("1", "true", "yes"):
            try:
                info = latpeed.inspect_payload(payload)
            except latpeed.PermanentError as e:
                latpeed.notify_unprocessable(payload, headers, raw, e.code, 422)
                return _error(e.code, "웹훅 페이로드를 해석할 수 없습니다.", 422)
            return jsonify({"ok": True, "dryRun": True, **info})

        try:
            res = latpeed.create_order_from_payload(payload, headers, raw)
        except latpeed.PermanentError as e:
            if e.code == "NOT_SUCCESS":
                return jsonify({"ok": True, "ignored": "status"})
            if e.code == "UNSUPPORTED_TYPE":
                return jsonify({"ok": True, "ignored": "type"})
            log.warning("[latpeed] unprocessable: %s", e.code)
            latpeed.notify_unprocessable(payload, headers, raw, e.code, e.http_status)
            return _error(e.code, "웹훅 페이로드를 처리할 수 없습니다.", e.http_status)
        except Exception as e:  # 어떤 예외든 500 → 래피드가 다시 보낼 수 있다
            log.exception("[latpeed] processing failed: %s", type(e).__name__)
            return _error("LATPEED_PROCESSING_FAILED", "처리 중 오류가 발생했습니다. 다시 보내 주세요.", 500)

        order = res["order"]
        body = {"ok": True, "productId": order["product_id"],
                "status": "queued" if res["created"] else "already_received"}
        if not res["created"]:
            body["duplicate"] = True
        return jsonify(body)

    # ---------- PDF 재시도 / 무료 재생성 ----------
    @app.post("/api/orders/<token>/retry")
    def api_order_retry(token):
        order = db.get_by_token(token)
        if not order:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if order["status"] != "paid":
            return _error("ORDER_NOT_PAID", "결제 완료된 주문만 다시 만들 수 있습니다.", 409,
                          {"order": public_order(order)})
        if is_expired(order):
            return _error("REPORT_EXPIRED", "보관 기간이 지나 삭제된 주문입니다.", 410)
        if _deliverable(order) == "screen":
            ss = order.get("screen_status") or "none"
            if ss == "ready":
                return _error("ALREADY_READY", "화면이 이미 준비되어 있습니다.", 409, {"order": public_order(order)})
            if ss in ("queued", "processing"):
                return jsonify({"order": public_order(order), "alreadyQueued": True}), 202
            changed = db.enqueue_screen(token, only_if_status=ss)
            if changed and WORKER:
                db.add_event(token, "screen_retry_requested", {"prevStatus": ss, "attempt": (order.get("screen_attempts") or 0) + 1})
                WORKER.enqueue(token)
            return jsonify({"order": public_order(db.get_by_token(token))}), 202
        if order["pdf_status"] == "ready":
            return _error("ALREADY_READY", "PDF가 이미 준비되어 있습니다.", 409, {"order": public_order(order)})
        if order["pdf_status"] in ("queued", "processing"):
            return jsonify({"order": public_order(order), "alreadyQueued": True}), 202
        changed = db.enqueue_pdf(token, only_if_status=order["pdf_status"])
        if changed and WORKER:
            db.add_event(token, "pdf_retry_requested", {"prevStatus": order["pdf_status"], "attempt": order["pdf_attempts"] + 1})
            WORKER.enqueue(token)
        return jsonify({"order": public_order(db.get_by_token(token))}), 202

    @app.post("/api/orders/<token>/regenerate")
    def api_order_regenerate(token):
        # 2026-12-31 형준님 지시 — 입력 오류 무료 재생성(1회) 기능 종료. 악용 방지: 기본 차단(REGEN_ENABLED=0).
        #   이미 결제한 고객의 생성 실패는 /api/orders/<token>/retry 및 관리자 수동 처리로 남긴다.
        if not config.regen_enabled():
            return _error("REGENERATION_DISABLED", "입력 오류 무료 재생성은 종료되었어요. 처음 화면에서 다시 신청해 주세요. 도움이 필요하면 문의 주세요.", 403)
        order = db.get_by_token(token)
        if not order:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if order["status"] != "paid":
            return _error("ORDER_NOT_PAID", "결제 완료된 주문만 재생성할 수 있습니다.", 409)
        if is_expired(order):
            return _error("REPORT_EXPIRED", "보관 기간이 지나 삭제된 주문입니다.", 410)
        if order["regen_count"] >= config.free_regenerations():
            return _error("FREE_REGENERATION_EXHAUSTED",
                          f"무료 재생성은 {config.free_regenerations()}회까지 가능합니다. 추가 문의는 환불/고객센터로 부탁드려요.", 409)
        body = _body()
        fix = body.get("corrected") or body.get("fix") or {}
        if not isinstance(fix, dict):
            return _error("INVALID_INPUT", "corrected 값이 올바르지 않습니다.", 400)
        product = config.PRODUCTS[order["product_id"]]
        try:
            old_birth = json.loads(order["birth_json"] or "{}")
            birth = parse_birth(fix.get("birth") or old_birth)
            questions = json.loads(order["questions_json"] or "[]")
            if product["questions"] > 0 and fix.get("questions") is not None:
                questions = parse_questions(product, fix.get("questions"))
            name = fix.get("customerName", fix.get("name", order["customer_name"]))
            name = (str(name).strip()[:20] or None) if name is not None else None
            status_label = fix.get("statusLabel", order["status_label"])
            if status_label is not None:
                status_label = str(status_label).strip()[:60] or None
        except InputError as e:
            return _error("INVALID_INPUT", str(e), 400)

        # ---- 무료 재생성 1회 악용 방지 ----
        # ① PDF 다운로드 전(download_count == 0) 이거나
        # ② 이름 동일 + 생년월일/시각 오타 수준(작은 차이)만 허용.
        # 그 외(다른 사람 사주로 바꿔치기·토픽 변경·질문 변경)는 403 거절.
        deliverable = _deliverable(order)
        download_count = int(order.get("download_count") or 0)
        pre_download = (deliverable == "pdf" and download_count == 0)
        topic_fix = fix.get("topic")
        if topic_fix is not None and str(topic_fix).strip().lower() != (order.get("topic") or ""):
            db.add_event(token, "free_regeneration_rejected", {"reason": "topic_changed"})
            return _error("REGENERATION_NOT_ALLOWED", "무료 재생성은 토픽을 바꿀 수 없어요. 다른 주제는 새로 구매해 주세요.", 403)
        if not pre_download:
            old_questions = json.loads(order["questions_json"] or "[]")
            same_name = _same_name(order.get("customer_name"), name)
            minor_birth = _minor_birth_change(old_birth, birth)
            same_questions = (questions == old_questions)
            if not (same_name and minor_birth and same_questions):
                db.add_event(token, "free_regeneration_rejected", {
                    "reason": "abuse_guard", "deliverableType": deliverable,
                    "downloadCount": download_count, "sameName": same_name,
                    "minorBirth": minor_birth, "sameQuestions": same_questions,
                })
                return _error("REGENERATION_NOT_ALLOWED",
                              "무료 재생성은 받기 전이거나 이름·생년월일·시각의 단순 오타 수준 정정만 가능해요. 다른 분의 사주로 바꾸려면 새로 구매해 주세요.", 403)
        guard_mode = "pre_download" if pre_download else "typo_level"
        reason = str(body.get("reason") or "입력 오류 정정(무료 재생성 1회)")[:200]
        common = dict(customer_name=name, birth_json=json.dumps(birth, ensure_ascii=False),
                      questions_json=json.dumps(questions, ensure_ascii=False), status_label=status_label,
                      answers_json=None, regen_count=order["regen_count"] + 1)
        if deliverable == "screen":
            db.update_order(token, **common, screen_status="queued", screen_error=None, screen_json=None)
        else:
            db.update_order(token, **common, pdf_status="queued", pdf_error=None, pdf_bytes=None, pdf_pages=None)
        db.add_event(token, "free_regeneration", {
            "reason": reason, "regenCount": order["regen_count"] + 1,
            "correctedFields": sorted(fix.keys()) or ["birth"],
            "allowedBy": guard_mode, "downloadCount": download_count,
        })
        if WORKER:
            WORKER.enqueue(token)
        return jsonify({"order": public_order(db.get_by_token(token))}), 202

    # ---------- 다시 찾기 (주문번호 + 생년월일 + 결제수단 3요소) ----------
    @app.post("/api/orders/lookup")
    def api_order_lookup():
        body = _body()
        order_id = str(body.get("orderId") or body.get("paymentId") or body.get("merchantUid") or "").strip()
        pay_method = str(body.get("payMethod") or body.get("pay_method") or "").strip().lower()
        b = body.get("birth")
        if not order_id or not pay_method or not isinstance(b, dict):
            return _error("INVALID_INPUT", "주문번호(orderId)·생년월일(birth)·결제수단(payMethod)을 모두 넣어 주세요.", 400)
        not_found = _error("LOOKUP_NOT_FOUND", "주문 정보가 일치하지 않습니다. 주문번호·생년월일·결제수단을 확인해 주세요.", 404)
        if pay_method not in config.ALLOWED_PAY_METHODS:
            return not_found
        try:
            y = int(b.get("y", b.get("year")))
            m = int(b.get("m", b.get("month")))
            d = int(b.get("d", b.get("day")))
        except Exception:
            return not_found
        order = db.get_by_payment_id(order_id)
        if not order or order["status"] != "paid":
            return not_found
        if is_expired(order):
            return _error("REPORT_EXPIRED", "보관 기간이 지나 삭제된 주문입니다.", 410)
        try:
            ob = json.loads(order["birth_json"] or "{}")
            birth_ok = (int(ob.get("y", -1)), int(ob.get("m", -1)), int(ob.get("d", -1))) == (y, m, d)
        except Exception:
            birth_ok = False
        paid_method = order.get("paid_method") or order.get("requested_pay_method")
        method_ok = (paid_method == pay_method and order.get("requested_pay_method") == pay_method)
        if not (birth_ok and method_ok):
            return not_found
        db.add_event(order["order_token"], "lookup_success", {"payMethod": pay_method})
        po = public_order(db.get_by_token(order["order_token"]))
        return jsonify({"found": True, "reportUrl": po["reportUrl"], "order": po})

    # ---------- 풀이 번호로 결과 바로 보기 (2026-12-23 fix92) ----------
    # IP당 60초 안에 LOOKUP_RATE_LIMIT_PER_MIN(기본 60)회. 8자리 번호(32^8 = 2^40) 무작위 대입 방지.
    _lookup_hits = {}
    _lookup_lock = threading.Lock()

    def _lookup_client_key() -> str:
        # nginx 가 넣는 X-Real-IP 우선(클라이언트 위조 불가), 없으면 XFF 마지막, 없으면 remote_addr
        rip = (request.headers.get("X-Real-IP") or "").strip()
        if rip:
            return rip
        xff = [p.strip() for p in (request.headers.get("X-Forwarded-For") or "").split(",") if p.strip()]
        if xff:
            return xff[-1]
        return request.remote_addr or "unknown"

    def _lookup_rate_ok():
        limit = config.lookup_rate_limit_per_min()
        now = time.time()
        key = _lookup_client_key()
        with _lookup_lock:
            arr = [t for t in _lookup_hits.get(key, []) if now - t < 60.0]
            if len(arr) >= limit:
                _lookup_hits[key] = arr
                wait = int(60.0 - (now - arr[0])) if arr else 1
                return False, max(1, wait)
            arr.append(now)
            _lookup_hits[key] = arr
            if len(_lookup_hits) > 5000:      # 오래 쉬는 IP 키 정리(메모리 누수 방지)
                for k in [k for k, v in _lookup_hits.items() if not v or now - v[-1] > 120.0]:
                    _lookup_hits.pop(k, None)
            return True, 0

    def _lookup_response(raw_code, open_now: bool = False):
        code = latpeed.normalize_draft_code(raw_code)
        if not code:
            return _error("INVALID_CODE", "번호를 다시 확인해 주세요.", 400)
        allowed, retry_after = _lookup_rate_ok()
        if not allowed:
            resp = jsonify({"error": {"code": "RATE_LIMITED", "message": "잠시 후 다시 시도해 주세요."}})
            resp.status_code = 429
            resp.headers["Retry-After"] = str(retry_after)
            return resp
        # ① 주문의 draft_code(신규 주문) ② draft_codes.order_token(기존 주문 호환) 순으로 찾는다.
        order = db.get_by_draft_code(code)
        if not order:
            draft = db.get_draft(code)
            if draft:
                linked = draft.get("order_token")
                if linked:
                    order = db.get_by_token(linked)
                elif latpeed.draft_status(draft) == "ok":
                    return jsonify(_pending_draft_result(code))
        if not order:
            return _error("LOOKUP_NOT_FOUND", "번호를 다시 확인해 주세요.", 404)
        if is_expired(order):
            return _error("REPORT_EXPIRED", "보관 기간이 지난 주문입니다.", 410)
        return jsonify(_lookup_order_result(order, code, open_now=open_now))

    @app.post("/api/latpeed/lookup")
    def api_latpeed_lookup():
        """8자리 풀이 번호로 결제 완료 주문의 상태·결과 URL을 돌려준다(2026-12-23 fix92).

        요청(JSON): {"code": "ABCD2345", "open": 0|1}
          - code: 대소문자 무시 · 공백/하이픈 제거
          - open=1: 결과가 준비됐으면 first_opened_at 을 지금 시각으로 1회 기록
        응답: state(ready|generating|pending|failed|refunded|expired) · screenUrl · pdfUrl · resultUrl
              · emailMasked · emailSent · firstOpenedAt · message
        """
        body = _body()
        code = body.get("code") or body.get("draftCode") or body.get("draft_code")
        return _lookup_response(code, _is_open_flag(body.get("open")))

    @app.get("/api/latpeed/result")
    def api_latpeed_result():
        """GET /api/latpeed/result?code=XXXXXXXX&open=1 — POST /api/latpeed/lookup 과 동일."""
        code = request.args.get("code") or request.args.get("draftCode")
        return _lookup_response(code, _is_open_flag(request.args.get("open")))

    # ---------- 취소 / 환불 ----------
    @app.post("/api/orders/<token>/cancel")
    def api_order_cancel(token):
        order = db.get_by_token(token)
        if not order:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if order["status"] == "cancelled":
            return jsonify({"order": public_order(order)})
        if order["status"] not in ("pending", "failed"):
            return _error("CANNOT_CANCEL", "미결제·실패 주문만 취소할 수 있습니다. 결제 완료 주문은 환불을 이용해 주세요.", 409,
                          {"order": public_order(order)})
        db.update_order(token, status="cancelled", cancelled_at=db.now_iso())
        db.add_event(token, "cancelled", {"prevStatus": order["status"]})
        db.record_payment_stat(token, "cancelled")
        return jsonify({"order": public_order(db.get_by_token(token))})

    @app.post("/api/orders/<token>/refund")
    def api_order_refund(token):
        order = db.get_by_token(token)
        if not order:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if order["status"] == "refunded":
            db.record_payment_stat(token, "refunded")  # 중복은 UNIQUE로 무시됨
            return jsonify({"order": public_order(order), "alreadyRefunded": True})
        if order["status"] != "paid":
            return _error("NOT_PAID", "결제 완료된 주문만 환불할 수 있습니다.", 409, {"order": public_order(order)})
        # fix93: 보내 드린(열람·다운로드 포함) 맞춤 리포트는 마음이 바뀐 환불 불가 (규정·약관과 일치 · 2026-12-28 문구 개정)
        if order.get("first_opened_at") or int(order.get("download_count") or 0) > 0:
            return _error("ALREADY_OPENED",
                          "이미 보내 드린 맞춤 리포트는 마음이 바뀌어도 환불할 수 없어요. 오류·미발송 시 ehdxo9518@gmail.com 으로 알려 주세요.",
                          409, {"order": public_order(order)})
        body = _body()
        reason = str(body.get("reason") or "고객 환불 요청")[:200]
        try:
            res = portone.cancel_payment(order["payment_id"], reason)
        except portone.PortOneError as e:
            db.add_event(token, "refund_failed", {"reason": reason, "code": e.code, "message": e.message})
            return _error(e.code, e.message, e.http_status)
        cid = None
        if isinstance(res, dict):
            cid = res.get("id") or res.get("cancellationId")
            if not cid and isinstance(res.get("cancellations"), list) and res["cancellations"]:
                cid = res["cancellations"][-1].get("id")
        now = db.now_iso()
        db.update_order(token, status="refunded", refunded_at=now, refund_reason=reason, cancellation_id=cid)
        db.add_event(token, "refunded", {"reason": reason, "cancellationId": cid,
                                          "pdfStatusAtRefund": order["pdf_status"],
                                          "screenStatusAtRefund": order.get("screen_status"),
                                          "overSla": public_order(order).get("generationFailedOverSla")})
        db.record_payment_stat(token, "refunded")
        return jsonify({"order": public_order(db.get_by_token(token))})

    # ---------- 모의 PG · 테스트용 정리 트리거 (mock 전용) ----------
    @app.post("/api/mock/payments")
    def api_mock_payment():
        if config.portone_mode() != "mock":
            return _error("NOT_FOUND", "모의 결제는 PORTONE_MODE=mock 일 때만 쓸 수 있습니다.", 404)
        body = _body()
        payment_id = str(body.get("paymentId") or "").strip()
        order = db.get_by_payment_id(payment_id) if payment_id else None
        if not order:
            return _error("ORDER_NOT_FOUND", "결제 ID에 해당하는 주문이 없습니다.", 404)
        if order["status"] != "pending":
            return _error("ORDER_NOT_PENDING", f"대기 상태 주문이 아닙니다({order['status']}).", 409)
        outcome = str(body.get("outcome") or "paid").lower()
        amount = body.get("amount", order["amount"])           # 테스트에서 금액 변조 시도 가능
        method = str(body.get("method") or order["requested_pay_method"]).lower()
        provider = body.get("easyPayProvider")
        currency = str(body.get("currency") or "KRW")
        try:
            amount = int(amount)
        except Exception:
            return _error("INVALID_INPUT", "amount는 정수여야 합니다.", 400)
        payload = portone.mock_create_payment(payment_id, outcome, amount, method, currency, provider)
        db.add_event(order["order_token"], "mock_payment_created", {
            "outcome": outcome, "amount": amount, "method": method, "status": payload["status"],
        })
        return jsonify({"ok": True, "paymentId": payment_id, "status": payload["status"],
                        "amount": payload["amount"], "method": payload["method"]}), 201

    @app.post("/api/mock/orders/<token>/backdate")
    def api_mock_backdate(token):
        """테스트 전용: 주문 시각을 과거로 돌린다(만료 파기· 24시간 SLA 검증)."""
        if config.portone_mode() != "mock":
            return _error("NOT_FOUND", "테스트 경로는 PORTONE_MODE=mock 일 때만 쓸 수 있습니다.", 404)
        order = db.get_by_token(token)
        if not order:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        body = _body()
        try:
            delta = timedelta(days=float(body.get("daysAgo") or 0), hours=float(body.get("hoursAgo") or 0))
        except Exception:
            return _error("INVALID_INPUT", "daysAgo 또는 hoursAgo 숫자가 필요합니다.", 400)
        if delta.total_seconds() <= 0:
            return _error("INVALID_INPUT", "daysAgo 또는 hoursAgo 숫자가 필요합니다.", 400)
        def shift(s):
            return (datetime.fromisoformat(s) - delta).astimezone(timezone.utc).isoformat(timespec="seconds")
        fields = {"created_at": shift(order["created_at"])}
        if order.get("paid_at"):
            fields["paid_at"] = shift(order["paid_at"])
        if order.get("first_delivered_at"):   # 2026-12-27 ko_30d_split — 30일 기준 시각도 같이 돌린다
            fields["first_delivered_at"] = shift(order["first_delivered_at"])
        db.update_order(token, **fields)
        db.add_event(token, "mock_backdated", {"daysAgo": float(body.get("daysAgo") or 0), "hoursAgo": float(body.get("hoursAgo") or 0)})
        return jsonify({"ok": True, "order": public_order(db.get_by_token(token))})

    @app.post("/api/mock/maintenance")
    def api_mock_maintenance():
        """테스트 전용: 만료 파기·24시간 자동환불·스냅샷 백업을 지금 실행."""
        if config.portone_mode() != "mock":
            return _error("NOT_FOUND", "테스트 경로는 PORTONE_MODE=mock 일 때만 쓸 수 있습니다.", 404)
        body = _body()
        res = maintenance.run_maintenance(force_backup=bool(body.get("forceBackup", True)))
        return jsonify({"ok": True, **res})

    # ---------- 재열람 페이지 · 화면 · PDF ----------
    @app.get("/report/<token>")
    def report_page(token):
        o = db.get_by_token(token)
        if not o:
            return render_template("report_404.html", checkout_ui=config.mock_checkout_ui_enabled(),
                                   contact_email=config.CONTACT_EMAIL), 404
        if is_expired(o):
            return render_template("report_expired.html", retention_days=config.report_retention_days(),
                                   contact_email=config.CONTACT_EMAIL, checkout_ui=config.mock_checkout_ui_enabled()), 410
        if _is_pending_review(o):
            # 2026-12-24 fin9 — 보류 주문은 재열람 페이지에서도 PDF를 열어 주지 않고 지연 안내만 보여 준다
            return render_template("report_hold.html", order=public_order(o), notice=PENDING_REVIEW_NOTICE,
                                   contact_email=config.CONTACT_EMAIL,
                                   checkout_ui=config.mock_checkout_ui_enabled())
        po = public_order(o)
        return render_template("report.html", order=po, token=token,
                               retention_days=config.report_retention_days(),
                               refund_sla=config.refund_sla_hours(),
                               contact_email=config.CONTACT_EMAIL,
                               checkout_ui=config.mock_checkout_ui_enabled(),
                               rv=_review_ctx(o, token))

    @app.get("/api/orders/<token>/screen")
    def api_order_screen(token):
        o = db.get_by_token(token)
        if not o:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if is_expired(o):
            return _error("REPORT_EXPIRED", "보관 기간이 지나 삭제된 주문입니다.", 410)
        if _deliverable(o) != "screen":
            return _error("NOT_SCREEN_PRODUCT", "화면 제공 상품이 아닙니다(PDF 상품).", 409)
        if o["status"] == "refunded":
            return _error("ORDER_REFUNDED", "환불된 주문입니다. 화면 열람이 닫혔어요.", 410)
        if o["status"] != "paid":
            return _error("ORDER_NOT_PAID", "결제 완료 후 볼 수 있어요.", 402)
        if _is_pending_review(o):
            return _error("PENDING_REVIEW", PENDING_REVIEW_MSG, 409)
        if o.get("screen_status") != "ready" or not o.get("screen_json"):
            st = o.get("screen_status") or "none"
            return _error("SCREEN_NOT_READY",
                          "화면을 만들고 있어요" if st in ("queued", "processing", "none") else "화면 생성에 실패했어요 — 다시 시도해 주세요",
                          409, {"screenStatus": st})
        try:
            data = json.loads(o["screen_json"])
        except Exception:
            return _error("SCREEN_NOT_READY", "화면 데이터를 읽지 못했습니다.", 500)
        try:
            data = pdfgen.apply_live_screen_hold(data)  # 2026-12-25 22:00 연애 오픈 — 8/8 잠금을 지금 기준으로
        except Exception:
            pass
        db.mark_first_opened(token, via="screen_api")   # fix92: 열람 시각 1회 기록
        return jsonify({"orderToken": token, "productId": o["product_id"], "type": data.get("type"), "screen": data})

    @app.get("/report/<token>/screen")
    def report_screen(token):
        o = db.get_by_token(token)
        if not o:
            return render_template("report_404.html", checkout_ui=config.mock_checkout_ui_enabled(),
                                   contact_email=config.CONTACT_EMAIL), 404
        if is_expired(o):
            return render_template("report_expired.html", retention_days=config.report_retention_days(),
                                   contact_email=config.CONTACT_EMAIL, checkout_ui=config.mock_checkout_ui_enabled()), 410
        if _deliverable(o) != "screen":
            return ("<h1>화면 제공 상품이 아닙니다</h1>", 409, {"Content-Type": "text/html; charset=utf-8"})
        if o["status"] == "refunded":
            return ("<h1>환불된 주문입니다</h1><p>환불이 완료되어 화면 열람이 닫혔어요.</p>", 410, {"Content-Type": "text/html; charset=utf-8"})
        if o["status"] != "paid":
            return ("<h1>결제가 완료되지 않았습니다</h1>", 402, {"Content-Type": "text/html; charset=utf-8"})
        if _is_pending_review(o):
            return (f"<h1>지금 리포트를 준비하고 있어요</h1><p>{PENDING_REVIEW_NOTICE}</p>", 409,
                    {"Content-Type": "text/html; charset=utf-8"})
        if o.get("screen_status") != "ready" or not o.get("screen_json"):
            return ("<h1>화면을 준비하고 있어요</h1><p>재열람 페이지에서 잠시 뒤 다시 확인해 주세요.</p>", 409,
                    {"Content-Type": "text/html; charset=utf-8"})
        try:
            data = json.loads(o["screen_json"])
        except Exception:
            return ("<h1>화면 데이터를 읽지 못했습니다</h1>", 500, {"Content-Type": "text/html; charset=utf-8"})
        try:
            data = pdfgen.apply_live_screen_hold(data)  # 2026-12-25 22:00 연애 오픈 — 8/8 잠금을 지금 기준으로
        except Exception:
            pass
        db.mark_first_opened(token, via="screen_page")   # fix92: 열람 시각 1회 기록
        return render_template("screen.html", screen=data, order=public_order(o), token=token,
                               retention_days=config.report_retention_days(),
                               rv=_review_ctx(o, token))

    @app.get("/api/orders/<token>/continue")
    def api_order_continue(token):
        """2026-12-25 19:30 — 990원 핵심 한 장(재물·인연) 8/8 「9,900원으로 이어서 보기」:
        같은 사주(생년월일·시각·도시·성별)와 주제를 돌려주어 홈페이지 9,900원 결제 초안으로 잇는다.
        주문 토큰(재열람 링크의 비밀값)을 아는 사람만 · 990원 화면 상품만.
        이메일·질문 원문은 싣지 않는다.
        2026-12-25 22:00 연애(love) 오픈 — 주제 허용에 love 추가. 2026-12-26 11:50 임신·아기(baby) 4/5 오픈 — baby 추가. 2026-12-26 unified_v28 5/5 전 주제 오픈 — work 추가."""
        o = db.get_by_token(token)
        if not o:
            return _error("ORDER_NOT_FOUND", "주문을 찾을 수 없습니다.", 404)
        if is_expired(o):
            return _error("REPORT_EXPIRED", "보관 기간이 지나 삭제된 주문입니다.", 410)
        if o["status"] == "refunded":
            return _error("ORDER_REFUNDED", "환불된 주문입니다.", 410)
        if o["status"] != "paid":
            return _error("ORDER_NOT_PAID", "결제 완료 후 이어서 볼 수 있어요.", 402)
        if _deliverable(o) != "screen" or (o.get("product_id") or "") != "topic_990":
            return _error("NOT_CONTINUABLE", "이 주문은 이어 보기를 지원하지 않아요.", 409)
        topic = (o.get("topic") or "").strip().lower()
        if topic not in ("wealth", "relation", "love", "baby", "work"):
            return _error("NOT_CONTINUABLE", "이 주제는 아직 이어 보기를 준비하고 있어요.", 409)
        try:
            b = json.loads(o.get("birth_json") or "{}")
        except Exception:
            b = {}
        if not isinstance(b, dict) or not b.get("y") or not b.get("m") or not b.get("d"):
            return _error("BIRTH_MISSING", "사주 정보를 찾지 못했어요.", 409)
        gender = str(b.get("gender") or "").strip().lower()
        lunar = str(b.get("calendar") or "").strip().lower() == "lunar"
        time_val = b.get("time") or None
        unk = bool(b.get("unknownTime") or not time_val)
        out = {
            "ok": True,
            "topic": topic,
            "name": o.get("customer_name") or None,
            "birth": {"y": int(b.get("y")), "m": int(b.get("m")), "d": int(b.get("d"))},
            "lunar": lunar,
            "leap": bool(b.get("leap")) if lunar else False,
            "time": None if unk else str(time_val),
            "unknownTime": unk,
            "city": b.get("city") or "서울",
            "gender": "male" if gender == "male" else "female",
            "statusLabel": o.get("status_label") or None,
        }
        resp = jsonify(out)
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/assets/pdf_assets/<name>")
    def pdf_asset(name):
        """2026-12-23 fix94 — 990 화면이 쓰는 그림(원본 53장·신규 그림) 제공. 허용 목록 이름만."""
        if not re.fullmatch(r"[a-z0-9_]+\.jpg", name or ""):
            return ("not found", 404)
        p = config.TOPIC_MAKER_PATH.parent / "pdf_assets" / name
        if not p.is_file():
            return ("not found", 404)
        return send_file(str(p), mimetype="image/jpeg", max_age=604800)

    @app.get("/report/<token>/pdf")
    def report_pdf(token):
        o = db.get_by_token(token)
        if not o:
            return (f"<h1>주문을 찾을 수 없습니다</h1><p>링크가 올바른지 확인해 주세요. 문의: {config.CONTACT_EMAIL}</p>", 404,
                    {"Content-Type": "text/html; charset=utf-8"})
        if is_expired(o):
            return (f"<h1>보관 기간이 지나 삭제되었습니다</h1><p>재열람 보관 기간이 끝나 입력값과 PDF가 삭제되었어요. 문의: {config.CONTACT_EMAIL}</p>", 410,
                    {"Content-Type": "text/html; charset=utf-8"})
        if _deliverable(o) == "screen":
            return ("<h1>화면으로 보는 상품입니다</h1><p>990원 상품은 PDF를 만들지 않고 화면으로 보여 드려요. 재열람 페이지에서 확인해 주세요.</p>", 409,
                    {"Content-Type": "text/html; charset=utf-8"})
        if o["status"] == "refunded":
            return ("<h1>환불된 주문입니다</h1><p>환불이 완료되어 PDF를 내려받을 수 없어요.</p>", 410,
                    {"Content-Type": "text/html; charset=utf-8"})
        if o["status"] != "paid":
            return ("<h1>결제가 완료되지 않았습니다</h1><p>결제 완료 후 PDF를 내려받을 수 있어요.</p>", 402,
                    {"Content-Type": "text/html; charset=utf-8"})
        if _is_pending_review(o):
            # 2026-12-24 fin9 — 보류(pending_review) 주문의 PDF 다운로드 차단
            return (f"<h1>지금 리포트를 준비하고 있어요</h1><p>{PENDING_REVIEW_NOTICE}</p>"
                    f"<p>문의: {config.CONTACT_EMAIL}</p>", 409,
                    {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"})
        if o["pdf_status"] != "ready" or not o.get("pdf_path"):
            state = {"queued": "PDF를 만들고 있어요", "processing": "PDF를 만들고 있어요",
                     "failed": "PDF 생성에 실패했어요 — 재열람 페이지에서 다시 시도해 주세요"}.get(o["pdf_status"], "PDF가 아직 준비되지 않았어요")
            return (f"<h1>{state}</h1>", 409, {"Content-Type": "text/html; charset=utf-8"})
        path = o["pdf_path"]
        if not pathlib.Path(path).exists():
            return ("<h1>PDF 파일을 찾을 수 없습니다</h1>", 404, {"Content-Type": "text/html; charset=utf-8"})
        # 다운로드 횟수 기록 — 무료 재생성 악용 방지 기준(download_count == 0)
        new_count = db.increment_download_count(token)
        db.add_event(token, "pdf_downloaded", {"downloadCount": new_count})
        db.mark_first_opened(token, via="pdf_download")   # fix92: 열람 시각 1회 기록
        fname = f"paljagyeol_{o['product_id']}_{token[:8]}.pdf"
        resp = send_file(path, mimetype="application/pdf", as_attachment=True, download_name=fname, max_age=0)
        resp.headers["Cache-Control"] = "private, no-store"
        resp.headers["X-Robots-Tag"] = "noindex, nofollow"
        resp.headers["Referrer-Policy"] = "no-referrer"
        return resp

    @app.get("/")
    def index():
        return app.send_static_file("checkout.html")

    @app.get("/checkout")
    def checkout_page():
        return app.send_static_file("checkout.html")

    @app.errorhandler(404)
    def not_found(e):
        if request.path.startswith("/api/"):
            return _error("NOT_FOUND", "없는 API입니다.", 404)
        return render_template("report_404.html", checkout_ui=config.mock_checkout_ui_enabled(),
                               contact_email=config.CONTACT_EMAIL), 404

    # 2026-12-26 카카오 로그인·내 풀이 보관함(몽실) — 새 테이블 4개(IF NOT EXISTS) 보장 + 블루프린트 등록
    #   users · sessions · order_owners · user_birth_profiles 만 추가한다(기존 orders 등 무변경).
    from . import kakao_auth, kakao_schema, library_api, coupon_api
    kakao_schema.ensure_kakao_schema_at(db.db_path())
    app.register_blueprint(kakao_auth.bp)
    app.register_blueprint(library_api.bp)
    # 2026-12-31 v33 카카오 로그인 20% 할인 쿠폰 — GET /api/kakao/coupon (none|ready|used|off)
    app.register_blueprint(coupon_api.bp)

    # 2026-12-26 실제 후기 API (reviews-v1.1 · 20:06 검수 반영) — reviews 테이블(IF NOT EXISTS) 보장 + 블루프린트 등록
    #   가짜 후기 0 · 실제 결제 주문만 · 작성 직후 is_visible=0(검수 대기) · 승인 전에는 공개 0건.
    from . import reviews_api as reviews_api_mod
    from .kakao_auth import current_user as _reviews_current_user
    app.register_blueprint(reviews_api_mod.create_reviews_blueprint(
        db.db_path(), current_user_id=lambda: (_reviews_current_user() or {}).get("id")))

    return app
