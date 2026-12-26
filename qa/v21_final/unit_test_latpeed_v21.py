# -*- coding: utf-8 -*-
"""v21 latpeed.py 단위 테스트 — 23상태 × 1문항 · 중복(글자/핵심어/뜻) · 미지 상태 · 유산(LOSS) · 9,900원."""
import json, pathlib, sys, hashlib
W = pathlib.Path('/workspace/work/paljagyeol/v21-final-2026-12-27')
sys.path.insert(0, str(W / 'cs'))
from checkout import latpeed, config

fill = json.loads((W / 'inputs' / 'fill.json').read_text(encoding='utf-8'))
assert hashlib.md5((W / 'cs' / 'checkout' / 'latpeed.py').read_bytes()).hexdigest() == '35052c46856c29449c52eac636a6ac49'
assert getattr(latpeed, 'FILL', None) == fill, 'FILL != fill.json'

# 23상태 × 고민 1개 (상태에 맞는·겹침 없는 고민)
STATE_WORRY = {
    ('love', '지금은 혼자예요'): '모솔인데 연애 시작할 수 있을까요',
    ('love', '썸이 있어요'): '어장관리 당하고 있는 것 같아요',
    ('love', '연애 중이에요'): '연인에게 카톡 읽씹 당했어요',
    ('love', '결혼을 앞두고 있어요'): '혼수 때문에 다퉈요',
    ('love', '헤어진 사람이 생각나요'): '잠수이별 당했어요',
    ('love', '기혼이에요'): '별거 중인데 어떻게 해야 할까요',
    ('work', '취업을 준비하고 있어요'): '유학 가볼까요',
    ('work', '이직을 생각하고 있어요'): '야근이 너무 많아요',
    ('work', '시험을 준비하고 있어요'): '시험 준비를 계속해야 할까요',   # 시험 겹침 → fill[0] 건너뜀
    ('work', '내 일을 시작하고 싶어요'): '친구랑 동업 시작하려는데 괜찮을까요',
    ('work', '쉬면서 방향을 찾고 있어요'): '권고사직 당했어요',
    ('baby', '자연스럽게 기다리고 있어요'): '임신 준비 중인데 뭐부터 해야 할까요',
    ('baby', '시험관이나 인공수정을 준비해요'): '재도전 하기 전에 준비할 게 있을까요',
    ('baby', '지금 임신 중이에요'): '입덧이 너무 심해요',
    ('baby', '언젠가 아이를 갖고 싶어요'): '나이 걱정 때문에 임신이 어려울까 봐 불안해요',
    ('wealth', '직장에서 월급 받아요'): '빚이 너무 많아서 잠이 안 와요',
    ('wealth', '사업·가게를 해요'): '친구랑 동업하는데 돈 문제로 틀어졌어요',
    ('wealth', '프리랜서·부업 중이에요'): '스마트스토어 시작해도 될까요',
    ('wealth', '학생·취업 준비 중이에요'): '빚이 너무 많아서 잠이 안 와요',
    ('relation', '가족 사이가 고민이에요'): '시댁이랑 충돌이 심해요',
    ('relation', '직장·동료 사이가 고민이에요'): '뒤에서 뒷담화하는 게 들렸어요',
    ('relation', '친구 사이가 고민이에요'): '친한 줄 알았는데 배신당했어요',
    ('relation', '모임·이웃 사이가 고민이에요'): '층간소음 때문에 미치겠어요',
}
assert len(STATE_WORRY) == 23
res = []
fails = []

def check(name, cond, detail=''):
    res.append({'name': name, 'ok': bool(cond), 'detail': detail})
    if not cond:
        fails.append((name, detail))

# 1) 23상태 × 고민 1개 → 3문항, 채움 2개는 그 상태 FILL 목록에서(겹침 순서대로)
for (t, st), w in STATE_WORRY.items():
    qs = latpeed._questions_for(t, 'topic_19800', [w], st)
    cand = fill[t][st]
    expect_fill = []
    for c in cand:
        if c == w: continue
        if any(latpeed._q_overlap(c, x) for x in [w]): continue
        expect_fill.append(c)
        if len(expect_fill) == 2: break
    exp = [w] + expect_fill
    check(f'23state {t}/{st}', qs == exp, f'got={qs} exp={exp}')
    check(f'23state-count {t}/{st}', len(qs) == 3 and len(set(qs)) == 3, str(qs))

# 2) 중복·겹침
w0 = fill['work']['이직을 생각하고 있어요'][0]   # 지금 회사를 옮겨도 될까요?
qs = latpeed._questions_for('work', 'topic_19800', [w0], '이직을 생각하고 있어요')
check('exact-dup-skip', qs[0] == w0 and w0 not in qs[1:] and qs[1] == fill['work']['이직을 생각하고 있어요'][1], str(qs))
qs = latpeed._questions_for('work', 'topic_19800', ['회사 옮길까요'], '이직을 생각하고 있어요')
check('meaning-overlap-skip (회사 옮길까요 ↔ 지금 회사를 옮겨도 될까요?)',
      '지금 회사를 옮겨도 될까요?' not in qs and qs == ['회사 옮길까요', fill['work']['이직을 생각하고 있어요'][1], fill['work']['이직을 생각하고 있어요'][2]], str(qs))
