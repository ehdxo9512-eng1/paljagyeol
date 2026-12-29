# -*- coding: utf-8 -*-
"""고객 입력 파서 (input_parser.py) v5 — 네이버 주문 원문(raw_order) → 고객 입력값.

네이버가 '고객 입력을 어떤 칸으로 받는지'는 아직 정해지지 않았다(배송 메모 `shippingMemo` /
선택 옵션 `productOption` / 주문 후 별도 폼 … 2026-12-29 기술지원 답신 대기). 그 방식이
정해지거나 바뀌어도 **이 파일 하나만** 바꾸면 되도록 smartstore.py(주문 처리)와 분리한 어댑터다.

v5 바뀐 점 (클로드 `1587353302314778867` · 뮤즈 `1587355080171069493` v4 검수 반영, 2026-12-29)
  ② **성별 오인 방지** — `「남자친구와 결혼해도 될까요」` 를 `남자` 로 읽지 않는다. 성별은
     `성별` 옵션/라벨 칸 또는 홀로 적힌 말(`여자`·`남자`·`남`·`여성`·`남성`·`여`)에서만 읽는다.
     (성별이 없으면 smartstore.validate_customer_input 이 GENDER_MISSING 으로 멈춘다)
  ③ **이름표 있는 고민의 날짜·시각 보존** — `고민:`/`고민1:` 같은 이름표가 붙은 고민 값은 날짜·시각을
     지우지 않고 원문 그대로 남긴다(`2027년 3월 1일에 결혼해도 될까요` · `매일 밤 11시에 연락하는 사람 마음이`).
     날짜·시각 제거는 이름표 없는 자유 글에서만 한다.
  ④ **프리미엄(19,800원) 물음표 없는 쉼표 세 덩이 고민 분리** —
     `내년 가게 매출, 대출 갚는 시기, 동업` → 정확히 3개.
     (사이트 `WQ.read` 위기·안전 고민 검사는 smartstore.py 가 고민마다 돌린다 — 이 파일은 읽기만 한다)

v4 바뀐 점 (클로드·뮤즈 v3 검수 반영, 2026-12-29)
  ② `고민1:`/`고민2:`/`고민3:` 번호 라벨을 정확히 3개로 분리(한 줄 `고민1: … 고민2: … 고민3: …` 포함).
     `태어난 도시:`·`성별:`·`이름:`·`이메일:` 같은 라벨 줄은 고민 후보에서 제외한다.
  ③ 쉼표·구분자 한 줄 고민(`돈 언제 모여요?, 이직해도 될까요?, 결혼해도 될까요?`)을 분리한다.
     고민이 모자라거나 비어도 여기서는 멈추지 않는다(채우는 일은 smartstore.validate_customer_input 몫).
  ④ 시각·생년월일과 같은 줄의 도시(`1993/12/01 양력 오후 2시 30분 부산`)를 찾는다 · 없으면 서울 기본.
  ⑤ 서로 다른 이메일이 둘 이상 보이면(옵션·메모 어디에 있든) 무조건 EMAIL_MISMATCH.

v3 바뀐 점 (클로드·뮤즈 리뷰 6건 반영)
  ① 주제·상황은 상품/선택 옵션으로만 결정 —
     `productOption`(필요하면 `standardPurchaseOptions`)에서 `option_topic` · `option_status`
     를 먼저 읽는다. 옵션 이름은 스마트스토어 상품 옵션명 그대로:
       `주제: 연애·결혼` · `지금 상황: 연애 중이에요` · `성별: 여` · `태어난 곳: 서울` ·
       `이름(표지): 홍길동` · `풀이를 받으실 이메일: hong@example.com`
     (옵션명 없이 값만 와도 이메일·주제·상태·성별·도시를 값으로 알아본다.)
     기존 상품 글 예시 「솔로」·「이별」·「월급 받는 직장인」·「이직 고민 중」·
     「직장 사람이 힘들어요」도 상태 별칭으로 읽어준다(`status_hits`).
  ② `고민` 칸을 주제로 읽던 버그 제거 — `고민:`/`고민은` 값은 **글자 그대로 고민으로만** 읽는다.
     주제(topic_in_memo)는 `갈래:`/`주제:` 라벨이 따로 있을 때만 그 값을 본다(고민에서 안 뽑는다).
  ③ 자유 입력(한 줄·`1) 2) 3)` 나열·이모지·맞춤법 오류)에서도 이메일·생년월일·시각·성별을 읽는다.
     - 시각 '모름'(몰라요/모른대요/시간모름)은 unknownTime=True 로 통과.
     - 시주·날짜 경계(「밤 11시쯤」→ TIME_APPROX_AT_BOUNDARY, 「자정쯤」→ TIME_BOUNDARY_AMBIGUOUS)는
       짐작하지 않고 InputParseError 로 멈춘다(smartstore 가 needs_attention + 즉시 알림).

공개 계약
----------
    parse_customer_input(raw_order: dict) -> dict

반환 dict
    email          str            정규화된 소문자 이메일 (옵션 우선, 메모와 다르면 EMAIL_MISMATCH)
    name           str | None     표지 이름
    birth          {"calendar": "solar"|"lunar", "y": int, "m": int, "d": int, "leap": bool}
    time           "HH:MM" | None
    unknownTime    bool
    gender         "male" | "female" | None
    city           str | None     73개 도시 이름(값이 있는데 못 읽으면 CITY_UNKNOWN)
    status         str | None     '지금 상황' 원문 (option_status 우선)
    worries        list[str]      고민(정리·중복 제거, 최대 3)
    topic_in_memo  str | None     메모의 `갈래:`/`주제:` 라벨에 적힌 갈래(고민 값에서는 안 읽는다)
    option_topic   str | None     옵션으로 고른 주제 코드(love/work/wealth/relation/baby/newyear)
    option_status  str | None     옵션으로 고른 '지금 상황' 원문
    option_gender  str | None     옵션으로 고른 성별("male"|"female")
    option_city    str | None     옵션으로 고른 도시(73개 도시 이름)
    status_hits    dict           메모 글에서 찾은 상황 표현 {topic: 상태 라벨} (앨리어스 포함)
    source         str            "shippingMemo+productOption" | "shippingMemo" | "productOption"
    warnings       list[str]

실패(값 누락·해석 불가·경계 모호)는 InputParseError(code) 로 올린다 → smartstore.py 가 needs_attention.
  EMAIL_MISSING · EMAIL_DOMAIN_TYPO · EMAIL_MISMATCH · BIRTH_* · TIME_MISSING · TIME_UNPARSEABLE ·
  TIME_APPROX_AT_BOUNDARY · TIME_AMBIGUOUS_AMPM · TIME_BOUNDARY_AMBIGUOUS · CITY_UNKNOWN
값 자체가 없는 항목(name/gender/city/status)은 None 으로 돌려준다.
상품별 필수 여부(신년은 이름·성별·도시 없어도 됨 / 19,800원 주제 필수 / 갈래 불일치 / 고민 필수)는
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
    for _cand in (_here / "checkout-server", _here.parent / "checkout-server",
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

# ---------------------------------------------------------------------------
# 문자열 비교 도우미 — 띄어쓰기·문장부호를 무시하고 비교(원문 위치는 map 으로 되찾는다)
# ---------------------------------------------------------------------------
_COMPACT_DROP = set(" \t\r\n·ㆍ·‐‑–—_/()[]{}<>~!?.,:;'\"“”‘’…^*+=|\\")


def _compact(s) -> str:
    return "".join(ch for ch in str(s or "").lower() if ch not in _COMPACT_DROP)


def _compact_with_map(s):
    """(공백·기호 뺀 소문자 문자열, 그 글자의 원문 인덱스 목록)."""
    out, pos = [], []
    for i, ch in enumerate(str(s or "")):
        if ch not in _COMPACT_DROP:
            out.append(ch.lower())
            pos.append(i)
    return "".join(out), pos


def _exact_topic_label(raw):
    """'연애·결혼' · '재물' · '일·이직' 같은 주제 선택지 이름만 정확히 본다(부분 추측 없음)."""
    c = _compact(raw)
    if not c:
        return None
    return latpeed._EXACT_TOPIC.get(c)


def _canonical_status_exact(raw):
    """사이트 상태 문구(설문 선택지)와 정확히 같은가 → (topic, status_label) | (None, None)."""
    c = _compact(raw)
    if not c:
        return None, None
    for topic, conf in latpeed.config.TOPICS.items():
        for s in conf.get("statuses", []):
            if _compact(s) == c:
                return topic, s
    return None, None


# ---------------------------------------------------------------------------
# 상황 표현 별칭 — 기존 상품 글 예시(클로드 리뷰 ①) + 흔한 자유 표현
#   (긴 표현을 먼저 둔다 — '이직 고민 중' 이 '이직' 보다 먼저 잡히게)
# ---------------------------------------------------------------------------
STATUS_ALIASES = {
    "love": [
        ("이별한 지 한 달", "헤어진 사람이 생각나요"),
        ("이별한 지", "헤어진 사람이 생각나요"),
        ("이별했어요", "헤어진 사람이 생각나요"),
        ("이별", "헤어진 사람이 생각나요"),
        ("헤어졌어요", "헤어진 사람이 생각나요"),
        ("헤어짐", "헤어진 사람이 생각나요"),
        ("전남자친구", "헤어진 사람이 생각나요"),
        ("전여자친구", "헤어진 사람이 생각나요"),
        ("솔로예요", "지금은 혼자예요"),
        ("솔로인데", "지금은 혼자예요"),
        ("솔로", "지금은 혼자예요"),
        ("싱글", "지금은 혼자예요"),
    ],
    "wealth": [
        ("월급 받는 직장인", "직장에서 월급 받아요"),
        ("월급받는직장인", "직장에서 월급 받아요"),
        ("월급쟁이", "직장에서 월급 받아요"),
        ("직장인", "직장에서 월급 받아요"),
        ("월급", "직장에서 월급 받아요"),
        ("사업가", "사업·가게를 해요"),
        ("사업", "사업·가게를 해요"),
        ("가게", "사업·가게를 해요"),
        ("프리랜서", "프리랜서·부업 중이에요"),
        ("부업", "프리랜서·부업 중이에요"),
        ("학생", "학생·취업 준비 중이에요"),
    ],
    "work": [
        ("이직 고민 중", "이직을 생각하고 있어요"),
        ("이직고민중", "이직을 생각하고 있어요"),
        ("이직 고민", "이직을 생각하고 있어요"),
        ("이직고민", "이직을 생각하고 있어요"),
        ("이직", "이직을 생각하고 있어요"),
        ("취업 준비", "취업을 준비하고 있어요"),
        ("취업준비", "취업을 준비하고 있어요"),
        ("취업", "취업을 준비하고 있어요"),
        ("시험 준비", "시험을 준비하고 있어요"),
        ("시험준비", "시험을 준비하고 있어요"),
        ("시험", "시험을 준비하고 있어요"),
        ("창업", "내 일을 시작하고 싶어요"),
        ("내 일 시작", "내 일을 시작하고 싶어요"),
        ("쉬면서", "쉬면서 방향을 찾고 있어요"),
    ],
    "relation": [
        ("직장 사람이 너무 힘들", "직장·동료 사이가 고민이에요"),
        ("직장 사람이 힘들", "직장·동료 사이가 고민이에요"),
        ("직장 사람", "직장·동료 사이가 고민이에요"),
        ("직장사람", "직장·동료 사이가 고민이에요"),
        ("직장 동료", "직장·동료 사이가 고민이에요"),
        ("직장동료", "직장·동료 사이가 고민이에요"),
        ("가족 사이", "가족 사이가 고민이에요"),
        ("가족", "가족 사이가 고민이에요"),
        ("친구 사이", "친구 사이가 고민이에요"),
        ("친구", "친구 사이가 고민이에요"),
        ("모임", "모임·이웃 사이가 고민이에요"),
        ("이웃", "모임·이웃 사이가 고민이에요"),
    ],
}


def _status_aliases_any():
    """[(topic, alias, label)] — 긴 별칭이 먼저."""
    out = []
    for topic, pairs in STATUS_ALIASES.items():
        for alias, label in pairs:
            out.append((topic, alias, label))
    out.sort(key=lambda x: len(_compact(x[1])), reverse=True)
    return out


def _scan_status_hits(text) -> dict:
    """메모 글에서 사이트 상태 문구·별칭을 찾는다 → {topic: 상태 라벨}."""
    comp, _pos = _compact_with_map(text)
    if not comp:
        return {}
    hits: dict[str, str] = {}
    # 1) 사이트 상태 문구 그대로(선택 옵션과 같은 말)
    for topic, conf in latpeed.config.TOPICS.items():
        for s in conf.get("statuses", []):
            cs = _compact(s)
            if cs and cs in comp and topic not in hits:
                hits[topic] = s
    # 2) 별칭(긴 것부터)
    for topic, alias, label in _status_aliases_any():
        ca = _compact(alias)
        if ca and ca in comp and topic not in hits:
            hits[topic] = label
    return hits


def _longest_status_phrase_in(segment, topic=None):
    """한 문장 안에서 발견되는 가장 긴 상태 문구/별칭 → (topic, label, 원문 시작, 원문 끝) | None."""
    comp, pos = _compact_with_map(segment)
    best = None
    cands = []
    for t, conf in latpeed.config.TOPICS.items():
        if topic and t != topic:
            continue
        for s in conf.get("statuses", []):
            cands.append((t, s, s))
    for t, alias, label in _status_aliases_any():
        if topic and t != topic:
            continue
        cands.append((t, alias, label))
    for t, phrase, label in cands:
        cp = _compact(phrase)
        if not cp:
            continue
        i = comp.find(cp)
        if i < 0:
            continue
        # 원문 span
        start = pos[i]
        end = pos[i + len(cp) - 1] + 1
        if best is None or (end - start) > (best[3] - best[2]):
            best = (t, label, start, end)
    return best


# ---------------------------------------------------------------------------
# 옵션(productOption / standardPurchaseOptions) 읽기
# ---------------------------------------------------------------------------
def _option_text(po: dict) -> str:
    """productOption(문자열) + standardPurchaseOptions(구조체) → '옵션명: 값' 줄 목록."""
    parts = []
    raw = po.get("productOption")
    if isinstance(raw, str):
        if raw.strip():
            parts.append(raw.strip())
    elif isinstance(raw, dict):
        if raw:
            parts.append(" / ".join(f"{k}: {v}" for k, v in raw.items() if v not in (None, "")))
    elif isinstance(raw, (list, tuple)):
        parts.extend(str(x) for x in raw if x)
    std = po.get("standardPurchaseOptions")
    if isinstance(std, list):
        for it in std:
            if isinstance(it, dict):
                nm = str(it.get("optionName") or "").strip()
                vv = str(it.get("valueName") or "").strip()
                if nm or vv:
                    parts.append(f"{nm}: {vv}")
    return "\n".join(parts)


def _option_tokens(text: str):
    """'주제: 재물·돈길 / 지금 상황: 사업·가게를 해요' → [('주제','재물·돈길'), ...]"""
    out = []
    for line in (text or "").replace("\r", "\n").split("\n"):
        for tok in re.split(r"\s+/\s+|\s*\|\s*", line):
            tok = tok.strip()
            if not tok:
                continue
            m = re.match(r"^([^:：]{1,40})\s*[:：]\s*(.*)$", tok)
            if m:
                out.append((m.group(1).strip(), m.group(2).strip()))
            else:
                out.append(("", tok))
    return out


def _parse_option_text(text: str) -> dict:
    """옵션 글 → {topic, status, gender, city, name, email, worries} (라벨이 없으면 값으로 알아본다)."""
    out = {"topic": None, "status": None, "gender": None, "city": None,
           "name": None, "email": None, "worries": []}
    for key, val in _option_tokens(text):
        val = (val or "").strip()
        if not val:
            continue
        k = re.sub(r"[\s()\[\]·_/\-]+", "", key or "")
        assigned = False
        if "이메일" in k or "메일" in k:
            out["email"] = out["email"] or val
            assigned = True
        elif "성별" in k:
            out["gender"] = out["gender"] or val
            assigned = True
        elif any(x in k for x in ("태어난곳", "출생지", "도시", "지역")):
            out["city"] = out["city"] or val
            assigned = True
        elif "상황" in k or "주수" in k:
            out["status"] = out["status"] or val
            assigned = True
        elif any(x in k for x in ("주제", "갈래", "토픽")):
            out["topic"] = out["topic"] or val
            assigned = True
        elif "고민" in k or "질문" in k:
            for w in re.split(r"\s*[/|]\s*", val):
                if w.strip():
                    out["worries"].append(w.strip())
            assigned = True
        elif "이름" in k or "표지" in k or "닉네임" in k:
            out["name"] = out["name"] or val
            assigned = True
        if assigned:
            continue
        # 라벨이 없거나 모르는 옵션명 → 값 자체로 분류(추측이 아니라 값의 모양으로만)
        if latpeed._EMAIL_RE.search(val):
            out["email"] = out["email"] or latpeed._EMAIL_RE.search(val).group(0)
        elif _exact_topic_label(val):
            out["topic"] = out["topic"] or val
        elif _canonical_status_exact(val)[0]:
            out["status"] = out["status"] or val
        elif latpeed.parse_gender_text(val) and _compact(val) in ("남", "여", "남자", "여자", "남성", "여성", "m", "f", "male", "female"):
            out["gender"] = out["gender"] or val
        elif latpeed.parse_city_text(val)[1] and _compact(val) in {_compact(c) for c in latpeed.CITY_NAMES}:
            out["city"] = out["city"] or val
    return out


# ---------------------------------------------------------------------------
# 메모 라벨 나누기
# ---------------------------------------------------------------------------
_WORRY_LABEL_INLINE_RE = re.compile(r"[\s,/|]+(?=(?:고민|질문)\s*(?:[1-9]|[①-⑨])\s*[:：.)])")
# 라벨: 한글/영문으로 시작해 글자로 끝난다(+ 고민1 같은 숫자 꼬리). '20:30'·'PM 2:30' 은 라벨이 아니다.
_LABEL_RE = re.compile(
    r"^([가-힣A-Za-z()·](?:[가-힣A-Za-z()·\s]{0,16}[가-힣A-Za-z()·])?[0-9①-⑨]?)\s*[:：]\s*(.*)$")


def _expand_numbered_worry_labels(memo: str) -> str:
    """한 줄에 이어 적은 `고민1: A 고민2: B 고민3: C` 를 줄마다 하나씩 나눈다(v4)."""
    out = []
    for raw in (memo or "").replace("\r", "\n").split("\n"):
        for p in _WORRY_LABEL_INLINE_RE.split(raw):
            if p.strip():
                out.append(re.sub(r"^(\s*(?:\d+\s*[).]|[-*•·])?\s*)(고민|질문)\s+([1-9①-⑨])(\s*[:：.)])",
                                  r"\1\2\3\4", p))
    return "\n".join(out)


def _is_worry_key(key: str) -> bool:
    return bool(key) and ("고민" in key or "질문" in key)


_META_KEY_WORDS = ("이메일", "메일", "생년월일", "생일", "양력", "음력", "시각", "시간",
                   "이름", "표지", "닉네임", "성별", "태어난곳", "태어난도시", "도시",
                   "출생지", "지역", "상황", "주제", "갈래", "토픽")


def _is_meta_key(key: str) -> bool:
    """이메일·생년월일·도시·성별·이름 같은 라벨 줄 — 고민 후보에서 뺀다(v4)."""
    return bool(key) and any(k in key for k in _META_KEY_WORDS) and not _is_worry_key(key)


def _split_lines(memo: str):
    """메모 → [(정규화 라벨, 값, 원문)] . 번호/불릿 접두어를 떼고 `라벨: 값` 을 나눈다."""
    out = []
    for raw in _expand_numbered_worry_labels(memo).split("\n"):
        s = raw.strip()
        if not s:
            continue
        s2 = _NUM_PREFIX.sub("", s, count=1)
        s2 = _BULLET_PREFIX.sub("", s2, count=1)
        if not s2.strip():
            continue
        # 라벨은 한글/영문(+고민1 같은 숫자 꼬리) — '20:30' 같은 시각의 콜론을 라벨로 오해하지 않는다
        m = _LABEL_RE.match(s2)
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


# ---------------------------------------------------------------------------
# 시각 · 생년월일 · 성별 토큰
# ---------------------------------------------------------------------------
_BOUNDARY_WORD_RE = re.compile(
    r"자정|정오|한밤|(?:밤|새벽|낮|저녁)\s*12\s*시")
_TIME_SNIPPET_RE = re.compile(
    r"(?:(?:오전|오후|아침|점심|저녁|밤|새벽|낮|am|pm)\s*)?"
    r"(?:\d{1,2}\s*:\s*\d{1,2}|\d{1,2}\s*시(?:\s*(?:반|\d{1,2})\s*분?)?)"
    r"(?:\s*(?:쯤|즈음|무렵|가량|경))?", re.I)
# 자유 글에서 '시각 모름' 문맥만 잡는다 — worry 속 '없어요' 같은 말을 시각 모름으로 오해하지 않게
_TIME_UNKNOWN_CTX_RE = re.compile(
    r"(?:태어난\s*)?(?:시각|시간)[^\n,/|]{0,20}?(?:모름|모른[^\s,/|]*|몰라[^\s,/|]*|모르겠[^\s,/|]*|미상|미확인|기억\s*안|unknown)"
    r"|시간\s*모름|시간모름", re.I)
_BIRTH_TOKEN_RE = re.compile(
    r"(?<!\d)(?:19\d{2}|20\d{2})\s*년\s*(?:평달\s*|윤달\s*|윤\s*)?\d{1,2}\s*월\s*(?:평달\s*|윤달\s*|윤\s*)?\d{1,2}\s*일?"
    r"|(?<!\d)(?:19\d{2}|20\d{2})\s*[.\-/]\s*(?:평달\s*|윤달\s*|윤\s*)?\d{1,2}\s*[.\-/]\s*\d{1,2}(?!\d)"
    r"|(?<!\d)(?:19\d{2}|20\d{2})\s*\d{2}\s*\d{2}(?!\d)"
    r"|(?<!\d)\d{2}\s*년\s*(?:평달\s*|윤달\s*|윤\s*)?\d{1,2}\s*월\s*(?:평달\s*|윤달\s*|윤\s*)?\d{1,2}\s*일?"
    r"|(?<!\d)\d{2}\s*[.\-/]\s*(?:평달\s*|윤달\s*|윤\s*)?\d{1,2}\s*[.\-/]\s*\d{1,2}(?!\d)"
    r"|(?<!\d)\d{6}(?!\d)")
_CALENDAR_WORDS_RE = re.compile(r"양력|음력|윤달|평달|윤\s*\d+\s*월|양녁")
# v5 — 성별은 '홀로 적힌 말'에서만(남자친구·여자친구처럼 다른 낱말의 앞부분은 성별이 아니다).
#   남성·남자·여성·여자 뒤에 조사(예요/입니다/이고…)가 붙은 말은 남긴다. 한 글자 '남'·'여'는
#   앞뒤가 낱말 경계일 때만('남은 돈' 의 '남' 을 남성으로 읽지 않게).
_GENDER_WORD_RE = re.compile(
    r"(?<![가-힣A-Za-z0-9])(?:"
    r"(?:남성|남자|여성|여자)(?=$|[^가-힣A-Za-z0-9]|(?:이?에요|입니다|이요|임|이야|야|인데|이고|이라|라는))"
    r"|[남여](?![가-힣A-Za-z0-9]))")
_QUESTION_RE = re.compile(
    r"\?|까요|나요|가요|군요|인가요|은가요|을까요|할까요|될까요|되나요|있나요|있을까요|궁금|알고\s*싶|"
    r"어떻게|언제|어디|누구|무엇|뭐가|뭘|왜|어느|어떤|좋을까|괜찮|될지|하는지|인지")
_EMOJI_RE = re.compile(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d\u2190-\u21FF\u2B00-\u2BFF]+")
_FILLER_RE = re.compile(
    r"(?:생년월일|태어난\s*시각|태어난\s*시간|태어난\s*곳|출생지|성별|받으실\s*이메일|이메일|메일은|메일\s*[:：]|"
    r"고민은|고민\s*[:：]|질문은|질문\s*[:：]|지금\s*상황|상황\s*[:：]|갈래\s*[:：]|주제\s*[:：]|"
    r"이름(?:\(표지\))?\s*[:：]|표지\s*[:：])")
_JOSA_HEAD_RE = re.compile(
    r"^(?:인데|이고|이에요|예요|입니다|이라서|이라|인|이|가|은|는|을|를|도|만|의|에|에서|부터|까지|과|와|랑|이랑|하고)\s+")
_NONWORD_EMO_RE = re.compile(r"[ㅋㅎㅠㅜ]+")
_FILLER_WORDS = {
    "양력", "음력", "윤달", "평달", "입니다", "입니당", "이에요", "예요", "이요", "입니다요",
    "시간", "시각", "이름", "생년월일", "메일", "이메일", "고민", "상황", "질문", "그리고", "및",
}


def _check_time_ambiguity(snippet: str, time_val: str):
    """시주·날짜 경계의 모호한 시각은 짐작하지 않고 멈춘다.

    - '밤 11시쯤' 처럼 경계(홀수시 정각) 근처의 어림 표현 → TIME_APPROX_AT_BOUNDARY
    - '10시'·'2시 반' 처럼 오전/오후가 없는 '시' 표현 → TIME_AMBIGUOUS_AMPM
      (24시간 ':' 표기 '10:15' 는 24시간제로 분명하므로 이 검사를 건너뛴다 — 폼이 아니라 메모로 받기 때문)
    """
    if latpeed._APPROX_END_RE.search(snippet) and latpeed._near_hour_pillar_boundary(time_val):
        raise InputParseError("TIME_APPROX_AT_BOUNDARY")
    if ":" not in snippet and not latpeed._AMPM_WORD_RE.search(snippet):
        hh = int(time_val[:2])
        if 1 <= hh <= 12:
            raise InputParseError("TIME_AMBIGUOUS_AMPM")


def _resolve_time_labeled(raw: str):
    """라벨이 붙은 시각 값(예: '모름' · '오후 2시 5분' · '밤 11시쯤') → (time|None, unknown)."""
    t = (raw or "").strip()
    if not t:
        raise InputParseError("TIME_MISSING")
    if _BOUNDARY_WORD_RE.search(t):
        # 자정·정오·밤 12시는 날짜/시주 글자가 바뀌는 자리 — 짐작하지 않는다
        raise InputParseError("TIME_BOUNDARY_AMBIGUOUS", "boundary_word")
    if latpeed._UNKNOWN_TIME_RE.search(t):
        return None, True
    snippet = t
    tv, unk = latpeed.parse_time_text(snippet)
    if unk or not tv:
        raise InputParseError("TIME_UNPARSEABLE")
    _check_time_ambiguity(snippet, tv)
    return tv, False


def _resolve_time_from_text(text: str):
    """자유 글에서 시각을 찾는다 — '모름' 문맥은 unknownTime, 경계 표현은 멈춤."""
    t = (text or "").strip()
    if not t:
        raise InputParseError("TIME_MISSING")
    if _TIME_UNKNOWN_CTX_RE.search(t):
        return None, True
    if _BOUNDARY_WORD_RE.search(t):
        raise InputParseError("TIME_BOUNDARY_AMBIGUOUS", "boundary_word")
    m = _TIME_SNIPPET_RE.search(t)
    if not m:
        raise InputParseError("TIME_MISSING")
    snippet = m.group(0).strip()
    tv, unk = latpeed.parse_time_text(snippet)
    if unk or not tv:
        raise InputParseError("TIME_UNPARSEABLE")
    _check_time_ambiguity(snippet, tv)
    return tv, False


def _gender_from_text(text: str):
    """자유 글에서 홀로 적힌 성별 말(여자 · 남 · 여성 · 남성 · 여)만 찾는다(v5).

    '남자친구와 결혼해도 될까요' · '여자친구' 처럼 다른 낱말의 앞부분은 성별로 읽지 않는다.
    성별 칸(옵션·라벨)은 이 함수가 아니라 parse_gender_text 로 그대로 읽는다.
    """
    m = _GENDER_WORD_RE.search(text or "")
    if not m:
        return None
    return latpeed.parse_gender_text(m.group(0))


def _city_from_text(text: str):
    """시각·생년월일과 같은 줄에 적은 도시(예: '1993/12/01 양력 오후 2시 30분 부산')를 찾는다(v4).

    날짜·시각·성별·이메일 조각을 걷어낸 낱말에서만 73개 도시 이름을 찾는다 — 짐작하지 않는다.
    """
    s = str(text or "")
    if not s:
        return None
    s = latpeed._EMAIL_RE.sub(" ", s)
    s = _BIRTH_TOKEN_RE.sub(" ", s, count=1)
    s = _CALENDAR_WORDS_RE.sub(" ", s)
    s = _TIME_SNIPPET_RE.sub(" ", s)
    s = _GENDER_WORD_RE.sub(" ", s)
    for tok in re.split(r"[^가-힣A-Za-z]+", s):
        if len(tok) < 2:
            continue
        city, matched = latpeed.parse_city_text(tok)
        if matched:
            return city
    return None


# ---------------------------------------------------------------------------
# 자유 글 → 고민 문장 다듬기
# ---------------------------------------------------------------------------
def _scrub_segments(text: str):
    """글에서 이메일·생년월일·시각·성별·라벨을 지우고 구간으로 나눈다."""
    s = str(text or "")
    s = latpeed._EMAIL_RE.sub(" | ", s)
    s = _BIRTH_TOKEN_RE.sub(" | ", s, count=1)
    s = _CALENDAR_WORDS_RE.sub(" | ", s)
    s = _TIME_UNKNOWN_CTX_RE.sub(" | ", s)
    s = _TIME_SNIPPET_RE.sub(" | ", s)
    s = _BOUNDARY_WORD_RE.sub(" | ", s)
    s = _GENDER_WORD_RE.sub(" | ", s)
    s = re.sub(r"(?m)(?:^|\s)\d+\s*[).]\s*", " | ", s)   # 1) 2) 3) …
    s = _FILLER_RE.sub(" | ", s)
    s = s.replace("\r", "\n")
    segs = []
    for part in re.split(r"\s*\|\s*|\n+|/|,|;", s):
        p = _EMOJI_RE.sub(" ", part)
        p = re.sub(r"\s+", " ", p).strip(" \t-—–•·:：\"'“”‘’()[]")
        p = p.strip()
        if not p:
            continue
        if _compact(p) in {_compact(x) for x in _FILLER_WORDS}:
            continue
        segs.append(p)
    return segs


def _clean_segment(p: str) -> str:
    p = _EMOJI_RE.sub(" ", p)
    p = _NONWORD_EMO_RE.sub(" ", p)
    p = _FILLER_RE.sub(" ", p)
    p = re.sub(r"\s+", " ", p).strip(" \t-—–•·:：\"'“”‘’()[]")
    p = _JOSA_HEAD_RE.sub("", p)
    p = re.sub(r"^(?:은|는|이|가|을|를)\s+", "", p)
    p = p.lstrip("!~….,· \t")
    p = p.strip(" \t,./·…")
    return p


def _is_standalone_phrase(seg: str, end: int) -> bool:
    """상태 문구가 문장에서 독립된 말 덩어리인가(질문 문장 속 단어가 아니라)."""
    if end >= len(seg):
        return True
    nxt = seg[end:end + 2]
    if seg[end] in " \t,./!?~·…":
        return True
    return nxt.startswith(("인데", "이고", "이에요", "예요", "입니다", "이라", "은", "는", "이", "가", "도"))


def _premium_comma_three(line: str):
    """v5 ④ 프리미엄 — 물음표 없이 쉼표로 '정확히 세 덩이'인 고민 줄 → [3덩이] | None.

    예: `내년 가게 매출, 대출 갚는 시기, 동업` → 3개. 날짜·시각·이메일이 섞인 줄은 고민이 아니다.
    """
    s = (line or "").strip()
    if not s or "?" in s or "？" in s:
        return None
    if latpeed._EMAIL_RE.search(s) or _BIRTH_TOKEN_RE.search(s) or _TIME_SNIPPET_RE.search(s):
        return None
    parts = [p.strip() for p in re.split(r"[,，、;；]", s) if p.strip()]
    if len(parts) != 3:
        return None
    return parts


def _split_worry_parts(value: str, *, premium3: bool = False) -> list[str]:
    """고민 한 줄 값 → 고민 조각들(v5).

    - `돈 언제 모여요?, 이직해도 될까요?, 결혼해도 될까요?` 처럼 묻는 말이 여러 번 나오는
      쉼표·구분자 고민을 나눈다(물음표 2개 이상 또는 질문 꼴 조각 2개 이상).
    - v5 ④ 프리미엄(premium3)은 물음표 없이 쉼표로 정확히 세 덩이여도 셋으로 나눈다.
    - 쉼표가 없는 한 문장은 그대로 둔다.
    """
    v = (value or "").strip()
    if not v:
        return []
    if re.search(r"[/|]", v):
        base = [p.strip() for p in re.split(r"\s*[/|]\s*", v) if p.strip()]
    else:
        base = [v]
    out = []
    for seg in base:
        marks = seg.count("?") + seg.count("？")
        parts = [p.strip() for p in re.split(r"[,，、;；]", seg) if p.strip()]
        q_parts = sum(1 for p in parts if _QUESTION_RE.search(p))
        if len(parts) >= 2 and (marks >= 2 or q_parts >= 2):
            out.extend(parts)
        elif marks >= 2:
            chunks = [c.strip() for c in re.split(r"(?<=[?？])\s+", seg) if c.strip()]
            out.extend(chunks if len(chunks) >= 2 else [seg])
        elif premium3 and marks == 0 and len(parts) == 3:
            out.extend(parts)   # v5 ④ 프리미엄 쉼표 정확히 세 덩이
        else:
            out.append(seg)
    return out


def _extract_worries(text: str, *, known_topic: str | None = None,
                     status_phrase_to_drop: str | None = None) -> list[str]:
    """자유 글/고민 값에서 고민 문장만 골라낸다.

    - 상태 문구·별칭만 있는 구간은 고민이 아니다(상황 칸으로 간 것) → 버린다.
    - 상태 문구 뒤에 질문이 붙은 구간은 상태 문구 부분만 떼어내고 질문을 남긴다.
    - '+' 질문처럼 보이는 구간인지(`_QUESTION_RE`) 확인한다 — 짐작으로 만들지 않는다.
    """
    worries: list[str] = []
    for seg in _scrub_segments(text):
        seg2 = _clean_segment(seg)
        if not seg2:
            continue
        if _compact(seg2) in {_compact(x) for x in _FILLER_WORDS}:
            continue
        hit = _longest_status_phrase_in(seg, topic=known_topic)
        if hit:
            _t, _label, start, end = hit
            is_q = bool(_QUESTION_RE.search(seg2))
            if not is_q:
                # 상황 표현만 있는 구간 → 고민 아님
                continue
            if _is_standalone_phrase(seg, end):
                rest = seg[:start] + " " + seg[end:]
                rest = _clean_segment(rest)
                if not rest or not _QUESTION_RE.search(rest):
                    continue
                seg2 = rest
            # 문장 속 단어로 상황 문구가 들어간 경우(예: '이직해도 될까요')는 문장을 그대로 둔다
        if status_phrase_to_drop:
            seg2 = re.sub(re.escape(status_phrase_to_drop), " ", seg2).strip()
            seg2 = _clean_segment(seg2)
            if not seg2:
                continue
        # 아주 짧은 토막(단어 하나짜리)은 질문으로 보지 않는다
        if not _QUESTION_RE.search(seg2) and len(seg2) < 4:
            continue
        c = latpeed._clean_worry(seg2)[:120]
        if c and c not in worries:
            worries.append(c)
    return worries[:3]


# ---------------------------------------------------------------------------
# 공개 계약
# ---------------------------------------------------------------------------
def parse_customer_input(raw_order: dict) -> dict:
    """네이버 주문 원문 → 고객 입력값.

    옵션(productOption) → 배송 메모(shippingMemo) 순으로 읽는다.
    """
    po = raw_order if isinstance(raw_order, dict) else {}
    memo = po.get("shippingMemo") or ""
    # v5 ④ 프리미엄(19,800원 · 고민 3문항) 여부 — 물음표 없는 쉼표 세 덩이 고민 분리에 쓴다
    _code = str(po.get("sellerProductCode") or "")
    premium3 = (_code == "ss-19800") or _code.endswith("-19800")
    opt_text = _option_text(po)
    opt = _parse_option_text(opt_text) if opt_text else {
        "topic": None, "status": None, "gender": None, "city": None,
        "name": None, "email": None, "worries": []}
    lines = _split_lines(memo)
    out = {"source": "shippingMemo", "warnings": []}

    # ---------------------------------------------------------------- 옵션
    out["option_topic"] = None
    if opt.get("topic"):
        t = latpeed.parse_topic_text(opt["topic"]) or _exact_topic_label(opt["topic"])
        out["option_topic"] = t
    out["option_status"] = opt.get("status") or None
    out["option_gender"] = latpeed.parse_gender_text(opt["gender"]) if opt.get("gender") else None
    out["option_city"] = None
    out["option_name"] = (str(opt.get("name") or "").strip()[:20] or None) if opt.get("name") else None
    opt_email = latpeed.normalize_email(opt.get("email")) if opt.get("email") else None
    if opt.get("email") and not opt_email:
        # 옵션 이메일이 형식에 안 맞으면 메모에서 찾지 않고 그대로 멈춘다
        raise InputParseError("EMAIL_MISSING", "option_email_unreadable")

    # ------------------------------------------------------------ 1) 이메일
    # v4 — 서로 다른 이메일이 둘 이상 보이면(옵션·메모 어디에 있든) 짐작하지 않고 멈춘다.
    found_emails: list[str] = []
    if opt_email:
        found_emails.append(opt_email)
    for m in latpeed._EMAIL_RE.finditer(memo or ""):
        e = latpeed.normalize_email(m.group(0))
        if e and e not in found_emails:
            found_emails.append(e)
    for m in latpeed._EMAIL_RE.finditer(opt_text or ""):
        e = latpeed.normalize_email(m.group(0))
        if e and e not in found_emails:
            found_emails.append(e)
    if len(found_emails) > 1:
        raise InputParseError("EMAIL_MISMATCH", f"count={len(found_emails)}")
    email = found_emails[0] if found_emails else None
    if not email:
        raise InputParseError("EMAIL_MISSING")
    typo = latpeed.detect_email_typo(email)
    if typo:
        raise InputParseError("EMAIL_DOMAIN_TYPO", f"domain≈{typo}")
    out["email"] = email

    # ------------------------------------------------------- 2) 생년월일
    braw = _find(lines, "생년월일", "생일", "양력", "음력")
    btext = braw if braw else memo
    try:
        birth = latpeed.parse_birth_text(btext)
        latpeed.validate_birth(birth, btext)
    except latpeed.PermanentError as e:
        raise InputParseError(getattr(e, "code", "BIRTH_INVALID"))
    out["birth"] = birth

    # ------------------------------------------------------------ 3) 시각
    traw = _find(lines, "시각", "시간")
    if traw is not None and traw != "":
        time_val, unknown = _resolve_time_labeled(traw)
    else:
        time_val, unknown = _resolve_time_from_text(memo)
    out["time"] = time_val
    out["unknownTime"] = unknown

    # ------------------------------------------------- 4) 이름(옵션 > 라벨)
    if out["option_name"]:
        out["name"] = out["option_name"]
    else:
        nraw = _find(lines, "이름", "표지")
        out["name"] = (nraw or "").strip()[:20] or None

    # ------------------------------------------------------------ 5) 성별
    if out["option_gender"]:
        out["gender"] = out["option_gender"]
    else:
        graw = _find(lines, "성별")
        if graw:
            out["gender"] = latpeed.parse_gender_text(graw)
        else:
            out["gender"] = _gender_from_text(memo)

    # ------------------------------------------------------------ 6) 도시
    craw = _find(lines, "태어난곳", "도시", "출생지", "지역")
    city_raw = opt.get("city") or craw
    if city_raw:
        city, matched = latpeed.parse_city_text(city_raw)
        if not matched:
            raise InputParseError("CITY_UNKNOWN")
        out["city"] = city
        if opt.get("city"):
            out["option_city"] = city
    else:
        out["city"] = None
        # v4 — 시각·생년월일과 같은 줄에 적은 도시(예: '1993/12/01 양력 오후 2시 30분 부산')
        for _k, _v, _raw in lines:
            if not (_TIME_SNIPPET_RE.search(_raw) or _BIRTH_TOKEN_RE.search(_raw)):
                continue
            found_city = _city_from_text(_raw)
            if found_city:
                out["city"] = found_city
                break

    # ------------------------------------------------------- 7) 상황(옵션 우선)
    status_from_label = _find(lines, "상황")
    if out["option_status"]:
        out["status"] = out["option_status"]
        out["source"] = "shippingMemo+productOption" if memo else "productOption"
    elif status_from_label:
        out["status"] = status_from_label.strip() or None
    else:
        out["status"] = None
    out["status_hits"] = _scan_status_hits(memo)

    # ---------------------------------------------------- 8) 갈래 · 고민
    #   `갈래:`/`주제:` 라벨 → topic_in_memo (고민 값에서는 절대 주제를 뽑지 않는다)
    #   `고민` 라벨 → worries (그 글자 그대로)
    topic_in_memo = None
    worry_src = []          # 고민 원문 조각들
    gom_lines = []
    for key, val, _raw in lines:
        if not key:
            continue
        k_has_topic = ("갈래" in key or "주제" in key)
        k_has_worry = ("고민" in key)
        if k_has_topic and k_has_worry:
            # 옛 템플릿 한 줄: `갈래·고민: 연애 / 질문1 / 질문2`
            parts = [p.strip() for p in re.split(r"[/|]", val) if p.strip()]
            if parts and _exact_topic_label(parts[0]):
                if topic_in_memo is None:
                    topic_in_memo = _exact_topic_label(parts[0])
                worry_src.extend(parts[1:])
            else:
                worry_src.extend(parts)
        elif k_has_topic and topic_in_memo is None:
            topic_in_memo = latpeed.parse_topic_text(val)
        elif k_has_worry:
            gom_lines.append(val)

    out["topic_in_memo"] = topic_in_memo

    worries: list[str] = []
    if gom_lines:
        for val in gom_lines:
            v = val.strip()
            if not v:
                continue
            # v5 ③ 이름표(`고민:`/`고민1:` …)가 붙은 고민은 날짜·시각을 지우지 않고 원문 그대로 보존한다.
            #   (날짜·시각 제거는 이름표 없는 자유 글에서만 — _extract_worries)
            #   단, 그 줄에 이메일·양력/음력·'시간모름' 처럼 다른 칸 값이 섞여 들어온 경우만 걷어낸다(v4 유지).
            mixed = bool(latpeed._EMAIL_RE.search(v) or _CALENDAR_WORDS_RE.search(v)
                         or _TIME_UNKNOWN_CTX_RE.search(v))
            if mixed:
                # 한 줄에 다른 칸까지 섞여 들어온 값 — 필드 부분을 걷어내고 고민만 남긴다
                worries.extend(_extract_worries(v))
            else:
                for p in _split_worry_parts(v, premium3=premium3):
                    c = latpeed._clean_worry(p)
                    if c and c not in worries:
                        worries.append(c)
    elif worry_src:
        for p in worry_src:
            for q in _split_worry_parts(p, premium3=premium3):
                c = latpeed._clean_worry(q)
                if c and c not in worries:
                    worries.append(c)
    elif not topic_in_memo:
        # 라벨이 전혀 없는 자유 글(한 줄·번호 나열) — 남은 글에서 질문만 고른다.
        # v4 — 라벨이 붙은 줄(태어난 도시·성별·이름·이메일 …)은 고민 후보에서 뺀다
        #      (한 줄에 다른 칸과 섞여 들어온 경우에만 그 줄의 '묻는 말' 조각을 남긴다).
        fb_parts = []
        for key, val, raw in lines:
            if not key or not _is_meta_key(key):
                fb_parts.append(raw)
            else:
                for p in re.split(r"[/|]", val):
                    if _QUESTION_RE.search(p):
                        fb_parts.append(p)
        if premium3:
            # v5 ④ 프리미엄 — 이름표 없는 줄도 물음표 없이 쉼표로 정확히 세 덩이면 셋으로 나눈다
            for el in fb_parts:
                chunks = _premium_comma_three(el)
                if chunks:
                    for p in chunks:
                        c = latpeed._clean_worry(p)
                        if c and c not in worries:
                            worries.append(c)
                else:
                    worries.extend(_extract_worries(el))
        else:
            worries.extend(_extract_worries("\n".join(fb_parts)))

    out["worries"] = worries[:3]
    out["warnings"] = []
    option_used = bool(out["option_status"] or out["option_gender"] or out["option_name"]
                       or opt_email or opt.get("topic") or opt.get("city"))
    if option_used:
        out["source"] = "shippingMemo+productOption" if memo else "productOption"
    return out


# v1 이름 호환용 — 새 이름은 parse_customer_input 하나다.
parse_shipping_memo = parse_customer_input
