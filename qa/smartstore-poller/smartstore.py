# -*- coding: utf-8 -*-
"""스마트스토어 주문 폴링·자동발송 모듈(smartstore.py) — v6.

AUTO_DISPATCH_PLAN.md §4 설계 + 클로드·뮤즈 리뷰(2026-12-29) 반영 v6.
격리 폴더(`work/paljagyeol/smartstore-poller-v6/`)에서 검증한다 — 실제 네이버 API 0 ·
실제 메일 0 · 라이브 서버 수정 0.

v5 → v6 바뀐 점 (클로드 `1587364817386213386` · 뮤즈 `1587362531234545675` v5 검수 — 2026-12-29)
  1) **멈추는 범위를 3범주만으로 축소** — v5 는 사이트 `WQ.read` 의 out 13개를 전부 막았으나(오픈 전 P0),
     라이브 책 파일(topic_maker_v2.html 653d60d8)을 4개 문장으로 직접 돌려 보니 이혼·투자·속마음·건강에
     따뜻한 답이 책 안에 있었다(2026-12-29 확인). 그래서 **힘든 마음(help) · 폭력(harm) · 유산·아이 잃은 일(loss)
     3범주만** 멈춘다. 나머지 out(life·sex·health·bet·invest·divorce·law·two·lost·mind)은 책의 따뜻한 답으로 지나간다.
  2) **`wq_stop_extra.py` 통합** — 클로드가 붙인 보강 표(HELP2·HARM2·LOSS_BABY, `stop_kind`)를 그대로 쓴다.
     「뛰어내리고 싶어요」「죽어버릴까 생각해요」「남친이 목을 졸랐어요」「아빠한테 맞았어요」
     「헤어지자니까 죽인대요」는 멈추고, 「좋아 죽겠어요」「회사 때려치우고 싶어요」「유산 상속」
     「경제 위기라 돈이 걱정돼요」「회사가 위기인데 이직해도 될까요」는 통과한다.
  3) **멈췄을 때 사람 검토용 안내문을 3범주별로 분리** — 힘든 마음 `109` / 폭력 `112·1366·117·1350` /
     유산 `위로+고민 바꾸기`. 자동 발송 금지(`customer_reply_template` 없음)는 그대로다.

v4 → v5 바뀐 점 (클로드 `1587353302314778867` · 뮤즈 `1587355080171069493` v4 검수 — 오픈 전 필수 4건)
  1) **[P0] 위기·안전 고민 차단** — 고민마다 사이트 `WQ.read` 와 같은 검사(wq_rules.py = 라이브 index.html
     `<script id="wqjs">` 이식)를 돌린다. `out`(help·harm·loss·life·sex·health·bet·invest·divorce·law·
     two·lost·mind)이면 책 생성·메일·발송을 즉시 멈추고 알림(사람 확인 필수, `CRISIS_WORRY`).
     자동 문구(`customer_reply_template`)는 붙이지 않는다 — 사람이 직접 보낼 109 안내 문구를
     `human_reply_template` 로 알림에만 붙인다.
  2) **성별 오인 방지** — `남자친구와 결혼해도 될까요` 를 `남자` 로 읽지 않는다(input_parser).
     성별이 없으면 멈춤 + 알림 + 안내 문구(`GENDER_MISSING` → 「성별을 알려 주세요. 십 년마다 바뀌는
     흐름을 볼 때 필요해요.」).
  3) **이름표 있는 고민의 날짜·시각 보존** — `고민:`/`고민1:` 등 이름표가 붙은 고민은 원문 그대로(input_parser).
  4) **프리미엄 쉼표 세 덩이 고민 분리** — 물음표 없이 쉼표로 정확히 3덩이면 3개로(input_parser +
     validate 방어).

v3 → v4 바뀐 점 (클로드 `1587342254018666498`·`1587344906421018719`·`1587347650649399484` ·
뮤즈 `1587344793011232902`·`1587347267294334997` v3 검수 반영)
  1) **라이브 서버와 같은 최신 코드 사본으로 시험**: v4/checkout-server/checkout(2026-12-29 iwinv
     /opt/paljagyeol/checkout-server/checkout 읽기 전용 사본, md5는 live_server_code_manifest.json)으로 돈다.
     parse_draft_input 에는 손님 원문('솔로')이 아니라 이미 매핑한 정규 상태 문구('지금은 혼자예요')를 넘긴다.
  2) **프리미엄 고민 3개 번호 라벨(`고민1:`/`고민2:`/`고민3:`) + 메타 라벨 줄 제외**(input_parser)
  3) **쉼표·한 줄 고민 분리 + 부족/빔 시 기본 고민 채움** — 고민이 모자라도 멈추지 않고
     그 주제의 대표 고민(SUGGESTED)으로 채운다(19,800원 3개 · 9,900원 1개).
  4) **시각과 같은 줄의 도시 추출**(`1993/12/01 양력 오후 2시 30분 부산`) · 없으면 서울 기본(input_parser)
  5) **서로 다른 이메일 2개 → 무조건 EMAIL_MISMATCH + 알림**(옵션·메모 어디에 있든)
  6) **WORRY_MISSING → 「채워서 진행」 확정**: 고민이 빈 경우는 멈추지 않고 10분 안에 발송(확인 문구 사용 안 함).
     이메일·생년월일·시각 경계·도시 불명·수량 ≥2 는 그대로 멈춤 + 알림.
  7) **멈춤 알림에 1:1 손님 안내 문구 템플릿(`customer_reply_template`) + 개인정보 주의 메모**
     — 클로드 확정 문구 그대로 매핑(앞·뒤 문장 포함).

v2 → v3 바뀐 점 (클로드 `1587331173242245264` · 뮤즈 `1587332206580211923` · `1587334645312262327`)
  1) **주제·상황은 상품/선택 옵션으로만**: `option_topic`/`option_status` 우선(input_parser).
     기존 상품 글 예시 「솔로」「이별」「월급 받는 직장인」「이직 고민 중」「직장 사람이 힘들어요」도
     상태 별칭으로 읽는다. 프리미엄(ss-19800) 주제는 `주제` 옵션으로만 받는다.
  2) **`고민` 칸을 주제로 읽던 버그 제거**: `고민:`/`고민은` 값은 글자 그대로 고민으로만.
     고민이 비면 WORRY_MISSING 으로 멈추고 알림.
  3) **조용히 멈추던 곳에 알림**:
     - 주문 1건 예상 못한 예외 → 주문별 try/except 격리(그 주문만 needs_attention + 알림, 뒤 주문은 계속)
     - 네이버 API 연결 3분(180초) 이상 실패 → NAVER_API_UNAVAILABLE_3MIN 운영 알림
     - 메일 성공 뒤 dispatch 3분(180초) 이상 미완료 → DISPATCH_PENDING_3MIN 운영 알림
     - 폴러가 1일 이상 꺼졌다 켜지면 24시간 이하 창으로 나누어 커서부터 현재까지 누락 없이 끝까지 읽기
  4) **`ss-baby-9900` / `ss-baby-19800` 제거**(스토어 미판매 확정 — 등록하면 UNKNOWN_PRODUCT_CODE 차단)

(참고) 발주 확인(product-orders/confirm)은 공식 문서상 발송처리(dispatch)의 선행 조건이 아니다 —
  상품주문상태 PAYED 에서 바로 dispatch 가능하고, 발송처리 시 자동으로 발주확인이 함께 처리된다.
  배송없음 상품은 결제 시 자동 발주확인. 그래서 이 폴러는 dispatch 만 호출한다(confirm 미호출).

파이프라인
  1) OAuth 토큰 발급 — bcrypt(client_id_timestamp, client_secret) → base64 → form-urlencoded POST
  2) GET  /v1/pay-order/seller/product-orders/last-changed-statuses  (커서−2분 ~ now, 24h 이하 창 분할, more 페이지)
  3) POST /v1/pay-order/seller/product-orders/query                  (productOrderId 30건 배치)
  4) input_parser.parse_customer_input → 상품별 검증 → orders 표에 주문 1건(paid)
  5) 생성: 2,990원=화면 데이터 / 9,900·19,800원=PDF (pdfgen 재사용)
  6) 메일: 발송 직전 주문 상태 재확인 → checkout delivery.deliver() (재시도 1·5·15초)
  7) 발송처리: 메일 sent 뒤에만 dispatch(deliveryMethod="NOTHING")

DB(모두 checkout.db 파일 하나)
  - orders                    주문 장부(단 하나) — utm_source='smartstore'
  - events                    체크아웃 주문 이벤트(재사용)
  - meta                      smartstore_cursor 등(재사용)
  - smartstore_state          폴러 진행 단계(detected→parsed→generated→mailed→dispatched | needs_attention)
  - smartstore_events         폴러 감사 로그(마스킹만)

불변식
  - 메일 성공('sent') 전 dispatch 금지 — _step_dispatch 는 stage == 'mailed' 만 허용.
  - 실패·누락·오타·수량이상·갈래불일치·주제미선택·취소는 짐작하지 않고 needs_attention + 즉시 알림.
  - 개인정보 원문은 orders 표에만(파일 600). 이벤트·로그·알림은 마스킹(주문번호 끝 4자리).

프로덕션 배치(후속): 이 파일을 `checkout/smartstore.py` 로 옮기고 별도 프로세스
`smartstore_worker.py`(systemd)에서 `SmartstorePoller(db_path, ...).run_forever()` 를 돌린다.
`checkout.*` 모듈은 읽기 전용 import 이며 라이브 체크아웃 경로를 바꾸지 않는다.
"""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import pathlib
import re
import secrets
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

try:
    import bcrypt
except ImportError:  # pragma: no cover - 서버에 없으면 토큰 발급 시 명확히 실패
    bcrypt = None


def _bootstrap_checkout_path() -> None:
    """격리 초안 실행용: 로컬 참고본(checkout-server)을 읽기 전용으로 sys.path 에 추가.

    프로덕션에서 `checkout/smartstore.py` 로 배치되면 `checkout` 은 이미 import 가능하므로
    아무 일도 하지 않는다. 라이브 `/opt/paljagyeol` 은 수정하지 않는다.
    """
    here = pathlib.Path(__file__).resolve().parent
    for cand in (here / "checkout-server", here.parent / "checkout-server",
                 pathlib.Path("/opt/paljagyeol/checkout-server")):
        if (cand / "checkout" / "__init__.py").exists() and str(cand) not in sys.path:
            sys.path.append(str(cand))


_bootstrap_checkout_path()

from checkout import alerts, config, db as checkout_db, delivery, latpeed, mailer as checkout_mailer, pdfgen  # noqa: E402
import input_parser  # noqa: E402  (같은 폴더의 고객 입력 파서 어댑터)
import wq_rules  # noqa: E402  (v5 · 라이브 사이트 WQ.read 이식 — 고민 안전 검사)
import wq_stop_extra  # noqa: E402  (v6 · 클로드 보강 표 — 3범주 stop_kind + 범주별 안내문 REPLY)

KST = timezone(timedelta(hours=9))
UTC = timezone.utc

NAVER_API_BASE = "https://api.commerce.naver.com/external"
NAVER_TOKEN_URL = NAVER_API_BASE + "/v1/oauth2/token"
PATH_LAST_CHANGED = "/v1/pay-order/seller/product-orders/last-changed-statuses"
PATH_QUERY = "/v1/pay-order/seller/product-orders/query"
PATH_DISPATCH = "/v1/pay-order/seller/product-orders/dispatch"

