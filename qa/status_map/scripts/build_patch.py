# -*- coding: utf-8 -*-
"""status_map v3 패치 사본 생성 — v2 사본(da9dff98) → patched v3 (라이브 무변경).

- 입력: ../status-map-v2-2026-12-26/patched/latpeed.py (da9dff98fc24ad5267b74eaa9338184e)
        inputs/live_latpeed.py (라이브 ceb73661efc11b405d47d2da74a03f71 — 그대로인지 확인)
- 출력: patched/latpeed.py · patched/config.py(무변경 복사) · patched/db.py(무변경 복사)
        diff/latpeed.py.v2_to_v3.diff (v2 → v3 실제 이번 변경)
        diff/latpeed.py.diff (라이브 v1 → v3) · diff/latpeed.py.from_original.diff (원본 → v3)
        diff/config.py.diff · diff/db.py.diff (원본 → v1 그대로, v3 추가 변경 0)
"""
import hashlib
import pathlib
import shutil
import subprocess

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v3-2026-12-26')
V2 = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26/patched/latpeed.py')
V1IN = pathlib.Path('/workspace/work/paljagyeol/status-map-fix-2026-12-26/inputs')
WANT_LIVE = 'ceb73661efc11b405d47d2da74a03f71'
WANT_V2 = 'da9dff98fc24ad5267b74eaa9338184e'


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


def rep(src, old, new, count=1):
    n = src.count(old)
    assert n == count, (n, old[:120])
    return src.replace(old, new)


