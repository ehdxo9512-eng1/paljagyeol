# -*- coding: utf-8 -*-
"""status_map v4 사본 단위 전수 시험 (v3 228 검사 승계 + v4 신규) (라이브 무변경 · 파일만 읽음).

- tests/pkg_v3/checkout : patched/latpeed.py (v3) + inputs/live_config.py·live_db.py·live_alerts.py
- tests/pkg_v2/checkout : ../status-map-v2-2026-12-26/patched/latpeed.py (v2 사본) — v2/v3 대조
- tests/pkg_v1/checkout : inputs/live_latpeed.py (현재 라이브 v1 20:41) — v1/v3 대조
검사: 28개 사이트 QST 라벨 전수 · #sta == config · v2 6문장 유지 · v3 9문장 ·
      보류(유산·출산) 규칙과 오탐 방지 · love 우선순위 유지 · _order_from_draft 보류 코드 · 알림 문구.
"""
import json
import pathlib
import re
import shutil
import sys
import traceback

W = pathlib.Path('/workspace/work/paljagyeol/night-p0-fix-v2-2026-12-26')
V3W = pathlib.Path('/workspace/work/paljagyeol/status-map-v3-2026-12-26')
V2W = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26')
IN = W / 'inputs'


def build_pkg(name, latpeed_src):
    pkg = W / 'tests' / name / 'checkout'
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / '__init__.py').write_text('', encoding='utf-8')
    shutil.copyfile(latpeed_src, pkg / 'latpeed.py')
    shutil.copyfile(IN / 'live_config.py', pkg / 'config.py')
    shutil.copyfile(IN / 'live_db.py', pkg / 'db.py')
    shutil.copyfile(IN / 'live_alerts.py', pkg / 'alerts.py')
    return pkg.parent


def load(pkg_parent, modname):
    for k in list(sys.modules):
        if k == 'checkout' or k.startswith('checkout.'):
            del sys.modules[k]
    sys.path.insert(0, str(pkg_parent))
    try:
        import checkout.latpeed as lp
        import checkout.config as cfg
    finally:
        sys.path.remove(str(pkg_parent))
    return lp, cfg


def parse_qst(html):
    i = html.index('var QST={')
    s = html[i:i + 6000]
    out = []
    for topic in ('love', 'work', 'baby', 'wealth', 'relation'):
        st = s[s.index(topic + ':{'):]
        st = st[st.index('st:['):st.index(']}', st.index('st:['))]
        labels = re.findall(r't:"([^"]+)"', st)
        assert labels, topic
        out.append((topic, labels))
    return out


def parse_top_st(html):
    i = html.index('const TOP={')
    s = html[i:i + 4000]
    out = {}
    for topic in ('love', 'work', 'baby', 'wealth', 'relation'):
        j = s.index(topic + ':{')
        seg = s[j:]
        st = seg[seg.index('st:['):seg.index(']', seg.index('st:['))]
        out[topic] = re.findall(r"'([^']+)'", st)
    return out


