# -*- coding: utf-8 -*-
"""고객 입력 파서 (input_parser.py) — 네이버 주문 원문(raw_order) → 고객 입력값.

네이버가 '고객 입력을 어떤 칸으로 받는지'(배송 메모 `shippingMemo` / 옵션 `productOption` /
주문 후 별도 폼 …)는 아직 정해지지 않았다(네이버 기술지원 답신 대기).
그 방식이 정해지거나 바뀌어도 **이 파일 하나만** 바꾸면 되도록 smartstore.py(주문 처리)와
분리한 어댑터다. smartstore.py 는 아래 계약만 안다.

공개 계약
----------
    parse_customer_input(raw_order: dict) -> dict

반환 dict
    email          str            정규화된 소문자 이메일
    name           str | None     표지 이름
    birth          {"calendar": "solar"|"lunar", "y": int, "m": int, "d": int, "leap": bool}
    time           "HH:MM" | None
    unknownTime    bool
    gender         "male" | "female" | None
    city           str | None     73개 도시 이름(값이 있는데 못 읽으면 CITY_UNKNOWN)
    status         str | None     '지금 상황' 원문
    worries        list[str]      고민(정리·중복 제거, 최대 3)
    topic_in_memo  str | None     메모에 적힌 갈래(love/work/wealth/relation/baby/newyear)
    warnings       list[str]
    source         str            "shippingMemo"

실패(값 누락·해석 불가)는 InputParseError(code) 로 올린다 → smartstore.py 가 needs_attention.
  EMAIL_MISSING · EMAIL_DOMAIN_TYPO · BIRTH_* · TIME_MISSING · TIME_UNPARSEABLE · CITY_UNKNOWN
값 자체가 없는 항목(name/gender/city/status)은 None 으로 돌려준다.
상품별 필수 여부(신년은 이름·성별·도시 없어도 됨 / 19,800원 주제 필수 / 갈래 불일치)는
smartstore.py 의 몫이다 — 이 파일은 '읽기'만 한다.
"""
from __future__ import annotations

import pathlib
import re
import sys

try:  # 격리 초안 실행용: 로컬 참고본(checkout-server)을 읽기 전용으로 sys.path 에 추가
    from checkout import latpeed  # noqa: F401
except ImportError:  # pragma: no cover
    _here = pathlib.Path(__file__).resolve().parent
    for _cand in (_here.parent / "checkout-server", _here / "checkout-server",
                  pathlib.Path("/opt/paljagyeol/checkout-server")):
        if (_cand / "checkout" / "__init__.py").exists() and str(_cand) not in sys.path:
            sys.path.append(str(_cand))
    from checkout import latpeed  # noqa: F401


class InputParseError(Exception):
    """고객 입력을 '짐작해서 고치지 않고' 멈추는 사유코드."""

    def __init__(self, code: str, note: str = ""):
        super().__init__(code)
        self.code = str(code)
        self.note = str(note or "")


_NUM_PREFIX = re.compile(r"^\s*(?:\d+\s*[\).\]:：\-]|[①②③④⑤⑥⑦⑧⑨])\s*")
_BULLET_PREFIX = re.compile(r"^\s*[-*•·]\s*")


def _split_lines(memo: str):
    """메모 → [(정규화 라벨, 값, 원문)] . 번호/불릿 접두어를 떼고 `라벨: 값` 을 나눈다."""
    out = []
    for raw in (memo or "").replace("\r", "\n").split("\n"):
        s = raw.strip()
        if not s:
            continue
        s2 = _NUM_PREFIX.sub("", s, count=1)
        s2 = _BULLET_PREFIX.sub("", s2, count=1)
        m = re.match(r"^([^:：]{1,30})\s*[:：]\s*(.*)$", s2)
        if m:
            key = re.sub(r"\s+", "", m.group(1))
            out.append((key, m.group(2).strip(), s2))
        else:
            out.append(("", s2, s2))
    return out


def _find(lines, *kws):
    for key, val, _raw in lines:
        if key and any(k in key for k in kws):
            return val
    return None


