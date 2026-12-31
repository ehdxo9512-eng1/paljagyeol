# -*- coding: utf-8 -*-
"""팔자결 실제 후기 API — Flask Blueprint (v1.1 · 2026-12-26 20:06 클로드·뮤즈 검수 반영)

사용 예 (라이브 통합은 클로드 검수 + 형준님 승인 뒤에만):

    from reviews_api import create_reviews_blueprint
    app.register_blueprint(create_reviews_blueprint("/var/lib/paljagyeol/data/checkout.db"))

라우트
    GET  /api/reviews?page=1&size=3
         → 공개 후기(is_visible=1 AND deleted_at IS NULL)만. 평균 별점·페이지 정보 포함.
         → 답: {ok, total, count, average, page, size, pages, reviews:[…]}
    POST /api/reviews
         → 결제 완료 주문(또는 카카오 로그인 보관함에 담긴 유료 풀이) 1건당 후기 1개.
         → 본문 {orderCode|orderId, nickname?, rating 1~5, body 10~300자, consent:true, website(허니팟)}

정직성 규칙 (형준님 확정 2026-12-24~26)
    · 가짜 후기 0 — 실제 결제 주문이 확인된 사람만 쓴다(orderCode/orderId 검증).
    · 주문 1건당 후기 1개(order_token_hash UNIQUE).
    · 이름은 서버가 자동 마스킹(홍길동 → 홍*동), 주문 때 적은 실명은 가져오지 않는다. 빈 값은 "익명".
    · 일주·띠는 공개 응답에 내보내지 않고 DB에도 저장하지 않는다 — 이름+일주+주제+날짜 조합으로
      개인을 특정할 수 있어 2026-12-26 20:06 클로드·뮤즈 검수로 제거(is_visible·ilju·zodiac 컬럼은 호환용으로 둠).
    · 별점은 1~5 그대로 받는다 — 낮다고 숨기지 않는다.
    · 작성 즉시 게시(2026-12-29 형준님) — 기본 is_visible=1. 단, 안전 필터(욕설·비방, 링크·연락처,
      도배·도용, 위기·폭력 문구)에 걸리면 is_visible=0(관리자 검토 보류)으로 저장하고 공개 목록에서 뺀다.
      (환경변수 REVIEWS_AUTO_VISIBLE=0 으로 두면 전부 검수 대기. 기존 행은 건드리지 않는다.)
    · 2026-12-29 22:31 클로드·뮤즈 검수 반영(v2)
      - 별점이 낮거나 불만을 적은 후기(별로예요·돈 아까워요·안 맞아요·사기 같아요·환불하고 싶어요)는
        욕설·비방 필터에 걸리지 않고 is_visible=1 로 즉시 게시한다. 「사기꾼」「먹튀」처럼 우리를 나무라는 말도 그대로 게시한다.
      - 보류(is_visible=0) 응답은 「게시됐어요」가 아니라 전용 문구(HOLD_MESSAGE)로 안내한다.
        위기(crisis)는 도움 전화 안내(HELP_MESSAGE), 폭력(violence)은 HARM_MESSAGE(주문 취소 문장 제외).
      - 평균 별점은 공개(is_visible=1 AND deleted_at IS NULL) 후기의 별점만으로 계산한다.
    · 과장 문구("200%", "압도적인 정확성") 없음. 가격 표시 없음.
    · 2027-01-01 내부 시험 주문 후기 차단 (형준님 #50826 · 클로드·뮤즈 합의)
      - checkout-server.env `INTERNAL_REVIEW_BLOCK_ORDER_IDS`(주문 id·payment_id·order_token·draft_code·
        order_token_hash) 와 `INTERNAL_TEST_EMAILS`(orders.email_to) 에 해당하면
        화면(app._review_ctx)과 POST /api/reviews 둘 다 막는다(같은 함수 is_internal_review_blocked).
      - 기존 후기 #10(주문 #23)은 형준님 지시(#50610)로 공개 유지 — 차단 목록에 넣지 않는다.
"""
from __future__ import annotations

