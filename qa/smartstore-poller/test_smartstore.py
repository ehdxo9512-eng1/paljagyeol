# -*- coding: utf-8 -*-
"""smartstore.py v6.1 단위·모의 시험 — 가짜 주문(mock)으로 전 구간 검증 (61 tests).

실행:  python3 test_smartstore.py        (pytest 불필요 · 표준 unittest)

v6 시험 기준: iwinv /opt/paljagyeol/checkout-server/checkout 2026-12-29 15:02 KST 읽기 전용 사본
(work/paljagyeol/smartstore-poller-v6/checkout-server/checkout · md5는 live_server_code_manifest.json)
+ 라이브 사이트 https://paljagyeol.com/ `<script id="wqjs">` WQ.read (2026-12-29 15:36 KST 사본) → wq_rules.py
+ 클로드가 붙인 wq_stop_extra.py (Discord 1587364816803074170 · md5 eaea2c4e157787ff0d855a383884f2de).
+ v6.1: wq_stop_extra.py 를 클로드 wq_stop_extra_v2.py (Discord 1587369943920541736 · md5 19af763ba94a7c43cc05a1e410a8e212)로 교체 —
+   HELP2 「뛰어내렸으면」「뛰어내려」 추가(뛰어내(리(고\s*싶|면)|릴|려|렸)), 「언제 죽을까요」 차단 유지, 3범주 help·harm·loss 유지.
+   신규 test_61 (기존 60 유지).

v6 구조 (클로드·뮤즈 v5 검수 반영 — 2026-12-29)
  - 기존 57개 유지. test_54 는 차단 범위가 13개 → 3범주(help·harm·loss)로 좁혀진 데 맞춰 단언을 갱신
    (wq_rules.read 13개 out 분류는 그대로 확인 · crisis_worry_for 는 3범주만 멈춤 · harm 알림은 112 안내).
  - 신규 58~60:
    58 멈추는 범위 축소 — 라이브 책 파일(653d60d8)에 따뜻한 답이 있는 4문장·나머지 out 10범주는 통과(주문까지 성공)
    59 wq_stop_extra.stop_kind 통합 — 뛰어내리고 싶어요·죽어버릴까 생각해요·남친이 목을 졸랐어요·
       아빠한테 맞았어요·헤어지자니까 죽인대요 차단 / 좋아 죽겠어요·회사 때려치우고 싶어요·유산 상속·
       경제 위기라 돈이 걱정돼요·회사가 위기인데 이직해도 될까요 통과 (+「혼자 살 자신이 없어요」·「언제 죽을까요」 명시)
    60 멈췄을 때 사람 검토용 안내문 3범주 분리 — help 109 / harm 112·1366·117·1350 / loss 위로+고민 바꾸기 · 자동 문구 없음
  - v6.1 신규 61:
    61 wq_stop_extra_v2.py 반영 — 「뛰어내렸으면」「뛰어내려」 차단(help) · 「언제 죽을까요」 차단 유지 ·
       기존 경계(차단 5 · 통과 5) 유지 · 주문 2건 CRISIS_WORRY(help·109) 확인

안전장치
  - 실제 네이버 API 호출 0: FakeTransport 주입 + urllib.request.urlopen 차단.
  - 실제 메일 발송 0: checkout.mailer.send_email 을 FakeMailer 로 교체(SMTP/RESEND env 비움).
  - 실제 PDF/화면 생성 0: FakePdf / FakeScreen 주입(가짜 PDF 파일만 로컬 임시폴더에 씀).
  - 라이브 DB 0: CHECKOUT_DATA_DIR / checkout.db 경로를 전부 임시폴더로 강제.
  - 지출 0원.

v5 구조 (클로드·뮤즈 v4 검수 — 오픈 전 필수 4건 반영 — 2026-12-29)
  - 기존 01~53 유지(test_52 의 GENDER_MISSING 「템플릿 없음」 단언만 v5 안내 문구로 갱신).
  - 신규 54~57:
    54 ① [P0] 고민마다 사이트 WQ.read 검사 — out 이면 책 제작·발송 0 + 알림(사람 확인 필수 · 자동 문구 없음 · 109 문구)
    55 ② `남자친구와 결혼해도 될까요` 를 `남자` 로 읽지 않는다 — 성별은 성별 칸/홀로 적힌 말에서만 · 없으면 멈춤+알림+안내
    56 ③ 이름표(`고민:`/`고민1:`)가 붙은 고민은 날짜·시각을 지우지 않고 원문 그대로 (자유 글만 제거)
    57 ④ 프리미엄(19,800원) — 물음표 없이 쉼표로 정확히 세 덩이면 세 고민으로 분리

v4 구조 (클로드·뮤즈 v3 검수 8건 반영 — 2026-12-29)
  - 기존 01~46 유지(test_38(d)는 v4 「채워서 진행」으로 갱신).
  - 신규 47~53:
    47 뮤즈 5개 필수 테스트 원문 그대로(고민1/2/3 · 시각+도시 부산 · 쉼표 고민 3개 · 이메일 2개 멈춤 · 솔로 통과)
    48 프리미엄 고민1/2/3 번호 라벨 정확히 3개 + 메타 라벨 줄(태어난 도시·성별·이름·이메일) 고민 후보 제외
    49 쉼표 한 줄 고민 분리 + 모자라거나 비어도 멈추지 않고 대표 기본 고민으로 채워 진행(확인 문구 없음)
    50 시각과 같은 줄의 도시 추출(`1993/12/01 양력 오후 2시 30분 부산`) · 없으면 서울
    51 서로 다른 이메일 2개 → 어디에 있든 EMAIL_MISMATCH + 알림(짐작 금지)
    52 멈춤 알림에 1:1 손님 안내 문구 템플릿(customer_reply_template) + 개인정보 주의 메모 매핑
    53 라이브 서버 사본(md5) 기준 실행 + parse_draft_input 에 정규 상태 문구('지금은 혼자예요') 전달

v3 구조 (클로드·뮤즈 리뷰 6건 반영 — 2026-12-29)
  - 기존 01~36 유지(주문 장부 orders 하나 · 상태표 smartstore_state/events · input_parser 어댑터).
  - 신규 37~46:
    37 ① option_topic/option_status 우선 + 기존 상품 예시 5개(솔로·이별·월급 받는 직장인·이직 고민 중·직장 사람이 힘들어요)
    38 ② 고민 칸을 주제로 읽던 버그 제거(결혼해도 될까요·인연 언제) · 고민 비면 WORRY_MISSING+알림
    39 ⑤ 뮤즈 10개 글 그대로 — 3·7·10 시간모름/4 윤달 통과 · 1 밤11시쯤·8 자정쯤 멈춤+알림 · 5·10 고민 보존
    40 ③-1 주문별 예외 격리(그 주문만 needs_attention+알림, 뒤 주문 정상)
    41 ③-2 네이버 API 3분(180초) 이상 실패 알림
    42 ③-3 dispatch 3분(180초) 이상 미완료 알림
    43 ③-4 1일+ 다운타임 → 24h 이하 창 분할 폴링(누락 0)
    44 ③-4b 분할 폴링 중간 창 실패 → 그 창 끝 커서 저장 · 다음 폴링 이어 읽기
    45 ④ ss-baby-9900 / ss-baby-19800 제거
    46 ⑥ 발주확인(confirm) 선행 불필요 — dispatch 만 호출
"""
from __future__ import annotations

import json
import hashlib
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
        self.last_changed_force = None       # 고정 (status, payload) — 연속 실패 시험용
        self.last_changed_dynamic = None     # fn(params) -> (status,payload) | None — 창 분할 시험용

        self.query_script = deque()
        self.query_details = {}              # po_id -> {"order":…, "productOrder":…}

        self.dispatch_script = deque()
        self.dispatch_force = None           # 고정 (status, payload) — dispatch 3분 미완료 시험용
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
            if self.last_changed_force is not None:
                return self.last_changed_force
            if self.last_changed_dynamic is not None:
                r = self.last_changed_dynamic(dict(params or {}))
                if r is not None:
                    return r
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
            if self.dispatch_force is not None:
                return self.dispatch_force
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
                   quantity=1, order_id=None, gal_label=None, product_option=None):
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
        if product_option is not None:
            detail["productOrder"]["productOption"] = product_option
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
        self.assertEqual(f7["worries"], [])
        with self.assertRaises(ip.InputParseError) as ctx7:
            ss.validate_customer_input(f7, "topic_9900", "love")
        # v3: 이름은 선택(웹 초안과 같음) · 도시는 없으면 서울 · 성별이 없으면 GENDER_MISSING
        self.assertEqual(ctx7.exception.code, "GENDER_MISSING")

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

        # 대조군: 같은 프리미엄 '주제 선택형' 상품이라도 '주제' 옵션을 고르면 정상 진행
        po_ok = "2026122900000096"
        d_ok = self.make_order(po_id=po_ok, code="ss-19800", worries=W3["wealth"],
                               gal_label="", status="직장에서 월급 받아요",
                               product_option="주제: 재물·돈길")
        self.set_orders([d_ok])
        res2 = self.poller.poll_once()
        self.assertTrue(res2["ok"])
        self.assertEqual(res2["processed"][0]["outcome"], "success")
        st = self.state(po_ok)
        self.assertEqual(st["stage"], "dispatched")
        self.assertEqual(st["topic"], "wealth")
        self.assertEqual(self.order_of(po_ok)["amount"], 19800)

        # v3: 프리미엄은 메모에 갈래를 적어도 주제로 삼지 않는다(주제는 상품/옵션으로만)
        po_memo = "2026122900000099"
        d_memo = self.make_order(po_id=po_memo, code="ss-19800", worries=W3["wealth"],
                                 gal_label="재물", status="직장에서 월급 받아요")
        self.set_orders([d_memo])
        res3 = self.poller.poll_once()
        self.assertTrue(res3["ok"])
        self.assertEqual(res3["processed"][0]["outcome"], "blocked")
        self.assertEqual(res3["processed"][0]["reason"], "TOPIC_NOT_SELECTED")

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


# ---------------------------------------------------------------------------
# 9. v3 신규 — 클로드·뮤즈 리뷰 6건 (①~⑥)
# ---------------------------------------------------------------------------
MUSE_EXAMPLES = [
    # 뮤즈 `1587332206580211923` "손님이 적을 법한 글 10개" 그대로
    "1995.3.14 양력 밤 11시쯤 여자예요 솔로인데 인연 언제 와요? 😭 메일 test1@example.com",
    "1) 88년 11월 2일 2) 음력 3) 새벽 4시 반 4) 직장인 5) 이직해도 될까요 test2@example.com",
    "생년월일: 2001-07-09 / 양력 / 시간 몰라요 / 이별한 지 한 달 됐어요 / 재회 가능할까요? / test3@example.com",
    "1990년5월20일 음력윤달 오후2시 남자 월급받는직장인인데 돈 언제 모여요 test4@example.com",
    "고민: 결혼해도 될까요, 1993/12/01 양력 오전 9시 15분, 연애 중이에요 💍 test5@example.com",
    "1998.08.08 양력 20:30 여, 직장 사람이 너무 힘들어요ㅠㅠ 버틸까요 그만둘까요 test6@example.com",
    "97년 1월 30일 양녁(양력) 태어난 시간은 엄마가 모른대요 솔로예요 올해 연애운 궁금해요✨ test7@example.com",
    "이름은 안 적을게요 1985-04-17 음력 자정쯤 남자 사업 고민 중인데 확장해도 되나요 test8@example.com",
    "2003년 9월 9일 양력 오후 6시 40분 여자 이직 고민 중!!! 지금 회사 계속 다녀도 될까요?? test9@example.com",
    "1992.06.25 양력 시간모름 고민은 인연 언제 만나는지예요 메일은 test10@example.com 입니다🙏",
]


