# -*- coding: utf-8 -*-
"""라이브 latpeed.py(b96f8483) 상태별 채움 고민 표 — _questions_for 는 상태를 보지 않는다."""
import sys, pathlib, hashlib
W = pathlib.Path('/workspace/work/paljagyeol/v20-loss-care-2026-12-27')
sys.path.insert(0, str(W / 'cs'))
from checkout import latpeed, config

live = (W / 'inputs' / 'live' / 'live_latpeed.py').read_bytes()
assert hashlib.md5(live).hexdigest() == 'b96f8483d848dac6a12effd4a57a6ccb'

TNAME = {'love': '연애·결혼', 'work': '일·이직', 'baby': '임신·아기', 'wealth': '재물·돈길', 'relation': '인연·귀인'}
# 사이트(index.html PJ_ST_OPTS)가 손님에게 보여 주는 상태 라벨
SITE = {
 'love': ['솔로·썸', '연애 중', '이별·재회', '결혼 앞', '기혼'],
 'work': ['취업 준비', '재직·이직', '창작·프리랜서', '학생', '사업', '쉬는 중'],
 'baby': ['자연 기다림', '시험관·시술', '임신 중'],
 'wealth': ['직장에서 월급 받아요', '월급에 부업도 해요', '내 일을 해요(사업·프리랜서)', '연금·임대·투자로 들어와요', '휴직 중이에요', '지금은 쉬고 있어요·구직 중이에요'],
 'relation': ['가족 사이가 고민이에요', '직장·동료 사이가 고민이에요', '친구 사이가 고민이에요', '모임·이웃 사이가 고민이에요'],
}
# 어긋남 표시: (topic, 상태라벨, 채움문장, '정면'|'약')
MISMATCH = [
 ('love', '지금은 혼자예요', '지금 만나는 사람과 결혼까지 갈 수 있을까요?', '정면', '혼자인데 「지금 만나는 사람」 전제 (클로드 지적 예)'),
 ('love', '지금은 혼자예요', '이 사람과 오래 갈까요?', '정면', '「이 사람」이 없음'),
 ('love', '썸이 있어요', '지금 만나는 사람과 결혼까지 갈 수 있을까요?', '약', '썸은 「지금 만나는 사람」은 아님'),
 ('love', '연애 중이에요', '제 인연은 언제쯤 나타나나요?', '정면', '이미 만나는 사람이 있음'),
 ('love', '결혼을 앞두고 있어요', '제 인연은 언제쯤 나타나나요?', '약', '이미 짝이 정해진 상태'),
 ('love', '헤어진 사람이 생각나요', '지금 만나는 사람과 결혼까지 갈 수 있을까요?', '정면', '지금 만나는 사람 없음'),
 ('love', '기혼이에요', '제 인연은 언제쯤 나타나나요?', '정면', '기혼'),
 ('love', '기혼이에요', '지금 만나는 사람과 결혼까지 갈 수 있을까요?', '정면', '기혼'),
 ('love', '기혼이에요', '이 사람과 오래 갈까요?', '정면', '기혼'),
 ('work', '취업을 준비하고 있어요', '지금 회사를 옮겨도 될까요?', '정면', '다니는 회사가 없음'),
 ('work', '시험을 준비하고 있어요', '지금 회사를 옮겨도 될까요?', '정면', '시험 준비 상태에 회사 이직 질문'),
 ('work', '내 일을 시작하고 싶어요', '지금 회사를 옮겨도 될까요?', '약', '내 일을 시작하려는 상태에 회사 이직 질문'),
 ('work', '쉬면서 방향을 찾고 있어요', '올해 안에 합격 소식이 있을까요?', '정면', '쉬는 중(응시 아님)'),
 ('work', '쉬면서 방향을 찾고 있어요', '지금 회사를 옮겨도 될까요?', '정면', '쉬는 중(회사 없음)'),
 ('baby', '자연스럽게 기다리고 있어요', '시험관을 준비하는데 마음이 편한 달이 있을까요?', '정면', '자연 기다림에 시험관 전제 (클로드 지적 예)'),
 ('baby', '자연스럽게 기다리고 있어요', '출산 준비는 언제부터 할까요?', '약', '아직 임신 전'),
 ('baby', '지금 임신 중이에요', '시험관을 준비하는데 마음이 편한 달이 있을까요?', '정면', '이미 임신 중'),
 ('baby', '언젠가 아이를 갖고 싶어요', '시험관을 준비하는데 마음이 편한 달이 있을까요?', '약', '아직 시술을 준비하는 상태가 아님'),
 ('baby', '언젠가 아이를 갖고 싶어요', '출산 준비는 언제부터 할까요?', '약', '아직 임신 전'),
 ('wealth', '프리랜서·부업 중이에요', '부업을 시작해도 될까요', '정면', '이미 부업 중'),
 ('relation', '가족 사이가 고민이에요', '동료와 잘 지내려면 어떻게 할까요?', '정면', '가족 고민에 동료 질문'),
 ('relation', '직장·동료 사이가 고민이에요', '가족과 자꾸 부딪혀요', '정면', '직장·동료 고민에 가족 질문'),
 ('relation', '친구 사이가 고민이에요', '가족과 자꾸 부딪혀요', '정면', '친구 고민에 가족 질문'),
 ('relation', '친구 사이가 고민이에요', '동료와 잘 지내려면 어떻게 할까요?', '정면', '친구 고민에 동료 질문'),
 ('relation', '모임·이웃 사이가 고민이에요', '가족과 자꾸 부딪혀요', '정면', '모임·이웃 고민에 가족 질문'),
 ('relation', '모임·이웃 사이가 고민이에요', '동료와 잘 지내려면 어떻게 할까요?', '정면', '모임·이웃 고민에 동료 질문'),
]
mm = {(t, s, q): (lv, why) for t, s, q, lv, why in MISMATCH}

