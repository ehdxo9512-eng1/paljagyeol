# -*- coding: utf-8 -*-
"""내 풀이 보관함 API — 2026-12-26 사본 모듈 (`/api/library*`).

  GET  /api/library              내 풀이 목록(로그인 필요 · 401 LOGIN_REQUIRED)
  POST /api/library/claim        비회원 주문을 현재 로그인한 카카오 계정에 귀속
       · {"codes":["ABCD2345", ...], "email":"…"}       풀이 번호(8자리, 최대 20개) — 결제 이메일 일치 필수
       · {"code":"ABCD2345", "email":"…"}               풀이 번호 하나 — 결제 이메일 일치 필수
       · {"orderNo":"pj-…" | 주문 토큰, "email":"…"}     주문번호(주문 때 보여 준 orderId) — 결제 이메일 일치 필수
       · {"email":"…","name":"…","birth":"1990-03-15"}  이메일 찾기(본인 확인 최소 가드: 이름+생년월일)
       [#25895] 번호·주문번호만으로는 연결하지 않는다 — 주문의 결제 이메일(email_to)과 같아야 담긴다.
  POST /api/library/free         무료 풀이 요약 스냅샷 저장(선택)
  POST /api/library/<id>/hide    보관함에서 지우기(숨김 — 주문·PDF 는 그대로)
  GET  /api/library/<id>         항목 하나 + 열기 경로

- 기존 orders / draft_codes 테이블은 읽기만 한다(쓰기 0 · 스키마 변경 0).
- 기존 비로그인 조회(/api/latpeed/lookup · /api/orders/lookup)는 그대로 둔다.
- 응답에는 닉네임·사진·이메일 등 개인정보를 싣지 않는다(보관함 항목의 제목·가격·날짜만).
"""
from __future__ import annotations

import hmac
import json
import logging
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, request

from . import config, db, kakao_schema, latpeed
from .kakao_auth import csrf_origin_ok, current_user, is_enabled

log = logging.getLogger("library-api")

bp = Blueprint("library_api", __name__)

CLAIM_RATE_LIMIT_PER_MIN = 60   # IP당 분당(기존 lookup 과 같은 결)
MAX_CODES_PER_CALL = 20
MAX_FREE_PER_USER = 200
MAX_READING_BYTES = 4096
_SAVED_KEY_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
_ORDER_NO_RE = re.compile(r"^[A-Za-z0-9_-]{8,80}$")

_rate_lock = threading.Lock()
_rate_hits: dict[str, list[float]] = {}
_schema_ready = False


# ---------------------------------------------------------------------------
# 공통
# ---------------------------------------------------------------------------
def _error(code: str, message: str, status: int = 400, extra: dict | None = None):
    payload = {"error": {"code": code, "message": message}}
    if extra:
        payload.update(extra)
    return jsonify(payload), status


def _no_store(resp):
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["Pragma"] = "no-cache"
    return resp


def _connect() -> sqlite3.Connection:
    c = sqlite3.connect(db.db_path(), timeout=30)
    c.row_factory = sqlite3.Row
    return c


def ensure_ready():
    """보관함 테이블이 없으면 만든다(멱등 · 기존 테이블 무변경)."""
    global _schema_ready
    if _schema_ready:
        return
    kakao_schema.ensure_kakao_schema_at(db.db_path())
    _schema_ready = True


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _dt(s):
    try:
        if not s:
            return None
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except Exception:
        return None


def _client_key() -> str:
    rip = (request.headers.get("X-Real-IP") or "").strip()
    if rip:
        return rip
    xff = [p.strip() for p in (request.headers.get("X-Forwarded-For") or "").split(",") if p.strip()]
    if xff:
        return xff[-1]
    return request.remote_addr or "unknown"


def _rate_ok(key: str, limit: int = CLAIM_RATE_LIMIT_PER_MIN):
    now = time.time()
    with _rate_lock:
        arr = [t for t in _rate_hits.get(key, []) if now - t < 60.0]
        if len(arr) >= limit:
            _rate_hits[key] = arr
            return False, max(1, int(60.0 - (now - arr[0])))
        arr.append(now)
        _rate_hits[key] = arr
        if len(_rate_hits) > 5000:
            for k in [k for k, v in _rate_hits.items() if not v or now - v[-1] > 120.0]:
                _rate_hits.pop(k, None)
        return True, 0