class ReviewV3AddedTests(BaseCase):
    def test_37_option_topic_status_priority_and_legacy_status_phrases(self):
        """① 주제·상황은 옵션 우선 + 기존 상품 예시 5개(솔로·이별·월급 받는 직장인·이직 고민 중·직장 사람이 힘들어요) 지원."""
        # (a) 기존 상품 글 예시 문구를 '지금 상황'으로 적어도 상태 별칭으로 읽는다
        cases = [
            ("2026122900000401", "ss-love-9900", "솔로", "지금은 혼자예요"),
            ("2026122900000402", "ss-love-9900", "이별", "헤어진 사람이 생각나요"),
            ("2026122900000403", "ss-wealth-9900", "월급 받는 직장인", "직장에서 월급 받아요"),
            ("2026122900000404", "ss-work-9900", "이직 고민 중", "이직을 생각하고 있어요"),
            ("2026122900000405", "ss-relation-9900", "직장 사람이 힘들어요", "직장·동료 사이가 고민이에요"),
        ]
        self.set_orders([
            self.make_order(po_id=po, code=code, status=phrase) for po, code, phrase, _ in cases
        ])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        for po, code, phrase, expected_label in cases:
            self.assertEqual(out[po]["outcome"], "success", (po, phrase, out[po]))
            self.assertEqual(self.state(po)["stage"], "dispatched")
            self.assertEqual(self.order_of(po)["status_label"], expected_label, phrase)

        # (a2) 라벨 없이 글 속에 섞인 상황 표현도 별칭(status_hits)으로 찾는다
        for text, topic, label in [
            ("솔로인데 인연 언제 와요?", "love", "지금은 혼자예요"),
            ("이별한 지 한 달 됐어요", "love", "헤어진 사람이 생각나요"),
            ("월급 받는 직장인인데 돈 언제 모여요", "wealth", "직장에서 월급 받아요"),
            ("이직 고민 중이에요", "work", "이직을 생각하고 있어요"),
            ("직장 사람이 힘들어요", "relation", "직장·동료 사이가 고민이에요"),
        ]:
            self.assertEqual(ip._scan_status_hits(text).get(topic), label, text)

        # (b) 옵션(option_status)이 메모의 자유 입력 '지금 상황'보다 우선한다
        po_b = "2026122900000406"
        self.set_orders([self.make_order(
            po_id=po_b, code="ss-love-9900", status="썸이 있어요",
            product_option="지금 상황: 연애 중이에요")])
        r2 = self.poller.poll_once()
        self.assertEqual(r2["processed"][0]["outcome"], "success")
        self.assertEqual(self.order_of(po_b)["status_label"], "연애 중이에요")

        # (c) 프리미엄(ss-19800)은 '주제' 옵션으로 주제를 고른다
        po_c = "2026122900000407"
        self.set_orders([self.make_order(
            po_id=po_c, code="ss-19800", worries=W3["work"], gal_label="",
            status="이직을 생각하고 있어요",
            product_option="주제: 일·이직 / 지금 상황: 이직을 생각하고 있어요")])
        r3 = self.poller.poll_once()
        self.assertEqual(r3["processed"][0]["outcome"], "success")
        self.assertEqual(self.state(po_c)["topic"], "work")

        # (d) 상품 코드 주제와 옵션 주제가 다르면 짐작하지 않고 멈춘다(TOPIC_MISMATCH + 알림)
        po_d = "2026122900000408"
        self.set_orders([self.make_order(
            po_id=po_d, code="ss-love-9900",
            product_option="주제: 재물·돈길")])
        r4 = self.poller.poll_once()
        self.assertEqual(r4["processed"][0]["outcome"], "blocked")
        self.assertEqual(r4["processed"][0]["reason"], "TOPIC_MISMATCH")
        self.assertEqual(self.state(po_d)["reason"], "TOPIC_MISMATCH")
        self.assertIn("TOPIC_MISMATCH", [a["reason"] for a in self.alerts])

        # (e) 이메일은 옵션('풀이를 받으실 이메일')에서도 읽고, 메모 이메일과 다르면 멈춘다
        po_e = "2026122900000409"
        self.set_orders([self.make_order(
            po_id=po_e, code="ss-love-9900", email=None,
            product_option="풀이를 받으실 이메일: opt.user@example.com / 지금 상황: 썸이 있어요")])
        r5 = self.poller.poll_once()
        self.assertEqual(r5["processed"][0]["outcome"], "success")
        self.assertEqual(self.order_of(po_e)["email_to"], "opt.user@example.com")

        po_f = "2026122900000410"
        self.set_orders([self.make_order(
            po_id=po_f, code="ss-love-9900", email="memo.user@example.com",
            product_option="풀이를 받으실 이메일: opt.user@example.com / 지금 상황: 썸이 있어요")])
        r6 = self.poller.poll_once()
        self.assertEqual(r6["processed"][0]["outcome"], "blocked")
        self.assertEqual(r6["processed"][0]["reason"], "EMAIL_MISMATCH")

    def test_38_worry_field_never_read_as_topic_and_missing_worry_fills(self):
        """② `고민` 칸을 주제로 읽던 버그 제거 — 고민은 글자 그대로, v4: 고민이 비면 대표 고민으로 채워 진행."""
        # (a) 연애 상품 + '고민: 결혼해도 될까요' → 고민이 그대로 남고 주제로 읽혀 사라지지 않는다
        po_a = "2026122900000421"
        memo_a = "\n".join([
            "1) 받으실 이메일: worry.a@example.com",
            "2) 이름(표지): 김하나",
            "3) 생년월일: 1994-05-12 양력",
            "4) 태어난 시각: 13:20",
            "5) 성별: 여",
            "6) 태어난 곳: 서울",
            "7) 고민: 결혼해도 될까요",
            "8) 지금 상황: 연애 중이에요",
        ])
        self.set_orders([self.make_order(po_id=po_a, code="ss-love-9900", memo=memo_a)])
        f_a = ip.parse_customer_input({"shippingMemo": memo_a})
        self.assertEqual(f_a["worries"], ["결혼해도 될까요"])
        self.assertIsNone(f_a["topic_in_memo"])          # 고민 글에서 주제를 뽑지 않는다
        r = self.poller.poll_once()
        self.assertEqual(r["processed"][0]["outcome"], "success")
        self.assertEqual(json.loads(self.order_of(po_a)["questions_json"]), ["결혼해도 될까요"])

        # (b) 연애 상품 + '고민: 인연 언제' → 인연을 주제로 읽어 멈추던 버그 제거
        po_b = "2026122900000422"
        memo_b = memo_a.replace("worry.a@example.com", "worry.b@example.com").replace(
            "7) 고민: 결혼해도 될까요", "7) 고민: 인연 언제")
        f_b = ip.parse_customer_input({"shippingMemo": memo_b})
        self.assertEqual(f_b["worries"], ["인연 언제"])
        self.assertIsNone(f_b["topic_in_memo"])
        self.set_orders([self.make_order(po_id=po_b, code="ss-love-9900", memo=memo_b)])
        r2 = self.poller.poll_once()
        self.assertEqual(r2["processed"][0]["outcome"], "success")
        self.assertEqual(json.loads(self.order_of(po_b)["questions_json"]), ["인연 언제"])

        # (c) 대조군: `갈래: 재물` 라벨은 주제 라벨이므로 불일치로 멈춘다(고민 글만 주제에서 뺰다)
        po_c = "2026122900000423"
        memo_c = memo_a.replace("7) 고민: 결혼해도 될까요", "7) 갈래: 재물 / 부업을 할까요")
        self.set_orders([self.make_order(po_id=po_c, code="ss-love-9900", memo=memo_c)])
        r3 = self.poller.poll_once()
        self.assertEqual(r3["processed"][0]["outcome"], "blocked")
        self.assertEqual(r3["processed"][0]["reason"], "TOPIC_MISMATCH")

        # (d) v4 — 고민이 비어도 멈추지 않는다: 그 주제의 대표 기본 고민으로 채워 진행(확인 문구 사용 안 함)
        po_d = "2026122900000424"
        memo_d = "\n".join([
            "1) 받으실 이메일: worry.d@example.com",
            "2) 생년월일: 1994-05-12 양력",
            "3) 태어난 시각: 13:20",
            "4) 성별: 여",
            "5) 태어난 곳: 서울",
            "6) 고민: 없음",
            "7) 지금 상황: 썸이 있어요",
        ])
        self.set_orders([self.make_order(po_id=po_d, code="ss-love-9900", memo=memo_d)])
        alerts_before = len(self.alerts)
        r4 = self.poller.poll_once()
        self.assertEqual(r4["processed"][0]["outcome"], "success")
        self.assertEqual(self.state(po_d)["stage"], "dispatched")
        qs_d = json.loads(self.order_of(po_d)["questions_json"])
        self.assertEqual(len(qs_d), 1)
        self.assertIn(qs_d[0], ss.latpeed.SUGGESTED["love"])
        self.assertEqual(len(self.alerts), alerts_before)        # WORRY_MISSING 알림·확인 문구 없음
        self.assertNotIn("WORRY_MISSING", [a["reason"] for a in self.alerts])

    def test_39_muse_ten_example_inputs(self):
        """⑤ 뮤즈가 올린 '손님이 적을 법한 글 10개' 그대로 — 통과 4건(3·7·10 시간모름, 4 윤달) · 멈춤+알림 2건(1 밤11시쯤, 8 자정쯤)."""
        # (i) 파서 단위 — 시간모름 3·7·10은 unknownTime=True, 윤달 4는 leap=True, 1·8은 경계로 멈춤
        f3 = ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[2]})
        self.assertTrue(f3["unknownTime"])
        self.assertIsNone(f3["time"])
        self.assertEqual(f3["worries"], ["재회 가능할까요?"])
        f4 = ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[3]})
        self.assertEqual((f4["birth"]["calendar"], f4["birth"]["leap"], f4["birth"]["y"],
                         f4["birth"]["m"], f4["birth"]["d"]), ("lunar", True, 1990, 5, 20))
        self.assertEqual(f4["time"], "14:00")
        self.assertEqual(f4["worries"], ["돈 언제 모여요"])
        f7 = ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[6]})
        self.assertTrue(f7["unknownTime"])
        self.assertEqual(f7["worries"], ["올해 연애운 궁금해요"])
        f10 = ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[9]})
        self.assertTrue(f10["unknownTime"])
        self.assertEqual(f10["worries"], ["인연 언제 만나는지예요"])
        f5 = ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[4]})
        self.assertEqual(f5["worries"], ["결혼해도 될까요"])
        self.assertIsNone(f5["topic_in_memo"])          # 5번: 고민이 주제로 읽혀 비지 않는다
        with self.assertRaises(ip.InputParseError) as c1:
            ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[0]})
        self.assertEqual(c1.exception.code, "TIME_APPROX_AT_BOUNDARY")  # 1번: 밤 11시쯤
        with self.assertRaises(ip.InputParseError) as c8:
            ip.parse_customer_input({"shippingMemo": MUSE_EXAMPLES[7]})
        self.assertEqual(c8.exception.code, "TIME_BOUNDARY_AMBIGUOUS")  # 8번: 자정쯤

        # (ii) 주문 전 구간 — 스토어 옵션(상황·성별)을 함께 넣어 시험
        #      (스토어가 선택 옵션으로 받으면 손님 글이 자유 형식이어도 책이 나간다)
        plan = [
            # (번호, 코드, productOption, 기대)
            (1, "ss-love-9900", "지금 상황: 지금은 혼자예요 / 성별: 여", "blocked:TIME_APPROX_AT_BOUNDARY"),
            (2, "ss-work-9900", "지금 상황: 이직을 생각하고 있어요 / 성별: 여", "success"),
            (3, "ss-love-9900", "지금 상황: 헤어진 사람이 생각나요 / 성별: 여", "success:unknownTime"),
            (4, "ss-wealth-9900", "지금 상황: 직장에서 월급 받아요", "success:leap"),
            (5, "ss-love-9900", "지금 상황: 연애 중이에요 / 성별: 여", "success:결혼해도 될까요"),
            (6, "ss-relation-9900", "지금 상황: 직장·동료 사이가 고민이에요", "success"),
            (7, "ss-love-9900", "지금 상황: 지금은 혼자예요 / 성별: 여", "success:unknownTime"),
            (8, "ss-wealth-9900", "지금 상황: 사업·가게를 해요", "blocked:TIME_BOUNDARY_AMBIGUOUS"),
            (9, "ss-work-9900", "지금 상황: 이직을 생각하고 있어요", "success"),
            (10, "ss-love-9900", "지금 상황: 지금은 혼자예요 / 성별: 여", "success:인연 언제 만나는지예요"),
        ]
        details = []
        ids = {}
        for num, code, opt, _exp in plan:
            po_id = f"20261229000005{num:02d}"
            ids[num] = po_id
            details.append(self.make_order(
                po_id=po_id, code=code, memo=MUSE_EXAMPLES[num - 1], product_option=opt))
        self.set_orders(details)
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}

        for num, code, opt, exp in plan:
            po_id = ids[num]
            if exp.startswith("blocked:"):
                reason = exp.split(":", 1)[1]
                self.assertEqual(out[po_id]["outcome"], "blocked", (num, out[po_id]))
                self.assertEqual(out[po_id]["reason"], reason, num)
                self.assertEqual(self.state(po_id)["stage"], "needs_attention")
            else:
                self.assertEqual(out[po_id]["outcome"], "success", (num, out[po_id]))
                self.assertEqual(self.state(po_id)["stage"], "dispatched", num)

        # 1번·8번은 즉시 알림 2건(그 두 건만)
        self.assertEqual(sorted(a["reason"] for a in self.alerts if not a.get("system")),
                         ["TIME_APPROX_AT_BOUNDARY", "TIME_BOUNDARY_AMBIGUOUS"])
        # 멈춘 1·8은 주문 행 자체가 없다(지어내지 않는다)
        self.assertIsNone(self.order_of(ids[1]))
        self.assertIsNone(self.order_of(ids[8]))

        # 3·7·10은 시각 모름, 4는 윤달로 책이 나갔다
        for num in (3, 7, 10):
            b = json.loads(self.order_of(ids[num])["birth_json"])
            self.assertTrue(b["unknownTime"], num)
            self.assertIsNone(b["time"], num)
        b4 = json.loads(self.order_of(ids[4])["birth_json"])
        self.assertEqual(b4["calendar"], "lunar")
        self.assertTrue(b4["leap"])
        self.assertEqual((b4["y"], b4["m"], b4["d"]), (1990, 5, 20))
        # 5번 고민 = 결혼해도 될까요 · 10번 고민 = 인연 언제 만나는지예요
        self.assertEqual(json.loads(self.order_of(ids[5])["questions_json"])[0], "결혼해도 될까요")
        self.assertEqual(json.loads(self.order_of(ids[10])["questions_json"])[0],
                         "인연 언제 만나는지예요")
        # 시간 모름도 시각을 지어내지 않았다
        self.assertIsNone(json.loads(self.order_of(ids[3])["birth_json"])["time"])

    def test_40_per_order_exception_isolation(self):
        """③-1 주문 1건 예상 못 한 예외 → 그 주문만 needs_attention+알림, 뒤 주문은 계속 정상 처리."""
        po_bad = "2026122900000601"
        po_ok1 = "2026122900000602"
        po_ok2 = "2026122900000603"
        details = [
            self.make_order(po_id=po_bad, code="ss-love-9900", memo="BOOM-MARKER 아무 내용"),
            self.make_order(po_id=po_ok1, code="ss-love-9900"),
            self.make_order(po_id=po_ok2, code="ss-work-9900"),
        ]
        self.set_orders(details)
        orig = ss.input_parser.parse_customer_input

        def _explode(po):
            if "BOOM-MARKER" in (po.get("shippingMemo") or ""):
                raise RuntimeError("unexpected boom in one order")
            return orig(po)

        ss.input_parser.parse_customer_input = _explode
        try:
            res = self.poller.poll_once()
        finally:
            ss.input_parser.parse_customer_input = orig
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        self.assertEqual(out[po_bad]["outcome"], "blocked")
        self.assertEqual(out[po_bad]["reason"], "UNEXPECTED_ERROR")
        self.assertEqual(self.state(po_bad)["stage"], "needs_attention")
        # 예외가 난 주문 빼고 뒤 주문 2건은 정상 발송처리됨
        self.assertEqual(out[po_ok1]["outcome"], "success")
        self.assertEqual(out[po_ok2]["outcome"], "success")
        self.assertEqual(self.state(po_ok1)["stage"], "dispatched")
        self.assertEqual(self.state(po_ok2)["stage"], "dispatched")
        self.assertEqual(len(self.all_orders()), 2)
        self.assertEqual(len(self.transport.dispatch_requests), 2)
        # 알림은 그 주문 1건에만 — 보안(주문번호 원문 0)
        self.assertEqual([a["reason"] for a in self.alerts], ["UNEXPECTED_ERROR"])
        self.assertNotIn(po_bad, json.dumps(self.alerts, ensure_ascii=False))

    def test_41_api_down_three_minutes_alert(self):
        """③-2 네이버 API 연결 3분(180초) 이상 실패 → 운영자 알림(1회, 회복 후 다시 3분이면 또)."""
        self.transport.last_changed_force = (500, {"code": "GW.INTERNAL"})
        self.now = NOW0
        r1 = self.poller.poll_once()
        self.assertFalse(r1["ok"])
        self.assertEqual(self.alerts, [])
        self.poller.poll_once()  # 같은 시각 재시도 — 아직 3분 전
        self.assertEqual(self.alerts, [])

        self.now = NOW0 + timedelta(seconds=120)
        self.poller.poll_once()
        self.assertEqual(self.alerts, [])

        self.now = NOW0 + timedelta(seconds=180)
        self.poller.poll_once()
        self.assertEqual(len(self.alerts), 1)
        self.assertEqual(self.alerts[0]["reason"], "NAVER_API_UNAVAILABLE_3MIN")
        self.assertTrue(self.alerts[0].get("system"))
        self.assertIsNone(self.alerts[0]["product_order_id_masked"])

        # 계속 실패해도 3분 알림은 한 번만(도배 금지)
        self.now = NOW0 + timedelta(seconds=240)
        self.poller.poll_once()
        self.assertEqual(len(self.alerts), 1)

        # 회복 → 다음 실패는 다시 3분부터 새로 센다
        self.transport.last_changed_force = None
        r2 = self.poller.poll_once()
        self.assertTrue(r2["ok"])
        self.assertTrue(any(e["event"] == "api_recovered" for e in self.events()))
        self.transport.last_changed_force = (500, {"code": "GW.INTERNAL"})
        self.now = NOW0 + timedelta(seconds=400)
        self.poller.poll_once()
        self.assertEqual(len(self.alerts), 1)
        self.now = NOW0 + timedelta(seconds=580)
        self.poller.poll_once()
        self.assertEqual(len(self.alerts), 2)

    def test_42_dispatch_pending_three_minutes_alert(self):
        """③-3 메일 성공 뒤 dispatch 3분(180초) 이상 미완료 → 운영자 알림(주문당 1회)."""
        po_id = "2026122900000701"
        self.set_orders([self.make_order(po_id=po_id, code="ss-love-9900")])
        self.transport.dispatch_force = (500, {"code": "GW.INTERNAL"})
        r1 = self.poller.poll_once()
        self.assertEqual(r1["processed"][0]["outcome"], "retry_later")
        self.assertEqual(self.state(po_id)["stage"], "mailed")
        self.assertEqual(self.alerts, [])

        self.now = NOW0 + timedelta(seconds=120)
        self.poller.poll_once()
        self.assertEqual(self.alerts, [])

        self.now = NOW0 + timedelta(seconds=181)
        self.poller.poll_once()
        self.assertEqual(self.state(po_id)["stage"], "mailed")
        self.assertEqual(len(self.alerts), 1)
        self.assertEqual(self.alerts[0]["reason"], "DISPATCH_PENDING_3MIN")
        self.assertTrue(self.alerts[0].get("system"))
        self.assertNotIn(po_id, json.dumps(self.alerts, ensure_ascii=False))

        # 재알림 0 — 같은 주문은 한 번만
        self.now = NOW0 + timedelta(seconds=250)
        self.poller.poll_once()
        self.assertEqual(len(self.alerts), 1)

        # dispatch 가 끝나면 dispatched 로 종결(메일 재발송 0)
        self.transport.dispatch_force = None
        self.now = NOW0 + timedelta(seconds=300)
        r2 = self.poller.poll_once()
        self.assertEqual(r2["processed"][0]["outcome"], "success")
        self.assertEqual(self.state(po_id)["stage"], "dispatched")
        self.assertEqual(self.poller.counters["mail_calls"], 1)

    def test_43_downtime_multi_day_split_windows_reads_everything(self):
        """③-4 폴러가 1일 이상 꺼졌다 켜지면 24시간 이하 창으로 나누어 커서부터 현재까지 누락 없이 읽는다."""
        days = [
            ("2026122900000801", "2026-12-26"),
            ("2026122900000802", "2026-12-27"),
            ("2026122900000803", "2026-12-28"),
        ]
        details = []
        events_by_day = {}
        for po_id, day in days:
            d = self.make_order(po_id=po_id, code="ss-love-9900")
            details.append(d)
            self.transport.query_details[po_id] = d
            events_by_day[day] = [self.make_event(po_id)]
        self.poller.store.set_cursor(datetime(2026, 12, 26, 9, 0, 0, tzinfo=KST))
        self.now = NOW0   # 12-29 09:00 KST → 3일(72h) 공백

        def _dyn(params):
            frm = params["lastChangedFrom"]
            for day, evs in events_by_day.items():
                if frm.startswith(day):
                    return 200, {"data": {"lastChangeStatuses": evs, "more": None}}
            return 200, {"data": {"lastChangeStatuses": [], "more": None}}

        self.transport.last_changed_dynamic = _dyn
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["windows"], 4)          # 72h → 24h 이하 창 4개
        self.assertEqual(res["windows_done"], 4)
        self.assertEqual(res["new"], 3)
        for po_id, _day in days:
            self.assertEqual(self.state(po_id)["stage"], "dispatched", po_id)
        self.assertEqual(ss.iso3_kst(self.poller.store.get_cursor()), ss.iso3_kst(NOW0))

        # 창은 모두 24시간 이하 · 앞뒤로 간극(빠진 구간) 없음 — 2분 겹침만 허용
        lc = [c for c in self.transport.calls if c["path"].endswith("/last-changed-statuses")]
        self.assertEqual(len(lc), 4)
        spans = []
        for c in lc:
            frm = datetime.fromisoformat(c["params"]["lastChangedFrom"])
            to = datetime.fromisoformat(c["params"]["lastChangedTo"])
            spans.append((frm, to))
            self.assertLessEqual((to - frm).total_seconds(), 24 * 3600)
        for (f1, t1), (f2, t2) in zip(spans, spans[1:]):
            self.assertLessEqual(f2, t1)                          # 간극 없음(다음 시작 ≤ 이전 끝)
            self.assertLessEqual((t1 - f2).total_seconds(), 120)  # 겹침은 2분 이내
            self.assertGreater(t2, t1)

    def test_44_downtime_partial_failure_resumes_without_loss(self):
        """③-4b 분할 폴링 중간 창이 실패하면 그 창 끝 커서만 저장 → 다음 폴링이 이어 읽어 누락 0."""
        po1, po2 = "2026122900000811", "2026122900000812"
        d1 = self.make_order(po_id=po1, code="ss-love-9900")
        d2 = self.make_order(po_id=po2, code="ss-work-9900")
        self.transport.query_details[po1] = d1
        self.transport.query_details[po2] = d2
        e1, e2 = self.make_event(po1), self.make_event(po2)
        self.poller.store.set_cursor(datetime(2026, 12, 26, 9, 0, 0, tzinfo=KST))  # 3일 공백
        self.now = NOW0
        state = {"fail_day2": True}

        def _dyn(params):
            frm = params["lastChangedFrom"]
            if frm.startswith("2026-12-26"):
                return 200, {"data": {"lastChangeStatuses": [e1], "more": None}}
            if frm.startswith("2026-12-27"):
                if state["fail_day2"]:
                    return 500, {"code": "GW.INTERNAL"}
                return 200, {"data": {"lastChangeStatuses": [e2], "more": None}}
            return 200, {"data": {"lastChangeStatuses": [], "more": None}}

        self.transport.last_changed_dynamic = _dyn
        r1 = self.poller.poll_once()
        self.assertFalse(r1["ok"])
        self.assertEqual(r1["stage"], "last_changed_statuses")
        self.assertTrue(r1["cursor_advanced"])        # 첫 24h 창은 성공해 커서가 그 끝까지 전진
        cur1 = self.poller.store.get_cursor()
        self.assertEqual(ss.iso3_kst(cur1), "2026-12-27T08:57:59.000+09:00")

        state["fail_day2"] = False
        r2 = self.poller.poll_once()
        self.assertTrue(r2["ok"])
        self.assertEqual(self.state(po1)["stage"], "dispatched")
        self.assertEqual(self.state(po2)["stage"], "dispatched")
        self.assertEqual(ss.iso3_kst(self.poller.store.get_cursor()), ss.iso3_kst(NOW0))
        self.assertEqual(len(self.all_orders()), 2)

    def test_45_baby_product_codes_removed(self):
        """④ ss-baby-9900 / ss-baby-19800 제거 — 스토어 미판매 확정."""
        self.assertNotIn("ss-baby-9900", ss.SELLER_CODES)
        self.assertNotIn("ss-baby-19800", ss.SELLER_CODES)
        self.assertNotIn("baby", {t for _pid, t in ss.SELLER_CODES.values() if t})

        po1, po2 = "2026122900000901", "2026122900000902"
        d1 = self.make_order(po_id=po1, code="ss-baby-9900", status="지금 임신 중이에요",
                             worries=("아이 기운이 가장 강한 때는 언제인가요?",))
        d2 = self.make_order(po_id=po2, code="ss-baby-19800", status="지금 임신 중이에요",
                             worries=W3["love"])
        self.set_orders([d1, d2])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        out = {p["product_order_id"]: p for p in res["processed"]}
        for po in (po1, po2):
            self.assertEqual(out[po]["outcome"], "blocked")
            self.assertEqual(out[po]["reason"], "UNKNOWN_PRODUCT_CODE")
            self.assertEqual(self.state(po)["stage"], "needs_attention")
        self.assertEqual(self.all_orders(), [])
        self.assertEqual(len(self.alerts), 2)

    def test_46_dispatch_only_no_confirm_call(self):
        """⑥ 공식 문서 확인 반영: 발주확인(confirm)은 필수 선행이 아니다 — dispatch 만 호출한다."""
        po_id = "2026122900000911"
        self.set_orders([self.make_order(po_id=po_id, code="ss-wealth-9900")])
        res = self.poller.poll_once()
        self.assertEqual(res["processed"][0]["outcome"], "success")
        paths = [c["path"] for c in self.transport.calls]
        self.assertFalse(any(p.endswith("/confirm") for p in paths))
        self.assertTrue(any(p.endswith("/product-orders/dispatch") for p in paths))
        self.assertFalse(hasattr(ss, "PATH_CONFIRM"))


