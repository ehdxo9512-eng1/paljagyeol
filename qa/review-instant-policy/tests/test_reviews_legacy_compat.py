# -*- coding: utf-8 -*-
"""reviews_api.py 단위·API 시험 — 표준 unittest (pytest 로도 실행 가능).

    python3 -m unittest -v test_reviews_api.py
    python3 -m pytest -q test_reviews_api.py

임시 SQLite 파일만 사용한다. 라이브 DB·서버는 건드리지 않는다.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from flask import Flask  # noqa: E402

import reviews_api as RV  # noqa: E402

# 라이브 orders 테이블에서 후기 API 가 읽는 컬럼만 추린 최소 스텁(시험용)
ORDERS_STUB = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_token TEXT UNIQUE,
    payment_id TEXT UNIQUE,
    status TEXT,
    topic TEXT,
    customer_name TEXT,
    birth_json TEXT,
    draft_code TEXT,
    paid_at TEXT
);
CREATE TABLE IF NOT EXISTS order_owners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    order_token TEXT,
    draft_code TEXT,
    hidden_at TEXT
);
"""


def make_app(db_path, **kw):
    app = Flask(__name__)
    app.config["TESTING"] = True
    bp = RV.create_reviews_blueprint(db_path, **kw)
    app.register_blueprint(bp)
    return app


def seed_orders(db_path):
    c = sqlite3.connect(str(db_path))
    c.executescript(ORDERS_STUB)
    # (order_token, payment_id, status, topic, customer_name, birth_json, draft_code, paid_at)
    rows = [
        ("tok_paid_1", "pay_1", "paid", "newyear", "홍길동",
         json.dumps({"calendar": "solar", "y": 1997, "m": 4, "d": 12}), "ABCD2345", "2026-12-26T01:00:00+00:00"),
        ("tok_paid_2", "pay_2", "paid", "baby", "김산모",
         json.dumps({"calendar": "solar", "y": 1990, "m": 5, "d": 5}), "BABY2345", "2026-12-25T01:00:00+00:00"),
        ("tok_paid_3", "pay_3", "paid", "love", "이사랑",
         json.dumps({"calendar": "solar", "y": 1992, "m": 3, "d": 15}), "LOVE2345", "2026-12-25T02:00:00+00:00"),
        ("tok_refund_4", "pay_4", "refunded", "wealth", "박환불", "{}", "RFND2345", None),
        ("tok_paid_5", "pay_5", "paid", "wealth", "최음력",
         json.dumps({"calendar": "lunar", "y": 1995, "m": 3, "d": 4, "leap": False}), "LUNR2345", "2026-12-24T01:00:00+00:00"),
        ("tok_owner_6", "pay_6", "paid", "relation", "정주인",
         json.dumps({"calendar": "solar", "y": 1995, "m": 3, "d": 4}), "OWNR2345", "2026-12-24T02:00:00+00:00"),
        ("tok_owner_6b", "pay_6b", "paid", "relation", "정보관",
         json.dumps({"calendar": "solar", "y": 1991, "m": 6, "d": 10}), None, "2026-12-24T02:30:00+00:00"),
        ("tok_only_token7", "pay_7", "paid", "work", "한토큰", "{}", "ONLYTOKEN7", "2026-12-24T03:00:00+00:00"),
    ]
    for r in rows:
        c.execute(
            "INSERT INTO orders(order_token, payment_id, status, topic, customer_name, birth_json, draft_code, paid_at)"
            " VALUES(?,?,?,?,?,?,?,?)", r)
    # 카카오 로그인 사용자 7 의 보관함에만 있는 풀이 번호 KOAK2345 (orders.draft_code 는 NULL)
    c.execute("INSERT INTO order_owners(user_id, order_token, draft_code, hidden_at) VALUES(7,?,?,NULL)",
              ("tok_owner_6", "OWNR2345"))
    c.execute("INSERT INTO order_owners(user_id, order_token, draft_code, hidden_at) VALUES(7,?,?,NULL)",
              ("tok_owner_6b", "KOAK2345"))
    c.commit()
    c.close()