def parse_customer_input(raw_order: dict) -> dict:
    """네이버 주문 원문 → 고객 입력값. 지금은 `shippingMemo` 한 칸에서 읽는다.

    네이버 수집 방식이 바뀌면(옵션·별도 폼·다른 필드명) **이 함수 몸통만** 교체하면 된다.
    """
    po = raw_order if isinstance(raw_order, dict) else {}
    memo = po.get("shippingMemo") or ""
    lines = _split_lines(memo)
    out = {"source": "shippingMemo", "warnings": []}

    # 1) 이메일 — 없거나 흔한 도메인 오타면 멈춘다(고쳐서 보내지 않는다)
    email_raw = _find(lines, "이메일", "메일")
    email = latpeed.normalize_email(email_raw) if email_raw is not None else None
    if not email:
        m = latpeed._EMAIL_RE.search(memo)
        email = latpeed.normalize_email(m.group(0)) if m else None
    if not email:
        raise InputParseError("EMAIL_MISSING")
    typo = latpeed.detect_email_typo(email)
    if typo:
        # 도메인 이름만 기록(개인정보 아님). 추측 주소로 보내지 않고 사람 확인으로 넘긴다.
        raise InputParseError("EMAIL_DOMAIN_TYPO", f"domain≈{typo}")
    out["email"] = email

    # 2) 생년월일 (+ 양력/음력/윤달)
    braw = _find(lines, "생년월일", "생일", "양력", "음력")
    btext = braw if braw else memo
    try:
        birth = latpeed.parse_birth_text(btext)
        latpeed.validate_birth(birth, btext)
    except latpeed.PermanentError as e:
        raise InputParseError(getattr(e, "code", "BIRTH_INVALID"))
    out["birth"] = birth

    # 3) 태어난 시각 — '모름'은 unknownTime, 빈 줄/해석 불가는 차단
    traw = _find(lines, "시각", "시간")
    if traw is None or traw == "":
        raise InputParseError("TIME_MISSING")
    if latpeed._UNKNOWN_TIME_RE.search(traw):
        time_val, unknown = None, True
    else:
        tv, unk = latpeed.parse_time_text(traw)
        if unk or not tv:
            raise InputParseError("TIME_UNPARSEABLE")
        time_val, unknown = tv, False
    out["time"] = time_val
    out["unknownTime"] = unknown

    # 4) 이름(표지) — 없으면 None (신년은 이름을 받지 않는다 → 필수 여부는 smartstore.py)
    nraw = _find(lines, "이름", "표지")
    out["name"] = (nraw or "").strip()[:20] or None

    # 5) 성별 — 없으면 None
    graw = _find(lines, "성별")
    out["gender"] = latpeed.parse_gender_text(graw) if graw else None

    # 6) 태어난 곳(도시 73곳) — 값이 있는데 못 읽으면 CITY_UNKNOWN, 없으면 None
    craw = _find(lines, "태어난곳", "도시", "출생지", "지역")
    if craw:
        city, matched = latpeed.parse_city_text(craw)
        if not matched:
            raise InputParseError("CITY_UNKNOWN")
        out["city"] = city
    else:
        out["city"] = None

    # 7) 지금 상황 (임신·아기는 상태 라벨 겸용) — 없으면 None
    sraw = _find(lines, "상황")
    out["status"] = sraw if (sraw is not None and sraw != "") else None

    # 8) 갈래·고민 — 한 줄(`갈래·고민: 연애 / 질문1 / 질문2`) 또는 갈래/고민 두 줄 모두 허용
    gal_raw = None
    gom_raw = None
    for key, val, _raw in lines:
        if not key:
            continue
        if gal_raw is None and ("갈래" in key or "주제" in key):
            gal_raw = val
        if gom_raw is None and "고민" in key:
            gom_raw = val

    topic_in_memo = None
    worry_parts: list[str] = []
    if gal_raw is not None and gom_raw is not None and gal_raw != gom_raw:
        topic_in_memo = latpeed.parse_topic_text(gal_raw)
        worry_parts = [p.strip() for p in re.split(r"[/|]", gom_raw) if p.strip()]
    else:
        combined = gal_raw if gal_raw is not None else gom_raw
        parts = [p.strip() for p in re.split(r"[/|]", combined or "") if p.strip()]
        if parts:
            topic_in_memo = latpeed.parse_topic_text(parts[0])
            worry_parts = parts[1:] if topic_in_memo else parts

    worries = []
    for p in worry_parts:
        c = latpeed._clean_worry(p)
        if c and c not in worries:
            worries.append(c)
    out["topic_in_memo"] = topic_in_memo
    out["worries"] = worries[:3]
    return out


# v1 이름 호환용 — 새 이름은 parse_customer_input 하나다.
parse_shipping_memo = parse_customer_input