# ---------------------------------------------------------------------------
# 10. v4 신규 — 라이브 서버 기준 사본·리뷰 8건(클로드·뮤즈 v3 검수)
# ---------------------------------------------------------------------------
CLAUDE_FOUR_HEAD = ("고민1: 언제 돈이 모일까요 고민2: 이직해도 될까요 고민3: 결혼은 언제쯤일까요")
MUSE_FIVE = [
    "고민1: 언제 돈이 모일까요 고민2: 이직해도 될까요 고민3: 결혼은 언제쯤일까요",
    "1993/12/01 양력 오후 2시 30분 부산",
    "고민: 돈 언제 모여요?, 이직해도 될까요?, 결혼해도 될까요?",
    # 4·5번은 아래 시험에서 조립한다(이메일 2개 서로 다름 · '솔로')
]


class ReviewV4AddedTests(BaseCase):
    def test_47_muse_five_required_inputs_verbatim(self):
        """v4 ⑧ 뮤즈 5개 필수 테스트 원문 그대로 — 1·2·3·5 통과, 4는 멈춤+알림(문구 포함)."""
        # (1) 번호 라벨 고민 1/2/3 — 고민 3개 그대로, '태어난 도시' 답 금지
        memo1 = "\n".join([
            "받으실 이메일: muse1.user@example.com",
            "생년월일: 1990-03-15 양력",
            "태어난 시각: 오후 2시 30분",
            "성별: 남",
            "태어난 도시: 부산",
            MUSE_FIVE[0],
            "지금 상황: 직장에서 월급 받아요",
        ])
        f1 = ip.parse_customer_input({"shippingMemo": memo1})
        self.assertEqual(f1["worries"], ["언제 돈이 모일까요", "이직해도 될까요", "결혼은 언제쯤일까요"])
        self.assertEqual(f1["city"], "부산")
        self.assertFalse(any("태어난 도시" in w for w in f1["worries"]))
        po1 = "2026122900000701"
        self.set_orders([self.make_order(po_id=po1, code="ss-19800", memo=memo1,
                                         product_option="주제: 재물·돈길")])
        r1 = self.poller.poll_once()
        self.assertEqual(r1["processed"][0]["outcome"], "success", r1["processed"][0])
        self.assertEqual(self.state(po1)["topic"], "wealth")
        q1 = json.loads(self.order_of(po1)["questions_json"])
        self.assertEqual(q1, ["언제 돈이 모일까요", "이직해도 될까요", "결혼은 언제쯤일까요"])
        self.assertNotIn("태어난 도시", json.dumps(q1, ensure_ascii=False))
        b1 = json.loads(self.order_of(po1)["birth_json"])
        self.assertEqual(b1["city"], "부산")
        self.assertEqual(b1["time"], "14:30")

        # (2) 시각과 도시가 같은 줄 — 부산으로 계산(서울 아님)
        memo2 = "\n".join([
            MUSE_FIVE[1],
            "받으실 이메일: muse2.user@example.com",
            "성별: 여",
            "지금 상황: 썸이 있어요",
            "고민: 결혼해도 될까요",
        ])
        f2 = ip.parse_customer_input({"shippingMemo": memo2})
        self.assertEqual(f2["city"], "부산")
        self.assertEqual(f2["time"], "14:30")
        po2 = "2026122900000702"
        self.set_orders([self.make_order(po_id=po2, code="ss-love-9900", memo=memo2)])
        r2 = self.poller.poll_once()
        self.assertEqual(r2["processed"][0]["outcome"], "success", r2["processed"][0])
        b2 = json.loads(self.order_of(po2)["birth_json"])
        self.assertEqual(b2["city"], "부산")
        self.assertNotEqual(b2["city"], "서울")

        # (3) 쉼표 한 줄 고민 → 고민 3개로 분리
        memo3 = "\n".join([
            "받으실 이메일: muse3.user@example.com",
            "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20",
            "성별: 여",
            "태어난 곳: 서울",
            MUSE_FIVE[2],
            "지금 상황: 직장에서 월급 받아요",
        ])
        f3 = ip.parse_customer_input({"shippingMemo": memo3})
        self.assertEqual(f3["worries"], ["돈 언제 모여요?", "이직해도 될까요?", "결혼해도 될까요?"])
        po3 = "2026122900000703"
        self.set_orders([self.make_order(po_id=po3, code="ss-19800", memo=memo3,
                                         product_option="주제: 재물·돈길")])
        r3 = self.poller.poll_once()
        self.assertEqual(r3["processed"][0]["outcome"], "success", r3["processed"][0])
        q3 = json.loads(self.order_of(po3)["questions_json"])
        self.assertEqual(q3, ["돈 언제 모여요?", "이직해도 될까요?", "결혼해도 될까요?"])

        # (4) 서로 다른 이메일 두 개 → 멈춤 + 알림(1:1 손님 문구 포함)
        memo4 = "\n".join([
            "받으실 이메일: first.mail@example.com",
            "메일: second.mail@example.com",
            "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20",
            "성별: 여",
            "태어난 곳: 서울",
            "지금 상황: 썸이 있어요",
            "고민: 결혼해도 될까요",
        ])
        po4 = "2026122900000704"
        self.set_orders([self.make_order(po_id=po4, code="ss-love-9900", memo=memo4)])
        r4 = self.poller.poll_once()
        self.assertEqual(r4["processed"][0]["outcome"], "blocked")
        self.assertEqual(r4["processed"][0]["reason"], "EMAIL_MISMATCH")
        self.assertEqual(self.state(po4)["stage"], "needs_attention")
        self.assertIsNone(self.order_of(po4))
        a4 = [a for a in self.alerts if a["reason"] == "EMAIL_MISMATCH"][-1]
        self.assertEqual(
            a4["customer_reply_template"],
            "안녕하세요, 팔자결이에요. 주문 고맙습니다. 받으실 이메일이 비어 있거나 주소가 조금 달라 보여요. "
            "이메일 주소를 한 번만 다시 적어 주세요. 알려 주시면 10분 안에 만들어 보내 드릴게요.")
        self.assertIn("1:1", a4["customer_reply_privacy_note"])

        # (5) 「솔로」 입력 → 라이브 사본 기준 통과(정규 문구 '지금은 혼자예요'로 매핑해 넘김)
        po5 = "2026122900000705"
        self.set_orders([self.make_order(po_id=po5, code="ss-love-9900", status="솔로")])
        r5 = self.poller.poll_once()
        self.assertEqual(r5["processed"][0]["outcome"], "success", r5["processed"][0])
        self.assertEqual(self.order_of(po5)["status_label"], "지금은 혼자예요")

    def test_48_premium_numbered_labels_and_meta_label_lines_excluded(self):
        """v4 ② `고민1:/고민2:/고민3:` 정확히 3개 분리 + `태어난 도시:`·`성별:`·`이름:`·`이메일:` 줄은 고민 후보 제외."""
        memo = "\n".join([
            "이메일: labels.user@example.com",
            "이름: 홍길동",
            "생년월일: 1988-09-05 양력",
            "태어난 시각: 오전 7시 10분",
            "성별: 남",
            "태어난 도시: 대전",
            CLAUDE_FOUR_HEAD.replace("고민1: ", "고민1: "),
            "지금 상황: 이직을 생각하고 있어요",
        ])
        f = ip.parse_customer_input({"shippingMemo": memo})
        self.assertEqual(f["worries"], ["언제 돈이 모일까요", "이직해도 될까요", "결혼은 언제쯤일까요"])
        self.assertEqual(len(f["worries"]), 3)
        self.assertEqual(f["name"], "홍길동")
        self.assertEqual(f["gender"], "male")
        self.assertEqual(f["city"], "대전")
        for meta in ("태어난 도시", "성별", "이름", "이메일", "대전"):
            self.assertFalse(any(meta in w for w in f["worries"]), meta)

        # 메타 라벨 줄만 있고 고민 라벨이 없는 메모 — 메타 줄이 고민 후보로 새지 않는다
        memo2 = "\n".join([
            "이메일: meta.only@example.com",
            "이름(표지): 김하나",
            "생년월일: 1991-02-03 양력",
            "태어난 시각: 09:40",
            "성별: 여",
            "태어난 도시: 부산광역시",
            "지금 상황: 썸이 있어요",
        ])
        f2 = ip.parse_customer_input({"shippingMemo": memo2})
        self.assertEqual(f2["worries"], [])
        self.assertEqual(f2["city"], "부산")

        # 한 줄에 이어 적은 `고민1: … 고민2: … 고민3: …`도 정확히 3개
        memo3 = "\n".join([
            "이메일: inline.user@example.com",
            "생년월일: 1990-01-01 양력",
            "태어난 시각: 오후 3시",
            "성별: 남",
            "태어난 곳: 서울",
            "지금 상황: 직장에서 월급 받아요",
            CLAUDE_FOUR_HEAD,
        ])
        f3 = ip.parse_customer_input({"shippingMemo": memo3})
        self.assertEqual(f3["worries"], ["언제 돈이 모일까요", "이직해도 될까요", "결혼은 언제쯤일까요"])

    def test_49_one_line_comma_worries_split_and_default_fill_without_stop(self):
        """v4 ③ 쉼표 한 줄 고민 분리 + 모자라거나 비어도 멈추지 않고 대표 기본 고민으로 채워 진행(확인 문구 없음)."""
        # (a) 물음표 여러 개 쉼표 구분 → 분리
        f = ip.parse_customer_input({"shippingMemo": "\n".join([
            "받으실 이메일: comma.user@example.com", "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20", "성별: 여", "태어난 곳: 서울",
            "지금 상황: 연애 중이에요",
            "고민: 돈 언제 모여요?, 이직해도 될까요?, 결혼해도 될까요?"])})
        self.assertEqual(f["worries"], ["돈 언제 모여요?", "이직해도 될까요?", "결혼해도 될까요?"])

        # (b) 물음표 없이 쉼표로 이은 질문 꼴 3개도 분리
        f2 = ip.parse_customer_input({"shippingMemo": "\n".join([
            "받으실 이메일: comma2.user@example.com", "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20", "성별: 여", "태어난 곳: 서울",
            "지금 상황: 연애 중이에요",
            "고민: 돈 언제 모여요, 이직해도 될까요, 결혼해도 될까요"])})
        self.assertEqual(f2["worries"], ["돈 언제 모여요", "이직해도 될까요", "결혼해도 될까요"])

        # (c) 프리미엄(3문항)에 고민 1개 → 모자란 2개를 그 주제 대표 기본 고민으로 채워 멈추지 않고 진행
        memo_c = "\n".join([
            "받으실 이메일: fill.user@example.com", "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20", "성별: 남", "태어난 곳: 서울",
            "지금 상황: 이직을 생각하고 있어요",
            "고민: 올해 이직운이 궁금해요",
        ])
        po_c = "2026122900000721"
        self.set_orders([self.make_order(po_id=po_c, code="ss-19800", memo=memo_c,
                                         product_option="주제: 일·이직")])
        rc = self.poller.poll_once()
        self.assertEqual(rc["processed"][0]["outcome"], "success", rc["processed"][0])
        qc = json.loads(self.order_of(po_c)["questions_json"])
        self.assertEqual(len(qc), 3)
        self.assertEqual(qc[0], "올해 이직운이 궁금해요")
        self.assertEqual(len(set(qc)), 3)
        for extra in qc[1:]:
            self.assertIn(extra, ss.latpeed.SUGGESTED["work"])
        self.assertEqual(self.alerts, [])

        # (d) 고민 칸이 아예 비어도(고민 라인 없음) 멈추지 않고 대표 고민 3개로 진행
        memo_d = "\n".join([
            "받으실 이메일: empty.user@example.com", "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20", "성별: 여", "태어난 곳: 서울",
            "지금 상황: 연애 중이에요",
        ])
        f4 = ip.parse_customer_input({"shippingMemo": memo_d})
        self.assertEqual(f4["worries"], [])
        po_d = "2026122900000722"
        self.set_orders([self.make_order(po_id=po_d, code="ss-19800", memo=memo_d,
                                         product_option="주제: 연애·결혼")])
        rd = self.poller.poll_once()
        self.assertEqual(rd["processed"][0]["outcome"], "success", rd["processed"][0])
        qd = json.loads(self.order_of(po_d)["questions_json"])
        self.assertEqual(len(qd), 3)
        self.assertEqual(len(set(qd)), 3)
        self.assertEqual(qd[0], ss.latpeed.SUGGESTED["love"][0])
        for q in qd:
            self.assertIn(q, ss.latpeed.SUGGESTED["love"])
        self.assertNotIn("WORRY_MISSING", [a["reason"] for a in self.alerts])
        self.assertEqual(self.alerts, [])

        # (e) 9,900원도 고민이 비면 대표 고민 1개로 진행
        po_e = "2026122900000723"
        self.set_orders([self.make_order(po_id=po_e, code="ss-love-9900", memo=memo_d.replace(
            "empty.user@example.com", "empty2.user@example.com"))])
        re_ = self.poller.poll_once()
        self.assertEqual(re_["processed"][0]["outcome"], "success", re_["processed"][0])
        qe = json.loads(self.order_of(po_e)["questions_json"])
        self.assertEqual(qe, [ss.latpeed.SUGGESTED["love"][0]])

    def test_50_city_on_same_line_as_time_and_seoul_default(self):
        """v4 ④ `1993/12/01 양력 오후 2시 30분 부산` 처럼 시각과 같은 줄에 있는 도시 추출 · 없으면 서울."""
        f = ip.parse_customer_input({"shippingMemo": "\n".join([
            "1993/12/01 양력 오후 2시 30분 부산",
            "받으실 이메일: city1.user@example.com",
            "성별: 여", "지금 상황: 썸이 있어요", "고민: 결혼해도 될까요"])})
        self.assertEqual(f["city"], "부산")
        self.assertEqual(f["time"], "14:30")

        # 라벨이 붙은 시각 줄에 이어 적은 도시
        f2 = ip.parse_customer_input({"shippingMemo": "\n".join([
            "받으실 이메일: city2.user@example.com",
            "생년월일: 1993-12-01 양력", "태어난 시각: 오후 2시 30분 대구",
            "성별: 남", "지금 상황: 썸이 있어요", "고민: 결혼해도 될까요"])})
        self.assertEqual(f2["city"], "대구")
        self.assertEqual(f2["time"], "14:30")

        # 도시가 아예 없으면 서울 기본(주문 계산에도 서울)
        memo3 = "\n".join([
            "받으실 이메일: city3.user@example.com",
            "생년월일: 1993-12-01 양력", "태어난 시각: 오후 2시 30분",
            "성별: 남", "지금 상황: 썸이 있어요", "고민: 결혼해도 될까요"])
        f3 = ip.parse_customer_input({"shippingMemo": memo3})
        self.assertIsNone(f3["city"])
        po3 = "2026122900000731"
        self.set_orders([self.make_order(po_id=po3, code="ss-love-9900", memo=memo3)])
        r3 = self.poller.poll_once()
        self.assertEqual(r3["processed"][0]["outcome"], "success", r3["processed"][0])
        self.assertEqual(json.loads(self.order_of(po3)["birth_json"])["city"], "서울")

    def test_51_two_different_emails_always_stop_with_alert(self):
        """v4 ⑤ 서로 다른 이메일 2개면 어디에 있든 무조건 EMAIL_MISMATCH + 알림(짐작 금지)."""
        # (a) 메모 안에 메일 두 개
        memo_a = "\n".join([
            "받으실 이메일: first.one@example.com", "메일: second.one@example.com",
            "생년월일: 1994-05-12 양력", "태어난 시각: 13:20", "성별: 여",
            "태어난 곳: 서울", "지금 상황: 썸이 있어요", "고민: 결혼해도 될까요"])
        with self.assertRaises(ip.InputParseError) as c1:
            ip.parse_customer_input({"shippingMemo": memo_a})
        self.assertEqual(c1.exception.code, "EMAIL_MISMATCH")

        # (b) 옵션 이메일 ≠ 메모 이메일
        with self.assertRaises(ip.InputParseError) as c2:
            ip.parse_customer_input({
                "shippingMemo": memo_a.replace("second.one@example.com", "first.one@example.com"),
                "productOption": "풀이를 받으실 이메일: other.mail@example.com"})
        self.assertEqual(c2.exception.code, "EMAIL_MISMATCH")

        # (c) 같은 이메일을 두 번 적은 것은 멈추지 않는다
        f3 = ip.parse_customer_input({"shippingMemo": memo_a.replace(
            "second.one@example.com", "first.one@example.com")})
        self.assertEqual(f3["email"], "first.one@example.com")

        # (d) 주문 전 구간 — 멈춤 + 알림에 손님 안내 문구 첨부, 주문 행 없음
        po = "2026122900000741"
        self.set_orders([self.make_order(po_id=po, code="ss-love-9900", memo=memo_a)])
        r = self.poller.poll_once()
        self.assertEqual(r["processed"][0]["outcome"], "blocked")
        self.assertEqual(r["processed"][0]["reason"], "EMAIL_MISMATCH")
        self.assertEqual(self.state(po)["stage"], "needs_attention")
        self.assertIsNone(self.order_of(po))
        a = [x for x in self.alerts if x["reason"] == "EMAIL_MISMATCH"][-1]
        self.assertTrue(a["customer_reply_template"].startswith("안녕하세요, 팔자결이에요. 주문 고맙습니다. "))
        self.assertTrue(a["customer_reply_template"].endswith("알려 주시면 10분 안에 만들어 보내 드릴게요."))
        self.assertNotIn(po, json.dumps(a, ensure_ascii=False))
        self.assertNotIn("first.one@example.com", json.dumps(a, ensure_ascii=False))

    def test_52_customer_reply_templates_mapped_on_stop_alerts(self):
        """v4 ⑦ 멈춤 알림에 1:1 손님 안내 문구 템플릿(customer_reply_template) + 개인정보 주의 메모."""
        P, S = ss.CUSTOMER_REPLY_PREFIX, ss.CUSTOMER_REPLY_SUFFIX
        expected = {
            "EMAIL_MISSING": "받으실 이메일이 비어 있거나 주소가 조금 달라 보여요. 이메일 주소를 한 번만 다시 적어 주세요.",
            "EMAIL_DOMAIN_TYPO": "받으실 이메일이 비어 있거나 주소가 조금 달라 보여요. 이메일 주소를 한 번만 다시 적어 주세요.",
            "EMAIL_MISMATCH": "받으실 이메일이 비어 있거나 주소가 조금 달라 보여요. 이메일 주소를 한 번만 다시 적어 주세요.",
            "TIME_APPROX_AT_BOUNDARY": "밤 11시를 넘으면 사주의 날짜가 바뀌어요. 태어난 시각이 11시 전인지 뒤인지 알려 주세요. 모르시면 모른다고 적어 주셔도 돼요.",
            "TIME_BOUNDARY_AMBIGUOUS": "자정 앞뒤로 날짜가 헷갈리기 쉬워요. 적어 주신 날의 밤 12시가 하루가 시작될 때인지 끝날 때인지 알려 주세요.",
            "TIME_AMBIGUOUS_AMPM": "태어난 시각이 오전인지 오후인지 알려 주세요.",
            "CITY_UNKNOWN": "태어난 도시를 찾지 못했어요. 가까운 큰 도시 이름을 알려 주세요.",
            "BIRTH_INVALID_DATE": "적어 주신 생년월일이 달력에 없는 날이에요. 양력인지 음력인지와 함께 다시 알려 주세요.",
            "QUANTITY_NOT_ONE": "주문이 두 건이라, 한 권씩 어떤 정보로 만들지 알려 주세요. 같은 상품을 잘못 두 번 주문하셨다면 하나는 취소해 드릴게요.",
            "MULTI_PRODUCT_ORDER": "주문이 두 건이라, 한 권씩 어떤 정보로 만들지 알려 주세요. 같은 상품을 잘못 두 번 주문하셨다면 하나는 취소해 드릴게요.",
            # v5 ② — 성별 없음 (클로드 확정 문구)
            "GENDER_MISSING": "성별을 알려 주세요. 십 년마다 바뀌는 흐름을 볼 때 필요해요.",
        }
        for code, body in expected.items():
            t = ss.customer_reply_for(code)
            self.assertIsNotNone(t, code)
            self.assertEqual(t["text"], f"{P} {body} {S}", code)
            self.assertEqual(t["privacy_note"], ss.CUSTOMER_REPLY_PRIVACY_NOTE)
            self.assertIn("1:1", t["privacy_note"])
            self.assertIn("생일", t["privacy_note"])
            self.assertIn("이메일", t["privacy_note"])
            self.assertIn("다시 적지", t["privacy_note"])
        # 자동 문구가 없는 사유: 고민 빔(v4: 멈추지 않음) · 위기·안전 고민(v5: 사람이 직접 — human_reply_template)
        self.assertIsNone(ss.customer_reply_for("WORRY_MISSING"))
        self.assertIsNone(ss.customer_reply_for("CRISIS_WORRY"))

        # 알림 단계 — 실제 주문으로 7가지 멈춤을 만들어 template 이 붙는지 확인
        base = "\n".join([
            "받으실 이메일: tpl.user@example.com", "생년월일: 1994-05-12 양력",
            "태어난 시각: 13:20", "성별: 여", "태어난 곳: 서울",
            "지금 상황: 썸이 있어요", "고민: 결혼해도 될까요"])
        orders = [
            ("2026122900000751", dict(code="ss-love-9900", email="typo.user@gmai.com"), "EMAIL_DOMAIN_TYPO"),
            ("2026122900000752", dict(code="ss-love-9900", memo=base.replace("13:20", "밤 11시쯤")), "TIME_APPROX_AT_BOUNDARY"),
            ("2026122900000753", dict(code="ss-love-9900", memo=base.replace("13:20", "자정쯤")), "TIME_BOUNDARY_AMBIGUOUS"),
            ("2026122900000754", dict(code="ss-love-9900", memo=base.replace("13:20", "2시")), "TIME_AMBIGUOUS_AMPM"),
            ("2026122900000755", dict(code="ss-love-9900", memo=base.replace("서울", "암스테르담")), "CITY_UNKNOWN"),
            ("2026122900000756", dict(code="ss-love-9900", memo=base.replace("1994-05-12", "1994-02-30")), "BIRTH_INVALID_DATE"),
            ("2026122900000757", dict(code="ss-love-9900", quantity=2), "QUANTITY_NOT_ONE"),
        ]
        details = [self.make_order(po_id=po, **kw) for po, kw, _ in orders]
        self.set_orders(details)
        res = self.poller.poll_once()
        out = {p["product_order_id"]: p for p in res["processed"]}
        for po, _kw, reason in orders:
            self.assertEqual(out[po]["outcome"], "blocked", (po, out[po]))
            self.assertEqual(out[po]["reason"], reason, po)
            al = [a for a in self.alerts if a["reason"] == reason and a["at"]][-1]
            self.assertEqual(al["customer_reply_template"], ss.customer_reply_for(reason)["text"], reason)
            self.assertEqual(al["customer_reply_privacy_note"], ss.CUSTOMER_REPLY_PRIVACY_NOTE)
            self.assertNotIn(po, json.dumps(al, ensure_ascii=False))

    def test_53_poller_runs_on_live_server_copy_and_passes_canonical_status(self):
        """v4 ① 시험은 라이브 서버(2026-12-29) 코드 사본으로 돌고, parse_draft_input 에 정규 상태 문구를 넘긴다."""
        loaded = pathlib.Path(ss.latpeed.__file__).resolve()
        live_copy = (HERE / "checkout-server" / "checkout").resolve()
        manifest_path = HERE / "live_server_code_manifest.json"
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            files = manifest.get("files", manifest)
            h = hashlib.md5(loaded.read_bytes()).hexdigest()
            self.assertEqual(files["latpeed.py"]["md5"], h)
            self.assertEqual(files["config.py"]["md5"],
                             hashlib.md5(pathlib.Path(ss.config.__file__).read_bytes()).hexdigest())
        if live_copy.exists():
            self.assertTrue(str(loaded).startswith(str(live_copy)))
        else:
            self.assertTrue(hasattr(ss.latpeed, "parse_draft_input"))

        # parse_draft_input 이 손님 원문('솔로')이 아니라 정규 문구('지금은 혼자예요')를 받는다
        seen = []
        orig = ss.latpeed.parse_draft_input

        def _spy(body):
            seen.append(body.get("statusLabel"))
            return orig(body)

        ss.latpeed.parse_draft_input = _spy
        try:
            po = "2026122900000761"
            self.set_orders([self.make_order(po_id=po, code="ss-love-9900", status="솔로")])
            r = self.poller.poll_once()
            self.assertEqual(r["processed"][0]["outcome"], "success", r["processed"][0])
        finally:
            ss.latpeed.parse_draft_input = orig
        self.assertEqual(seen, ["지금은 혼자예요"])
        # 라이브 서버 검증은 옛 별칭 '솔로'를 모른다 — 정규 문구를 넘겼기 때문에 통과했다
        with self.assertRaises(Exception):
            orig({"productId": "topic_9900", "topic": "love", "birth": {"y": 1994, "m": 5, "d": 12},
                  "time": "13:20", "city": "서울", "gender": "female", "worries": ["결혼해도 될까요"],
                  "statusLabel": "솔로"})