out = []
A = out.append
A('# latpeed.py 상태별 채움 고민 표 (라이브 b96f8483 · 2026-12-27)')
A('')
A('- 대상: 라이브 `/opt/paljagyeol/checkout-server/checkout/latpeed.py` — md5 `b96f8483d848dac6a12effd4a57a6ccb` (읽기 전용 복사, 2026-12-27 03:08 KST 수집)')
A('- 함수: `_questions_for(topic, product_id, worries)` — **latpeed.py 1314행**. 시그니처에 **상태(state) 인자 없음**.')
A('  호출 2곳(1452행 `_order_from_draft` · 1728행 `_order_from_webhook`) 모두 `(topic, product_id, worries)`만 넘김 → **5주제 각 상태가 모두 같은 기본 문장으로 채워진다(상태 분기 0).**')
A('- 동작: 손님 고민(worries)을 정리해 앞에 채우고, 모자란 자리를 `SUGGESTED[topic]` 순서대로 채움. `topic_19800` → 3문항, `topic_9900` → 1문항.')
A('- 아래 표: 19,800원 = 고민 0개일 때 빈칸 3개가 채워지는 문장(고민 1개를 적으면 그 뒤 2개, 2개를 적으면 마지막 1개가 채워짐) · 9,900원 = 고민 0개일 때 1개 채움. **같은 주제 안에서는 상태가 달라도 채움 문장이 똑같다.**')
A('')
A('## SUGGESTED (latpeed.py 124~132행)')
A('')
A('| 주제 | SUGGESTED[topic] (순서대로) |')
A('|---|---|')
for t in ['love', 'work', 'baby', 'wealth', 'relation']:
    A(f'| {TNAME[t]}({t}) | ' + ' · '.join(f'{i+1}. {q}' for i, q in enumerate(latpeed.SUGGESTED[t])) + ' |')