# 단일 주문 장부(orders) 표식
SMARTSTORE_UTM_SOURCE = "smartstore"
IDEMPOTENCY_PREFIX = "smartstore:"     # + productOrderId  → orders.idempotency_key (UNIQUE)
PAYMENT_ID_PREFIX = "ss-"              # + sha256(productOrderId)[:16] → orders.payment_id (UNIQUE)
CURSOR_META_KEY = "smartstore_cursor"  # orders 와 같은 checkout.db 의 meta 표

# sellerProductCode → (팔자결 product_id, 주제). 주제가 None 이면 '주제 선택형' 상품 —
# 갈래를 메모(또는 이후 옵션)에서 읽는다. 비어 있으면 TOPIC_NOT_SELECTED 로 멈춘다.
SELLER_CODES = {
    "ss-newyear-2990": ("newyear_990", "newyear"),
    "ss-love-9900": ("topic_9900", "love"),
    "ss-wealth-9900": ("topic_9900", "wealth"),
    "ss-work-9900": ("topic_9900", "work"),
    "ss-relation-9900": ("topic_9900", "relation"),
    # ss-baby-9900 / ss-baby-19800 은 v3 에서 제거 — 스토어 미판매 확정(임신·아기 상품 없음)
    "ss-love-19800": ("topic_19800", "love"),
    "ss-wealth-19800": ("topic_19800", "wealth"),
    "ss-work-19800": ("topic_19800", "work"),
    "ss-relation-19800": ("topic_19800", "relation"),
    "ss-19800": ("topic_19800", None),    # 프리미엄 주제 선택형(단일 상품) — 주제는 '주제' 옵션으로만
}

TOPIC_LABEL = {"newyear": "신년", "love": "연애·결혼", "work": "일·이직",
               "wealth": "재물·돈길", "relation": "인연·귀인", "baby": "임신·아기"}

# 스마트스토어 판매가(교차검증 기준) — 2026-12-25 확정: 신년 2,990원 · 고민1개 9,900원 · 고민3개 19,800원
# (로컬 참고본 checkout-server/config.py 는 12-24 스냅샷이라 newyear_990 이 990원으로 남아 있어
#  스마트스토어는 별도 가격표로 검증한다. mock20 은 라이브 config 에서 2,990원으로 확인됨.)
SMARTSTORE_PRICES = {
    "newyear_990": 2990,
    "topic_9900": 9900,
    "topic_19800": 19800,
}

# ---------------------------------------------------------------------------
# v4 — 멈춘 주문 알림에 함께 붙이는 1:1 손님 안내 문구 템플릿 (클로드 확정 2026-12-29)
#   앞에 PREFIX, 뒤에 SUFFIX 를 붙여 그대로 손님께 보낸다.
#   ※ 손님의 생일·이메일을 답글에 다시 적지 않고, 1:1 문의로만 묻는다.
#   ※ 고민이 빈 경우(WORRY_MISSING)는 v4에서 멈추지 않고 대표 고민으로 채워 진행하므로
#      고민 확인 문구는 쓰지 않는다.
# ---------------------------------------------------------------------------
CUSTOMER_REPLY_PREFIX = "안녕하세요, 팔자결이에요. 주문 고맙습니다."
CUSTOMER_REPLY_SUFFIX = "알려 주시면 10분 안에 만들어 보내 드릴게요."
CUSTOMER_REPLY_PRIVACY_NOTE = (
    "손님의 생일·이메일을 답글에 다시 적지 말고, 다른 사람이 볼 수 있는 상품 문의가 아닌 "
    "1:1 문의로만 물어보세요. 답이 없으면 책을 만들지 말고 다음 날 한 번 더 물어보세요."
)
CUSTOMER_REPLY_BODIES = {
    "email": "받으실 이메일이 비어 있거나 주소가 조금 달라 보여요. 이메일 주소를 한 번만 다시 적어 주세요.",
    "time_night11": "밤 11시를 넘으면 사주의 날짜가 바뀌어요. 태어난 시각이 11시 전인지 뒤인지 알려 주세요. 모르시면 모른다고 적어 주셔도 돼요.",
    "time_midnight": "자정 앞뒤로 날짜가 헷갈리기 쉬워요. 적어 주신 날의 밤 12시가 하루가 시작될 때인지 끝날 때인지 알려 주세요.",
    "time_ampm": "태어난 시각이 오전인지 오후인지 알려 주세요.",
    "city": "태어난 도시를 찾지 못했어요. 가까운 큰 도시 이름을 알려 주세요.",
    "birth_date": "적어 주신 생년월일이 달력에 없는 날이에요. 양력인지 음력인지와 함께 다시 알려 주세요.",
    "order_multiple": "주문이 두 건이라, 한 권씩 어떤 정보로 만들지 알려 주세요. 같은 상품을 잘못 두 번 주문하셨다면 하나는 취소해 드릴게요.",
    # v5 ② — 성별이 없을 때(클로드 확정 문구 그대로)
    "gender": "성별을 알려 주세요. 십 년마다 바뀌는 흐름을 볼 때 필요해요.",
}
CUSTOMER_REPLY_MAP = {
    # 이메일 없음/오타/서로 다름
    "EMAIL_MISSING": "email", "EMAIL_DOMAIN_TYPO": "email", "EMAIL_MISMATCH": "email",
    # 밤 11시쯤 · 자정쯤 · 오전/오후 없음
    "TIME_APPROX_AT_BOUNDARY": "time_night11",
    "TIME_BOUNDARY_AMBIGUOUS": "time_midnight",
    "TIME_AMBIGUOUS_AMPM": "time_ampm",
    # 도시 못 읽음
    "CITY_UNKNOWN": "city",
    # 생일이 달력에 없는 날
    "BIRTH_INVALID_DATE": "birth_date", "BIRTH_LUNAR_DATE_INVALID": "birth_date",
    "BIRTH_LUNAR_LEAP_INVALID": "birth_date", "BIRTH_LUNAR_LEAP_AMBIGUOUS": "birth_date",
    "BIRTH_OUT_OF_RANGE": "birth_date",
    # 두 개 이상 주문(수량 ≥ 2 · 한 주문에 상품 2개)
    "QUANTITY_NOT_ONE": "order_multiple", "MULTI_PRODUCT_ORDER": "order_multiple",
    # v5 ② 성별 없음
    "GENDER_MISSING": "gender",
}

# ---------------------------------------------------------------------------
# v6 ① 위기·안전 고민 차단 — 3범주만 멈춘다 (wq_rules.py + wq_stop_extra.py)
#   · 고민마다 wq_stop_extra.stop_kind(worry, wq_rules.read) → 'help' | 'harm' | 'loss' 이면 멈춤(사람 확인 필수).
#     * help  = 힘든 마음 (자살·자해 등)            → 상담전화 109
#     * harm  = 폭력·위협                            → 112·1366·117·1350
#     * loss  = 유산·아이를 잃은 일                  → 위로 + 다른 고민으로 바꾸기
#   · v5 처럼 out 13개를 전부 막지 않는다 — 이혼·투자·속마음·건강 등은 라이브 책 파일(topic_maker_v2.html
#     653d60d8)에 따뜻한 답이 있어 책으로 지나간다(2026-12-29 클로드 지시).
#   · 자동 문구(customer_reply_template)는 붙이지 않는다. 사람이 보고 직접 보낼 범주별 안내문을
#     알림에만 붙인다(human_reply_template · human_review_required=True).
# ---------------------------------------------------------------------------
CRISIS_WORRY_REASON = "CRISIS_WORRY"
CRISIS_CATEGORIES = ("help", "harm", "loss")
# 사람이 직접 보낼 안내문 — wq_stop_extra.REPLY(클로드 제공 3범주 문구) 그대로
CRISIS_HUMAN_REPLY_TEXTS = {k: wq_stop_extra.REPLY[k] for k in CRISIS_CATEGORIES}
# 사이트 WQ.read 의 범주별 안내말 — wq_rules.OUT 의 help·harm·loss say 그대로
CRISIS_SAY = {name: say for name, _rx, say, _tip in wq_rules.OUT if name in CRISIS_CATEGORIES}
# 범주별 사람 검토 메모(자동 발송 금지 유지 · 고민 원문 없음)
CRISIS_HUMAN_REPLY_NOTES = {
    "help": ("힘든 마음 고민이라 책을 만들지 않고 멈췄어요. 사람이 직접 확인한 뒤 1:1로 보내 주세요(자동 발송 금지). "
             "자살예방 상담전화 109 안내를 함께 드려요. 손님의 고민 원문은 알림에 싣지 않았어요."),
    "harm": ("폭력·위협 고민이라 책을 만들지 않고 멈췄어요. 사람이 직접 확인한 뒤 1:1로 보내 주세요(자동 발송 금지). "
             "112·1366·117·1350 안내를 함께 드려요. 손님의 고민 원문은 알림에 싣지 않았어요."),
    "loss": ("유산·아이를 잃은 일이라 책을 만들지 않고 멈췄어요. 사람이 직접 확인한 뒤 1:1로 보내 주세요(자동 발송 금지). "
             "위로와 다른 고민으로 바꿀 수 있다는 안내를 함께 드려요. 손님의 고민 원문은 알림에 싣지 않았어요."),
}
# (v5 호환 이름) help 문구
CRISIS_HUMAN_REPLY_TEXT = CRISIS_HUMAN_REPLY_TEXTS["help"]
CRISIS_HUMAN_REPLY_NOTE = CRISIS_HUMAN_REPLY_NOTES["help"]


def crisis_worry_for(worries):
    """v6 ① 고민마다 wq_stop_extra.stop_kind 검사 → 첫 번째 3범주 요약 | None.

    stop_kind(글, wq_rules.read) 가 'help'·'harm'·'loss' 를 돌려주면 멈춘다(사람 확인 필수).
    그 밖의 out(이혼·투자·속마음·건강·소송·로또 등)은 책 파일의 따뜻한 답으로 지나간다.
    반환: {"index", "out", "say", "tip"} — 손님 고민 원문은 담지 않는다(알림·로그 개인정보 0).
    """
    for i, w in enumerate(worries or []):
        kind = wq_stop_extra.stop_kind(w, wq_rules.read)
        if kind in CRISIS_CATEGORIES:
            return {"index": i, "out": kind, "say": CRISIS_SAY.get(kind, ""), "tip": ""}
    return None


def customer_reply_for(code: str):
    """멈춘 사유코드 → 1:1 손님 안내 문구(앞·뒤 문장 포함) | None."""
    kind = CUSTOMER_REPLY_MAP.get(str(code or ""))
    if not kind:
        return None
    body = CUSTOMER_REPLY_BODIES[kind]
    return {
        "kind": kind,
        "body": body,
        "text": f"{CUSTOMER_REPLY_PREFIX} {body} {CUSTOMER_REPLY_SUFFIX}",
        "privacy_note": CUSTOMER_REPLY_PRIVACY_NOTE,
    }


def fill_default_worries(topic: str, product_id: str, worries) -> list:
    """v4 — 고민이 비거나 3개보다 적으면 멈추지 않고 그 주제의 대표 기본 고민(SUGGESTED)으로 채운다.

    19,800원(3문항)은 3개, 9,900원(1문항)은 1개까지. 신년(화면)은 고민 없음.
    """
    out = [w for w in (worries or []) if w]
    need = 3 if product_id == "topic_19800" else (1 if product_id == "topic_9900" else 0)
    if need <= 0 or len(out) >= need:
        return out[:3]
    cands = list((getattr(latpeed, "SUGGESTED", {}) or {}).get(topic) or [])
    if not cands:
        try:
            cands = [config.TOPICS[topic]["sample_question"]]
        except Exception:
            cands = []
    cleaned = []
    for c in cands:
        c = latpeed._clean_worry(c)
        if c and c not in cleaned:
            cleaned.append(c)
    for c in cleaned:                      # 1차: 손님 고민과 겹치지 않는 대표 고민
        if len(out) >= need:
            break
        if c in out or any(latpeed._q_overlap(c, w) for w in out):
            continue
        out.append(c)
    for c in cleaned:                      # 2차: 자리가 모자라면 겹침을 풀고 채운다
        if len(out) >= need:
            break
        if c not in out:
            out.append(c)
    return out[:3]