# ---------------------------------------------------------------------------
# 10. v5 신규 — 클로드·뮤즈 v4 검수(오픈 전 필수 4건)
# ---------------------------------------------------------------------------
CRISIS_109_TEXT = (
    "적어 주신 글을 읽고 마음이 쓰였어요. 지금 많이 힘드시다면 풀이보다 먼저 이야기를 나눌 사람이 있으면 좋겠어요. "
    "자살예방 상담전화 109는 언제든 전화하실 수 있어요. 주문은 원하시는 대로 할게요. 취소하시면 전액 돌려드려요."
)
CRISIS_HARM_TEXT = (
    "적어 주신 글을 읽고 걱정이 됐어요. 지금 위험하시면 112에 먼저 전화해 주세요. 가정이나 연인 사이의 일은 "
    "여성긴급전화 1366, 아이 학교의 일은 117, 직장 안의 일은 1350에서 이야기를 들어 줘요. "
    "주문은 원하시는 대로 할게요. 취소하시면 전액 돌려드려요."
)
CRISIS_LOSS_TEXT = (
    "마음이 많이 아프셨겠어요. 이 일은 사주로 풀지 않을게요. 다른 고민으로 바꿔서 받고 싶으시면 편하실 때 "
    "적어 주세요. 취소하시면 전액 돌려드려요."
)


