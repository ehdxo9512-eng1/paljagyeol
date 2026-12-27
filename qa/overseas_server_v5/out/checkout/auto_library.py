# -*- coding: utf-8 -*-
"""보관함 자동 저장 (2026-12-26) — 카카오 로그인 상태에서 결제하면 번호·이메일 입력 없이 보관함에 담는다.

  ① POST /api/drafts  : 세션 쿠키(pj_session)가 유효하면 draft_owners(draft_code → user_id) 기록.
                        비로그인·세션 없음 → 아무 것도 하지 않는다(기존과 100% 동일).
  ② 래피드 웹훅(paid) : 주문의 draft_code 에 주인이 있으면 order_owners 에
                        claim_method='auto_paid' 로 INSERT OR IGNORE (멱등).
  ③ GET /api/library  : 기존 그대로 order_owners 를 읽는다 → 번호·이메일 입력 없이 바로 보인다.

보안
  · user_id 는 서버가 세션 쿠키(kakao_auth.current_user)에서만 읽는다 — 요청 본문을 신뢰하지 않는다.
  · draft_owners 는 POST /api/drafts 가 새로 발급한 번호에만 쓴다(임의 번호를 다른 계정에 붙이는 경로 없음).
  · 한 주문(order_token)에는 주인을 하나만 둔다 — 이미 order_owners 행이 있으면 건드리지 않는다.
  · 기존 수동 연결(/api/library/claim)의 '결제 이메일 일치' 규칙은 그대로이며 이 모듈은 관여하지 않는다.
  · 새 테이블 draft_owners 만 추가한다(orders · draft_codes · order_owners 스키마 변경 0).
"""
from __future__ import annotations

import logging
import sqlite3
from datetime import datetime, timezone

from . import db, kakao_schema

log = logging.getLogger("auto-library")

_schema_ready = False


def _ensure_schema() -> None:
    """draft_owners 가 없으면 만든다(멱등 · 기존 테이블 무변경)."""
    global _schema_ready
    if _schema_ready:
        return
    kakao_schema.ensure_kakao_schema_at(db.db_path())
    _schema_ready = True


def _connect() -> sqlite3.Connection:
    c = sqlite3.connect(db.db_path(), timeout=30)
    c.row_factory = sqlite3.Row
    return c


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _clean_code(raw) -> str:
    return str(raw or "").strip().upper()


# ---------------------------------------------------------------------------
# ① POST /api/drafts — 이 풀이 번호의 주인 기록
# ---------------------------------------------------------------------------
def remember_draft_owner(draft_code: str, user_id=None, logger=None):
    """풀이 번호 → 로그인 사용자(user_id). 세션이 없으면 False(아무 것도 하지 않음).

    결제 전 입력값 초안(POST /api/drafts)을 만든 그 순간의 로그인 세션을 번호에 묶어 두면,
    래피드 웹훅으로 결제가 확인됐을 때 번호·이메일을 다시 묻지 않고 보관함에 담긴다.
    """
    lg = logger or log
    code = _clean_code(draft_code)
    if len(code) != 8:
        return False
    if user_id is None:
        try:
            from . import kakao_auth
            u = kakao_auth.current_user()      # 쿠키 pj_session → sessions·users 조회(만료·탈퇴 컷). 읽기만.
        except Exception as e:                 # 로그인 테이블이 없거나 세션 조회 실패 → 비로그인으로 취급
            lg.info("[auto-library] session lookup skipped: %s", type(e).__name__)
            return False
        if not u or not u.get("id"):
            return False                       # 비로그인 → 기존과 100% 동일(아무 것도 저장 안 함)
        user_id = int(u["id"])

    _ensure_schema()
    now = _now_iso()
    c = _connect()
    try:
        # 탈퇴로 users 에서 사라진 주인의 잔여 행 정리(개인정보 없음 · 참조만).
        try:
            c.execute("DELETE FROM draft_owners WHERE user_id NOT IN (SELECT id FROM users)")
        except sqlite3.OperationalError:
            pass
        cur = c.execute(
            "INSERT OR IGNORE INTO draft_owners(draft_code, user_id, created_at) VALUES(?,?,?)",
            (code, int(user_id), now))
        c.commit()
        row = c.execute("SELECT user_id FROM draft_owners WHERE draft_code=?", (code,)).fetchone()
        ok = bool(row) and int(row["user_id"]) == int(user_id)
        if ok and cur.rowcount == 1:
            lg.info("[auto-library] draft owner saved user_id=%s", int(user_id))   # 번호·닉네임은 로그에 남기지 않는다
        return ok
    finally:
        c.close()


