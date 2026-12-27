# -*- coding: utf-8 -*-
"""v6 패치 산출 — v5(base/v5/checkout) → v6(out/checkout) 바뀐 파일 · DIFF_vs_v5.patch · patch_manifest_v6.json.

라이브 무변경(사본 전용). 바뀐 파일만 patch/checkout/ 에 사본으로 두고 unified diff 를 만든다.
"""
import difflib
import hashlib
import json
import pathlib
import shutil

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v6-2026-12-27')
OUT = W / 'out' / 'checkout'
BASE = W / 'base' / 'v5' / 'checkout'
PATCH = W / 'patch'
QA = W / 'qa'
(PATCH / 'checkout').mkdir(parents=True, exist_ok=True)
(QA).mkdir(parents=True, exist_ok=True)


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


changed, removed, unchanged = {}, [], []
for p in sorted(OUT.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:
        continue
    rel = str(p.relative_to(OUT))
    q = BASE / rel
    if not q.exists():
        changed[rel] = {'v5': None, 'v6': {'md5': md5(p), 'bytes': p.stat().st_size}, 'state': 'added'}
    elif q.read_bytes() != p.read_bytes():
        changed[rel] = {'v5': {'md5': md5(q), 'bytes': q.stat().st_size},
                        'v6': {'md5': md5(p), 'bytes': p.stat().st_size}, 'state': 'modified'}
    else:
        unchanged.append(rel)
for q in sorted(BASE.rglob('*')):
    if q.is_file() and '__pycache__' not in q.parts and not (OUT / q.relative_to(BASE)).exists():
        removed.append(str(q.relative_to(BASE)))

# 패치 사본(바뀐 파일 그대로) — 이전 실행에서 남은 사본은 지운다
if (PATCH / 'checkout').exists():
    shutil.rmtree(PATCH / 'checkout')
(PATCH / 'checkout').mkdir(parents=True, exist_ok=True)
for rel in changed:
    dst = PATCH / 'checkout' / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT / rel, dst)

# unified diff (JSON 은 한 줄씩 diff 가 길어질 수 있지만 그대로 둔다)
diff_lines = []
for rel in sorted(changed):
    a = (BASE / rel).read_text(encoding='utf-8').splitlines(keepends=True) if (BASE / rel).exists() else []
    b = (OUT / rel).read_text(encoding='utf-8').splitlines(keepends=True)
    diff_lines.extend(difflib.unified_diff(a, b, fromfile='a/checkout/' + rel, tofile='b/checkout/' + rel))
diff_path = PATCH / 'DIFF_vs_v5.patch'
diff_path.write_text(''.join(diff_lines), encoding='utf-8')

manifest = {
    'base': 'overseas-server-v5-2026-12-27/out/checkout',
    'out': 'overseas-server-v6-2026-12-27/out/checkout',
    'changed': changed, 'removed': removed, 'unchanged_count': len(unchanged),
    'diff_lines': len(diff_lines),
    'diff_md5': md5(diff_path),
}
(QA / 'patch_manifest_v6.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')

inp_dir = W / 'inputs'
inputs_meta = {
    'note': 'v6 새 첨부 2파일 — 클로드 Discord 1586648328089632869(2026-12-27 16:33 KST) · 라이브 무변경(사본 전용)',
    'source_message_id': '1586648328089632869',
    'attachments': {
        'mail_refund_ja_en.json': '1586648327431389334',
        'report_hold_ja_en.json': '1586648327762481325',
    },
    'mail_refund_ja_en.json': {
        'bytes': (inp_dir / 'mail_refund_ja_en.json').stat().st_size,
        'md5': md5(inp_dir / 'mail_refund_ja_en.json'),
        'sha256': hashlib.sha256((inp_dir / 'mail_refund_ja_en.json').read_bytes()).hexdigest(),
        'keys_per_lang': 59,
    },
    'report_hold_ja_en.json': {
        'bytes': (inp_dir / 'report_hold_ja_en.json').stat().st_size,
        'md5': md5(inp_dir / 'report_hold_ja_en.json'),
        'sha256': hashlib.sha256((inp_dir / 'report_hold_ja_en.json').read_bytes()).hexdigest(),
        'keys_per_lang': 76,
    },
}
(QA / 'inputs_meta.json').write_text(json.dumps(inputs_meta, ensure_ascii=False, indent=1), encoding='utf-8')

print(json.dumps({'changed': list(changed), 'removed': removed, 'unchanged': len(unchanged),
                  'diff_lines': len(diff_lines), 'diff_md5': manifest['diff_md5']}, ensure_ascii=False, indent=1))
