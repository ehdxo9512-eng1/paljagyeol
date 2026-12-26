# -*- coding: utf-8 -*-
"""v18 final 사본 2개 생성 (라이브 무변경)
 A. build/index.html            = 라이브 index 718e6de5 + WQ.OUT help 정규식만 crisis_regex.txt(30532d33) 로 교체 (그 외 0바이트)
 B. build/topic_maker_v2.v18.html = 라이브 topic_maker f9339de9
      + answer.js bdb09cfd 블록 교체
      + pja-ans 패치 2건 (harm/help 통과 · lead 제목 우선)  ← fb250411 때와 동일
      + WQ.OUT help 정규식 3곳(평문 2 + work5-layer 이스케이프 1) → crisis_regex.txt 30532d33
"""
import hashlib, json, pathlib

W = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
IN = W / 'inputs'
BUILD = W / 'build'
OUT = W / 'out'

EXPECT_INDEX = '718e6de5142d3e6b9e80c68b3fc3e07b'
EXPECT_TM = 'f9339de9e709ef672f918da33443e1b7'
EXPECT_ANS = 'bdb09cfdd56fda092cfd14ead740477f'
EXPECT_CR = '30532d33f07a59fa39075635bd929acd'
md5b = lambda b: hashlib.md5(b).hexdigest()

cr_raw = (IN / 'crisis_regex.txt').read_bytes()
assert md5b(cr_raw) == EXPECT_CR, md5b(cr_raw)
crisis = cr_raw.decode('utf-8').strip()
assert '\n' not in crisis and crisis.startswith('/') and crisis.endswith('/')
crisis_esc = crisis.replace('\\', '\\\\')

log = {}

# ------------------------------------------------------------------ A. index
s = (IN / 'live' / 'live_index.html').read_text(encoding='utf-8')
assert md5b(s.encode('utf-8')) == EXPECT_INDEX, md5b(s.encode('utf-8'))

a = s.find("['help',/")
assert a > 0 and s.count("['help',/") == 1
old_start = a + len("['help',")
old_end = s.find(",'지금 많이 힘드시군요", old_start)
old_re = s[old_start:old_end]
assert old_re.startswith('/죽고') and old_re.endswith('/'), old_re[:80]
new_s = s[:old_start] + crisis + s[old_end:]
assert s[:old_start] == new_s[:old_start]
assert s[old_end:] == new_s[old_start + len(crisis):]
lines_old = s.split('\n'); lines_new = new_s.split('\n')
assert len(lines_old) == len(lines_new)
changed = [i for i, (x, y) in enumerate(zip(lines_old, lines_new)) if x != y]
assert len(changed) == 1, changed
out_index = new_s.encode('utf-8')
(BUILD / 'index.html').write_bytes(out_index)
log['index'] = {'src_md5': EXPECT_INDEX, 'dst_md5': md5b(out_index), 'size': len(out_index),
                'old_re_len': len(old_re), 'new_re_len': len(crisis),
                'changed_line_no': changed[0] + 1,
                'old_line': lines_old[changed[0]].strip()[:600],
                'new_line': lines_new[changed[0]].strip()[:600]}
(OUT / 'index_helper.out').write_text(crisis, encoding='utf-8')

# ------------------------------------------------------- B. topic_maker_v2
h = (IN / 'live' / 'live_topic_maker_v2.html').read_text(encoding='utf-8')
assert md5b(h.encode('utf-8')) == EXPECT_TM, md5b(h.encode('utf-8'))
ans = (IN / 'answer.js').read_text(encoding='utf-8')
assert md5b(ans.encode('utf-8')) == EXPECT_ANS
assert '</script' not in ans.lower()
assert 'window.CAREH' not in h

# 1) answer.js 블록 교체
a0 = h.find('/* ===== deep_v25/answer.js')
a1 = h.find('/* ===== deep_v25/page.js ===== */')
assert 0 < a0 < a1, (a0, a1)
old_block = h[a0:a1]
assert 'var BABYQ=' in old_block and 'var ANSWER=' in old_block and old_block.rstrip().endswith('module.exports=ANSWER;')
new_block = ('/* ===== deep_v25/answer.js (클로드 2026-12-26 23:35 KST v18 · md5 ' + EXPECT_ANS + ') ===== */\n'
             + ans.rstrip('\n') + '\n\n')
