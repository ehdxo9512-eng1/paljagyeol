# -*- coding: utf-8 -*-
"""v5 패치 산출 — v4(base/v4/checkout) → v5(out/checkout) 바뀐 파일 · DIFF_vs_v4.patch · patch_manifest_v5.json."""
import difflib
import hashlib
import json
import pathlib
import shutil

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v5-2026-12-27')
OUT = W / 'out' / 'checkout'
BASE = W / 'base' / 'v4' / 'checkout'
PATCH = W / 'patch'
QA = W / 'qa'
(PATCH / 'checkout').mkdir(parents=True, exist_ok=True)


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


changed, removed, unchanged = {}, [], []
for p in sorted(OUT.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:
        continue
    rel = str(p.relative_to(OUT))
    q = BASE / rel
    if not q.exists():
        changed[rel] = {'v4': None, 'v5': {'md5': md5(p), 'bytes': p.stat().st_size}, 'state': 'added'}
    elif q.read_bytes() != p.read_bytes():
        changed[rel] = {'v4': {'md5': md5(q), 'bytes': q.stat().st_size},
                        'v5': {'md5': md5(p), 'bytes': p.stat().st_size}, 'state': 'modified'}
    else:
        unchanged.append(rel)
for q in sorted(BASE.rglob('*')):
    if q.is_file() and '__pycache__' not in q.parts and not (OUT / q.relative_to(BASE)).exists():
        removed.append(str(q.relative_to(BASE)))

# 패치 사본(바뀐 파일 그대로)
for rel in changed:
    dst = PATCH / 'checkout' / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT / rel, dst)

# unified diff
diff_lines = []
for rel in sorted(changed):
    a = (BASE / rel).read_text(encoding='utf-8').splitlines(keepends=True) if (BASE / rel).exists() else []
    b = (OUT / rel).read_text(encoding='utf-8').splitlines(keepends=True)
    diff_lines.extend(difflib.unified_diff(a, b, fromfile='a/checkout/' + rel, tofile='b/checkout/' + rel))
(PATCH / 'DIFF_vs_v4.patch').write_text(''.join(diff_lines), encoding='utf-8')

manifest = {
    'base': 'overseas-server-v4-2026-12-27/out/checkout',
    'out': 'overseas-server-v5-2026-12-27/out/checkout',
    'changed': changed, 'removed': removed, 'unchanged_count': len(unchanged),
    'diff_lines': len(diff_lines),
    'diff_md5': md5(PATCH / 'DIFF_vs_v4.patch'),
}
(QA / 'patch_manifest_v5.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')

inp = W / 'inputs' / 'report_hold_ja_en.json'
inputs_meta = {
    'note': 'v5 는 새 첨부 없음 — v4 inputs 그대로. 요청 출처: 클로드 Discord 1586639975938531390(수정 4건) · 뮤즈 1586637972437078090(주문번호 줄바꿈 질문)',
    'report_hold_ja_en.json': {'bytes': inp.stat().st_size, 'md5': md5(inp),
                               'sha256': hashlib.sha256(inp.read_bytes()).hexdigest()},
    'mail_refund_ja_en.json': {'bytes': (W / 'inputs' / 'mail_refund_ja_en.json').stat().st_size,
                              'md5': md5(W / 'inputs' / 'mail_refund_ja_en.json')},
}
(QA / 'inputs_meta.json').write_text(json.dumps(inputs_meta, ensure_ascii=False, indent=1), encoding='utf-8')

print(json.dumps({'changed': list(changed), 'removed': removed, 'unchanged': len(unchanged),
                  'diff_lines': len(diff_lines), 'diff_md5': manifest['diff_md5']}, ensure_ascii=False, indent=1))