def _topic_label(topic) -> str:
    if topic == "newyear":
        return "2027 신년 결"
    if topic == "free":
        return "무료 풀이"
    t = config.TOPICS.get(topic or "")
    return t["label"] if t else (str(topic) if topic else "풀이")


# 실제 쪽수 (2026-12-25 deep_v25 실측 · index.html PCNT/PCNTF와 같은 값) — 보관함 카드의 「PDF n쪽」 표시용
PAGES_BY_TOPIC = {
    "topic_9900": {"love": "33쪽", "work": "31쪽", "wealth": "38쪽", "relation": "32쪽", "baby": "32쪽"},
    "topic_19800": {"love": "41쪽", "work": "41쪽", "wealth": "43~45쪽", "relation": "38쪽", "baby": "40쪽"},
}
BABY_PREG_PAGES = {"topic_9900": "15~17쪽", "topic_19800": "23~25쪽"}


def _baby_preg(order) -> bool:
    st = str((order or {}).get("status_label") or "").strip()
    return ("임신 중" in st) or (st == "2")


def _pages_label(product_id, topic=None, order=None):
    pid = product_id or ""
    if topic == "baby" and order is not None and _baby_preg(order) and pid in BABY_PREG_PAGES:
        return BABY_PREG_PAGES[pid]
    by_topic = PAGES_BY_TOPIC.get(pid)
    if by_topic and topic in by_topic:
        return by_topic[topic]
    p = config.PRODUCTS.get(pid)
    return p.get("pages_label") if p else None


def _title_for_order(order: dict) -> str:
    pid = order.get("product_id")
    label = _topic_label(order.get("topic"))
    if pid == "newyear_990":
        return "2027 정미년, 나의 한 해"
    if pid == "topic_990":
        return label + " · 핵심 한 장"
    if pid == "topic_9900":
        return label + ", 자세히 보기"
    if pid == "topic_19800":
        return label + ", 깊이 보기"
    name = str(order.get("product_name") or "").strip()
    return name[:60] or (label + " 풀이")


def _order_open_state(order):
    """(openable, reason, openPath, pdfPath) — 기존 is_expired 와 같은 기준(30일·파기).

    2026-12-27 overseas_server_v6 — 기준 시각 = db.retention_base_iso(first_delivered_at → paid_at → created_at).
    """
    if order is None:
        return False, "expired", None, None
    if order.get("purged_at"):
        return False, "expired", None, None
    days = config.report_retention_days()
    base = _dt(db.retention_base_iso(order))
    if days > 0 and base and (datetime.now(timezone.utc) - base) >= timedelta(days=days):
        return False, "expired", None, None
    token = order["order_token"]
    path = "/report/" + token
    if order.get("status") == "refunded":
        return False, "refunded", None, None
    if order.get("status") == "cancelled":
        return False, "cancelled", None, None
    if order.get("status") != "paid":
        return False, "pending", None, None
    deliverable = order.get("deliverable_type") or "pdf"
    if deliverable == "screen":
        if (order.get("screen_status") or "none") != "ready":
            return False, "preparing", path, None
        return True, None, path, None
    if (order.get("pdf_status") or "none") != "ready":
        return False, "preparing", path, None
    return True, None, path, "/report/" + token + "/pdf"


def _item_from_owner(row, order=None) -> dict:
    """order_owners 행 → 보관함 카드. 개인정보 없음."""
    if row["kind"] == "free":
        openable, reason, open_path, pdf_path = True, None, None, None
    else:
        openable, reason, open_path, pdf_path = _order_open_state(order)
    return {
        "id": row["id"],
        "kind": row["kind"],
        "title": row["title"],
        "topic": row["topic"],
        "topicLabel": _topic_label(row["topic"]),
        "productId": row["product_id"],
        "amount": row["amount"] if row["amount"] is not None else 0,
        "deliverable": row["deliverable_type"] or ("free" if row["kind"] == "free" else "pdf"),
        "pagesLabel": _pages_label(row["product_id"], row["topic"], order),
        "savedAt": row["saved_at"],
        "lastOpenedAt": row["last_opened_at"],
        "openable": bool(openable),
        "reason": reason,
        "claimMethod": row["claim_method"],
        "openPath": open_path,
        "pdfPath": pdf_path,
    }