h2 = h[:a0] + new_block + h[a1:]
log['answer_block'] = {'old_len': len(old_block), 'new_len': len(new_block), 'prefix_same': h[:a0] == h2[:a0]}
h = h2

# 2) A. pja-ans harm·help 통과 (3곳)
reps_a = [
    ("if(STOP[r.out])return null;",
     "if(STOP[r.out]&&r.out!=='harm'&&r.out!=='help')return null; /* 2026-12-26 23:06 피클: WQ.OUT harm(괴롭힘·왕따·스토킹·때려요·가스라이팅)·help(위기)는 옛 분류기가 막지 않고 클로드 answer.js(CARE·위기 109)로 통과 */"),
    ("if(r.type!=='out'||STOP[r.out])return r;",
     "if(r.type!=='out'||(STOP[r.out]&&r.out!=='harm'&&r.out!=='help'))return r; /* 피클: harm·help 통과 → read0 비-out 으로 변환 */"),
    ("if(STOP[r.out])w.push('상담이 먼저인 고민('+r.out+')');",
     "if(STOP[r.out]&&r.out!=='harm'&&r.out!=='help')w.push('상담이 먼저인 고민('+r.out+')'); /* 피클: harm·help 는 클로드 답으로 통과 */"),
]
log['harm_pass'] = {}
for old, new in reps_a:
    n = h.count(old)
    assert n == 3, (old[:40], n)
    h = h.replace(old, new)
    log['harm_pass'][old[:44]] = n

# 3) B. lead 제목 우선 (replaceAnswers, 2곳)
old_o = "var o={n:qtag, ask:ask, head:head, dom:ANSWER.area(ask, topic), when:when, steps:steps, go:go, no:no, baby: topic==='baby'?1:0, topic:topic};"
new_o = "var o={n:qtag, ask:ask, head:'', dom:ANSWER.area(ask, topic), when:when, steps:steps, go:go, no:no, baby: topic==='baby'?1:0, topic:topic};   /* 2026-12-26 22:20 피클: 제목은 클로드 lead 우선 — 옛 분류기 제목(head)은 answer.js 가 lead 를 못 낼 때만 */"
assert h.count(old_o) == 1, h.count(old_o)
h = h.replace(old_o, new_o)
old_pg = "      if(!pg) continue;   /* 위기 질문(crisis) → 옛 쪽 그대로 둔다 */"
new_pg = ("      if(!pg) continue;   /* 위기 질문(crisis) → 옛 쪽 그대로 둔다 */\n"
          "      if(!String(pg.lead||'').trim()){ pg.lead=head; }   /* 피클: 클로드 lead 우선, 비었을 때만 옛 제목 */")
assert h.count(old_pg) == 1, h.count(old_pg)
h = h.replace(old_pg, new_pg)
log['lead_priority'] = {'head_pass_removed': 1, 'fallback_added': 1}

# 4) WQ.OUT help → crisis_regex (평문 2 + 이스케이프 1 = 3곳)
old_plain = '/죽고\\s*싶|자살|자해|살기\\s*싫|사라지고\\s*싶|목숨|생을\\s*마감/'
old_esc = old_plain.replace('\\', '\\\\')
assert h.count(old_plain) == 2, h.count(old_plain)
assert h.count(old_esc) == 1, h.count(old_esc)
h = h.replace(old_plain, crisis)
h = h.replace(old_esc, crisis_esc)
log['wq_help'] = {'plain': 2, 'escaped': 1, 'new_len': len(crisis)}

out_tm = h.encode('utf-8')
(BUILD / 'topic_maker_v2.v18.html').write_bytes(out_tm)
log['topic_maker'] = {'src_md5': EXPECT_TM, 'dst_md5': md5b(out_tm), 'size': len(out_tm),
                      'answer_md5': EXPECT_ANS, 'crisis_md5': EXPECT_CR}

(OUT / 'build.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(log, ensure_ascii=False, indent=1))