def price_for(product_id: str) -> int:
    return int(SMARTSTORE_PRICES[product_id])


DEFAULT_QUERY_CHUNK = 30          # dispatch 30건 제한과 같은 배치 크기
MAX_LAST_CHANGED_PAGES = 20       # more 페이지 무한 반복 방지
DISPATCH_DELIVERY_METHOD = "NOTHING"   # 배송없음(디지털 콘텐츠)

# v3 — 조용히 멈추지 않게 하는 시간 기준
API_FAILURE_ALERT_S = 180         # 네이버 API 연결이 이만큼(3분) 넘게 실패하면 운영 알림
DISPATCH_PENDING_ALERT_S = 180    # 메일은 갔는데 dispatch 가 이만큼(3분) 안 끝나면 운영 알림
MAX_POLL_WINDOW = timedelta(hours=24)   # last-changed 조회 최대 범위(공식) — 꺼졌다 켜지면 하루 단위 분할
WINDOW_OVERLAP = timedelta(minutes=2)   # 창 사이 2분 겹침(중복은 productOrderId 멱등으로 흡수)
MAX_POLL_WINDOWS = 400            # 400일 넘는 공백 방어(무한 반복 금지)


# ---------------------------------------------------------------------------
# 예외
# ---------------------------------------------------------------------------
class CommerceApiError(Exception):
    """커머스 API 오류. 재시도 후에도 실패하면 retryable=True 로 올라온다."""

    def __init__(self, code: str, message: str = "", status: int | None = None, retryable: bool = False):
        super().__init__(code)
        self.code = str(code)
        self.message = str(message or "")
        self.status = status
        self.retryable = bool(retryable)


class TransportError(CommerceApiError):
    """네트워크 수준 오류(타임아웃·DNS·연결 실패)."""


# v1 이름 유지: 고객 입력·상품 검증이 '짐작하지 않고' 멈추는 사유코드
MemoError = input_parser.InputParseError


# ---------------------------------------------------------------------------
# 공통 헬퍼
# ---------------------------------------------------------------------------
def iso3_kst(dt: datetime) -> str:
    """ISO 8601 밀리초 3자리 + 타임존 (예 2026-12-29T09:01:12.000+09:00)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=KST)
    dt = dt.astimezone(KST)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.") + f"{dt.microsecond // 1000:03d}+09:00"


def utc_iso(dt: datetime) -> str:
    """orders.created_at/paid_at 등 장부용 시각 — checkout `db.now_iso()` 와 같은 형식(UTC·초)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=KST)
    return dt.astimezone(UTC).isoformat(timespec="seconds")


def parse_iso_dt(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=KST)
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=KST)


def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return "(없음)"
    local, domain = email.split("@", 1)
    head = local[:1] if local else ""
    parts = domain.split(".")
    d0 = parts[0][:1] if parts and parts[0] else ""
    tld = parts[-1] if len(parts) > 1 else ""
    return f"{head}***@{d0}***.{tld}"


def mask_order_id(po_id) -> str:
    s = str(po_id or "")
    return "…" + s[-4:] if len(s) > 4 else s


_EMAIL_LIKE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_PHONE_LIKE = re.compile(r"\b01\d[-\s]?\d{3,4}[-\s]?\d{4}\b")


def scrub_text(text, limit: int = 200) -> str:
    """로그·이벤트용 문자열에서 이메일·전화번호를 지운다."""
    s = str(text or "")
    s = _EMAIL_LIKE.sub("<email>", s)
    s = _PHONE_LIKE.sub("<phone>", s)
    return s[:limit]


def payment_id_for(po_id: str) -> str:
    """orders.payment_id — 네이버 주문번호 원문 대신 짧은 비가역 표식(알림·로그에 노출됨)."""
    return PAYMENT_ID_PREFIX + hashlib.sha256(("smartstore:" + str(po_id)).encode("utf-8")).hexdigest()[:16]


def idempotency_key_for(po_id: str) -> str:
    """orders.idempotency_key — 네이버 productOrderId 가 중복 방지 열쇠다."""
    return IDEMPOTENCY_PREFIX + str(po_id)


# ---------------------------------------------------------------------------
# OAuth 토큰 — 전자서명(bcrypt → base64) + 캐시
# ---------------------------------------------------------------------------
def build_token_form(client_id: str, client_secret: str, timestamp_ms) -> dict:
    """인증 토큰 발급 요청 form(body). Naver 커머스 API '전자서명' 규격."""
    if bcrypt is None:
        raise CommerceApiError("BCRYPT_MISSING", "bcrypt 패키지가 필요합니다(pip install bcrypt)")
    ts = str(timestamp_ms)
    password = f"{client_id}_{ts}".encode("utf-8")
    try:
        hashed = bcrypt.hashpw(password, str(client_secret).encode("utf-8"))
    except Exception:
        # 시크릿 값은 절대 메시지에 넣지 않는다.
        raise CommerceApiError("TOKEN_SIGN_INVALID", "client_secret 형식이 bcrypt salt 가 아닙니다")
    sign = base64.b64encode(hashed).decode("ascii")
    return {
        "client_id": client_id,
        "timestamp": ts,
        "client_secret_sign": sign,
        "grant_type": "client_credentials",
        "type": "SELF",
    }


def urllib_transport(method: str, url: str, *, params=None, form=None, json_body=None,
                     headers=None, timeout: int = 20):
    """기본 HTTP 전송(프로덕션용). 반환 (status:int, body:dict). 네트워크 오류는 TransportError."""
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    data = None
    hdrs = dict(headers or {})
    hdrs.setdefault("User-Agent", "paljagyeol-smartstore/2.0")
    if form is not None:
        data = urllib.parse.urlencode(form).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
    elif json_body is not None:
        data = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, method=method.upper(), headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace")
            status = int(getattr(r, "status", 200))
    except urllib.error.HTTPError as e:
        try:
            raw = e.read().decode("utf-8", "replace")
        except Exception:
            raw = ""
        status = int(e.code)
    except Exception as e:  # 타임아웃·연결 실패 등
        raise TransportError("NETWORK_ERROR", type(e).__name__, retryable=True)
    try:
        body = json.loads(raw) if raw else {}
    except Exception:
        body = {"raw": raw[:500]}
    return status, body


def _error_code(body) -> str | None:
    if isinstance(body, dict):
        code = body.get("code")
        if isinstance(code, str) and code:
            return code
        err = body.get("error")
        if isinstance(err, dict):
            c = err.get("code") or err.get("errorCode")
            if c:
                return str(c)
        elif isinstance(err, str) and err:
            return err
    return None


def _sleep_backoff(sleep_fn, backoff, attempt_index: int) -> None:
    if not backoff:
        return
    delay = backoff[min(attempt_index, len(backoff) - 1)]
    sleep_fn(delay)


class TokenManager:
    """OAuth 토큰 캐시. 유효 3시간 · 남은 시간 30분 미만이면 재발급 · 401 GW.AUTHN 시 force 재발급."""

    def __init__(self, client_id: str, client_secret: str, transport, *,
                 now_fn=None, sleep_fn=time.sleep, refresh_margin_s: int = 1800,
                 token_url: str = NAVER_TOKEN_URL, max_attempts: int = 3,
                 rate_limit_sleep: float = 1.0, server_backoff=(0.5, 1.0, 2.0)):
        self.client_id = client_id
        self.client_secret = client_secret
        self.transport = transport
        self.now_fn = now_fn or (lambda: datetime.now(KST))
        self.sleep_fn = sleep_fn
        self.refresh_margin_s = refresh_margin_s
        self.token_url = token_url
        self.max_attempts = max(1, int(max_attempts))
        self.rate_limit_sleep = rate_limit_sleep
        self.server_backoff = tuple(server_backoff)
        self._token = None
        self._expires_at = 0.0

    def invalidate(self) -> None:
        self._token = None
        self._expires_at = 0.0

    def _now_dt(self) -> datetime:
        dt = self.now_fn()
        return dt if dt.tzinfo else dt.replace(tzinfo=KST)

    def get_token(self, force: bool = False) -> str:
        now_ts = self._now_dt().timestamp()
        if not force and self._token and now_ts < (self._expires_at - self.refresh_margin_s):
            return self._token
        ts_ms = int(now_ts * 1000)
        form = build_token_form(self.client_id, self.client_secret, ts_ms)
        attempt = 0
        while True:
            attempt += 1
            try:
                status, body = self.transport(
                    "POST", self.token_url, form=form,
                    headers={"Accept": "application/json"},
                )
            except CommerceApiError as e:
                if attempt >= self.max_attempts:
                    raise
                _sleep_backoff(self.sleep_fn, self.server_backoff, attempt - 1)
                continue
            if status == 200 and isinstance(body, dict) and body.get("access_token"):
                self._token = str(body["access_token"])
                try:
                    expires_in = int(body.get("expires_in") or 10800)
                except Exception:
                    expires_in = 10800
                self._expires_at = now_ts + max(60, expires_in)
                return self._token
            code = _error_code(body) or f"HTTP_{status}"
            if status == 429 and attempt < self.max_attempts:
                self.sleep_fn(self.rate_limit_sleep)
                continue
            if status >= 500 and attempt < self.max_attempts:
                _sleep_backoff(self.sleep_fn, self.server_backoff, attempt - 1)
                continue
            raise CommerceApiError(code, "token 발급 실패", status=status,
                                   retryable=(status == 429 or status >= 500))