# ---------------------------------------------------------------------------
# ② 래피드 웹훅(paid) — 주문을 보관함에 자동으로 담기
# ---------------------------------------------------------------------------
def get_draft_owner(draft_code: str):
    """풀이 번호의 주인 user_id (없거나 탈퇴한 사용자면 None)."""
    code = _clean_code(draft_code)
    if not code:
        return None
    _ensure_schema()
    c = _connect()
    try:
        r = c.execute(
            "SELECT d.user_id FROM draft_owners d JOIN users u ON u.id = d.user_id WHERE d.draft_code=?",
            (code,)).fetchone()
        return int(r["user_id"]) if r else None
    finally:
        c.close()


def _title_for_order(order: dict) -> str:
    """보관함 카드 제목 — 수동 연결(library_api)과 같은 규칙을 그대로 쓴다."""
    try:
        from . import library_api
        return library_api._title_for_order(order)
    except Exception:
        return str(order.get("product_name") or "풀이")[:60]


def link_order_owner(order):
    """paid 주문 1건을 draft_owners 주인의 order_owners 에 자동 INSERT (INSERT OR IGNORE · 멱등).

    반환: {"status": "linked"|"already"|"already_claimed"|"no_owner"|"no_draft"|"not_paid"} | None
    """
    if not order:
        return None
    if order.get("status") != "paid":
        return {"status": "not_paid"}
    token = str(order.get("order_token") or "")
    code = _clean_code(order.get("draft_code"))
    if not token or not code:
        return {"status": "no_draft"}
    uid = get_draft_owner(code)
    if not uid:
        return {"status": "no_owner"}

    now = _now_iso()
    c = _connect()
    try:
        # 한 주문에는 주인 하나 — 이미(수동 연결 포함) 주인이 있으면 그대로 둔다.
        ex = c.execute("SELECT id, user_id FROM order_owners WHERE order_token=? LIMIT 1",
                       (token,)).fetchone()
        if ex:
            if int(ex["user_id"]) == uid:
                return {"status": "already", "userId": uid, "ownerId": ex["id"]}
            return {"status": "already_claimed"}
        cur = c.execute(
            "INSERT OR IGNORE INTO order_owners(user_id, order_token, draft_code, claim_method, kind, title, "
            "topic, product_id, amount, deliverable_type, saved_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (uid, token, code, "auto_paid", "order", _title_for_order(order), order.get("topic"),
             order.get("product_id"), order.get("amount"), order.get("deliverable_type") or "pdf", now))
        c.commit()
        row = c.execute("SELECT * FROM order_owners WHERE user_id=? AND order_token=?", (uid, token)).fetchone()
        if not row:
            return {"status": "already_claimed"}
        if cur.rowcount == 1:
            log.info("[auto-library] auto-saved order to library user_id=%s", uid)
            try:
                db.add_event(token, "library_auto_saved",
                             {"userId": uid, "via": "draft_owner", "claimMethod": "auto_paid"})
            except Exception:
                pass
            return {"status": "linked", "userId": uid, "ownerId": row["id"]}
        return {"status": "already", "userId": uid, "ownerId": row["id"]}
    finally:
        c.close()
