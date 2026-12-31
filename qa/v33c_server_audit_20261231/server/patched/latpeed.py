# -*- coding: utf-8 -*-
"""래피드(Latpeed) 결제 완료 웹훅 파서·검증 (2026-12-23).

- 비밀 토큰 검증(hmac.compare_digest) — URL ?secret=... (또는 X-Latpeed-Secret 헤더)
- payment.forms[] 방어적 평탄화(여러 스키마 허용: question/answer, title/value, dict, "질문: 답변" 문자열)
- 한국어 자연어 설문 응답 → 팔자결 주문 필드 정규화(생년월일·시각·도시·성별·갈래·고민·이메일)
- 페이로드의 amount / 상품명 / 설문 '갈래' 답으로 4개 상품 구분
- 개인정보(이름·이메일·전화번호·생년월일·답변)는 예외 메시지·로그·응답에 절대 싣지 않는다.

호출: app.py 의 POST /api/latpeed/webhook
"""
import hashlib
import hmac
import json
import logging
import re
import secrets
import sqlite3
import unicodedata
from datetime import date, datetime, timedelta, timezone

from . import alerts, config, db


class PermanentError(ValueError):
    """고객이 고칠 수 없는 페이로드 문제(재시도해도 같음). message에는 개인정보를 넣지 않는다."""

    def __init__(self, code: str, http_status: int = 422):
        super().__init__(code)
        self.code = code
        self.http_status = http_status


# ---------------------------------------------------------------------------
# 상품 구분
# ---------------------------------------------------------------------------
PRODUCT_PRICE = {
    "newyear_990": 2990, "topic_990": 990, "topic_9900": 9900, "topic_19800": 19800,
}
# 2026-12-25 ny2990: 2027 신년 결 990원 → 2,990원 인상.
#   전환 전 래피드 설문으로 들어온 990원 신년 결제의 재전송·미리보기 호환용으로만 990원을 허용한다.
#   풀이 번호(초안) 경로(_order_from_draft)는 정가만 허용한다.
LEGACY_PRODUCT_PRICE = {"newyear_990": (990,)}

# 2026-12-31 v33 — 카카오 로그인 20% 할인 쿠폰(KAKAO20)이 적용된 결제 금액.
#   래피드가 쿠폰을 적용하면 payment.amount 가 정가의 80%(원 단위 그대로)로 내려온다.
#   정가(PRODUCT_PRICE)는 그대로 두고, 아래 4개 할인가만 추가로 허용한다. 그 외 금액은 계속 거부.
COUPON_DISCOUNT_PRICE = {
    "topic_990": 792, "newyear_990": 2392, "topic_9900": 7920, "topic_19800": 15840,
}
COUPON_PRICE_TO_PRODUCT = {v: k for k, v in COUPON_DISCOUNT_PRICE.items()}


def coupon_price_matches(product_id: str, amount: int) -> bool:
    """2026-12-31 v33: 상품의 20% 할인 결제액(KAKAO20)과 일치하는가."""
    return bool(product_id) and COUPON_DISCOUNT_PRICE.get(product_id) == amount


def draft_price_matches(product_id: str, amount: int) -> bool:
    """풀이 번호(초안) 경로 허용 금액 — 정가 또는 20% 할인가(legacy 990 은 제외)."""
    return PRODUCT_PRICE.get(product_id) == amount or coupon_price_matches(product_id, amount)


def price_matches(product_id: str, amount: int) -> bool:
    """상품 가격 일치 여부 — 정가 또는 전환 전(legacy) 가격 또는 20% 쿠폰 할인가."""
    if PRODUCT_PRICE.get(product_id) == amount:
        return True
    if coupon_price_matches(product_id, amount):
        return True
    return amount in LEGACY_PRODUCT_PRICE.get(product_id, ())

# topic_maker_v2.html·무료 화면(pages-repo/index.html)의 CITY 목록(73곳)과 같은 순서·같은 이름
CITY_NAMES = [
    "서울", "인천", "대전", "광주", "대구", "부산", "강릉", "제주", "도쿄", "베이징",
    "상하이", "홍콩", "타이베이", "하노이", "호찌민", "방콕", "마닐라", "싱가포르", "자카르타", "뭄바이",
    "델리", "두바이", "모스크바", "이스탄불", "베를린", "파리", "마드리드", "런던", "라고스", "요하네스버그",
    "상파울루", "멕시코시티", "뉴욕", "토론토", "시카고", "댈러스", "덴버", "로스앤젤레스", "밴쿠버", "호놀룰루",
    "시드니", "오클랜드", "수원", "성남", "고양", "파주", "의정부", "남양주", "부천", "용인",
    "안산", "평택", "춘천", "원주", "속초", "청주", "충주", "천안", "서산", "세종",
    "전주", "군산", "목포", "여수", "순천", "구미", "안동", "포항", "경주", "울산",
    "창원", "진주", "거제",
]
CITY_ALIASES = {
    # 광역시·도 명칭 → 가까운 73개 도시 (2026-12-23 city73)
    "서울특별시": "서울", "서울시": "서울", "부산광역시": "부산", "부산시": "부산",
    "대구광역시": "대구", "대구시": "대구", "인천광역시": "인천", "인천시": "인천",
    "광주광역시": "광주", "광주시": "광주", "대전광역시": "대전", "대전시": "대전",
    "울산광역시": "울산", "울산시": "울산", "세종특별자치시": "세종", "세종시": "세종",
    "제주특별자치도": "제주", "제주도": "제주", "제주시": "제주", "서귀포": "제주", "서귀포시": "제주",
    "강원특별자치도": "춘천", "강원도": "춘천",
    "동해": "강릉", "삼척": "강릉", "평창": "강릉", "정선": "강릉", "양양": "강릉",
    "태백": "춘천", "영월": "춘천", "홍천": "춘천", "횡성": "춘천", "철원": "춘천",
    "화천": "춘천", "양구": "춘천", "인제": "춘천",
    "경기도": "서울",
    "안양": "서울", "화성": "서울", "시흥": "서울", "김포": "서울", "하남": "서울",
    "광명": "서울", "군포": "서울", "오산": "서울", "이천": "서울", "안성": "서울",
    "포천": "서울", "양주": "서울", "구리": "서울", "과천": "서울", "여주": "서울",
    "동두천": "서울", "가평": "서울", "양평": "서울", "연천": "서울", "의왕": "서울",
    "충청북도": "청주", "충북": "청주", "제천": "청주", "음성": "청주", "진천": "청주",
    "괴산": "청주", "증평": "청주", "옥천": "청주", "영동": "청주", "보은": "청주",
    "충청남도": "천안", "충남": "천안", "아산": "천안", "공주": "천안", "논산": "천안",
    "계룡": "천안", "당진": "천안", "보령": "천안", "부여": "천안", "서천": "천안",
    "청양": "천안", "홍성": "천안", "예산": "천안", "태안": "천안", "금산": "천안",
    "전라북도": "전주", "전북": "전주", "익산": "전주", "정읍": "전주", "남원": "전주",
    "김제": "전주", "완주": "전주", "진안": "전주", "무주": "전주", "장수": "전주",
    "임실": "전주", "순창": "전주", "고창": "전주", "부안": "전주",
    "전라남도": "순천", "전남": "순천", "나주": "순천", "광양": "순천", "담양": "순천",
    "곡성": "순천", "구례": "순천", "고흥": "순천", "보성": "순천", "화순": "순천",
    "장흥": "순천", "강진": "순천", "영광": "순천", "장성": "순천",
    "무안": "목포", "함평": "목포", "영암": "목포", "해남": "목포", "진도": "목포",
    "신안": "목포", "완도": "목포",
    "경상북도": "안동", "경북": "안동", "김천": "구미", "영주": "안동", "영천": "안동",
    "상주": "안동", "문경": "안동", "경산": "안동", "군위": "안동", "의성": "안동",
    "청송": "안동", "영양": "안동", "영덕": "안동", "청도": "안동", "고령": "안동",
    "성주": "안동", "칠곡": "안동", "예천": "안동", "봉화": "안동", "울진": "안동", "울릉": "안동",
    "경상남도": "창원", "경남": "창원", "양산": "창원", "김해": "창원", "통영": "창원",
    "사천": "진주", "남해": "진주", "하동": "진주", "산청": "진주", "거창": "창원",
    "함양": "창원", "합천": "창원", "창녕": "창원", "밀양": "창원", "의령": "창원", "함안": "창원",
    # 영문 별칭 (73개 도시)
    "seoul": "서울", "busan": "부산", "incheon": "인천", "daegu": "대구",
    "daejeon": "대전", "gwangju": "광주", "jeju": "제주", "tokyo": "도쿄",
    "osaka": "도쿄", "beijing": "베이징", "shanghai": "상하이", "hongkong": "홍콩",
    "hong kong": "홍콩", "taipei": "타이베이", "hanoi": "하노이", "hochiminh": "호찌민",
    "ho chi minh": "호찌민", "bangkok": "방콕", "manila": "마닐라", "singapore": "싱가포르",
    "jakarta": "자카르타", "mumbai": "뭄바이", "delhi": "델리", "dubai": "두바이",
    "moscow": "모스크바", "istanbul": "이스탄불", "berlin": "베를린", "paris": "파리",
    "madrid": "마드리드", "london": "런던", "lagos": "라고스", "johannesburg": "요하네스버그",
    "saopaulo": "상파울루", "sao paulo": "상파울루", "mexicocity": "멕시코시티",
    "mexico city": "멕시코시티", "newyork": "뉴욕", "new york": "뉴욕", "toronto": "토론토",
    "chicago": "시카고", "dallas": "댈러스", "denver": "덴버", "losangeles": "로스앤젤레스",
    "los angeles": "로스앤젤레스", "vancouver": "밴쿠버", "honolulu": "호놀룰루",
    "sydney": "시드니", "auckland": "오클랜드",
    "suwon": "수원", "seongnam": "성남", "goyang": "고양", "paju": "파주",
    "uijeongbu": "의정부", "namyangju": "남양주", "bucheon": "부천", "yongin": "용인",
    "ansan": "안산", "pyeongtaek": "평택", "chuncheon": "춘천", "wonju": "원주",
    "sokcho": "속초", "cheongju": "청주", "chungju": "충주", "cheonan": "천안",
    "seosan": "서산", "sejong": "세종", "jeonju": "전주", "gunsan": "군산",
    "mokpo": "목포", "yeosu": "여수", "suncheon": "순천", "gumi": "구미",
    "andong": "안동", "pohang": "포항", "gyeongju": "경주", "ulsan": "울산",
    "changwon": "창원", "jinju": "진주", "geoje": "거제",
}

# topic_maker_v2.html '많이 하는 질문'(TOP[t].q) — 19,800원이 3문항 구성을 지키도록 빈 자리를 채운다
SUGGESTED = {
    "love": ["제 인연은 언제쯤 나타나나요?", "지금 만나는 사람과 결혼까지 갈 수 있을까요?",
             "이 사람과 오래 갈까요?", "먼저 연락해도 괜찮을까요?"],
    "work": ["올해 안에 합격 소식이 있을까요?", "지금 회사를 옮겨도 될까요?",
             "저에게 맞는 일은 뭔가요?", "연봉 이야기는 언제 꺼내면 좋을까요?"],
    "baby": ["아이 기운이 가장 강한 때는 언제인가요?", "시험관을 준비하는데 마음이 편한 달이 있을까요?",
             "출산 준비는 언제부터 할까요?", "아이와 나는 어떤 결일까요?"],
    "wealth": ["모으기 좋은 때가 궁금해요", "부업을 시작해도 될까요", "돈이 자꾸 새요", "큰 지출 앞두고 고민돼요"],
    "relation": ["도와줄 사람은 언제 나타날까요", "가족과 자꾸 부딪혀요",
                 "동료와 잘 지내려면 어떻게 할까요?", "멀어진 친구와 다시 가까워질까요"],
}