def _owner_rows(user_id: int, include_hidden: bool = False):
    c = _connect()
    try:
        q = ("SELECT * FROM order_owners WHERE user_id=?" +
             ("" if include_hidden else " AND hidden_at IS NULL") +
             " ORDER BY saved_at DESC, id DESC")
        return [dict(r) for r in c.execute(q, (user_id,)).fetchall()]
    finally:
        c.close()


def _items_for_user(user_id: int) -> list[dict]:
    rows = _owner_rows(user_id)
    out = []
    for r in rows:
        order = db.get_by_token(r["order_token"]) if r.get("order_token") else None
        out.append(_item_from_owner(r, order))
    return out


def _counts(items: list[dict]) -> dict:
    return {
        "all": len(items),
        "screen": sum(1 for i in items if i["deliverable"] == "screen"),
        "pdf": sum(1 for i in items if i["deliverable"] == "pdf"),
        "free": sum(1 for i in items if i["deliverable"] == "free"),
    }


def _existing_owner(order_token: str | None = None, saved_key: str | None = None, user_id: int | None = None):
    c = _connect()
    try:
        if order_token is not None:
            r = c.execute("SELECT * FROM order_owners WHERE order_token=? LIMIT 1", (order_token,)).fetchone()
        elif saved_key is not None and user_id is not None:
            r = c.execute("SELECT * FROM order_owners WHERE user_id=? AND saved_key=? LIMIT 1",
                          (user_id, saved_key)).fetchone()
        else:
            r = None
        return dict(r) if r else None
    finally:
        c.close()


def _insert_order_owner(user_id: int, order: dict, method: str, draft_code: str | None = None) -> dict:
    now = _now_iso()
    c = _connect()
    try:
        cur = c.execute(
            "INSERT INTO order_owners(user_id, order_token, draft_code, claim_method, kind, title, topic, "
            "product_id, amount, deliverable_type, saved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (user_id, order["order_token"], draft_code, method, "order", _title_for_order(order),
             order.get("topic"), order.get("product_id"), order.get("amount"),
             order.get("deliverable_type") or "pdf", now))
        c.commit()
        r = c.execute("SELECT * FROM order_owners WHERE id=?", (cur.lastrowid,)).fetchone()
        return dict(r)
    finally:
        c.close()


def _claim_order_for_user(user_id: int, order: dict, method: str, draft_code: str | None = None) -> dict:
    """주문 하나를 계정에 귀속. 반환 {status: claimed|already|already_claimed|not_paid, item?}."""
    if order.get("status") not in ("paid", "refunded"):
        return {"status": "not_paid"}
    token = order["order_token"]
    ex = _existing_owner(order_token=token)
    if ex:
        if ex["user_id"] == user_id:
            return {"status": "already", "item": _item_from_owner(ex, order), "ownerId": ex["id"]}
        return {"status": "already_claimed"}
    row = _insert_order_owner(user_id, order, method, draft_code)
    return {"status": "claimed", "item": _item_from_owner(row, order), "ownerId": row["id"]}


def _find_order_by_code(code: str):
    """풀이 번호(8자리) → 주문. orders.draft_code 우선, 없으면 draft_codes.order_token."""
    order = db.get_by_draft_code(code)
    if order:
        return order
    draft = db.get_draft(code)
    if draft and draft.get("order_token"):
        return db.get_by_token(draft["order_token"])
    return None


def _find_order_by_no(order_no: str):
    """주문번호(orderId=payment_id) 또는 주문 토큰(재열람 링크의 token)으로 찾기."""
    return db.get_by_payment_id(order_no) or db.get_by_token(order_no)


def _parse_birth_ymd(birth):
    """'1990-03-15' | '19900315' | {'y':..,'m':..,'d':..} → (y, m, d) 또는 None."""
    if isinstance(birth, dict):
        try:
            return int(birth.get("y") or birth.get("year")), int(birth.get("m") or birth.get("month")), \
                   int(birth.get("d") or birth.get("day"))
        except Exception:
            return None
    if isinstance(birth, str):
        s = re.sub(r"[^0-9]", "", birth)
        if len(s) == 8:
            try:
                return int(s[:4]), int(s[4:6]), int(s[6:8])
            except Exception:
                return None
    return None


def _claim_email_ok(order: dict, email: str) -> bool:
    """[#25895] 주문의 결제 이메일(email_to)과 입력 이메일이 같은지(대소문자 무시)."""
    want = str(order.get("email_to") or "").strip().lower()
    got = str(email or "").strip().lower()
    return bool(want) and bool(got) and hmac.compare_digest(want, got)