import hashlib
import logging
import os
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import Blueprint, jsonify, request

try:
    from .review_rules import hold_reason as _rules_hold_reason
except ImportError:  # 시험·단독 실행
    from review_rules import hold_reason as _rules_hold_reason

log = logging.getLogger("reviews")

SCHEMA_PATH = Path(__file__).resolve().with_name("reviews_schema.sql")

BODY_MIN = 10
BODY_MAX = 300
NICK_MAX = 12
DEFAULT_SIZE = 3
MAX_SIZE = 12
RATE_LIMIT_PER_10MIN = 5

# 60갑자 — 천간 10, 지지 12
STEMS = "갑을병정무기경신임계"
BRANCHES = "자축인묘진사오미신유술해"
ZODIAC_EMOJI = {
    "자": "🐭", "축": "🐮", "인": "🐯", "묘": "🐰", "진": "🐲", "사": "🐍",
    "오": "🐴", "미": "🐑", "신": "🐵", "유": "🐔", "술": "🐶", "해": "🐷",
}
ZODIAC_NAMES = {
    "자": "쥐띠", "축": "소띠", "인": "호랑이띠", "묘": "토끼띠", "진": "용띠", "사": "뱀띠",
    "오": "말띠", "미": "양띠", "신": "원숭이띠", "유": "닭띠", "술": "개띠", "해": "돼지띠",
}

# 주제 태그 — 가격 없음. 임신·아기(baby)는 민감주제라 라벨을 붙이지 않는다(None).
TOPIC_LABELS = {
    "newyear": "2027 신년",
    "love": "연애·결혼",
    "wealth": "재물·돈길",
    "relation": "인연",
    "work": "일·이직",
    "today": "오늘 하루 내 결",
    "baby": None,
    "other": "팔자결",
}

DEFAULT_BANNED_WORDS = (
    "시발", "씨발", "병신", "개새끼", "꺼져", "카톡주세요", "텔레그램", "오픈채팅",
    "ㅅㅂ", "ㅂㅅ", "씹새", "좆", "개같은", "미친놈", "미친년", "창녀", "걸레",
    "한남", "김치녀", "페미년", "사기꾼", "먹튀",
)

# 응답 문구 (2026-12-29 22:31 클로드·뮤즈 검수 반영)
PUBLISHED_MESSAGE = "후기가 게시됐어요."
# is_visible=0(연락처·링크·욕설·도배·도용 등) 공통 보류 안내 — "게시됐어요" 라고 말하지 않는다.
HOLD_MESSAGE = "후기를 잘 받았어요. 연락처나 주소(링크)처럼 확인이 필요한 말이 있어 살펴본 뒤 올려 드릴게요."
# wq_stop_extra_v2.py REPLY["help"] / ["harm"] 그대로 — 단, 주문 취소 문장("주문은 원하시는 대로 할게요. 취소하시면 전액 돌려드려요.")은 뺀다.
HELP_MESSAGE = (
    "적어 주신 글을 읽고 마음이 쓰였어요. 지금 많이 힘드시다면 풀이보다 먼저 이야기를 나눌 사람이 있으면 좋겠어요. "
    "자살예방 상담전화 109는 언제든 전화하실 수 있어요."
)
HARM_MESSAGE = (
    "적어 주신 글을 읽고 걱정이 됐어요. 지금 위험하시면 112에 먼저 전화해 주세요. "
    "가정이나 연인 사이의 일은 여성긴급전화 1366, 아이 학교의 일은 117, 직장 안의 일은 1350에서 이야기를 들어 줘요."
)

ORDER_COLS = "id, order_token, payment_id, status, topic, birth_json, draft_code, paid_at, email_to"