# ---------------------------------------------------------------------------
# fill.json (클로드 2026-12-27 03:28 KST · md5 4eaede64f645df1eaaf12653fecd061b)
#   상태(23) × 고민 4개 — 19,800원(3문항)·9,900원(1문항) 빈 자리를 상태에 맞는 질문으로 채운다.
#   앞에서부터 쓰고 손님 고민과 글자·핵심어·뜻이 겹치면 다음 문장으로 넘긴다(_questions_for).
# ---------------------------------------------------------------------------
FILL = {
    "love": {
        "지금은 혼자예요": ["제 인연은 언제쯤 나타나나요?", "어떤 사람과 잘 맞을까요?", "어디에서 만나기 쉬울까요?", "마음을 여는 게 어려워요"],
        "썸이 있어요": ["먼저 연락해도 괜찮을까요?", "고백은 언제 하면 좋을까요?", "그 사람 마음이 궁금해요", "어떤 사람과 잘 맞을까요?"],
        "연애 중이에요": ["지금 만나는 사람과 결혼까지 갈 수 있을까요?", "이 사람과 오래 갈까요?", "자주 다투는데 어떻게 풀까요?", "서운한 마음은 어떻게 말할까요?"],
        "결혼을 앞두고 있어요": ["결혼 준비로 다투지 않으려면요?", "함께 살면 무엇을 맞춰야 할까요?", "양가 어른과 잘 지내려면요?", "서운한 마음은 어떻게 말할까요?"],
        "헤어진 사람이 생각나요": ["다시 만날 수 있을까요?", "먼저 연락해도 괜찮을까요?", "마음을 정리하려면 어떻게 할까요?", "새 인연은 언제쯤 올까요?"],
        "기혼이에요": ["부부 사이가 다시 가까워지려면요?", "자주 다투는데 어떻게 풀까요?", "서운한 마음은 어떻게 말할까요?", "둘이 함께 쉬기 좋은 때는 언제일까요?"],
    },
    "work": {
        "취업을 준비하고 있어요": ["올해 안에 합격 소식이 있을까요?", "저에게 맞는 일은 뭔가요?", "면접에서 무엇을 보여 주면 좋을까요?", "무엇부터 준비하면 좋을까요?"],
        "이직을 생각하고 있어요": ["지금 회사를 옮겨도 될까요?", "저에게 맞는 일은 뭔가요?", "연봉 이야기는 언제 꺼내면 좋을까요?", "면접에서 무엇을 보여 주면 좋을까요?"],
        "시험을 준비하고 있어요": ["시험 운이 좋은 때는 언제인가요?", "공부가 손에 안 잡힐 때는 어떻게 할까요?", "저에게 맞는 공부 방법이 궁금해요", "저에게 맞는 일은 뭔가요?"],
        "내 일을 시작하고 싶어요": ["내 일을 시작하기 좋은 때는 언제인가요?", "저에게 맞는 일은 뭔가요?", "누구와 함께 일하면 좋을까요?", "손님은 어떻게 모을까요?"],
        "쉬면서 방향을 찾고 있어요": ["저에게 맞는 일은 뭔가요?", "다시 시작하기 좋은 때는 언제인가요?", "지친 마음은 어떻게 채울까요?", "무엇부터 준비하면 좋을까요?"],
    },
    "baby": {
        "자연스럽게 기다리고 있어요": ["마음 편히 기다리려면 어떻게 할까요?", "두 사람이 함께할 일은 무엇일까요?", "쉬어 가기 좋은 때는 언제인가요?", "아이와 나는 어떤 결일까요?"],
        "시험관이나 인공수정을 준비해요": ["시험관을 준비하는데 마음이 편한 달이 있을까요?", "두 사람이 함께할 일은 무엇일까요?", "지친 마음은 어떻게 달랠까요?", "마음 편히 기다리려면 어떻게 할까요?"],
        "지금 임신 중이에요": ["출산 준비는 언제부터 할까요?", "아이와 나는 어떤 결일까요?", "마음 편히 지내려면 어떻게 하면 좋을까요?", "두 사람이 함께할 일은 무엇일까요?"],
        "언젠가 아이를 갖고 싶어요": ["아이와 나는 어떤 결일까요?", "지금 무엇을 챙기면 좋을까요?", "두 사람이 함께할 일은 무엇일까요?", "쉬어 가기 좋은 때는 언제인가요?"],
    },
    "wealth": {
        "직장에서 월급 받아요": ["모으기 좋은 때가 궁금해요", "부업을 시작해도 될까요", "돈이 자꾸 새요", "큰 지출 앞두고 고민돼요"],
        "사업·가게를 해요": ["모으기 좋은 때가 궁금해요", "가게 돈과 내 돈은 어떻게 나눌까요?", "손님은 어떻게 모을까요?", "큰 지출 앞두고 고민돼요"],
        "프리랜서·부업 중이에요": ["모으기 좋은 때가 궁금해요", "들쑥날쑥한 수입은 어떻게 관리할까요?", "돈이 자꾸 새요", "큰 지출 앞두고 고민돼요"],
        "학생·취업 준비 중이에요": ["모으기 좋은 때가 궁금해요", "돈이 자꾸 새요", "첫 월급 관리는 어떻게 할까요?", "큰 지출 앞두고 고민돼요"],
    },
    "relation": {
        "가족 사이가 고민이에요": ["가족과 자꾸 부딪혀요", "도와줄 사람은 언제 나타날까요", "가족에게 서운한 마음은 어떻게 말할까요?", "가족과 거리를 두어도 될까요?"],
        "직장·동료 사이가 고민이에요": ["동료와 잘 지내려면 어떻게 할까요?", "도와줄 사람은 언제 나타날까요", "거절을 잘하려면 어떻게 할까요?", "상사와 자꾸 부딪혀요"],
        "친구 사이가 고민이에요": ["멀어진 친구와 다시 가까워질까요", "도와줄 사람은 언제 나타날까요", "새 친구는 어떻게 사귈까요?", "거절을 잘하려면 어떻게 할까요?"],
        "모임·이웃 사이가 고민이에요": ["모임에서 편하게 지내려면요?", "도와줄 사람은 언제 나타날까요", "거절을 잘하려면 어떻게 할까요?", "새 친구는 어떻게 사귈까요?"],
    },
}

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

# 한국 음력 1921~2025 (topic_maker_v2.html 의 LT 테이블과 같은 값 · 7자/년: 설날 오프셋 2자 · 윤달(16진) 1자 · 월별 길이 4자)
_LUNAR_TABLE = (
    "3801a4b275364b46016a93501ad423436b543012b6320195b222293740014972962c964701e4a3601ea52552da944015b534012b62"
    "3332ae410192e307392d4901c953801d4a2663b4a4501b69350156d254255b430125d320192d212392b4001a952873a954701b4a"
    "3601b552652ad544014db340125b2333257420152b308352b490169538016aa27635aa4501ab535014b624434ae4301a57320152"
    "72132d263901d952972d55470156a36019ad265295d45014ae3301a4e2243a4d4101d253083aa94801b543701d6a27632da460195"
    "b350149b244349b4301a4b32a364b50016a539016d428636b548012b6360195b26529374501497340164b2232d4a4001ea53082d"
    "a949015ad38012b6275326e460192e3501c962343c954201d4a3101da52122b55390156c287355b480125d370192d255392b4401"
    "a953301b4a223374a4001b553092ab549014ba3801a5b2752a57460152b3501a95244369542016aa3101ad52122ab540014b6286"
    "34ae"
)

# 흔한 무료 메일 도메인 — 오타(예: gamil.com · naver.con)를 찾아 자동 발송을 막는다
_KNOWN_MAIL_DOMAINS = (
    "gmail.com", "naver.com", "daum.net", "hanmail.net", "nate.com", "kakao.com", "icloud.com", "me.com",
    "mac.com", "outlook.com", "hotmail.com", "live.com", "msn.com", "yahoo.com", "mail.com", "proton.me",
    "protonmail.com", "gmx.com", "aol.com", "lycos.co.kr", "korea.com", "dreamwiz.com", "empal.com",
    "chol.com", "freechal.com", "hanafos.com", "orgio.net", "hanmir.com", "kornet.net", "yahoo.co.kr",
    "hotmail.co.kr", "outlook.kr", "qq.com", "163.com", "foxmail.com",
)


# ---------------------------------------------------------------------------
# 비밀 토큰
# ---------------------------------------------------------------------------
def verify_secret(expected: str, provided: str) -> bool:
    """상수시간 비교(hmac.compare_digest). 둘 다 utf-8 바이트로 비교한다."""
    if not expected or not provided:
        return False
    try:
        return hmac.compare_digest(str(expected).encode("utf-8"), str(provided).encode("utf-8"))
    except Exception:
        return False


# ---------------------------------------------------------------------------
# forms 방어적 평탄화
# ---------------------------------------------------------------------------
_Q_KEYS = ("question", "title", "label", "prompt", "field", "name", "key", "q", "text")
_A_KEYS = ("answer", "value", "response", "content", "reply", "selected", "result", "input", "a")
_WRAP_KEYS = ("forms", "items", "fields", "questions", "list", "answers", "additionalInfo", "additional_info", "data")


def _s(v) -> str:
    """어떤 값이든 사람이 읽는 문자열로. 리스트는 쉼표로 잇는다."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "예" if v else "아니오"
    if isinstance(v, (list, tuple)):
        parts = [_s(x) for x in v]
        return ", ".join(p for p in parts if p)
    if isinstance(v, dict):
        for k in _A_KEYS + ("text", "label", "name"):
            if k in v and v[k] not in (None, ""):
                return _s(v[k])
        return ""
    s = unicodedata.normalize("NFKC", str(v)).replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()


def _norm_q(q: str) -> str:
    s = _s(q)
    s = re.sub(r"^\s*(?:[0-9]{1,2}\s*[.)\]]|[①-⑳]|[-*•])\s*", "", s)
    return s.strip()


def _answer_from(entry: dict):
    """entry dict에서 답을 찾는다. 질문 키와 같은 키('text')는 답으로 쓰지 않는다."""
    # 가장 흔한 쌍: question/answer, title/value
    for qk in ("question", "title", "label", "prompt", "field", "name", "key", "q"):
        for ak in _A_KEYS:
            if qk in entry and ak in entry:
                return entry.get(ak)
    for ak in _A_KEYS:
        if ak in entry:
            return entry.get(ak)
    if "text" in entry:
        return entry.get("text")
    return None


def _question_from(entry: dict):
    for qk in _Q_KEYS:
        if qk in entry and entry[qk] not in (None, ""):
            q = entry[qk]
            if isinstance(q, dict):
                for kk in ("title", "label", "question", "text", "name"):
                    if q.get(kk):
                        return q[kk]
            else:
                return q
    return None


def flatten_forms(forms) -> list:
    """forms(배열/딕셔너리/문자열) → [(질문, 답변), ...]. 알 수 없는 모양은 조용히 건너뛴다."""
    out = []

    def add(q, a):
        qq = _norm_q(q)
        if qq:
            out.append((qq, _s(a)))

    def walk(node, depth=0):
        if depth > 4 or node is None:
            return
        if isinstance(node, dict):
            # 래퍼 객체({"forms": [...]} 등)
            if _question_from(node) is None:
                for wk in _WRAP_KEYS:
                    if wk in node and isinstance(node[wk], (list, dict)):
                        walk(node[wk], depth + 1)
                        return
            q = _question_from(node)
            a = _answer_from(node)
            if q is not None:
                add(q, a)
            elif node and all(not isinstance(v, (list, dict)) for v in node.values()):
                # {"질문": "답"} 형태의 평면 딕셔너리
                for k, v in node.items():
                    add(k, v)
            else:
                for v in node.values():
                    if isinstance(v, (list, dict)):
                        walk(v, depth + 1)
        elif isinstance(node, (list, tuple)):
            if len(node) == 2 and not isinstance(node[0], (list, dict)) and not isinstance(node[1], (dict, list)):
                add(node[0], node[1])
                return
            for item in node:
                walk(item, depth + 1)
        elif isinstance(node, str):
            t = node.strip()
            if not t:
                return
            # "질문: 답" — 질문 안에 '예: 2000년...' 같은 콜론이 있을 수 있어
            # 콜론 뒤에 공백이 있는 마지막 지점(없으면 마지막 콜론)을 구분자로 본다.
            seps = list(re.finditer(r"[:：]\s*", t))
            if seps:
                spaced = [x for x in seps if len(x.group(0)) > 1]
                sep = spaced[-1] if spaced else seps[-1]
                add(t[:sep.start()], t[sep.end():])

    walk(forms)
    return out


# ---------------------------------------------------------------------------
# 설문 항목 분류
# ---------------------------------------------------------------------------
def classify_fields(pairs: list) -> dict:
    f = {
        "name": None, "birth_raw": None, "time_raw": None, "city_raw": None,
        "gender_raw": None, "topic_raw": None, "status_raw": None,
        "worries": [], "email_raw": None, "unknown_questions": [],
        "_has_topic_question": False, "_has_worry_question": False,
    }
    for q, a in pairs:
        qq = re.sub(r"\s+", "", q)
        if "이메일" in qq or "메일주소" in qq or ("메일" in qq and "받" in qq):
            if f["email_raw"] is None and a:
                f["email_raw"] = a
        elif "생년월일" in qq or "출생일" in qq or ("생년" in qq and "월" in qq) or "생일" in qq:
            if f["birth_raw"] is None and a:
                f["birth_raw"] = a
        elif any(k in qq for k in ("태어난시각", "태어난시간", "출생시각", "출생시간", "태어난때")) or ("시각" in qq):
            if f["time_raw"] is None and a:
                f["time_raw"] = a
        elif any(k in qq for k in ("출생도시", "태어난도시", "태어난곳", "출생지", "도시", "출생한곳")):
            if f["city_raw"] is None and a:
                f["city_raw"] = a
        elif "성별" in qq:
            if f["gender_raw"] is None and a:
                f["gender_raw"] = a
        elif any(k in qq for k in ("갈래", "주제", "분야", "카테고리")):
            f["_has_topic_question"] = True
            if f["topic_raw"] is None and a:
                f["topic_raw"] = a
        elif any(k in qq for k in ("상황", "주수", "임신주")):
            if f["status_raw"] is None and a:
                f["status_raw"] = a
        elif any(k in qq for k in ("고민", "질문", "궁금")):
            f["_has_worry_question"] = True
            if a:
                f["worries"].append(a)
        elif any(k in qq for k in ("이름", "닉네임")):
            if f["name"] is None and a:
                f["name"] = a
        else:
            f["unknown_questions"].append(qq[:30])
    # 같은 질문이 여러 번 온 경우(중복 래핑) 빈 꼬리를 정리
    f["worries"] = [w for w in f["worries"] if w and w not in ("-",)]
    return f


# ---------------------------------------------------------------------------
# 값 파싱
# ---------------------------------------------------------------------------
_NONLEAP_RE = re.compile(r"윤달\s*(?:아니|아님|아닌|없|해당\s*없|no|x|X)|평달")
_LEAP_MARK_RE = re.compile(r"윤달|윤\s*(?=\d|[년월.\-/]|$)|(?:^|[\s(,])윤(?:[\s),.]|$)")


def _calendar_flags(text: str):
    """'양력/음력·윤달' 표기 → (calendar, leap). '윤달'·'윤8월'은 음력에만 있는 말이라 음력으로 본다."""
    low = _s(text).lower()
    i_sol, i_lun = low.find("양력"), low.find("음력")
    has_leap_word = bool(re.search(r"윤달|윤\s*\d+\s*월|윤\s*\d", low))
    if i_lun >= 0 and (i_sol < 0 or i_lun < i_sol):
        cal = "lunar"
    elif has_leap_word and i_sol < 0:
        cal = "lunar"
    else:
        cal = "solar"
    if cal == "lunar":
        if _NONLEAP_RE.search(low):
            leap = False
        elif _LEAP_MARK_RE.search(low):
            leap = True
        else:
            leap = False
    else:
        leap = False
    return cal, leap


def _lunar_year_info(y: int):
    """1921~2025 음력 연도 정보: 윤달 월(없으면 0)과 월별 길이 비트(30일=1, 29일=0)."""
    if y < 1921 or y > 2025:
        return None
    e = _LUNAR_TABLE[(y - 1921) * 7:(y - 1921) * 7 + 7]
    if len(e) < 7:
        return None
    lp = int(e[2], 16)
    bits = bin(int(e[3:], 16))[2:][1:]
    return {"leap_month": lp, "bits": bits}


def check_lunar_date(y: int, m: int, d: int, leap: bool) -> None:
    """음력 날짜가 실제로 있는 날인지 검증한다(없으면 PermanentError)."""
    info = _lunar_year_info(y)
    if info is None:
        raise PermanentError("BIRTH_LUNAR_OUT_OF_RANGE")
    lp = info["leap_month"]
    if leap and lp != m:
        raise PermanentError("BIRTH_LUNAR_LEAP_INVALID")
    k = m - 1 + (1 if (leap or (lp and m > lp)) else 0)
    bits = info["bits"]
    if k < 0 or k >= len(bits):
        raise PermanentError("BIRTH_LUNAR_DATE_INVALID")
    maxd = 30 if bits[k] == "1" else 29
    if not (1 <= d <= maxd):
        raise PermanentError("BIRTH_LUNAR_DATE_INVALID")


def validate_birth(birth: dict, text=None) -> None:
    """해석된 생년월일이 실제 달력에 있는 날인지 확인한다(음력·윤달). 자동 발송 전에 호출.

    - 그 해에 없는 윤달(예: 1995년 윤5월) → BIRTH_LUNAR_LEAP_INVALID
    - 그 해의 윤달과 같은 달인데 윤달/평달 표기가 없는 경우(예: '음력 1995년 8월 3일') → BIRTH_LUNAR_LEAP_AMBIGUOUS
    - 음력은 2025년까지만 계산된다(제작기와 같은 표) → BIRTH_LUNAR_OUT_OF_RANGE
    """
    if not birth or birth.get("calendar") != "lunar":
        return
    check_lunar_date(int(birth["y"]), int(birth["m"]), int(birth["d"]), bool(birth.get("leap")))
    if not birth.get("leap"):
        info = _lunar_year_info(int(birth["y"]))
        t = _s(text) if text is not None else ""
        if info and info["leap_month"] == int(birth["m"]) and "윤" not in t and not _NONLEAP_RE.search(t):
            raise PermanentError("BIRTH_LUNAR_LEAP_AMBIGUOUS")


def parse_birth_text(text):
    """'1997년 9월 5일 양력' / '음력 1990.1.15 윤달' / '1997-09-05' / '95년 5월 15일' / '950515' → birth dict."""
    t = _s(text)
    if not t:
        raise PermanentError("BIRTH_MISSING")
    cal, leap = _calendar_flags(t)

    _lw = r"(?:평달\s*|윤달\s*|윤\s*)?"   # 월 앞에 붙은 윤달 표기(윤8월·평달 8월)
    nums = None
    for pat in (
        r"(?<!\d)(19\d{2}|20\d{2})\s*년\s*" + _lw + r"(\d{1,2})\s*월\s*" + _lw + r"(\d{1,2})\s*일?",
        r"(?<!\d)(19\d{2}|20\d{2})\s*[.\-/]\s*" + _lw + r"(\d{1,2})\s*[.\-/]\s*(\d{1,2})(?!\d)",
        r"(?<!\d)(19\d{2}|20\d{2})\s*(\d{2})\s*(\d{2})(?!\d)",
        r"(?<!\d)(\d{2})\s*년\s*" + _lw + r"(\d{1,2})\s*월\s*" + _lw + r"(\d{1,2})\s*일?",
        r"(?<!\d)(\d{2})\s*[.\-/]\s*" + _lw + r"(\d{1,2})\s*[.\-/]\s*(\d{1,2})(?!\d)",
        r"(?<!\d)(\d{2})(\d{2})(\d{2})(?!\d)",
    ):
        m = re.search(pat, t)
        if m:
            y, mo, d = m.group(1), m.group(2), m.group(3)
            y = int(y)
            if len(str(y)) == 2 or y < 100:
                y = 1900 + y if y > 30 else 2000 + y
            nums = (int(y), int(mo), int(d))
            break
    if not nums:
        raise PermanentError("BIRTH_UNPARSEABLE")
    y, m, d = nums
    if not (1921 <= y <= 2026) or not (1 <= m <= 12):
        raise PermanentError("BIRTH_OUT_OF_RANGE")
    if cal == "solar":
        try:
            date(y, m, d)
        except ValueError:
            raise PermanentError("BIRTH_INVALID_DATE")
    else:
        if not (1 <= d <= 30):
            raise PermanentError("BIRTH_INVALID_DATE")
    return {"calendar": cal, "y": y, "m": m, "d": d, "leap": bool(leap)}


_AMPM_WORD_RE = re.compile(r"(오전|오후|아침|점심|낮|저녁|밤|새벽|am|pm)", re.I)
_APPROX_END_RE = re.compile(r"(쯤|즈음|무렵|가량|경|반)\s*(?:에|쯤)?\s*[.。!]?\s*$")
_UNKNOWN_TIME_RE = re.compile(r"(모름|모른|몰라|모르겠|미상|미확인|없음|없어요|없다|기억\s*안|unknown|^[-?？.]+$)", re.I)


def _apply_ampm(ampm: str, hh: int):
    """(오전/오후 표기, 시) → 24시간 시. 해석이 모호하면 None."""
    a = (ampm or "").lower()
    if not a:
        return hh
    if a in ("오후", "pm"):
        if hh == 12:
            return 12
        return hh + 12 if 1 <= hh <= 11 else None
    if a in ("오전", "am"):
        return 0 if hh == 12 else (hh if 0 <= hh <= 11 else None)
    if a == "아침":
        return hh if 0 <= hh <= 11 else None
    if a == "새벽":
        # 새벽 12시 = 자정 00:00 · 새벽 1시 = 01:00
        return 0 if hh == 12 else (hh if 0 <= hh <= 11 else None)
    if a == "낮":
        if hh == 12:
            return 12
        return hh + 12 if 1 <= hh <= 11 else None
    if a == "밤":
        # 밤 12시 = 자정 00:00 · 밤 1~4시 = 새벽 01~04시 · 밤 5시는 애매 → None · 밤 6~11시 = 18~23시
        if hh == 12:
            return 0
        if 1 <= hh <= 4:
            return hh
        if 6 <= hh <= 11:
            return hh + 12
        return None
    if a == "저녁":
        # 저녁 6~11시 = 18~23시 · 저녁 12시 = 00:00 · 저녁 1~5시는 애매 → None
        if hh == 12:
            return 0
        if 6 <= hh <= 11:
            return hh + 12
        return None
    if a == "점심":
        if hh == 12:
            return 12
        return hh + 12 if 1 <= hh <= 3 else None
    return None


def parse_time_text(text):
    """'오후 1시 50분' → ('13:50', False) · '모름' → (None, True). 해석 실패·모호도 (None, True)."""
    t = _s(text)
    if not t or _UNKNOWN_TIME_RE.search(t):
        return None, True
    m = re.search(r"(?:(오전|오후|아침|점심|저녁|밤|새벽|낮|am|pm)\s*)?(\d{1,2})\s*:\s*(\d{1,2})", t, re.I)
    ampm = None
    if m:
        ampm, hh, mm = (m.group(1) or "").lower(), int(m.group(2)), int(m.group(3))
    else:
        m = re.search(r"(?:(오전|오후|아침|점심|저녁|밤|새벽|낮|am|pm)\s*)?(\d{1,2})\s*시(?:\s*(반|\d{1,2})\s*분?)?", t, re.I)
        if not m:
            return None, True
        ampm = (m.group(1) or "").lower()
        hh = int(m.group(2))
        tail = m.group(3)
        if tail == "반":
            mm = 30
        elif tail:
            mm = int(tail)
        else:
            mm = 0
    hh = _apply_ampm(ampm, hh)
    if hh is None or not (0 <= hh <= 23 and 0 <= mm <= 59):
        return None, True
    return f"{hh:02d}:{mm:02d}", False


def _near_hour_pillar_boundary(hhmm: str, margin: int = 15) -> bool:
    """시주(時柱)가 바뀌는 홀수시 정각(01:00·03:00·…·23:00)에서 margin분 안쪽인가."""
    try:
        total = int(hhmm[:2]) * 60 + int(hhmm[3:])
    except Exception:
        return False
    for b in range(1, 24, 2):
        d = abs(total - b * 60)
        d = min(d, 1440 - d)
        if d <= margin:
            return True
    return False


def time_ambiguity(text, time_val) -> str:
    """해석된 시각이 시주를 확정하기에 모호한지 판정한다(모호하면 코드, 아니면 None)."""
    if not time_val:
        return None
    t = _s(text)
    if _APPROX_END_RE.search(t) and _near_hour_pillar_boundary(time_val):
        return "TIME_APPROX_AT_BOUNDARY"
    if not _AMPM_WORD_RE.search(t):
        hh = int(time_val[:2])
        raw_hour = re.search(r"(?<!\d)(\d{1,2})\s*(?:시|:)", t)
        htok = raw_hour.group(1) if raw_hour else ""
        if 1 <= hh <= 12 and not (len(htok) == 2 and htok.startswith("0")):
            return "TIME_AMBIGUOUS_AMPM"
    return None


def _damerau1(a: str, b: str) -> bool:
    """편집거리(인접 글자 자리바꿈 포함) 1 이하인가."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = [i for i in range(la) if a[i] != b[i]]
        if len(diff) == 1:
            return True
        if len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]]:
            return True
        return False
    if la > lb:
        a, b = b, a
    i = j = 0
    used = False
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        elif used:
            return False
        else:
            used = True
            j += 1
    return True