def main():
    assert md5(W / 'inputs/live_latpeed.py') == WANT_LIVE, 'live latpeed changed!'
    assert md5(V2) == WANT_V2, 'v2 patched md5 mismatch'
    s = V2.read_text(encoding='utf-8')

    # 1) 머리 주석에 v3 줄 추가
    old_hdr = """#   · love '기타' 키워드 충돌 차례(v2): 이별 > 결혼 앞 > 기혼 > 연애 중 (그 뒤 썸).
# ---------------------------------------------------------------------------"""
    new_hdr = """#   · love '기타' 키워드 충돌 차례(v2): 이별 > 결혼 앞 > 기혼 > 연애 중 (그 뒤 썸).
#   2026-12-26 v3 (클로드 지적 5건) —
#     · baby: 유산|계류|사산|중단|잃|보냈 · 출산했|출산한 지|애 낳았 → 맨 앞에서 None(발송 보류 + 운영 알림, _STATUS_HOLD_RULES)
#     · baby: 배란 → 시험관이 아니라 '자연스럽게 기다리고 있어요'
#     · love: 낱말 하나 '약속' 제거(약속을 자꾸 어겨요 → 결혼 앞 아님) · 결혼 약속만 결혼 앞
#     · love: 헤어질까·헤어질지 → 연애 중이에요 · 이혼할까·이혼할지 → 기혼이에요 (아직 안 헤어진 분 · 이별 규칙보다 먼저)
# ---------------------------------------------------------------------------"""
    s = rep(s, old_hdr, new_hdr)

    # 2) love 규칙 — v3 3줄 앞에 끼우고, '약속' 낱말 제거(결혼 약속만 남김)
    old_love = '''    "love": [
        # 1) 이별 — 가장 먼저
        (r"이혼|헤어|이별|재회|전\\s*남친|전\\s*여친|전남친|전여친|다시\\s*만|돌아오|끝난\\s*인연|놓친\\s*인연", "헤어진 사람이 생각나요"),
        # 2) 결혼 앞 — '결혼 생활·결혼한' 같은 기혼 표현은 아래 3)에서 받도록 '결혼 + 앞/준비/날짜/할…'만 받는다
        (r"결혼[을은이도]?\\s*(?:앞|준비|날짜|할|해요|하려|할까|예정|언제|생각|계획|식)|곧\\s*결혼|약속|프러포즈|상견례|예식|웨딩|신혼\\s*집", "결혼을 앞두고 있어요"),'''
    new_love = '''    "love": [
        # 0-a) 2026-12-26 v3 — 이미 헤어진·이혼한 사실이 분명한 표지 (「전 남친이 … 또 헤어질까요」 같은 재회 질문은 헤어질까보다 이쪽)
        (r"이별|재회|전\\s*남친|전\\s*여친|전남친|전여친|다시\\s*만|돌아오|끝난\\s*인연|놓친\\s*인연|헤어졌|이혼했", "헤어진 사람이 생각나요"),
        # 0-b) v3 — 아직 헤어지지·이혼하지 않은 고민은 이별 키워드(헤어·이혼)보다 먼저 받는다
        #    · 「헤어질까 고민이에요」 → 연애 중이에요 · 「이혼할까 고민이에요」 → 기혼이에요
        #    · 배우자(남편·아내…)가 함께 나온 「헤어질까」는 기혼이에요 (예: 남편과 헤어질까 고민이에요)
        (r"이혼할까|이혼할지", "기혼이에요"),
        (r"(?:남편|아내|와이프|신랑|부부|시댁|처가|기혼|유부|결혼\\s*(?:한|했)).*(?:헤어질까|헤어질지)|(?:헤어질까|헤어질지).*(?:남편|아내|와이프|신랑|부부|시댁|처가|기혼|유부|결혼\\s*(?:한|했))", "기혼이에요"),
        (r"헤어질까|헤어질지", "연애 중이에요"),
        # 1) 이별 — 가장 먼저
        (r"이혼|헤어|이별|재회|전\\s*남친|전\\s*여친|전남친|전여친|다시\\s*만|돌아오|끝난\\s*인연|놓친\\s*인연", "헤어진 사람이 생각나요"),
        # 2) 결혼 앞 — '결혼 생활·결혼한' 같은 기혼 표현은 아래 3)에서 받도록 '결혼 + 앞/준비/날짜/할…'만 받는다
        #    v3: 낱말 하나 '약속' 제거(「약속을 자꾸 어겨요」가 결혼 앞으로 가던 것) — '결혼 약속'만 결혼 앞으로 받는다
        (r"결혼[을은이도]?\\s*(?:앞|준비|날짜|할|해요|하려|할까|예정|언제|생각|계획|식|약속)|곧\\s*결혼|프러포즈|상견례|예식|웨딩|신혼\\s*집", "결혼을 앞두고 있어요"),'''
    s = rep(s, old_love, new_love)

    # 3) baby 규칙 — 배란을 시험관에서 떼어 자연 기다림으로. 보류 규칙은 _STATUS_HOLD_RULES 로 따로(맨 앞).
    old_baby = '''    "baby": [
        (r"시험관|인공수정|배아|이식|시술|난임|주사|배란", "시험관이나 인공수정을 준비해요"),
        (r"\\d+\\s*주|임신\\s*중|임신\\s*\\d|임신\\s*초기|임신\\s*후기|임신했|막달|만삭|출산|태아|예정일", "지금 임신 중이에요"),
        (r"첫째|둘째|터울|형제|자매", "자연스럽게 기다리고 있어요"),'''
    new_baby = '''    "baby": [
        # v3: 유산·계류·사산·중단·잃·보냈 · 출산했·출산한 지·애 낳았 은 아래 규칙보다 맨 앞에서 보류(_STATUS_HOLD_RULES)
        # v3: '배란'은 시험관이 아니라 자연 기다림으로 내렸다
        (r"시험관|인공수정|배아|이식|시술|난임|주사", "시험관이나 인공수정을 준비해요"),
        (r"\\d+\\s*주|임신\\s*중|임신\\s*\\d|임신\\s*초기|임신\\s*후기|임신했|막달|만삭|출산|태아|예정일", "지금 임신 중이에요"),
        (r"첫째|둘째|터울|형제|자매|배란", "자연스럽게 기다리고 있어요"),'''
    s = rep(s, old_baby, new_baby)

    # 4) _STATUS_HOLD_RULES — 미인식 코드 앞에 끼운다
    old_unc = '''# 상태를 고르지 못했을 때 올리는 보류 코드(운영자 알림에 그대로 실린다 → 주제가 보인다)
_STATUS_UNRECOGNIZED_CODE = {'''
    new_unc = '''# 2026-12-26 v3 — '기타' 문장이라도 **임신 책을 보낼 수 없는 내용**은 키워드 규칙보다 맨 앞에서 발송 보류(None + 운영 알림).
#   (클로드 지적: 「임신했다가 유산했어요」「임신 중단」「아이를 보냈어요」·「출산했어요」「출산한 지 두 달」이 '지금 임신 중이에요' 책으로 가고 있었다)
#   · 유산·계류·사산·중단·잃·보냈 → BABY_STATUS_HOLD_LOSS
#   · 출산했·출산한 지·애 낳았  → BABY_STATUS_HOLD_BIRTH (이미 출산 = 임신 중 아님)
#   알림에는 사유 코드만 싣고 고객 문장은 싣지 않는다.
_STATUS_HOLD_RULES = {
    "baby": [
        (r"유산|계류|사산|중단|잃|보냈", "BABY_STATUS_HOLD_LOSS"),
        (r"출산했|출산한\\s*지|애\\s*낳았", "BABY_STATUS_HOLD_BIRTH"),
    ],
}

# 상태를 고르지 못했을 때 올리는 보류 코드(운영자 알림에 그대로 실린다 → 주제가 보인다)
_STATUS_UNRECOGNIZED_CODE = {'''
    s = rep(s, old_unc, new_unc)

    # 5) _status_hold_code 헬퍼 + _status_label_for 맨 앞에서 보류
    old_fn = '''def _status_label_for(topic: str, raw):
    """설문의 '지금 상황/주수' 답을 topic_maker #sta 상태 라벨로 (매핑 불가·기타 아님 → None = 발송 보류)."""
    if topic not in config.TOPICS or not raw:
        return None
    t = _s(raw)
    if not t:
        return None
    # 1) #sta 라벨과 같은 값(공백 무시)'''
    new_fn = '''def _status_hold_code(topic: str, raw):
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
    # 1) #sta 라벨과 같은 값(공백 무시)'''
    s = rep(s, old_fn, new_fn)

    # 6) _order_from_draft — baby/work/기타 주제 보류 코드에 사유(hold) 코드 반영
    s = rep(s,
            '''        status_label = _status_label_for(topic, bs)
        if status_label is None:
            raise PermanentError("BABY_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, bs)''',
            '''        status_label = _status_label_for(topic, bs)
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, bs) or "BABY_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, bs)''')
    s = rep(s,
            '''        status_label = _status_label_for(topic, _wraw)
        if status_label is None:
            raise PermanentError("WORK_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, _wraw)''',
            '''        status_label = _status_label_for(topic, _wraw)
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, _wraw) or "WORK_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, _wraw)''')
    s = rep(s,
            '''            status_label = _status_label_for(topic, _sraw)
            if status_label is None:
                raise PermanentError(_STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
            status_note = _status_note_for(topic, _sraw)''',
            '''            status_label = _status_label_for(topic, _sraw)
            if status_label is None:
                raise PermanentError(_status_hold_code(topic, _sraw) or _STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
            status_note = _status_note_for(topic, _sraw)''')

    # 7) normalize — 같은 규칙 (baby · work · 기타 주제)
    s = rep(s,
            '''        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError("BABY_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, fields.get("status_raw"))''',
            '''        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, fields.get("status_raw")) or "BABY_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, fields.get("status_raw"))''')
    s = rep(s,
            '''        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError("WORK_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, fields.get("status_raw"))''',
            '''        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, fields.get("status_raw")) or "WORK_STATUS_UNRECOGNIZED")
        status_note = _status_note_for(topic, fields.get("status_raw"))''')
    s = rep(s,
            '''        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
        status_note = _status_note_for(topic, fields.get("status_raw"))''',
            '''        status_label = _status_label_for(topic, fields.get("status_raw"))
        if status_label is None:
            raise PermanentError(_status_hold_code(topic, fields.get("status_raw")) or _STATUS_UNRECOGNIZED_CODE.get(topic, "STATUS_UNRECOGNIZED"))
        status_note = _status_note_for(topic, fields.get("status_raw"))''')

    # 8) inspect_payload warnings — 보류 사유 코드
    s = rep(s,
            '''        elif _status_label_for("baby", fields.get("status_raw")) is None:
            warnings.append("BABY_STATUS_UNRECOGNIZED")''',
            '''        elif _status_label_for("baby", fields.get("status_raw")) is None:
            warnings.append(_status_hold_code("baby", fields.get("status_raw")) or "BABY_STATUS_UNRECOGNIZED")''')
    s = rep(s,
            '''        elif _status_label_for("work", fields.get("status_raw")) is None:
            warnings.append("WORK_STATUS_UNRECOGNIZED")''',
            '''        elif _status_label_for("work", fields.get("status_raw")) is None:
            warnings.append(_status_hold_code("work", fields.get("status_raw")) or "WORK_STATUS_UNRECOGNIZED")''')
    s = rep(s,
            '''    if topic in ("love", "wealth", "relation") and fields.get("status_raw"):
        if _status_label_for(topic, fields.get("status_raw")) is None:
            warnings.append(_STATUS_UNRECOGNIZED_CODE[topic])''',
            '''    if topic in ("love", "wealth", "relation") and fields.get("status_raw"):
        if _status_label_for(topic, fields.get("status_raw")) is None:
            warnings.append(_status_hold_code(topic, fields.get("status_raw")) or _STATUS_UNRECOGNIZED_CODE[topic])''')

    # 9) 운영자 알림 문구 — hold 두 코드
    old_hint = '''    "BABY_STATUS_UNRECOGNIZED": "임신·아기 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
}'''
    new_hint = '''    "BABY_STATUS_UNRECOGNIZED": "임신·아기 '기타' 상태 문장을 키워드로 고르지 못함 — 발송 보류. 주문의 상태 문장을 보고 상태를 정해 수동 발송",
    "BABY_STATUS_HOLD_LOSS": "임신·아기: 유산·계류·사산·중단·잃·보냈 문장 — 임신 책을 보내면 안 되는 내용이라 발송 보류. 임신 중으로 바꿔 보내지 말고 고객에게 직접 안내·처리",
    "BABY_STATUS_HOLD_BIRTH": "임신·아기: 출산했·출산한 지·애 낳았 문장 — 이미 출산해 임신 중이 아님. 발송 보류. 임신 책 보내지 말고 고객에게 직접 안내·처리",
}'''
    s = rep(s, old_hint, new_hint)

    (W / 'patched/latpeed.py').write_text(s, encoding='utf-8')
    shutil.copyfile(W / 'inputs/live_config.py', W / 'patched/config.py')
    shutil.copyfile(W / 'inputs/live_db.py', W / 'patched/db.py')

    def diff(a, b, out):
        p = subprocess.run(['diff', '-u', str(a), str(b)], capture_output=True, text=True)
        text = p.stdout.replace(str(a), a.name).replace(str(b), b.name)
        (W / 'diff' / out).write_text(text, encoding='utf-8')
        return text

    d23 = diff(V2, W / 'patched/latpeed.py', 'latpeed.py.v2_to_v3.diff')
    d13 = diff(W / 'inputs/live_latpeed.py', W / 'patched/latpeed.py', 'latpeed.py.diff')
    d0 = diff(V1IN / 'live_latpeed.py', W / 'patched/latpeed.py', 'latpeed.py.from_original.diff')
    diff(V1IN / 'live_config.py', W / 'patched/config.py', 'config.py.diff')
    diff(V1IN / 'live_db.py', W / 'patched/db.py', 'db.py.diff')
    print('patched md5:')
    for f in ('latpeed.py', 'config.py', 'db.py'):
        print(' ', f, md5(W / 'patched' / f), (W / 'patched' / f).stat().st_size)
    print('diff lines: v2->v3', len(d23.splitlines()), 'live->v3', len(d13.splitlines()), 'orig->v3', len(d0.splitlines()))


if __name__ == '__main__':
    main()
