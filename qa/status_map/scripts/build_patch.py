# -*- coding: utf-8 -*-
"""status_map v2 패치 사본 생성 — 라이브(latpeed ceb73661 · v1) → patched v2.

- 입력: inputs/live_latpeed.py (ceb73661efc11b405d47d2da74a03f71, 20:41 라이브)
- 출력: patched/latpeed.py · patched/config.py(무변경 복사) · patched/db.py(무변경 복사)
        diff/latpeed.py.diff (v1 → v2)
        diff/latpeed.py.from_original.diff (원본 84761890 → v2)
        diff/config.py.diff · diff/db.py.diff (원본 → v1/v2, status-map-fix 산출물 그대로)
"""
import hashlib
import pathlib
import shutil
import subprocess

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26')
V1 = pathlib.Path('/workspace/work/paljagyeol/status-map-fix-2026-12-26/inputs')
WANT_LIVE = 'ceb73661efc11b405d47d2da74a03f71'


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


def rep(src, old, new, count=1):
    n = src.count(old)
    assert n == count, (n, old[:90])
    return src.replace(old, new)


def main():
    s = (W / 'inputs/live_latpeed.py').read_text(encoding='utf-8')
    assert md5(W / 'inputs/live_latpeed.py') == WANT_LIVE

    # 1) 머리 주석
    old_hdr = """# ---------------------------------------------------------------------------
# 2026-12-26 P0 — 사이트 상태 라벨(index.html QST[topic].st[].t) → topic_maker #sta 라벨 전수 매핑
#   · 사이트가 보내는 statusLabel 은 #sta 옵션 문구(topic_maker_v2.html TOP[topic].st)와 글자가 다르다
#     (예: love '이별·재회' vs #sta '헤어진 사람이 생각나요', wealth '월급에 부업도 해요' 등).
#   · '기타(직접 적기)'는 사이트가 love·work·wealth·relation 은 '기타 · <한 줄>' 로,
#     baby 는 접두어 없이 babyStatus=<한 줄> 로 보낸다(index.html je.stl / askIn()).
#     → 보류하지 않고 키워드로 상태를 고르고, 못 고르면 그 주제 첫 상태(기본)로 보낸다.
#     → 입력 문장은 _status_note_for() 로 꺼내 주문(status_note)에 보존한다.
#   · 매핑표에 없는 '기타'가 아닌 값은 None(발송 보류) — 사이트가 새 상태 라벨을 넣으면 조용히 넘기지 않는다.
# ---------------------------------------------------------------------------"""
    new_hdr = """# ---------------------------------------------------------------------------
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
# ---------------------------------------------------------------------------"""
    s = rep(s, old_hdr, new_hdr)

    # 2) 기본값 dict 삭제 + 키워드 규칙 v2 (love 차례 · baby 첫째/둘째 · wealth 휴직 정리)
    old_rules_start = s.index("# '기타' 직접 입력의 기본 상태 = 그 주제 #sta 첫 옵션")
    old_rules_end = s.index('_STATUS_ETC_PREFIXES = (')
    old_rules = s[old_rules_start:old_rules_end]
    new_rules = '''# '기타' 문장 키워드 규칙(위에서부터 먼저 맞는 것). 아는 말을 못 찾으면 None(발송 보류 + 운영자 알림).
#   2026-12-26 v2 — 클로드·뮤즈 지적 반영:
#     · love 충돌 차례: 이별 > 결혼 앞 > 기혼 > 연애 중 (그 뒤 썸)
#         「남편과 헤어졌어요」 → 이별 먼저 → '헤어진 사람이 생각나요' (기혼 아님)
#     · baby 첫째·둘째·터울 → '자연스럽게 기다리고 있어요'
_STATUS_ETC_RULES = {
    "love": [
        # 1) 이별 — 가장 먼저
        (r"이혼|헤어|이별|재회|전\\s*남친|전\\s*여친|전남친|전여친|다시\\s*만|돌아오|끝난\\s*인연|놓친\\s*인연", "헤어진 사람이 생각나요"),
        # 2) 결혼 앞 — '결혼 생활·결혼한' 같은 기혼 표현은 아래 3)에서 받도록 '결혼 + 앞/준비/날짜/할…'만 받는다
        (r"결혼[을은이도]?\\s*(?:앞|준비|날짜|할|해요|하려|할까|예정|언제|생각|계획|식)|곧\\s*결혼|약속|프러포즈|상견례|예식|웨딩|신혼\\s*집", "결혼을 앞두고 있어요"),
        # 3) 기혼
        (r"부부|남편|아내|와이프|신랑|시댁|처가|시아버지|장모|결혼\\s*생활|기혼|유부|신혼|결혼\\s*(?:한|했)|아이\\s*(?:아빠|엄마)", "기혼이에요"),
        # 4) 연애 중
        (r"연애|사귀|남친|여친|애인|연인|만났|만나는|만나고\\s*있|권태기|연락이\\s*뜸", "연애 중이에요"),
        # 5) 썸
        (r"썸|짝사랑|고백|소개팅|마음이\\s*있|호감", "썸이 있어요"),
    ],
    "work": [
        (r"시험|자격|공무원", "시험을 준비하고 있어요"),
        (r"창작|프리랜서|사업|가게|창업|내\\s*일|자영업|스토어|블로그", "내 일을 시작하고 싶어요"),
        (r"쉬는\\s*중|쉬고|쉬었|휴직|공백|백수|경력\\s*단절", "쉬면서 방향을 찾고 있어요"),
        (r"재직|이직|승진|연봉|협상|퇴사|사직|직장|계약직|전환|직무|바꿔|바꿀|옮기|그만두|늦지|늦을까|다른\\s*일", "이직을 생각하고 있어요"),
        (r"취업|구직|준비|학생|신입|졸업|지원|면접|합격", "취업을 준비하고 있어요"),
    ],
    "baby": [
        (r"시험관|인공수정|배아|이식|시술|난임|주사|배란", "시험관이나 인공수정을 준비해요"),
        (r"\\d+\\s*주|임신\\s*중|임신\\s*\\d|임신\\s*초기|임신\\s*후기|임신했|막달|만삭|출산|태아|예정일", "지금 임신 중이에요"),
        (r"첫째|둘째|터울|형제|자매", "자연스럽게 기다리고 있어요"),
        (r"자연|기다", "자연스럽게 기다리고 있어요"),
        (r"갖고\\s*싶|갖고싶|언젠가|계획|생각\\s*중|준비", "언젠가 아이를 갖고 싶어요"),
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

# 상태를 고르지 못했을 때 올리는 보류 코드(운영자 알림에 그대로 실린다 → 주제가 보인다)
_STATUS_UNRECOGNIZED_CODE = {
    "love": "LOVE_STATUS_UNRECOGNIZED",
    "work": "WORK_STATUS_UNRECOGNIZED",
    "baby": "BABY_STATUS_UNRECOGNIZED",
    "wealth": "WEALTH_STATUS_UNRECOGNIZED",
    "relation": "RELATION_STATUS_UNRECOGNIZED",
}

'''
    s = s.replace(old_rules, new_rules)

    # 3) _status_label_for: 기타 미인식 → None
    old_etc = """    # 3) '기타' 직접 입력 → 키워드로 고르고, 못 고르면 그 주제 기본(첫 상태). 보류하지 않는다.
    #    baby 는 사이트가 기타 문장을 접두어 없이 babyStatus 로 보낸다.
    note = _etc_text(t)
    if note is None and topic == "baby":
        note = t
    if note is not None:
        for pat, label in _STATUS_ETC_RULES.get(topic, []):
            if re.search(pat, note):
                return label
        return _STATUS_ETC_DEFAULT[topic]"""
    new_etc = """    # 3) '기타' 직접 입력 → 키워드로 고른다. 아는 말을 못 찾으면 None(발송 보류 + 운영자 알림).
    #    baby 는 사이트가 기타 문장을 접두어 없이 babyStatus 로 보낸다.
    note = _etc_text(t)
    if note is None and topic == "baby":
        note = t
    if note is not None:
        for pat, label in _STATUS_ETC_RULES.get(topic, []):
            if re.search(pat, note):
                return label
        return None"""
    s = rep(s, old_etc, new_etc)

    # 4) _order_from_draft — love·wealth·relation 도 미인식이면 PermanentError(발송 보류)
    old_ofd = """    elif topic in config.TOPICS and d.get("statusLabel"):
        status_label = _status_label_for(topic, d.get("statusLabel"))
        status_note = _status_note_for(topic, d.get("statusLabel"))"""
    new_ofd = """    elif topic in config.TOPICS and d.get("statusLabel"):
        # v2: love·wealth·relation 도 고른 상태를 알아보지 못하면 첫 상태로 넘기지 않고 발송 보류
        _sraw = _s(d.get("statusLabel"))
        if _sraw:
            status_label = _status_label_for(topic, _sraw)
            if status_label is None:
                raise PermanentError(_STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
            status_note = _status_note_for(topic, _sraw)"""
    s = rep(s, old_ofd, new_ofd)

    # 5) normalize — 같은 규칙
    old_norm = """    elif topic in config.TOPICS and fields.get("status_raw"):
        status_label = _status_label_for(topic, fields.get("status_raw"))
        status_note = _status_note_for(topic, fields.get("status_raw"))"""
    new_norm = """    elif topic in config.TOPICS and fields.get("status_raw"):
        # v2: love·wealth·relation 도 고른 상태를 알아보지 못하면 첫 상태로 넘기지 않고 발송 보류
        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
        status_note = _status_note_for(topic, fields.get("status_raw"))"""
    s = rep(s, old_norm, new_norm)

    # 6) inspect_payload warnings — love·wealth·relation 도 같은 경고 코드
    old_warn = """    if topic == "work":
        if not fields.get("status_raw"):
            warnings.append("WORK_STATUS_MISSING")
        elif _status_label_for("work", fields.get("status_raw")) is None:
            warnings.append("WORK_STATUS_UNRECOGNIZED")
    return {"""
    new_warn = """    if topic == "work":
        if not fields.get("status_raw"):
            warnings.append("WORK_STATUS_MISSING")
        elif _status_label_for("work", fields.get("status_raw")) is None:
            warnings.append("WORK_STATUS_UNRECOGNIZED")
    if topic in ("love", "wealth", "relation") and fields.get("status_raw"):
        if _status_label_for(topic, fields.get("status_raw")) is None:
            warnings.append(_STATUS_UNRECOGNIZED_CODE[topic])
    return {"""
    s = rep(s, old_warn, new_warn)

    # 7) 운영자 알림 문구 — 상태 보류 코드 힌트(개인정보 없음)
    old_hint = """_DRAFT_ERROR_HINT = {
    "DRAFT_CODE_INVALID": "풀이 번호를 찾을 수 없음(오입력·없는 번호) — 고객 확인 필요",
    "DRAFT_CODE_EXPIRED": "풀이 번호 24시간 만료 — 고객에게 번호 다시 받기 안내 필요",
    "DRAFT_CODE_USED": "이미 사용된 풀이 번호 — 중복 결제·번호 재사용 확인 필요",
}"""
    new_hint = """_DRAFT_ERROR_HINT = {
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
}"""
    s = rep(s, old_hint, new_hint)

    old_notify = """        hint = _DRAFT_ERROR_HINT.get(code)
        if hint:
            msg = f"풀이 번호 보류: {code} — {hint}"
            extra["draftCode"] = True
        else:
            msg = f"래피드 웹훅 처리 불가: {code}\""""
    new_notify = """        hint = _DRAFT_ERROR_HINT.get(code)
        if hint:
            msg = f"풀이 번호 보류: {code} — {hint}"
            extra["draftCode"] = True
        elif code in _STATUS_HOLD_HINT:
            msg = f"상태 확인 필요(발송 보류): {code} — {_STATUS_HOLD_HINT[code]}"
            extra["statusHold"] = True
        else:
            msg = f"래피드 웹훅 처리 불가: {code}\""""
    s = rep(s, old_notify, new_notify)

    (W / 'patched/latpeed.py').write_text(s, encoding='utf-8')
    shutil.copyfile(W / 'inputs/live_config.py', W / 'patched/config.py')
    shutil.copyfile(W / 'inputs/live_db.py', W / 'patched/db.py')

    # diffs
    def diff(a, b, out):
        p = subprocess.run(['diff', '-u', str(a), str(b)], capture_output=True, text=True)
        text = p.stdout
        # 파일 이름을 짧게
        text = text.replace(str(a), a.name).replace(str(b), b.name)
        (W / 'diff' / out).write_text(text, encoding='utf-8')
        return text

    d1 = diff(W / 'inputs/live_latpeed.py', W / 'patched/latpeed.py', 'latpeed.py.diff')
    d2 = diff(V1 / 'live_latpeed.py', W / 'patched/latpeed.py', 'latpeed.py.from_original.diff')
    diff(V1 / 'live_config.py', W / 'patched/config.py', 'config.py.diff')
    diff(V1 / 'live_db.py', W / 'patched/db.py', 'db.py.diff')
    print('patched md5:')
    for f in ('latpeed.py', 'config.py', 'db.py'):
        print(' ', f, md5(W / 'patched' / f), (W / 'patched' / f).stat().st_size)
    print('diff lines: v1->v2', len(d1.splitlines()), 'orig->v2', len(d2.splitlines()))


if __name__ == '__main__':
    main()
