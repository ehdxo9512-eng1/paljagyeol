# -*- coding: utf-8 -*-
"""v4 패치 산출 — v3(base/v3/checkout) → v4(out/checkout) 바뀐 파일 · DIFF_vs_v3.patch · patch_manifest_v4.json."""
import difflib
import hashlib
import json
import pathlib
import shutil

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v4-2026-12-27')
OUT = W / 'out' / 'checkout'
BASE = W / 'base' / 'v3' / 'checkout'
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
        changed[rel] = {'v3': None, 'v4': {'md5': md5(p), 'bytes': p.stat().st_size}, 'state': 'added'}
    elif q.read_bytes() != p.read_bytes():
        changed[rel] = {'v3': {'md5': md5(q), 'bytes': q.stat().st_size},
                        'v4': {'md5': md5(p), 'bytes': p.stat().st_size}, 'state': 'modified'}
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
(PATCH / 'DIFF_vs_v3.patch').write_text(''.join(diff_lines), encoding='utf-8')

manifest = {
    'base': 'overseas-server-v3-2026-12-27/out/checkout',
    'out': 'overseas-server-v4-2026-12-27/out/checkout',
    'changed': changed, 'removed': removed, 'unchanged_count': len(unchanged),
    'diff_lines': len(diff_lines),
    'diff_md5': md5(PATCH / 'DIFF_vs_v3.patch'),
}
(QA / 'patch_manifest_v4.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')

inp = W / 'inputs' / 'report_hold_ja_en.json'
inputs_meta = {
    'discord_message_id': '1586629146623352943',
    'discord_channel_id': '1583846102665404506',
    'discord_author': '클로드 (1583938120553074852)',
    'discord_timestamp': '2026-12-27T06:17:46.699000+00:00',
    'attachment_id': '1586629146346389524',
    'filename': 'report_hold_ja_en.json', 'bytes': inp.stat().st_size,
    'md5': md5(inp), 'sha256': hashlib.sha256(inp.read_bytes()).hexdigest(),
    'mail_refund_ja_en_md5': md5(W / 'inputs' / 'mail_refund_ja_en.json'),
}
(QA / 'inputs_meta.json').write_text(json.dumps(inputs_meta, ensure_ascii=False, indent=1), encoding='utf-8')

print(json.dumps({'changed': list(changed), 'removed': removed, 'unchanged': len(unchanged),
                  'diff_lines': len(diff_lines), 'diff_md5': manifest['diff_md5']}, ensure_ascii=False, indent=1))
