# -*- coding: utf-8 -*-
"""카카오 로그인 20% 할인 쿠폰 (KAKAO20) — 2026-12-31 v33.

GET /api/kakao/coupon  (화면 v33 계약 — 클로드 v33c)
  · COUPON_20_ENABLED=0(기본) 또는 카카오 로그인 꺼짐 → {"state":"off"}
  · 로그인 전(비로그인)                                → {"state":"none"}
  · 로그인·아직 안 씀                                  → {"state":"ready","items":{...4개...}}
  · 로그인·이미 씀(1인 1회)                            → {"state":"used"}

  items: topic_990 792 · newyear_990 2392 · topic_9900 7920 · topic_19800 15840
  url  : https://www.latpeed.com/products/{nmmWR|edFxr|gm68X|3yJN5}?coupon_code=KAKAO20
  until: 래피드 쿠폰은 무기한(유효기간 OFF) → until 키를 넣지 않는다(화면은 until 이 없으면 날짜 없이 표시)

used 판정(서버) — 아래 중 하나라도 있으면 used
  ① coupon_uses 행(user_id) — 할인가 결제 웹훅 때 기록(record_coupon_use)
  ② orders: 이 회원의 보관함(order_owners) 또는 풀이 번호 주인(draft_owners)의
            결제 완료 주문 금액이 할인가 4종(792/2392/7920/15840)
  ③ orders: 이 회원의 카카오 메일(email_to)과 같고 할인가로 결제 완료된 주문(신년처럼 풀이 번호 없는 결제)

개인정보
  · 응답에는 회원번호·닉네임·메일·주문번호를 넣지 않는다(state·금액·공개 상품 URL 뿐).
  · 로그에도 이메일 원문을 남기지 않는다.
"""
from __future__ import annotations

import logging
import sqlite3
from datetime import datetime, timezone

from flask import Blueprint, jsonify

from . import config, db, kakao_schema

log = logging.getLogger("coupon")

bp = Blueprint("coupon_api", __name__)

COUPON_CODE = "KAKAO20"
COUPON_DISCOUNT_PRICE = {
    "topic_990": 792,
    "newyear_990": 2392,
    "topic_9900": 7920,
    "topic_19800": 15840,
}
COUPON_PRICE_TO_PRODUCT = {v: k for k, v in COUPON_DISCOUNT_PRICE.items()}

# 래피드 공개 상품 주소 — 소문자 코드는 그대로 둔다(대소문자 구분).
COUPON_ITEMS = {
    "topic_990": {
        "amount": 792,
        "url": "https://www.latpeed.com/products/nmmWR?coupon_code=KAKAO20",
    },
    "newyear_990": {
        "amount": 2392,
        "url": "https://www.latpeed.com/products/edFxr?coupon_code=KAKAO20",
    },
    "topic_9900": {
        "amount": 7920,
        "url": "https://www.latpeed.com/products/gm68X?coupon_code=KAKAO20",
    },
    "topic_19800": {
        "amount": 15840,
        "url": "https://www.latpeed.com/products/3yJN5?coupon_code=KAKAO20",
    },
}

_DISCOUNT_AMOUNTS = tuple(sorted(COUPON_PRICE_TO_PRODUCT.keys()))
_AMOUNT_PLACEHOLDERS = ",".join("?" for _ in _DISCOUNT_AMOUNTS)

_schema_ready = False


def _ensure_schema() -> None:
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


def _no_store(payload, status: int = 200):
    resp = jsonify(payload)
    resp.status_code = status
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["Pragma"] = "no-cache"
    return resp


def coupon_items() -> dict:
    """화면에 내려 줄 4개 상품 할인가·URL 사본."""
    return {k: {"amount": v["amount"], "url": v["url"]} for k, v in COUPON_ITEMS.items()}


# ---------------------------------------------------------------------------
# used 판정
# ---------------------------------------------------------------------------
def _coupon_used(user_id: int, email: str | None) -> bool:
    """이 회원이 20% 쿠폰을 이미 썼는가 — ① 쿠폰 기록 ② 할인가 결제 주문."""
    uid = int(user_id)
    c = _connect()
    try:
        try:
            r = c.execute("SELECT 1 FROM coupon_uses WHERE user_id=? LIMIT 1", (uid,)).fetchone()
            if r:
                return True
        except sqlite3.OperationalError:
            pass  # 표가 아직 없으면(초기 배포) 주문 기록으로만 판정한다

        # ②-a 보관함 자동 저장 경로 — order_owners (amount 는 v33 이후 실제 결제액)
        try:
            r = c.execute(
                "SELECT 1 FROM order_owners oo JOIN orders o ON o.order_token = oo.order_token "
                "WHERE oo.user_id=? AND o.status IN ('paid','refunded') "
                f"AND o.amount IN ({_AMOUNT_PLACEHOLDERS}) LIMIT 1",
                (uid, *_DISCOUNT_AMOUNTS)).fetchone()
            if r:
                return True
        except sqlite3.OperationalError:
            pass

        # ②-b 풀이 번호 주인 경로 — draft_owners
        try:
            r = c.execute(
                "SELECT 1 FROM draft_owners d JOIN orders o ON o.draft_code = d.draft_code "
                "WHERE d.user_id=? AND o.status IN ('paid','refunded') "
                f"AND o.amount IN ({_AMOUNT_PLACEHOLDERS}) LIMIT 1",
                (uid, *_DISCOUNT_AMOUNTS)).fetchone()
            if r:
                return True
        except sqlite3.OperationalError:
            pass

        # ③ 카카오 계정 메일이 같은 할인가 결제(신년 등 풀이 번호 없는 결제)
        em = str(email or "").strip().lower()
        if em:
            r = c.execute(
                "SELECT 1 FROM orders WHERE status IN ('paid','refunded') AND lower(email_to)=? "
                f"AND amount IN ({_AMOUNT_PLACEHOLDERS}) LIMIT 1",
                (em, *_DISCOUNT_AMOUNTS)).fetchone()
            if r:
                return True
        return False
    finally:
        c.close()