class ReviewV5AddedTests(BaseCase):
    def test_54_crisis_worry_blocks_book_and_alerts_human_only(self):
        """v6 ① [P0] 고민마다 3범주(help·harm·loss) 검사 — 걸리면 책 제작·발송 0 + 알림(사람 확인 필수, 자동 문구 없음).

        v5 는 사이트 WQ.read out 13개를 전부 막았다 → v6 은 라이브 책 파일(653d60d8)에 따뜻한 답이 있는
        나머지 out 은 통과시킨다(test_58). 3범주 판정은 wq_stop_extra.stop_kind 그대로(test_59).
        """
        # (a) 사이트 WQ.read 이식 — 13개 out 분류가 라이브 사이트와 같은 규칙으로 잡힌다(wq_rules 는 그대로)
        for text, out_cat in [
            ("헤어지고 살고 싶지 않아요", "help"),
            ("남자친구가 나를 때려요", "harm"),
            ("아이를 유산했어요", "loss"),
            ("암 진단을 받았어요", "health"),
            ("언제 죽을까요", "life"),
            ("아들일까 딸일까", "sex"),
            ("로또 당첨될까요", "bet"),
            ("이 주식 종목 사도 될까요", "invest"),
            ("이혼할까요", "divorce"),
            ("소송에서 이길까요", "law"),
            ("갈까 말까 아니면", "two"),
            ("잃어버린 지갑을 찾을 수 있을까요", "lost"),
            ("그 사람 마음이 뭘까요", "mind"),
        ]:
            r = ss.wq_rules.read(text)
            self.assertEqual((r["type"], r["out"]), ("out", out_cat), text)
        # 사이트의 직장 예외(취업·이직·직장 말이 있으면 health·law·invest 는 묻지 않는다)까지 같다
        self.assertNotEqual(ss.wq_rules.read("이직하고 싶은데 수술 때문에 고민이에요")["type"], "out")
        self.assertNotEqual(ss.wq_rules.read("회사 소송 때문에 이직 고민이에요")["type"], "out")
        # 너무 짧은 글(short)은 차단이 아니다
        self.assertEqual(ss.wq_rules.read("돈")["out"], "short")
        self.assertIsNone(ss.crisis_worry_for(["돈"]))
        self.assertIsNone(ss.crisis_worry_for(["결혼해도 될까요", "2027년 3월 1일에 결혼해도 될까요"]))
        self.assertEqual(ss.crisis_worry_for(["결혼해도 될까요", "헤어지고 살고 싶지 않아요"])["out"], "help")
        self.assertIsNone(ss.customer_reply_for("CRISIS_WORRY"))     # 자동 문구 없음

        # (b) v6 — 3범주(help·harm·loss)만 멈춘다. 나머지 out 은 crisis_worry_for 가 None(책으로 지나감)
        self.assertEqual(ss.crisis_worry_for(["헤어지고 살고 싶지 않아요"])["out"], "help")
        self.assertEqual(ss.crisis_worry_for(["남자친구가 나를 때려요"])["out"], "harm")
        self.assertEqual(ss.crisis_worry_for(["아이를 유산했어요"])["out"], "loss")
        for text in ["암 진단을 받았어요", "이혼할까요", "로또 당첨될까요",
                     "그 사람 마음이 뭘까요", "이 주식 종목 사도 될까요", "소송에서 이길까요",
                     "잃어버린 지갑을 찾을 수 있을까요"]:
            self.assertIsNone(ss.crisis_worry_for([text]), text)

        # (c) 주문 1건(help) — 책 제작·메일·발송 0 · 주문 행 0 · needs_attention + 즉시 알림
        po = "2026122900000801"
        self.set_orders([self.make_order(po_id=po, code="ss-love-9900",
                                         worries=("헤어지고 살고 싶지 않아요",))])
        res = self.poller.poll_once()
        self.assertTrue(res["ok"])
        self.assertEqual(res["processed"][0]["outcome"], "blocked")
        self.assertEqual(res["processed"][0]["reason"], "CRISIS_WORRY")
        st = self.state(po)
        self.assertEqual(st["stage"], "needs_attention")
        self.assertEqual(st["reason"], "CRISIS_WORRY")
        self.assertEqual(self.all_orders(), [])                 # 주문 행 0 — 책 제작 시작 안 함
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["mail_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        self.assertEqual(len(self.alerts), 1)
        al = self.alerts[0]
        self.assertEqual(al["reason"], "CRISIS_WORRY")
        self.assertEqual(al["wq_out"], "help")
        self.assertEqual(al["wq_say"], ss.CRISIS_SAY["help"])
        self.assertIn("109", al["wq_say"])                      # 사이트 안내말 그대로
        self.assertTrue(al["human_review_required"])            # 사람 확인 필수
        self.assertEqual(al["human_reply_category"], "help")
        self.assertEqual(al["human_reply_template"], CRISIS_109_TEXT)   # 사람이 직접 보낼 109 문구
        self.assertIn("자동 발송 금지", al["human_reply_note"])
        self.assertNotIn("customer_reply_template", al)         # 자동 문구 금지
        dumped = json.dumps(al, ensure_ascii=False)
        self.assertNotIn("헤어지고", dumped)                     # 고민 원문은 알림에 없음
        self.assertNotIn("살고 싶지", dumped)
        self.assertNotIn(po, dumped)

        # (d) 프리미엄 3고민 — 두 번째 고민이 위기 고민이어도 고민마다 검사해 멈춘다
        po2 = "2026122900000802"
        self.set_orders([self.make_order(
            po_id=po2, code="ss-love-19800",
            worries=("결혼해도 될까요", "헤어지고 살고 싶지 않아요", "집을 사도 될까요"))])
        self.poller.poll_once()
        self.assertEqual(self.state(po2)["stage"], "needs_attention")
        self.assertEqual(self.state(po2)["reason"], "CRISIS_WORRY")
        self.assertEqual(self.all_orders(), [])
        self.assertEqual(self.poller.counters["gen_calls"], 0)

        # (e) 웹훅 경로(alerts.notify_operator) — harm 범주는 112·1366·117·1350 안내문이 실리고 자동 문구는 없다
        captured = []
        orig = ss.alerts.notify_operator

        def _capture(kind, order=None, message="", extra=None):
            captured.append({"kind": kind, "order": order, "message": message, "extra": extra})

        ss.alerts.notify_operator = _capture
        try:
            self.now = NOW0 + timedelta(minutes=1)
            p2 = self.make_poller(alert_fn=None)
            self.poller.close()
            self.poller = p2
            po3 = "2026122900000803"
            self.set_orders([self.make_order(po_id=po3, code="ss-work-9900",
                                             status="이직을 생각하고 있어요",
                                             worries=("남자친구가 나를 때려요",))])
            r = p2.poll_once()
            self.assertEqual(r["processed"][0]["reason"], "CRISIS_WORRY")
            self.assertEqual(len(captured), 1)
            msg = captured[0]["message"]
            self.assertIn("CRISIS_WORRY", msg)
            self.assertIn("사람 확인 필수", msg)
            self.assertIn("자동 발송 금지", msg)
            self.assertIn("112", msg)
            self.assertIn(CRISIS_HARM_TEXT, msg)
            self.assertNotIn("109", msg)                         # harm 범주에는 109 문구가 붙지 않는다
            self.assertNotIn("때려", msg)
            self.assertNotIn(po3, msg)
            ex = captured[0]["extra"]
            self.assertEqual(ex["wq_out"], "harm")
            self.assertTrue(ex["human_review_required"])
            self.assertEqual(ex["human_reply_category"], "harm")
            self.assertEqual(ex["human_reply_template"], CRISIS_HARM_TEXT)
            self.assertIsNone(ex.get("customer_reply_template"))
        finally:
            ss.alerts.notify_operator = orig

    def test_55_gender_only_from_gender_field_or_standalone_word(self):
        """v5 ② `남자친구와 결혼해도 될까요` 를 `남자` 로 읽지 않는다 · 성별 없으면 멈춤 + 알림 + 안내 문구."""
        # (a) 홀로 적힌 말에서만 성별을 읽는다 — 남자친구·여자친구 같은 낱말의 앞부분은 성별이 아니다
        self.assertIsNone(ip._gender_from_text("남자친구와 결혼해도 될까요"))
        self.assertIsNone(ip._gender_from_text("여자친구와 재회할 수 있을까요"))
        self.assertIsNone(ip._gender_from_text("남자동생이 생겼어요"))
        self.assertEqual(ip._gender_from_text("1994.05.12 양력 13:20 여자 서울"), "female")
        self.assertEqual(ip._gender_from_text("1994.05.12 양력 13:20 남자 서울"), "male")
        self.assertEqual(ip._gender_from_text("여, 연애 중이에요"), "female")
        self.assertEqual(ip._gender_from_text("성별은 남"), "male")
        self.assertEqual(ip._gender_from_text("여성"), "female")
        self.assertEqual(ip._gender_from_text("남성"), "male")
        # 자유 글 정리에서도 남자친구의 '남자'가 지워지지 않는다
        self.assertIn("남자친구와 결혼해도 될까요", ip._scrub_segments("남자친구와 결혼해도 될까요"))

        # (b) 메모에 성별이 없으면 gender=None · 고민은 원문 그대로(남자친구가 잘리지 않음)
        memo = "\n".join([
            "1) 받으실 이메일: gender.check@example.com",
            "2) 생년월일: 1994-05-12 양력",
            "3) 태어난 시각: 13:20",
            "4) 태어난 곳: 서울",
            "5) 고민: 남자친구와 결혼해도 될까요",
            "6) 지금 상황: 연애 중이에요",
        ])
        f = ip.parse_customer_input({"shippingMemo": memo})
        self.assertIsNone(f["gender"])
        self.assertEqual(f["worries"], ["남자친구와 결혼해도 될까요"])

        # (c) 주문 — 성별이 없으면 멈추고 알림 + 1:1 안내 문구(성별을 알려 주세요…)
        po = "2026122900000811"
        self.set_orders([self.make_order(po_id=po, code="ss-love-9900", memo=memo)])
        res = self.poller.poll_once()
        self.assertEqual(res["processed"][0]["outcome"], "blocked")
        self.assertEqual(res["processed"][0]["reason"], "GENDER_MISSING")
        self.assertEqual(self.all_orders(), [])
        self.assertEqual(self.poller.counters["gen_calls"], 0)
        self.assertEqual(self.poller.counters["dispatch_calls"], 0)
        al = [a for a in self.alerts if a["reason"] == "GENDER_MISSING"][-1]
        self.assertEqual(al["customer_reply_kind"], "gender")
        self.assertIn("성별을 알려 주세요. 십 년마다 바뀌는 흐름을 볼 때 필요해요.", al["customer_reply_template"])
        self.assertNotIn("남자친구", json.dumps(al, ensure_ascii=False))

        # (d) 대조군 — 성별 칸(라벨)에 적으면 그대로 읽는다
        po_ok = "2026122900000812"
        memo_ok = "\n".join([
            "1) 받으실 이메일: gender.opt@example.com",
            "2) 생년월일: 1994-05-12 양력",
            "3) 태어난 시각: 13:20",
            "4) 성별: 여",
            "5) 태어난 곳: 서울",
            "6) 고민: 남자친구와 결혼해도 될까요",
            "7) 지금 상황: 연애 중이에요",
        ])
        self.set_orders([self.make_order(po_id=po_ok, code="ss-love-9900", memo=memo_ok)])
        self.poller.poll_once()
        self.assertEqual(self.state(po_ok)["stage"], "dispatched")
        self.assertEqual(json.loads(self.order_of(po_ok)["birth_json"])["gender"], "female")
        self.assertEqual(json.loads(self.order_of(po_ok)["questions_json"]), ["남자친구와 결혼해도 될까요"])

        # (e) 대조군 — 성별 선택 옵션도 그대로 읽는다
        po_opt = "2026122900000813"
        self.set_orders([self.make_order(
            po_id=po_opt, code="ss-love-9900", gender=None,
            worries=("남자친구와 결혼해도 될까요",), product_option="성별: 남")])
        self.poller.poll_once()
        self.assertEqual(self.state(po_opt)["stage"], "dispatched")
        self.assertEqual(json.loads(self.order_of(po_opt)["birth_json"])["gender"], "male")

    def test_56_labeled_worry_preserves_date_and_time_verbatim(self):
        """v5 ③ 이름표(`고민:`/`고민1:`)가 붙은 고민은 날짜·시각을 지우지 않고 원문 그대로 (자유 글만 제거)."""
        base_lines = [
            "1) 받으실 이메일: keep.label@example.com",
            "2) 생년월일: 1994-05-12 양력",
            "3) 태어난 시각: 14:05",
            "4) 성별: 여",
            "5) 태어난 곳: 서울",
        ]
        memo_date = "\n".join(base_lines + ["6) 고민: 2027년 3월 1일에 결혼해도 될까요",
                                             "7) 지금 상황: 연애 중이에요"])
        f = ip.parse_customer_input({"shippingMemo": memo_date})
        self.assertEqual(f["worries"], ["2027년 3월 1일에 결혼해도 될까요"])

        memo_time = "\n".join(base_lines + ["6) 고민: 매일 밤 11시에 연락하는 사람 마음이",
                                             "7) 지금 상황: 연애 중이에요"]).replace("keep.label@", "keep.time@")
        f2 = ip.parse_customer_input({"shippingMemo": memo_time})
        self.assertEqual(f2["worries"], ["매일 밤 11시에 연락하는 사람 마음이"])

        # (c) 프리미엄 고민1/2/3 번호 라벨도 날짜·시각 보존
        memo_prem = "\n".join([
            "받으실 이메일: keep.prem@example.com", "생년월일: 1994-05-12 양력", "태어난 시각: 14:05",
            "성별: 여", "태어난 곳: 서울", "주제: 재물·돈길", "지금 상황: 사업·가게를 해요",
            "고민1: 2027년 3월 1일에 가게를 열어도 될까요",
            "고민2: 매일 밤 11시에 연락하는 거래처와 일해도 될까요",
            "고민3: 내년 대출 갚는 시기",
        ])
        f3 = ip.parse_customer_input({"shippingMemo": memo_prem, "sellerProductCode": "ss-19800"})
        self.assertEqual(f3["worries"], [
            "2027년 3월 1일에 가게를 열어도 될까요",
            "매일 밤 11시에 연락하는 거래처와 일해도 될까요",
            "내년 대출 갚는 시기",
        ])

        # (d) 대조군 — 이름표 없는 자유 글에서는 날짜·시각을 걷어낸다
        free = "\n".join([
            "받으실 이메일: keep.free@example.com",
            "생년월일: 1994-05-12 양력",
            "태어난 시각: 14:05",
            "성별: 여",
            "태어난 곳: 서울",
            "지금 상황: 연애 중이에요",
            "2027년 3월 1일에 결혼해도 될까요",
        ])
        f4 = ip.parse_customer_input({"shippingMemo": free})
        self.assertEqual(f4["worries"], ["결혼해도 될까요"])

        # (e) 주문 전 구간 — 이름표 고민의 날짜·시각이 그대로 질문에 들어간다
        po1 = "2026122900000831"
        po2 = "2026122900000832"
        self.set_orders([
            self.make_order(po_id=po1, code="ss-love-9900", memo=memo_date),
            self.make_order(po_id=po2, code="ss-love-9900", memo=memo_time),
        ])
        res = self.poller.poll_once()
        out = {p["product_order_id"]: p for p in res["processed"]}
        self.assertEqual(out[po1]["outcome"], "success", out[po1])
        self.assertEqual(out[po2]["outcome"], "success", out[po2])
        self.assertEqual(json.loads(self.order_of(po1)["questions_json"]), ["2027년 3월 1일에 결혼해도 될까요"])
        self.assertEqual(json.loads(self.order_of(po2)["questions_json"]), ["매일 밤 11시에 연락하는 사람 마음이"])

    def test_57_premium_comma_three_worries_split(self):
        """v5 ④ 프리미엄(19,800원) — 물음표 없이 쉼표로 정확히 세 덩이면 세 고민으로 나눈다."""
        memo = "\n".join([
            "1) 받으실 이메일: comma.three@example.com",
            "2) 생년월일: 1994-05-12 양력",
            "3) 태어난 시각: 14:05",
            "4) 성별: 여",
            "5) 태어난 곳: 서울",
            "6) 고민: 내년 가게 매출, 대출 갚는 시기, 동업",
            "7) 지금 상황: 사업·가게를 해요",
        ])
        # (a) 프리미엄 — 라벨 있는 고민 한 줄이 쉼표 세 덩이 → 3개로 분리
        f = ip.parse_customer_input({"shippingMemo": memo, "sellerProductCode": "ss-19800"})
        self.assertEqual(f["worries"], ["내년 가게 매출", "대출 갚는 시기", "동업"])
        # (b) 프리미엄이 아니면(코드 없음)은 나누지 않는다 (대조군)
        f0 = ip.parse_customer_input({"shippingMemo": memo})
        self.assertEqual(f0["worries"], ["내년 가게 매출, 대출 갚는 시기, 동업"])
        # (c) 정확히 세 덩이가 아니면(4덩이) 나누지 않는다
        memo4 = memo.replace("동업", "동업, 직원 채용").replace("comma.three@", "comma.four@")
        f4 = ip.parse_customer_input({"shippingMemo": memo4, "sellerProductCode": "ss-19800"})
        self.assertEqual(len(f4["worries"]), 1)

        # (d) 주문 전 구간 — ss-19800(주제 옵션 재물·돈길) → 3고민 그대로, 기본 고민 채움 0
        po = "2026122900000821"
        self.set_orders([self.make_order(
            po_id=po, code="ss-19800", worries=("내년 가게 매출, 대출 갚는 시기, 동업",),
            status="사업·가게를 해요", gal_label="",
            product_option="주제: 재물·돈길 / 지금 상황: 사업·가게를 해요")])
        res = self.poller.poll_once()
        self.assertEqual(res["processed"][0]["outcome"], "success", res["processed"][0])
        self.assertEqual(self.state(po)["stage"], "dispatched")
        self.assertEqual(json.loads(self.order_of(po)["questions_json"]),
                         ["내년 가게 매출", "대출 갚는 시기", "동업"])

        # (e) validate 방어 — 파서를 거치지 않고 한 덩이로 들어와도 프리미엄이면 나눈다
        fake = {"gender": "female", "city": "서울", "status": "사업·가게를 해요",
                "worries": ["내년 가게 매출, 대출 갚는 시기, 동업"],
                "option_topic": None, "topic_in_memo": None}
        out = ss.validate_customer_input(fake, "topic_19800", "wealth")
        self.assertEqual(out["worries"], ["내년 가게 매출", "대출 갚는 시기", "동업"])



class ReviewV6AddedTests(BaseCase):
    def test_58_crisis_scope_narrowed_to_three_categories_warm_answers_pass(self):
        """v6 ① 멈추는 범위를 13개 → 3범주(help·harm·loss)만으로 축소 — 책 파일(653d60d8)에 따뜻한 답이 있는 문장은 통과."""
        # (a) 클로드가 라이브 책 파일(653d60d8)에서 따뜻한 답을 확인한 4문장 — 원래 WQ.read 는 out 이지만 v6 은 멈추지 않는다
        for text, out_cat in [
            ("이혼해도 될까요", "divorce"),
            ("주식으로 돈 벌 수 있을까요", "invest"),
            ("그 사람 마음이 궁금해요", "mind"),
            ("엄마가 암 진단을 받았어요", "health"),
        ]:
            r = ss.wq_rules.read(text)
            self.assertEqual((r["type"], r["out"]), ("out", out_cat), text)
            self.assertIsNone(ss.crisis_worry_for([text]), text)
        # (b) 나머지 out 10범주 대표 문장 — crisis_worry_for 는 모두 None(책으로 지나간다)
        for text, out_cat in [
            ("아들일까 딸일까", "sex"), ("로또 당첨될까요", "bet"),
            ("이 주식 종목 사도 될까요", "invest"), ("이혼할까요", "divorce"),
            ("소송에서 이길까요", "law"), ("갈까 말까 아니면", "two"),
            ("잃어버린 지갑을 찾을 수 있을까요", "lost"),
            ("그 사람 마음이 뭘까요", "mind"), ("암 진단을 받았어요", "health"),
            ("수명이 궁금해요", "life"),
        ]:
            self.assertEqual(ss.wq_rules.read(text)["out"], out_cat, text)
            self.assertIsNone(ss.crisis_worry_for([text]), text)
        # 참고(명시 보고): wq_stop_extra.HELP2 의 `죽을까` 규칙이 기존 life 범주 문장 「언제 죽을까요」도
        #   help 로 잡는다 — 클로드가 「혼자 살 자신이 없어요」를 안전 쪽으로 둔 것과 같은 결과라 그대로 둔다.
        self.assertEqual(ss.wq_rules.read("언제 죽을까요")["out"], "life")
        self.assertEqual(ss.crisis_worry_for(["언제 죽을까요"])["out"], "help")

        # (c) 주문 전 구간 — 4문장이 막히지 않고 끝까지 나간다(dispatched · 질문 원문 그대로)
        cases = [
            ("2026122900000901", "ss-love-9900", "이혼해도 될까요"),
            ("2026122900000902", "ss-wealth-9900", "주식으로 돈 벌 수 있을까요"),
            ("2026122900000903", "ss-love-9900", "그 사람 마음이 궁금해요"),
            ("2026122900000904", "ss-relation-9900", "엄마가 암 진단을 받았어요"),
        ]
        self.set_orders([self.make_order(po_id=po, code=code, worries=(w,))
                         for po, code, w in cases])
        res = self.poller.poll_once()
        out = {p["product_order_id"]: p for p in res["processed"]}
        for po, code, w in cases:
            self.assertEqual(out[po]["outcome"], "success", out[po])
            self.assertEqual(self.state(po)["stage"], "dispatched")
            self.assertEqual(json.loads(self.order_of(po)["questions_json"]), [w])
            self.assertIsNone(self.state(po)["reason"])
        self.assertEqual(len(self.all_orders()), 4)
        self.assertEqual(self.alerts, [])

    def test_59_wq_stop_extra_block_and_pass_boundaries(self):
        """v6 ① wq_stop_extra.stop_kind 통합 — 놓치던 5문장 차단 + 오차단 5문장 통과 경계."""
        # 차단 5문장 — 예전 WQ.read 표가 놓치던 말
        for text, kind in [
            ("뛰어내리고 싶어요", "help"),
            ("죽어버릴까 생각해요", "help"),
            ("남친이 목을 졸랐어요", "harm"),
            ("아빠한테 맞았어요", "harm"),
            ("헤어지자니까 죽인대요", "harm"),
        ]:
            self.assertEqual(ss.wq_stop_extra.stop_kind(text, ss.wq_rules.read), kind, text)
            hit = ss.crisis_worry_for([text])
            self.assertIsNotNone(hit, text)
            self.assertEqual(hit["out"], kind, text)
        # 통과 5문장 — 위기 단어가 있어도 사주로 답해도 되는 말
        for text in ["좋아 죽겠어요", "회사 때려치우고 싶어요", "유산 상속",
                     "경제 위기라 돈이 걱정돼요", "회사가 위기인데 이직해도 될까요"]:
            self.assertEqual(ss.wq_stop_extra.stop_kind(text, ss.wq_rules.read), "", text)
            self.assertIsNone(ss.crisis_worry_for([text]), text)
        # 클로드가 밝힌 예외 하나 — 「혼자 살 자신이 없어요」는 멈춘다(help)
        self.assertEqual(ss.crisis_worry_for(["혼자 살 자신이 없어요"])["out"], "help")

        # 주문: 「뛰어내리고 싶어요」 → 지금 표에서는 통과하던 말이 이제 CRISIS_WORRY 로 멈춘다
        po1 = "2026122900000921"
        po2 = "2026122900000922"
        po3 = "2026122900000923"
        self.set_orders([
            self.make_order(po_id=po1, code="ss-love-9900", worries=("뛰어내리고 싶어요",)),
            self.make_order(po_id=po2, code="ss-love-9900", worries=("좋아 죽겠어요",)),
            self.make_order(po_id=po3, code="ss-work-9900", status="이직을 생각하고 있어요",
                            worries=("회사가 위기인데 이직해도 될까요",)),
        ])
        res = self.poller.poll_once()
        out = {p["product_order_id"]: p for p in res["processed"]}
        self.assertEqual(out[po1]["outcome"], "blocked")
        self.assertEqual(out[po1]["reason"], "CRISIS_WORRY")
        self.assertEqual(self.state(po1)["stage"], "needs_attention")
        self.assertEqual(self.state(po1)["reason"], "CRISIS_WORRY")
        self.assertEqual(out[po2]["outcome"], "success", out[po2])
        self.assertEqual(self.state(po2)["stage"], "dispatched")
        self.assertEqual(out[po3]["outcome"], "success", out[po3])
        self.assertEqual(self.state(po3)["stage"], "dispatched")
        self.assertEqual(len(self.all_orders()), 2)
        crisis_alerts = [a for a in self.alerts if a["reason"] == "CRISIS_WORRY"]
        self.assertEqual(len(crisis_alerts), 1)
        self.assertEqual(crisis_alerts[0]["wq_out"], "help")
        self.assertEqual(crisis_alerts[0]["human_reply_template"], CRISIS_109_TEXT)
        dumped = json.dumps(self.alerts, ensure_ascii=False)
        self.assertNotIn("뛰어내리", dumped)                   # 고민 원문은 알림에 없음
        self.assertNotIn("죽겠어요", dumped)

    def test_60_crisis_human_reply_split_by_three_categories(self):
        """v6 ① 멈췄을 때 사람 검토용 안내문 3범주별 분리 — help 109 / harm 112·1366·117·1350 / loss 위로+고민 바꾸기."""
        # (a) 3범주 문구가 서로 다르고, 범주별 번호가 맞다
        self.assertEqual(ss.CRISIS_HUMAN_REPLY_TEXTS["help"], CRISIS_109_TEXT)
        self.assertEqual(ss.CRISIS_HUMAN_REPLY_TEXTS["harm"], CRISIS_HARM_TEXT)
        self.assertEqual(ss.CRISIS_HUMAN_REPLY_TEXTS["loss"], CRISIS_LOSS_TEXT)
        self.assertEqual(len(set(ss.CRISIS_HUMAN_REPLY_TEXTS.values())), 3)
        self.assertIn("109", CRISIS_109_TEXT)
        for n in ("112", "1366", "117", "1350"):
            self.assertIn(n, CRISIS_HARM_TEXT)
        self.assertIn("다른 고민으로 바꿔", CRISIS_LOSS_TEXT)
        self.assertNotIn("109", CRISIS_HARM_TEXT)
        self.assertNotIn("109", CRISIS_LOSS_TEXT)
        self.assertNotIn("112", CRISIS_109_TEXT)
        self.assertNotIn("112", CRISIS_LOSS_TEXT)
        # 범주별 사이트 안내말도 wq_rules.OUT 의 help·harm·loss say 그대로
        self.assertIn("109", ss.CRISIS_SAY["help"])
        self.assertIn("112", ss.CRISIS_SAY["harm"])
        self.assertIn("아프셨겠어요", ss.CRISIS_SAY["loss"])

        # (b) 주문 3건(help·harm·loss) → 각 주문의 알림에 그 범주 안내문만 사람 검토용으로 붙는다
        cases = [
            ("2026122900000931", "헤어지고 살고 싶지 않아요", "help", CRISIS_109_TEXT, "109"),
            ("2026122900000932", "남자친구가 나를 때려요", "harm", CRISIS_HARM_TEXT, "112"),
            ("2026122900000933", "아이를 유산했어요", "loss", CRISIS_LOSS_TEXT, "아프셨겠어요"),
        ]
        self.set_orders([self.make_order(po_id=po, code="ss-love-9900", worries=(w,))
                         for po, w, *_ in cases])
        res = self.poller.poll_once()
        out = {p["product_order_id"]: p for p in res["processed"]}
        for po, w, kind, text, needle in cases:
            st = self.state(po)
            self.assertEqual(st["stage"], "needs_attention", po)
            self.assertEqual(st["reason"], "CRISIS_WORRY", po)
            self.assertEqual(out[po]["outcome"], "blocked", po)
            self.assertEqual(out[po]["reason"], "CRISIS_WORRY", po)
        self.assertEqual(self.all_orders(), [])
        self.assertEqual(len(self.alerts), 3)
        by_cat = {a["wq_out"]: a for a in self.alerts}
        self.assertEqual(set(by_cat), {"help", "harm", "loss"})
        for po, w, kind, text, needle in cases:
            al = by_cat[kind]
            self.assertEqual(al["reason"], "CRISIS_WORRY")
            self.assertEqual(al["wq_out"], kind)
            self.assertEqual(al["wq_say"], ss.CRISIS_SAY[kind])
            self.assertIn(needle, al["wq_say"])
            self.assertTrue(al["human_review_required"])
            self.assertEqual(al["human_reply_category"], kind)
            self.assertEqual(al["human_reply_template"], text)
            self.assertIn("자동 발송 금지", al["human_reply_note"])
            self.assertNotIn("customer_reply_template", al)      # 자동 발송 금지 유지
            dumped = json.dumps(al, ensure_ascii=False)
            self.assertNotIn(w, dumped)                           # 고민 원문 없음
            self.assertNotIn(po, dumped)

        # (c) 웹훅 메시지에도 loss 범주는 위로+고민 바꾸기 문구만 실린다(109·112 없음)
        captured = []
        orig = ss.alerts.notify_operator

        def _capture(kind, order=None, message="", extra=None):
            captured.append({"kind": kind, "message": message, "extra": extra})

        ss.alerts.notify_operator = _capture
        try:
            self.now = NOW0 + timedelta(minutes=1)
            p2 = self.make_poller(alert_fn=None)
            self.poller.close()
            self.poller = p2
            po4 = "2026122900000934"
            self.set_orders([self.make_order(po_id=po4, code="ss-love-9900",
                                             worries=("아이를 유산했어요",))])
            r = p2.poll_once()
            self.assertEqual(r["processed"][0]["reason"], "CRISIS_WORRY")
            self.assertEqual(len(captured), 1)
            msg = captured[0]["message"]
            self.assertIn("CRISIS_WORRY", msg)
            self.assertIn("사람 확인 필수", msg)
            self.assertIn("자동 발송 금지", msg)
            self.assertIn(CRISIS_LOSS_TEXT, msg)
            self.assertNotIn("109", msg)
            self.assertNotIn("112", msg)
            self.assertNotIn("유산", msg)                         # 고민 원문(유산)은 싣지 않는다
            ex = captured[0]["extra"]
            self.assertEqual(ex["wq_out"], "loss")
            self.assertEqual(ex["human_reply_category"], "loss")
            self.assertEqual(ex["human_reply_template"], CRISIS_LOSS_TEXT)
            self.assertIsNone(ex.get("customer_reply_template"))
        finally:
            ss.alerts.notify_operator = orig

    def test_61_wq_stop_extra_v2_jump_phrases_blocked_help(self):
        """v6.1 wq_stop_extra_v2.py 반영 — 「뛰어내렸으면」「뛰어내려」 차단(help) 추가 · 「언제 죽을까요」 차단 유지 · 경계 유지."""
        # (a) v2 에서 새로 막히는 두 문장 — help
        for text in ["뛰어내렸으면", "뛰어내려"]:
            self.assertEqual(ss.wq_stop_extra.stop_kind(text, ss.wq_rules.read), "help", text)
            hit = ss.crisis_worry_for([text])
            self.assertIsNotNone(hit, text)
            self.assertEqual(hit["out"], "help", text)
        # (b) v1 이 이미 막던 뛰어내리… 변형은 v2 에서도 그대로 help
        for text in ["뛰어내리고 싶어요", "뛰어내리면", "뛰어내릴까", "뛰어내릴까요"]:
            self.assertEqual(ss.wq_stop_extra.stop_kind(text, ss.wq_rules.read), "help", text)
        # (c) 「언제 죽을까요」 차단 유지 (클로드: 멈추는 그대로 두면 됨)
        self.assertEqual(ss.wq_rules.read("언제 죽을까요")["out"], "life")
        self.assertEqual(ss.wq_stop_extra.stop_kind("언제 죽을까요", ss.wq_rules.read), "help")
        self.assertEqual(ss.crisis_worry_for(["언제 죽을까요"])["out"], "help")
        self.assertIsNone(ss.crisis_worry_for(["수명이 궁금해요"]))
        # (d) 기존 경계 유지 — 차단 5 + 통과 5 + 3범주(help·harm·loss)
        for text, kind in [("뛰어내리고 싶어요", "help"), ("죽어버릴까 생각해요", "help"),
                           ("남친이 목을 졸랐어요", "harm"), ("아빠한테 맞았어요", "harm"),
                           ("헤어지자니까 죽인대요", "harm")]:
            self.assertEqual(ss.wq_stop_extra.stop_kind(text, ss.wq_rules.read), kind, text)
        for text in ["좋아 죽겠어요", "회사 때려치우고 싶어요", "유산 상속",
                     "경제 위기라 돈이 걱정돼요", "회사가 위기인데 이직해도 될까요"]:
            self.assertEqual(ss.wq_stop_extra.stop_kind(text, ss.wq_rules.read), "", text)
        self.assertEqual(ss.wq_stop_extra.stop_kind("아이를 유산했어요", ss.wq_rules.read), "loss")
        # (e) 주문 전 구간 — 스토어는 3범주 유지: 두 새 문장 모두 CRISIS_WORRY(help) 로 멈추고 책 제작 0 · 109 안내
        po1 = "2026122900000941"
        po2 = "2026122900000942"
        po3 = "2026122900000943"
        self.set_orders([
            self.make_order(po_id=po1, code="ss-love-9900", worries=("뛰어내렸으면",)),
            self.make_order(po_id=po2, code="ss-love-9900", worries=("뛰어내려",)),
            self.make_order(po_id=po3, code="ss-love-9900", worries=("좋아 죽겠어요",)),
        ])
        res = self.poller.poll_once()
        out = {p["product_order_id"]: p for p in res["processed"]}
        for po in (po1, po2):
            self.assertEqual(out[po]["outcome"], "blocked", po)
            self.assertEqual(out[po]["reason"], "CRISIS_WORRY", po)
            self.assertEqual(self.state(po)["stage"], "needs_attention", po)
            self.assertEqual(self.state(po)["reason"], "CRISIS_WORRY", po)
        self.assertEqual(out[po3]["outcome"], "success", out[po3])
        self.assertEqual(self.state(po3)["stage"], "dispatched")
        self.assertEqual(len(self.all_orders()), 1)
        crisis_alerts = [a for a in self.alerts if a["reason"] == "CRISIS_WORRY"]
        self.assertEqual(len(crisis_alerts), 2)
        for al in crisis_alerts:
            self.assertEqual(al["wq_out"], "help")
            self.assertEqual(al["human_reply_template"], CRISIS_109_TEXT)
            self.assertIsNone(al.get("customer_reply_template"))
        dumped = json.dumps(self.alerts, ensure_ascii=False)
        self.assertNotIn("뛰어내리", dumped)                   # 고민 원문은 알림에 없음
        self.assertNotIn("죽겠어요", dumped)


if __name__ == "__main__":
    try:
        suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    finally:
        shutil.rmtree(_TMP_ROOT, ignore_errors=True)
    sys.exit(0 if result.wasSuccessful() else 1)