class ReviewUnitTests(unittest.TestCase):
    def test_mask_name(self):
        self.assertEqual(RV.mask_name("인형준"), "인*준")
        self.assertEqual(RV.mask_name("김영"), "김*")
        self.assertEqual(RV.mask_name("김영희"), "김*희")
        self.assertEqual(RV.mask_name("홍길동님"), "홍**님")
        self.assertEqual(RV.mask_name("인"), "인*")
        self.assertEqual(RV.mask_name(""), "익명")
        self.assertEqual(RV.mask_name("   "), "익명")
        self.assertEqual(RV.mask_name(None), "익명")
        self.assertEqual(RV.mask_name("인*준"), "인*준")  # 두 번 가리지 않음
        self.assertEqual(RV.mask_name(" 아 주"), "아*")

    def test_clean_text(self):
        self.assertEqual(RV.clean_text("  안녕\n하세요\t반가워요  "), "안녕 하세요 반가워요")
        self.assertEqual(RV.clean_text("<b>굵게</b> 적었어요"), "굵게 적었어요")
        self.assertEqual(RV.clean_text("<script>alert(1)</script>안녕하세요"), "alert(1)안녕하세요")
        self.assertNotIn("<", RV.clean_text("a<b>c"))
        self.assertEqual(RV.clean_text(None), "")

    def test_is_blocked(self):
        self.assertTrue(RV.is_blocked("연락 주세요 010-1234-5678"))
        self.assertTrue(RV.is_blocked("여기 보세요 https://evil.example"))
        self.assertTrue(RV.is_blocked("www.example.com"))
        self.assertTrue(RV.is_blocked("텔레그램 주세요"))
        self.assertTrue(RV.is_blocked("인스타 @abc_def 해요"))
        self.assertTrue(RV.is_blocked("시발 진짜"))
        self.assertFalse(RV.is_blocked("차분하게 읽어 보니 도움이 많이 됐어요."))
        self.assertFalse(RV.is_blocked("숫자 2027년 3월이 기대돼요"))
        self.assertFalse(RV.is_blocked("10자 이상 써야 하는구나"))

    def test_ilju_from_solar_anchors(self):
        self.assertEqual(RV.ilju_from_solar(1949, 10, 1), "갑자")
        self.assertEqual(RV.ilju_from_solar(2000, 1, 1), "무오")
        self.assertEqual(RV.ilju_from_solar(1997, 4, 12), "갑신")
        self.assertEqual(RV.ilju_from_solar(1992, 3, 15), "경인")
        self.assertEqual(RV.ilju_from_solar(1995, 3, 4), "갑오")

    def test_zodiac_from_year(self):
        self.assertEqual(RV.zodiac_from_year(1997), "축")
        self.assertEqual(RV.zodiac_from_year(1992), "신")
        self.assertEqual(RV.zodiac_from_year(1995), "해")
        self.assertEqual(RV.zodiac_from_year(2000), "진")

    def test_kst_date(self):
        self.assertEqual(RV._kst_date("2026-12-26T03:20:00+00:00"), "2026.12.26")
        self.assertEqual(RV._kst_date("2026-12-25T16:30:00+00:00"), "2026.12.26")  # UTC 16:30 → KST 01:30
        self.assertEqual(RV._kst_date(""), "")

    def test_order_token_hash_16(self):
        h = RV.order_token_hash("tok_paid_1")
        self.assertEqual(len(h), 16)
        self.assertEqual(h, RV.order_token_hash("tok_paid_1"))
        self.assertNotEqual(h, RV.order_token_hash("tok_paid_2"))


class ReviewsApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="rv_test_")
        self.db = str(Path(self.tmp) / "test.db")
        seed_orders(self.db)
        self.app = make_app(self.db)
        self.c = self.app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---- helpers ----
    def post(self, **body):
        base = {"orderCode": "ABCD2345", "nickname": "인형준", "rating": 5,
                "body": "성향이 잘 맞는 부분이 많아서 도움이 많이 됐어요.", "consent": True}
        base.update(body)
        return self.c.post("/api/reviews", json=base)

    def make_visible(self, rid):
        c = sqlite3.connect(self.db)
        c.execute("UPDATE reviews SET is_visible=1, visible_at=? WHERE id=?", (RV.now_iso(), rid))
        c.commit()
        c.close()

    # ---- GET: 빈 상태 ----
    def test_get_empty(self):
        r = self.c.get("/api/reviews")
        self.assertEqual(r.status_code, 200)
        d = r.get_json()
        self.assertEqual(d["ok"], True)
        self.assertEqual(d["total"], 0)
        self.assertEqual(d["count"], 0)
        self.assertEqual(d["average"], 0.0)
        self.assertEqual(d["page"], 1)
        self.assertEqual(d["pages"], 1)
        self.assertEqual(d["reviews"], [])
        self.assertIn("public", r.headers.get("Cache-Control", ""))

    def test_get_invalid_page(self):
        r = self.c.get("/api/reviews?page=abc")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "INVALID_INPUT")

    # ---- POST: 검증 ----
    def test_post_consent_required(self):
        r = self.post(consent=False)
        self.assertEqual(r.status_code, 400)
        e = r.get_json()["error"]
        self.assertEqual(e["code"], "REVIEW_CONSENT_REQUIRED")
        self.assertEqual(e["field"], "consent")

    def test_post_rating_invalid(self):
        for bad in (0, 6, None, "five"):
            r = self.post(rating=bad)
            self.assertEqual(r.status_code, 400, bad)
            e = r.get_json()["error"]
            self.assertEqual(e["code"], "REVIEW_RATING_INVALID")
            self.assertEqual(e["field"], "rating")

    def test_post_body_length(self):
        r = self.post(body="아홉자입니다")  # 6자
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_BODY_LENGTH")
        self.assertEqual(r.get_json()["error"]["field"], "body")
        r = self.post(body="가" * 301)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_BODY_LENGTH")

    def test_post_blocked(self):
        # 2026-12-29 즉시 게시 — 걸러낸 글이 아니라 is_visible=0 검토 보류로 저장한다(400 아님)
        for code, body in (("ABCD2345", "연락 주세요 010-2222-3333 으로"),
                           ("BABY2345", "여기 링크 확인 https://x.example"),
                           ("LOVE2345", "카톡주세요 같이 얘기해요")):
            r = self.post(orderCode=code, body=body)
            self.assertEqual(r.status_code, 201, body)
            d = r.get_json()
            self.assertEqual(d["status"], "pending", body)
            c = sqlite3.connect(self.db)
            c.row_factory = sqlite3.Row
            row = dict(c.execute("SELECT * FROM reviews WHERE id=?", (d["id"],)).fetchone())
            c.close()
            self.assertEqual(row["is_visible"], 0, body)

    def test_post_order_required(self):
        r = self.post(orderCode="")
        self.assertEqual(r.status_code, 400)
        e = r.get_json()["error"]
        self.assertEqual(e["code"], "REVIEW_ORDER_REQUIRED")
        self.assertEqual(e["field"], "orderCode")

    def test_post_order_not_found(self):
        r = self.post(orderCode="ZZZZ9999")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ORDER_NOT_FOUND")

    def test_post_order_not_paid(self):
        r = self.post(orderCode="RFND2345")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ORDER_NOT_PAID")

    def test_post_honeypot(self):
        r = self.post(website="http://bot.example")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_REJECTED")

    # ---- POST: 성공 흐름 ----
    def test_post_success_pending_not_visible(self):
        # 2026-12-29 즉시 게시 — 기본 auto_visible=1 이면 정상 후기는 바로 공개(is_visible=1)
        r = self.post()
        self.assertEqual(r.status_code, 201)
        d = r.get_json()
        self.assertEqual(d["ok"], True)
        self.assertEqual(d["status"], "published")
        self.assertIn("게시됐", d["message"])
        # 작성 직후 공개 목록 1건
        g = self.c.get("/api/reviews").get_json()
        self.assertEqual(g["total"], 1)
        # DB 확인
        c = sqlite3.connect(self.db)
        c.row_factory = sqlite3.Row
        row = dict(c.execute("SELECT * FROM reviews WHERE id=?", (d["id"],)).fetchone())
        c.close()
        self.assertEqual(row["is_visible"], 1)
        self.assertEqual(row["verified"], 1)
        self.assertEqual(row["nickname"], "인*준")
        self.assertEqual(row["topic"], "newyear")
        self.assertEqual(row["ilju"], "")      # 20:06 검수 — 일주 저장 안 함
        self.assertEqual(row["zodiac"], "")    # 20:06 검수 — 띠 저장 안 함
        self.assertEqual(row["rating"], 5)
        self.assertEqual(len(row["order_token_hash"]), 16)
        self.assertEqual(row["order_token_hash"], RV.order_token_hash("tok_paid_1"))
        self.assertNotIn("홍길동", json.dumps(row, ensure_ascii=False))  # 주문 이름은 쓰지 않는다

    def test_post_then_visible_public_payload(self):
        rid = self.post().get_json()["id"]
        self.make_visible(rid)
        d = self.c.get("/api/reviews").get_json()
        self.assertEqual(d["total"], 1)
        self.assertEqual(d["average"], 5.0)
        rv = d["reviews"][0]
        self.assertEqual(rv["rating"], 5.0)
        self.assertEqual(rv["nickname"], "인*준")
        self.assertEqual(rv["topic"], "newyear")
        self.assertEqual(rv["topicLabel"], "2027 신년")
        # 20:06 검수 — 공개 응답에 일주·띠·아바타 없음(개인 특정 방지)
        for k in ("ilju", "zodiac", "zodiacLabel", "avatar"):
            self.assertNotIn(k, rv)
        self.assertEqual(rv["verified"], True)
        self.assertRegex(rv["date"], r"^\d{4}\.\d{2}\.\d{2}$")
        self.assertNotIn("가격", json.dumps(rv, ensure_ascii=False))
        self.assertNotRegex(json.dumps(rv, ensure_ascii=False), r"\d원")

    def test_duplicate_order_409(self):
        self.assertEqual(self.post().status_code, 201)
        r = self.post()
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ALREADY_SUBMITTED")

    def test_low_rating_accepted_and_shown(self):
        rid = self.post(rating=1, body="제가 기대한 것이랑은 조금 달랐어요.").get_json()["id"]
        self.make_visible(rid)
        rv = self.c.get("/api/reviews").get_json()["reviews"][0]
        self.assertEqual(rv["rating"], 1.0)

    def test_baby_topic_label_hidden(self):
        r = self.post(orderCode="BABY2345", body="차분하게 읽어 볼 수 있어서 좋았어요.")
        self.assertEqual(r.status_code, 201)
        self.make_visible(r.get_json()["id"])
        g = self.c.get("/api/reviews")
        txt = g.get_data(as_text=True)
        self.assertNotIn("임신", txt)
        self.assertNotIn("baby", txt)
        rv = g.get_json()["reviews"][0]
        self.assertNotIn("topic", rv)
        self.assertNotIn("topicLabel", rv)

    def test_empty_nickname_uses_default_not_order_name(self):
        rid = self.post(nickname="").get_json()["id"]
        self.make_visible(rid)
        rv = self.c.get("/api/reviews").get_json()["reviews"][0]
        self.assertEqual(rv["nickname"], "익명")
        self.assertNotIn("홍길동", json.dumps(rv, ensure_ascii=False))

    def test_xss_body_is_plain(self):
        rid = self.post(body="<script>alert(1)</script>읽어 보니 도움이 됐어요").get_json()["id"]
        self.make_visible(rid)
        rv = self.c.get("/api/reviews").get_json()["reviews"][0]
        self.assertNotIn("<", rv["body"])
        self.assertNotIn(">", rv["body"])

    def test_order_id_token_and_payment_id(self):
        r1 = self.post(orderCode="", orderId="tok_only_token7")
        self.assertEqual(r1.status_code, 201)
        # 같은 주문을 payment_id 로 다시 → 409
        r2 = self.post(orderCode="", orderId="pay_7")
        self.assertEqual(r2.status_code, 409)

    def test_lunar_birth_no_ilju_no_zodiac(self):
        rid = self.post(orderCode="LUNR2345").get_json()["id"]
        self.make_visible(rid)
        rv = self.c.get("/api/reviews").get_json()["reviews"][0]
        self.assertNotIn("ilju", rv)      # 20:06 검수 — 일주·띠 공개 안 함
        self.assertNotIn("zodiac", rv)
        self.assertNotIn("avatar", rv)


    def test_kakao_owner_verification(self):
        # 보관함에만 있는 풀이 번호 — 로그인한 주인(7)만 쓸 수 있다
        app = make_app(self.db, current_user_id=lambda: 7)
        c = app.test_client()
        r = c.post("/api/reviews", json={"orderCode": "KOAK2345", "nickname": "정보관", "rating": 4,
                                          "body": "천천히 읽어 보기 좋았어요.", "consent": True})
        self.assertEqual(r.status_code, 201)
        # 다른 사용자 8 은 보관함 주인이 아니고 orders.draft_code 도 없다 → 찾을 수 없음
        app8 = make_app(self.db, current_user_id=lambda: 8)
        c8 = app8.test_client()
        r8 = c8.post("/api/reviews", json={"orderCode": "KOAK2345", "nickname": "정보관", "rating": 4,
                                            "body": "천천히 읽어 보기 좋았어요.", "consent": True})
        self.assertEqual(r8.status_code, 400)
        self.assertEqual(r8.get_json()["error"]["code"], "REVIEW_ORDER_NOT_FOUND")
        # 로그인 없이도 풀이 번호가 있으면(orders.draft_code) 누구나 1회 작성 — 같은 주문은 409
        r_dup = c.post("/api/reviews", json={"orderCode": "OWNR2345", "rating": 5,
                                              "body": "번호로 남기는 후기입니다.", "consent": True})
        self.assertEqual(r_dup.status_code, 201)

    def test_no_personal_identity_fields_even_with_ilju_resolver_removed(self):
        # 20:06 검수 — ilju_resolver 훅은 제거됨(개인 특정 방지). 공개 응답엔 주제 라벨만.
        app = make_app(self.db, auto_visible=True)
        c = app.test_client()
        r = c.post("/api/reviews", json={"orderCode": "LOVE2345", "rating": 5,
                                          "body": "다시 읽어 보고 싶은 풀이였어요.", "consent": True})
        self.assertEqual(r.status_code, 201)
        rv = c.get("/api/reviews").get_json()["reviews"][0]
        self.assertEqual(rv["topicLabel"], "연애·결혼")
        self.assertNotIn("ilju", rv)
        self.assertNotIn("zodiac", rv)
        with self.assertRaises(TypeError):
            make_app(self.db, ilju_resolver=lambda o: {})  # 훅 인자 없음

    def test_auto_visible(self):
        app = make_app(self.db, auto_visible=True)
        c = app.test_client()
        r = c.post("/api/reviews", json={"orderCode": "ABCD2345", "rating": 5,
                                          "body": "바로 게시되는지 확인해요.", "consent": True})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["status"], "published")
        self.assertEqual(c.get("/api/reviews").get_json()["total"], 1)

    def test_rate_limit(self):
        app = make_app(self.db, rate_limit=2)
        c = app.test_client()
        b = {"orderCode": "ABCD2345", "rating": 5, "body": "열 글자 이상 적은 후기예요.", "consent": True}
        self.assertEqual(c.post("/api/reviews", json=b).status_code, 201)  # 1
        b2 = dict(b, body="두 번째 시도 후기입니다 반가워요.", consent=False)
        self.assertEqual(c.post("/api/reviews", json=b2).status_code, 400)  # 2
        r3 = c.post("/api/reviews", json=b)
        self.assertEqual(r3.status_code, 429)
        self.assertEqual(r3.get_json()["error"]["code"], "RATE_LIMITED")
        self.assertIn("Retry-After", r3.headers)

    # ---- 페이지네이션·정렬·평균 ----
    def test_pagination_and_average(self):
        # 공개 후기 7건을 직접 심는다 (별점: 5,5,4,4,3,2,1 → 평균 24/7 = 3.4)
        c = sqlite3.connect(self.db)
        ratings = [5, 5, 4, 4, 3, 2, 1]
        for i, rt in enumerate(ratings):
            c.execute(
                "INSERT INTO reviews(created_at, updated_at, order_token_hash, topic, rating, body, nickname,"
                " ilju, zodiac, verified, is_visible, visible_at) VALUES(?,?,?,?,?,?,?,?,?,1,1,?)",
                (f"2026-12-{20 + i:02d}T03:00:00+00:00", f"2026-12-{20 + i:02d}T03:00:00+00:00",
                 f"seedhash{i:011d}", "love", rt, f"시험 후기 {i}번째 본문입니다.", f"시험{i}",
                 "경인", "신", f"2026-12-{20 + i:02d}T03:00:00+00:00"),
            )
        # 비공개 1건·삭제 1건은 빠져야 한다
        c.execute("INSERT INTO reviews(created_at, updated_at, order_token_hash, topic, rating, body, nickname,"
                  " is_visible, verified) VALUES('2026-12-26T00:00:00+00:00','2026-12-26T00:00:00+00:00',"
                  "'hiddenhash00001','love',5,'보이면 안 돼요.','숨김',0,1)")
        c.execute("INSERT INTO reviews(created_at, updated_at, order_token_hash, topic, rating, body, nickname,"
                  " is_visible, verified, deleted_at) VALUES('2026-12-26T00:00:00+00:00','2026-12-26T00:00:00+00:00',"
                  "'deletedhash0001','love',5,'지운 후기예요.','삭제',1,1,'2026-12-26T01:00:00+00:00')")
        c.commit()
        c.close()

        p1 = self.c.get("/api/reviews?page=1&size=3").get_json()
        self.assertEqual(p1["total"], 7)
        self.assertEqual(p1["count"], 7)
        self.assertEqual(p1["pages"], 3)
        self.assertEqual(p1["average"], 3.4)
        self.assertEqual(p1["page"], 1)
        self.assertEqual(p1["size"], 3)
        self.assertEqual(len(p1["reviews"]), 3)
        # 최신순 (12-26 → 12-25 → 12-24)
        self.assertEqual(p1["reviews"][0]["date"], "2026.12.26")
        self.assertEqual(p1["reviews"][0]["nickname"], "시험6")
        self.assertEqual(p1["reviews"][1]["date"], "2026.12.25")
        p2 = self.c.get("/api/reviews?page=2&size=3").get_json()
        self.assertEqual(len(p2["reviews"]), 3)
        p3 = self.c.get("/api/reviews?page=3&size=3").get_json()
        self.assertEqual(len(p3["reviews"]), 1)
        # 범위를 넘는 page 는 마지막 페이지로
        p99 = self.c.get("/api/reviews?page=99&size=3").get_json()
        self.assertEqual(p99["page"], 3)
        self.assertEqual(len(p99["reviews"]), 1)
        self.assertEqual(p99["size"], 3)
        # size 상한
        big = self.c.get("/api/reviews?page=1&size=999").get_json()
        self.assertEqual(big["size"], RV.MAX_SIZE)

    def test_schema_has_no_plaintext_pii_columns(self):
        c = sqlite3.connect(self.db)
        cols = [r[1] for r in c.execute("PRAGMA table_info(reviews)").fetchall()]
        c.close()
        for forbidden in ("name", "customer_name", "email", "phone", "ip", "order_token"):
            self.assertNotIn(forbidden, cols)
        for expected in ("order_token_hash", "nickname", "ilju", "zodiac", "is_visible", "verified", "deleted_at"):
            self.assertIn(expected, cols)


if __name__ == "__main__":
    unittest.main(verbosity=2)
