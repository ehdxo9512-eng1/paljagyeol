# -*- coding: utf-8 -*-
"""reviews_api.py 2026-12-29 즉시 게시 + 안전 필터 보류 시험 (표준 unittest).

임시 SQLite 파일만 사용한다. 라이브 DB·서버는 건드리지 않는다.
    python3 -m unittest -v test_reviews_instant.py
"""
from __future__ import annotations

import json
import os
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
    kw.setdefault("rate_limit", 200)
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.register_blueprint(RV.create_reviews_blueprint(db_path, **kw))
    return app


def seed_orders(db_path, n=30):
    c = sqlite3.connect(str(db_path))
    c.executescript(ORDERS_STUB)
    for i in range(1, n + 1):
        token = f"tok_paid_{i}"
        code = f"TST{i:05d}"
        c.execute(
            "INSERT INTO orders(order_token, payment_id, status, topic, customer_name, birth_json, draft_code, paid_at)"
            " VALUES(?,?,?,?,?,?,?,?)",
            (token, f"pay_{i}", "paid", ["newyear", "love", "wealth", "relation", "work"][i % 5],
             f"고객{i}", "{}", code, "2026-12-29T01:00:00+00:00"),
        )
    # 환불 주문 — 후기 작성 불가
    c.execute(
        "INSERT INTO orders(order_token, payment_id, status, topic, customer_name, birth_json, draft_code, paid_at)"
        " VALUES('tok_refund_1','pay_refund_1','refunded','wealth','박환불','{}','RFND0001',NULL)"
    )
    c.commit()
    c.close()


class SafetyFilterUnitTests(unittest.TestCase):
    def test_hold_reason_categories(self):
        cases = [
            ("연락 주세요 010-1234-5678 으로", "contact"),
            ("메일 abc@test.com 으로 주세요", "contact"),
            ("여기 보세요 https://evil.example", "link"),
            ("www.example.com 에서 봤어요", "link"),
            ("인스타 @abc_def 해요", "link"),
            ("텔레그램 주세요 같이 얘기해요", "contact"),
            ("시발 진짜 별로였어요", "profanity"),
            ("좋아요좋아요좋아요좋아요", "spam"),
            ("정말 정말 정말 정말 좋았어요", "spam"),
            ("ㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋ", "spam"),
            ("유서를 남기려고 했어요", "crisis"),
            ("뛰어내리고 싶은 밤이었어요", "crisis"),
            ("더 이상 살 자신이 없어요", "crisis"),
            ("남편에게 매일 맞고 왔어요", "violence"),
            ("목을 졸았어요", "violence"),
        ]
        for text, expected in cases:
            self.assertEqual(RV.safety_hold_reason(text), expected, text)

    def test_normal_reviews_pass(self):
        ok = [
            "연애 운세 맛집!! bbb",
            "신년운세가 추천 떠있길래 해봤는데 퀄리티가 상당히 높아서 놀랐어요. 다시 봐도 좋네요.",
            "친구가 개발자라 해봤는데 좋네요ㅋㅋ 번창하세요!!",
            "좋아하는 사람이 있었는데 항상 고민만하다가 망설일때 쯤 결이 잘 맞았어요",
            "제가 기대한 것이랑은 조금 달랐어요. 별로였지만 다시 볼 만했어요.",
            "숫자 2027년 3월이 기대돼요",
            "죽을까 봐 걱정했는데 괜찮게 읽혔어요",
            "재밌어요ㅋㅋㅋㅋ",
            "차분하게 읽어 보니 도움이 많이 됐어요.",
        ]
        for text in ok:
            self.assertEqual(RV.safety_hold_reason(text), "", text)

    def test_complaint_phrases_pass(self):
        # 2026-12-29 22:31 클로드·뮤즈 검수 ① — 나쁜 후기·불만 표현은 욕설·비방으로 걸리면 안 된다.
        for text in ["별로예요", "돈 아까워요", "안 맞아요", "사기 같아요", "환불하고 싶어요",
                     "별로예요. 돈 아까워요. 안 맞아요. 사기 같아요. 환불하고 싶어요."]:
            self.assertEqual(RV.safety_hold_reason(text), "", text)
        # 명예훼손 위험이 있는 특정 표현만 따로 보류한다.
        self.assertEqual(RV.safety_hold_reason("사기꾼 같아요"), "profanity")
        self.assertEqual(RV.safety_hold_reason("먹튀 같아요"), "profanity")

    def test_crisis_variants_caught(self):
        for text in ["죽고 싶어요", "요즘 너무 힘들어서 죽고 싶어요", "살기 싫어요", "자해하고 싶어요",
                     "스스로를 해치고 싶었어요", "태어나지 말았으면 해요"]:
            self.assertEqual(RV.safety_hold_reason(text), "crisis", text)
        for text in ["남편이 때렸어요 정말로", "직장에서 폭언을 들었어요", "계속 따라다녀서 무서웠어요"]:
            self.assertEqual(RV.safety_hold_reason(text), "violence", text)

    def test_legacy_is_blocked_compatible(self):
        self.assertTrue(RV.is_blocked("연락 주세요 010-1234-5678"))
        self.assertTrue(RV.is_blocked("여기 보세요 https://evil.example"))
        self.assertTrue(RV.is_blocked("www.example.com"))
        self.assertTrue(RV.is_blocked("텔레그램 주세요"))
        self.assertTrue(RV.is_blocked("인스타 @abc_def 해요"))
        self.assertTrue(RV.is_blocked("시발 진짜"))
        self.assertFalse(RV.is_blocked("차분하게 읽어 보니 도움이 많이 됐어요."))
        self.assertFalse(RV.is_blocked("숫자 2027년 3월이 기대돼요"))
        self.assertFalse(RV.is_blocked("10자 이상 써야 하는구나"))