# ---------------------------------------------------------------------------
# 순수 함수 — 마스킹·일주 계산·정제 (단위 시험 대상)
# ---------------------------------------------------------------------------
def now_iso() -> str:
    """라이브 db.now_iso() 와 같은 형식: UTC ISO8601(초까지)."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def mask_name(raw) -> str:
    """표시 이름 마스킹. 홍길동 → 홍*동, 김영 → 김*, 인 → 인*, 빈 값 → 익명.
    이미 * 가 든 값은 그대로 둔다(두 번 가리지 않음)."""
    s = re.sub(r"\s+", "", str(raw or ""))[:NICK_MAX]
    if not s:
        return "익명"
    if "*" in s:
        return s
    if len(s) == 1:
        return s + "*"
    if len(s) == 2:
        return s[0] + "*"
    return s[0] + "*" * (len(s) - 2) + s[-1]


def clean_text(raw) -> str:
    """후기 본문 정제 — 제어문자·HTML 태그 제거, 공백 정리. 저장은 평문, 표시는 textContent."""
    s = str(raw or "")
    s = re.sub(r"[\x00-\x1f\x7f]", " ", s)
    s = re.sub(r"<[^>]*>", "", s)
    s = s.replace("<", "").replace(">", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def safety_hold_reason(text: str, banned_words=()) -> str:
    """작성 즉시 게시 전 살펴볼 이유. 규칙은 review_rules.py 한 곳에만 둔다.
    banned_words 는 환경변수로 더한 낱말만 받는다(기본 낱말은 review_rules.PROFANITY)."""
    r = _rules_hold_reason(text)
    if r:
        return r
    low = str(text or "").lower()
    extra = [w for w in (banned_words or ()) if w and w not in DEFAULT_BANNED_WORDS]
    return "profanity" if any(w.lower() in low for w in extra) else ""


def is_blocked(text: str, banned_words=DEFAULT_BANNED_WORDS) -> bool:
    """안전 필터에 걸리는지 여부(호환용 — 새 흐름은 safety_hold_reason 을 쓴다)."""
    return bool(safety_hold_reason(text, banned_words))


def hold_message(reason: str) -> str:
    """검토 보류(is_visible=0) 응답 문구 — 위기는 도움 전화, 폭력은 긴급전화 안내, 그 밖은 공통 보류 안내.
    어느 경우에도 「게시됐어요」라고 말하지 않는다(2026-12-29 22:31 클로드·뮤즈 검수)."""
    if reason == "crisis":
        return HELP_MESSAGE
    if reason == "violence":
        return HARM_MESSAGE
    return HOLD_MESSAGE


def _jdn(y: int, m: int, d: int) -> int:
    """그레고리력 날짜 → 율리우스일(JDN, 정오)."""
    a = (14 - m) // 12
    y2 = y + 4800 - a
    m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045


def ilju_from_solar(y: int, m: int, d: int) -> str:
    """양력 생년월일 → 일주 두 글자(예: 갑신). 60갑자: (JDN + 49) % 60, 0 = 갑자.
    검증: 1949-10-01 → 갑자, 2000-01-01 → 무오."""
    idx = (_jdn(int(y), int(m), int(d)) + 49) % 60
    return STEMS[idx % 10] + BRANCHES[idx % 12]


def zodiac_from_year(y: int) -> str:
    """출생 연도 → 띠 지지 한 글자 (1997 → 축)."""
    return BRANCHES[(int(y) - 4) % 12]


def order_token_hash(order_token: str) -> str:
    """주문 토큰 비가역 키 — 라이브 db.order_token_hash() 와 같은 규격(SHA-256 앞 16자)."""
    return hashlib.sha256(str(order_token).encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------------------
# 내부 시험 주문 후기 차단 (2027-01-01 · 형준님 #50826 승인 · 클로드·뮤즈 합의)
#   checkout-server.env 두 값으로 제어한다.
#     INTERNAL_REVIEW_BLOCK_ORDER_IDS — 쉼표/공백 구분. DB 주문 id · payment_id · order_token ·
#         draft_code · order_token_hash(sha256 앞 16자) 중 하나와 정확히 일치하면 차단.
#     INTERNAL_TEST_EMAILS — 쉼표/공백 구분. orders.email_to(또는 로그인 사용자 이메일)와
#         소문자로 정확히 일치하면 차단.
#   · 두 목록이 비어 있으면 아무것도 막지 않는다(기존 동작 그대로).
#   · 부분 일치 없음 — 숫자 id "23" 이 다른 주문 토큰 안의 "23" 과 겹쳐 막히지 않는다.
#   · 화면(app._review_ctx)과 POST /api/reviews 가 이 함수 하나를 같이 쓴다.
# ---------------------------------------------------------------------------
INTERNAL_REVIEW_BLOCK_ORDER_IDS_ENV = "INTERNAL_REVIEW_BLOCK_ORDER_IDS"
INTERNAL_TEST_EMAILS_ENV = "INTERNAL_TEST_EMAILS"


def _env_token_set(name: str) -> set:
    raw = os.environ.get(name, "") or ""
    return {t.strip().lower() for t in re.split(r"[\s,;]+", raw) if t.strip()}


def internal_review_block_order_ids() -> set:
    """차단할 내부 시험 주문 식별자 집합(소문자) — env INTERNAL_REVIEW_BLOCK_ORDER_IDS."""
    return _env_token_set(INTERNAL_REVIEW_BLOCK_ORDER_IDS_ENV)


def internal_test_emails() -> set:
    """내부 시험 주문으로 볼 이메일 집합(소문자) — env INTERNAL_TEST_EMAILS."""
    return _env_token_set(INTERNAL_TEST_EMAILS_ENV)


def is_internal_review_blocked(order, block_ids=None, test_emails=None, user_email: str = "") -> bool:
    """내부 시험 주문이면 True — 화면(_review_ctx)과 POST /api/reviews 두 곳에서 같은 규칙으로 막는다.

    order: orders 행(dict 또는 sqlite3.Row→dict) — id·order_token·payment_id·draft_code·email_to 사용.
    block_ids / test_emails: None 이면 환경변수에서 읽는다(시험에서는 집합을 직접 넘긴다).
    user_email: 로그인 사용자가 있으면 그 이메일도 내부 시험 이메일 목록과 비교한다(선택).
    """
    if order is None:
        return False
    try:
        o = order if isinstance(order, dict) else dict(order)
    except Exception:
        return False
    ids = (internal_review_block_order_ids() if block_ids is None
           else {str(x).strip().lower() for x in block_ids if str(x).strip()})
    emails = (internal_test_emails() if test_emails is None
              else {str(x).strip().lower() for x in test_emails if str(x).strip()})
    if ids:
        token = str(o.get("order_token") or "").strip()
        oid = o.get("id")
        candidates = {
            str(oid).strip().lower() if oid is not None else "",
            str(o.get("payment_id") or "").strip().lower(),
            token.lower(),
            str(o.get("draft_code") or "").strip().lower(),
            order_token_hash(token).lower() if token else "",
        }
        candidates.discard("")
        if candidates & ids:
            return True
    if emails:
        em = str(o.get("email_to") or "").strip().lower()
        if em and em in emails:
            return True
        ue = str(user_email or "").strip().lower()
        if ue and ue in emails:
            return True
    return False


def _kst_date(iso_str: str) -> str:
    """created_at(UTC ISO) → 한국 날짜 YYYY.MM.DD."""
    s = str(iso_str or "").strip()
    if not s:
        return ""
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt = dt.astimezone(timezone(timedelta(hours=9)))
        return dt.strftime("%Y.%m.%d")
    except ValueError:
        return s[:10].replace("-", ".")


# ---------------------------------------------------------------------------
# DB
# ---------------------------------------------------------------------------
def ensure_schema(db_path, schema_path=SCHEMA_PATH) -> None:
    sql = Path(schema_path).read_text(encoding="utf-8")
    c = sqlite3.connect(str(db_path), timeout=30)
    try:
        c.executescript(sql)
        c.commit()
    finally:
        c.close()


def _connect(db_path) -> sqlite3.Connection:
    c = sqlite3.connect(str(db_path), timeout=30)
    c.row_factory = sqlite3.Row
    return c


def _table_exists(conn, name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone()
    return row is not None


def _resolve_ilju_zodiac(order: dict) -> dict:
    """(참고 함수 · 20:06 검수 이후 저장·공개에 쓰지 않음)
    주문 행 → {'ilju': '갑신', 'zodiac': '축'} 계산. 공개 카드에서 일주·띠를 뺐으므로
    개인 특정 방지를 위해 응답·DB 저장에는 사용하지 않는다."""
    out = {"ilju": str(order.get("ilju") or "").strip(), "zodiac": str(order.get("zodiac") or "").strip()}
    birth = {}
    raw = order.get("birth_json")
    if raw:
        import json
        try:
            birth = json.loads(raw) if isinstance(raw, str) else dict(raw)
        except Exception:
            birth = {}
    y, m, d = birth.get("y"), birth.get("m"), birth.get("d")
    cal = str(birth.get("calendar") or "solar").lower()
    try:
        y = int(y) if y is not None else None
    except (TypeError, ValueError):
        y = None
    if not out["zodiac"] and y:
        out["zodiac"] = zodiac_from_year(y)
    if not out["ilju"] and cal == "solar":
        try:
            out["ilju"] = ilju_from_solar(int(y), int(m), int(d))
        except (TypeError, ValueError):
            pass
    if len(out["ilju"]) != 2 or out["ilju"][0] not in STEMS or out["ilju"][1] not in BRANCHES:
        out["ilju"] = ""
    if out["zodiac"] not in BRANCHES:
        out["zodiac"] = ""
    return out


# ---------------------------------------------------------------------------
# Blueprint
# ---------------------------------------------------------------------------
def create_reviews_blueprint(
    db_path,
    *,
    current_user_id=None,
    auto_visible=None,
    banned_words=None,
    rate_limit=None,
    name: str = "reviews",
):
    """후기 Blueprint 생성.

    인자
      db_path          SQLite 파일(라이브: checkout.db · 시험/미리보기: 별도 파일)
      current_user_id  선택) 호출하면 로그인 사용자 id(int) 또는 None — 카카오 로그인 보관함 검증용.
                       라이브 통합: `from .kakao_auth import current_user` →
                       `current_user_id=lambda: (current_user() or {}).get("id")`
      auto_visible     None 이면 환경변수 REVIEWS_AUTO_VISIBLE (기본 1 → 작성 즉시 게시 · 0 → 전원 검수 대기)
      banned_words     기본 DEFAULT_BANNED_WORDS (환경변수 REVIEWS_BANNED_WORDS 로 덮어쓰기)
      rate_limit       기본 5회 / IP / 10분 (환경변수 REVIEWS_RATE_LIMIT_PER_10MIN)
    """
    ensure_schema(db_path)

    if auto_visible is None:
        # 2026-12-29 — 기본은 작성 즉시 게시. 안전 필터에 걸린 후기만 아래에서 검토 보류(is_visible=0).
        auto_visible = os.environ.get("REVIEWS_AUTO_VISIBLE", "1").strip().lower() not in ("0", "false", "no", "off")
    if banned_words is None:
        raw_b = os.environ.get("REVIEWS_BANNED_WORDS", "")
        banned_words = tuple(w.strip() for w in raw_b.split(",") if w.strip()) or DEFAULT_BANNED_WORDS
    if rate_limit is None:
        try:
            rate_limit = max(1, int(os.environ.get("REVIEWS_RATE_LIMIT_PER_10MIN", str(RATE_LIMIT_PER_10MIN))))
        except ValueError:
            rate_limit = RATE_LIMIT_PER_10MIN

    bp = Blueprint(name, __name__)
    hits: dict[str, list[float]] = {}
    lock = threading.Lock()

    # ---------- helpers ----------
    def _err(code, message, status=400, field=None):
        err = {"code": code, "message": message}
        if field:
            err["field"] = field
        resp = jsonify({"ok": False, "error": err})
        resp.status_code = status
        return resp

    def _client_ip() -> str:
        rip = (request.headers.get("X-Real-IP") or "").strip()
        if rip:
            return rip
        xff = [p.strip() for p in (request.headers.get("X-Forwarded-For") or "").split(",") if p.strip()]
        if xff:
            return xff[-1]
        return request.remote_addr or "unknown"

    def _rate_ok():
        now = time.time()
        key = _client_ip()
        with lock:
            arr = [t for t in hits.get(key, []) if now - t < 600.0]
            if len(arr) >= rate_limit:
                hits[key] = arr
                wait = int(600.0 - (now - arr[0])) if arr else 1
                return False, max(1, wait)
            arr.append(now)
            hits[key] = arr
            if len(hits) > 5000:
                for k in [k for k, v in hits.items() if not v or now - v[-1] > 1200.0]:
                    hits.pop(k, None)
            return True, 0

    def _public_review(r) -> dict:
        topic = str(r["topic"] or "other").strip().lower()
        out = {
            "id": int(r["id"]),
            "rating": float(r["rating"]),
            "date": _kst_date(r["created_at"]),
            "body": r["body"] or "",
            "nickname": r["nickname"] or "익명",
            "verified": bool(r["verified"]),
        }
        # 20:06 검수 — 일주·띠·아바타는 공개 응답에 넣지 않는다(이름+일주+주제+날짜 조합 특정 방지).
        # 임신·아기(baby) 후기는 주제 라벨을 붙이지 않는다(민감정보 보호)
        label = TOPIC_LABELS.get(topic)
        if topic != "baby" and label:
            out["topic"] = topic
            out["topicLabel"] = label
        return out

    def _find_order(conn, code: str, order_id: str, user_id):
        """반환 (order|None, reason) — reason: '' | 'not_found' | 'not_paid'."""
        row = None
        if code:
            row = conn.execute(
                f"SELECT {ORDER_COLS} FROM orders WHERE UPPER(draft_code)=? ORDER BY id DESC LIMIT 1", (code,)
            ).fetchone()
            if row is None:
                row = conn.execute(
                    f"SELECT {ORDER_COLS} FROM orders WHERE order_token=? OR payment_id=? LIMIT 1", (code, code)
                ).fetchone()
        elif order_id:
            row = conn.execute(
                f"SELECT {ORDER_COLS} FROM orders WHERE order_token=? OR payment_id=? LIMIT 1", (order_id, order_id)
            ).fetchone()
        if row is not None:
            if str(row["status"] or "").lower() == "paid":
                return dict(row), ""
            return None, "not_paid"
        # 카카오 로그인 보유 풀이 — 보관함(order_owners) 주인과 연결된 결제 완료 주문
        if user_id is not None and (code or order_id) and _table_exists(conn, "order_owners"):
            probe = code or order_id
            r2 = conn.execute(
                "SELECT o.id, o.order_token, o.payment_id, o.status, o.topic, o.birth_json, o.draft_code, o.paid_at, o.email_to "
                "FROM order_owners oo JOIN orders o ON o.order_token = oo.order_token "
                "WHERE oo.user_id=? AND oo.hidden_at IS NULL AND LOWER(o.status)='paid' "
                "AND (UPPER(oo.draft_code)=? OR oo.order_token=? OR UPPER(o.draft_code)=? "
                "OR o.order_token=? OR o.payment_id=?) LIMIT 1",
                (int(user_id), probe, probe, probe, probe, probe),
            ).fetchone()
            if r2 is not None:
                return dict(r2), ""
        return None, "not_found"

    # ---------- GET /api/reviews ----------
    @bp.get("/api/reviews")
    def api_reviews_list():
        try:
            page = int(request.args.get("page", 1))
            size = int(request.args.get("size", DEFAULT_SIZE))
        except (TypeError, ValueError):
            return _err("INVALID_INPUT", "page·size 는 숫자여야 해요.", 400)
        size = max(1, min(MAX_SIZE, size))
        page = max(1, page)
        # 공개 후기만 — 평균 별점도 같은 조건(보이는 후기)의 별점만으로 계산한다(운영정책 문구와 일치).
        where = "is_visible=1 AND deleted_at IS NULL"
        conn = _connect(db_path)
        try:
            agg = conn.execute(
                f"SELECT COUNT(*) AS n, COALESCE(AVG(rating), 0) AS avg FROM reviews WHERE {where}"
            ).fetchone()
            total = int(agg["n"] or 0)
            pages = max(1, (total + size - 1) // size)
            if page > pages:
                page = pages
            rows = conn.execute(
                f"SELECT * FROM reviews WHERE {where} ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?",
                (size, (page - 1) * size),
            ).fetchall()
        finally:
            conn.close()
        avg = round(float(agg["avg"] or 0), 1) if total else 0.0
        resp = jsonify({
            "ok": True,
            "total": total,
            "count": total,
            "average": avg,
            "page": page,
            "size": size,
            "pages": pages,
            "reviews": [_public_review(r) for r in rows],
        })
        resp.headers["Cache-Control"] = "public, max-age=60"
        return resp

    # ---------- POST /api/reviews ----------
    @bp.post("/api/reviews")
    def api_review_create():
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _err("INVALID_INPUT", "요청을 읽지 못했어요. 다시 시도해 주세요.", 400)
        # 봇 허니팟 — 채워져 있으면 조용히 거절
        if str(body.get("website") or body.get("hp") or "").strip():
            return _err("REVIEW_REJECTED", "후기를 남길 수 없어요.", 400)
        allowed, wait = _rate_ok()
        if not allowed:
            resp = jsonify({"ok": False, "error": {"code": "RATE_LIMITED", "message": "잠시 후 다시 시도해 주세요."}})
            resp.status_code = 429
            resp.headers["Retry-After"] = str(wait)
            return resp
        # 공개 동의 — 기본 해제 체크박스, 켜야만 접수
        if body.get("consent") is not True:
            return _err("REVIEW_CONSENT_REQUIRED", "후기 공개에 동의해 주세요.", 400, "consent")
        # 별점 1~5 (낮은 별점도 그대로 받는다)
        try:
            rating = int(body.get("rating"))
        except (TypeError, ValueError):
            rating = 0
        if rating < 1 or rating > 5:
            return _err("REVIEW_RATING_INVALID", "별점을 1~5점 중에 골라 주세요.", 400, "rating")
        # 본문 10~300자
        text = clean_text(body.get("body"))
        if len(text) < BODY_MIN or len(text) > BODY_MAX:
            return _err("REVIEW_BODY_LENGTH", f"후기는 {BODY_MIN}~{BODY_MAX}자로 적어 주세요.", 400, "body")
        # 2026-12-29 — 걸러낸 글이 아니라 검토 보류로 돌린다(욕설·비방·연락처·링크·도배·위기·폭력).
        hold_reason = safety_hold_reason(text, banned_words)

        # 결제 확인 — 풀이 번호(8자리) 또는 주문 아이디(order_token/payment_id)
        raw_code = str(body.get("orderCode") or body.get("code") or "").strip()
        raw_order_id = str(body.get("orderId") or body.get("order_id") or "").strip()
        code = re.sub(r"[^A-Za-z0-9]", "", raw_code).upper()[:16]
        order_id = re.sub(r"[^A-Za-z0-9_\-]", "", raw_order_id)[:80]
        if not code and not order_id:
            return _err("REVIEW_ORDER_REQUIRED", "결제하신 풀이 번호 8자리를 넣어 주세요.", 400, "orderCode")

        user_id = None
        if callable(current_user_id):
            try:
                user_id = current_user_id()
            except Exception:
                user_id = None

        conn = _connect(db_path)
        try:
            if not _table_exists(conn, "orders"):
                return _err("REVIEW_ORDER_NOT_FOUND", "결제 정보를 확인하지 못했어요. 잠시 뒤 다시 시도해 주세요.", 400, "orderCode")
            user_email = ""
            if user_id is not None and _table_exists(conn, "users"):
                try:
                    ur = conn.execute("SELECT email FROM users WHERE id=?", (int(user_id),)).fetchone()
                    if ur is not None:
                        user_email = ur["email"] or ""
                except Exception:
                    user_email = ""
            order, reason = _find_order(conn, code, order_id, user_id)
            if order is None:
                if reason == "not_paid":
                    return _err("REVIEW_ORDER_NOT_PAID", "결제가 끝난 풀이에만 후기를 남길 수 있어요.", 400, "orderCode")
                return _err(
                    "REVIEW_ORDER_NOT_FOUND",
                    "풀이 번호를 찾을 수 없어요. 결제 완료 화면이나 리포트 메일의 번호를 확인해 주세요.",
                    400, "orderCode",
                )
            # 2027-01-01 내부 시험 주문 차단 — 화면(_review_ctx)과 같은 목록·같은 함수. 저장(INSERT) 전에 403.
            if is_internal_review_blocked(order, user_email=user_email):
                return _err("REVIEW_INTERNAL_BLOCKED", "이 주문으로는 후기를 남길 수 없어요.", 403, "orderCode")
            o_hash = order_token_hash(order["order_token"])
            dup = conn.execute(
                "SELECT 1 FROM reviews WHERE order_token_hash=? LIMIT 1", (o_hash,)
            ).fetchone()
            if dup is not None:
                return _err("REVIEW_ALREADY_SUBMITTED", "이미 이 주문으로 남긴 후기가 있어요.", 409, "orderCode")
            # 같은 문구를 그대로 다시 올린 후기(도용·도배) → 검토 보류
            if not hold_reason and len(text) >= 20:
                same_body = conn.execute(
                    "SELECT 1 FROM reviews WHERE body=? AND deleted_at IS NULL LIMIT 1", (text,)
                ).fetchone()
                if same_body is not None:
                    hold_reason = "duplicate"
        finally:
            conn.close()

        # 주제 태그 — 결제한 주문의 주제를 따른다(손님이 고르지 않는다)
        order_topic = str(order.get("topic") or "").strip().lower()
        if order_topic in TOPIC_LABELS:
            topic = order_topic
        else:
            topic = str(body.get("topic") or "other").strip().lower()
            if topic not in TOPIC_LABELS:
                topic = "other"
        # 별명만 입력 — 주문 이름(customer_name)은 가져오지 않는다. 빈 값은 "익명".
        nickname = mask_name(clean_text(body.get("nickname")))
        # 일주·띠 — 20:06 검수로 공개하지 않는다(저장도 하지 않음: 개인 특정 방지)
        ilju = ""
        zodiac = ""

        # 작성 즉시 게시 — 단, 안전 필터에 걸리면 관리자 검토 보류(is_visible=0)
        visible = 1 if (auto_visible and not hold_reason) else 0
        now = now_iso()
        ip_hash = hashlib.sha256(("reviews:" + _client_ip()).encode("utf-8")).hexdigest()[:16]
        try:
            conn = _connect(db_path)
            try:
                cur = conn.execute(
                    "INSERT INTO reviews(created_at, updated_at, order_token_hash, topic, rating, body, nickname,"
                    " ilju, zodiac, verified, is_visible, visible_at, ip_hash) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (now, now, o_hash, topic, rating, text, nickname, ilju, zodiac, 1,
                     visible, now if visible else None, ip_hash),
                )
                conn.commit()
                rid = cur.lastrowid
            finally:
                conn.close()
        except sqlite3.IntegrityError:
            return _err("REVIEW_ALREADY_SUBMITTED", "이미 이 주문으로 남긴 후기가 있어요.", 409, "orderCode")
        except Exception:
            log.exception("[reviews] create failed")
            return _err("REVIEW_SAVE_FAILED", "후기를 저장하지 못했어요. 잠시 뒤 다시 시도해 주세요.", 500)
        log.info("[reviews] created id=%s visible=%s hold=%s", rid, visible, hold_reason or "-")
        return jsonify({
            "ok": True,
            "id": int(rid),
            "status": "published" if visible else "pending",
            # 보류일 때는 절대 「게시됐어요」라고 말하지 않는다 — 위기·폭력은 도움 전화 안내로 갈라 준다.
            "message": PUBLISHED_MESSAGE if visible else hold_message(hold_reason),
        }), 201

    return bp