class CommerceApi:
    """네이버 커머스 API 클라이언트(토큰·재시도·429/5xx/401 안전성 포함)."""

    def __init__(self, tokens: TokenManager, transport, *, base_url: str = NAVER_API_BASE,
                 sleep_fn=time.sleep, max_attempts: int = 3, rate_limit_sleep: float = 1.0,
                 server_backoff=(0.5, 1.0, 2.0), query_chunk: int = DEFAULT_QUERY_CHUNK,
                 now_fn=None):
        self.tokens = tokens
        self.transport = transport
        self.base_url = base_url.rstrip("/")
        self.sleep_fn = sleep_fn
        self.max_attempts = max(1, int(max_attempts))
        self.rate_limit_sleep = rate_limit_sleep
        self.server_backoff = tuple(server_backoff)
        self.query_chunk = max(1, int(query_chunk))
        self.now_fn = now_fn or (lambda: datetime.now(KST))

    def _call(self, method: str, path: str, *, params=None, json_body=None, auth: bool = True):
        attempt = 0
        refreshed = False
        while True:
            attempt += 1
            headers = {"Accept": "application/json"}
            if auth:
                headers["Authorization"] = "Bearer " + self.tokens.get_token()
            try:
                status, body = self.transport(
                    method, self.base_url + path,
                    params=params, json_body=json_body, headers=headers,
                )
            except TransportError:
                if attempt >= self.max_attempts:
                    raise
                _sleep_backoff(self.sleep_fn, self.server_backoff, attempt - 1)
                continue
            if 200 <= status < 300:
                return body if isinstance(body, dict) else {}

            code = _error_code(body) or f"HTTP_{status}"

            # 401 GW.AUTHN → 토큰 재발급 후 딱 1회 재시도
            if status == 401 and auth and not refreshed:
                self.tokens.invalidate()
                refreshed = True
                attempt -= 1
                continue

            if status == 429:
                if attempt >= self.max_attempts:
                    raise CommerceApiError(code, "rate limited", status=429, retryable=True)
                self.sleep_fn(self.rate_limit_sleep)
                continue

            if status >= 500:
                if attempt >= self.max_attempts:
                    raise CommerceApiError(code, "server error", status=status, retryable=True)
                _sleep_backoff(self.sleep_fn, self.server_backoff, attempt - 1)
                continue

            # 400/403 등은 재시도해도 같으므로 즉시 실패
            raise CommerceApiError(code, "", status=status, retryable=False)

    # ------------------------------------------------------------------ API
    def get_last_changed_statuses(self, last_changed_from, last_changed_to,
                                  limit_count: int = 300) -> list[dict]:
        """변경된 상품 주문 내역 조회 — more 페이지를 끝까지 따라간다."""
        frm = iso3_kst(last_changed_from) if isinstance(last_changed_from, datetime) else str(last_changed_from)
        to = iso3_kst(last_changed_to) if isinstance(last_changed_to, datetime) else str(last_changed_to)
        out: list[dict] = []
        more_from = None
        more_seq = None
        for _page in range(MAX_LAST_CHANGED_PAGES):
            params = {
                "lastChangedFrom": more_from or frm,
                "lastChangedTo": to,
                "limitCount": int(limit_count),
            }
            if more_seq:
                params["moreSequence"] = more_seq
            body = self._call("GET", PATH_LAST_CHANGED, params=params)
            data = body.get("data") or {}
            rows = data.get("lastChangeStatuses") or []
            if isinstance(rows, list):
                out.extend(r for r in rows if isinstance(r, dict))
            more = data.get("more") or body.get("more") or {}
            if not isinstance(more, dict):
                more = {}
            nf, ns = more.get("moreFrom"), more.get("moreSequence")
            if not nf or not ns or not rows:
                break
            more_from, more_seq = nf, ns
        return out

    def query_product_orders(self, product_order_ids) -> list[dict]:
        """상품 주문 상세 내역 조회 — 30건씩 나눠 호출 후 평탄화한 dict 목록 반환."""
        ids = list(dict.fromkeys(str(x) for x in product_order_ids if x))
        out: list[dict] = []
        for i in range(0, len(ids), self.query_chunk):
            chunk = ids[i:i + self.query_chunk]
            body = self._call("POST", PATH_QUERY, json_body={"productOrderIds": chunk})
            items = body.get("data") or []
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        out.append(flatten_order_detail(item))
        return out

    def dispatch_product_order(self, product_order_id: str, dispatch_dt: datetime | None = None) -> dict:
        """발송처리(deliveryMethod=NOTHING). 호출자가 '메일 발송 성공 후'에만 부른다."""
        if dispatch_dt is None:
            now = self.now_fn()
            dispatch_dt = (now if now.tzinfo else now.replace(tzinfo=KST)) - timedelta(seconds=3)
        payload = {
            "dispatchProductOrders": [{
                "productOrderId": str(product_order_id),
                "deliveryMethod": DISPATCH_DELIVERY_METHOD,
                "dispatchDate": iso3_kst(dispatch_dt),
            }]
        }
        body = self._call("POST", PATH_DISPATCH, json_body=payload)
        data = body.get("data") or {}
        ok_ids = [str(x) for x in (data.get("successProductOrderIds") or [])]
        fails = data.get("failProductOrderInfos") or []
        fail = None
        if isinstance(fails, list):
            for f in fails:
                if isinstance(f, dict) and str(f.get("productOrderId")) == str(product_order_id):
                    fail = f
                    break
        if str(product_order_id) in ok_ids and fail is None:
            return {"success": True, "fail_code": None, "fail_message": None}
        if fail is not None:
            return {"success": False, "fail_code": str(fail.get("code") or ""),
                    "fail_message": str(fail.get("message") or "")}
        # 성공 목록에도 실패 목록에도 없으면 성공으로 단정하지 않는다.
        return {"success": False, "fail_code": _error_code(body) or "DISPATCH_NO_RESULT",
                "fail_message": str(body.get("message") or "")[:120]}


def flatten_order_detail(item: dict) -> dict:
    """product-orders/query 응답 항목({order, productOrder}) → 평탄화 dict."""
    if not isinstance(item, dict):
        return {}
    po = item.get("productOrder") if isinstance(item.get("productOrder"), dict) else None
    od = item.get("order") if isinstance(item.get("order"), dict) else None
    flat = dict(item)
    if po is not None:
        flat.update(po)
        flat["_order"] = od or {}
        if od:
            for key in ("orderId", "orderDate", "paymentDate", "ordererName", "ordererTel"):
                if flat.get(key) in (None, "") and od.get(key) is not None:
                    flat[key] = od.get(key)
    return flat


def _is_already_dispatched(fail_code: str, fail_message: str = "") -> bool:
    s = f"{fail_code or ''} {fail_message or ''}".upper()
    return ("ALREADY" in s) or ("DUPLICATE" in s) or ("이미" in s and "발송" in s)


_CANCELED_STATUSES = {
    "CANCEL_REQUESTED", "CANCELED", "CANCELLED", "CANCEL_DONE", "CANCEL_REQUEST",
    "RETURN_REQUESTED", "RETURN_DONE", "RETURN_COMPLETED",
    "EXCHANGE_REQUESTED", "EXCHANGE_DONE", "EXCHANGE_COMPLETED",
}


def order_is_canceled_or_claimed(po: dict) -> bool:
    """발송 직전 재확인용 — 손님이 취소·반품·교환을 걸었거나 클레임이 붙었는가.

    productOrderStatus 가 CANCELED/CANCEL_REQUESTED 등이거나 claimStatus 가 비어 있지 않으면 True.
    """
    if not isinstance(po, dict):
        return False
    claim = str(po.get("claimStatus") or "").strip().upper()
    if claim:
        return True
    status = str(po.get("productOrderStatus") or "").strip().upper()
    if status in _CANCELED_STATUSES:
        return True
    return ("CANCEL" in status) or ("RETURN" in status) or ("EXCHANGE" in status)


# ---------------------------------------------------------------------------
# 주문 필드 — paypal._fields / latpeed._order_from_draft 와 같은 orders 스키마 모양
# ---------------------------------------------------------------------------
def build_draft_body(product_id: str, topic: str, f: dict) -> dict:
    b = f["birth"]
    return {
        "productId": product_id,
        "topic": topic,
        "name": f.get("name"),
        "birth": {"y": b["y"], "m": b["m"], "d": b["d"]},
        "lunar": b["calendar"] == "lunar",
        "leap": bool(b["leap"]),
        "time": f.get("time"),
        "unknownTime": bool(f.get("unknownTime")),
        "city": f.get("city") or "서울",
        "gender": f.get("gender") or ("female" if product_id == "newyear_990" else None),
        "worries": f.get("worries") or [],
        "statusLabel": f.get("status"),
        "babyStatus": f.get("status") if topic == "baby" else None,
    }


