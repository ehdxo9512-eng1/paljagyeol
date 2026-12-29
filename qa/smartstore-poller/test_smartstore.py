# -*- coding: utf-8 -*-
"""smartstore.py v2 단위·모의 시험 — 가짜 주문(mock)으로 전 구간 검증.

실행:  python3 test_smartstore.py        (pytest 불필요 · 표준 unittest)

안전장치
  - 실제 네이버 API 호출 0: FakeTransport 주입 + urllib.request.urlopen 차단.
  - 실제 메일 발송 0: checkout.mailer.send_email 을 FakeMailer 로 교체(SMTP/RESEND env 비움).
  - 실제 PDF/화면 생성 0: FakePdf / FakeScreen 주입(가짜 PDF 파일만 로컬 임시폴더에 씀).
  - 라이브 DB 0: CHECKOUT_DATA_DIR / checkout.db 경로를 전부 임시폴더로 강제.
  - 지출 0원.

v2 구조(리뷰 반영)
  - 주문 장부는 checkout.db.orders 하나(utm_source='smartstore', idempotency_key='smartstore:<productOrderId>').
  - 폴러 상태는 같은 checkout.db 의 smartstore_state / smartstore_events.
  - 고객 입력 파서는 input_parser.parse_customer_input (별도 모듈).
  - 신규 시험 32~36: ① dispatch만 실패 → 재생성·재메일 0 · ② 생성 중 취소 → 메일 직전 재확인 ·
    ③ 수량 2개·한 주문 2상품 → 멈춤 · ④ 주제 불일치/프리미엄 주제 미선택 → 멈춤 ·
    ⑤ 멈춘 즉시(2~3분 안) 알림.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import stat
import sys
import tempfile
import unittest
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime, timedelta

HERE = pathlib.Path(__file__).resolve().parent
_TMP_ROOT = tempfile.mkdtemp(prefix="ss_poller_v2_test_")

# 반드시 smartstore import 전에: 라이브 데이터 경로와 분리 + 공개 URL 고정
os.environ["CHECKOUT_DATA_DIR"] = os.path.join(_TMP_ROOT, "checkout_data")
os.environ["CHECKOUT_BACKUP_DIR"] = os.path.join(_TMP_ROOT, "checkout_backup")
os.environ["PUBLIC_BASE_URL"] = "https://paljagyeol.com"
os.environ["OPERATOR_ALERT_WEBHOOK"] = ""
os.environ["SMTP_HOST"] = ""
os.environ["SMTP_USER"] = ""
os.environ["RESEND_API_KEY"] = ""
os.environ["EMAIL_PROVIDER"] = "none"
os.environ["EMAIL_SINK_DIR"] = ""

sys.path.insert(0, str(HERE))
import smartstore as ss  # noqa: E402
import input_parser as ip  # noqa: E402
from checkout import maintenance  # noqa: E402

KST = ss.KST
NOW0 = datetime(2026, 12, 29, 9, 0, 0, tzinfo=KST)
PAID_AT0 = datetime(2026, 12, 29, 8, 59, 0, tzinfo=KST)   # 가상 주문 paymentDate
FAKE_SECRET = "$2a$10$abcdefghijklmnopqrstuu"   # 네이버 문서 예시와 같은 bcrypt salt 형식(가짜)
FAKE_CLIENT_ID = "aaaabbbbcccc"


def _blocked_urlopen(*args, **kwargs):
    raise AssertionError("TEST GUARD: real network (urllib) call attempted")


# ---------------------------------------------------------------------------
# 가짜 외부 세계
# ---------------------------------------------------------------------------
class FakeTransport:
    """커머스 API 가짜 서버 + 호출 기록. 실패 스크립트(429/500/401) 주입 가능."""

    def __init__(self, log=None):
        self.log = log
        self.calls = []
        self.token_requests = []
        self.token_count = 0
        self.valid_tokens = set()
        self.token_script = deque()

        self.last_changed_script = deque()   # (status, payload) 를 먼저 소진
        self.last_changed_pages = deque()    # 200 응답 페이지들
        self.last_changed_default = {"data": {"lastChangeStatuses": [], "more": None}}

        self.query_script = deque()
        self.query_details = {}              # po_id -> {"order":…, "productOrder":…}

        self.dispatch_script = deque()
        self.dispatch_fail = {}              # po_id -> {"code","message"}
        self.dispatch_requests = []

    def _mark(self, what):
        if self.log is not None:
            self.log.append(what)

    def __call__(self, method, url, *, params=None, form=None, json_body=None,
                 headers=None, timeout=20):
        path = urllib.parse.urlparse(url).path
        self.calls.append({
            "method": method, "url": url, "path": path,
            "params": dict(params or {}), "form": dict(form) if form else None,
            "json": json_body, "headers": dict(headers or {}),
        })
        if path.endswith("/oauth2/token"):
            self.token_requests.append(dict(form or {}))
            self._mark("token")
            if self.token_script:
                return self.token_script.popleft()
            self.token_count += 1
            tok = f"tok-{self.token_count}"
            self.valid_tokens.add(tok)
            return 200, {"access_token": tok, "expires_in": 10800, "token_type": "Bearer"}

        auth = (headers or {}).get("Authorization", "")
        tok = auth[len("Bearer "):] if auth.startswith("Bearer ") else ""
        if tok not in self.valid_tokens:
            return 401, {"code": "GW.AUTHN", "message": "요청을 보낼 권한이 없습니다."}

        if path.endswith("/last-changed-statuses"):
            self._mark("last_changed")
            if self.last_changed_script:
                return self.last_changed_script.popleft()
            if self.last_changed_pages:
                return 200, self.last_changed_pages.popleft()
            return 200, self.last_changed_default

        if path.endswith("/product-orders/query"):
            self._mark("query")
            if self.query_script:
                return self.query_script.popleft()
            ids = (json_body or {}).get("productOrderIds") or []
            data = [self.query_details[i] for i in ids if i in self.query_details]
            return 200, {"data": data}

        if path.endswith("/product-orders/dispatch"):
            if self.dispatch_script:
                return self.dispatch_script.popleft()
            self._mark("dispatch")
            items = (json_body or {}).get("dispatchProductOrders") or []
            self.dispatch_requests.append(json_body)
            ok, fails = [], []
            for it in items:
                pid = it["productOrderId"]
                if pid in self.dispatch_fail:
                    f = self.dispatch_fail[pid]
                    fails.append({"productOrderId": pid, "code": f.get("code"),
                                  "message": f.get("message", "")})
                else:
                    ok.append(pid)
            return 200, {"data": {"successProductOrderIds": ok, "failProductOrderInfos": fails}}

        return 404, {"code": "NOT_FOUND"}


class FakeMailer:
    def __init__(self, fail_times=0, always_fail=False, log=None):
        self.calls = []
        self.fail_times = fail_times
        self.always_fail = always_fail
        self.log = log

    def send_email(self, to, subject, text, html=None, attachments=None):
        self.calls.append({"to": to, "subject": subject, "text": text, "html": html,
                           "attachments": attachments or []})
        if self.log is not None:
            self.log.append("mail")
        n = len(self.calls)
        if self.always_fail or n <= self.fail_times:
            return {"sent": False, "reason": "smtp_550_mock"}
        return {"sent": True, "provider": "fake", "id": f"fake-msg-{n}"}


class FakePdf:
    def __init__(self, pages=33, fail_times=0, log=None, on_call=None):
        self.pages = pages
        self.fail_times = fail_times
        self.log = log
        self.on_call = on_call
        self.calls = []

    def __call__(self, order, pdf_dir):
        self.calls.append({"token": order["order_token"], "order": dict(order)})
        if self.log is not None:
            self.log.append("pdf")
        if self.on_call is not None:
            self.on_call(order)
        if len(self.calls) <= self.fail_times:
            raise RuntimeError("chromium render mock failure")
        path = pathlib.Path(pdf_dir) / f"{order['order_token']}.pdf"
        path.write_bytes(b"%PDF-1.4\n" + b"0" * 2048)
        return {"pages": self.pages, "dom_pages": self.pages, "expected_pages": self.pages,
                "bytes": 2100, "ms": 12000, "guard_mode": "ok",
                "page_errors": [], "warnings": []}


class FakeScreen:
    def __init__(self, log=None, on_call=None):
        self.log = log
        self.on_call = on_call
        self.calls = []

    def __call__(self, order):
        self.calls.append({"token": order["order_token"], "order": dict(order)})
        if self.log is not None:
            self.log.append("screen")
        if self.on_call is not None:
            self.on_call(order)
        return {"type": "newyear", "productId": "newyear_990", "title": "2027 신년 결",
                "data": {"check": {"two": 2, "why": 6, "steps": 0, "rows": 12, "flow": 24,
                                   "bad": False}}}


# ---------------------------------------------------------------------------
# 가상 주문/메모 생성기
# ---------------------------------------------------------------------------
T_LABEL = {"love": "연애", "wealth": "재물", "work": "일", "relation": "인연", "baby": "임신·아기"}
DEFAULT_STATUS = {"love": "썸이 있어요", "wealth": "직장에서 월급 받아요",
                  "work": "이직을 생각하고 있어요", "relation": "가족 사이가 고민이에요",
                  "baby": "지금 임신 중이에요"}
DEFAULT_WORRIES = {
    "love": ("지금 썸인 사람과 잘 될 수 있을까요?",),
    "wealth": ("올해 돈을 모으기 좋은 때는 언제인가요?",),
    "work": ("지금 회사를 옮겨도 될까요?",),
    "relation": ("제 귀인은 어떤 사람인가요?",),
    "baby": ("아이 기운이 가장 강한 때는 언제인가요?",),
}
W3 = {
    "love": ("짝사랑하는 사람에게 먼저 연락해도 될까요?", "제 인연은 언제쯤 나타나나요?",
             "연애에서 자꾸 같은 실수를 반복하는 이유가 궁금해요"),
    "wealth": ("올해 돈을 모으기 좋은 때는 언제인가요?", "부업을 시작해도 될까요?",
               "돈이 자꾸 새는 이유가 궁금해요"),
    "work": ("지금 회사를 옮겨도 될까요?", "이직에 좋은 달은 언제인가요?",
             "제게 맞는 일의 방향이 궁금해요"),
    "relation": ("요즘 주변 사람들과의 관계가 어려운데 왜일까요?", "제 귀인은 어떤 사람인가요?",
                 "가까워질 사람과 거리 둘 사람을 알고 싶어요"),
}


class BaseCase(unittest.TestCase):
    def setUp(self):
        self._orig_urlopen = urllib.request.urlopen
        urllib.request.urlopen = _blocked_urlopen
        self._orig_send_email = ss.checkout_mailer.send_email

        self.tmpdir = tempfile.mkdtemp(prefix="case_", dir=_TMP_ROOT)
        self.seq = []
        self.transport = FakeTransport(log=self.seq)
        self.mailer = FakeMailer(log=self.seq)
        ss.checkout_mailer.send_email = self.mailer.send_email   # 실제 SMTP 대신 가짜 메일러
        self.pdf = FakePdf(pages=33, log=self.seq)
        self.screen = FakeScreen(log=self.seq)
        self.sleeps = []
        self.alerts = []
        self.now = NOW0
        self.db_path = pathlib.Path(self.tmpdir) / "checkout.db"
        self.poller = self.make_poller()

    def tearDown(self):
        try:
            self.poller.close()
        except Exception:
            pass
        urllib.request.urlopen = self._orig_urlopen
        ss.checkout_mailer.send_email = self._orig_send_email
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def make_poller(self, *, transport=None, mailer=None, pdf=None, screen=None,
                    mail_retry_intervals=(1.0, 5.0, 15.0), max_api_attempts=3,
                    alert_fn="capture"):
        if mailer is not None:
            ss.checkout_mailer.send_email = mailer.send_email
        af = self.alerts.append if alert_fn == "capture" else alert_fn
        return ss.SmartstorePoller(
            str(self.db_path),
            client_id=FAKE_CLIENT_ID, client_secret=FAKE_SECRET,
            transport=transport or self.transport,
            render_pdf=pdf if pdf is not None else self.pdf,
            build_screen=screen if screen is not None else self.screen,
            pdf_dir=str(pathlib.Path(self.tmpdir) / "pdfs"),
            now_fn=lambda: self.now,
            sleep_fn=self.sleeps.append,
            mail_retry_intervals=mail_retry_intervals,
            max_api_attempts=max_api_attempts,
            alert_fn=af,
        )

    # ---- 가상 주문 ------------------------------------------------------
    @staticmethod
    def topic_of_code(code):
        if code == "ss-newyear-2990":
            return "newyear"
        if code == "ss-19800":
            return None
        return code.split("-")[1]

    def build_memo(self, *, topic, email, birth, time_text, name=None, gender=None,
                   city=None, status=None, worries=(), style="numbered", extra_lines=(),
                   gal_label=None):
        lines = []
        n = 0
        dash = style == "dash"

        def add(label, value):
            nonlocal n
            n += 1
            lines.append(f"- {label}: {value}" if dash else f"{n}) {label}: {value}")

        if email is not None:
            add("받으실 이메일", email)
        if topic == "newyear":
            add("생년월일", birth)
            add("태어난 시각", time_text)
        else:
            if name is not None:
                add("이름(표지)", name)
            add("생년월일", birth)
            add("태어난 시각", time_text)
            if gender is not None:
                add("성별", gender)
            if city is not None:
                add("태어난 곳", city)
            label = T_LABEL.get(topic, "") if gal_label is None else gal_label
            if label:
                add("갈래·고민", label + " / " + " / ".join(worries))
            else:
                add("갈래·고민", " / ".join(worries))
            if status is not None:
                add("지금 상황", status)
        for ln in extra_lines:
            lines.append(ln)
        return "\n".join(lines)

    def make_order(self, *, po_id, code, email="jihoon.lee0314@gmail.com", name="이지훈",
                   birth="1994-07-22 (양력)", time_text="14:05", gender="남", city="서울",
                   status=None, worries=None, memo=None, price=None, po_status="PAYED",
                   claim_status=None, style="numbered", memo_extra=(), last_changed_type=None,
                   quantity=1, order_id=None, gal_label=None):
        topic = self.topic_of_code(code)
        memo_topic = topic if topic in T_LABEL else "love"
        if status is None:
            status = DEFAULT_STATUS.get(memo_topic)
        if worries is None:
            worries = DEFAULT_WORRIES.get(memo_topic, ())
        if memo is None:
            memo = self.build_memo(topic=memo_topic, email=email, birth=birth, time_text=time_text,
                                   name=name, gender=gender, city=city, status=status,
                                   worries=worries, style=style, extra_lines=memo_extra,
                                   gal_label=gal_label)
        pid = ss.SELLER_CODES.get(code, ("topic_9900", "love"))[0]
        price = ss.price_for(pid) if price is None else price
        oid = order_id or f"ORD-{po_id}"
        detail = {
            "order": {
                "orderId": oid, "orderDate": "2026-12-29T08:58:00.000+09:00",
                "paymentDate": "2026-12-29T08:59:00.000+09:00",
                "ordererName": "가상주문자", "ordererTel": "010-0000-0001",
            },
            "productOrder": {
                "productOrderId": po_id, "orderId": oid,
                "productOrderStatus": po_status, "claimStatus": claim_status,
                "sellerProductCode": code, "productName": ss.config.PRODUCTS[pid]["name"],
                "unitPrice": price, "totalPaymentAmount": price, "quantity": quantity,
                "shippingMemo": memo, "expectedDeliveryMethod": "NOTHING",
                "shippingAddress": {"name": name or "가상주문자", "tel1": "010-0000-0001"},
                "paymentDate": "2026-12-29T08:59:00.000+09:00",
            },
        }
        if last_changed_type is not None:
            detail["productOrder"]["lastChangedType"] = last_changed_type
        return detail

    @staticmethod
    def make_event(po_id, *, last_changed_type="PAYED", po_status="PAYED", claim_status=None,
                   order_id=None):
        return {
            "orderId": order_id or f"ORD-{po_id}", "productOrderId": po_id,
            "lastChangedType": last_changed_type,
            "lastChangedDate": "2026-12-29T08:59:05.000+09:00",
            "paymentDate": "2026-12-29T08:59:00.000+09:00",
            "productOrderStatus": po_status, "claimType": None, "claimStatus": claim_status,
        }

    def set_orders(self, details, events=None):
        for d in details:
            pid = d["productOrder"]["productOrderId"]
            self.transport.query_details[pid] = d
        if events is None:
            events = [self.make_event(d["productOrder"]["productOrderId"],
                                      order_id=d["productOrder"].get("orderId")) for d in details]
        self.transport.last_changed_default = {
            "data": {"lastChangeStatuses": list(events), "more": None}}

    # ---- 장부 조회 헬퍼 ---------------------------------------------------
    def state(self, po_id):
        return self.poller.store.get(po_id)

    def order_of(self, po_id):
        st = self.state(po_id)
        if not st or not st.get("order_token"):
            return None
        return ss.checkout_db.get_by_token(st["order_token"])

    def events(self, po_id=None):
        return self.poller.store.list_events(po_id)

    def all_orders(self):
        c = ss.checkout_db._conn()
        try:
            rows = c.execute("SELECT * FROM orders ORDER BY id").fetchall()
            return [dict(r) for r in rows]
        finally:
            c.close()


# ---------------------------------------------------------------------------
# 1. OAuth 전자서명 규격
# ---------------------------------------------------------------------------
class TokenSignatureTests(BaseCase):
    def test_01_official_bcrypt_signature_vector(self):
        # 네이버 커머스 API 문서 예시(Java/Python 예시와 같은 결과)
        form = ss.build_token_form(FAKE_CLIENT_ID, FAKE_SECRET, 1643961623299)
        self.assertEqual(form["client_id"], FAKE_CLIENT_ID)
        self.assertEqual(form["timestamp"], "1643961623299")
        self.assertEqual(form["grant_type"], "client_credentials")
        self.assertEqual(form["type"], "SELF")
        self.assertNotIn("account_id", form)   # 내 스토어 앱은 항상 SELF · account_id 없음
        self.assertEqual(
            form["client_secret_sign"],
            "JDJhJDEwJGFiY2RlZmdoaWprbG1ub3BxcnN0dXVCVldZSk42T0VPdEx1OFY0cDQxa2IuTnpVaUEzbmsy",
        )

    def test_02_token_cache_refresh_and_401_reissue(self):
        t1 = self.poller.tokens.get_token()
        t2 = self.poller.tokens.get_token()
        self.assertEqual(t1, t2)
        self.assertEqual(self.transport.token_count, 1)   # 매 호출 재발급 금지

        # 3시간 - 30분 = 2시간 30분 -> 남은 시간 30분 미만이면 재발급
        self.now = NOW0 + timedelta(hours=2, minutes=31)
        t3 = self.poller.tokens.get_token()
        self.assertNotEqual(t3, t1)
        self.assertEqual(self.transport.token_count, 2)

        # 401 GW.AUTHN -> 토큰 재발급 후 같은 요청을 1회 재시도
        self.transport.last_changed_script.append((401, {"code": "GW.AUTHN", "message": "expired"}))
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(self.transport.token_count, 3)
        lc_calls = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")]
        self.assertEqual(len(lc_calls), 2)

        # 토큰 요청은 form(body)로 — URL 쿼리 금지(규격 위반 시 시간당 1회 제한)
        for c in self.transport.calls:
            if c["path"].endswith("/oauth2/token"):
                self.assertIsNotNone(c["form"])
                self.assertEqual(c["params"], {})
                self.assertEqual(c["form"]["grant_type"], "client_credentials")


# ---------------------------------------------------------------------------
# 2. 정상 주문 — 신년(화면) / 연애·재물·프리미엄(PDF)
# ---------------------------------------------------------------------------
class HappyPathTests(BaseCase):
    def test_03_newyear_2990_screen_link_flow(self):
        po_id = "2026122900000001"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-newyear-2990", email="haneul.kim97@gmail.com",
            birth="1997-03-14 (양력)", time_text="09:20")])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(len(res["processed"]), 1)
        self.assertEqual(res["processed"][0]["outcome"], "success")

        st = self.state(po_id)
        self.assertEqual(st["stage"], "dispatched")
        self.assertEqual(st["product_id"], "newyear_990")
        self.assertIsNone(st["reason"])

        # 주문은 checkout.db orders 표 하나에(별도 smartstore.db 없음)
        orders = self.all_orders()
        self.assertEqual(len(orders), 1)
        order = orders[0]
        self.assertEqual(order["product_id"], "newyear_990")
        self.assertEqual(order["amount"], 2990)
        self.assertEqual(order["utm_source"], "smartstore")
        self.assertEqual(order["idempotency_key"], "smartstore:" + po_id)
        self.assertEqual(order["status"], "paid")
        self.assertEqual(order["deliverable_type"], "screen")
        self.assertEqual(order["pdf_status"], "none")
        self.assertEqual(order["screen_status"], "ready")
        self.assertEqual(order["order_token"], st["order_token"])

        # 신년 2,990원 = 화면 링크(고유 토큰) — PDF 생성 0
        self.assertEqual(self.pdf.calls, [])
        self.assertEqual(len(self.screen.calls), 1)
        token = order["order_token"]
        self.assertGreaterEqual(len(token), 20)

        # 메일: 1통 · PDF 첨부 없음 · 고유 토큰 웹 화면 링크 포함
        self.assertEqual(len(self.mailer.calls), 1)
        mail = self.mailer.calls[0]
        self.assertEqual(mail["to"], "haneul.kim97@gmail.com")
        self.assertEqual(mail["attachments"], [])
        self.assertIn(f"https://paljagyeol.com/report/{token}/screen", mail["text"])
        self.assertEqual(mail["subject"], "[팔자결] 2027 신년 풀이가 준비됐어요")
        self.assertEqual(order["email_status"], "sent")

        # 발송처리 payload: deliveryMethod NOTHING · dispatchDate ISO 8601 ms +09:00 · 송장 필드 없음
        self.assertEqual(len(self.transport.dispatch_requests), 1)
        req = self.transport.dispatch_requests[0]["dispatchProductOrders"]
        self.assertEqual(len(req), 1)
        self.assertEqual(req[0]["productOrderId"], po_id)
        self.assertEqual(req[0]["deliveryMethod"], "NOTHING")
        self.assertEqual(req[0]["dispatchDate"], "2026-12-29T08:59:57.000+09:00")
        self.assertRegex(req[0]["dispatchDate"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}\+09:00$")
        self.assertNotIn("deliveryCompanyCode", req[0])
        self.assertNotIn("trackingNumber", req[0])

        # 순서 체크포인트: 화면 생성 → 메일 발송 성공 → dispatch
        self.assertLess(self.seq.index("screen"), self.seq.index("mail"))
        self.assertLess(self.seq.index("mail"), self.seq.index("dispatch"))
        self.assertEqual(self.poller.counters["dispatch_calls"], 1)
        self.assertEqual(self.poller.counters["mail_sent"], 1)

    def test_04_love_9900_pdf_flow(self):
        po_id = "2026122900000002"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-love-9900", email="jihoon.lee0314@gmail.com", name="이지훈",
            birth="1994-07-22 (양력)", time_text="14:05", gender="남", city="서울",
            status="썸이 있어요", worries=("지금 썸인 사람과 잘 될 수 있을까요?",))])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")

        st = self.state(po_id)
        self.assertEqual(st["stage"], "dispatched")
        self.assertEqual(st["product_id"], "topic_9900")
        self.assertEqual(st["topic"], "love")

        order = self.order_of(po_id)
        token = order["order_token"]
        self.assertEqual(order["amount"], 9900)
        self.assertEqual(order["deliverable_type"], "pdf")
        self.assertEqual(order["pdf_status"], "ready")
        self.assertEqual(order["pdf_pages"], 33)
        self.assertEqual(order["utm_source"], "smartstore")
        self.assertTrue(order["pdf_path"].endswith(f"{token}.pdf"))
        self.assertTrue(pathlib.Path(order["pdf_path"]).exists())
        self.assertEqual(len(json.loads(order["questions_json"])), 1)

        self.assertEqual(self.screen.calls, [])
        self.assertEqual(len(self.pdf.calls), 1)
        self.assertEqual(len(self.mailer.calls), 1)
        mail = self.mailer.calls[0]
        self.assertEqual(mail["subject"], "[팔자결] 연애·결혼 리포트 PDF가 도착했어요")
        self.assertEqual(len(mail["attachments"]), 1)
        self.assertEqual(mail["attachments"][0]["path"], order["pdf_path"])
        self.assertIn(f"https://paljagyeol.com/report/{token}", mail["text"])
        self.assertIn(f"https://paljagyeol.com/report/{token}/pdf", mail["text"])
        self.assertLess(self.seq.index("pdf"), self.seq.index("mail"))
        self.assertLess(self.seq.index("mail"), self.seq.index("dispatch"))

    def test_05_wealth_9900_dash_memo_and_ampm(self):
        po_id = "2026122900000003"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-wealth-9900", email="minsu.jung@hanmail.net", name="정민수",
            birth="1988.11.02 양력", time_text="오전 7시 30분", gender="남", city="부산",
            status="직장에서 월급 받아요", worries=("모으기 좋은 때가 궁금해요",), style="dash")])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")

        st = self.state(po_id)
        self.assertEqual(st["stage"], "dispatched")
        self.assertEqual(st["topic"], "wealth")
        order = self.order_of(po_id)
        birth = json.loads(order["birth_json"])
        self.assertEqual(birth["calendar"], "solar")
        self.assertEqual(birth["y"], 1988)
        self.assertEqual(birth["m"], 11)
        self.assertEqual(birth["d"], 2)
        self.assertEqual(birth["time"], "07:30")
        self.assertFalse(birth["unknownTime"])
        self.assertEqual(birth["city"], "부산")
        self.assertEqual(birth["gender"], "male")
        self.assertEqual(order["amount"], 9900)
        self.assertEqual(order["status_label"], "직장에서 월급 받아요")

    def test_06_premium_19800_three_worries(self):
        po_id = "2026122900000004"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-wealth-19800", email="sea.oh93@naver.com", name="오세아",
            birth="1993-06-25 (양력)", time_text="16:40", gender="여", city="서울",
            status="사업·가게를 해요", worries=W3["wealth"])])
        pdf = FakePdf(pages=45, log=self.seq)
        self.poller.render_pdf = pdf
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")

        st = self.state(po_id)
        self.assertEqual(st["stage"], "dispatched")
        self.assertEqual(st["product_id"], "topic_19800")
        self.assertEqual(st["topic"], "wealth")
        self.assertEqual(len(pdf.calls), 1)
        order = self.order_of(po_id)
        self.assertEqual(order["amount"], 19800)
        self.assertEqual(order["pdf_pages"], 45)
        self.assertEqual(len(json.loads(order["questions_json"])), 3)
        self.assertEqual(self.mailer.calls[0]["subject"],
                         "[팔자결] 재물·돈길 리포트 PDF가 도착했어요")
        self.assertEqual(len(self.transport.dispatch_requests), 1)

    def test_07_lunar_leap_birth(self):
        po_id = "2026122900000005"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-relation-9900", email="bora.hwang91@naver.com", name="황보라",
            birth="음력 1990년 윤5월 12일", time_text="10:15", gender="여", city="뉴욕",
            status="모임·이웃 사이가 고민이에요",
            worries=("새로운 모임에서 사람들과 잘 지내려면 어떻게 해야 할까요?",))])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")
        st = self.state(po_id)
        self.assertEqual(st["stage"], "dispatched")
        order = self.order_of(po_id)
        birth = json.loads(order["birth_json"])
        self.assertEqual(birth["calendar"], "lunar")
        self.assertTrue(birth["leap"])
        self.assertEqual((birth["y"], birth["m"], birth["d"]), (1990, 5, 12))
        self.assertEqual(birth["city"], "뉴욕")
        self.assertEqual(birth["time"], "10:15")
        self.assertEqual(self.poller.counters["dispatch_calls"], 1)

    def test_08_unknown_time(self):
        po_id = "2026122900000006"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-love-19800", email="nayeon.kwon96@gmail.com", name="권나연",
            birth="1996-01-19 (양력)", time_text="모름", gender="여", city="서울",
            status="헤어진 사람이 생각나요", worries=W3["love"])])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")
        st = self.state(po_id)
        self.assertEqual(st["stage"], "dispatched")
        order = self.order_of(po_id)
        birth = json.loads(order["birth_json"])
        self.assertTrue(birth["unknownTime"])
        self.assertIsNone(birth["time"])
        self.assertEqual(order["pdf_pages"], 33)

    def test_09_unique_tokens_for_two_newyear_orders(self):
        d1 = self.make_order(po_id="2026122900000101", code="ss-newyear-2990",
                             email="one.person@gmail.com", birth="1997-03-14 (양력)",
                             time_text="09:20")
        d2 = self.make_order(po_id="2026122900000102", code="ss-newyear-2990",
                             email="two.person@naver.com", birth="1990-01-15 (음력)",
                             time_text="모름")
        self.set_orders([d1, d2])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual([p["outcome"] for p in res["processed"]], ["success", "success"])
        o1 = self.order_of("2026122900000101")
        o2 = self.order_of("2026122900000102")
        self.assertEqual(len({o1["order_token"], o2["order_token"]}), 2)   # 주문마다 고유 토큰
        self.assertEqual(len(self.mailer.calls), 2)
        for mail, tok in zip(self.mailer.calls, [o1["order_token"], o2["order_token"]]):
            self.assertIn(f"/report/{tok}/screen", mail["text"])
        self.assertEqual(len(self.transport.dispatch_requests), 2)
        # 신년 케이스 2도 음력·시각 모름을 그대로 받아들인다
        b2 = json.loads(o2["birth_json"])
        self.assertEqual(b2["calendar"], "lunar")
        self.assertTrue(b2["unknownTime"])


# ---------------------------------------------------------------------------
# 3. 중복 방지 · 차단(오타/누락)
# ---------------------------------------------------------------------------
class DedupAndBlockTests(BaseCase):
    def test_10_duplicate_product_order_id_skipped(self):
        po_id = "2026122900000010"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        r1 = self.poller.poll_once()
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["processed"][0]["outcome"], "success")
        c1 = dict(self.poller.counters)
        self.assertEqual((c1["gen_calls"], c1["mail_calls"], c1["dispatch_calls"]), (1, 1, 1))

        # 같은 주문이 중복 여유(2분) 구간 때문에 다시 들어온 상황
        r2 = self.poller.poll_once()
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["new"], 0)
        self.assertEqual(r2["duplicates"], 1)
        self.assertEqual(r2["processed"], [])
        c2 = self.poller.counters
        self.assertEqual(c2["duplicate_skips"], 1)
        self.assertEqual((c2["gen_calls"], c2["mail_calls"], c2["mail_sent"], c2["dispatch_calls"]),
                         (1, 1, 1, 1))   # 변화 0
        self.assertEqual(len(self.mailer.calls), 1)
        self.assertEqual(len(self.transport.dispatch_requests), 1)
        self.assertTrue(any(e["event"] == "duplicate_skipped" for e in self.events(po_id)))
        # 단일 주문 장부에도 주문은 1건뿐(네이버 productOrderId = idempotency_key 중복 차단)
        orders = self.all_orders()
        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0]["idempotency_key"], "smartstore:" + po_id)
        self.assertEqual(ss.checkout_db.get_by_idempotency("smartstore:" + po_id)["order_token"],
                         self.state(po_id)["order_token"])

    def test_11_email_domain_typo_blocked(self):
        po_id = "2026122900000019"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-love-9900", email="junhyuk.lee@gmai.com", name="이준혁",
            birth="1994-08-05 (양력)", time_text="13:20", gender="남", city="도쿄",
            status="지금은 혼자예요", worries=("제 인연은 언제쯤 나타나나요?",))])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "blocked")
        self.assertEqual(res["processed"][0]["reason"], "EMAIL_DOMAIN_TYPO")
        st = self.state(po_id)
        self.assertEqual(st["stage"], "needs_attention")
        self.assertEqual(st["reason"], "EMAIL_DOMAIN_TYPO")
        # 고쳐서 보내지 않는다 — 주문·생성·메일·발송처리 전부 0
        self.assertIsNone(self.order_of(po_id))
        self.assertEqual(self.all_orders(), [])
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.pdf.calls, [])
        self.assertEqual(self.screen.calls, [])
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])
        self.assertEqual(len(self.alerts), 1)
        self.assertEqual(self.alerts[0]["reason"], "EMAIL_DOMAIN_TYPO")
        # 경보에는 주문번호 끝4자리만
        self.assertNotIn(po_id, json.dumps(self.alerts[0], ensure_ascii=False))
        ev = [e for e in self.events(po_id) if e["event"] == "needs_attention"]
        self.assertEqual(len(ev), 1)
        self.assertNotIn("gmai.com", ev[0]["detail_json"])

    def test_12_email_missing_blocked(self):
        po_id = "2026122900000020"
        self.set_orders([self.make_order(
            po_id=po_id, code="ss-relation-19800", email=None, name="김도윤",
            birth="1992-12-24 (양력)", time_text="20:00", gender="남", city="서울",
            status="직장·동료 사이가 고민이에요", worries=W3["relation"],
            memo_extra=("이메일은 못 적었어요. 문자로 연락 주세요: 010-0000-0020",))])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "blocked")
        self.assertEqual(res["processed"][0]["reason"], "EMAIL_MISSING")
        st = self.state(po_id)
        self.assertEqual(st["stage"], "needs_attention")
        self.assertEqual(st["reason"], "EMAIL_MISSING")
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])
        # 전화번호를 이메일로 짐작하지 않는다 — 주문 행 자체가 만들어지지 않음
        self.assertIsNone(self.order_of(po_id))
        self.assertEqual(self.all_orders(), [])

    def test_13_price_mismatch_and_unknown_code_blocked(self):
        d1 = self.make_order(po_id="2026122900000021", code="ss-love-9900", price=1000)
        d2 = self.make_order(po_id="2026122900000022", code="ss-unknown-9999", price=9900)
        self.set_orders([d1, d2])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        reasons = {p["product_order_id"]: p["reason"] for p in res["processed"]}
        self.assertEqual(reasons["2026122900000021"], "PRICE_MISMATCH")
        self.assertEqual(reasons["2026122900000022"], "UNKNOWN_PRODUCT_CODE")
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])

    def test_14_non_payed_events_filtered_and_claim_blocked(self):
        # (a) 신규 결제가 아닌 이벤트(발송완료·구매확정·취소요청)는 폴링 필터에서 제외
        events = [
            self.make_event("2026122900000031", last_changed_type="DISPATCHED", po_status="DISPATCHED"),
            self.make_event("2026122900000032", last_changed_type="PURCHASE_DECIDED",
                            po_status="PURCHASE_DECIDED"),
            self.make_event("2026122900000033", last_changed_type="PAYED", po_status="PAYED",
                            claim_status="CANCEL_REQUEST"),
        ]
        self.transport.last_changed_default = {
            "data": {"lastChangeStatuses": events, "more": None}}
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["fetched"], 3)
        self.assertEqual(res["new"], 0)
        self.assertEqual(res["processed"], [])
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)

        # (b) 폴링 시점엔 PAYED 였어도 상세에 취소 클레임이 있으면 발송하지 않는다
        po_id = "2026122900000034"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900",
                                         claim_status="CANCEL_DONE")])
        res2 = self.poller.poll_once()
        self.assertTrue(res2["ok"])
        self.assertEqual(res2["processed"][0]["outcome"], "blocked")
        self.assertEqual(res2["processed"][0]["reason"], "ORDER_NOT_PAYED_OR_CLAIMED")
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])


# ---------------------------------------------------------------------------
# 4. 메일 실패 시 dispatch 0회 불변식 · 재시도
# ---------------------------------------------------------------------------
class MailDispatchInvariantTests(BaseCase):
    def _swap_mailer(self, mailer):
        poller = self.make_poller(mailer=mailer)
        self.poller.close()
        self.poller = poller
        self.mailer = mailer
        return poller

    def test_15_mail_failure_dispatches_zero(self):
        mailer = FakeMailer(always_fail=True, log=self.seq)
        poller = self._swap_mailer(mailer)
        po_id = "2026122900000040"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        res = poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "blocked")
        self.assertEqual(res["processed"][0]["reason"], "MAIL_FAILED")

        st = self.state(po_id)
        self.assertEqual(st["stage"], "needs_attention")
        self.assertEqual(st["reason"], "MAIL_FAILED")
        # 초기 1회 + 3회 재시도(1·5·15초 간격) 모두 실패
        self.assertEqual(poller.counters["mail_calls"], 4)
        self.assertEqual(len(mailer.calls), 4)
        self.assertEqual(self.sleeps, [1.0, 5.0, 15.0])
        # 핵심 불변식: 메일 실패 -> dispatch 0회
        self.assertEqual(poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])
        self.assertNotIn("dispatch", self.seq)
        # PDF 는 생성되어 보관되지만 메일은 나가지 않았고, 경보만 남는다
        self.assertEqual(len(self.pdf.calls), 1)
        self.assertEqual(poller.counters["mail_sent"], 0)
        self.assertEqual(len(self.alerts), 1)
        self.assertEqual(self.alerts[0]["reason"], "MAIL_FAILED")
        # 주문 장부에는 남는다(paid · email_status failed → 기존 운영 알림 흐름도 재사용)
        order = self.order_of(po_id)
        self.assertEqual(order["status"], "paid")
        self.assertEqual(order["email_status"], "failed")

    def test_16_mail_transient_failure_then_success(self):
        mailer = FakeMailer(fail_times=2, log=self.seq)
        poller = self._swap_mailer(mailer)
        po_id = "2026122900000041"
        self.set_orders([self.make_order(po_id=po_id, code="ss-newyear-2990",
                                         email="ok.person@gmail.com")])
        res = poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")
        self.assertEqual(poller.counters["mail_calls"], 3)
        self.assertEqual(poller.counters["mail_sent"], 1)
        self.assertEqual(poller.counters["dispatch_calls"], 1)
        self.assertEqual(self.sleeps, [1.0, 5.0])
        self.assertEqual(self.state(po_id)["stage"], "dispatched")

    def test_17_generation_retry_then_success(self):
        pdf = FakePdf(pages=33, fail_times=1, log=self.seq)
        self.poller.render_pdf = pdf
        po_id = "2026122900000042"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")
        self.assertEqual(self.poller.counters["gen_calls"], 2)
        self.assertEqual(len(self.mailer.calls), 1)
        self.assertEqual(self.state(po_id)["stage"], "dispatched")

    def test_18_generation_failure_blocks_before_mail_and_dispatch(self):
        pdf = FakePdf(pages=33, fail_times=99, log=self.seq)
        self.poller.render_pdf = pdf
        po_id = "2026122900000043"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "blocked")
        self.assertEqual(res["processed"][0]["reason"], "GENERATION_FAILED")
        self.assertEqual(self.poller.counters["gen_calls"], 2)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])
        st = self.state(po_id)
        self.assertEqual(st["stage"], "needs_attention")
        order = self.order_of(po_id)
        # 주문에는 'failed' 를 쓰지 않는다(기존 자동환불 경로와 얽히지 않게) — 메일·dispatch 0
        self.assertEqual(order["pdf_status"], "none")
        self.assertEqual(order["email_status"], "none")


# ---------------------------------------------------------------------------
# 5. API 429/500/401 재시도 안전성 · 커서 보존
# ---------------------------------------------------------------------------
class ApiRetrySafetyTests(BaseCase):
    def test_19_api_429_retry_safety(self):
        po_id = "2026122900000050"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        self.transport.last_changed_script.append((429, {"code": "GW.RATE_LIMIT", "message": "rate"}))
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")
        lc_calls = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")]
        self.assertEqual(len(lc_calls), 2)       # 429 1회 → 1초 대기 → 재시도 성공
        self.assertIn(1.0, self.sleeps)
        self.assertEqual(self.state(po_id)["stage"], "dispatched")
        self.assertEqual(self.poller.counters["mail_calls"], 1)
        self.assertEqual(self.poller.counters["dispatch_calls"], 1)

    def test_20_api_500_retry_then_success(self):
        po_id = "2026122900000051"
        self.set_orders([self.make_order(po_id=po_id, code="ss-wealth-9900")])
        self.transport.last_changed_script.extend([
            (500, {"code": "GW.INTERNAL", "message": "server error"}),
            (500, {"code": "GW.INTERNAL", "message": "server error"}),
        ])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")
        lc_calls = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")]
        self.assertEqual(len(lc_calls), 3)       # 500 2회 → 백오프 0.5·1.0 → 성공
        self.assertEqual(self.sleeps[:2], [0.5, 1.0])
        self.assertEqual(self.state(po_id)["stage"], "dispatched")

    def test_21_api_500_exhausted_keeps_cursor_and_retries_next_poll(self):
        po_id = "2026122900000052"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        self.transport.last_changed_script.extend([
            (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
        ])
        res = self.poller.poll_once()
        self.assertFalse(res["ok"])
        self.assertEqual(res["stage"], "last_changed_statuses")
        self.assertEqual(res["error"], "GW.INTERNAL")
        self.assertFalse(res["cursor_advanced"])
        # 커서가 전진하지 않아 missing 없이 다음 폴링이 같은 구간을 다시 본다
        self.assertIsNone(self.poller.store.get_cursor())
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.poller.store.list_by_stage(["detected"]), [])

        # 다음 폴링: 정상 200 → 주문 1건 정확히 1회 처리
        res2 = self.poller.poll_once()
        self.assertTrue(res2["ok"])
        self.assertEqual(len(res2["processed"]), 1)
        self.assertEqual(res2["processed"][0]["outcome"], "success")
        self.assertEqual(self.poller.counters["gen_calls"], 1)
        self.assertEqual(self.poller.counters["dispatch_calls"], 1)
        self.assertIsNotNone(self.poller.store.get_cursor())

    def test_22_api_500_on_query_does_not_advance_cursor(self):
        po_id = "2026122900000053"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        self.transport.query_script.extend([
            (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
        ])
        res = self.poller.poll_once()
        self.assertFalse(res["ok"])
        self.assertEqual(res["stage"], "product_orders_query")
        self.assertIsNone(self.poller.store.get_cursor())
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        # 주문은 detected 로 큐에 남아 있고, 다음 폴링에서 상세 조회 후 1회만 처리된다
        self.assertEqual(len(self.poller.store.list_by_stage(["detected"])), 1)
        res2 = self.poller.poll_once()
        self.assertTrue(res2["ok"])
        self.assertEqual(res2["duplicates"], 1)      # 재조회된 last-changed 는 중복으로 스킵
        self.assertEqual(res2["processed"][0]["outcome"], "success")
        self.assertEqual(self.poller.counters["gen_calls"], 1)


# ---------------------------------------------------------------------------
# 6. 커서·파라미터 · 페이지네이션 · dispatch 재시도/가드
# ---------------------------------------------------------------------------
class CursorPaginationDispatchTests(BaseCase):
    def test_23_poll_params_and_cursor_math(self):
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        lc = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")]
        self.assertEqual(len(lc), 1)
        p = lc[0]["params"]
        self.assertEqual(p["lastChangedFrom"], "2026-12-29T08:58:00.000+09:00")  # now - 2분
        self.assertEqual(p["lastChangedTo"], "2026-12-29T09:00:00.000+09:00")
        self.assertEqual(p["limitCount"], 300)
        self.assertNotIn("moreSequence", p)
        self.assertNotIn("lastChangedType", p)   # 서버 필터 대신 로컬 필터
        self.assertEqual(ss.iso3_kst(self.poller.store.get_cursor()), "2026-12-29T09:00:00.000+09:00")

        self.now = NOW0 + timedelta(minutes=1)
        self.poller.poll_once()
        lc2 = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")][-1]
        # 커서(09:00:00) - 2분 중복 여유 = 08:58:00
        self.assertEqual(lc2["params"]["lastChangedFrom"], "2026-12-29T08:58:00.000+09:00")
        self.assertEqual(lc2["params"]["lastChangedTo"], "2026-12-29T09:01:00.000+09:00")
        self.assertEqual(ss.iso3_kst(self.poller.store.get_cursor()), "2026-12-29T09:01:00.000+09:00")

    def test_24_pagination_more_sequence(self):
        d1 = self.make_order(po_id="2026122900000061", code="ss-love-9900")
        d2 = self.make_order(po_id="2026122900000062", code="ss-work-9900")
        for d in (d1, d2):
            self.transport.query_details[d["productOrder"]["productOrderId"]] = d
        e1 = self.make_event("2026122900000061")
        e2 = self.make_event("2026122900000062")
        page1 = {"data": {"lastChangeStatuses": [e1],
                          "more": {"moreFrom": "2026-12-29T08:59:10.000+09:00",
                                   "moreSequence": "SEQ-PAGE-2"}}}
        page2 = {"data": {"lastChangeStatuses": [e2], "more": None}}
        self.transport.last_changed_pages.extend([page1, page2])

        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["fetched"], 2)
        self.assertEqual(res["new"], 2)
        self.assertEqual(sorted(p["outcome"] for p in res["processed"]), ["success", "success"])

        lc = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")]
        self.assertEqual(len(lc), 2)
        self.assertEqual(lc[1]["params"]["moreSequence"], "SEQ-PAGE-2")
        self.assertEqual(lc[1]["params"]["lastChangedFrom"], "2026-12-29T08:59:10.000+09:00")
        # 상세 조회는 30건 배치 — 두 id 를 한 요청에 모은다(메일 직전 재확인 조회와 별개)
        q = [c for c in self.transport.calls if c["path"].endswith("/product-orders/query")]
        batch = [c for c in q if sorted(c["json"]["productOrderIds"]) ==
                 ["2026122900000061", "2026122900000062"]]
        self.assertEqual(len(batch), 1)

    def test_25_dispatch_retry_only_never_resends_mail(self):
        po_id = "2026122900000065"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        # 1차 폴링: 메일 성공, dispatch 는 500 x3 로 일시 실패 → 상태 mailed 유지
        self.transport.dispatch_script.extend([
            (500, {"code": "GW.INTERNAL"}), (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
        ])
        res1 = self.poller.poll_once()
        self.assertTrue(res1["ok"])
        self.assertEqual(res1["processed"][0]["outcome"], "retry_later")
        self.assertEqual(self.state(po_id)["stage"], "mailed")
        self.assertEqual(self.poller.counters["mail_calls"], 1)
        self.assertEqual(self.poller.counters["dispatch_calls"], 1)
        self.assertEqual(self.transport.dispatch_requests, [])

        # 2차 폴링: 메일은 다시 보내지 않고 dispatch 만 재시도 → 성공
        res2 = self.poller.poll_once()
        self.assertTrue(res2["ok"])
        self.assertEqual(res2["processed"][0]["outcome"], "success")
        self.assertEqual(self.state(po_id)["stage"], "dispatched")
        self.assertEqual(self.poller.counters["mail_calls"], 1)      # 메일 재발송 0
        self.assertEqual(len(self.mailer.calls), 1)
        self.assertEqual(self.poller.counters["dispatch_calls"], 2)
        self.assertEqual(len(self.transport.dispatch_requests), 1)

    def test_26_dispatch_already_done_and_fail_info(self):
        # (a) 이미 발송처리된 주문(중복) → dispatched 로 종결
        po_a = "2026122900000071"
        # (b) 배송없음 상품이 아니어서 거절 → needs_attention DISPATCH_FAILED (메일은 이미 성공)
        po_b = "2026122900000072"
        self.set_orders([self.make_order(po_id=po_a, code="ss-love-9900"),
                         self.make_order(po_id=po_b, code="ss-work-9900")])
        self.transport.dispatch_fail[po_a] = {"code": "GW.DUPLICATE_DISPATCH",
                                              "message": "이미 발송처리된 주문입니다."}
        self.transport.dispatch_fail[po_b] = {"code": "GW.FORBIDDEN",
                                              "message": "배송없음 상품이 아닙니다."}
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        self.assertEqual(out[po_a]["outcome"], "success")
        self.assertEqual(self.state(po_a)["stage"], "dispatched")
        self.assertEqual(out[po_b]["outcome"], "blocked")
        self.assertEqual(out[po_b]["reason"], "DISPATCH_FAILED")
        self.assertEqual(self.state(po_b)["stage"], "needs_attention")
        self.assertEqual(self.poller.counters["mail_sent"], 2)   # 둘 다 메일은 성공

    def test_27_dispatch_guard_requires_mailed(self):
        row = {"product_order_id": "X", "stage": "generated"}
        with self.assertRaises(RuntimeError):
            self.poller._step_dispatch(row)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)

        # 실제 차단 주문(needs_attention)에 대해서도 dispatch 금지
        po_id = "2026122900000075"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900",
                                         email="bad@gmai.com")])
        self.poller.poll_once()
        self.assertEqual(self.state(po_id)["stage"], "needs_attention")
        with self.assertRaises(RuntimeError):
            self.poller._step_dispatch(self.state(po_id))
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)


# ---------------------------------------------------------------------------
# 7. 파서 형식 변형 · 개인정보 마스킹 · 보관 파기(재사용)
# ---------------------------------------------------------------------------
class ParserAndPrivacyTests(BaseCase):
    def test_28_memo_format_variants_parser(self):
        # (1) 번호형 템플릿 + '1993년 4월 3일 양력' + '오후 2시 5분' + '남성' + '대구'
        po = {"shippingMemo": "\n".join([
            "1) 받으실 이메일: dohyun.jang@naver.com",
            "2) 이름(표지): 장도현",
            "3) 생년월일: 1993년 4월 3일 양력",
            "4) 태어난 시각: 오후 2시 5분",
            "5) 성별: 남성",
            "6) 태어난 곳: 대구",
            "7) 갈래·고민: 연애 / 직장 동료와의 관계가 왜 어려울까요? / 연애가 잘 안돼요",
            "8) 지금 상황: 지금은 혼자예요",
        ])}
        f = ip.parse_customer_input(po)
        self.assertEqual(f["email"], "dohyun.jang@naver.com")
        self.assertEqual(f["name"], "장도현")
        self.assertEqual(f["birth"], {"calendar": "solar", "y": 1993, "m": 4, "d": 3, "leap": False})
        self.assertEqual(f["time"], "14:05")
        self.assertFalse(f["unknownTime"])
        self.assertEqual(f["gender"], "male")
        self.assertEqual(f["city"], "대구")
        self.assertEqual(f["topic_in_memo"], "love")
        self.assertEqual(len(f["worries"]), 2)

        # (2) 불릿형 + 라벨 두 줄(갈래 / 고민) + 점 날짜 + '모름'
        po2 = {"shippingMemo": "\n".join([
            "- 받으실 이메일: yerin.kang91@kakao.com",
            "- 이름(표지): 강예린",
            "- 생년월일: 1991.05.20 음력",
            "- 태어난 시각: 모름",
            "- 성별: 여",
            "- 태어난 곳: 서울특별시",
            "- 갈래: 재물",
            "- 고민: 부업 수입이 언제쯤 안정될까요?",
            "- 지금 상황: 프리랜서·부업 중이에요",
        ])}
        f2 = ip.parse_customer_input(po2)
        self.assertEqual(f2["birth"]["calendar"], "lunar")
        self.assertTrue(f2["unknownTime"])
        self.assertIsNone(f2["time"])
        self.assertEqual(f2["gender"], "female")
        self.assertEqual(f2["city"], "서울")
        self.assertEqual(f2["topic_in_memo"], "wealth")
        self.assertEqual(f2["worries"], ["부업 수입이 언제쯤 안정될까요?"])
        self.assertEqual(f2["status"], "프리랜서·부업 중이에요")

        # (3) 날짜 오류 — 그 해에 없는 윤달
        po3 = {"shippingMemo": "1) 받으실 이메일: a@naver.com\n2) 이름: 홍길동\n3) 생년월일: 1990-06-12 (음력, 윤달)\n"
                               "4) 태어난 시각: 10:00\n5) 성별: 남\n6) 태어난 곳: 서울\n"
                               "7) 갈래·고민: 연애 / 질문\n8) 지금 상황: 썸이 있어요"}
        with self.assertRaises(ip.InputParseError) as ctx:
            ip.parse_customer_input(po3)
        self.assertEqual(ctx.exception.code, "BIRTH_LUNAR_LEAP_INVALID")

        # (4) 도시 73곳에 없는 곳 → 짐작하지 않고 차단
        po4 = {"shippingMemo": "1) 받으실 이메일: a@naver.com\n2) 이름: 홍길동\n3) 생년월일: 1990-05-12 양력\n"
                               "4) 태어난 시각: 10:00\n5) 성별: 남\n6) 태어난 곳: 암스테르담\n"
                               "7) 갈래·고민: 연애 / 질문\n8) 지금 상황: 썸이 있어요"}
        with self.assertRaises(ip.InputParseError) as ctx4:
            ip.parse_customer_input(po4)
        self.assertEqual(ctx4.exception.code, "CITY_UNKNOWN")

        # (5) 갈래 불일치(상품은 연애, 메모는 재물) → 읽기는 하고, 상품 검증에서 차단
        po5 = {"shippingMemo": "1) 받으실 이메일: a@naver.com\n2) 이름: 홍길동\n3) 생년월일: 1990-05-12 양력\n"
                               "4) 태어난 시각: 10:00\n5) 성별: 남\n6) 태어난 곳: 서울\n"
                               "7) 갈래·고민: 재물 / 질문\n8) 지금 상황: 썸이 있어요"}
        f5 = ip.parse_customer_input(po5)
        self.assertEqual(f5["topic_in_memo"], "wealth")
        with self.assertRaises(ip.InputParseError) as ctx5:
            ss.validate_customer_input(f5, "topic_9900", "love")
        self.assertEqual(ctx5.exception.code, "TOPIC_MISMATCH")

        # (6) 시각 줄 누락 → 차단
        po6 = {"shippingMemo": "1) 받으실 이메일: a@naver.com\n2) 이름: 홍길동\n3) 생년월일: 1990-05-12 양력\n"
                               "5) 성별: 남\n6) 태어난 곳: 서울\n7) 갈래·고민: 연애 / 질문\n8) 지금 상황: 썸이 있어요"}
        with self.assertRaises(ip.InputParseError) as ctx6:
            ip.parse_customer_input(po6)
        self.assertEqual(ctx6.exception.code, "TIME_MISSING")

        # (7) 값이 없으면 None 으로 — '없음'을 짐작해 채우지 않는다 (상품별 필수 여부는 smartstore 몫)
        po7 = {"shippingMemo": "1) 받으실 이메일: a@naver.com\n2) 생년월일: 1990-05-12 양력\n"
                               "3) 태어난 시각: 10:00"}
        f7 = ip.parse_customer_input(po7)
        self.assertIsNone(f7["name"])
        self.assertIsNone(f7["gender"])
        self.assertIsNone(f7["city"])
        self.assertIsNone(f7["status"])
        with self.assertRaises(ip.InputParseError) as ctx7:
            ss.validate_customer_input(f7, "topic_9900", "love")
        self.assertEqual(ctx7.exception.code, "NAME_MISSING")

    def test_29_privacy_masking_events_and_db_permissions(self):
        po_id = "2026122900000080"
        email = "privacy.person0314@gmail.com"
        name = "가상이름"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900", email=email,
                                         name=name, birth="1994-07-22 (양력)",
                                         time_text="14:05", gender="남", city="서울")])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "success")

        # 폴러 이벤트·상태표·알림에는 이메일·이름·생년월일·전화 원문이 없어야 한다
        # (product_order_id 열은 DB 안의 키일 뿐 — detail_json·로그·알림에는 주문번호 원문 0)
        ev_blob = json.dumps(self.events(po_id), ensure_ascii=False)
        for secret in (email, name, "1994-07-22", "010-0000-0001"):
            self.assertNotIn(secret, ev_blob)
        for e in self.events(po_id):
            self.assertNotIn(po_id, e["detail_json"] or "")

        st = self.state(po_id)
        self.assertEqual(st["email_masked"], "p***@g***.com")
        meta_blob = st["meta_json"] or ""
        for secret in (email, name, "1994-07-22"):
            self.assertNotIn(secret, meta_blob)
        self.assertNotIn(po_id, json.dumps(self.alerts, ensure_ascii=False))

        self.assertEqual(ss.mask_email(email), "p***@g***.com")
        self.assertEqual(ss.mask_order_id(po_id), "…0080")
        self.assertEqual(ss.scrub_text(f"연락 {email} / 010-0000-0001"),
                         "연락 <email> / <phone>")

        # 개인정보 원문은 orders 표(장부)에만 있다 — DB 파일 600
        order = self.order_of(po_id)
        self.assertEqual(order["email_to"], email)
        self.assertEqual(order["customer_name"], name)
        self.assertNotIn(po_id, order["payment_id"])   # 알림에 쓰는 payment_id 는 비가역 표식
        mode = stat.S_IMODE(os.stat(self.poller.store.path).st_mode)
        self.assertEqual(mode, 0o600)

    def test_30_purge_expired_after_30_days(self):
        # 30일 파기는 기존 checkout maintenance.purge_expired_orders 재사용
        po_id = "2026122900000081"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900",
                                         email="old.order@gmail.com")])
        self.poller.poll_once()
        order = self.order_of(po_id)
        self.assertIsNotNone(order)
        pdf_file = pathlib.Path(order["pdf_path"])
        self.assertTrue(pdf_file.exists())

        # 30일 경과 전에는 그대로
        self.now = NOW0 + timedelta(days=29)
        out = maintenance.purge_expired_orders(now=self.now)
        self.assertEqual(out["purged"], 0)
        self.assertIsNotNone(self.order_of(po_id)["email_to"])
        self.assertTrue(pdf_file.exists())

        # 30일 경과 후 파기 — 생년월일·질문·이메일·이름·PDF 경로 삭제 + PDF 파일 삭제
        self.now = NOW0 + timedelta(days=31)
        out2 = maintenance.purge_expired_orders(now=self.now)
        self.assertEqual(out2["purged"], 1)
        o = self.order_of(po_id)
        self.assertIsNotNone(o)                    # 주문 최소 기록은 남는다
        self.assertIsNotNone(o["purged_at"])
        self.assertEqual(o["birth_json"], "{}")
        self.assertEqual(o["questions_json"], "[]")
        self.assertIsNone(o["email_to"])
        self.assertIsNone(o["customer_name"])
        self.assertIsNone(o["pdf_path"])
        self.assertFalse(pdf_file.exists())
        # 누가 봐도 스마트스토어 주문이었다는 표식(utm_source)은 장부에 남는다
        self.assertEqual(o["utm_source"], "smartstore")

    def test_31_status_machine_resume_from_mailed_only_dispatches(self):
        po_id = "2026122900000082"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        # dispatch 실패를 주입해 'mailed' 상태로 세운다
        self.transport.dispatch_script.extend([
            (500, {"code": "GW.INTERNAL"}), (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
        ])
        r1 = self.poller.poll_once()
        self.assertEqual(r1["processed"][0]["outcome"], "retry_later")
        self.assertEqual(self.state(po_id)["stage"], "mailed")
        # 재시작을 흉내: 같은 checkout.db 로 새 poller 인스턴스(토큰·메모리 상태 초기화)
        p2 = self.make_poller()
        self.poller.close()
        self.poller = p2
        r2 = p2.poll_once()
        self.assertTrue(r2["ok"])
        out = [x for x in r2["processed"] if x["product_order_id"] == po_id]
        self.assertEqual(out[0]["outcome"], "success")
        self.assertEqual(p2.counters["mail_calls"], 0)       # 메일은 다시 보내지 않는다
        self.assertEqual(p2.counters["gen_calls"], 0)        # 책도 다시 만들지 않는다
        self.assertEqual(p2.counters["dispatch_calls"], 1)
        self.assertEqual(self.state(po_id)["stage"], "dispatched")


# ---------------------------------------------------------------------------
# 8. v2 신규 — 리뷰 5가지 (①~⑤)
# ---------------------------------------------------------------------------
class ReviewV2AddedTests(BaseCase):
    def test_32_mail_ok_dispatch_only_fail_no_regen_no_remail(self):
        """① 메일 성공(mailed) + dispatch만 실패 → 재생성·재메일 0회, dispatch만 재시도."""
        po_id = "2026122900000090"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        self.transport.dispatch_script.extend([
            (500, {"code": "GW.INTERNAL"}), (500, {"code": "GW.INTERNAL"}),
            (500, {"code": "GW.INTERNAL"}),
        ])
        r1 = self.poller.poll_once()
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["processed"][0]["outcome"], "retry_later")
        st1 = self.state(po_id)
        self.assertEqual(st1["stage"], "mailed")
        o1 = self.order_of(po_id)
        self.assertEqual(o1["email_status"], "sent")
        self.assertEqual(o1["pdf_status"], "ready")
        self.assertEqual(self.poller.counters["gen_calls"], 1)
        self.assertEqual(self.poller.counters["mail_calls"], 1)
        self.assertEqual(self.poller.counters["mail_sent"], 1)
        self.assertEqual(self.poller.counters["dispatch_calls"], 1)
        self.assertEqual(len(self.mailer.calls), 1)
        self.assertEqual(len(self.pdf.calls), 1)

        # 2차 폴링 — 메일 성공 뒤 dispatch 만 실패한 주문: 생성·메일 없이 dispatch 만
        r2 = self.poller.poll_once()
        self.assertTrue(r2["ok"])
        self.assertEqual(r2["processed"][0]["outcome"], "success")
        self.assertEqual(self.state(po_id)["stage"], "dispatched")
        self.assertEqual(self.poller.counters["gen_calls"], 1)      # 재생성 0
        self.assertEqual(self.poller.counters["mail_calls"], 1)     # 재메일 0
        self.assertEqual(self.poller.counters["mail_sent"], 1)
        self.assertEqual(self.poller.counters["dispatch_calls"], 2) # dispatch 만 1회 더
        self.assertEqual(len(self.mailer.calls), 1)
        self.assertEqual(len(self.pdf.calls), 1)
        o2 = self.order_of(po_id)
        self.assertEqual(o2["email_status"], "sent")
        self.assertEqual(o2["pdf_status"], "ready")
        self.assertEqual(len(self.all_orders()), 1)                 # 주문은 여전히 1건
        evs = [e["event"] for e in self.events(po_id)]
        self.assertIn("dispatch_retry_later", evs)
        self.assertIn("dispatched", evs)

    def test_33_quantity_two_or_two_products_in_one_order_blocked(self):
        """③ 수량 2개 이상 또는 한 번에 2상품 주문 → 짐작하지 않고 즉시 멈춤 + 알림."""
        po_qty = "2026122900000091"
        po_a = "2026122900000092"
        po_b = "2026122900000093"
        d_qty = self.make_order(po_id=po_qty, code="ss-love-9900", quantity=2)
        d_a = self.make_order(po_id=po_a, code="ss-work-9900", order_id="ORD-MULTI-0001")
        d_b = self.make_order(po_id=po_b, code="ss-wealth-9900", order_id="ORD-MULTI-0001")
        self.set_orders([d_qty, d_a, d_b])

        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        self.assertEqual(out[po_qty]["outcome"], "blocked")
        self.assertEqual(out[po_qty]["reason"], "QUANTITY_NOT_ONE")
        for p in (po_a, po_b):
            self.assertEqual(out[p]["outcome"], "blocked")
            self.assertEqual(out[p]["reason"], "MULTI_PRODUCT_ORDER")
            self.assertEqual(self.state(p)["stage"], "needs_attention")

        # 짐작해서 만들지 않는다 — 주문·생성·메일·dispatch 0
        self.assertEqual(self.all_orders(), [])
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])
        # 알림 3건(각 주문 사유코드 포함)
        self.assertEqual(len(self.alerts), 3)
        self.assertEqual(sorted(a["reason"] for a in self.alerts),
                         ["MULTI_PRODUCT_ORDER", "MULTI_PRODUCT_ORDER", "QUANTITY_NOT_ONE"])
        self.assertNotIn(po_qty, json.dumps(self.alerts, ensure_ascii=False))

    def test_34_topic_mismatch_and_premium_topic_missing_blocked(self):
        """④ 상품-메모 주제 불일치 / 프리미엄(19,800원) 주제 미선택 → 즉시 멈춤 + 알림."""
        po_mm = "2026122900000094"
        po_nt = "2026122900000095"
        d_mm = self.make_order(po_id=po_mm, code="ss-love-9900",
                               worries=("제 인연은 언제쯤 나타나나요?",), gal_label="재물")
        d_nt = self.make_order(po_id=po_nt, code="ss-19800",
                               status="직장에서 월급 받아요",
                               worries=("올해 운이 좋을까요?", "내년은 어떨까요?", "뭐가 좋을까요?"),
                               gal_label="")
        self.set_orders([d_mm, d_nt])

        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        self.assertEqual(out[po_mm]["outcome"], "blocked")
        self.assertEqual(out[po_mm]["reason"], "TOPIC_MISMATCH")
        self.assertEqual(out[po_nt]["outcome"], "blocked")
        self.assertEqual(out[po_nt]["reason"], "TOPIC_NOT_SELECTED")
        self.assertEqual(self.state(po_mm)["reason"], "TOPIC_MISMATCH")
        self.assertEqual(self.state(po_nt)["reason"], "TOPIC_NOT_SELECTED")

        self.assertEqual(self.all_orders(), [])
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(len(self.alerts), 2)
        self.assertEqual(sorted(a["reason"] for a in self.alerts),
                         ["TOPIC_MISMATCH", "TOPIC_NOT_SELECTED"])

        # 대조군: 같은 프리미엄 '주제 선택형' 상품이라도 메모에 갈래를 적으면 정상 진행
        po_ok = "2026122900000096"
        d_ok = self.make_order(po_id=po_ok, code="ss-19800", worries=W3["wealth"],
                               gal_label="재물", status="직장에서 월급 받아요")
        self.set_orders([d_ok])
        res2 = self.poller.poll_once()
        self.assertTrue(res2["ok"])
        self.assertEqual(res2["processed"][0]["outcome"], "success")
        st = self.state(po_ok)
        self.assertEqual(st["stage"], "dispatched")
        self.assertEqual(st["topic"], "wealth")
        self.assertEqual(self.order_of(po_ok)["amount"], 19800)

    def test_35_canceled_during_generation_stops_before_mail(self):
        """② PDF/화면 생성 중 손님 취소 → 메일 발송 직전 주문 상태 재확인해 발송 중단 + 알림."""
        po_a = "2026122900000097"   # productOrderStatus=CANCEL_REQUESTED
        po_b = "2026122900000098"   # claimStatus=CANCEL_REQUEST
        d_a = self.make_order(po_id=po_a, code="ss-love-9900", email="cancel.a@gmail.com")
        d_b = self.make_order(po_id=po_b, code="ss-work-9900", email="cancel.b@gmail.com")
        self.set_orders([d_a, d_b])

        by_email = {"cancel.a@gmail.com": po_a, "cancel.b@gmail.com": po_b}

        def _cancel_during_generation(order):
            pid = by_email.get(order["email_to"])
            if pid == po_a:
                self.transport.query_details[pid]["productOrder"]["productOrderStatus"] = "CANCEL_REQUESTED"
            elif pid == po_b:
                self.transport.query_details[pid]["productOrder"]["claimStatus"] = "CANCEL_REQUEST"

        self.pdf.on_call = _cancel_during_generation
        self.poller.render_pdf = self.pdf

        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        for p in (po_a, po_b):
            self.assertEqual(out[p]["outcome"], "blocked")
            self.assertEqual(out[p]["reason"], "ORDER_CANCELED_BEFORE_MAIL")
            self.assertEqual(self.state(p)["stage"], "needs_attention")
            self.assertEqual(self.state(p)["reason"], "ORDER_CANCELED_BEFORE_MAIL")

        # 메일 생성·발송 0 · dispatch 0 (PDF 는 이미 만들어졌지만 보내지 않는다)
        self.assertEqual(len(self.pdf.calls), 2)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(len(self.mailer.calls), 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(self.transport.dispatch_requests, [])
        self.assertNotIn("mail", self.seq)
        self.assertNotIn("dispatch", self.seq)

        # 재확인 조회가 PDF 생성 뒤에 있었다(생성 전 1회 배치 + 생성 후 주문별 재확인)
        first_pdf = self.seq.index("pdf")
        self.assertIn("query", self.seq[first_pdf + 1:])

        # 주문 장부에도 취소로 남고, 알림 2건
        for p in (po_a, po_b):
            o = self.order_of(p)
            self.assertEqual(o["status"], "cancelled")
            self.assertIsNotNone(o["cancelled_at"])
            self.assertNotEqual(o["email_status"], "sent")
        self.assertEqual(len(self.alerts), 2)
        self.assertEqual([a["reason"] for a in self.alerts], ["ORDER_CANCELED_BEFORE_MAIL"] * 2)

    def test_36_stopped_order_alert_within_three_minutes(self):
        """⑤ 멈춘 주문 알림이 즉시(늦어도 2~3분 이내, 10분 SLA 안) 발동하는지 타이밍·호출 검증."""
        po_1 = "2026122900000101"   # 수량 2개
        po_2 = "2026122900000102"   # 주제 불일치
        po_3 = "2026122900000103"   # 이메일 오타

        # 결제 시각 08:59:00. 첫 폴링 08:59:30 — 아직 네이버에 이벤트가 안 보임
        self.now = NOW0 - timedelta(seconds=30)
        r0 = self.poller.poll_once()
        self.assertTrue(r0["ok"])
        self.assertEqual(self.alerts, [])

        # 다음 폴링 09:00:00 — 감지와 같은 사이클 안에서 즉시 알림
        self.now = NOW0
        self.set_orders([
            self.make_order(po_id=po_1, code="ss-love-9900", quantity=2),
            self.make_order(po_id=po_2, code="ss-wealth-9900",
                            worries=("모으기 좋은 때가 궁금해요",), gal_label="연애"),
            self.make_order(po_id=po_3, code="ss-work-9900", email="typo.user@gmai.com"),
        ])
        r1 = self.poller.poll_once()
        self.assertTrue(r1["ok"])
        out = {p["product_order_id"]: p for p in r1["processed"]}
        self.assertEqual(out[po_1]["reason"], "QUANTITY_NOT_ONE")
        self.assertEqual(out[po_2]["reason"], "TOPIC_MISMATCH")
        self.assertEqual(out[po_3]["reason"], "EMAIL_DOMAIN_TYPO")

        # 알림 3건이 이 폴링 안에서 바로 발동(대기·배치 없음 → sleep 0)
        self.assertEqual(len(self.alerts), 3)
        self.assertEqual(self.sleeps, [])
        for a in self.alerts:
            at = datetime.fromisoformat(a["at"])
            delta = (at - PAID_AT0).total_seconds()
            self.assertGreaterEqual(delta, 0)
            self.assertLessEqual(delta, 180)    # 결제 후 2~3분 이내
            self.assertLess(delta, 600)         # 10분 SLA 안
            self.assertNotIn("202612290000", json.dumps(a, ensure_ascii=False))  # 주문번호는 끝 4자리만

        # 기본 폴러 주기는 60초 — 결제 직후 놓쳐도 다음 폴링에서 즉시 알림(최악 ~60초+처리)
        self.assertEqual(self.poller.poll_interval_s, 60.0)

        # 다음 폴링에서도 재알림 없음(멈춘 주문 1건당 알림 1회)
        self.now = NOW0 + timedelta(minutes=1)
        self.poller.poll_once()
        self.assertEqual(len(self.alerts), 3)

        # 알림 경로는 기존 운영 알림 훅(alerts.notify_operator) 재사용 — 기본 alert_fn 확인
        captured = []
        orig = ss.alerts.notify_operator

        def _capture(kind, order=None, message="", extra=None):
            captured.append({"kind": kind, "order": order, "message": message, "extra": extra})

        ss.alerts.notify_operator = _capture
        try:
            self.now = NOW0 + timedelta(minutes=2)
            p2 = self.make_poller(alert_fn=None)
            self.poller.close()
            self.poller = p2
            po_bad = "2026122900000109"
            self.set_orders([self.make_order(po_id=po_bad, code="ss-love-9900",
                                             email="bad.typo@gmai.com")])
            r = p2.poll_once()
            self.assertEqual(r["processed"][0]["reason"], "EMAIL_DOMAIN_TYPO")
            self.assertEqual(len(captured), 1)
            self.assertEqual(captured[0]["kind"], "smartstore_order_stopped")
            self.assertIsNone(captured[0]["order"])        # 주문 dict 통째로 넘기지 않음(개인정보 0)
            self.assertIn("EMAIL_DOMAIN_TYPO", captured[0]["message"])
            self.assertNotIn(po_bad, captured[0]["message"])  # 주문번호는 끝 4자리만
        finally:
            ss.alerts.notify_operator = orig


if __name__ == "__main__":
    try:
        suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    finally:
        shutil.rmtree(_TMP_ROOT, ignore_errors=True)
    sys.exit(0 if result.wasSuccessful() else 1)
