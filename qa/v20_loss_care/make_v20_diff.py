# -*- coding: utf-8 -*-
"""qa/v20_loss_care/v20.diff — v19 → v20 변경을 사람이 읽는 크기로 정리(긴 줄은 잘라 표시)."""
import pathlib, difflib, hashlib, re
W = pathlib.Path('/workspace/work/paljagyeol/v20-loss-care-2026-12-27')
V19 = pathlib.Path('/workspace/work/paljagyeol/v19-fix-2026-12-27/build/topic_maker_v2.v19.html')
V20 = W / 'build' / 'topic_maker_v2.v20.html'

def md5(p): return hashlib.md5(p.read_bytes()).hexdigest()
def cut(s, n=260):
    s = s.rstrip('\n')
    return s if len(s) <= n else s[:n] + f' … [+{len(s)-n:,}자]'

h19 = V19.read_text(encoding='utf-8'); h20 = V20.read_text(encoding='utf-8')
def split_block(h):
    a = h.find('/* ===== deep_v25/answer.js'); b = h.find('/* ===== deep_v25/page.js ===== */')
    return h[:a], h[a:b], h[b:]
p19, blk19, q19 = split_block(h19); p20, blk20, q20 = split_block(h20)

out = []
A = out.append
A('=== v20.diff — topic_maker_v2.v19.html (' + md5(V19) + ') → topic_maker_v2.v20.html (' + md5(V20) + ') · ' + f'{len(h20.encode()):,}B ===')
A('')
A('[1] answer.js 블록: 클로드 v19 dec1de9d → v20 5fc6d928 (271,088B) — 블록 통째 교체')
a19 = blk19.split('\n', 1)[1] if '\n' in blk19 else blk19
# answer block markdown: use full diff between the two blocks, cut long lines
d = list(difflib.unified_diff(blk19.splitlines(), blk20.splitlines(), fromfile='answer.js block v19 (dec1de9d)', tofile='answer.js block v20 (5fc6d928)', n=0))
for ln in d:
    if ln.startswith(('---', '+++', '@@')):
        A(ln)
    else:
        A(cut(ln, 320))
A('')
A('[2] WQ.OUT help 정규식 3곳(본문 평문 2 + work5-layer __code 이스케이프 1): 33997f1a(1,188자) → 467f32c0(1,205자)')
A('    (아래 [3] 헝크의 첫 두 @@ 와 맨 끝 @@ 가 그 3곳 — 긴 정규식 줄은 잘라 표시)')
A('')
A('[3] 나머지 본문 hunk (LOSS 4곳 + LOSSV + crisis 2곳) — v19→v20 line number')
d2 = list(difflib.unified_diff(p19.splitlines(), p20.splitlines(), fromfile='v19', tofile='v20', n=2))
for ln in d2:
    if ln.startswith(('---', '+++', '@@')):
        A(ln)
    else:
        A(cut(ln, 260))
A('')
A('[4] answer.js 자체 diff 요지 (dec1de9d → 5fc6d928) — 10줄')
an19 = pathlib.Path('/workspace/work/paljagyeol/v19-fix-2026-12-27/inputs/answer.js').read_text(encoding='utf-8').splitlines()
an20 = (W / 'inputs/answer.js').read_text(encoding='utf-8').splitlines()
for ln in difflib.unified_diff(an19, an20, 'dec1de9d', '5fc6d928', n=0):
    A(cut(ln, 320))
A('')
W.joinpath('qa/v20_loss_care').mkdir(parents=True, exist_ok=True)
(W / 'qa' / 'v20_loss_care' / 'v20.diff').write_text('\n'.join(out) + '\n', encoding='utf-8')
print('wrote v20.diff', len('\n'.join(out)), 'chars', len(out), 'lines')