def detect_email_typo(email):
    """흔한 메일 도메인과 한 글자 차이(예: gamil.com · gmial.com · naver.con)면 그 도메인을 돌려준다."""
    e = _s(email).lower()
    if "@" not in e:
        return None
    domain = e.rsplit("@", 1)[1]
    if not domain or domain in _KNOWN_MAIL_DOMAINS:
        return None
    for k in _KNOWN_MAIL_DOMAINS:
        if _damerau1(domain, k):
            return k
    return None


def parse_gender_text(text):
    t = re.sub(r"\s+", "", _s(text)).lower()
    if not t:
        return None
    if t in ("m", "male") or any(k in t for k in ("남성", "남자", "아들", "아드님")) or t == "남":
        return "male"
    if t in ("f", "female") or any(k in t for k in ("여성", "여자", "딸", "따님")) or t == "여":
        return "female"
    if "남" in t:
        return "male"
    if "여" in t:
        return "female"
    return None


_EXACT_TOPIC = {
    "연애": "love", "연애결혼": "love", "연애·결혼": "love", "사랑": "love", "love": "love",
    "일": "work", "일이직": "work", "일·이직": "work", "이직": "work", "취업": "work", "work": "work",
    "임신": "baby", "임신아기": "baby", "임신·아기": "baby", "아기": "baby", "baby": "baby",
    "재물": "wealth", "재물돈길": "wealth", "재물·돈길": "wealth", "돈": "wealth", "wealth": "wealth",
    "인연": "relation", "인연귀인": "relation", "인연·귀인": "relation", "귀인": "relation",
    "관계": "relation", "사람관계": "relation", "relation": "relation",
    "2027신년": "newyear", "2027신년운세": "newyear", "신년": "newyear", "신년운세": "newyear",
    "2027": "newyear", "정미": "newyear", "newyear": "newyear",
}
_TOPIC_HINTS = [
    ("newyear", ("2027신년", "2027", "신년", "정미")),
    ("love", ("연애", "결혼", "사랑")),
    ("baby", ("임신", "아기", "태몽")),
    ("wealth", ("재물", "돈길", "돈", "금전")),
    ("work", ("일·이직", "일이직", "이직", "취업", "직장", "직업", "work")),
    ("relation", ("인연·귀인", "인연귀인", "귀인", "관계", "인연", "사람")),
]


def parse_topic_text(text):
    raw = _s(text)
    if not raw:
        return None
    compact = re.sub(r"[\s·ㆍ\-_/()]+", "", raw).lower()
    if compact in _EXACT_TOPIC:
        return _EXACT_TOPIC[compact]
    # 선택지 목록이 통째로 들어온 경우 가장 먼저 나오는 갈래를 고른다
    low = raw.lower()
    best = None
    for topic, hints in _TOPIC_HINTS:
        for h in hints:
            i = low.replace(" ", "").find(h.replace(" ", ""))
            if i >= 0 and (best is None or i < best[0]):
                best = (i, topic)
    return best[1] if best else None


def parse_city_text(text):
    """도시 별칭 → topic_maker CITY 이름(73곳). 못 찾으면 ('서울', False).

    2026-12-23 city73: 무료 화면의 73개 도시 이름을 먼저 찾는다(긴 이름부터).
    '경남 진주'처럼 지역과 도시가 함께 오면 지역 별칭(경남→창원)보다
    도시 이름(진주)을 먼저 택한다 — 예전 '진주→부산' 같은 오매핑을 없앴다.
    """
    t = _s(text)
    if not t:
        return "서울", False
    compact = re.sub(r"\s+", "", t).lower()
    names = sorted(CITY_NAMES, key=len, reverse=True)
    for n in names:
        if compact == n.lower() or compact.startswith(n.lower()):
            return n, True
    for n in names:
        if n.lower() in compact:
            return n, True
    for alias in sorted(CITY_ALIASES, key=len, reverse=True):
        if alias.lower() in compact:
            return CITY_ALIASES[alias], True
    return "서울", False


def normalize_email(raw):
    t = _s(raw)
    if not t or "*" in t:
        return None   # 마스킹된 payment.email 등은 쓰지 않는다
    m = _EMAIL_RE.search(t)
    if not m:
        return None
    e = m.group(0).strip(".").lower()
    if len(e) > 254 or ".." in e:
        return None
    return e


def _clean_worry(w):
    s = _s(w)
    if not s:
        return ""
    if re.fullmatch(r"(없음|없어요|없습니다|없음\.|-|—|n/?a|딱히\s*없음|딱히\s*없어요|특별히\s*없음)", s, re.I):
        return ""
    return s[:120]


# ---------------------------------------------------------------------------
# 풀이 번호(draft code) — 2026-12-23 fix84
#   웹(paljagyeol.com)이 결제 버튼에서 POST /api/drafts 로 입력값을 맡기고 받는 8자리 번호.
#   래피드 설문에 이 번호가 들어오면 draft_codes 에서 입력값을 찾아 즉시 주문을 만든다.
#   이메일은 래피드 주문의 payment.email 을 쓴다(초안에 저장하지 않음).
# ---------------------------------------------------------------------------
DRAFT_CODE_ALPHABET = db.DRAFT_CODE_ALPHABET          # 0·O·1·I 제외 32자
_DRAFT_CODE_RE = re.compile(r"^[" + DRAFT_CODE_ALPHABET + r"]{8}$")
_TIME24_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
MAX_DRAFT_WORRIES = 3
MAX_DRAFT_NAME = 20
MAX_DRAFT_WORRY_LEN = 120

# 래피드 상품 코드 → 팔자결 상품 id
LATPEED_PRODUCT_MAP = {
    "edfxr": "newyear_990",
    "nmmwr": "topic_990",
    "gm68x": "topic_9900",
    "3yjn5": "topic_19800",
}

_DRAFT_ERROR_HINT = {
    "DRAFT_CODE_INVALID": "풀이 번호를 찾을 수 없음(오입력·없는 번호) — 고객 확인 필요",
    "DRAFT_CODE_EXPIRED": "풀이 번호 24시간 만료 — 고객에게 번호 다시 받기 안내 필요",
    "DRAFT_CODE_USED": "이미 사용된 풀이 번호 — 중복 결제·번호 재사용 확인 필요",
}

# 2026-12-26 v2 — 고른 상태를 알아보지 못해 '발송 보류'한 결제(운영자 알림 문구 · 개인정보 없음).
#   고객이 쓴 '기타' 문장은 알림에 싣지 않는다(개인정보 0). 알림의 주문 해시로 주문 원문을 찾아 확인한다.
_STATUS_HOLD_HINT = {
    "LOVE_STATUS_UNRECOGNIZED": "연애 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
    "WEALTH_STATUS_UNRECOGNIZED": "재물 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
    "RELATION_STATUS_UNRECOGNIZED": "인연 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
    "WORK_STATUS_UNRECOGNIZED": "일 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
    "BABY_STATUS_UNRECOGNIZED": "임신·아기 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
    "BABY_STATUS_HOLD_LOSS": "임신·아기: 유산·계류·사산·중단·잃·보냈 문장 — 임신 책을 보내면 안 되는 내용이라 발송 보류. 임신 중으로 바꿔 보내지 말고 고객에게 직접 안내·처리",
    "BABY_STATUS_HOLD_BIRTH": "임신·아기: 출산했·출산한 지·애 낳았 문장 — 이미 출산해 임신 중이 아님. 발송 보류. 임신 책 보내지 말고 고객에게 직접 안내·처리",
}


