# -*- coding: utf-8 -*-
"""v19 fix 사본 생성 (라이브 무변경)
 base = v18-final build/topic_maker_v2.v18.html (b5fcad3b)  [= 라이브 f9339de9 + pja-ans 2건 + answer bdb09cfd + crisis 30532d33]
 1) answer.js 블록 → 클로드 dec1de9d (270,388B)
 2) WQ.OUT help 정규식 3곳(평문 2 + work5-layer 이스케이프 1) → crisis_regex 33997f1a (1188자)
 3) 11428줄 부근 옛 카드 여백 검사 tg<5||bg<5 → tg<3||bg<3 (넘침·겹침 검사 그대로)
"""
import hashlib, json, pathlib, difflib

W = pathlib.Path('/workspace/work/paljagyeol/v19-fix-2026-12-27')
V18 = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
BASE = V18 / 'build' / 'topic_maker_v2.v18.html'
IN = W / 'inputs'
BUILD = W / 'build'
OUT = W / 'out'

md5b = lambda b: hashlib.md5(b).hexdigest()
EXPECT_BASE = 'b5fcad3b785ac40c61926ed2c664e0a2'
EXPECT_ANS = 'dec1de9d462a08501b425a237cbe333c'
EXPECT_CR = '33997f1ab07e44b016f40058699180fd'
EXPECT_OLD_CR = '30532d33f07a59fa39075635bd929acd'

ans_raw = (IN / 'answer.js').read_bytes()
assert md5b(ans_raw) == EXPECT_ANS, md5b(ans_raw)
ans = ans_raw.decode('utf-8')
assert '</script' not in ans.lower()

cr_raw = (IN / 'crisis_regex.txt').read_bytes()
assert md5b(cr_raw) == EXPECT_CR, md5b(cr_raw)
crisis = cr_raw.decode('utf-8').strip()
assert '\n' not in crisis and crisis.startswith('/') and crisis.endswith('/')
crisis_esc = crisis.replace('\\', '\\\\')

old_cr_raw = (V18 / 'inputs' / 'crisis_regex.txt').read_bytes()
assert md5b(old_cr_raw) == EXPECT_OLD_CR
old_crisis = old_cr_raw.decode('utf-8').strip()
old_esc = old_crisis.replace('\\', '\\\\')

h0 = BASE.read_text(encoding='utf-8')
assert md5b(h0.encode('utf-8')) == EXPECT_BASE, md5b(h0.encode('utf-8'))
h = h0
log = {}

# 1) answer.js 블록 교체
a0 = h.find('/* ===== deep_v25/answer.js')
a1 = h.find('/* ===== deep_v25/page.js ===== */')
assert 0 < a0 < a1, (a0, a1)
old_block = h[a0:a1]
assert 'var BABYQ=' in old_block and 'var ANSWER=' in old_block
new_block = ('/* ===== deep_v25/answer.js (클로드 2026-12-27 01:15 KST v19 · md5 ' + EXPECT_ANS + ') ===== */\n'
             + ans.rstrip('\n') + '\n\n')
h = h[:a0] + new_block + h[a1:]
log['answer_block'] = {'old_len': len(old_block), 'new_len': len(new_block), 'a0': a0, 'a1': a1}

# 2) crisis 정규식 3곳 (평문 2 + 이스케이프 1)
n_plain = h.count(old_crisis)
n_esc = h.count(old_esc)
assert n_plain == 2, n_plain
assert n_esc == 1, n_esc
h = h.replace(old_crisis, crisis)
h = h.replace(old_esc, crisis_esc)
log['crisis_3'] = {'plain': n_plain, 'escaped': n_esc, 'new_re_len': len(crisis)}

# 3) 옛 카드 여백 검사 tg<5||bg<5 → tg<3||bg<3 (11428줄 — 평문 cardgenGuard 한 곳만; 14942줄 __code 이스케이프 사본은 그대로)
old_line = "    if(tg<5||bg<5) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 5px`); else if(tg<11||bg<11) warns.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 11px`); });"
new_line = "    if(tg<3||bg<3) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 3px`); else if(tg<11||bg<11) warns.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 11px`); });"
assert h.count(old_line) == 2, h.count(old_line)   # 11428 평문 + 14942 __code 이스케이프 사본
_i = h.find(old_line)
_ls = h.rfind('\n', 0, _i) + 1; _le = h.find('\n', _i)
_src_line = h[_ls:_le]
assert _src_line.strip() == old_line.strip() and len(_src_line) < 600, len(_src_line)
assert 'var __code=' not in _src_line
v18_line_no = h0.count('\n', 0, h0.find(old_line)) + 1
h = h[:_ls] + new_line + h[_le:]
assert h.count(old_line) == 1   # __code 사본만 남음 (미변경)
log['cardgen_3px'] = {'v18_line_no': v18_line_no, 'old': old_line.strip(), 'new': new_line.strip()}

out_tm = h.encode('utf-8')
(BUILD / 'topic_maker_v2.v19.html').write_bytes(out_tm)
log['topic_maker'] = {'base_md5': EXPECT_BASE, 'dst_md5': md5b(out_tm), 'size': len(out_tm),
                      'answer_md5': EXPECT_ANS, 'crisis_md5': EXPECT_CR}

# 확인: 새 카드 가드 줄 번호
lines = h.split('\n')
for i, l in enumerate(lines, 1):
    if 'tg<3||bg<3' in l and '번 카드' in l:
        log['cardgen_3px']['line_no'] = i
        break
assert log['cardgen_3px'].get('line_no')

# cardgen_3px.diff (해당 줄만)
d = ['--- v18 build/topic_maker_v2.v18.html (b5fcad3b) line %d' % log['cardgen_3px']['line_no'],
     '+++ v19 build/topic_maker_v2.v19.html (%s) line %d' % (md5b(out_tm), log['cardgen_3px']['line_no']),
     '@@ -%d,1 +%d,1 @@' % (log['cardgen_3px']['line_no'], log['cardgen_3px']['line_no']),
     '-' + old_line, '+' + new_line, '']
(OUT / 'cardgen_3px.diff').write_text('\n'.join(d), encoding='utf-8')

# pdfgen_loss.diff — QA 사본(게이트 훅 포함) vs 라이브
live_pdf = (IN / 'live' / 'live_pdfgen.py').read_text(encoding='utf-8').splitlines(keepends=True)
cur_pdf = (W / 'cs' / 'checkout' / 'pdfgen.py').read_text(encoding='utf-8').splitlines(keepends=True)
dif = list(difflib.unified_diff(live_pdf, cur_pdf, fromfile='live pdfgen.py (f60982ff)',
                                tofile='QA cs/checkout/pdfgen.py (v19-fix)',
                                n=3))
(OUT / 'pdfgen_loss.diff').write_text(''.join(dif), encoding='utf-8')
log['pdfgen'] = {'live_md5': md5b((IN / 'live' / 'live_pdfgen.py').read_bytes()),
                 'dst_md5': md5b((W / 'cs' / 'checkout' / 'pdfgen.py').read_bytes()),
                 'diff_lines': len(dif)}

(OUT / 'build.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(log, ensure_ascii=False, indent=1))