def _order_birth_matches(order: dict, ymd) -> bool:
    try:
        b = json.loads(order.get("birth_json") or "{}")
        return (int(b.get("y")), int(b.get("m")), int(b.get("d"))) == ymd
    except Exception:
        return False


# ---------------------------------------------------------------------------
# 라우트
# ---------------------------------------------------------------------------
@bp.get("/api/library")
def api_library():
    """내 풀이 목록. 로그인 안 했으면 401 LOGIN_REQUIRED."""
    if not is_enabled():
        return _error("NOT_FOUND", "없는 API입니다.", 404)
    ensure_ready()
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인하면 보관함을 볼 수 있어요.", 401)
    items = _items_for_user(u["id"])
    resp = jsonify({"loggedIn": True, "items": items, "counts": _counts(items),
                    "retentionDays": config.report_retention_days()})
    return _no_store(resp)


@bp.post("/api/library/claim")
def api_library_claim():
    """비회원 주문을 지금 로그인한 카카오 계정에 귀속한다."""
    if not is_enabled():
        return _error("NOT_FOUND", "없는 API입니다.", 404)
    ensure_ready()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인한 뒤 연결할 수 있어요.", 401)
    allowed, retry = _rate_ok("claim:" + _client_key())
    if not allowed:
        resp = jsonify({"error": {"code": "RATE_LIMITED", "message": "잠시 후 다시 시도해 주세요."}})
        resp.status_code = 429
        resp.headers["Retry-After"] = str(retry)
        return _no_store(resp)

    body = request.get_json(silent=True) or {}
    if not isinstance(body, dict):
        return _error("INVALID_JSON", "요청 본문을 해석할 수 없습니다.", 400)

    codes = body.get("codes")
    single_code = body.get("code")
    order_no = str(body.get("orderNo") or body.get("orderId") or body.get("orderToken") or "").strip()
    email = str(body.get("email") or "").strip()
    name = str(body.get("name") or "").strip()
    birth = body.get("birth")

    # ---------- ① 풀이 번호(8자리) ----------
    if codes is not None or single_code is not None:
        if isinstance(codes, str):
            codes = [codes]
        raw_list = codes if isinstance(codes, list) else ([single_code] if single_code is not None else [])
        raw_list = raw_list[:MAX_CODES_PER_CALL]
        if not raw_list:
            return _error("INVALID_INPUT", "연결할 풀이 번호를 넣어 주세요.", 400)
        if not email:
            return _error("CLAIM_VERIFY_REQUIRED",
                          "결제할 때 적은 이메일을 함께 넣어 주세요. 본인 확인을 위해 필요해요.", 400)
        claimed, skipped = [], []
        for raw in raw_list:
            code = latpeed.normalize_draft_code(raw) if isinstance(raw, str) else None
            if not code:
                skipped.append({"code": str(raw)[:12], "reason": "invalid"})
                continue
            order = _find_order_by_code(code)
            if not order:
                skipped.append({"code": code, "reason": "not_found"})
                continue
            if not _claim_email_ok(order, email):
                # 번호는 있지만 이메일이 다르면 '없는 번호'와 똑같이 답한다(번호 존재 여부 노출 금지)
                log.info("[library] claim rejected: email mismatch method=code")
                skipped.append({"code": code, "reason": "not_found"})
                continue
            res = _claim_order_for_user(u["id"], order, "code", draft_code=code)
            if res["status"] in ("claimed", "already"):
                claimed.append({"code": code, "method": "code", "alreadyOwned": res["status"] == "already",
                                "item": res["item"]})
            else:
                skipped.append({"code": code, "reason": res["status"]})
        # 번호 하나만 보낸 경우(화면의 '연결하기') → 못 찾으면 404/400으로 분명하게 거절
        if single_code is not None and codes is None and not claimed and skipped:
            reason = skipped[0]["reason"]
            if reason == "invalid":
                return _error("INVALID_CODE", "번호를 다시 확인해 주세요.", 400)
            if reason == "not_found":
                return _error("CLAIM_NOT_FOUND", "번호와 결제할 때 적은 이메일이 일치하는 주문을 찾을 수 없어요. 다시 확인해 주세요.", 404)
            if reason == "not_paid":
                return _error("CLAIM_NOT_PAID", "아직 결제가 끝나지 않은 번호예요.", 409)
            if reason == "already_claimed":
                return _error("CLAIMED_BY_OTHER", "이미 다른 계정에 연결된 풀이예요.", 409)
        return _no_store(jsonify({"claimed": claimed, "skipped": skipped}))

    # ---------- ② 주문번호(orderId) ----------
    if order_no:
        if not _ORDER_NO_RE.match(order_no):
            return _error("INVALID_INPUT", "주문번호를 다시 확인해 주세요.", 400)
        if not email:
            return _error("CLAIM_VERIFY_REQUIRED",
                          "결제할 때 적은 이메일을 함께 넣어 주세요. 본인 확인을 위해 필요해요.", 400)
        order = _find_order_by_no(order_no)
        if not order or not _claim_email_ok(order, email):
            if order:
                log.info("[library] claim rejected: email mismatch method=order_no")
            return _error("CLAIM_NOT_FOUND", "주문번호와 결제할 때 적은 이메일이 일치하는 주문을 찾을 수 없어요. 다시 확인해 주세요.", 404)
        res = _claim_order_for_user(u["id"], order, "order_no")
        if res["status"] in ("claimed", "already"):
            return _no_store(jsonify({"claimed": [{"method": "order_no", "alreadyOwned": res["status"] == "already",
                                                   "item": res["item"]}], "skipped": []}))
        if res["status"] == "not_paid":
            return _error("CLAIM_NOT_PAID", "아직 결제가 끝나지 않은 주문이에요.", 409)
        return _error("CLAIMED_BY_OTHER", "이미 다른 계정에 연결된 주문이에요.", 409)

    # ---------- ③ 이메일 찾기 — 본인 확인 최소 가드(이름 + 생년월일) ----------
    if email:
        if "@" not in email or len(email) > 120:
            return _error("INVALID_INPUT", "이메일을 다시 확인해 주세요.", 400)
        ymd = _parse_birth_ymd(birth)
        if not name or not ymd:
            return _error("CLAIM_VERIFY_REQUIRED",
                          "이메일로 찾으려면 주문 때 적은 이름과 생년월일을 함께 확인해 주세요.", 400)
        try:
            nb, nm, nd = ymd
            datetime(int(nb), int(nm), int(nd))
        except Exception:
            return _error("INVALID_INPUT", "생년월일을 다시 확인해 주세요.", 400)
        c = _connect()
        try:
            rows = c.execute(
                "SELECT * FROM orders WHERE lower(email_to)=? AND status IN ('paid','refunded') "
                "ORDER BY created_at DESC LIMIT 50", (email.lower(),)).fetchall()
        finally:
            c.close()
        matched = [dict(r) for r in rows
                   if str(r["customer_name"] or "").strip() == name and _order_birth_matches(dict(r), ymd)]
        if not matched:
            return _error("CLAIM_NOT_FOUND", "주문 정보가 일치하지 않아요. 이메일·이름·생년월일을 확인해 주세요.", 404)
        claimed, skipped = [], []
        for order in matched[:MAX_CODES_PER_CALL]:
            res = _claim_order_for_user(u["id"], order, "email")
            if res["status"] in ("claimed", "already"):
                claimed.append({"method": "email", "alreadyOwned": res["status"] == "already", "item": res["item"]})
            else:
                skipped.append({"orderToken": order["order_token"][:8] + "…", "reason": res["status"]})
        if not claimed and skipped and all(s["reason"] == "already_claimed" for s in skipped):
            return _error("CLAIMED_BY_OTHER", "이미 다른 계정에 연결된 주문이에요.", 409)
        return _no_store(jsonify({"claimed": claimed, "skipped": skipped}))

    return _error("INVALID_INPUT", "연결할 풀이 번호나 주문번호를 넣어 주세요.", 400)