def main():
    qst_html = (IN / 'live_index.html').read_text(encoding='utf-8')
    top_html = (IN / 'live_topic_maker_v2.html').read_text(encoding='utf-8')
    qst = parse_qst(qst_html)
    top = parse_top_st(top_html)

    build_pkg('pkg_v4', W / 'patched/latpeed.py')
    build_pkg('pkg_v3', V3W / 'patched/latpeed.py')
    build_pkg('pkg_v2', V2W / 'patched/latpeed.py')
    build_pkg('pkg_v1', IN / 'live_latpeed.py')

    lp4, cfg = load(W / 'tests/pkg_v4', 'v4')
    lp3, _ = load(W / 'tests/pkg_v3', 'v3')
    lp2, _ = load(W / 'tests/pkg_v2', 'v2')
    lp1, _ = load(W / 'tests/pkg_v1', 'v1')
    lp4, cfg = load(W / 'tests/pkg_v4', 'v4')   # reload v4 (모듈 이름 충돌 방지)

    checks = []
    fails = []

    def ck(name, got, want):
        ok = got == want
        checks.append((name, ok, got, want))
        if not ok:
            fails.append((name, got, want))
        return ok

    # 0) #sta 옵션 == config statuses
    for t in ('love', 'work', 'baby', 'wealth', 'relation'):
        ck(f'#sta옵션==config[{t}]', top[t], cfg.TOPICS[t]['statuses'])

    # 1) 28개 QST 라벨 전수 (v3 에서도 동일)
    EXPECTED_28 = {
        ('love', '솔로·썸'): '지금은 혼자예요',
        ('love', '연애 중'): '연애 중이에요',
        ('love', '이별·재회'): '헤어진 사람이 생각나요',
        ('love', '기혼'): '기혼이에요',
        ('love', '기타(직접 적기)'): None,
        ('work', '취업 준비'): '취업을 준비하고 있어요',
        ('work', '재직·이직'): '이직을 생각하고 있어요',
        ('work', '창작·프리랜서'): '내 일을 시작하고 싶어요',
        ('work', '학생'): '취업을 준비하고 있어요',
        ('work', '사업'): '내 일을 시작하고 싶어요',
        ('work', '쉬는 중'): '쉬면서 방향을 찾고 있어요',
        ('work', '기타(직접 적기)'): None,
        ('baby', '자연 기다림'): '자연스럽게 기다리고 있어요',
        ('baby', '시험관·시술'): '시험관이나 인공수정을 준비해요',
        ('baby', '임신 중'): '지금 임신 중이에요',
        ('baby', '기타(직접 적기)'): None,
        ('wealth', '직장에서 월급 받아요'): '직장에서 월급 받아요',
        ('wealth', '월급에 부업도 해요'): '프리랜서·부업 중이에요',
        ('wealth', '내 일을 해요(사업·프리랜서)'): '사업·가게를 해요',
        ('wealth', '연금·임대·투자로 들어와요'): '직장에서 월급 받아요',
        ('wealth', '휴직 중이에요'): '직장에서 월급 받아요',
        ('wealth', '지금은 쉬고 있어요·구직 중이에요'): '학생·취업 준비 중이에요',
        ('wealth', '기타(직접 적기)'): None,
        ('relation', '가족 사이가 고민이에요'): '가족 사이가 고민이에요',
        ('relation', '직장·동료 사이가 고민이에요'): '직장·동료 사이가 고민이에요',
        ('relation', '친구 사이가 고민이에요'): '친구 사이가 고민이에요',
        ('relation', '모임·이웃 사이가 고민이에요'): '모임·이웃 사이가 고민이에요',
        ('relation', '기타(직접 적기)'): None,
    }
    all_labels = [(t, l) for t, ls in qst for l in ls]
    ck('QST라벨 총수', len(all_labels), 28)
    ck('QST라벨 집합', sorted(all_labels), sorted(EXPECTED_28))
    table28 = []
    for t, l in all_labels:
        if l == '기타(직접 적기)':
            continue
        got = lp4._status_label_for(t, l)
        want = EXPECTED_28[(t, l)]
        ck(f'28:{t}:{l}', got, want)
        ck(f'28:{t}:{l}:in#sta', got in top[t], True)
        table28.append({'topic': t, 'site': l, 'mapped': got, 'in_sta': got in top[t]})

    # 2) v2 시험 6문장 — v3 에서도 그대로
    six = [
        ('남편과 헤어졌어요', 'love', '기타 · 남편과 헤어졌어요', '헤어진 사람이 생각나요', None),
        ('곧 결혼해요', 'love', '기타 · 곧 결혼해요', '결혼을 앞두고 있어요', None),
        ('썸 타는 중', 'love', '기타 · 썸 타는 중', '썸이 있어요', None),
        ('첫째가 있고 둘째 생각 중', 'baby', '첫째가 있고 둘째 생각 중', '자연스럽게 기다리고 있어요', None),
        ('육아휴직 중', 'work', '기타 · 육아휴직 중', '쉬면서 방향을 찾고 있어요', None),
        ('그냥 궁금해서요', 'love', '기타 · 그냥 궁금해서요', None, None),
    ]
    six_rows = []
    for sent, topic, wire, want, want_code in six:
        ck(f'6문장:{sent}:{topic}', lp4._status_label_for(topic, wire), want)
        ck(f'6문장code:{sent}', lp4._status_hold_code(topic, wire), want_code)
        six_rows.append({
            'sentence': sent, 'topic': topic, 'wire_value': wire,
            'v3': lp4._status_label_for(topic, wire), 'v3_code': lp4._status_hold_code(topic, wire),
            'v2': lp2._status_label_for(topic, wire), 'v1': lp1._status_label_for(topic, wire),
            'note_saved': lp4._status_note_for(topic, wire),
        })

    # 3) v3 신규 9문장 (클로드 1586359053330677831)
    nine = [
        ('임신했다가 유산했어요', 'baby', '임신했다가 유산했어요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('임신 중단', 'baby', '임신 중단', None, 'BABY_STATUS_HOLD_LOSS'),
        ('아이를 보냈어요', 'baby', '아이를 보냈어요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('출산했어요', 'baby', '출산했어요', None, 'BABY_STATUS_HOLD_BIRTH'),
        ('출산한 지 두 달', 'baby', '출산한 지 두 달', None, 'BABY_STATUS_HOLD_BIRTH'),
        ('배란일', 'baby', '배란일', '자연스럽게 기다리고 있어요', None),
        ('약속을 자꾸 어겨요', 'love', '기타 · 약속을 자꾸 어겨요', None, None),
        ('헤어질까 고민이에요', 'love', '기타 · 헤어질까 고민이에요', '연애 중이에요', None),
        ('이혼할까 고민이에요', 'love', '기타 · 이혼할까 고민이에요', '기혼이에요', None),
    ]
    nine_rows = []
    for sent, topic, wire, want, want_code in nine:
        got = lp4._status_label_for(topic, wire)
        code = lp4._status_hold_code(topic, wire)
        ck(f'9문장:{sent}', got, want)
        ck(f'9문장code:{sent}', code, want_code)
        nine_rows.append({
            'sentence': sent, 'topic': topic, 'wire_value': wire,
            'v3': got, 'v3_code': code, 'v3_outcome': ('발송' if got else ('발송 보류 · ' + (code or ''))),
            'v2': lp2._status_label_for(topic, wire),
            'v2_code': (lp2._status_hold_code(topic, wire) if hasattr(lp2, '_status_hold_code') else None),
            'v1': lp1._status_label_for(topic, wire),
            'note_saved': lp4._status_note_for(topic, wire),
        })

    # 4) 보류 규칙 — 변형과 오탐 방지
    hold_cases = [
        ('baby', '유산했어요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('baby', '계류유산 진단받았어요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('baby', '작년에 사산했어요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('baby', '임신 12주인데 중단해야 할까요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('baby', '아기를 잃었어요', None, 'BABY_STATUS_HOLD_LOSS'),
        ('baby', '출산했어', None, 'BABY_STATUS_HOLD_BIRTH'),
        ('baby', '출산한지 6개월 됐어요', None, 'BABY_STATUS_HOLD_BIRTH'),
        ('baby', '애 낳았어요', None, 'BABY_STATUS_HOLD_BIRTH'),
        # 오탐 방지 — 임신 중 문장은 그대로 임신 중
        ('baby', '임신 초기인데 회사에 언제 말하는 게 좋을까요', '지금 임신 중이에요', None),
        ('baby', '임신 8주인데 회사에 언제 알려야 할까요', '지금 임신 중이에요', None),
        ('baby', '막달인데 출산 전에 꼭 마음 준비할 점이 있을까요', '지금 임신 중이에요', None),
        ('baby', '출산 예정일과 좋은 날이 궁금해요', '지금 임신 중이에요', None),
        ('baby', '병원에서 출산 날짜를 고르래요', '지금 임신 중이에요', None),
        ('baby', '시험관 2차 실패하고 지쳤는데 몇 달 쉬고 다시 해야 할까요', '시험관이나 인공수정을 준비해요', None),
        ('baby', '배란 유도 주사 맞고 있어요', '시험관이나 인공수정을 준비해요', None),
        ('baby', '배란 테스트기 해요', '자연스럽게 기다리고 있어요', None),
        ('baby', '생리 불순인데 배란이 되는 걸까요', '자연스럽게 기다리고 있어요', None),
        ('baby', '첫째랑 나이 터울 4살 이상 벌어져도 괜찮을까요', '자연스럽게 기다리고 있어요', None),
        ('baby', '둘째 계획 중인데 시기 언제가 좋을까요', '자연스럽게 기다리고 있어요', None),
    ]
    for topic, raw, want, want_code in hold_cases:
        ck(f'보류/유지:{raw[:22]}', lp4._status_label_for(topic, raw), want)
        ck(f'보류코드:{raw[:22]}', lp4._status_hold_code(topic, raw), want_code)

    # 5) love v3 우선순위 — 헤어질까·이혼할까 · 약속 제거
    love_cases = [
        ('기타 · 헤어질까 고민이에요', '연애 중이에요'),
        ('기타 · 헤어질지 고민돼요', '연애 중이에요'),
        ('기타 · 여자친구랑 헤어질까 고민이에요', '연애 중이에요'),
        ('기타 · 연애 3년 됐는데 헤어질까 고민이에요', '연애 중이에요'),
        ('기타 · 이혼할까 고민이에요', '기혼이에요'),
        ('기타 · 이혼할지 고민중이에요', '기혼이에요'),
        ('기타 · 남편과 헤어질까 고민이에요', '기혼이에요'),
        ('기타 · 남편이랑 이혼할까 고민이에요', '기혼이에요'),
        ('기타 · 아내와 이혼할지 정해야 해요', '기혼이에요'),
        ('기타 · 결혼한 지 3년인데 헤어질까 고민이에요', '기혼이에요'),
        # 약속 — 낱말 하나는 제거, 결혼 약속만 결혼 앞
        ('기타 · 약속을 자꾸 어겨요', None),
        ('기타 · 약속 시간에 자꾸 늦어요', None),
        ('기타 · 약속이 너무 많아요', None),
        ('기타 · 결혼 약속을 했어요', '결혼을 앞두고 있어요'),
        ('기타 · 결혼을 약속했어요', '결혼을 앞두고 있어요'),
        ('기타 · 약속한 결혼 날짜가 다가와요', '결혼을 앞두고 있어요'),
        # 기존 이별/기혼/연애/썸 유지
        ('기타 · 남편과 헤어졌어요', '헤어진 사람이 생각나요'),
        ('기타 · 이혼했어요', '헤어진 사람이 생각나요'),
        ('기타 · 헤어졌어요', '헤어진 사람이 생각나요'),
        ('기타 · 곧 결혼해요', '결혼을 앞두고 있어요'),
        ('기타 · 남편이랑 결혼한 지 3년 됐어요', '기혼이에요'),
        ('기타 · 연애한 지 2년 됐어요', '연애 중이에요'),
        ('기타 · 썸 타는 중', '썸이 있어요'),
    ]
    for raw, want in love_cases:
        ck('love:' + raw[5:], lp4._status_label_for('love', raw), want)

    # 6) v2 우선순위·기타 인식·미인식 목록이 v3 에서도 그대로
    keep = [
        ('love', '기타 · 남편이랑 헤어지고 싶어요', '헤어진 사람이 생각나요'),
        ('love', '기타 · 아내와 이혼 고민 중이에요', '헤어진 사람이 생각나요'),
        ('love', '기타 · 결혼 생활이 힘들어요', '기혼이에요'),
        ('love', '기타 · 결혼 준비 중이에요', '결혼을 앞두고 있어요'),
        ('love', '기타 · 연애 중인데 곧 결혼해요', '결혼을 앞두고 있어요'),
        ('love', '기타 · 연애 중인데 결혼 얘기가 나와요', '연애 중이에요'),
        ('love', '기타 · 3년 만났는데 상대가 결혼 얘기를 자꾸 피해요', '연애 중이에요'),
        ('love', '기타 · 남편이랑 요즘 한마디도 안 하고 사는데 언제쯤 풀릴까요', '기혼이에요'),
        ('love', '기타 · 전 남친이 새벽에 연락 왔는데 다시 만나도 또 헤어질까요', '헤어진 사람이 생각나요'),
        ('love', '기타 · 소개팅남이 카톡은 빠른데 만나자는 말을 안 해요 마음 있는 걸까요', '썸이 있어요'),
        ('love', '기타 · 짝사랑 고백해도 될까요', '썸이 있어요'),
        ('work', '기타 · 연봉은 좋은데 야근이 너무 많아서 건강이 걱정돼요 퇴사할까요', '이직을 생각하고 있어요'),
        ('work', '기타 · 30대 중반에 완전히 다른 직무로 바꿔도 늦지 않을까요', '이직을 생각하고 있어요'),
        ('work', '기타 · 프리랜서 독립하면 첫 6개월 버틸 수 있을까요', '내 일을 시작하고 싶어요'),
        ('work', '기타 · 공무원 시험 2년째 떨어졌는데 한 번 더 도전할까요', '시험을 준비하고 있어요'),
        ('wealth', '기타 · 부모님이랑 같이 카페 차릴까 고민 중인데 동업해도 괜찮을까요', '사업·가게를 해요'),
        ('wealth', '기타 · 부업으로 스마트스토어랑 블로그 중 뭐가 저한테 맞을까요', '프리랜서·부업 중이에요'),
        ('wealth', '기타 · 월급 받으면서 부업도 하고 있어요', '프리랜서·부업 중이에요'),
        ('relation', '기타 · 10년 된 절친이랑 돈 문제로 틀어졌는데 먼저 연락해야 할까요', '친구 사이가 고민이에요'),
        ('relation', '기타 · 회사 팀장님이 저만 유독 찍는 것 같은데 어떻게 버틸까요', '직장·동료 사이가 고민이에요'),
        ('relation', '기타 · 시댁/처가랑 명절마다 너무 스트레스 받는데 거리 둬도 될까요', '가족 사이가 고민이에요'),
        ('love', '기타 · 그냥 궁금해서요', None), ('love', '기타', None), ('love', '기타(직접 적기)', None),
        ('work', '기타 · 그냥 궁금해서요', None), ('work', '기타', None),
        ('baby', '그냥 궁금해서요', None), ('baby', '기타', None), ('baby', '기타 · 그냥 궁금해서요', None),
        ('wealth', '기타 · 전세 만기인데 집주인이 보증금 안 돌려줘서 너무 불안해요', None),
        ('relation', '기타', None),
        ('love', '존재하지않는라벨', None), ('work', '학생·사업·쉬는 중', None),
    ]
    for topic, raw, want in keep:
        ck(f'유지:{topic}:{raw[:20]}', lp4._status_label_for(topic, raw), want)

    # 7) _order_from_draft — 보류 코드·발송 상태
    base_birth = {'y': 1995, 'm': 8, 'd': 30}
    base_top = {'lunar': False, 'leap': False, 'time': '09:00', 'unknownTime': False,
                'city': '서울', 'gender': 'female'}
    pay = {'email': 'qa@example.com', 'name': '검증', 'method': 'card'}
    draft_cases = [
        # v3 신규
        ('baby', '임신했다가 유산했어요', 19800, 'BABY_STATUS_HOLD_LOSS', None),
        ('baby', '임신 중단', 19800, 'BABY_STATUS_HOLD_LOSS', None),
        ('baby', '아이를 보냈어요', 9900, 'BABY_STATUS_HOLD_LOSS', None),
        ('baby', '출산했어요', 19800, 'BABY_STATUS_HOLD_BIRTH', None),
        ('baby', '출산한 지 두 달', 19800, 'BABY_STATUS_HOLD_BIRTH', None),
        ('baby', '배란일', 19800, '자연스럽게 기다리고 있어요', '배란일'),
        ('love', '기타 · 약속을 자꾸 어겨요', 19800, 'LOVE_STATUS_UNRECOGNIZED', None),
        ('love', '기타 · 헤어질까 고민이에요', 19800, '연애 중이에요', '헤어질까 고민이에요'),
        ('love', '기타 · 이혼할까 고민이에요', 19800, '기혼이에요', '이혼할까 고민이에요'),
        # v2 유지
        ('love', '기타 · 남편과 헤어졌어요', 19800, '헤어진 사람이 생각나요', '남편과 헤어졌어요'),
        ('love', '기타 · 곧 결혼해요', 19800, '결혼을 앞두고 있어요', '곧 결혼해요'),
        ('love', '기타 · 썸 타는 중', 19800, '썸이 있어요', '썸 타는 중'),
        ('love', '기혼', 19800, '기혼이에요', None),
        ('love', '이별·재회', 19800, '헤어진 사람이 생각나요', None),
        ('love', '기타 · 그냥 궁금해서요', 19800, 'LOVE_STATUS_UNRECOGNIZED', None),
        ('work', '기타 · 육아휴직 중', 19800, '쉬면서 방향을 찾고 있어요', '육아휴직 중'),
        ('work', '기타 · 그냥 궁금해서요', 19800, 'WORK_STATUS_UNRECOGNIZED', None),
        ('wealth', '지금은 쉬고 있어요·구직 중이에요', 19800, '학생·취업 준비 중이에요', None),
        ('wealth', '내 일을 해요(사업·프리랜서)', 19800, '사업·가게를 해요', None),
        ('wealth', '기타 · 그냥 궁금해서요', 19800, 'WEALTH_STATUS_UNRECOGNIZED', None),
        ('relation', '기타 · 그냥 궁금해서요', 9900, 'RELATION_STATUS_UNRECOGNIZED', None),
        ('relation', '기타 · 가족이랑 자꾸 부딪혀요', 9900, '가족 사이가 고민이에요', '가족이랑 자꾸 부딪혀요'),
    ]
    draft_rows = []
    for topic, raw, amount, want, want_note in draft_cases:
        d = {'productId': 'topic_19800' if amount == 19800 else 'topic_9900', 'topic': topic,
             'birth': base_birth, 'name': '검증', 'worries': [], **base_top}
        if topic == 'baby':
            d['babyStatus'] = raw
        else:
            d['statusLabel'] = raw
        try:
            o = lp4._order_from_draft(d, 'TESTCODE', {'id': 'evt-test'}, {}, '{}', {}, pay, amount, 'webhook')
            ck(f'주문:{topic}:{raw[:18]}', o['status_label'], want)
            ck(f'주문note:{topic}:{raw[:18]}', o.get('status_note'), want_note)
            draft_rows.append({'topic': topic, 'input': raw, 'outcome': '발송 대기(주문 생성)',
                               'status_label': got_or(o['status_label']), 'status_note': o.get('status_note')})
        except lp4.PermanentError as e:
            ck(f'보류:{topic}:{raw[:18]}', e.code, want)
            ck(f'보류Http:{topic}:{raw[:18]}', e.http_status, 422)
            draft_rows.append({'topic': topic, 'input': raw, 'outcome': '발송 보류(PermanentError 422)',
                               'status_label': None, 'status_note': None, 'code': e.code})

    # 8) 알림 문구 — 사유 코드가 들어가고 개인정보(문장) 없음
    alerts = []
    orig_notify = lp4.alerts.notify_operator

    def fake_notify(kind, order=None, message='', extra=None):
        alerts.append({'kind': kind, 'message': message, 'extra': extra})
        return {'ok': True}
    lp4.alerts.notify_operator = fake_notify
    try:
        lp4.notify_unprocessable({'id': 'evt-x', 'payment': {'amount': 19800, 'status': 'SUCCESS', 'method': 'card'}},
                                 {}, '{}', 'BABY_STATUS_HOLD_LOSS', 422)
        lp4.notify_unprocessable({'id': 'evt-y', 'payment': {'amount': 19800, 'status': 'SUCCESS', 'method': 'card'}},
                                 {}, '{}', 'BABY_STATUS_HOLD_BIRTH', 422)
        lp4.notify_unprocessable({'id': 'evt-z', 'payment': {'amount': 19800, 'status': 'SUCCESS', 'method': 'card'}},
                                 {}, '{}', 'LOVE_STATUS_UNRECOGNIZED', 422)
    finally:
        lp4.alerts.notify_operator = orig_notify
    ck('알림3건', len(alerts), 3)
    ck('알림LOSS문구', ('BABY_STATUS_HOLD_LOSS' in alerts[0]['message'] and '발송 보류' in alerts[0]['message']
                      and '유산' in alerts[0]['message']), True)
    ck('알림LOSS추가', alerts[0]['extra'].get('statusHold'), True)
    ck('알림BIRTH문구', ('BABY_STATUS_HOLD_BIRTH' in alerts[1]['message'] and '출산' in alerts[1]['message']), True)
    ck('알림BIRTH추가', alerts[1]['extra'].get('statusHold'), True)
    ck('알림UNREC추가', alerts[2]['extra'].get('statusHold'), True)
    ck('알림에문장없음', all('유산했어요' not in a['message'] for a in alerts), True)

    # 9) v4 신규 3문장 (클로드 지적) — '지금 임신 중이에요' 금지
    v4_new = [
        ('임신 준비 3주째예요', 'baby', '임신 준비 3주째예요', '언젠가 아이를 갖고 싶어요', None),
        ('출산이 무서워서 미뤄요', 'baby', '출산이 무서워서 미뤄요', None, None),
        ('임신이 안 돼요', 'baby', '임신이 안 돼요', None, None),
    ]
    v4_rows = []
    for sent, topic, wire, want, want_code in v4_new:
        got = lp4._status_label_for(topic, wire)
        code = lp4._status_hold_code(topic, wire)
        ck(f'v4신규3:{sent}:not임신중', got != '지금 임신 중이에요', True)
        ck(f'v4신규3:{sent}', got, want)
        ck(f'v4신규3code:{sent}', code, want_code)
        v4_rows.append({
            'sentence': sent, 'topic': topic, 'wire_value': wire,
            'v4': got, 'v4_code': code,
            'v4_outcome': ('발송 대기' if got else ('발송 보류 · ' + (code or 'BABY_STATUS_UNRECOGNIZED(422)'))),
            'v3': lp3._status_label_for(topic, wire), 'v1': lp1._status_label_for(topic, wire),
            'note_saved': lp4._status_note_for(topic, wire),
        })

    # 9-b) v4 가드 변형 — 임신 중 표지가 분명하면 지금 임신 중이에요 유지
    v4_guard = [
        ('기타 · 임신 준비 중인데 출산이 무서워요', '언젠가 아이를 갖고 싶어요'),
        ('기타 · 아이가 안 생겨서 미루고 있어요', None),
        ('기타 · 아직 준비 중이에요', '언젠가 아이를 갖고 싶어요'),
        ('기타 · 임신 20주인데 출산이 무서워요', '지금 임신 중이에요'),
        ('기타 · 임신 중인데 출산이 무서워요', '지금 임신 중이에요'),
        ('기타 · 임신 8주 초기인데 출산이 무서워요', '지금 임신 중이에요'),
        ('기타 · 시험관 준비 3주째예요', '시험관이나 인공수정을 준비해요'),
        ('기타 · 임신 준비로 엽산 먹고 있어요', '언젠가 아이를 갖고 싶어요'),
    ]
    v4_guard_rows = []
    for raw, want in v4_guard:
        got = lp4._status_label_for('baby', raw)
        ck('v4가드:' + raw[5:], got, want)
        ck('v4가드:not임신중:' + raw[5:], got != '지금 임신 중이에요', True) if want != '지금 임신 중이에요' else None
        v4_guard_rows.append({'input': raw, 'v4': got, 'v3': lp3._status_label_for('baby', raw)})

    # 10) parse_draft_input v4 — POST /api/drafts 단계에서 돈 받기 전에 422/안내
    def _db(topic='baby', **kw):
        d = {'productId': 'topic_9900' if topic == 'work' else 'topic_19800', 'topic': topic,
             'name': '검증', 'birth': {'y': 1995, 'm': 5, 'd': 15}, 'lunar': False, 'leap': False,
             'time': '13:50', 'unknownTime': False, 'city': '서울', 'gender': 'female',
             'worries': ['질문 하나']}
        d.update(kw)
        return d

    draft_stage = [
        ('baby 미선택', _db('baby', babyStatus=None, statusLabel=''), 422, 'BABY_STATUS_MISSING', '지금 상황에 가까운 것을 하나만 골라 주세요.'),
        ('baby 무서워서', _db('baby', babyStatus='출산이 무서워서 미뤄요', statusLabel='기타 · 출산이 무서워서 미뤄요'), 422, 'BABY_STATUS_UNRECOGNIZED', '지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요.'),
        ('baby 안 돼요', _db('baby', babyStatus='임신이 안 돼요', statusLabel='기타 · 임신이 안 돼요'), 422, 'BABY_STATUS_UNRECOGNIZED', '지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요.'),
        ('baby 유산', _db('baby', babyStatus='임신했다가 유산했어요', statusLabel='기타 · 임신했다가 유산했어요'), 422, 'BABY_STATUS_HOLD_LOSS', '지금 상황에 가까운 것을 하나만 골라 주세요.'),
        ('baby 출산', _db('baby', babyStatus='출산했어요', statusLabel='기타 · 출산했어요'), 422, 'BABY_STATUS_HOLD_BIRTH', '지금 상황에 가까운 것을 하나만 골라 주세요.'),
        ('baby 준비 3주', _db('baby', babyStatus='임신 준비 3주째예요', statusLabel='기타 · 임신 준비 3주째예요'), 200, None, None),
        ('baby 자연 기다림', _db('baby', babyStatus='자연 기다림', statusLabel='자연 기다림'), 200, None, None),
        ('baby 임신 중', _db('baby', babyStatus='임신 중', statusLabel='임신 중'), 200, None, None),
        ('love 기타 미인식', _db('love', statusLabel='기타 · 그냥 궁금해서요'), 422, 'LOVE_STATUS_UNRECOGNIZED', '지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요.'),
        ('love 기타 인식', _db('love', statusLabel='기타 · 헤어질까 고민이에요'), 200, None, None),
        ('love 상태 미선택(안 골라도 돼요)', _db('love', statusLabel=None), 200, None, None),
        ('love 상태 선택', _db('love', statusLabel='연애 중'), 200, None, None),
        ('work 상태 미선택', _db('work', statusLabel=None), 422, 'WORK_STATUS_MISSING', '지금 상황에 가까운 것을 하나만 골라 주세요.'),
        ('work 기타 미인식', _db('work', statusLabel='기타 · 그냥 궁금해서요'), 422, 'WORK_STATUS_UNRECOGNIZED', '지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요.'),
        ('work 기타 인식', _db('work', statusLabel='기타 · 육아휴직 중'), 200, None, None),
        ('wealth 기타 미인식', _db('wealth', statusLabel='기타 · 그냥 궁금해서요'), 422, 'WEALTH_STATUS_UNRECOGNIZED', '지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요.'),
        ('wealth 상태 미선택(안 골라도 돼요)', _db('wealth', statusLabel=None), 200, None, None),
        ('relation 기타 미인식', _db('relation', statusLabel='기타 · 그냥 궁금해서요'), 422, 'RELATION_STATUS_UNRECOGNIZED', '지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요.'),
        ('relation 기타 인식', _db('relation', statusLabel='기타 · 가족이랑 자꾸 부딪혀요'), 200, None, None),
        ('newyear', {'productId': 'newyear_990', 'topic': 'newyear', 'name': '검증', 'birth': {'y': 1995, 'm': 5, 'd': 15}, 'lunar': False, 'leap': False, 'time': None, 'unknownTime': True, 'city': '서울', 'gender': 'female', 'worries': []}, 200, None, None),
    ]
    draft_stage_rows = []
    for name, body, want_status, want_code, want_msg in draft_stage:
        try:
            p = lp4.parse_draft_input(body)
            ck(f'초안:{name}:status', 200, want_status)
            ck(f'초안:{name}:code', None, want_code)
            draft_stage_rows.append({'case': name, 'status': 200, 'code': None, 'message': None, 'topic': p['topic']})
        except lp4.DraftInputError as e:
            ck(f'초안:{name}:status', e.http_status, want_status)
            ck(f'초안:{name}:code', e.code, want_code)
            ck(f'초안:{name}:message', e.message, want_msg)
            ck(f'초안:{name}:msg-no-pii', ('임신 준비 3주' not in e.message and '무서워서' not in e.message and '안 돼요' not in e.message), True)
            draft_stage_rows.append({'case': name, 'status': e.http_status, 'code': e.code, 'message': e.message, 'topic': body.get('topic')})

    res = {
        'total_checks': len(checks),
        'failed': len(fails),
        'fails': fails[:30],
        'table28': table28,
        'six_sentences': six_rows,
        'nine_sentences': nine_rows,
        'v4_new_sentences': v4_rows,
        'v4_guard': v4_guard_rows,
        'draft_stage': draft_stage_rows,
        'draft_rows': draft_rows,
        'alerts': alerts,
    }
    (W / 'out/test_results_v4.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('TOTAL', len(checks), 'FAIL', len(fails))
    for f in fails[:30]:
        print(' FAIL', f)
    print('--- v2 6문장 (v4 결과)')
    for r in six_rows:
        print(' ', r['sentence'], '|', r['topic'], '→ v4:', r['v3'] or ('None(보류)' + (' ' + r['v3_code'] if r['v3_code'] else '')),
              '| v2:', r['v2'] or 'None(보류)', '| v1:', r['v1'] or 'None(보류)')
    print('--- v3 신규 9문장 (v4 결과)')
    for r in nine_rows:
        print(' ', r['sentence'], '|', r['topic'], '→ v4:', r['v3'] or ('None(보류) ' + (r['v3_code'] or '')),
              '| v2:', r['v2'] or 'None(보류)', '| v1:', r['v1'] or 'None(보류)')
    print('--- v4 신규 3문장 (v3 → v4)')
    for r in v4_rows:
        print(' ', r['sentence'], '| v3:', r['v3'] or 'None(보류)', '→ v4:', r['v4'] or ('None(보류) ' + (r['v4_code'] or 'BABY_STATUS_UNRECOGNIZED(422)')))
    print('--- v4 가드 변형')
    for r in v4_guard_rows:
        print(' ', r['input'], '| v3:', r['v3'], '→ v4:', r['v4'])
    print('--- POST /api/drafts 단계 (parse_draft_input v4)')
    for r in draft_stage_rows:
        print(' ', r['case'], '→', r['status'], r['code'] or '', r['message'] or '')
    return 0 if not fails else 1


def got_or(v):
    return v


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(2)