A('')
A('## 전 상태 × 기본 채움 표 (5주제 × 23상태)')
A('')
states = {}
for t in ['love', 'work', 'baby', 'wealth', 'relation']:
    rows = []
    seen = set()
    for s in config.TOPICS[t]['statuses']:
        rows.append((s, '')); seen.add(s)
    for s in SITE[t]:
        m = latpeed._status_label_for(t, s)
        if m and m not in seen:
            rows.append((m, s)); seen.add(m)
    # attach site labels for all site values
    smap = {}
    for s in SITE[t]:
        m = latpeed._status_label_for(t, s)
        smap.setdefault(m, []).append(s)
    states[t] = (rows, smap)
    q19 = latpeed._questions_for(t, 'topic_19800', [])
    q99 = latpeed._questions_for(t, 'topic_9900', [])
    A(f'### {TNAME[t]} ({t})')
    A('')
    A('| 상태 (#sta 라벨) | 사이트에서 고르는 라벨 → 매핑 | 19,800원 기본 채움 3문장 | 9,900원 기본 채움 1문장 | 어긋남 |')
    A('|---|---|---|---|---|')
    for s, _ in states[t][0]:
        site = ', '.join(smap.get(s, [])) or '—'
        bad = []
        for i, q in enumerate(q19):
            k = (t, s, q)
            if k in mm: bad.append(f'{"정면" if mm[k][0]=="정면" else "약"}: {i+1}. {mm[k][1]}')
        for q in q99:
            k = (t, s, q)
            if k in mm and not any(q == x for x in q19): bad.append(f'{"정면" if mm[k][0]=="정면" else "약"}: 9,900 1. {mm[k][1]}')
        A('| ' + s + ' | ' + site + ' | ' + ' / '.join(q19) + ' | ' + ' / '.join(q99) + ' | ' + ('<br>'.join(bad) if bad else '—') + ' |')
    A('')
tot = {}
for t, s, q, lv, why in MISMATCH:
    tot.setdefault(t, {}).setdefault(lv, 0)
    tot[t][lv] += 1
A('## 어긋남 집계')
A('')
A('| 주제 | 정면 | 약 | 합 |')
A('|---|---|---|---|')
z = y = 0
for t in ['love', 'work', 'baby', 'wealth', 'relation']:
    a = tot.get(t, {}).get('정면', 0); b = tot.get(t, {}).get('약', 0); z += a; y += b
    A(f'| {TNAME[t]}({t}) | {a} | {b} | {a+b} |')
A(f'| **합계** | **{z}** | **{y}** | **{z+y}** |')
A('')
A('- 9,900원 1문항 채움은 `SUGGESTED[topic][0]` 뿐 → 9,900원에서 어긋나는 상태: 연애 중·결혼 앞(약)·기혼(「제 인연은 언제쯤 나타나나요?」), 쉬면서 방향을 찾고 있어요(「올해 안에 합격 소식이 있을까요?」)')
A('- `기타(직접 적기)`는 상태 라벨이 아니라 키워드 규칙(`_STATUS_ETC_RULES`)으로 매핑되고, 못 알아보면 None(발송 보류 · POST /api/drafts 422). 채움 문장 표에는 안 들어감.')
A('- 참고(상태 매핑, 채움과 별개): wealth 사이트 라벨 `연금·임대·투자로 들어와요`·`휴직 중이에요` → latpeed `_STATUS_ALIASES` 가 `직장에서 월급 받아요` 로 매핑(topic_maker #sta 4종뿐). 이 상태 손님의 월 4칸은 모두 `직장에서 월급 받아요` 책.')
A('- 참고: filler 는 `SUGGESTED` 4개 중 앞에서부터 고르고 이미 쓴 고민과 겹치면 건너뛴다. 예) 19,800원에서 고민 1개([「유산한 뒤 다시 해도 될까요」])면 2번째 칸=「아이 기운이 가장 강한 때는 언제인가요?」, 3번째 칸=「시험관을 준비하는데 마음이 편한 달이 있을까요?」 (v19 b07 PDF 실측과 일치).')
A('')
p = W / 'qa' / 'v20_loss_care' / 'latpeed_fill_table.md'
p.write_text('\n'.join(out) + '\n', encoding='utf-8')
print('wrote', p, len('\n'.join(out)), 'chars')
print('totals: 정면', z, '약', y, '합', z+y)