@bp.post("/api/library/free")
def api_library_free():
    """무료 풀이 요약 스냅샷 저장(선택 기능). 민감정보는 넣지 않는다 — 키 최소 3개만."""
    if not is_enabled():
        return _error("NOT_FOUND", "없는 API입니다.", 404)
    ensure_ready()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인한 뒤 저장할 수 있어요.", 401)
    body = request.get_json(silent=True) or {}
    if not isinstance(body, dict):
        return _error("INVALID_JSON", "요청 본문을 해석할 수 없습니다.", 400)
    saved_key = str(body.get("savedKey") or "").strip()
    title = str(body.get("title") or "").strip()[:80]
    topic = str(body.get("topic") or "free").strip()[:20]
    reading = body.get("reading")
    if not _SAVED_KEY_RE.match(saved_key):
        return _error("INVALID_INPUT", "savedKey 형식이 올바르지 않습니다.", 400)
    if not title:
        return _error("INVALID_INPUT", "제목이 필요합니다.", 400)
    if topic not in tuple(config.ALLOWED_TOPICS) + ("newyear", "free"):
        topic = "free"
    if not isinstance(reading, dict):
        return _error("INVALID_INPUT", "reading 요약이 필요합니다.", 400)
    blob = json.dumps(reading, ensure_ascii=False)
    if len(blob.encode("utf-8")) > MAX_READING_BYTES:
        return _error("INVALID_INPUT", "요약이 너무 큽니다.", 400)

    ex = _existing_owner(saved_key=saved_key, user_id=u["id"])
    if ex:
        return _no_store(jsonify({"item": _item_from_owner(ex), "alreadyOwned": True}))
    c = _connect()
    try:
        n = c.execute("SELECT COUNT(*) AS n FROM order_owners WHERE user_id=? AND kind='free'",
                      (u["id"],)).fetchone()["n"]
    finally:
        c.close()
    if n >= MAX_FREE_PER_USER:
        return _error("LIBRARY_LIMIT", "무료 풀이 보관은 200개까지예요.", 409)
    now = _now_iso()
    c = _connect()
    try:
        cur = c.execute(
            "INSERT INTO order_owners(user_id, order_token, draft_code, claim_method, kind, saved_key, title, "
            "topic, product_id, amount, deliverable_type, reading_json, saved_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (u["id"], None, None, "free", "free", saved_key, title, topic, None, 0, "free", blob, now))
        c.commit()
        r = c.execute("SELECT * FROM order_owners WHERE id=?", (cur.lastrowid,)).fetchone()
        return _no_store(jsonify({"item": _item_from_owner(dict(r)), "alreadyOwned": False}))
    finally:
        c.close()


@bp.post("/api/library/<int:item_id>/hide")
def api_library_hide(item_id: int):
    """보관함에서 지우기(숨김). 본인 소유만. 주문·PDF 링크는 그대로."""
    if not is_enabled():
        return _error("NOT_FOUND", "없는 API입니다.", 404)
    ensure_ready()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인한 뒤 이용할 수 있어요.", 401)
    c = _connect()
    try:
        r = c.execute("SELECT * FROM order_owners WHERE id=?", (item_id,)).fetchone()
        if not r or r["user_id"] != u["id"]:
            return _error("NOT_FOUND", "보관함에서 찾을 수 없어요.", 404)
        c.execute("UPDATE order_owners SET hidden_at=? WHERE id=? AND user_id=?", (_now_iso(), item_id, u["id"]))
        c.commit()
        return _no_store(jsonify({"ok": True}))
    finally:
        c.close()


@bp.get("/api/library/<int:item_id>")
def api_library_item(item_id: int):
    """항목 하나 + 열기 경로. 만료·파기면 410 REPORT_EXPIRED."""
    if not is_enabled():
        return _error("NOT_FOUND", "없는 API입니다.", 404)
    ensure_ready()
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인하면 보관함을 볼 수 있어요.", 401)
    c = _connect()
    try:
        r = c.execute("SELECT * FROM order_owners WHERE id=? AND user_id=? AND hidden_at IS NULL",
                      (item_id, u["id"])).fetchone()
    finally:
        c.close()
    if not r:
        return _error("NOT_FOUND", "보관함에서 찾을 수 없어요.", 404)
    row = dict(r)
    order = db.get_by_token(row["order_token"]) if row.get("order_token") else None
    item = _item_from_owner(row, order)
    if row["kind"] == "order" and item["reason"] == "expired":
        return _error("REPORT_EXPIRED", "보관 기간이 지난 풀이예요.", 410, {"item": item})
    if row["kind"] == "free":
        try:
            reading = json.loads(row.get("reading_json") or "{}")
        except Exception:
            reading = {}
        return _no_store(jsonify({"item": item, "reading": reading}))
    return _no_store(jsonify({"item": item, "openPath": item["openPath"], "pdfPath": item["pdfPath"]}))