class DraftInputError(ValueError):
    """POST /api/drafts 입력 오류(기본 400 · 상태 미확인은 422). message에는 개인정보를 넣지 않는다."""

    def __init__(self, code: str, message: str, http_status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


def resolve_draft_product_id(raw):
    """팔자결 상품 id(newyear_990…) 또는 래피드 상품 코드(edFxr/nmmWR/gm68X/3yJN5) → 상품 id."""
    s = _s(raw)
    if not s:
        return None
    if s in config.PRODUCTS:
        return s
    return LATPEED_PRODUCT_MAP.get(s.lower())


def normalize_draft_code(raw):
    """'abcd-2345' · ' ABCD2345 ' · 'ABCD2345 입니다' → 'ABCD2345' (형식이 안 맞으면 None)."""
    t = _s(raw).upper()
    if not t:
        return None
    compact = re.sub(r"[\s\-_]", "", t)
    if _DRAFT_CODE_RE.match(compact):
        return compact
    for tok in re.findall(r"[A-Z0-9]{8}", re.sub(r"[^A-Z0-9]+", " ", t)):
        if _DRAFT_CODE_RE.match(tok):
            return tok
    return None


def find_draft_code(pairs) -> dict:
    """설문 forms[] 평탄화 결과에서 풀이 번호를 찾는다.

    - 질문 이름에 '풀이 번호/풀이 코드/draft code' 가 있으면 답을 그대로 읽는다(형식 오류도 present).
    - 질문 이름이 없어도, 8자리 코드 모양의 답이 DB에 실제로 있으면 그 번호로 인정한다.
    - 아무것도 없으면 present=False → 기존 8문항 자유 입력 경로(하위 호환).
    """
    labeled = None
    for q, a in pairs:
        qq = re.sub(r"\s+", "", q).lower()
        if ("풀이번호" in qq or "풀이코드" in qq or "draftcode" in qq
                or ("번호" in qq and ("풀이" in qq or "코드" in qq))):
            labeled = _s(a)
            break
    if labeled is not None:
        return {"present": True, "value": normalize_draft_code(labeled), "labeled": True}
    for q, a in pairs:
        for tok in re.findall(r"[A-Za-z0-9]{8}", _s(a)):
            up = tok.upper()
            if _DRAFT_CODE_RE.match(up) and db.get_draft(up):
                return {"present": True, "value": up, "labeled": False}
    return {"present": False, "value": None, "labeled": False}


# ---------------------------------------------------------------------------
# 2026-12-27 bundle_conv_v1 — 래피드 customParams.draft (안전 로그 · 폴백)
#   · 기록하는 것은 hasCustomParams / hasDraftKey 두 불리언뿐. 원문·이름·메일·번호는 남기지 않는다.
#   · 손님이 적은 번호 우선. 비었거나(형식 오류) 틀렸을(없음·사용됨·만료) 때만 customParams.draft 로 찾는다.
#   · 상품·금액 검증은 _order_from_draft 그대로.
# ---------------------------------------------------------------------------
def _find_custom_params(obj, _depth=0):
    """페이로드 안(주로 payment)의 customParams 객체만 찾는다. 없으면 None."""
    if _depth > 6 or not isinstance(obj, dict):
        return None
    for key in ("customParams", "custom_params"):
        if key in obj:
            val = obj.get(key)
            if isinstance(val, str):
                try:
                    val = json.loads(val)
                except Exception:
                    val = None
            return val if isinstance(val, dict) else {}
    for key in ("payment", "data", "payload"):
        sub = obj.get(key)
        if isinstance(sub, dict):
            got = _find_custom_params(sub, _depth + 1)
            if got is not None:
                return got
    return None


def custom_draft_info(payload) -> dict:
    """customParams 존재 여부·draft 키 존재 여부(bool)와 정규화된 draft 번호만 돌려준다(원문 반환 없음)."""
    cp = _find_custom_params(payload) if isinstance(payload, dict) else None
    has_cp = cp is not None
    has_key = bool(has_cp and "draft" in cp)
    code = None
    if has_key:
        raw = cp.get("draft")
        if isinstance(raw, (str, int)) and not isinstance(raw, bool):
            code = normalize_draft_code(str(raw))
    return {"hasCustomParams": has_cp, "hasDraftKey": has_key, "code": code}


def resolve_draft_info(pairs, payload) -> dict:
    """손님이 적은 풀이 번호 우선. 비었거나 틀렸을 때만 customParams.draft 로 대체(둘이 다르면 손님 입력 우선)."""
    info = find_draft_code(pairs)
    cp = custom_draft_info(payload)
    meta = {"hasCustomParams": cp["hasCustomParams"], "hasDraftKey": cp["hasDraftKey"]}
    code = info.get("value")
    usable = False
    if info.get("present") and code:
        try:
            usable = _draft_status(db.get_draft(code)) == "ok"
        except Exception:
            usable = False
    if info.get("present") and usable:
        out = dict(info, source="typed")
    elif cp.get("code"):
        out = {"present": True, "value": cp["code"], "labeled": False, "source": "customParams"}
    else:
        out = dict(info, source=("typed" if info.get("present") else None))
    out.update(meta)
    return out


def parse_draft_input(body: dict) -> dict:
    """POST /api/drafts 본문 → 저장할 입력값(payload). 이미 웹에서 검증한 값을 서버에서도 다시 확인한다.

    저장하는 것: 상품·갈래·이름(선택)·생년월일·음력/윤달·시각/모름·도시·성별·임신아기 상황·고민(최대 3).
    이메일은 받지도 저장하지도 않는다(래피드 payment.email 사용).
    """
    if not isinstance(body, dict):
        raise DraftInputError("INVALID_INPUT", "요청 본문이 올바르지 않습니다.")
    product_id = resolve_draft_product_id(body.get("productId") or body.get("product_id"))
    if not product_id or product_id not in config.PRODUCTS:
        raise DraftInputError("UNKNOWN_PRODUCT", "없는 상품입니다.")
    product = config.PRODUCTS[product_id]

    topic_raw = _s(body.get("topic")).lower()
    if product_id == "newyear_990":
        topic = "newyear"
    else:
        topic = parse_topic_text(topic_raw) if topic_raw else None
        if not topic:
            raise DraftInputError("TOPIC_INVALID", "갈래(주제)를 확인해 주세요.")
        if topic == "newyear":
            # 2026-12-25 ny2990: 2027 신년 결은 2,990원 상품(newyear_990) 전용.
            # 990원 핵심 한 장 등 다른 상품으로 2027 신년을 고르는 경로는 없다.
            raise DraftInputError("TOPIC_NOT_SUPPORTED_FOR_PDF", "이 상품은 2027 신년 갈래를 고를 수 없습니다.")
        elif topic not in config.ALLOWED_TOPICS:
            raise DraftInputError("TOPIC_INVALID", "갈래(주제)를 확인해 주세요.")

    name_raw = _s(body.get("name"))
    if len(name_raw) > MAX_DRAFT_NAME:
        raise DraftInputError("NAME_TOO_LONG", f"이름은 {MAX_DRAFT_NAME}자 이하여야 합니다.")
    name = name_raw or None

    b = body.get("birth")
    if not isinstance(b, dict):
        b = {"y": body.get("birthY", body.get("year")), "m": body.get("birthM", body.get("month")),
             "d": body.get("birthD", body.get("day"))}
    try:
        y = int(b.get("y", b.get("year")))
        mo = int(b.get("m", b.get("month")))
        dd = int(b.get("d", b.get("day")))
    except Exception:
        raise DraftInputError("BIRTH_INVALID", "생년월일을 숫자로 넣어 주세요.")
    if not (1921 <= y <= 2026) or not (1 <= mo <= 12) or not (1 <= dd <= 31):
        raise DraftInputError("BIRTH_OUT_OF_RANGE", "생년월일을 확인해 주세요.")

    lunar = bool(body.get("lunar")) or str(body.get("calendar") or "").lower() == "lunar"
    leap = bool(body.get("leap")) if lunar else False
    try:
        if lunar:
            check_lunar_date(y, mo, dd, leap)
        else:
            if date(y, mo, dd) > date.today():
                raise DraftInputError("BIRTH_FUTURE", "오늘 이후 생년월일은 넣을 수 없어요.")
    except PermanentError as e:
        raise DraftInputError(e.code, "생년월일을 확인해 주세요.")
    except DraftInputError:
        raise
    except ValueError:
        raise DraftInputError("BIRTH_INVALID_DATE", "생년월일을 확인해 주세요.")

    unknown_time = bool(body.get("unknownTime") if "unknownTime" in body else body.get("unknown_time"))
    time_val = body.get("time")
    time_val = str(time_val).strip() if time_val not in (None, "") else None
    if time_val is not None and not _TIME24_RE.match(time_val):
        raise DraftInputError("TIME_INVALID", "태어난 시각은 HH:MM 형식이어야 합니다.")
    if unknown_time:
        time_val = None
    if not time_val and not unknown_time:
        raise DraftInputError("TIME_REQUIRED", "태어난 시각을 넣거나 모른다고 표시해 주세요.")

    city_raw = _s(body.get("city")) or "서울"
    if len(city_raw) > 30:
        raise DraftInputError("CITY_INVALID", "도시 이름이 너무 깁니다.")
    city, _city_matched = parse_city_text(city_raw)

    g = str(body.get("gender") or body.get("sex") or "").strip().lower()
    gender = {"m": "male", "male": "male", "남": "male", "남성": "male",
              "f": "female", "female": "female", "여": "female", "여성": "female"}.get(g)
    if not gender:
        if product_id == "newyear_990":
            gender = "female"   # 신년 990은 성별을 묻지 않는다(풀이 계산에 쓰지 않음)
        else:
            raise DraftInputError("GENDER_INVALID", "성별을 골라 주세요.")

    baby_status = _s(body.get("babyStatus") if "babyStatus" in body else body.get("baby_status")) or None
    if baby_status and len(baby_status) > 60:
        raise DraftInputError("BABY_STATUS_INVALID", "상황은 60자 이하여야 합니다.")
    if topic == "baby" and not baby_status:
        # v4: 결제 전 확인 — 상태를 안 고르면 422 + 안내(임의 기본값 금지)
        raise DraftInputError("BABY_STATUS_MISSING", _STATUS_PICK_MESSAGE, http_status=422)

    # fix90 — 임신·아기만: 동의 창에서 '동의하고 계속하기'를 누른 시각(클라이언트 ISO).
    # 없거나 형식이 이상하면 None → app.py가 접수 시각(db.now_iso())으로 기록한다.
    consent_at = None
    if topic == "baby":
        craw = _s(body.get("sensitiveConsentAt") if "sensitiveConsentAt" in body else body.get("sensitive_consent_at"))
        if craw and len(craw) <= 40:
            try:
                dt = datetime.fromisoformat(craw.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                if dt <= datetime.now(timezone.utc) + timedelta(minutes=10):
                    consent_at = craw
            except Exception:
                consent_at = None

    wraw = body.get("worries")
    worries = []
    if wraw is not None:
        if isinstance(wraw, str):
            wraw = [wraw]
        if not isinstance(wraw, list):
            raise DraftInputError("WORRIES_INVALID", "고민은 목록으로 넣어 주세요.")
        if len(wraw) > MAX_DRAFT_WORRIES:
            raise DraftInputError("WORRIES_TOO_MANY", f"고민은 {MAX_DRAFT_WORRIES}개까지 담을 수 있습니다.")
        for w in wraw:
            c = _clean_worry(w)
            if not c:
                continue
            c = c[:MAX_DRAFT_WORRY_LEN]
            if c not in worries:
                worries.append(c)

    status_label_raw = _s(body.get("statusLabel") if "statusLabel" in body else body.get("status")) or None

    # 2026-12-26 v4 (클로드 지적) — 보류는 돈을 받기 전에. POST /api/drafts 단계에서
    #   '기타' 상태를 못 알아보거나 baby 상태가 비어 있으면 422 + 안내로 거른다(임의 기본값 금지).
    if topic == "baby":
        if _status_label_for("baby", baby_status) is None:
            _code = _status_hold_code("baby", baby_status) or "BABY_STATUS_UNRECOGNIZED"
            raise DraftInputError(
                _code,
                _STATUS_PICK_MESSAGE if _code.startswith("BABY_STATUS_HOLD_") else _STATUS_PICK_ETC_MESSAGE,
                http_status=422,
            )
    elif topic in ("love", "work", "wealth", "relation"):
        if not status_label_raw:
            if topic == "work":
                # work 는 웹훅 단계(_order_from_draft)에서 상태가 없으면 WORK_STATUS_MISSING 으로 보류된다.
                #   돈을 받기 전에 같은 이유로 미리 거른다.
                raise DraftInputError("WORK_STATUS_MISSING", _STATUS_PICK_MESSAGE, http_status=422)
        elif _status_label_for(topic, status_label_raw) is None:
            raise DraftInputError(
                _status_hold_code(topic, status_label_raw) or _STATUS_UNRECOGNIZED_CODE[topic],
                _STATUS_PICK_ETC_MESSAGE,
                http_status=422,
            )
    return {
        "productId": product_id,
        "topic": topic,
        "name": name,
        "birth": {"y": y, "m": mo, "d": dd},
        "lunar": lunar,
        "leap": leap,
        "time": time_val,
        "unknownTime": bool(unknown_time or not time_val),
        "city": city,
        "gender": gender,
        "babyStatus": baby_status if topic == "baby" else None,
        "statusLabel": status_label_raw,
        "worries": worries,
        "sensitiveConsentAt": consent_at,
    }


# ---------------------------------------------------------------------------
# 페이로드 해석
# ---------------------------------------------------------------------------
def _payload_meta(payload: dict) -> dict:
    """결제 객체·상품명 후보·식별자 후보를 방어적으로 추출한다."""
    if not isinstance(payload, dict):
        raise PermanentError("INVALID_PAYLOAD")
    payment = payload.get("payment")
    if not isinstance(payment, dict):
        payment = {}
    ptype = _s(payload.get("type") or payment.get("type") or "")

    def pick(obj, *keys):
        for k in keys:
            if isinstance(obj, dict) and obj.get(k) not in (None, ""):
                return obj.get(k)
        return None

    product_nodes = [payload, payment]
    for key in ("product", "item", "order", "content"):
        n = payload.get(key)
        if isinstance(n, dict):
            product_nodes.append(n)
    pnames = []
    for n in product_nodes:
        for k in ("productName", "product_name", "productTitle", "product_title", "itemName", "item_name",
                  "title", "name" if (n is not payment) else None):
            if k and isinstance(n, dict) and n.get(k):
                pnames.append(_s(n.get(k)))
    # payment.name 은 결제자 이름(마스킹)일 수 있으므로 상품명 후보에서는 뺀다
    raw_ids = []
    for n in product_nodes:
        for k in ("productId", "product_id", "paymentId", "payment_id", "transactionId", "transaction_id",
                  "orderId", "order_id", "merchantUid", "merchant_uid", "id"):
            v = n.get(k) if isinstance(n, dict) else None
            if v not in (None, ""):
                raw_ids.append(f"{k}={v}")
    return {"payment": payment, "type": ptype, "product_names": pnames, "raw_ids": raw_ids}


def extract_primary_key(payload: dict, headers: dict, raw: str) -> str:
    """멱등성 키 원천: 결제 식별자 → 헤더 webhook-id → 본문 해시 순."""
    meta = _payload_meta(payload)
    for v in meta["raw_ids"]:
        return "id:" + v
    for hk in ("webhook-id", "x-webhook-id", "x-latpeed-delivery", "x-request-id"):
        for k, v in (headers or {}).items():
            if k.lower() == hk and v:
                return "hdr:" + str(v)
    return "body:" + hashlib.sha256((raw or "").encode("utf-8")).hexdigest()


def resolve_product_id(amount: int, product_names: list, fields: dict, has_topic_question: bool):
    name_txt = re.sub(r"\s+", "", " ".join(product_names or []))
    # 2026-12-31 v33: 20% 쿠폰(KAKAO20)이 적용된 결제 금액 → 상품 id (정가 금액과 겹치지 않음)
    if amount in COUPON_PRICE_TO_PRODUCT:
        return COUPON_PRICE_TO_PRODUCT[amount]
    if amount == 990:
        if fields.get("topic_raw") and parse_topic_text(fields["topic_raw"]) == "newyear":
            return "newyear_990"
        if "신년" in name_txt or "2027" in name_txt:
            return "newyear_990"
        if "핵심" in name_txt or "한장" in name_txt:
            return "topic_990"
        if fields.get("topic_raw"):
            return "topic_990"
        if not has_topic_question:
            # 갈래 질문이 없는 990 설문은 2027 신년 전용 상품뿐이다
            return "newyear_990"
        return "topic_990"
    if amount == 2990:
        # 2026-12-25 ny2990: 2027 신년 결 2,990원 (유일한 2,990원 상품)
        return "newyear_990"
    if amount == 9900:
        return "topic_9900"
    if amount == 19800:
        return "topic_19800"
    return None


# ---------------------------------------------------------------------------
# 2026-12-26 P0 (v2) — 사이트 상태 라벨(index.html QST[topic].st[].t) → topic_maker #sta 라벨 전수 매핑
#   · 사이트가 보내는 statusLabel 은 #sta 옵션 문구(topic_maker_v2.html TOP[topic].st)와 글자가 다르다
#     (예: love '이별·재회' vs #sta '헤어진 사람이 생각나요', wealth '월급에 부업도 해요' 등).
#   · '기타(직접 적기)'는 사이트가 love·work·wealth·relation 은 '기타 · <한 줄>' 로,
#     baby 는 접두어 없이 babyStatus=<한 줄> 로 보낸다(index.html je.stl / askIn()).
#     → 키워드로 상태를 고른다. 아는 말을 못 찾으면 None(발송 보류 + 운영자 알림)으로 돌려준다.
#       (v2 · 클로드·뮤즈 지적: 첫 상태로 조용히 넘기면 엉뚱한 책이 나간다)
#     → 입력 문장은 _status_note_for() 로 꺼내 주문(status_note)에 보존한다.
#   · 매핑표에 없는 값(기타 포함)은 모두 None(발송 보류) — 조용히 넘기지 않는다.
#   · love '기타' 키워드 충돌 차례(v2): 이별 > 결혼 앞 > 기혼 > 연애 중 (그 뒤 썸).
#   2026-12-26 v3 (클로드 지적 5건) —
#     · baby: 유산|계류|사산|중단|잃|보냈 · 출산했|출산한 지|애 낳았 → 맨 앞에서 None(발송 보류 + 운영 알림, _STATUS_HOLD_RULES)
#     · baby: 배란 → 시험관이 아니라 '자연스럽게 기다리고 있어요'
#     · love: 낱말 하나 '약속' 제거(약속을 자꾸 어겨요 → 결혼 앞 아님) · 결혼 약속만 결혼 앞
#     · love: 헤어질까·헤어질지 → 연애 중이에요 · 이혼할까·이혼할지 → 기혼이에요 (아직 안 헤어진 분 · 이별 규칙보다 먼저)
#   2026-12-26 v4 (클로드 지적) —
#     · baby: '준비|안 돼|안 생|미루|무서워서' + '임신 중' 표지 없음 → '지금 임신 중이에요' 규칙 건너뜀
#     · POST /api/drafts: 기타 미인식 · baby 상태 미선택/미인식 → 422 + '지금 상황에 가까운 것을 하나만 골라 주세요'
# ---------------------------------------------------------------------------
_STATUS_ALIASES = {
    "love": {
        "솔로·썸": "지금은 혼자예요",
        "솔로·새 인연": "지금은 혼자예요",
        "썸": "썸이 있어요",
        "썸·짝사랑": "썸이 있어요",
        "연애 중": "연애 중이에요",
        "권태기·연락이 뜸": "연애 중이에요",
        "이별·재회": "헤어진 사람이 생각나요",
        "재회·이별 후": "헤어진 사람이 생각나요",
        "결혼 앞": "결혼을 앞두고 있어요",
        "결혼 준비": "결혼을 앞두고 있어요",
        "기혼": "기혼이에요",
    },
    "work": {
        "취업 준비": "취업을 준비하고 있어요",
        "처음 준비": "취업을 준비하고 있어요",
        "계속 떨어짐": "취업을 준비하고 있어요",
        "재직·이직": "이직을 생각하고 있어요",
        "이직 고민": "이직을 생각하고 있어요",
        "복귀·경력 전환": "이직을 생각하고 있어요",
        "승진·연봉 협상": "이직을 생각하고 있어요",
        "창작·프리랜서": "내 일을 시작하고 싶어요",
        "프리랜서·창업": "내 일을 시작하고 싶어요",
        "학생": "취업을 준비하고 있어요",
        "사업": "내 일을 시작하고 싶어요",
        "쉬는 중": "쉬면서 방향을 찾고 있어요",
        "공백기가 길어요": "쉬면서 방향을 찾고 있어요",
    },
    "baby": {
        "자연 기다림": "자연스럽게 기다리고 있어요",
        "시험관·시술": "시험관이나 인공수정을 준비해요",
        "임신 중": "지금 임신 중이에요",
        "임신 초기예요 (4~12주)": "지금 임신 중이에요",
        "임신 중이에요 (13주 이후)": "지금 임신 중이에요",
        "임신 후기예요 (28주 이후)": "지금 임신 중이에요",
        "병원에서 출산 날짜를 고르래요": "지금 임신 중이에요",
        "둘째를 생각하고 있어요": "자연스럽게 기다리고 있어요",
        "쉬었다가 다시 준비하려고 해요": "자연스럽게 기다리고 있어요",
    },
    "wealth": {
        # topic_maker wealth #sta 는 4종뿐이라 대응 항목이 없는 라벨(연금·임대·투자 / 휴직)은 기본(첫 상태)으로 보낸다.
        #  · 실측: topic_maker_v2.html(report2)에서 wealth 는 $('sta') 값을 본문에 쓰지 않는다(결과물 영향 0, 기록용).
        "월급에 부업도 해요": "프리랜서·부업 중이에요",
        "내 일을 해요(사업·프리랜서)": "사업·가게를 해요",
        "연금·임대·투자로 들어와요": "직장에서 월급 받아요",
        "휴직 중이에요": "직장에서 월급 받아요",
        "지금은 쉬고 있어요·구직 중이에요": "학생·취업 준비 중이에요",
    },
    "relation": {},
}

# '기타' 문장 키워드 규칙(위에서부터 먼저 맞는 것). 아는 말을 못 찾으면 None(발송 보류 + 운영자 알림).
#   2026-12-26 v2 — 클로드·뮤즈 지적 반영:
#     · love 충돌 차례: 이별 > 결혼 앞 > 기혼 > 연애 중 (그 뒤 썸)
#         「남편과 헤어졌어요」 → 이별 먼저 → '헤어진 사람이 생각나요' (기혼 아님)
#     · baby 첫째·둘째·터울 → '자연스럽게 기다리고 있어요'
_STATUS_ETC_RULES = {
    "love": [
        # 0-a) 2026-12-26 v3 — 이미 헤어진·이혼한 사실이 분명한 표지 (「전 남친이 … 또 헤어질까요」 같은 재회 질문은 헤어질까보다 이쪽)
        (r"이별|재회|전\s*남친|전\s*여친|전남친|전여친|다시\s*만|돌아오|끝난\s*인연|놓친\s*인연|헤어졌|이혼했", "헤어진 사람이 생각나요"),
        # 0-b) v3 — 아직 헤어지지·이혼하지 않은 고민은 이별 키워드(헤어·이혼)보다 먼저 받는다
        #    · 「헤어질까 고민이에요」 → 연애 중이에요 · 「이혼할까 고민이에요」 → 기혼이에요
        #    · 배우자(남편·아내…)가 함께 나온 「헤어질까」는 기혼이에요 (예: 남편과 헤어질까 고민이에요)
        (r"이혼할까|이혼할지", "기혼이에요"),
        (r"(?:남편|아내|와이프|신랑|부부|시댁|처가|기혼|유부|결혼\s*(?:한|했)).*(?:헤어질까|헤어질지)|(?:헤어질까|헤어질지).*(?:남편|아내|와이프|신랑|부부|시댁|처가|기혼|유부|결혼\s*(?:한|했))", "기혼이에요"),
        (r"헤어질까|헤어질지", "연애 중이에요"),
        # 1) 이별 — 가장 먼저
        (r"이혼|헤어|이별|재회|전\s*남친|전\s*여친|전남친|전여친|다시\s*만|돌아오|끝난\s*인연|놓친\s*인연", "헤어진 사람이 생각나요"),
        # 2) 결혼 앞 — '결혼 생활·결혼한' 같은 기혼 표현은 아래 3)에서 받도록 '결혼 + 앞/준비/날짜/할…'만 받는다
        #    v3: 낱말 하나 '약속' 제거(「약속을 자꾸 어겨요」가 결혼 앞으로 가던 것) — '결혼 약속'만 결혼 앞으로 받는다
        (r"결혼[을은이도]?\s*(?:앞|준비|날짜|할|해요|하려|할까|예정|언제|생각|계획|식|약속)|곧\s*결혼|프러포즈|상견례|예식|웨딩|신혼\s*집", "결혼을 앞두고 있어요"),
        # 3) 기혼
        (r"부부|남편|아내|와이프|신랑|시댁|처가|시아버지|장모|결혼\s*생활|기혼|유부|신혼|결혼\s*(?:한|했)|아이\s*(?:아빠|엄마)", "기혼이에요"),
        # 4) 연애 중
        (r"연애|사귀|남친|여친|애인|연인|만났|만나는|만나고\s*있|권태기|연락이\s*뜸", "연애 중이에요"),
        # 5) 썸
        (r"썸|짝사랑|고백|소개팅|마음이\s*있|호감", "썸이 있어요"),
    ],
    "work": [
        (r"시험|자격|공무원", "시험을 준비하고 있어요"),
        (r"창작|프리랜서|사업|가게|창업|내\s*일|자영업|스토어|블로그", "내 일을 시작하고 싶어요"),
        (r"쉬는\s*중|쉬고|쉬었|휴직|공백|백수|경력\s*단절", "쉬면서 방향을 찾고 있어요"),
        (r"재직|이직|승진|연봉|협상|퇴사|사직|직장|계약직|전환|직무|바꿔|바꿀|옮기|그만두|늦지|늦을까|다른\s*일", "이직을 생각하고 있어요"),
        (r"취업|구직|준비|학생|신입|졸업|지원|면접|합격", "취업을 준비하고 있어요"),
    ],
    "baby": [
        # v3: 유산·계류·사산·중단·잃·보냈 · 출산했·출산한 지·애 낳았 은 아래 규칙보다 맨 앞에서 보류(_STATUS_HOLD_RULES)
        # v3: '배란'은 시험관이 아니라 자연 기다림으로 내렸다
        (r"시험관|인공수정|배아|이식|시술|난임|주사", "시험관이나 인공수정을 준비해요"),
        (r"\d+\s*주|임신\s*중|임신\s*\d|임신\s*초기|임신\s*후기|임신했|막달|만삭|출산|태아|예정일", "지금 임신 중이에요"),
        (r"첫째|둘째|터울|형제|자매|배란", "자연스럽게 기다리고 있어요"),
        (r"자연|기다", "자연스럽게 기다리고 있어요"),
        (r"갖고\s*싶|갖고싶|언젠가|계획|생각\s*중|준비", "언젠가 아이를 갖고 싶어요"),
    ],
    "wealth": [
        (r"부업|투잡|N잡|알바|프리랜서|부수입|겸업", "프리랜서·부업 중이에요"),
        (r"사업|가게|창업|동업|자영업|매장|카페|스토어|쇼핑몰", "사업·가게를 해요"),
        (r"휴직", "직장에서 월급 받아요"),
        (r"학생|취업|구직|쉬고|쉬는|백수|공백", "학생·취업 준비 중이에요"),
    ],
    "relation": [
        (r"가족|부모|어머니|아버지|엄마|아빠|시댁|처가|형제|자매|남편|아내|자식|아이", "가족 사이가 고민이에요"),
        (r"직장|동료|상사|팀장|회사|거래처|고객", "직장·동료 사이가 고민이에요"),
        (r"친구|절친|동창", "친구 사이가 고민이에요"),
        (r"모임|이웃|동호회|선배|후배", "모임·이웃 사이가 고민이에요"),
    ],
}

# 2026-12-26 v3 — '기타' 문장이라도 **임신 책을 보낼 수 없는 내용**은 키워드 규칙보다 맨 앞에서 발송 보류(None + 운영 알림).
#   (클로드 지적: 「임신했다가 유산했어요」「임신 중단」「아이를 보냈어요」·「출산했어요」「출산한 지 두 달」이 '지금 임신 중이에요' 책으로 가고 있었다)
#   · 유산·계류·사산·중단·잃·보냈 → BABY_STATUS_HOLD_LOSS
#   · 출산했·출산한 지·애 낳았  → BABY_STATUS_HOLD_BIRTH (이미 출산 = 임신 중 아님)
#   알림에는 사유 코드만 싣고 고객 문장은 싣지 않는다.
_STATUS_HOLD_RULES = {
    "baby": [
        (r"유산|계류|사산|중단|잃|보냈", "BABY_STATUS_HOLD_LOSS"),
        (r"출산했|출산한\s*지|애\s*낳았", "BABY_STATUS_HOLD_BIRTH"),
    ],
}

# 2026-12-26 v4 (클로드 지적) — '준비|안 돼|안 생|미루|무서워서' 가 있고 '임신 중' 이 없으면
#   숫자+주·출산 같은 낱말 때문에 '지금 임신 중이에요' 책으로 보내지 않는다.
#   (「임신 준비 3주째예요」 · 「출산이 무서워서 미뤄요」 · 「임신이 안 돼요」)
#   · 다만 임신 중임이 분명한 표지(임신 중 · 임신 12주 · 임신 초기/후기 · 막달 · 만삭 · 태아 · 예정일 · 임신했)가
#     함께 있으면 가드하지 않는다(예: 「임신 20주인데 출산이 무서워요」 → 지금 임신 중이에요).
_STATUS_BABY_NOT_PREG = r"준비|안\s*돼|안\s*생|미루|무서워서"
_STATUS_BABY_PREG_CLEAR = r"임신\s*중|임신\s*\d+\s*주|임신\s*(?:초기|후기)|막달|만삭|태아|예정일|임신했"

# 2026-12-26 v4 — 결제 전(POST /api/drafts) 상태 확인 안내(고객 문장·개인정보 없음)
_STATUS_PICK_MESSAGE = "지금 상황에 가까운 것을 하나만 골라 주세요."
_STATUS_PICK_ETC_MESSAGE = "지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요."

# 상태를 고르지 못했을 때 올리는 보류 코드(운영자 알림에 그대로 실린다 → 주제가 보인다)
_STATUS_UNRECOGNIZED_CODE = {
    "love": "LOVE_STATUS_UNRECOGNIZED",
    "work": "WORK_STATUS_UNRECOGNIZED",
    "baby": "BABY_STATUS_UNRECOGNIZED",
    "wealth": "WEALTH_STATUS_UNRECOGNIZED",
    "relation": "RELATION_STATUS_UNRECOGNIZED",
}

_STATUS_ETC_PREFIXES = ("기타(직접 적기)", "기타(직접적기)", "기타, 직접 적을게요", "기타")


def _etc_text(raw):
    """'기타(직접 적기)'·'기타 · <한 줄>' 이면 그 문장(str, 없으면 ''), 기타가 아니면 None."""
    t = _s(raw)
    if not t or not t.startswith("기타"):
        return None
    rest = t
    for p in _STATUS_ETC_PREFIXES:
        if rest.startswith(p):
            rest = rest[len(p):]
            break
    rest = rest.lstrip(" ·:.-/,").strip()
    return rest


def _label_known(topic: str, t: str):
    for s in config.TOPICS[topic]["statuses"]:
        if _s(s) == t or _s(s).replace(" ", "") == t.replace(" ", ""):
            return s
    return None


def _label_alias(topic: str, t: str):
    tn = t.replace(" ", "")
    for k, v in _STATUS_ALIASES.get(topic, {}).items():
        if k == t or k.replace(" ", "") == tn:
            return v
    return None


def _status_hold_code(topic: str, raw):
    """임신·아기 '기타' 문장 중 임신 책을 보내면 안 되는 내용(유산·출산…)이면 그 사유 코드, 아니면 None."""
    rules = _STATUS_HOLD_RULES.get(topic)
    if not rules or not raw:
        return None
    t = _s(raw)
    if not t:
        return None
    if _label_known(topic, t) or _label_alias(topic, t):
        return None
    note = _etc_text(t)
    if note is None and topic == "baby":
        note = t
    if note is None:
        return None
    for pat, code in rules:
        if re.search(pat, note):
            return code
    return None


def _status_label_for(topic: str, raw):
    """설문의 '지금 상황/주수' 답을 topic_maker #sta 상태 라벨로 (매핑 불가·기타 아님 → None = 발송 보류)."""
    if topic not in config.TOPICS or not raw:
        return None
    t = _s(raw)
    if not t:
        return None
    # 0) 2026-12-26 v3 — 맨 앞: 유산·출산 등 임신 책을 보낼 수 없는 문장 → None(발송 보류 + 운영 알림)
    if _status_hold_code(topic, t):
        return None
    # 1) #sta 라벨과 같은 값(공백 무시)
    hit = _label_known(topic, t)
    if hit:
        return hit
    # 2) 사이트 QST 라벨 → #sta 라벨
    hit = _label_alias(topic, t)
    if hit:
        return hit
    # 3) '기타' 직접 입력 → 키워드로 고른다. 아는 말을 못 찾으면 None(발송 보류 + 운영자 알림).
    #    baby 는 사이트가 기타 문장을 접두어 없이 babyStatus 로 보낸다.
    note = _etc_text(t)
    if note is None and topic == "baby":
        note = t
    if note is not None:
        # v4: 임신 준비·미루·안 돼·무서워서 + 임신 중 표지 없음 → '지금 임신 중이에요' 규칙 건너뜀
        _baby_guard = (topic == "baby" and re.search(_STATUS_BABY_NOT_PREG, note)
                       and not re.search(_STATUS_BABY_PREG_CLEAR, note))
        for pat, label in _STATUS_ETC_RULES.get(topic, []):
            if re.search(pat, note):
                if _baby_guard and label == "지금 임신 중이에요":
                    continue
                return label
        return None
    # 4) 옛 설문의 합친 칸 '학생·사업·쉬는 중'은 어느 상태인지 알 수 없어 매핑하지 않는다(None → 발송 멈춤)
    if topic == "work" and ("학생·사업·쉬는중" in t.replace(" ", "")):
        return None
    # 5) 라벨 전체가 문장에 들어 있는 경우
    for s in config.TOPICS[topic]["statuses"]:
        if t and (t in s or s in t):
            return s
    return None


def _status_note_for(topic: str, raw):
    """주문에 보존할 '기타' 직접 입력 문장(없으면 None). '기타 · ' 접두어·baby 접두어 없음 모두 처리."""
    if topic not in config.TOPICS or not raw:
        return None
    t = _s(raw)
    if not t:
        return None
    note = _etc_text(t)
    if topic == "baby" and note is None and not _label_known(topic, t) and not _label_alias(topic, t):
        note = t
    if note is None:
        return None
    note = note.strip()[:60]
    return note or None


# --- v21: 상태별 채움 문장 겹침 판정 ------------------------------------------
_Q_JOSA_RE = re.compile(
    r"(으로부터|에서부터|에게서|한테서|입니다|입니까|이에요|예요|할까요|될까요|인가요|일까요|있을까요|있나요|있어요|"
    r"하나요|할까|될까|일까|인지|일지|까요|네요|어요|아요|해요|합니다|합니까|하면|하려면|해도|라도|이라도|이나|"
    r"까지|부터|에서|에게|한테|처럼|보다|으로|이랑|하고|께서|은|는|이|가|을|를|에|의|도|와|과|로|만|랑|나|요|까|다|죠)$")
_Q_STOP = frozenset([
    "지금", "요즘", "요새", "너무", "정말", "진짜", "어떻게", "무엇", "무슨", "어떤", "언제", "언제쯤", "어디", "누구", "왜",
    "제가", "저는", "나는", "내가", "나의", "내게", "제게", "좀", "더", "잘", "좋은", "좋을까", "좋을까요", "때", "때는", "해도",
    "될까", "될까요", "할까", "할까요", "있을까", "있을까요", "궁금해요", "궁금합니다", "싶어요", "같이", "계속", "다시", "먼저",
    "하면", "하는", "하기", "수", "것", "거", "게", "등", "및", "때문", "정도", "어느", "매일", "자꾸", "많이", "조금", "아주",
    "가장", "이렇게", "그렇게", "어떡하죠", "어떡해요", "어쩌죠", "있나요", "있어요", "하나요", "인가요", "일까요", "일까",
    "마음",
])
# 뜻이 겹치는 주제어 묶음 — 같은 묶음의 낱말이 손님 고민과 채움 문장 양쪽에 있으면 겹침으로 본다
_Q_THEMES = (
    ("인연", "인연", "짝", "남자친구", "여자친구", "남친", "여친", "애인", "소개팅", "솔로", "만남"),
    ("맞는사람", "잘 맞", "맞는 사람", "어울리", "이상형", "성격", "궁합"),
    ("연락", "연락", "톡", "문자", "답장", "읽씹", "카톡"),
    ("고백", "고백", "좋아하는 사람", "짝사랑", "마음 전"),
    ("결혼", "결혼", "약혼", "상견례", "프러포즈", "청혼"),
    ("다툼", "다투", "다툼", "싸우", "싸움", "싸웠", "갈등", "부딪", "충돌"),
    ("서운", "서운", "섭섭", "상처"),
    ("양가", "양가", "시댁", "처가", "시어머니", "장모", "시부모"),
    ("부부", "부부", "남편", "아내", "와이프", "신랑", "권태"),
    ("재회", "재회", "헤어", "이별", "다시 만나", "전 남친", "전 여친"),
    ("부업", "부업", "투잡", "알바", "부수입", "두 수입"),
    ("모으기", "모으", "모아", "모은", "저축", "적금", "목돈"),
    ("새는돈", "새는", "새요", "샐", "샌", "낭비", "씀씀이", "충동"),
    ("큰지출", "큰 지출", "큰돈", "큰 돈", "이사", "전세", "집값", "집을 사", "차를 사", "자동차", "결제"),
    ("손님", "손님", "고객", "의뢰", "홍보", "매출"),
    ("이직", "이직", "옮기", "옮겨", "옮길", "퇴사", "관두", "그만두", "그만둬"),
    ("합격", "합격", "취업", "취직", "입사", "지원", "서류", "공시"),
    ("면접", "면접"),
    ("연봉", "연봉", "승진", "평가", "급여", "월급"),
    ("시험", "시험", "자격증", "자격"),
    ("공부", "공부", "학습"),
    ("적성", "맞는 일", "적성", "직업", "진로", "뭘 해야", "무슨 일"),
    ("창업", "창업", "사업", "가게", "프리랜서", "내 일", "독립"),
    ("동료", "동료", "상사", "팀장", "선배", "후배", "직장", "회사", "윗사람"),
    ("가족", "가족", "부모", "엄마", "아빠", "어머니", "아버지", "형제", "자매", "언니", "오빠", "누나", "동생"),
    ("친구", "친구", "절교", "손절"),
    ("모임", "모임", "동호회", "이웃", "교회", "학부모", "단톡"),
    ("거절", "거절", "부탁"),
    ("시험관", "시험관", "인공수정", "시술", "이식"),
    ("임신", "임신", "출산", "태교", "배란", "착상"),
    ("기다림", "기다", "기다리", "기다림"),
    ("지침", "지치", "지친", "지쳤", "번아웃", "힘들", "피곤"),
    ("아이결", "아이", "아기", "아들", "딸", "둘째", "첫째"),
    ("귀인", "도와줄", "귀인", "도움"),
)
# 유산 책(LOSS) 판정 — topic_maker_v2.html 의 LOSS 정규식과 같은 규칙. 채움 문장은 v20 의 기존 두 문장 그대로
_LOSS_WORRY_RE = re.compile(r"아쉬운\s*소식|유산|잃었|떠나보|보내고\s*나|하늘나라|소중한\s*(?:아이|아기)[^.]{0,8}보내")
_LOSS_FILL = ["마음 편히 지내려면 어떻게 하면 좋을까요?", "두 사람이 함께할 일은 무엇일까요?"]


def _q_norm(s):
    return re.sub(r"[^0-9A-Za-z가-힣]", "", str(s or ""))


def _q_tokens(s):
    t = re.sub(r"[^0-9A-Za-z가-힣\s]", " ", str(s or ""))
    out = set()
    for w in t.split():
        if len(w) < 2:
            continue
        for _ in range(3):
            nw = _Q_JOSA_RE.sub("", w)
            if nw == w or len(nw) < 2:
                break
            w = nw
        if len(w) >= 2 and w not in _Q_STOP:
            out.add(w)
    return out


def _q_overlap(a, b):
    """손님 고민 a 와 채움 문장 b 가 글자·핵심어·뜻으로 겹치는지."""
    na, nb = _q_norm(a), _q_norm(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    if len(na) >= 4 and len(nb) >= 4 and (na in nb or nb in na):
        return True
    ta, tb = _q_tokens(a), _q_tokens(b)
    for x in ta:
        for y in tb:
            if x == y:
                return True
            if len(x) >= 2 and len(y) >= 2 and (x.startswith(y) or y.startswith(x)):
                return True
    for grp in _Q_THEMES:
        keys = [_q_norm(k) for k in grp[1:]]
        if any(k and k in na for k in keys) and any(k and k in nb for k in keys):
            return True
    return False


def _status_candidates(topic: str, status) -> list:
    """상태에 맞는 채움 후보 목록(fill.json). 상태가 없거나 예상 밖(모르는 라벨)이면 SUGGESTED 기본 목록으로 안전하게."""
    if topic in FILL and status:
        st = _s(status)
        if st:
            if st in FILL[topic]:
                return list(FILL[topic][st])
            m = _status_label_for(topic, st)
            if m and m in FILL[topic]:
                return list(FILL[topic][m])
    if topic in SUGGESTED:
        return list(SUGGESTED[topic])
    if topic in config.TOPICS:
        return [config.TOPICS[topic]["sample_question"]]
    return []


def _questions_for(topic: str, product_id: str, worries: list, status=None) -> list:
    """설문 고민(1~3개)을 질문 배열로. 19,800원은 3문항(쪽수 30~32쪽), 9,900원은 1문항을 지키도록 빈 자리를 채운다.
    v21: 빈 자리는 상태(status)에 맞는 fill.json 문장으로 앞에서부터 채우고, 손님 고민과 글자·핵심어·뜻이
    겹치면 다음 문장으로 넘긴다. 유산 책(baby + 유산 고민)은 기존 두 문장 그대로."""
    qs = []
    for w in worries or []:
        c = _clean_worry(w)
        if c and c not in qs:
            qs.append(c)
    if product_id == "topic_19800":
        need = 3
    elif product_id == "topic_9900":
        need = 1
    else:
        return []
    if len(qs) >= need:
        return qs[:3]
    if topic == "baby" and any(_LOSS_WORRY_RE.search(q) for q in qs):
        cands = list(_LOSS_FILL)             # 유산 책: v20 의 기존 두 문장 그대로 (겹침 건너뜀 없음)
        for s in cands:
            if len(qs) >= need:
                break
            if s not in qs:
                qs.append(s)
        return qs[:3]
    cands = _status_candidates(topic, status)
    worry_qs = list(qs)
    for s in cands:                          # 1차: 손님 고민과 글자·핵심어·뜻이 겹치면 다음 문장으로
        if len(qs) >= need:
            break
        if s in qs or any(_q_overlap(s, w) for w in worry_qs):
            continue
        qs.append(s)
    for s in cands:                          # 2차: 자리가 모자라면 겹침을 풀고 채운다(문항 수·쪽수 가드)
        if len(qs) >= need:
            break
        if s not in qs:
            qs.append(s)
    return qs[:3]


def _method_key(raw) -> str:
    m = re.sub(r"[^a-z0-9_]", "", _s(raw).lower()) or "card"
    aliases = {"card": "card", "credit": "card", "kakaopay": "kakaopay", "tosspay": "tosspay",
               "naverpay": "naverpay", "payco": "payco", "samsungpay": "samsungpay",
               "applepay": "applepay", "bank": "bank_transfer"}
    return aliases.get(m, m[:20])


def _draft_status(row) -> str:
    """draft_codes 행 상태: ok | used | expired | invalid."""
    if not row:
        return "invalid"
    if row.get("used_at"):
        return "used"
    now_s = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if str(row.get("expires_at") or "") <= now_s:
        return "expired"
    return "ok"


def draft_status(row) -> str:
    """공개용 별칭 — app.py 결과 조회(fix92)에서 사용."""
    return _draft_status(row)


def _order_from_draft(d: dict, code: str, payload: dict, headers: dict, raw: str, meta: dict, payment: dict,
                      amount: int, ptype: str, forms_count: int = 0, consent_at: str = None) -> dict:
    """풀이 번호에 담긴 입력값(웹에서 이미 검증) → 주문 필드. 자유 입력 재파싱 없이 그대로 쓴다.

    consent_at: 임신·아기(baby) 풀이 번호에 기록된 민감정보 동의 창 통과 시각(fix90).
    """
    product_id = _s(d.get("productId"))
    product = config.PRODUCTS.get(product_id)
    # 2026-12-31 v33: 정가 또는 20% 쿠폰 할인가만 허용 (그 외 변조 금액 거부)
    if not product or not draft_price_matches(product_id, amount):
        raise PermanentError("PRODUCT_OR_AMOUNT_MISMATCH")
    warnings = []
    topic = "newyear" if product_id == "newyear_990" else (_s(d.get("topic")).lower() or None)
    if topic == "newyear":
        if product_id != "newyear_990":
            raise PermanentError("TOPIC_NOT_SUPPORTED_FOR_PDF")
    elif topic not in config.ALLOWED_TOPICS:
        raise PermanentError("TOPIC_UNKNOWN")

    b = d.get("birth") or {}
    try:
        y, mo, dd = int(b.get("y")), int(b.get("m")), int(b.get("d"))
    except Exception:
        raise PermanentError("BIRTH_MISSING")
    if not (1921 <= y <= 2026) or not (1 <= mo <= 12):
        raise PermanentError("BIRTH_OUT_OF_RANGE")
    lunar = bool(d.get("lunar"))
    leap = bool(d.get("leap")) and lunar
    try:
        if lunar:
            check_lunar_date(y, mo, dd, leap)
        else:
            date(y, mo, dd)
    except PermanentError:
        raise
    except ValueError:
        raise PermanentError("BIRTH_INVALID_DATE")

    time_val = d.get("time") or None
    if time_val is not None:
        time_val = str(time_val)
        if not _TIME24_RE.match(time_val):
            raise PermanentError("TIME_INVALID")
    unknown_time = bool(d.get("unknownTime")) or not time_val

    city, city_matched = parse_city_text(d.get("city") or "서울")
    if not city_matched:
        warnings.append("CITY_FALLBACK_SEOUL")
    gender = parse_gender_text(d.get("gender"))
    if not gender:
        raise PermanentError("GENDER_MISSING")

    email = normalize_email(payment.get("email"))
    if not email:
        raise PermanentError("EMAIL_MISSING")
    if detect_email_typo(email):
        raise PermanentError("EMAIL_DOMAIN_TYPO")

    name = _s(d.get("name"))[:MAX_DRAFT_NAME] or None
    if not name:
        pname = _s(payment.get("name"))
        name = pname[:MAX_DRAFT_NAME] if pname and "*" not in pname else None

    status_label = None
    status_note = None
    if topic == "baby":
        bs = d.get("babyStatus")
        if not bs:
            raise PermanentError("BABY_STATUS_MISSING")
        status_label = _status_label_for(topic, bs)
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, bs) or "BABY_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, bs)
    elif topic == "work":
        # B3 v2: work 는 상태에 따라 본문(면접·창업·쉬는 중 장면)이 달라진다.
        #   상태가 없거나 매핑표에 없으면 '취업을 준비하고 있어요'(첫 상태)로 몰래 넘기지 않고 발송을 멈춘다.
        _wraw = _s(d.get("statusLabel"))
        if not _wraw:
            raise PermanentError("WORK_STATUS_MISSING")
        status_label = _status_label_for(topic, _wraw)
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, _wraw) or "WORK_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, _wraw)
    elif topic in config.TOPICS and d.get("statusLabel"):
        # v2: love·wealth·relation 도 고른 상태를 알아보지 못하면 첫 상태로 넘기지 않고 발송 보류
        _sraw = _s(d.get("statusLabel"))
        if _sraw:
            status_label = _status_label_for(topic, _sraw)
            if status_label is None:
                raise PermanentError(_status_hold_code(topic, _sraw) or _STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
            status_note = _status_note_for(topic, _sraw)

    questions = _questions_for(topic, product_id, d.get("worries") or [], status_label)

    primary = extract_primary_key(payload, headers, raw)
    h = hashlib.sha256(primary.encode("utf-8")).hexdigest()[:32]
    idem_key = "latpeed:" + h
    payment_id = "lt-" + h[:16]

    birth_out = {
        "calendar": "lunar" if lunar else "solar", "y": y, "m": mo, "d": dd,
        "time": time_val, "unknownTime": bool(unknown_time or not time_val),
        "leap": leap, "city": city, "gender": gender,
    }
    method_key = _method_key(payment.get("method"))
    canonical = {
        "source": "latpeed-draft", "productId": product_id, "amount": amount, "method": method_key,
        "topic": topic, "birth": birth_out, "name": name, "statusLabel": status_label,
        "questions": questions, "primary": primary,
    }
    payload_hash = hashlib.sha256(json.dumps(canonical, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()

    return {
        "order_token": secrets.token_urlsafe(24),
        "payment_id": payment_id,
        "idempotency_key": idem_key,
        "payload_hash": payload_hash,
        "product_id": product_id,
        "product_name": product["name"],
        # 2026-12-31 v33: 20% 쿠폰 결제면 실제 결제액(792 등)을 저장 — 영수증·환불·매출집계 기준
        "amount": amount,
        "currency": "KRW",
        "status": "paid",
        "requested_pay_method": method_key,
        "paid_method": method_key,
        "topic": topic,
        "customer_name": name,
        "birth_json": json.dumps(birth_out, ensure_ascii=False),
        "status_label": status_label,
        "status_note": status_note,
        "sensitive_consent_at": (consent_at if topic == "baby" else None),
        "draft_code": code,                     # fix92: 결과 바로 보기 조회용 8자리 번호
        "questions_json": json.dumps(questions, ensure_ascii=False),
        "answers_json": None,
        "deliverable_type": product["deliverable"],
        "pdf_status": "queued" if product["deliverable"] == "pdf" else "none",
        "screen_status": "queued" if product["deliverable"] == "screen" else "none",
        "entry_channel": "direct",
        "utm_source": "latpeed",
        "utm_campaign": product_id,
        "referrer_host": None,
        "email_to": email,
        "email_status": "queued",
        "_warnings": warnings,
        "_forms_count": forms_count,
        "_type": ptype,
        "_unknown_questions": [],
        "_draft_code": code,
    }


def _normalize_draft(payload: dict, headers: dict, raw: str, meta: dict, payment: dict, draft_info: dict,
                     amount: int, ptype: str, forms_count: int) -> dict:
    """설문에 풀이 번호가 들어온 경우: 번호 상태를 확인하고(소비는 주문 생성 트랜잭션에서) 입력값으로 주문을 구성한다."""
    code = draft_info.get("value")
    if not code:
        raise PermanentError("DRAFT_CODE_INVALID")
    row = db.get_draft(code)
    st = _draft_status(row)
    if st == "used":
        raise PermanentError("DRAFT_CODE_USED")
    if st == "expired":
        raise PermanentError("DRAFT_CODE_EXPIRED")
    if st != "ok":
        raise PermanentError("DRAFT_CODE_INVALID")
    try:
        d = json.loads(row.get("payload_json") or "{}")
    except Exception:
        raise PermanentError("DRAFT_CODE_INVALID")
    if not isinstance(d, dict) or not d.get("productId"):
        raise PermanentError("DRAFT_CODE_INVALID")
    out = _order_from_draft(d, code, payload, headers, raw, meta, payment, amount, ptype, forms_count,
                            consent_at=row.get("sensitive_consent_at"))
    out["_custom_draft"] = {"hasCustomParams": bool(draft_info.get("hasCustomParams")),
                            "hasDraftKey": bool(draft_info.get("hasDraftKey"))}
    return out


def inspect_payload(payload: dict) -> dict:
    """dry_run 용: 저장 없이 해석 결과의 '존재 여부'만 돌려준다(개인정보 값 없음)."""
    meta = _payload_meta(payload)
    payment = meta["payment"]
    status = _s(payment.get("status") or payload.get("status"))
    if status != "SUCCESS":
        return {"ignored": "status"}
    try:
        amount = int(payment.get("amount"))
    except Exception:
        raise PermanentError("AMOUNT_MISSING")
    pairs = flatten_forms(payment.get("forms") or payload.get("forms") or [])
    draft_info = resolve_draft_info(pairs, payload)
    if draft_info.get("present"):
        # dry_run: 번호를 소비하지 않고 상태만 알려 준다(개인정보 값 없음).
        code = draft_info.get("value")
        row = db.get_draft(code) if code else None
        st = _draft_status(row)
        out = {"draftCode": True, "draftStatus": st, "amount": amount, "formsCount": len(pairs),
               "hasCustomParams": bool(draft_info.get("hasCustomParams")),
               "hasDraftKey": bool(draft_info.get("hasDraftKey"))}
        if st == "ok":
            try:
                d = json.loads(row.get("payload_json") or "{}")
                out["productId"] = d.get("productId")
                out["topic"] = d.get("topic")
                out["amountMatches"] = draft_price_matches(_s(d.get("productId")), amount)  # v33: 정가·20% 할인가
            except Exception:
                out["draftStatus"] = "invalid"
        return out
    fields = classify_fields(pairs)
    product_id = resolve_product_id(amount, meta["product_names"], fields, fields["_has_topic_question"])
    if not product_id or not price_matches(product_id, amount):
        raise PermanentError("PRODUCT_OR_AMOUNT_MISMATCH")
    topic_raw = fields.get("topic_raw")
    topic = parse_topic_text(topic_raw) if topic_raw else ("newyear" if product_id == "newyear_990" else None)
    warnings = []
    birth_ok = False
    try:
        _b = parse_birth_text(fields.get("birth_raw"))
        validate_birth(_b, fields.get("birth_raw"))
        birth_ok = True
    except PermanentError as e:
        warnings.append(e.code)
    if fields.get("time_raw"):
        _t, unk = parse_time_text(fields["time_raw"])
        if _t:
            _amb = time_ambiguity(fields["time_raw"], _t)
            if _amb:
                warnings.append(_amb)
    else:
        unk = True
    if (product_id in ("topic_9900", "topic_19800") and topic == "newyear") or (topic == "newyear" and coupon_price_matches(product_id, amount)):  # v33
        warnings.append("TOPIC_NOT_SUPPORTED_FOR_PDF")
    _em = normalize_email(fields.get("email_raw") or payment.get("email"))
    if not _em:
        warnings.append("EMAIL_MISSING")
    elif detect_email_typo(_em):
        warnings.append("EMAIL_DOMAIN_TYPO")
    if not parse_gender_text(fields.get("gender_raw")):
        warnings.append("GENDER_MISSING")
    if topic == "baby":
        if not fields.get("status_raw"):
            warnings.append("BABY_STATUS_MISSING")
        elif _status_label_for("baby", fields.get("status_raw")) is None:
            warnings.append(_status_hold_code("baby", fields.get("status_raw")) or "BABY_STATUS_UNRECOGNIZED")
    if topic == "work":
        if not fields.get("status_raw"):
            warnings.append("WORK_STATUS_MISSING")
        elif _status_label_for("work", fields.get("status_raw")) is None:
            warnings.append(_status_hold_code("work", fields.get("status_raw")) or "WORK_STATUS_UNRECOGNIZED")
    if topic in ("love", "wealth", "relation") and fields.get("status_raw"):
        if _status_label_for(topic, fields.get("status_raw")) is None:
            warnings.append(_status_hold_code(topic, fields.get("status_raw")) or _STATUS_UNRECOGNIZED_CODE[topic])
    return {
        "productId": product_id,
        "amount": amount,
        "method": _method_key(payment.get("method")),
        "formsCount": len(pairs),
        "topic": topic,
        "parsed": {
            "name": bool(fields.get("name")), "birth": birth_ok, "time": bool(fields.get("time_raw")),
            "timeUnknown": unk, "city": bool(fields.get("city_raw")), "gender": bool(fields.get("gender_raw")),
            "topic": bool(topic), "status": bool(fields.get("status_raw")),
            "worries": len(fields.get("worries") or []), "email": bool(normalize_email(fields.get("email_raw") or payment.get("email"))),
        },
        "warnings": warnings,
        "unknownQuestionLabels": fields.get("unknown_questions") or [],
        "hasCustomParams": bool(draft_info.get("hasCustomParams")),
        "hasDraftKey": bool(draft_info.get("hasDraftKey")),
    }


def normalize(payload: dict, headers: dict, raw: str) -> dict:
    """웹훅 페이로드 → 주문 필드 dict. 개인정보 값은 반환값에만 있고 로그에는 쓰지 않는다."""
    meta = _payload_meta(payload)
    payment = meta["payment"]
    ptype = meta["type"]
    if ptype and ptype not in ("NORMAL_PAYMENT", "PAYMENT_COMPLETED", "PRODUCT_PAYMENT", "상품 결제 완료"):
        raise PermanentError("UNSUPPORTED_TYPE")
    status = _s(payment.get("status") or payload.get("status")).upper()
    if status != "SUCCESS":
        raise PermanentError("NOT_SUCCESS", http_status=200)  # 200 + ignored로 응답

    try:
        amount = int(payment.get("amount"))
    except Exception:
        raise PermanentError("AMOUNT_MISSING")

    forms = payment.get("forms")
    if forms in (None, ""):
        forms = payload.get("forms") or []
    pairs = flatten_forms(forms)
    # 2026-12-23 fix84 — 설문에 풀이 번호(8자리)가 들어왔으면 저장된 입력값으로 주문을 만든다.
    # 2026-12-27 bundle_conv_v1 — 손님 입력이 비었거나 틀렸을 때만 customParams.draft 로 찾는다(둘이 다르면 손님 입력 우선).
    draft_info = resolve_draft_info(pairs, payload)
    custom_meta = {"hasCustomParams": bool(draft_info.get("hasCustomParams")),
                   "hasDraftKey": bool(draft_info.get("hasDraftKey"))}
    if draft_info.get("present"):
        return _normalize_draft(payload, headers, raw, meta, payment, draft_info, amount, ptype, len(pairs))
    fields = classify_fields(pairs)

    product_id = resolve_product_id(amount, meta["product_names"], fields, fields["_has_topic_question"])
    if not product_id or product_id not in PRODUCT_PRICE:
        raise PermanentError("PRODUCT_OR_AMOUNT_MISMATCH")
    if not price_matches(product_id, amount):
        raise PermanentError("PRODUCT_OR_AMOUNT_MISMATCH")
    product = config.PRODUCTS[product_id]

    warnings = []
    topic_raw = fields.get("topic_raw")
    if product_id == "newyear_990":
        topic = "newyear"
    else:
        topic = parse_topic_text(topic_raw) if topic_raw else None
        if not topic:
            raise PermanentError("TOPIC_MISSING")
        if topic == "newyear":
            # 9,900·19,800원 설문 선택지에 '2027 신년'이 있으나 해당 갈래의 전체 리포트 제작기는 없다
            if product_id in ("topic_9900", "topic_19800"):
                raise PermanentError("TOPIC_NOT_SUPPORTED_FOR_PDF")
            # 2026-12-31 v33: 20% 쿠폰 할인가(792)로 2,990원 신년 상품으로 바꿔치기 금지
            if coupon_price_matches(product_id, amount):
                raise PermanentError("TOPIC_NOT_SUPPORTED_FOR_PDF")
            product_id, product, topic = "newyear_990", config.PRODUCTS["newyear_990"], "newyear"
        if topic not in config.ALLOWED_TOPICS:
            raise PermanentError("TOPIC_UNKNOWN")

    birth = parse_birth_text(fields.get("birth_raw"))
    validate_birth(birth, fields.get("birth_raw"))
    time_val, unknown_time = parse_time_text(fields.get("time_raw"))
    if fields.get("time_raw") and time_val is None and not _UNKNOWN_TIME_RE.search(_s(fields["time_raw"])):
        warnings.append("TIME_UNPARSEABLE_AS_UNKNOWN")
    if time_val:
        _amb = time_ambiguity(fields.get("time_raw"), time_val)
        if _amb:
            # 시주를 확정할 수 없는 애매한 시각(예: '새벽 1시쯤' = 시주 경계, '2시 반' = 오전/오후 없음) → 자동 발송 보류
            raise PermanentError(_amb)
    if not fields.get("time_raw"):
        warnings.append("TIME_MISSING_AS_UNKNOWN")
    city, city_matched = parse_city_text(fields.get("city_raw"))
    if not city_matched:
        warnings.append("CITY_FALLBACK_SEOUL")
    gender = parse_gender_text(fields.get("gender_raw"))
    if not gender:
        raise PermanentError("GENDER_MISSING")
    email = normalize_email(fields.get("email_raw")) or normalize_email(payment.get("email"))
    if not email:
        raise PermanentError("EMAIL_MISSING")
    if detect_email_typo(email):
        # 흔한 메일 도메인 오타(예: gamil.com)로는 손님에게 도달하지 못한다 → 자동 발송 보류
        raise PermanentError("EMAIL_DOMAIN_TYPO")

    name = _s(fields.get("name"))[:20] or None
    if not name:
        pname = _s(payment.get("name"))
        name = pname[:20] if pname and "*" not in pname else None

    status_label = None
    status_note = None
    if topic == "baby":
        if not fields.get("status_raw"):
            # 임신·아기 갈래는 상황(기다림/시술 준비/임신 중/계획)에 따라 본문이 크게 달라진다.
            # 상황이 없으면 기본값(기다림)으로 자동 발송하지 않고 사람이 확인할 때까지 보류한다.
            raise PermanentError("BABY_STATUS_MISSING")
        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, fields.get("status_raw")) or "BABY_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, fields.get("status_raw"))
    elif topic == "work":
        # B3 v2: work 상태가 없거나 매핑표에 없으면 첫 상태(취업 준비)로 보내지 않고 발송을 멈춘다.
        if not fields.get("status_raw"):
            raise PermanentError("WORK_STATUS_MISSING")
        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, fields.get("status_raw")) or "WORK_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, fields.get("status_raw"))
    elif topic in config.TOPICS and fields.get("status_raw"):
        # v2: love·wealth·relation 도 고른 상태를 알아보지 못하면 첫 상태로 넘기지 않고 발송 보류
        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, fields.get("status_raw")) or _STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
        status_note = _status_note_for(topic, fields.get("status_raw"))

    questions = _questions_for(topic, product_id, fields.get("worries") or [], status_label)

    primary = extract_primary_key(payload, headers, raw)
    h = hashlib.sha256(primary.encode("utf-8")).hexdigest()[:32]
    idem_key = "latpeed:" + h
    payment_id = "lt-" + h[:16]

    birth_out = {
        "calendar": birth["calendar"], "y": birth["y"], "m": birth["m"], "d": birth["d"],
        "time": time_val, "unknownTime": bool(unknown_time or not time_val),
        "leap": birth["leap"], "city": city, "gender": gender,
    }
    method_key = _method_key(payment.get("method"))
    canonical = {
        "source": "latpeed", "productId": product_id, "amount": amount, "method": method_key,
        "topic": topic, "birth": birth_out, "name": name, "statusLabel": status_label,
        "questions": questions, "primary": primary,
    }
    payload_hash = hashlib.sha256(json.dumps(canonical, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()

    return {
        "order_token": secrets.token_urlsafe(24),
        "payment_id": payment_id,
        "idempotency_key": idem_key,
        "payload_hash": payload_hash,
        "product_id": product_id,
        "product_name": product["name"],
        # 2026-12-31 v33: 20% 쿠폰 결제면 실제 결제액(792 등)을 저장 — 영수증·환불·매출집계 기준
        "amount": amount,
        "currency": "KRW",
        "status": "paid",
        "requested_pay_method": method_key,
        "paid_method": method_key,
        "topic": topic,
        "customer_name": name,
        "birth_json": json.dumps(birth_out, ensure_ascii=False),
        "status_label": status_label,
        "status_note": status_note,
        "questions_json": json.dumps(questions, ensure_ascii=False),
        "answers_json": None,
        "deliverable_type": product["deliverable"],
        "pdf_status": "queued" if product["deliverable"] == "pdf" else "none",
        "screen_status": "queued" if product["deliverable"] == "screen" else "none",
        "entry_channel": "direct",
        "utm_source": "latpeed",
        "utm_campaign": product_id,
        "referrer_host": None,
        "email_to": email,
        "email_status": "queued",
        "_warnings": warnings,
        "_forms_count": len(pairs),
        "_type": ptype,
        "_unknown_questions": fields.get("unknown_questions") or [],
        "_custom_draft": custom_meta,
    }


# ---------------------------------------------------------------------------
# 주문 생성(멱등)
# ---------------------------------------------------------------------------
def _enqueue_if_needed(order: dict, appmod):
    """결과물이 아직 준비 전이면 큐에 넣는다(중복 수신·재기동 대비 멱등)."""
    if order["status"] != "paid":
        return
    token = order["order_token"]
    deliverable = order.get("deliverable_type") or "pdf"
    if deliverable == "screen":
        if (order.get("screen_status") or "none") == "none":
            db.enqueue_screen(token, only_if_status="none")
    else:
        if order["pdf_status"] == "none":
            db.enqueue_pdf(token, only_if_status="none")
    worker = getattr(appmod, "WORKER", None)
    if worker:
        worker.enqueue(token)


def _auto_save_to_library(order: dict) -> None:
    """2026-12-26 보관함 자동 저장 — draft_owners 에 주인이 있는 풀이 번호로 결제된 주문이면
    order_owners 에 claim_method='auto_paid' 로 INSERT OR IGNORE (멱등).
    보관함 저장이 실패해도 결제·발송은 그대로 진행한다(로그만 남김)."""
    try:
        from . import auto_library
        auto_library.link_order_owner(order)
    except Exception as e:  # noqa: BLE001
        logging.getLogger("latpeed-webhook").warning("[latpeed] auto-library skipped: %s", type(e).__name__)


def _record_coupon_use(order: dict) -> None:
    """2026-12-31 v33 — 20% 쿠폰(KAKAO20) 할인가(792/2392/7920/15840) 결제면
    coupon_uses 에 '한 사람 한 번' 사용 기록을 남긴다(멱등 · GET /api/kakao/coupon 이 used 를 판정).
    기록이 실패해도 결제·발송은 그대로 진행한다."""
    try:
        from . import coupon_api
        coupon_api.record_coupon_use(order)
    except Exception as e:  # noqa: BLE001
        logging.getLogger("latpeed-webhook").warning("[latpeed] coupon-use skipped: %s: %s", type(e).__name__, str(e)[:120])


def create_order_from_payload(payload: dict, headers: dict, raw: str) -> dict:
    """정규화 → 주문 저장 → 워커 큐 등록. 반환: {"created": bool, "order": row, "warnings": ...}

    풀이 번호 경로(2026-12-23 fix84): 번호는 1회용이다. 같은 결제의 재전송(멱등)은 번호를 다시 소비하지 않고
    처음에 먼저 중복으로 처리한다. 새 결제이면 번호 소비(used_at)와 주문 생성이 한 트랜잭션으로 묶인다.
    """
    from . import app as appmod  # WORKER 등록(순환 import 피하려 함수 안에서)

    # 1) 이미 처리한 결제(같은 결제 식별자)의 재전송 → 풀이 번호를 다시 소비하지 않고 중복 응답
    primary = extract_primary_key(payload, headers, raw)
    h = hashlib.sha256(primary.encode("utf-8")).hexdigest()[:32]
    early = db.get_by_idempotency("latpeed:" + h)
    if early:
        db.add_event(early["order_token"], "latpeed_webhook_duplicate", {"productId": early["product_id"]})
        _auto_save_to_library(early)   # 중복 수신도 멱등 — 첫 수신 때 보관함 저장이 빠졌다면 여기서 채운다
        _record_coupon_use(early)      # v33: 할인가 결제면 쿠폰 사용 기록도 멱등으로 채운다
        _enqueue_if_needed(early, appmod)
        return {"created": False, "order": early, "warnings": []}

    norm = normalize(payload, headers, raw)
    warnings = norm.pop("_warnings")
    forms_count = norm.pop("_forms_count")
    ptype = norm.pop("_type")
    unknown_q = norm.pop("_unknown_questions")
    draft_code = norm.pop("_draft_code", None)
    custom_meta = norm.pop("_custom_draft", None) or {}
    email = norm["email_to"]
    now = db.now_iso()
    fields = dict(norm, created_at=now, updated_at=now, paid_at=now)

    if draft_code:
        # 번호 소비 + 주문 INSERT 를 한 트랜잭션으로. 경합에서 상태가 바뀌었으면 사유별 422.
        status, order = db.create_order_from_draft(draft_code, fields)
        if status != "ok":
            raise PermanentError("DRAFT_CODE_" + status.upper())   # INVALID / USED / EXPIRED
        created = True
    else:
        existing = db.get_by_idempotency(fields["idempotency_key"])
        created = False
        if existing:
            order = existing
        else:
            try:
                order = db.create_order(fields)
                created = True
            except sqlite3.IntegrityError:
                order = db.get_by_idempotency(fields["idempotency_key"]) or db.get_by_payment_id(fields["payment_id"])
                if not order:
                    raise

    token = order["order_token"]
    if created:
        try:
            db.record_webhook("latpeed:" + fields["idempotency_key"].split(":", 1)[1], ptype or "NORMAL_PAYMENT",
                              fields["payment_id"], "processed")
        except Exception:
            pass
        _has_cp = bool(custom_meta.get("hasCustomParams"))
        _has_dk = bool(custom_meta.get("hasDraftKey"))
        db.add_event(token, "latpeed_webhook_received", {
            "type": ptype, "amount": fields["amount"], "productId": fields["product_id"],
            "payMethod": fields["requested_pay_method"], "formsCount": forms_count,
            "warnings": warnings, "emailProvided": bool(email),
            "unknownQuestionCount": len(unknown_q), "draftCode": bool(draft_code),
            "hasCustomParams": _has_cp, "hasDraftKey": _has_dk,
        })
        # 요약 로그(불리언 2개만 — 원문·이름·메일·번호 절대 기록 금지)
        logging.getLogger("latpeed-webhook").info(
            "[latpeed] webhook received: hasCustomParams=%s hasDraftKey=%s", _has_cp, _has_dk)
        db.add_event(token, "latpeed_order_created", {
            "productId": fields["product_id"], "amount": fields["amount"],
            "deliverableType": fields["deliverable_type"], "topic": fields["topic"],
            "questionCount": len(json.loads(fields["questions_json"])),
            "warnings": warnings,
        })
        db.record_payment_stat(token, "paid")
    else:
        db.add_event(token, "latpeed_webhook_duplicate", {"productId": order["product_id"]})

    # 2026-12-26 보관함 자동 저장 — 로그인 상태에서 만든 풀이 번호(draft_code)면 주문을 그 계정 보관함에 바로 담는다.
    _auto_save_to_library(order)
    _record_coupon_use(order)          # v33: 할인가 결제면 쿠폰 사용 기록(한 사람 한 번)
    _enqueue_if_needed(order, appmod)
    return {"created": created, "order": order, "warnings": warnings}


def notify_unprocessable(payload: dict, headers: dict, raw: str, code: str, http_status: int = 422) -> None:
    """처리 불가 페이로드를 운영자 알림(로그)으로 남긴다 — 개인정보 없이 해시·금액만."""
    try:
        meta = _payload_meta(payload)
        payment = meta["payment"]
        primary = extract_primary_key(payload, headers, raw)
        ph = hashlib.sha256(primary.encode("utf-8")).hexdigest()[:12]
        try:
            amount = int(payment.get("amount"))
        except Exception:
            amount = None
        _cp = custom_draft_info(payload)
        extra = {"code": code, "httpStatus": http_status, "amount": amount,
                 "paymentHash": ph, "types": [p_type for p_type in [meta["type"]]],
                 "hasCustomParams": bool(_cp.get("hasCustomParams")),
                 "hasDraftKey": bool(_cp.get("hasDraftKey"))}
        hint = _DRAFT_ERROR_HINT.get(code)
        if hint:
            msg = f"풀이 번호 보류: {code} — {hint}"
            extra["draftCode"] = True
        elif code in _STATUS_HOLD_HINT:
            msg = f"상태 확인 필요(발송 보류): {code} — {_STATUS_HOLD_HINT[code]}"
            extra["statusHold"] = True
        else:
            msg = f"래피드 웹훅 처리 불가: {code}"
        alerts.notify_operator("latpeed_webhook_unprocessable", None, msg, extra)
    except Exception:
        pass