class InstantPublishApiTests(unittest.TestCase):
    def setUp(self):
        self._env_auto = os.environ.pop("REVIEWS_AUTO_VISIBLE", None)
        self.tmp = tempfile.mkdtemp(prefix="rv_instant_")
        self.db = str(Path(self.tmp) / "test.db")
        seed_orders(self.db)
        self.app = make_app(self.db)
        self.c = self.app.test_client()
        self._code = 0

    def tearDown(self):
        if self._env_auto is not None:
            os.environ["REVIEWS_AUTO_VISIBLE"] = self._env_auto
        else:
            os.environ.pop("REVIEWS_AUTO_VISIBLE", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def next_code(self):
        self._code += 1
        return f"TST{self._code:05d}"

    def post(self, code=None, **body):
        base = {"orderCode": self.next_code() if code is None else code, "nickname": "인형준", "rating": 5,
                "body": "성향이 잘 맞는 부분이 많아서 도움이 많이 됐어요.", "consent": True}
        base.update(body)
        return self.c.post("/api/reviews", json=base)

    def row(self, rid):
        c = sqlite3.connect(self.db)
        c.row_factory = sqlite3.Row
        r = dict(c.execute("SELECT * FROM reviews WHERE id=?", (rid,)).fetchone())
        c.close()
        return r

    # ---- 즉시 게시 ----
    def test_default_instant_publish(self):
        r = self.post()
        self.assertEqual(r.status_code, 201)
        d = r.get_json()
        self.assertEqual(d["ok"], True)
        self.assertEqual(d["status"], "published")
        self.assertIn("게시됐", d["message"])
        row = self.row(d["id"])
        self.assertEqual(row["is_visible"], 1)
        self.assertIsNotNone(row["visible_at"])
        self.assertEqual(row["verified"], 1)
        g = self.c.get("/api/reviews").get_json()
        self.assertEqual(g["total"], 1)
        self.assertEqual(g["average"], 5.0)
        self.assertEqual(g["reviews"][0]["id"], d["id"])

    def test_low_rating_instant_publish(self):
        r = self.post(rating=1, body="제가 기대한 것이랑은 조금 달랐어요.")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["status"], "published")
        self.assertEqual(self.c.get("/api/reviews").get_json()["total"], 1)

    def test_complaint_phrases_publish_immediately(self):
        # 2026-12-29 22:31 검수 ① — 「별로예요」「돈 아까워요」「안 맞아요」「사기 같아요」「환불하고 싶어요」
        # 가 안전 필터에 걸리지 않고 is_visible=1 로 바로 공개된다.
        bodies = [
            "별로예요. 기대했던 것과 달라서 아쉬워요.",
            "돈 아까워요. 이 정도면 너무 비싼 것 같아요.",
            "안 맞아요. 제 상황과는 거리가 멀었어요.",
            "사기 같아요. 설명이랑 너무 달라서 실망했어요.",
            "환불하고 싶어요. 다시 볼 마음이 없어요.",
            "별로예요. 돈 아까워요. 안 맞아요. 사기 같아요. 환불하고 싶어요.",
        ]
        for body in bodies:
            self.assertEqual(RV.safety_hold_reason(body), "", body)
            r = self.post(rating=1, body=body)
            self.assertEqual(r.status_code, 201, body)
            d = r.get_json()
            self.assertEqual(d["status"], "published", body)
            self.assertEqual(d["message"], RV.PUBLISHED_MESSAGE, body)
            row = self.row(d["id"])
            self.assertEqual(row["is_visible"], 1, body)
            self.assertIsNotNone(row["visible_at"], body)
        g = self.c.get("/api/reviews?size=12").get_json()
        self.assertEqual(g["total"], len(bodies))
        self.assertEqual(len(g["reviews"]), len(bodies))

    def test_average_uses_visible_reviews_only(self):
        # 2026-12-29 22:31 검수 ⑤ — 평균 별점은 공개(is_visible=1) 후기의 별점만으로 계산한다.
        r1 = self.post(rating=5, body="공개 후기 하나는 별점 다섯 점이에요.")
        r2 = self.post(rating=4, body="공개 후기 둘은 별점 네 점이에요.")
        self.assertEqual(r1.get_json()["status"], "published")
        self.assertEqual(r2.get_json()["status"], "published")
        c = sqlite3.connect(self.db)
        c.execute(
            "INSERT INTO reviews(created_at, updated_at, order_token_hash, topic, rating, body, nickname,"
            " verified, is_visible, visible_at) VALUES('2026-12-29T05:00:00+00:00','2026-12-29T05:00:00+00:00',"
            "'hiddenavg000001','love',1,'비공개로 보류된 별점 하나 후기입니다.','보류',1,0,NULL)"
        )
        c.commit()
        c.close()
        g = self.c.get("/api/reviews?size=12").get_json()
        self.assertEqual(g["total"], 2)
        self.assertEqual(g["average"], 4.5)

    # ---- 안전 필터 → is_visible=0 검토 보류 ----
    def test_safety_filter_holds_instead_of_rejecting(self):
        cases = [
            ("연락 주세요 010-2222-3333 으로", "contact"),
            ("여기 링크 확인 https://x.example", "link"),
            ("좀 더 보고 싶으면 www.example.com 으로", "link"),
            ("시발 진짜 별로였어요", "profanity"),
            ("좋아요좋아요좋아요좋아요", "spam"),
            ("유서를 남기려고 했어요", "crisis"),
            ("남편에게 매일 맞고 왔어요", "violence"),
        ]
        for text, reason in cases:
            r = self.post(body=text)
            self.assertEqual(r.status_code, 201, text)
            d = r.get_json()
            self.assertEqual(d["status"], "pending", text)
            expected = RV.HELP_MESSAGE if reason == "crisis" else (RV.HARM_MESSAGE if reason == "violence" else RV.HOLD_MESSAGE)
            self.assertEqual(d["message"], expected, text)
            self.assertNotIn("게시됐", d["message"], text)
            row = self.row(d["id"])
            self.assertEqual(row["is_visible"], 0, text)
            self.assertIsNone(row["visible_at"], text)
        # 보류된 글은 공개 목록·평점에 0건
        g = self.c.get("/api/reviews").get_json()
        self.assertEqual(g["total"], 0)
        self.assertEqual(g["average"], 0.0)

    def test_hold_message_split_from_published(self):
        # 2026-12-29 22:31 검수 ② — 보류된 분께 「게시됐어요」라고 하면 안 된다.
        r = self.post(body="연락 주세요 010-2222-3333 으로 같이 얘기해요")
        d = r.get_json()
        self.assertEqual(d["status"], "pending")
        self.assertEqual(d["message"],
                         "후기를 잘 받았어요. 연락처나 주소(링크)처럼 확인이 필요한 말이 있어 살펴본 뒤 올려 드릴게요.")
        self.assertNotIn("게시됐", d["message"])
        self.assertIn("살펴본 뒤 올려 드릴게요", d["message"])

    def test_crisis_message_help_phone_without_cancel(self):
        # 2026-12-29 22:31 검수 ③ — 위기 문구는 도움 전화 안내, 주문 취소 문장은 뺀다.
        for body in ["요즘 너무 힘들어서 죽고 싶어요 정말로", "유서를 남기려고 했어요 진짜로"]:
            r = self.post(body=body)
            d = r.get_json()
            self.assertEqual(d["status"], "pending", body)
            self.assertEqual(d["message"], RV.HELP_MESSAGE, body)
            self.assertIn("109", d["message"])
            self.assertNotIn("취소", d["message"])
            self.assertNotIn("전액", d["message"])
            self.assertNotIn("게시됐", d["message"])
            self.assertEqual(self.row(d["id"])["is_visible"], 0)

    def test_violence_message_harm_phone_without_cancel(self):
        for body in ["남편에게 매일 맞고 왔어요 정말로", "목을 졸았어요 무서웠어요"]:
            r = self.post(body=body)
            d = r.get_json()
            self.assertEqual(d["status"], "pending", body)
            self.assertEqual(d["message"], RV.HARM_MESSAGE, body)
            self.assertIn("112", d["message"])
            self.assertIn("1366", d["message"])
            self.assertNotIn("취소", d["message"])
            self.assertNotIn("전액", d["message"])
            self.assertNotIn("게시됐", d["message"])
            self.assertEqual(self.row(d["id"])["is_visible"], 0)

    def test_held_contact_not_in_public_payload(self):
        self.post(body="연락 주세요 010-2222-3333 으로 같이 얘기해요")
        txt = self.c.get("/api/reviews").get_data(as_text=True)
        self.assertNotIn("010-2222-3333", txt)

    def test_duplicate_body_held(self):
        r1 = self.post(body="정말 읽어 보기 좋았어요. 다시 봐도 좋아요.")
        self.assertEqual(r1.get_json()["status"], "published")
        r2 = self.post(body="정말 읽어 보기 좋았어요. 다시 봐도 좋아요.")
        self.assertEqual(r2.status_code, 201)
        self.assertEqual(r2.get_json()["status"], "pending")
        self.assertEqual(self.row(r2.get_json()["id"])["is_visible"], 0)
        self.assertEqual(self.c.get("/api/reviews").get_json()["total"], 1)

    # ---- 기존 행 무변경 ----
    def test_existing_hidden_rows_untouched(self):
        c = sqlite3.connect(self.db)
        c.execute(
            "INSERT INTO reviews(created_at, updated_at, order_token_hash, topic, rating, body, nickname,"
            " verified, is_visible, visible_at) VALUES('2026-12-28T04:47:24+00:00','2026-12-28T04:47:24+00:00',"
            "'hiddenseed00001','love',5,'예전 비공개 대기 후기입니다.','대기',1,0,NULL)"
        )
        c.commit()
        c.close()
        before = self.row(1)
        rid = self.post().get_json()["id"]
        after = self.row(1)
        self.assertEqual(before, after)
        self.assertEqual(after["is_visible"], 0)
        g = self.c.get("/api/reviews").get_json()
        self.assertEqual([x["id"] for x in g["reviews"]], [rid])

    # ---- 결제·주문 토큰 검증 유지 (가짜 후기 0) ----
    def test_order_token_verification_still_required(self):
        r = self.post(code="ZZZZ9999")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ORDER_NOT_FOUND")
        r = self.post(code="RFND0001")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ORDER_NOT_PAID")
        r = self.post(code="")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ORDER_REQUIRED")
        # 같은 주문 두 번째 → 409
        self.assertEqual(self.post(code="TST00010").status_code, 201)
        r = self.post(code="TST00010")
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.get_json()["error"]["code"], "REVIEW_ALREADY_SUBMITTED")

    def test_consent_rating_length_still_required(self):
        self.assertEqual(self.post(consent=False).get_json()["error"]["code"], "REVIEW_CONSENT_REQUIRED")
        self.assertEqual(self.post(rating=0).get_json()["error"]["code"], "REVIEW_RATING_INVALID")
        self.assertEqual(self.post(body="아홉자입니다").get_json()["error"]["code"], "REVIEW_BODY_LENGTH")

    # ---- 스위치 ----
    def test_auto_visible_off_kill_switch(self):
        app = make_app(self.db, auto_visible=False)
        c = app.test_client()
        r = c.post("/api/reviews", json={"orderCode": "TST00020", "rating": 5,
                                         "body": "보류 스위치를 확인하는 정상 후기예요.", "consent": True})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.get_json()["status"], "pending")
        self.assertEqual(c.get("/api/reviews").get_json()["total"], 0)

    def test_env_default_on_and_off(self):
        os.environ["REVIEWS_AUTO_VISIBLE"] = "0"
        app = make_app(self.db)
        c = app.test_client()
        r = c.post("/api/reviews", json={"orderCode": "TST00021", "rating": 5,
                                         "body": "환경변수 0 이면 검수 대기로 가요.", "consent": True})
        self.assertEqual(r.get_json()["status"], "pending")
        os.environ["REVIEWS_AUTO_VISIBLE"] = "1"
        app2 = make_app(self.db)
        c2 = app2.test_client()
        r2 = c2.post("/api/reviews", json={"orderCode": "TST00022", "rating": 5,
                                           "body": "환경변수 1 이면 바로 게시돼요.", "consent": True})
        self.assertEqual(r2.get_json()["status"], "published")


if __name__ == "__main__":
    unittest.main(verbosity=2)
