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
    · 공개는 is_visible=1 만(작성 직후 0=검수 대기). 욕설·광고·개인정보만 거절.
    · 과장 문구("200%", "압도적인 정확성") 없음. 가격 표시 없음.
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

DEFAULT_BANNED_WORDS = ("시발", "씨발", "병신", "개새끼", "꺼져", "카톡주세요", "텔레그램", "오픈채팅")

# 전화번호·링크·메신저 아이디 차단 (개인정보·광고)
_BLOCK_RE = re.compile(
    r"(https?://|www\.|t\.me/|@[A-Za-z0-9_]{3,}"
    r"|\b0?1[0-9][-\s.]?\d{3,4}[-\s.]?\d{4}\b"
    r"|카톡\s*주|텔\s*레\s*그램|오픈\s*채팅)",
    re.I,
)

ORDER_COLS = "order_token, payment_id, status, topic, birth_json, draft_code, paid_at"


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


def is_blocked(text: str, banned_words=DEFAULT_BANNED_WORDS) -> bool:
    if _BLOCK_RE.search(text or ""):
        return True
    low = (text or "").lower()
    return any(w and w.lower() in low for w in banned_words)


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
      auto_visible     None 이면 환경변수 REVIEWS_AUTO_VISIBLE (기본 0 → 검수 대기)
      banned_words     기본 DEFAULT_BANNED_WORDS (환경변수 REVIEWS_BANNED_WORDS 로 덮어쓰기)
      rate_limit       기본 5회 / IP / 10분 (환경변수 REVIEWS_RATE_LIMIT_PER_10MIN)
    """
    ensure_schema(db_path)

    if auto_visible is None:
        auto_visible = os.environ.get("REVIEWS_AUTO_VISIBLE", "0").strip().lower() in ("1", "true", "yes", "on")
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
                "SELECT o.order_token, o.payment_id, o.status, o.topic, o.birth_json, o.draft_code, o.paid_at "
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
        if is_blocked(text, banned_words):
            return _err("REVIEW_BLOCKED", "연락처·링크나 쓰지 않을 말이 들어 있어요. 다시 적어 주세요.", 400, "body")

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
            order, reason = _find_order(conn, code, order_id, user_id)
            if order is None:
                if reason == "not_paid":
                    return _err("REVIEW_ORDER_NOT_PAID", "결제가 끝난 풀이에만 후기를 남길 수 있어요.", 400, "orderCode")
                return _err(
                    "REVIEW_ORDER_NOT_FOUND",
                    "풀이 번호를 찾을 수 없어요. 결제 완료 화면이나 리포트 메일의 번호를 확인해 주세요.",
                    400, "orderCode",
                )
            o_hash = order_token_hash(order["order_token"])
            dup = conn.execute(
                "SELECT 1 FROM reviews WHERE order_token_hash=? LIMIT 1", (o_hash,)
            ).fetchone()
            if dup is not None:
                return _err("REVIEW_ALREADY_SUBMITTED", "이미 이 주문으로 남긴 후기가 있어요.", 409, "orderCode")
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

        visible = 1 if auto_visible else 0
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
        log.info("[reviews] created id=%s visible=%s", rid, visible)
        return jsonify({
            "ok": True,
            "id": int(rid),
            "status": "published" if visible else "pending",
            "message": "후기가 게시됐어요." if visible else "후기를 받았어요. 확인 후 게시돼요.",
        }), 201

    return bp
