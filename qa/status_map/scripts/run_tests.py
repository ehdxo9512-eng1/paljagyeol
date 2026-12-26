# -*- coding: utf-8 -*-
"""status_map v2 사본 단위 전수 시험 (라이브 무변경 · 파일만 읽음).

- tests/pkg_v2/checkout: patched/latpeed.py + inputs/live_config.py·live_db.py·live_alerts.py
- tests/pkg_v1/checkout: inputs/live_latpeed.py (현재 라이브 v1) — 6문장 v1/v2 대조용
- 28개 사이트 QST 라벨 전수, #sta(TOP[topic].st) == config statuses,
  기타 미인식 → None, 충돌 우선순위(이별 > 결혼 앞 > 기혼 > 연애 중), 시험 6문장,
  _order_from_draft / normalize 보류(PermanentError) 동작, 알림 문구.
"""
import json
import pathlib
import re
import shutil
import sys
import traceback

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26')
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
        seg = s[s.index(topic + ':{'):]
        seg = seg[:seg.index('st:[')]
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

    pkg_v2 = build_pkg('pkg_v2', W / 'patched/latpeed.py')
    pkg_v1 = build_pkg('pkg_v1', IN / 'live_latpeed.py')

    lp2, cfg = load(pkg_v2, 'v2')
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

    # 1) 28개 QST 라벨 전수 → 전부 그 주제 #sta 옵션
    EXPECTED_28 = {
        ('love', '솔로·썸'): '지금은 혼자예요',
        ('love', '연애 중'): '연애 중이에요',
        ('love', '이별·재회'): '헤어진 사람이 생각나요',
        ('love', '기혼'): '기혼이에요',
        ('love', '기타(직접 적기)'): None,  # 문장 없음 → 보류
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
        got = lp2._status_label_for(t, l)
        want = EXPECTED_28[(t, l)]
        ck(f'28:{t}:{l}', got, want)
        ck(f'28:{t}:{l}:in#sta', got in top[t], True)
        table28.append({'topic': t, 'site': l, 'mapped': got, 'in_sta': got in top[t]})

    # 2) 시험 6문장 (클로드) — 주제별 + 사이트가 실제 보내는 값 모양
    six = [
        ('남편과 헤어졌어요', 'love', '기타 · 남편과 헤어졌어요', '헤어진 사람이 생각나요'),
        ('곧 결혼해요', 'love', '기타 · 곧 결혼해요', '결혼을 앞두고 있어요'),
        ('썸 타는 중', 'love', '기타 · 썸 타는 중', '썸이 있어요'),
        ('첫째가 있고 둘째 생각 중', 'baby', '첫째가 있고 둘째 생각 중', '자연스럽게 기다리고 있어요'),
        ('육아휴직 중', 'work', '기타 · 육아휴직 중', '쉬면서 방향을 찾고 있어요'),
        ('그냥 궁금해서요', 'love', '기타 · 그냥 궁금해서요', None),
    ]
    lp1, _ = load(pkg_v1, 'v1')
    six_rows = []
    for sent, topic, wire, want in six:
        got2 = lp2._status_label_for(topic, wire)
        got1 = lp1._status_label_for(topic, wire)
        ck(f'6문장:{sent}:{topic}', got2, want)
        note2 = lp2._status_note_for(topic, wire)
        ck(f'6문장note:{sent}', note2, sent)
        six_rows.append({
            'sentence': sent, 'topic': topic, 'wire_value': wire,
            'v2_status_label': got2, 'v2_result': ('발송' if got2 else '발송 보류(None)'),
            'v1_status_label': got1, 'v1_result': ('발송' if got1 else '발송 보류(None)'),
            'note_saved': note2,
        })
    # 6문장을 5주제 모두에 넣었을 때 행렬 (참고)
    matrix = {}
    for sent, _, wire, _ in six:
        row = {}
        for t in ('love', 'work', 'baby', 'wealth', 'relation'):
            w = sent if t == 'baby' else '기타 · ' + sent
            row[t] = lp2._status_label_for(t, w)
        matrix[sent] = row

    # 3) 충돌 우선순위 (이별 > 결혼 앞 > 기혼 > 연애 중)
    pri = [
        ('기타 · 남편과 헤어졌어요', '헤어진 사람이 생각나요'),
        ('기타 · 남편이랑 헤어지고 싶어요', '헤어진 사람이 생각나요'),
        ('기타 · 아내와 이혼 고민 중이에요', '헤어진 사람이 생각나요'),
        ('기타 · 남편이랑 결혼한 지 3년 됐어요', '기혼이에요'),
        ('기타 · 결혼 생활이 힘들어요', '기혼이에요'),
        ('기타 · 곧 결혼해요', '결혼을 앞두고 있어요'),
        ('기타 · 결혼 준비 중이에요', '결혼을 앞두고 있어요'),
        ('기타 · 연애 중인데 곧 결혼해요', '결혼을 앞두고 있어요'),
        ('기타 · 연애 중인데 결혼 얘기가 나와요', '연애 중이에요'),
        ('기타 · 연애한 지 2년 됐어요', '연애 중이에요'),
        ('기타 · 3년 만났는데 상대가 결혼 얘기를 자꾸 피해요', '연애 중이에요'),
        ('기타 · 남편이랑 요즘 한마디도 안 하고 사는데 언제쯤 풀릴까요', '기혼이에요'),
        ('기타 · 전 남친이 새벽에 연락 왔는데 다시 만나도 또 헤어질까요', '헤어진 사람이 생각나요'),
        ('기타 · 소개팅남이 카톡은 빠른데 만나자는 말을 안 해요 마음 있는 걸까요', '썸이 있어요'),
        ('기타 · 짝사랑 고백해도 될까요', '썸이 있어요'),
    ]
    for raw, want in pri:
        ck('우선순위:' + raw[5:], lp2._status_label_for('love', raw), want)

    # 4) 기타 미인식 → None (전 주제)
    none_cases = [
        ('love', '기타 · 그냥 궁금해서요'), ('love', '기타'), ('love', '기타(직접 적기)'),
        ('work', '기타 · 그냥 궁금해서요'), ('work', '기타'),
        ('baby', '그냥 궁금해서요'), ('baby', '기타'), ('baby', '기타 · 그냥 궁금해서요'),
        ('wealth', '기타 · 전세 만기인데 집주인이 보증금 안 돌려줘서 너무 불안해요'),
        ('wealth', '기타 · 작년에 코인으로 3천 날렸는데 올해 다시 들어가도 될까요'),
        ('relation', '기타 · 나를 진짜 응원해 주는 귀인은 어떤 나이대·성격일까요'),
        ('relation', '기타'),
    ]
    for t, raw in none_cases:
        ck(f'미인식None:{t}:{raw[:24]}', lp2._status_label_for(t, raw), None)
    # 매핑표에 없는(기타 아닌) 라벨도 None
    ck('미지라벨None', lp2._status_label_for('love', '존재하지않는라벨'), None)
    ck('옛합친칸None', lp2._status_label_for('work', '학생·사업·쉬는 중'), None)

    # 5) 기타 인식 규칙 전수(20문장 감사 + 변형)
    etc_cases = [
        ('love', '기타 · 결혼 날짜를 잡았어요', '결혼을 앞두고 있어요'),
        ('work', '기타 · 연봉은 좋은데 야근이 너무 많아서 건강이 걱정돼요 퇴사할까요', '이직을 생각하고 있어요'),
        ('work', '기타 · 30대 중반에 완전히 다른 직무로 바꿔도 늦지 않을까요', '이직을 생각하고 있어요'),
        ('work', '기타 · 프리랜서 독립하면 첫 6개월 버틸 수 있을까요', '내 일을 시작하고 싶어요'),
        ('work', '기타 · 공무원 시험 2년째 떨어졌는데 한 번 더 도전할까요', '시험을 준비하고 있어요'),
        ('baby', '시험관 2차 실패하고 지쳤는데 몇 달 쉬고 다시 해야 할까요', '시험관이나 인공수정을 준비해요'),
        ('baby', '첫째랑 나이 터울 4살 이상 벌어져도 괜찮을까요', '자연스럽게 기다리고 있어요'),
        ('baby', '임신 초기인데 회사에 언제 말하는 게 좋을까요', '지금 임신 중이에요'),
        ('baby', '막달인데 출산 전에 꼭 마음 준비할 점이 있을까요', '지금 임신 중이에요'),
        ('baby', '임신 8주인데 회사에 언제 알려야 할까요', '지금 임신 중이에요'),
        ('wealth', '기타 · 부모님이랑 같이 카페 차릴까 고민 중인데 동업해도 괜찮을까요', '사업·가게를 해요'),
        ('wealth', '기타 · 부업으로 스마트스토어랑 블로그 중 뭐가 저한테 맞을까요', '프리랜서·부업 중이에요'),
        ('wealth', '기타 · 월급 받으면서 부업도 하고 있어요', '프리랜서·부업 중이에요'),
        ('relation', '기타 · 10년 된 절친이랑 돈 문제로 틀어졌는데 먼저 연락해야 할까요', '친구 사이가 고민이에요'),
        ('relation', '기타 · 회사 팀장님이 저만 유독 찍는 것 같은데 어떻게 버틸까요', '직장·동료 사이가 고민이에요'),
        ('relation', '기타 · 시댁/처가랑 명절마다 너무 스트레스 받는데 거리 둬도 될까요', '가족 사이가 고민이에요'),
    ]
    for t, raw, want in etc_cases:
        ck(f'기타:{t}:{raw[5:25]}', lp2._status_label_for(t, raw), want)

    # 6) _order_from_draft — 미인식은 PermanentError(발송 보류), 인식은 주문 생성 필드
    base_birth = {'y': 1995, 'm': 8, 'd': 30}
    base_top = {'lunar': False, 'leap': False, 'time': '09:00', 'unknownTime': False,
                'city': '서울', 'gender': 'female'}
    pay = {'email': 'qa@example.com', 'name': '검증', 'method': 'card'}
    draft_cases = [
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
            o = lp2._order_from_draft(d, 'TESTCODE', {'id': 'evt-test'}, {}, '{}', {}, pay, amount, 'webhook')
            got = o['status_label']
            ck(f'주문:{topic}:{raw[:18]}', got, want)
            ck(f'주문note:{topic}:{raw[:18]}', o.get('status_note'), want_note)
            draft_rows.append({'topic': topic, 'input': raw, 'outcome': '발송 대기',
                               'status_label': got, 'status_note': o.get('status_note')})
        except lp2.PermanentError as e:
            ck(f'보류:{topic}:{raw[:18]}', e.code, want)
            draft_rows.append({'topic': topic, 'input': raw, 'outcome': '발송 보류(PermanentError 422)',
                               'status_label': None, 'status_note': None, 'code': e.code})

    # baby 주문 경로
    d = {'productId': 'topic_19800', 'topic': 'baby', 'birth': base_birth, 'name': '검증', 'worries': [],
         'babyStatus': '첫째가 있고 둘째 생각 중', **base_top}
    o = lp2._order_from_draft(d, 'TESTCODE', {'id': 'evt-b'}, {}, '{}', {}, pay, 19800, 'webhook')
    ck('baby주문:첫째둘째', o['status_label'], '자연스럽게 기다리고 있어요')
    ck('baby주문note:첫째둘째', o['status_note'], '첫째가 있고 둘째 생각 중')
    d['babyStatus'] = '그냥 궁금해서요'
    try:
        lp2._order_from_draft(d, 'TESTCODE', {'id': 'evt-b2'}, {}, '{}', {}, pay, 19800, 'webhook')
        ck('baby보류:그냥궁금', False, True)
    except lp2.PermanentError as e:
        ck('baby보류:그냥궁금', e.code, 'BABY_STATUS_UNRECOGNIZED')

    # 7) 알림 문구 — 상태 보류 코드가 들어가고 개인정보(문장) 없음
    alerts = []
    orig_notify = lp2.alerts.notify_operator

    def fake_notify(kind, order=None, message='', extra=None):
        alerts.append({'kind': kind, 'message': message, 'extra': extra})
        return {'ok': True}
    lp2.alerts.notify_operator = fake_notify
    try:
        lp2.notify_unprocessable({'id': 'evt-x', 'payment': {'amount': 19800, 'status': 'SUCCESS', 'method': 'card'}},
                                 {}, '{}', 'LOVE_STATUS_UNRECOGNIZED', 422)
    finally:
        lp2.alerts.notify_operator = orig_notify
    ck('알림1건', len(alerts), 1)
    ck('알림문구에코드', 'LOVE_STATUS_UNRECOGNIZED' in alerts[0]['message'], True)
    ck('알림문구에발송보류', '발송 보류' in alerts[0]['message'], True)
    ck('알림extra.statusHold', alerts[0]['extra'].get('statusHold'), True)
    ck('알림extra.draftCode없음', alerts[0]['extra'].get('draftCode'), None)
    ck('알림에문장없음', '그냥 궁금' not in alerts[0]['message'], True)

    res = {
        'total_checks': len(checks),
        'failed': len(fails),
        'fails': fails[:30],
        'table28': table28,
        'six_sentences': six_rows,
        'six_matrix_all_topics': matrix,
        'draft_rows': draft_rows,
    }
    (W / 'out/test_results_v2.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('TOTAL', len(checks), 'FAIL', len(fails))
    for f in fails[:20]:
        print(' FAIL', f)
    print('--- 6문장')
    for r in six_rows:
        print(' ', r['sentence'], '|', r['topic'], '|', r['wire_value'], '→ v2:', r['v2_status_label'] or 'None(보류)',
              '| v1:', r['v1_status_label'] or 'None(보류)')
    print('--- matrix')
    for k, v in matrix.items():
        print(' ', k, '→', json.dumps(v, ensure_ascii=False))
    return 0 if not fails else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(2)