# ---------------------------------------------------------------------------
# 결제 완료 시 사용 기록 — latpeed.create_order_from_payload 에서 호출
# ---------------------------------------------------------------------------
def _user_id_for_order(order: dict, c: sqlite3.Connection) -> int | None:
    """할인가 결제 주문의 회원 id — 풀이 번호 주인 → 보관함 → 카카오 메일 순."""
    code = str(order.get("draft_code") or "").strip().upper()
    if code:
        try:
            r = c.execute(
                "SELECT d.user_id FROM draft_owners d JOIN users u ON u.id = d.user_id "
                "WHERE d.draft_code=?", (code,)).fetchone()
            if r:
                return int(r["user_id"])
        except sqlite3.OperationalError:
            pass
    token = str(order.get("order_token") or "")
    if token:
        try:
            r = c.execute("SELECT user_id FROM order_owners WHERE order_token=? LIMIT 1",
                          (token,)).fetchone()
            if r:
                return int(r["user_id"])
        except sqlite3.OperationalError:
            pass
    em = str(order.get("email_to") or "").strip().lower()
    if em:
        try:
            rows = c.execute("SELECT id FROM users WHERE lower(email)=?", (em,)).fetchall()
            if len(rows) == 1:
                return int(rows[0]["id"])
        except sqlite3.OperationalError:
            pass
    return None


def record_coupon_use(order: dict) -> dict | None:
    """결제 완료 주문이 할인가(792/2392/7920/15840)면 coupon_uses 에 1회 기록(멱등).

    반환: {"status":"recorded"|"already"|"not_discount"|"no_user", "userId":..} | None
    """
    if not order or order.get("status") != "paid":
        return None
    try:
        amount = int(order.get("amount") or 0)
    except Exception:
        return None
    product_id = COUPON_PRICE_TO_PRODUCT.get(amount)
    if not product_id:
        return {"status": "not_discount"}
    _ensure_schema()
    c = _connect()
    try:
        uid = _user_id_for_order(order, c)
        if not uid:
            log.info("[coupon] discount order has no member — not recorded (amount=%s)", amount)
            return {"status": "no_user"}
        row = c.execute("SELECT kakao_id FROM users WHERE id=?", (uid,)).fetchone()
        kakao_id = str(row["kakao_id"]) if row else None
        cur = c.execute(
            "INSERT OR IGNORE INTO coupon_uses(user_id, kakao_id, order_token, product_id, amount, "
            "coupon_code, used_at) VALUES(?,?,?,?,?,?,?)",
            (uid, kakao_id, str(order.get("order_token") or ""), product_id, amount, COUPON_CODE, _now_iso()))
        c.commit()
        status = "recorded" if cur.rowcount == 1 else "already"
        if cur.rowcount == 1:
            log.info("[coupon] used recorded user_id=%s product=%s amount=%s", uid, product_id, amount)
        return {"status": status, "userId": uid}
    finally:
        c.close()


# ---------------------------------------------------------------------------
# GET /api/kakao/coupon
# ---------------------------------------------------------------------------
@bp.get("/api/kakao/coupon")
def api_kakao_coupon():
    from . import kakao_auth

    try:
        if not config.coupon_20_enabled() or not kakao_auth.is_enabled():
            return _no_store({"state": "off"})
        u = kakao_auth.current_user()
        if not u or not u.get("id"):
            return _no_store({"state": "none"})
        if _coupon_used(int(u["id"]), u.get("email")):
            return _no_store({"state": "used"})
        return _no_store({"state": "ready", "items": coupon_items()})
    except Exception as e:  # noqa: BLE001
        # 실패하면 화면은 쿠폰 글을 지우고 정가로 판다(안전한 쪽으로 닫힘).
        log.warning("[coupon] state failed — closed: %s", type(e).__name__)
        return _no_store({"state": "off"})