def build_order_fields(*, po_id: str, product_id: str, product: dict, topic: str,
                       birth_out: dict, status_label, questions: list,
                       email: str, name, amount: int, paid_at: str, now_iso: str) -> dict:
    """주문 1건 → checkout.db `orders` 행 필드(paypal.py `_fields` 와 같은 모양).

    - utm_source='smartstore' 로 체크아웃·PayPal·래피드 주문과 한 표에 들어간다.
    - idempotency_key='smartstore:<productOrderId>' — 네이버 주문번호가 중복 방지 열쇠.
    - pdf_status/screen_status/email_status 는 'none' 에서 시작한다. 생성·메일은 이 폴러가
      하므로(기존 체크아웃 워커의 queued 목록을 건드리지 않는다) 스스로 ready/sent 로 올린다.
    """
    canonical = {
        "source": SMARTSTORE_UTM_SOURCE, "productOrderId": str(po_id), "productId": product_id,
        "amount": int(amount), "topic": topic, "birth": birth_out, "name": name,
        "statusLabel": status_label, "questions": questions,
    }
    payload_hash = hashlib.sha256(
        json.dumps(canonical, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    return {
        "order_token": secrets.token_urlsafe(24),
        "payment_id": payment_id_for(po_id),
        "idempotency_key": idempotency_key_for(po_id),
        "payload_hash": payload_hash,
        "product_id": product_id,
        "product_name": product["name"],
        "amount": int(amount),
        "currency": "KRW",
        "status": "paid",
        "requested_pay_method": "smartstore",
        "paid_method": "smartstore",
        "topic": topic,
        "entry_channel": "direct",
        "utm_source": SMARTSTORE_UTM_SOURCE,
        "utm_campaign": product_id,
        "referrer_host": None,
        "customer_name": name,
        "birth_json": json.dumps(birth_out, ensure_ascii=False),
        "status_label": status_label,
        "questions_json": json.dumps(questions, ensure_ascii=False),
        "answers_json": None,
        "deliverable_type": product["deliverable"],
        "pdf_status": "none",
        "screen_status": "none",
        "email_to": email,
        "email_status": "none",
        "created_at": now_iso,
        "updated_at": now_iso,
        "paid_at": paid_at,
    }


def resolve_status_label(topic: str, raw):
    """상황 원문 → 사이트 상태 라벨. 정확·부분 일치(사이트와 같은 말) + 기존 상품 예시 별칭."""
    if not raw:
        return None
    label = latpeed._status_label_for(topic, raw)
    if label:
        return label
    c = input_parser._compact(raw)
    if not c:
        return None
    for t, alias, lab in input_parser._status_aliases_any():
        if t != topic:
            continue
        ca = input_parser._compact(alias)
        if ca and (ca == c or ca in c):
            return lab
    return None


def validate_customer_input(f: dict, product_id: str, topic: str) -> dict:
    """상품별 필수 항목·갈래 검증(읽기와 분리 — input_parser 는 값만 돌려준다).

    v5: 고민마다 사이트 WQ.read 검사(위기·안전 고민 → CRISIS_WORRY · 사람 확인 필수)를
        가장 먼저 돌리고, 성별이 없으면 GENDER_MISSING(안내 문구 포함), 프리미엄 쉼표 세 덩이는
        방어적으로 한 번 더 나눈다. 이름은 선택 · 도시가 없으면 '서울' · 고민이 모자라면 대표 고민으로 채움.
    v6: 그 검사를 3범주(help·harm·loss, wq_stop_extra.stop_kind)만으로 좁혔다.
    """
    if product_id == "newyear_990":
        out = dict(f)
        out.update({"gender": None, "city": None, "status": None,
                    "worries": [], "topic_in_memo": None, "option_topic": None})
        return out
    out = dict(f)
    # v6 ① — 손님이 적은 고민마다 3범주(help·harm·loss) 검사. 걸리면 책을 만들지 않고 멈춤.
    #   (자동으로 채우는 기본 고민은 손님 글이 아니므로 검사하지 않는다 — 검사 뒤에 채운다)
    crisis = crisis_worry_for(out.get("worries"))
    if crisis:
        exc = MemoError(CRISIS_WORRY_REASON, f"wq_out={crisis['out']}")
        exc.wq_out = crisis["out"]
        exc.wq_say = crisis["say"]
        exc.wq_tip = crisis["tip"]
        raise exc
    if out.get("city") is None:
        out["city"] = "서울"
    if not out.get("gender"):
        raise MemoError("GENDER_MISSING")
    if not out.get("status"):
        raise MemoError("STATUS_MISSING")
    if resolve_status_label(topic, out.get("status")) is None:
        raise MemoError("STATUS_UNRECOGNIZED")
    if out.get("option_topic") and out["option_topic"] != topic:
        raise MemoError("TOPIC_MISMATCH", f"option={out.get('option_topic')} code={topic}")
    if out.get("topic_in_memo") and out["topic_in_memo"] != topic:
        raise MemoError("TOPIC_MISMATCH", f"memo={out.get('topic_in_memo')} code={topic}")
    # v5 ④ — 프리미엄(19,800원)은 물음표 없이 쉼표로 정확히 세 덩이인 고민을 한 번 더 나눈다(방어)
    if product_id == "topic_19800":
        split = []
        for w in out.get("worries") or []:
            split.extend(input_parser._split_worry_parts(w, premium3=True))
        out["worries"] = split
    # v4 — 고민이 비지거나 3개보다 적어도 멈추지 않고 그 주제의 대표 기본 고민으로 채워 진행
    out["worries"] = fill_default_worries(topic, product_id, out.get("worries"))
    return out


# ---------------------------------------------------------------------------
# 폴러 상태표 — checkout.db(단일 파일) 안. 주문 장부는 orders 표 하나뿐이다.
# ---------------------------------------------------------------------------
STATE_SCHEMA = """
CREATE TABLE IF NOT EXISTS smartstore_state (
    product_order_id TEXT PRIMARY KEY,     -- 네이버 productOrderId (중복 방지 열쇠)
    order_id TEXT,                         -- 네이버 orderId(한 주문에 상품 2개 판별용)
    seller_product_code TEXT,
    product_id TEXT,
    topic TEXT,
    stage TEXT NOT NULL,                   -- detected|parsed|generated|mailed|dispatched|needs_attention
    reason TEXT,
    order_token TEXT,                      -- orders.order_token (파싱 성공 시 연결)
    email_masked TEXT,
    meta_json TEXT,                        -- 비민감 메타(보고용)
    attempts INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    sent_at TEXT,
    dispatched_at TEXT
);
CREATE TABLE IF NOT EXISTS smartstore_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_order_id TEXT,
    event TEXT NOT NULL,
    detail_json TEXT,
    at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_smartstore_events_po ON smartstore_events(product_order_id);
CREATE INDEX IF NOT EXISTS idx_smartstore_state_stage ON smartstore_state(stage);
"""

_STATE_COLS = {
    "order_id", "seller_product_code", "product_id", "topic", "stage", "reason",
    "order_token", "email_masked", "meta_json", "attempts", "updated_at",
    "sent_at", "dispatched_at",
}


class SmartstoreStore:
    """checkout.db 안의 폴러 상태표(smartstore_state/events) + meta 커서.

    주문 자체(주문번호·토큰·생년월일·질문·이메일…)는 checkout.db.orders 에만 둔다.
    이 표에는 마스킹된 이메일만 들어간다(원문·메모 원문 저장 안 함).
    """

    def __init__(self, db_path, now_fn=None):
        self.path = pathlib.Path(db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._now_fn = now_fn or (lambda: datetime.now(KST))
        # orders 표·events·meta 가 있는 바로 그 checkout.db 를 초기화(마이그레이션 포함)
        checkout_db.init_db(str(self.path))
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass
        c = checkout_db._conn()
        try:
            c.executescript(STATE_SCHEMA)
            c.commit()
        finally:
            c.close()

    def _now(self):
        return utc_iso(self._now_fn())

    # ---------------------------------------------------------------- state
    def get(self, product_order_id: str):
        c = checkout_db._conn()
        try:
            r = c.execute("SELECT * FROM smartstore_state WHERE product_order_id=?",
                          (str(product_order_id),)).fetchone()
            return dict(r) if r else None
        finally:
            c.close()

    def insert_detected(self, product_order_id: str, order_id: str | None = None) -> bool:
        """새 productOrderId 만 INSERT. 이미 있으면 False(중복)."""
        now = self._now()
        c = checkout_db._conn()
        try:
            cur = c.execute(
                "INSERT OR IGNORE INTO smartstore_state(product_order_id, order_id, stage, created_at, updated_at)"
                " VALUES(?,?,?,?,?)",
                (str(product_order_id), order_id, "detected", now, now),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()

    def update(self, product_order_id: str, **kw):
        if not kw:
            return
        bad = [k for k in kw if k not in _STATE_COLS]
        if bad:
            raise ValueError(f"unknown column(s): {bad}")
        kw.setdefault("updated_at", self._now())
        cols = ", ".join(f"{k}=?" for k in kw)
        c = checkout_db._conn()
        try:
            c.execute(f"UPDATE smartstore_state SET {cols} WHERE product_order_id=?",
                      (*kw.values(), str(product_order_id)))
            c.commit()
        finally:
            c.close()

    def list_by_stage(self, stages, limit: int = 100):
        stages = list(stages)
        if not stages:
            return []
        ph = ",".join("?" for _ in stages)
        c = checkout_db._conn()
        try:
            rows = c.execute(
                f"SELECT * FROM smartstore_state WHERE stage IN ({ph})"
                " ORDER BY created_at ASC, product_order_id ASC LIMIT ?",
                (*stages, int(limit)),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            c.close()

    def order_id_groups(self) -> dict:
        """order_id → {productOrderId…} — 한 주문에 상품이 2개 이상인지 판별용."""
        c = checkout_db._conn()
        try:
            out: dict[str, set] = {}
            for r in c.execute("SELECT order_id, product_order_id FROM smartstore_state "
                               "WHERE order_id IS NOT NULL AND order_id<>''").fetchall():
                out.setdefault(str(r["order_id"]), set()).add(str(r["product_order_id"]))
            return out
        finally:
            c.close()

    def count_all(self) -> int:
        c = checkout_db._conn()
        try:
            return int(c.execute("SELECT COUNT(*) FROM smartstore_state").fetchone()[0])
        finally:
            c.close()

    # ---------------------------------------------------------------- events
    def add_event(self, product_order_id, event: str, detail=None):
        c = checkout_db._conn()
        try:
            c.execute(
                "INSERT INTO smartstore_events(product_order_id, event, detail_json, at) VALUES(?,?,?,?)",
                (str(product_order_id) if product_order_id else None, event,
                 json.dumps(detail or {}, ensure_ascii=False), self._now()),
            )
            c.commit()
        finally:
            c.close()

    def list_events(self, product_order_id=None):
        c = checkout_db._conn()
        try:
            if product_order_id:
                rows = c.execute("SELECT * FROM smartstore_events WHERE product_order_id=? ORDER BY id ASC",
                                 (str(product_order_id),)).fetchall()
            else:
                rows = c.execute("SELECT * FROM smartstore_events ORDER BY id ASC").fetchall()
            return [dict(r) for r in rows]
        finally:
            c.close()

    def has_event(self, product_order_id, event: str) -> bool:
        c = checkout_db._conn()
        try:
            r = c.execute(
                "SELECT 1 FROM smartstore_events WHERE product_order_id=? AND event=? LIMIT 1",
                (str(product_order_id), str(event))).fetchone()
            return r is not None
        finally:
            c.close()

    # ---------------------------------------------------------------- cursor (meta 재사용)
    def get_cursor(self):
        return parse_iso_dt(checkout_db.meta_get(CURSOR_META_KEY))

    def set_cursor(self, dt: datetime):
        checkout_db.meta_set(CURSOR_META_KEY, iso3_kst(dt))


# ---------------------------------------------------------------------------
# 폴러 · 상태머신
# ---------------------------------------------------------------------------
class SmartstorePoller:
    """스마트스토어 주문 폴링 + 자동발송 상태머신 (v3 — orders 표 단일 장부 · 옵션 우선 · 주문별 격리).

    단계: detected → parsed → generated → mailed → dispatched
          (어느 단계든 실패·누락·오타·수량이상·갈래불일치·주제미선택·취소 → needs_attention + 즉시 알림)
    """

    def __init__(self, db_path, *, client_id: str, client_secret: str,
                 transport=None, api: CommerceApi | None = None,
                 render_pdf=None, build_screen=None,
                 pdf_dir=None, now_fn=None, sleep_fn=time.sleep,
                 poll_interval_s: float = 60.0, initial_lookback_minutes: int = 2,
                 mail_retry_intervals=(1.0, 5.0, 15.0),
                 max_api_attempts: int = 3, rate_limit_sleep: float = 1.0,
                 server_backoff=(0.5, 1.0, 2.0),
                 alert_fn=None, logger=None,
                 deliver_fn=None):
        self.now_fn = now_fn or (lambda: datetime.now(KST))
        self.sleep_fn = sleep_fn
        self.poll_interval_s = float(poll_interval_s)
        self.initial_lookback_minutes = max(0, int(initial_lookback_minutes))
        self.mail_retry_intervals = tuple(float(x) for x in mail_retry_intervals)
        self.alert_fn = alert_fn
        self.log = logger or logging.getLogger("smartstore-poller")

        self.store = SmartstoreStore(db_path, now_fn=self.now_fn)
        self.pdf_dir = pathlib.Path(pdf_dir) if pdf_dir else (config.DATA_DIR / "pdfs")
        self.pdf_dir.mkdir(parents=True, exist_ok=True)

        if api is None:
            self.transport = transport or urllib_transport
            self.tokens = TokenManager(
                client_id, client_secret, self.transport, now_fn=self.now_fn,
                sleep_fn=self.sleep_fn, max_attempts=max_api_attempts,
                rate_limit_sleep=rate_limit_sleep, server_backoff=server_backoff,
            )
            self.api = CommerceApi(
                self.tokens, self.transport, sleep_fn=self.sleep_fn,
                max_attempts=max_api_attempts, rate_limit_sleep=rate_limit_sleep,
                server_backoff=server_backoff, now_fn=self.now_fn,
            )
        else:
            self.api = api
            self.transport = getattr(api, "transport", transport)

        self.render_pdf = render_pdf or pdfgen.render_for_order
        self.build_screen = build_screen or pdfgen.build_screen_data
        self.deliver = deliver_fn or delivery.deliver   # checkout 메일 파이프라인 재사용

        self.counters = {
            "gen_calls": 0, "mail_calls": 0, "mail_sent": 0,
            "dispatch_calls": 0, "duplicate_skips": 0, "needs_attention": 0,
        }
        self._groups: dict = {}
        # v3 — API 연속 실패 / dispatch 미완료 추적 (3분 이상이면 운영 알림 1회)
        self._api_fail_since: datetime | None = None
        self._api_fail_alerted: bool = False

    def close(self):
        """연결을 오래 들고 있지 않는다 — 상태표 접근은 호출마다 checkout_db._conn() 을 연다."""
        return None

    # ------------------------------------------------------------- 시간/로그
    def _now(self) -> datetime:
        dt = self.now_fn()
        return dt if dt.tzinfo else dt.replace(tzinfo=KST)

    def _iso(self, dt: datetime | None = None) -> str:
        return iso3_kst(dt or self._now())

    def _utc_now(self) -> str:
        return utc_iso(self._now())

    def _log(self, event: str, **fields):
        safe = {k: (scrub_text(v, 80) if isinstance(v, str) else v) for k, v in fields.items()}
        try:
            self.log.info("%s %s", event, json.dumps(safe, ensure_ascii=False, default=str))
        except Exception:
            pass

    def _alert(self, po_id, code: str, note: str = "", *, product_id=None, amount=None, extra=None):
        """멈춘 주문 알림 — 발견한 그 자리(같은 폴링 사이클)에서 즉시 발동한다.

        v4: 멈춘 사유에 1:1 손님 안내 문구(customer_reply_template)를 함께 붙인다.
        v5: 위기·안전 고민(CRISIS_WORRY)은 자동 문구를 붙이지 않고, 사람이 직접 보낼 109 안내
            문구(human_reply_template)와 사람 확인 필수 표시를 알림에만 붙인다.
        v6: human_reply_template·human_reply_note 를 3범주(help·harm·loss)별로 고른다 —
            help 109 / harm 112·1366·117·1350 / loss 위로+고민 바꾸기. 자동 문구는 여전히 없다.
        """
        payload = {
            "product_order_id_masked": mask_order_id(po_id),
            "reason": code,
            "note": scrub_text(note, 120),
            "at": self._iso(),
            "product_id": product_id,
            "amount": amount,
        }
        if extra:
            payload.update(extra)
        if str(code) == CRISIS_WORRY_REASON:
            # 사람 확인 필수 — 자동 문구(customer_reply_template) 없음.
            # v6: wq_out(help|harm|loss)에 맞는 안내문을 고른다.
            cat = str(payload.get("wq_out") or "help")
            if cat not in CRISIS_CATEGORIES:
                cat = "help"
            payload["human_reply_category"] = cat
            payload["human_review_required"] = True
            payload["human_reply_template"] = CRISIS_HUMAN_REPLY_TEXTS[cat]
            payload["human_reply_note"] = CRISIS_HUMAN_REPLY_NOTES[cat]
        reply = customer_reply_for(code)
        if reply:
            payload["customer_reply_kind"] = reply["kind"]
            payload["customer_reply_template"] = reply["text"]
            payload["customer_reply_privacy_note"] = reply["privacy_note"]
        if self.alert_fn:
            try:
                self.alert_fn(payload)
            except Exception:
                pass
            return
        self._notify_operator(payload)

    def _notify_operator(self, payload: dict):
        """기존 운영 알림 훅(OPERATOR_ALERT_WEBHOOK · 디스코드 웹훅) 재사용 — 개인정보 0."""
        try:
            msg = f"[{payload['reason']}] 주문 {payload['product_order_id_masked']}"
            if payload.get("note"):
                msg += f" · {payload['note']}"
            if payload.get("human_review_required"):
                msg += " · 사람 확인 필수(자동 발송 금지)"
            if payload.get("wq_say"):
                msg += f"\n↪ 사이트 안내말: {payload['wq_say']}"
            if payload.get("human_reply_template"):
                msg += f"\n↪ 사람이 직접 보낼 문구(자동 발송 금지): {payload['human_reply_template']}"
            if payload.get("customer_reply_template"):
                msg += f"\n↪ 1:1 손님 안내: {payload['customer_reply_template']}"
            alerts.notify_operator(
                "smartstore_order_stopped", None, msg,
                {"productId": payload.get("product_id"), "amount": payload.get("amount"),
                 "customer_reply_kind": payload.get("customer_reply_kind"),
                 "customer_reply_template": payload.get("customer_reply_template"),
                 "customer_reply_privacy_note": payload.get("customer_reply_privacy_note"),
                 "wq_out": payload.get("wq_out"), "wq_say": payload.get("wq_say"),
                 "human_review_required": payload.get("human_review_required"),
                 "human_reply_category": payload.get("human_reply_category"),
                 "human_reply_template": payload.get("human_reply_template"),
                 "human_reply_note": payload.get("human_reply_note")},
            )
        except Exception:
            self._log("alert_failed", reason=payload.get("reason"))

    def _alert_system(self, code: str, note: str = ""):
        """주문 1건이 아닌 운영 알림(API 3분 실패 · dispatch 3분 미완료) — 개인정보 0."""
        payload = {
            "product_order_id_masked": None,
            "reason": code,
            "note": scrub_text(note, 120),
            "at": self._iso(),
            "product_id": None,
            "amount": None,
            "system": True,
        }
        if self.alert_fn:
            try:
                self.alert_fn(payload)
            except Exception:
                pass
            return
        try:
            msg = f"[{code}] {payload['note']}".strip()
            alerts.notify_operator("smartstore_poller_alert", None, msg, {"system": True})
        except Exception:
            self._log("alert_failed", reason=code)

    def _note_api_failure(self, code: str, stage: str):
        now = self._now()
        if self._api_fail_since is None:
            self._api_fail_since = now
        elapsed = (now - self._api_fail_since).total_seconds()
        if not self._api_fail_alerted and elapsed >= API_FAILURE_ALERT_S:
            self._api_fail_alerted = True
            safe_code = scrub_text(code, 60)
            self.store.add_event(None, "api_failure_alert", {
                "stage": stage, "code": safe_code, "elapsed_s": int(elapsed)})
            self._log("api_failure_alert", stage=stage, code=safe_code, elapsed_s=int(elapsed))
            self._alert_system("NAVER_API_UNAVAILABLE_3MIN",
                               f"stage={stage} code={safe_code} elapsed={int(elapsed)}s")

    def _note_api_success(self):
        if self._api_fail_since is not None or self._api_fail_alerted:
            self.store.add_event(None, "api_recovered", {})
        self._api_fail_since = None
        self._api_fail_alerted = False

    def _check_dispatch_overdue(self, now: datetime):
        """메일 성공 뒤 3분(180초) 넘게 dispatch 가 끝나지 않은 주문 → 운영 알림(주문당 1회)."""
        for row in self.store.list_by_stage(["mailed"], limit=500):
            po_id = row["product_order_id"]
            sent = parse_iso_dt(row.get("sent_at"))
            if sent is None:
                continue
            elapsed = (now - sent).total_seconds()
            if elapsed < DISPATCH_PENDING_ALERT_S:
                continue
            if self.store.has_event(po_id, "dispatch_pending_alert"):
                continue
            self.store.add_event(po_id, "dispatch_pending_alert", {"elapsed_s": int(elapsed)})
            self._log("dispatch_pending_alert", po=mask_order_id(po_id), elapsed_s=int(elapsed))
            self._alert_system("DISPATCH_PENDING_3MIN",
                               f"order={mask_order_id(po_id)} elapsed={int(elapsed)}s")

    # ------------------------------------------------------------- 폴링 1회
    def _poll_windows(self, start: datetime, now: datetime):
        """커서부터 현재까지 '하루(24h) 이하' 창으로 나눈다 — 꺼졌다 켜져도 누락 없이 따라잡는다."""
        out = []
        cur = start
        guard = 0
        span = MAX_POLL_WINDOW - timedelta(seconds=1)   # API 최대 24시간 — 1초 여유
        while cur < now and guard < MAX_POLL_WINDOWS:
            guard += 1
            end = min(now, cur + span)
            out.append((cur, end))
            if end >= now:
                break
            nxt = end - WINDOW_OVERLAP     # 2분 겹침(중복은 productOrderId 멱등으로 흡수)
            cur = nxt if nxt > cur else end + timedelta(seconds=1)
        return out

    def poll_once(self) -> dict:
        """1회 폴링: (24h 이하 창으로 나눠) last-changed → 신규 detected → 상세 query → 커서 저장 → 큐 처리."""
        now = self._now()
        cursor = self.store.get_cursor()
        if cursor is None:
            start = now - timedelta(minutes=self.initial_lookback_minutes)
        else:
            start = min(cursor, now) - timedelta(minutes=2)   # 중복 여유 2분
        if start >= now:
            start = now - timedelta(minutes=2)
        windows = self._poll_windows(start, now)

        all_events: list = []
        new_count = 0
        duplicates = 0
        details_by_id: dict = {}
        details_saved = 0
        windows_done = 0
        advanced_any = False

        for frm, to in windows:
            try:
                events = self.api.get_last_changed_statuses(frm, to, limit_count=300)
                self._note_api_success()
            except CommerceApiError as e:
                self._note_api_failure(e.code, "last_changed_statuses")
                self._log("last_changed_failed", code=e.code, status=e.status)
                return {"ok": False, "stage": "last_changed_statuses", "error": e.code,
                        "status": e.status, "cursor_advanced": advanced_any,
                        "windows": len(windows), "windows_done": windows_done}
            all_events.extend(events)

            for ev in events:
                if not is_new_payed_event(ev):
                    continue
                po_id = ev.get("productOrderId")
                if not po_id:
                    continue
                po_id = str(po_id)
                if self.store.insert_detected(po_id, order_id=ev.get("orderId")):
                    new_count += 1
                    self.store.add_event(po_id, "detected", {
                        "status": ev.get("productOrderStatus"),
                        "lastChangedType": ev.get("lastChangedType"),
                    })
                else:
                    duplicates += 1
                    self.counters["duplicate_skips"] += 1
                    existing = self.store.get(po_id) or {}
                    self.store.add_event(po_id, "duplicate_skipped", {"stage": existing.get("stage")})
                    self._log("duplicate_skipped", po=mask_order_id(po_id), stage=existing.get("stage"))

            # 상세 조회 — 아직 상세를 못 받은(detected) 주문 전부(이번 신규 + 이전에 실패한 건)
            waiting = self.store.list_by_stage(["detected"])
            if waiting:
                todo = [r["product_order_id"] for r in waiting]
                try:
                    details = self.api.query_product_orders(todo)
                    self._note_api_success()
                except CommerceApiError as e:
                    self._note_api_failure(e.code, "product_orders_query")
                    self._log("product_orders_query_failed", code=e.code, status=e.status)
                    return {"ok": False, "stage": "product_orders_query", "error": e.code,
                            "fetched": len(all_events), "new": new_count, "duplicates": duplicates,
                            "cursor_advanced": advanced_any, "windows": len(windows),
                            "windows_done": windows_done}
                for d in details:
                    dpo = str(d.get("productOrderId") or "")
                    if dpo:
                        details_by_id[dpo] = d
                        details_saved += 1
            # 이 창의 조회·상세가 모두 성공했을 때만 커서를 그 창 끝으로 전진시킨다(실패 시 다음 폴링 재조회)
            self.store.set_cursor(to)
            advanced_any = True
            windows_done += 1

        groups = self._order_groups(all_events)
        processed = self.process_queue(details_by_id, groups)
        self._check_dispatch_overdue(now)
        return {
            "ok": True, "fetched": len(all_events), "new": new_count, "duplicates": duplicates,
            "details_saved": details_saved, "processed": processed,
            "cursor": iso3_kst(now), "cursor_advanced": True,
            "windows": len(windows), "windows_done": windows_done,
        }

    def _order_groups(self, events) -> dict:
        """order_id → {productOrderId…}: 이번 이벤트 + 이미 본 상태표를 합쳐 한 주문에 상품 2개를 잡는다."""
        groups: dict = {}
        for ev in events or []:
            if not isinstance(ev, dict):
                continue
            oid, pid = ev.get("orderId"), ev.get("productOrderId")
            if oid and pid:
                groups.setdefault(str(oid), set()).add(str(pid))
        for oid, po_ids in self.store.order_id_groups().items():
            groups.setdefault(oid, set()).update(po_ids)
        self._groups = groups
        return groups

    # ------------------------------------------------------------- 큐 처리
    def process_queue(self, details_by_id=None, groups=None) -> list[dict]:
        details_by_id = details_by_id or {}
        groups = groups if groups is not None else self._order_groups([])
        # 이번 사이클에 처리할 주문 목록을 먼저 고정한다 — 처리 중 상태가 바뀐 주문을 같은
        # 사이클에서 또 집어 dispatch 를 두 번 시도하는 일을 막는다.
        queue_ids: list[str] = []
        seen: set[str] = set()
        for st in ("detected", "parsed", "generated"):
            for row in self.store.list_by_stage([st]):
                pid = row["product_order_id"]
                if pid not in seen:
                    seen.add(pid)
                    queue_ids.append(pid)
        # 메일 성공 후 발송처리만 남은 건 — 메일은 재발송하지 않고 dispatch 만 재시도
        for row in self.store.list_by_stage(["mailed"]):
            pid = row["product_order_id"]
            if pid not in seen:
                seen.add(pid)
                queue_ids.append(pid)
        # v3 — 주문 1건의 예상 못한 예외가 뒤 주문까지 막지 않도록 주문별로 격리한다.
        #   그 주문만 needs_attention + 즉시 알림, 나머지는 계속 정상 처리.
        results = []
        for pid in queue_ids:
            try:
                results.append(self._advance(pid, details_by_id.get(pid), groups))
            except Exception as e:
                err = f"{type(e).__name__}: {str(e)[:100]}"
                try:
                    res = self._fail(pid, "UNEXPECTED_ERROR", err)
                except Exception:
                    res = {"product_order_id": pid, "outcome": "blocked", "reason": "UNEXPECTED_ERROR"}
                results.append(res)
        return results

    def _advance(self, po_id: str, detail, groups) -> dict:
        for _ in range(6):
            row = self.store.get(po_id)
            if not row:
                return {"product_order_id": po_id, "outcome": "missing"}
            st = row["stage"]
            if st == "detected":
                if detail is None:
                    return {"product_order_id": po_id, "outcome": "waiting_detail"}
                res = self._step_parse(row, detail, groups)
                if res is not None:
                    return res
                continue
            if st == "parsed":
                res = self._step_generate(row)
                if res is not None:
                    return res
                continue
            if st == "generated":
                res = self._step_mail(row)
                if res is not None:
                    return res
                continue
            if st == "mailed":
                return self._step_dispatch(row)
            return {"product_order_id": po_id, "outcome": st, "reason": row.get("reason")}
        return {"product_order_id": po_id, "outcome": "loop_guard"}

    def _fail(self, po_id: str, code: str, note: str = "", *, product_id=None, amount=None,
              extra=None) -> dict:
        self.counters["needs_attention"] += 1
        safe_note = scrub_text(note, 120)
        self.store.update(po_id, stage="needs_attention", reason=code)
        self.store.add_event(po_id, "needs_attention", {"reason": code, "note": safe_note})
        self._log("needs_attention", po=mask_order_id(po_id), reason=code, note=safe_note)
        self._alert(po_id, code, safe_note, product_id=product_id, amount=amount, extra=extra)
        return {"product_order_id": po_id, "outcome": "blocked", "reason": code, "note": safe_note}

    # ---- 1단계: 필터·상품매핑·고객 입력 파싱·검증 --------------------------
    def _step_parse(self, row: dict, detail: dict, groups: dict):
        po_id = row["product_order_id"]
        po = detail if isinstance(detail, dict) else {}
        if not po:
            return self._fail(po_id, "DETAIL_INVALID")

        # 취소·클레임·미결제는 발송하지 않는다
        if po.get("claimStatus") or po.get("productOrderStatus") not in (None, "PAYED"):
            return self._fail(po_id, "ORDER_NOT_PAYED_OR_CLAIMED")
        if po.get("lastChangedType") not in (None, "PAYED"):
            return self._fail(po_id, "NOT_PAYED_EVENT")

        # ③ 한 주문에 상품이 2개 이상 → 짐작하지 않고 멈춤 + 알림
        order_no = str(po.get("orderId") or "")
        if order_no and len(groups.get(order_no) or ()) > 1:
            return self._fail(po_id, "MULTI_PRODUCT_ORDER",
                              f"order_products={len(groups.get(order_no) or ())}")
        # ③ 수량이 2개 이상 → 짐작하지 않고 멈춤 + 알림
        qraw = po.get("quantity")
        try:
            qty = 1 if qraw in (None, "") else int(qraw)
        except Exception:
            qty = -1
        if qty != 1:
            return self._fail(po_id, "QUANTITY_NOT_ONE", f"quantity={scrub_text(qraw, 20)}")

        code = po.get("sellerProductCode")
        if code not in SELLER_CODES:
            return self._fail(po_id, "UNKNOWN_PRODUCT_CODE", f"code={scrub_text(code, 40)}")
        product_id, code_topic = SELLER_CODES[code]
        prod = config.PRODUCTS[product_id]

        amount = int(po.get("unitPrice") or po.get("totalPaymentAmount") or 0)
        expected_price = price_for(product_id)
        if amount != expected_price:
            return self._fail(po_id, "PRICE_MISMATCH", f"{amount}!={expected_price}",
                              product_id=product_id, amount=amount)

        self.store.update(po_id, seller_product_code=code, product_id=product_id)

        # 고객 입력 파서(어댑터) — 네이버 수집 방식이 바뀌면 input_parser.py 하나만 교체
        try:
            f = input_parser.parse_customer_input(po)
        except MemoError as e:
            return self._fail(po_id, e.code, e.note, product_id=product_id, amount=expected_price)

        self.store.update(po_id, email_masked=mask_email(f.get("email")))

        # 주제는 상품 코드(또는 프리미엄 옵션)로만 결정 — 고민 글에서는 뽑지 않는다
        option_topic = f.get("option_topic")
        if product_id == "newyear_990":
            topic = "newyear"
        elif code_topic is not None:
            topic = code_topic
            if option_topic and option_topic != topic:
                return self._fail(po_id, "TOPIC_MISMATCH",
                                  f"option={option_topic} code={topic}",
                                  product_id=product_id, amount=expected_price)
            if f.get("topic_in_memo") and f["topic_in_memo"] != topic:
                return self._fail(po_id, "TOPIC_MISMATCH",
                                  f"memo={f.get('topic_in_memo')} code={topic}",
                                  product_id=product_id, amount=expected_price)
        else:
            # ss-19800 프리미엄 — 주제는 `주제` 선택 옵션으로만 (메모 글은 주제를 정하지 않는다)
            topic = option_topic
            if not topic or topic == "newyear" or topic not in config.ALLOWED_TOPICS:
                return self._fail(po_id, "TOPIC_NOT_SELECTED", f"product={product_id}",
                                  product_id=product_id, amount=expected_price)
            if f.get("topic_in_memo") and f["topic_in_memo"] != topic:
                return self._fail(po_id, "TOPIC_MISMATCH",
                                  f"memo={f.get('topic_in_memo')} option={topic}",
                                  product_id=product_id, amount=expected_price)

        # 상황은 옵션(option_status) 우선 → 메모 '지금 상황' 라벨 → 메모 글에서 찾은 상황 표현
        if not f.get("status"):
            hit = (f.get("status_hits") or {}).get(topic)
            if hit:
                f["status"] = hit

        # 상품별 필수 항목(신년은 이름·성별·도시·상황 없음 / 이름은 선택)
        try:
            f = validate_customer_input(f, product_id, topic)
        except MemoError as e:
            extra = None
            if getattr(e, "wq_out", None):   # v6 ① 위기·안전 고민(help|harm|loss) — 알림에만 분류·안내말 싣는다(고민 원문 0)
                extra = {"wq_out": e.wq_out, "wq_say": getattr(e, "wq_say", ""),
                         "wq_tip": getattr(e, "wq_tip", "")}
            return self._fail(po_id, e.code, e.note, product_id=product_id, amount=expected_price,
                              extra=extra)

        # v4 — parse_draft_input 에는 손님 원문(예: '솔로')이 아니라 이미 매핑한 정규 상태 문구
        #      ('지금은 혼자예요')를 넘긴다(라이브 서버 검증이 옛 별칭을 모르기 때문).
        status_label = None
        if topic != "newyear":
            status_label = resolve_status_label(topic, f.get("status"))
            if status_label is None:
                return self._fail(po_id, "STATUS_UNRECOGNIZED", "",
                                  product_id=product_id, amount=expected_price)
            f["status"] = status_label

        # 웹 초안과 같은 입력 검증(생년월일 실재성·시각·성별 등)을 한 번 더 통과시킨다
        try:
            draft = latpeed.parse_draft_input(build_draft_body(product_id, topic, f))
        except latpeed.DraftInputError as e:
            return self._fail(po_id, getattr(e, "code", "DRAFT_INPUT_INVALID"),
                              getattr(e, "message", "")[:120],
                              product_id=product_id, amount=expected_price)

        if topic != "newyear":
            status_label = resolve_status_label(topic, draft.get("statusLabel")) or status_label
            if status_label is None:
                return self._fail(po_id, "STATUS_UNRECOGNIZED", "",
                                  product_id=product_id, amount=expected_price)

        worries = draft.get("worries") or []
        questions = latpeed._questions_for(topic, product_id, worries)

        b = draft["birth"]
        birth_out = {
            "calendar": "lunar" if draft["lunar"] else "solar",
            "y": b["y"], "m": b["m"], "d": b["d"],
            "time": draft["time"], "unknownTime": bool(draft["unknownTime"]),
            "leap": bool(draft["leap"]), "city": draft["city"], "gender": draft["gender"],
        }
        now_iso = self._utc_now()
        pdt = parse_iso_dt(po.get("paymentDate"))
        paid_at = utc_iso(pdt) if pdt else now_iso
        name = draft.get("name")

        fields = build_order_fields(
            po_id=po_id, product_id=product_id, product=prod, topic=topic,
            birth_out=birth_out, status_label=status_label, questions=questions,
            email=f["email"], name=name, amount=expected_price, paid_at=paid_at, now_iso=now_iso,
        )
        try:
            order = checkout_db.create_order(fields)
        except sqlite3.IntegrityError:
            # 같은 productOrderId 로 주문이 이미 있다(상태표와 어긋난 예외 상황) — 짐작 않고 멈춘다
            return self._fail(po_id, "DUPLICATE_ORDER_ROW", "",
                              product_id=product_id, amount=expected_price)

        meta = {
            "seller_product_code": code, "product_id": product_id, "topic": topic,
            "email_masked": mask_email(f["email"]),
            "calendar": birth_out["calendar"], "leap": birth_out["leap"],
            "unknownTime": birth_out["unknownTime"], "city": birth_out["city"],
            "gender": birth_out["gender"], "status_label": status_label,
            "questions": len(questions), "deliverable": prod["deliverable"],
        }
        self.store.update(
            po_id, stage="parsed", product_id=product_id, topic=topic,
            order_token=order["order_token"], meta_json=json.dumps(meta, ensure_ascii=False),
        )
        self.store.add_event(po_id, "parsed", {
            "topic": topic, "deliverable": prod["deliverable"],
            "calendar": birth_out["calendar"], "leap": birth_out["leap"],
            "unknownTime": birth_out["unknownTime"], "questions": len(questions),
        })
        try:  # 기존 무개인정보 결제 통계 로그 재사용
            checkout_db.record_payment_stat(order["order_token"], "paid")
        except Exception:
            pass
        return None

    # ---- 2단계: 생성(PDF 또는 화면 데이터) --------------------------------
    def _step_generate(self, row: dict):
        po_id = row["product_order_id"]
        token = row.get("order_token")
        order = checkout_db.get_by_token(token) if token else None
        if not order:
            return self._fail(po_id, "ORDER_ROW_MISSING")
        prod = config.PRODUCTS[order["product_id"]]

        last_err = ""
        for attempt in range(2):   # 생성 1회 자동 재시도
            self.counters["gen_calls"] += 1
            t0 = time.perf_counter()
            try:
                if prod["deliverable"] == "pdf":
                    res = self.render_pdf(order, self.pdf_dir)
                    gen_s = round(time.perf_counter() - t0, 3)
                    pdf_path = self.pdf_dir / f"{token}.pdf"
                    checkout_db.update_order(
                        token, pdf_status="ready", pdf_path=str(pdf_path),
                        pdf_pages=res.get("pages"), pdf_bytes=res.get("bytes"),
                        pdf_rendered_at=self._utc_now(), pdf_error=None,
                    )
                    meta_add = {
                        "deliverable": "pdf", "pages": res.get("pages"),
                        "dom_pages": res.get("dom_pages"), "expected_pages": res.get("expected_pages"),
                        "bytes": res.get("bytes"),
                    }
                    pages, nbytes = res.get("pages"), res.get("bytes")
                else:
                    data = self.build_screen(order)
                    gen_s = round(time.perf_counter() - t0, 3)
                    screen_json = json.dumps(data, ensure_ascii=False)
                    checkout_db.update_order(
                        token, screen_status="ready", screen_json=screen_json,
                        screen_rendered_at=self._utc_now(), screen_error=None,
                    )
                    meta_add = {"deliverable": "screen", "screen_type": data.get("type"),
                                "screen_title": data.get("title"),
                                "bytes": len(screen_json.encode("utf-8"))}
                    pages, nbytes = None, len(screen_json.encode("utf-8"))
            except Exception as e:
                last_err = f"{type(e).__name__}: {str(e)[:150]}"
                self.store.add_event(po_id, "generation_failed_attempt",
                                     {"attempt": attempt + 1, "error": scrub_text(last_err, 120)})
                continue

            meta = json.loads(row.get("meta_json") or "{}")
            meta.update(meta_add)
            meta["gen_s"] = gen_s
            self.store.update(po_id, stage="generated",
                              meta_json=json.dumps(meta, ensure_ascii=False))
            self.store.add_event(po_id, "generated",
                                 {"deliverable": meta_add["deliverable"], "pages": pages, "gen_s": gen_s})
            self._log("generated", po=mask_order_id(po_id), deliverable=meta_add["deliverable"],
                      pages=pages, gen_s=gen_s)
            return None

        # 생성 실패 — 메일·dispatch 0. 주문의 pdf_status/screen_status 는 건드리지 않는다:
        # 'failed'로 두면 기존 maintenance.process_overdue_refunds 의 자동환불 경로(포트원)를
        # 스마트스토어 주문이 타게 된다. 대신 상태표 needs_attention + 즉시 알림으로 남기고,
        # 1시간 뒤 기존 delivery_delay_1h 알림(운영자 알림 전용)이 한 번 더 잡아 준다.
        self.store.add_event(po_id, "generation_failed_final", {"error": scrub_text(last_err, 120)})
        return self._fail(po_id, "GENERATION_FAILED", last_err,
                          product_id=order["product_id"], amount=order["amount"])

    # ---- 3단계: 메일 발송(성공해야만 다음 단계) --------------------------
    def _step_mail(self, row: dict):
        po_id = row["product_order_id"]
        token = row.get("order_token")
        order = checkout_db.get_by_token(token) if token else None
        if not order:
            return self._fail(po_id, "ORDER_ROW_MISSING")

        # ② 메일 발송 직전 주문 상태 재확인 — PDF/화면을 만드는 동안 손님이 취소했으면 보내지 않는다
        try:
            fresh_list = self.api.query_product_orders([po_id])
            self._note_api_success()
        except CommerceApiError as e:
            self._note_api_failure(e.code, "product_orders_query")
            self.store.add_event(po_id, "mail_recheck_retry_later", {"code": e.code, "status": e.status})
            return {"product_order_id": po_id, "outcome": "retry_later", "reason": e.code}
        fresh = next((d for d in fresh_list if str(d.get("productOrderId")) == po_id), None)
        if fresh is None:
            self.store.add_event(po_id, "mail_recheck_missing", {})
            return {"product_order_id": po_id, "outcome": "retry_later", "reason": "RECHECK_MISSING"}
        if order_is_canceled_or_claimed(fresh):
            now_utc = self._utc_now()
            checkout_db.update_order(token, status="cancelled", cancelled_at=now_utc)
            checkout_db.add_event(token, "smartstore_canceled_before_mail", {
                "reason": "ORDER_CANCELED_BEFORE_MAIL"})
            return self._fail(
                po_id, "ORDER_CANCELED_BEFORE_MAIL",
                f"status={scrub_text(fresh.get('productOrderStatus'), 30)} "
                f"claim={scrub_text(fresh.get('claimStatus'), 30)}".strip(),
                product_id=order["product_id"], amount=order["amount"])

        max_attempts = len(self.mail_retry_intervals) + 1
        last_reason = ""
        t0 = time.perf_counter()
        sent = False
        attempts_used = 0
        for attempt in range(max_attempts):
            o = checkout_db.get_by_token(token) or {}
            cur_status = o.get("email_status") or "none"
            if cur_status == "sent":
                sent = True
                break
            if cur_status in ("none", "failed", "not_configured"):
                checkout_db.enqueue_email(token, only_if_status=cur_status)
            self.counters["mail_calls"] += 1
            attempts_used = attempt + 1
            res = self.deliver(token)   # checkout delivery: build_message + mailer + claim + events
            if isinstance(res, dict) and res.get("sent") is True:
                sent = True
                break
            last_reason = str((res or {}).get("reason") if isinstance(res, dict) else "bad_response")
            self.store.add_event(po_id, "mail_failed_attempt", {
                "attempt": attempt + 1, "reason": scrub_text(last_reason, 100),
            })
            if attempt < max_attempts - 1:
                delay = self.mail_retry_intervals[min(attempt, len(self.mail_retry_intervals) - 1)]
                self.sleep_fn(delay)

        mail_s = round(time.perf_counter() - t0, 3)
        if not sent:
            # 메일 실패 — dispatch 는 절대 호출하지 않는다(needs_attention)
            return self._fail(po_id, "MAIL_FAILED", str(last_reason)[:100],
                              product_id=order["product_id"], amount=order["amount"])

        sent_at = self._utc_now()
        self.store.update(po_id, stage="mailed", sent_at=sent_at)
        self.counters["mail_sent"] += 1
        self.store.add_event(po_id, "mailed", {"attempts": attempts_used, "mail_s": mail_s})
        checkout_db.add_event(token, "smartstore_mailed", {"attempts": attempts_used})
        self._log("mailed", po=mask_order_id(po_id), attempts=attempts_used)
        return None

    # ---- 4단계: 발송처리(메일 성공 뒤에만) ---------------------------------
    def _step_dispatch(self, row: dict):
        po_id = row["product_order_id"]
        # 구조적 불변식: 메일 발송 성공(mailed) 상태가 아니면 dispatch 금지
        if row.get("stage") != "mailed":
            raise RuntimeError("dispatch invariant violated: order is not in 'mailed' state")
        self.counters["dispatch_calls"] += 1
        try:
            res = self.api.dispatch_product_order(
                po_id, dispatch_dt=self._now() - timedelta(seconds=3))
        except CommerceApiError as e:
            # 일시 오류 → 상태 유지(mailed) → 다음 폴링에서 dispatch 만 재시도(메일 재발송 0)
            self.store.add_event(po_id, "dispatch_retry_later", {"code": e.code, "status": e.status})
            self._log("dispatch_retry_later", po=mask_order_id(po_id), code=e.code)
            return {"product_order_id": po_id, "outcome": "retry_later", "reason": e.code}

        token = row.get("order_token")
        if res.get("success"):
            at = self._utc_now()
            self.store.update(po_id, stage="dispatched", dispatched_at=at)
            self.store.add_event(po_id, "dispatched", {"deliveryMethod": DISPATCH_DELIVERY_METHOD})
            if token:
                checkout_db.add_event(token, "smartstore_dispatched", {"deliveryMethod": DISPATCH_DELIVERY_METHOD})
            self._log("dispatched", po=mask_order_id(po_id))
            return {"product_order_id": po_id, "outcome": "success", "status": "dispatched"}

        fcode = str(res.get("fail_code") or "")
        fmsg = str(res.get("fail_message") or "")
        if _is_already_dispatched(fcode, fmsg):
            at = self._utc_now()
            self.store.update(po_id, stage="dispatched", dispatched_at=at)
            self.store.add_event(po_id, "dispatched_already", {"code": fcode})
            return {"product_order_id": po_id, "outcome": "success", "status": "dispatched"}

        return self._fail(po_id, "DISPATCH_FAILED", f"{fcode} {scrub_text(fmsg, 80)}".strip())

    # ------------------------------------------------------------- 상주 루프
    def run_forever(self, max_iterations: int | None = None):
        n = 0
        while max_iterations is None or n < max_iterations:
            n += 1
            try:
                res = self.poll_once()
                if not res.get("ok"):
                    self._log("poll_failed", stage=res.get("stage"), error=res.get("error"))
            except Exception as e:  # 루프는 절대 죽지 않는다
                self._log("poll_exception", error=f"{type(e).__name__}")
            if max_iterations is None or n < max_iterations:
                self.sleep_fn(self.poll_interval_s)


def is_new_payed_event(ev: dict) -> bool:
    """last-changed-statuses 행 중 '새로 결제된' 주문만 통과."""
    if not isinstance(ev, dict):
        return False
    if ev.get("productOrderStatus") != "PAYED":
        return False
    if ev.get("claimStatus"):
        return False
    lct = ev.get("lastChangedType")
    if lct not in (None, "PAYED"):
        return False
    return True


# ---------------------------------------------------------------------------
# CLI (프로덕션 상주 프로세스용 초안 — 테스트에서는 호출하지 않는다)
# ---------------------------------------------------------------------------
def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(description="스마트스토어 주문 폴러(커머스 API → 자동발송) v5")
    ap.add_argument("--db", default=os.environ.get("SMARTSTORE_CHECKOUT_DB") or str(config.DATA_DIR / "checkout.db"))
    ap.add_argument("--pdf-dir", default=os.environ.get("SMARTSTORE_PDF_DIR") or None)
    ap.add_argument("--interval", type=float, default=float(os.environ.get("SMARTSTORE_POLL_INTERVAL_S", "60")))
    ap.add_argument("--once", action="store_true", help="1회 폴링만 하고 종료")
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    client_id = (os.environ.get("NAVER_COMMERCE_CLIENT_ID") or "").strip()
    client_secret = (os.environ.get("NAVER_COMMERCE_CLIENT_SECRET") or "").strip()
    if not client_id or not client_secret:
        raise SystemExit("NAVER_COMMERCE_CLIENT_ID / NAVER_COMMERCE_CLIENT_SECRET 환경변수가 필요합니다.")

    poller = SmartstorePoller(
        args.db, client_id=client_id, client_secret=client_secret,
        pdf_dir=args.pdf_dir, poll_interval_s=args.interval,
    )
    if args.once:
        res = poller.poll_once()
        print(json.dumps({k: v for k, v in res.items() if k != "processed"}, ensure_ascii=False))
        print(json.dumps({"processed": [
            {"po_masked": mask_order_id(p.get("product_order_id")), "outcome": p.get("outcome"),
             "reason": p.get("reason")} for p in res.get("processed", [])]}, ensure_ascii=False))
    else:
        poller.run_forever()


if __name__ == "__main__":  # pragma: no cover
    main()