qs = latpeed._questions_for('relation', 'topic_19800', ['가족과 자꾸 부딪혀요'], '가족 사이가 고민이에요')
check('char-overlap-skip (가족과 자꾸 부딪혀요=fill[0])', '가족과 자꾸 부딪혀요' not in qs[1:] and len(qs) == 3, str(qs))
qs = latpeed._questions_for('love', 'topic_19800', ['남자친구랑 자주 싸워요'], '연애 중이에요')
check('theme-overlap-skip (싸워요 ↔ 자주 다투는데 어떻게 풀까요?)', '자주 다투는데 어떻게 풀까요?' not in qs and len(qs) == 3, str(qs))
qs = latpeed._questions_for('relation', 'topic_19800', ['시댁이랑 충돌이 심해요'], '가족 사이가 고민이에요')
check('theme-overlap-skip (충돌 ↔ 가족과 자꾸 부딪혀요)', '가족과 자꾸 부딪혀요' not in qs and qs[1:] == ['도와줄 사람은 언제 나타날까요', '가족에게 서운한 마음은 어떻게 말할까요?'], str(qs))
qs = latpeed._questions_for('love', 'topic_19800', ['같은 고민', '같은 고민'], '연애 중이에요')
check('dup-worry-dedup', qs[0] == '같은 고민' and qs.count('같은 고민') == 1 and len(qs) == 3, str(qs))
qs = latpeed._questions_for('love', 'topic_19800', [], '연애 중이에요')
check('no-worry-3fill', qs == fill['love']['연애 중이에요'][:3], str(qs))

# 3) 미지/없는 상태 → SUGGESTED 기본값으로 안전하게
qs = latpeed._questions_for('love', 'topic_19800', ['남자친구랑 자주 싸워요'], '이런 상태는 없어요')
check('unknown-status-fallback', len(qs) == 3 and qs[1] in latpeed.SUGGESTED['love'] and qs[2] in latpeed.SUGGESTED['love'], str(qs))
qs = latpeed._questions_for('love', 'topic_19800', ['남자친구랑 자주 싸워요'], None)
check('none-status-fallback', len(qs) == 3 and qs[1] in latpeed.SUGGESTED['love'], str(qs))
qs = latpeed._questions_for('love', 'topic_19800', ['남자친구랑 자주 싸워요'], '')
check('empty-status-fallback', len(qs) == 3 and qs[1] in latpeed.SUGGESTED['love'], str(qs))
qs = latpeed._questions_for('love', 'topic_19800', ['제 인연은 언제쯤 나타나나요?'], None)
check('fallback-overlap-skip', qs[0] == '제 인연은 언제쯤 나타나나요?' and '제 인연은 언제쯤 나타나나요?' not in qs[1:], str(qs))
qs = latpeed._questions_for('unknown_topic', 'topic_19800', ['x'], None)
check('unknown-topic-empty', qs == ['x'], str(qs))
qs = latpeed._questions_for('love', 'weird_product', ['x'], '연애 중이에요')
check('unknown-product-empty', qs == [], str(qs))
# 사이트 라벨(별칭)이 그대로 와도 상태를 알아본다
qs = latpeed._questions_for('love', 'topic_19800', ['남자친구랑 자주 싸워요'], '솔로·썸')
check('alias-status (솔로·썸→지금은 혼자예요)', len(qs) == 3 and qs[1] in fill['love']['지금은 혼자예요'] or qs[1] in fill['love']['썸이 있어요'], str(qs))

# 4) 유산 책(LOSS) — 기존 두 문장 그대로 (19,800=고민1+2, 9,900=고민1)
qs = latpeed._questions_for('baby', 'topic_19800', ['유산한 뒤 다시 해도 될까요'], '자연스럽게 기다리고 있어요')
check('loss-19800', qs == ['유산한 뒤 다시 해도 될까요', '마음 편히 지내려면 어떻게 하면 좋을까요?', '두 사람이 함께할 일은 무엇일까요?'], str(qs))
qs = latpeed._questions_for('baby', 'topic_9900', ['유산한 뒤 다시 해도 될까요'], '자연스럽게 기다리고 있어요')
check('loss-9900', qs == ['유산한 뒤 다시 해도 될까요'], str(qs))
qs = latpeed._questions_for('baby', 'topic_19800', ['아쉬운 소식 뒤로 마음이 안 놓여요'], '지금 임신 중이에요')
check('loss-regex2', qs[1:] == latpeed._LOSS_FILL, str(qs))

# 5) 9,900원 → 1문항 (상태별 fill[0], 고민 있으면 고민만)
for (t, st), w in list(STATE_WORRY.items()):
    qs = latpeed._questions_for(t, 'topic_9900', [w], st)
    check(f'9900-one {t}/{st}', len(qs) == 1 and qs[0] == w, str(qs))
    qs0 = latpeed._questions_for(t, 'topic_9900', [], st)
    exp0 = fill[t][st][0]
    check(f'9900-fill {t}/{st}', qs0 == [exp0], f'got={qs0} exp={exp0}')

ok = sum(1 for r in res if r['ok'])
print(f'TESTS {ok}/{len(res)} PASS · FAIL {len(fails)}')
for f in fails:
    print('  FAIL', f[0], f[1])
(W / 'out' / 'unit_latpeed_v21.json').write_text(json.dumps({'ok': ok, 'total': len(res), 'fails': fails, 'results': res}, ensure_ascii=False, indent=1), encoding='utf-8')
sys.exit(0 if not fails else 1)
