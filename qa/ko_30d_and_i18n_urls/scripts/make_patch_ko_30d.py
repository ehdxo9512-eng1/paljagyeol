# -*- coding: utf-8 -*-
"""순수 한국어 서버 라이브(base/live/checkout) → out/checkout 30일 분리 패치.

바꾸는 파일 10개(라이브 기준)만:
  app.py · db.py · delivery.py · library_api.py · maintenance.py
  templates/report.html · templates/report_expired.html · templates/screen.html
  templates/newyear_report.html · templates/newyear_screen.html
  (screen.html 은 264·409행 「결제일로부터」 → 「처음 받은 날부터」 2줄 — 2026-12-27 클로드 요청)
  (「참고용」 6곳 제거 — 2026-12-27 19:5x 클로드 요청 1586684045612294205:
   report.html 115 · screen.html 265·410 · newyear_report.html 90·108 「방향을 살피는 참고용 이야기」 → 「방향을 살피는 이야기」
   newyear_screen.html 9 「참고용 풀이예요」 → 「풀이예요」)
해외(JA/EN)·PayPal 코드·i18n 파일은 한 글자도 넣지 않는다.
산출물: out/checkout/ · patch/DIFF_vs_live.patch · patch/checkout/ · qa/patch_manifest.json
"""
import hashlib
import json
import pathlib
import shutil
import subprocess

W = pathlib.Path('/workspace/work/paljagyeol/ko-30d-split-2026-12-27')
BASE = W / 'base' / 'live' / 'checkout'
OUT = W / 'out' / 'checkout'
PATCH = W / 'patch'

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(BASE, OUT)


def edit(rel, pairs):
    p = OUT / rel
    s = p.read_text(encoding='utf-8')
    for old, new in pairs:
        n = s.count(old)
        assert n == 1, (rel, n, old[:80])
        s = s.replace(old, new)
    p.write_text(s, encoding='utf-8')


# ---------------------------------------------------------------- db.py
edit('db.py', [
    ('    email_sent_at TEXT,\n    email_provider_id TEXT,\n',
     '    email_sent_at TEXT,\n'
     '    first_delivered_at TEXT,                        -- 풀이가 준비되어 메일이 처음 나간 시각 = 30일 보관 기준(2026-12-27 ko_30d_split · 재발송·재열람 시 갱신 금지)\n'
     '    email_provider_id TEXT,\n'),
    ('        "email_sent_at": "TEXT",\n        "email_provider_id": "TEXT",\n',
     '        "email_sent_at": "TEXT",\n'
     '        "first_delivered_at": "TEXT",     # 2026-12-27 ko_30d_split — 30일 기준 = 처음 받은 때(메일 최초 발송)\n'
     '        "email_provider_id": "TEXT",\n'),
    ('def complete_email(token: str, attempt: int, provider: str = "", provider_id=None) -> bool:\n'
     '    with _LOCK:\n'
     '        c = _conn()\n'
     '        try:\n'
     '            now = now_iso()\n'
     '            cur = c.execute(\n'
     '                "UPDATE orders SET email_status=\'sent\', email_error=NULL, email_sent_at=?,"\n'
     '                " email_provider_id=?, updated_at=? WHERE order_token=? AND email_status=\'sending\'"\n'
     '                " AND email_attempts=?",\n'
     '                (now, (str(provider_id)[:200] if provider_id else None), now, token, attempt),\n'
     '            )\n',
     'def complete_email(token: str, attempt: int, provider: str = "", provider_id=None) -> bool:\n'
     '    """메일 발송 성공 기록. 2026-12-27 ko_30d_split — first_delivered_at 은 COALESCE 로 **최초 1회만** 기록한다.\n\n'
     '    재발송으로 complete_email 이 다시 불려도 이미 값이 있으면 그대로 둔다(30일 기준·만료일 불변).\n'
     '    """\n'
     '    with _LOCK:\n'
     '        c = _conn()\n'
     '        try:\n'
     '            now = now_iso()\n'
     '            cur = c.execute(\n'
     '                "UPDATE orders SET email_status=\'sent\', email_error=NULL, email_sent_at=?,"\n'
     '                " first_delivered_at=COALESCE(first_delivered_at, ?),"\n'
     '                " email_provider_id=?, updated_at=? WHERE order_token=? AND email_status=\'sending\'"\n'
     '                " AND email_attempts=?",\n'
     '                (now, now, (str(provider_id)[:200] if provider_id else None), now, token, attempt),\n'
     '            )\n'),
    ('# ---------------------------------------------------------------------------\n'
     '# 정리(만료 파기) · 24시간 SLA 대상 조회\n'
     '# ---------------------------------------------------------------------------\n'
     'def list_purgeable(cutoff_iso: str):\n'
     '    """보관 기간이 지났고 아직 파기하지 않은 주문(상태 무관 — 입력값이 남은 주문 모두)."""\n'
     '    c = _conn()\n'
     '    try:\n'
     '        rows = c.execute(\n'
     '            "SELECT * FROM orders WHERE purged_at IS NULL "\n'
     '            "AND COALESCE(paid_at, created_at) <= ? ORDER BY id", (cutoff_iso,),\n'
     '        ).fetchall()\n',
     '# ---------------------------------------------------------------------------\n'
     '# 30일 보관 기준 시각 — 2026-12-27 ko_30d_split\n'
     '#   처음 받은 때(메일 최초 발송 first_delivered_at) → 없으면 결제 시각(paid_at) → 주문 생성(created_at)\n'
     '#   app.py is_expired · delivery.py _expired · library_api.py _order_open_state 와\n'
     '#   아래 list_purgeable SQL 이 모두 같은 순서를 쓴다.\n'
     '# ---------------------------------------------------------------------------\n'
     'RETENTION_BASE_SQL = "COALESCE(first_delivered_at, paid_at, created_at)"\n\n\n'
     'def retention_base_iso(order: dict):\n'
     '    """30일 보관 기준 시각(ISO 문자열 또는 None) — first_delivered_at → paid_at → created_at."""\n'
     '    o = order or {}\n'
     '    return o.get("first_delivered_at") or o.get("paid_at") or o.get("created_at")\n\n\n'
     '# ---------------------------------------------------------------------------\n'
     '# 정리(만료 파기) · 24시간 SLA 대상 조회\n'
     '# ---------------------------------------------------------------------------\n'
     'def list_purgeable(cutoff_iso: str):\n'
     '    """보관 기간이 지났고 아직 파기하지 않은 주문(상태 무관 — 입력값이 남은 주문 모두).\n\n'
     '    2026-12-27 ko_30d_split — 30일 기준 = COALESCE(first_delivered_at, paid_at, created_at).\n'
     '    """\n'
     '    c = _conn()\n'
     '    try:\n'
     '        rows = c.execute(\n'
     '            "SELECT * FROM orders WHERE purged_at IS NULL "\n'
     '            f"AND {RETENTION_BASE_SQL} <= ? ORDER BY id", (cutoff_iso,),\n'
     '        ).fetchall()\n'),
])

# ---------------------------------------------------------------- app.py
edit('app.py', [
    ('def is_expired(o: dict, now: datetime = None) -> bool:\n'
     '    """보관 기간 만료 또는 파기됨 → 410 대상."""\n',
     'def is_expired(o: dict, now: datetime = None) -> bool:\n'
     '    """보관 기간 만료 또는 파기됨 → 410 대상.\n\n'
     '    2026-12-27 ko_30d_split — 30일 기준 = 처음 받은 때(first_delivered_at, 메일이 처음 나간 시각).\n'
     '    옛 주문·메일 없는 주문은 first_delivered_at 이 NULL → paid_at → created_at 로 폴백(db.retention_base_iso).\n'
     '    db.list_purgeable(파기 대상)도 같은 COALESCE(first_delivered_at, paid_at, created_at) 를 쓴다.\n'
     '    """\n'),
    ('    base = _dt(o.get("paid_at")) or _dt(o.get("created_at"))\n    if not base:\n        return False\n    now = now or datetime.now(timezone.utc)\n    return (now - base) >= timedelta(days=days)\n',
     '    base = _dt(db.retention_base_iso(o))\n    if not base:\n        return False\n    now = now or datetime.now(timezone.utc)\n    return (now - base) >= timedelta(days=days)\n'),
    ('        fields = {"created_at": shift(order["created_at"])}\n'
     '        if order.get("paid_at"):\n'
     '            fields["paid_at"] = shift(order["paid_at"])\n'
     '        db.update_order(token, **fields)\n',
     '        fields = {"created_at": shift(order["created_at"])}\n'
     '        if order.get("paid_at"):\n'
     '            fields["paid_at"] = shift(order["paid_at"])\n'
     '        if order.get("first_delivered_at"):   # 2026-12-27 ko_30d_split — 30일 기준 시각도 같이 돌린다\n'
     '            fields["first_delivered_at"] = shift(order["first_delivered_at"])\n'
     '        db.update_order(token, **fields)\n'),
])

# ---------------------------------------------------------------- delivery.py
edit('delivery.py', [
    ('def _expired(order: dict) -> bool:\n'
     '    days = config.report_retention_days()\n'
     '    if days <= 0:\n'
     '        return False\n'
     '    try:\n'
     '        base = datetime.fromisoformat(order.get("paid_at") or order.get("created_at"))\n',
     'def _expired(order: dict) -> bool:\n'
     '    """2026-12-27 ko_30d_split — app.is_expired 와 같은 30일 기준(db.retention_base_iso).\n\n'
     '    first_delivered_at(처음 받은 때) → paid_at → created_at.\n'
     '    """\n'
     '    days = config.report_retention_days()\n'
     '    if days <= 0:\n'
     '        return False\n'
     '    try:\n'
     '        base = datetime.fromisoformat(db.retention_base_iso(order))\n'),
])

# ---------------------------------------------------------------- library_api.py
edit('library_api.py', [
    ('def _order_open_state(order):\n'
     '    """(openable, reason, openPath, pdfPath) — 기존 is_expired 와 같은 기준(30일·파기)."""\n'
     '    if order is None:\n'
     '        return False, "expired", None, None\n'
     '    if order.get("purged_at"):\n'
     '        return False, "expired", None, None\n'
     '    days = config.report_retention_days()\n'
     '    base = _dt(order.get("paid_at")) or _dt(order.get("created_at"))\n',
     'def _order_open_state(order):\n'
     '    """(openable, reason, openPath, pdfPath) — 기존 is_expired 와 같은 기준(30일·파기).\n\n'
     '    2026-12-27 ko_30d_split — 기준 시각 = db.retention_base_iso(first_delivered_at → paid_at → created_at).\n'
     '    """\n'
     '    if order is None:\n'
     '        return False, "expired", None, None\n'
     '    if order.get("purged_at"):\n'
     '        return False, "expired", None, None\n'
     '    days = config.report_retention_days()\n'
     '    base = _dt(db.retention_base_iso(order))\n'),
])

# ---------------------------------------------------------------- maintenance.py
edit('maintenance.py', [
    ('- REPORT_RETENTION_DAYS(기본 30일)가 지난 주문은 링크 410 + 저장된 입력값·PDF 파일을 실제 삭제.\n',
     '- REPORT_RETENTION_DAYS(기본 30일)가 지난 주문은 링크 410 + 저장된 입력값·PDF 파일을 실제 삭제.\n'
     '  2026-12-27 ko_30d_split — 30일 기준은 **처음 받은 때(first_delivered_at · 메일 최초 발송)** → 없으면 paid_at → created_at.\n'
     '  파기 대상 조회(db.list_purgeable)가 app.is_expired 와 같은 COALESCE(first_delivered_at, paid_at, created_at) 를 쓴다.\n'),
    ('    cutoff = _iso(now - timedelta(days=days))\n    rows = db.list_purgeable(cutoff)\n',
     '    cutoff = _iso(now - timedelta(days=days))\n'
     '    # 2026-12-27 ko_30d_split — 파기 대상도 같은 30일 기준: db.list_purgeable 이\n'
     '    #   COALESCE(first_delivered_at, paid_at, created_at) <= cutoff 로 고른다(처음 받은 때 → 결제 → 생성).\n'
     '    rows = db.list_purgeable(cutoff)\n'),
])

# ---------------------------------------------------------------- templates
edit('templates/report.html', [
    ('{% if retention_days > 0 %}다시 열어 보는 링크는 결제일로부터 <b>{{ retention_days }}일</b> 동안만 열려요.',
     '{% if retention_days > 0 %}다시 열어 보는 링크는 처음 받은 날부터 <b>{{ retention_days }}일</b> 동안만 열려요.'),
])
edit('templates/report_expired.html', [
    ('  <p>이 주문의 다시 보기 링크는 결제일로부터 <b>{{ retention_days }}일</b> 동안만 열려요.<br>\n',
     '  <p>이 주문의 다시 보기 링크는 처음 받은 날부터 <b>{{ retention_days }}일</b> 동안만 열려요.<br>\n'),
])
# screen.html — 같은 문장이 264행(v18wrap 분기)·409행(일반 분기) 2곳. 그 2줄의 문구만 바꾼다.
_scr = OUT / 'templates' / 'screen.html'
_s = _scr.read_text(encoding='utf-8')
_old_scr = '다시 열어 보는 링크는 결제일로부터 {{ retention_days }}일 동안 열려요.'
_new_scr = '다시 열어 보는 링크는 처음 받은 날부터 {{ retention_days }}일 동안 열려요.'
assert _s.count(_old_scr) == 2, _s.count(_old_scr)
_s = _s.replace(_old_scr, _new_scr)
_scr.write_text(_s, encoding='utf-8')

# 「참고용」 6곳 제거 — 2026-12-27 클로드 요청(Discord 1586684045612294205)
#   report.html 115 · screen.html 265·410 · newyear_report.html 90·108 → 「방향을 살피는 이야기」
#   newyear_screen.html 9 → 「풀이예요」
_old_ref = '방향을 살피는 참고용 이야기'
_new_ref = '방향을 살피는 이야기'
for _rel, _want in (('templates/report.html', 1), ('templates/screen.html', 2), ('templates/newyear_report.html', 2)):
    _p = OUT / _rel
    _t = _p.read_text(encoding='utf-8')
    assert _t.count(_old_ref) == _want, (_rel, _t.count(_old_ref))
    _p.write_text(_t.replace(_old_ref, _new_ref), encoding='utf-8')
_p = OUT / 'templates' / 'newyear_screen.html'
_t = _p.read_text(encoding='utf-8')
assert _t.count('참고용 풀이예요') == 1, _t.count('참고용 풀이예요')
_p.write_text(_t.replace('참고용 풀이예요', '풀이예요'), encoding='utf-8')
# 사본 전체에 「참고용」 0건
_left = [(p.relative_to(OUT).as_posix(), p.read_text(encoding='utf-8', errors='ignore').count('참고용'))
         for p in OUT.rglob('*') if p.is_file() and '참고용' in p.read_text(encoding='utf-8', errors='ignore')]
assert not _left, _left

# ---------------------------------------------------------------- manifest + diff + patch copies
def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


changed, same = {}, []
for p in sorted(BASE.rglob('*')):
    if not p.is_file():
        continue
    rel = p.relative_to(BASE).as_posix()
    q = OUT / rel
    if md5(p) != md5(q):
        changed[rel] = {'live': {'md5': md5(p), 'bytes': p.stat().st_size},
                        'patched': {'md5': md5(q), 'bytes': q.stat().st_size},
                        'state': 'modified'}
    else:
        same.append(rel)
extra = sorted(set(p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file())
               - set(p.relative_to(BASE).as_posix() for p in BASE.rglob('*') if p.is_file()))
assert not extra, extra

if PATCH.exists():
    for ch in PATCH.iterdir():
        if ch.is_dir():
            shutil.rmtree(ch)
        else:
            ch.unlink()
(PATCH / 'checkout').mkdir(parents=True, exist_ok=True)
for rel in changed:
    dst = PATCH / 'checkout' / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT / rel, dst)

diff_txt = ''
for rel in changed:
    r = subprocess.run(['diff', '-u', '--label', f'a/checkout/{rel}', '--label', f'b/checkout/{rel}',
                        str(BASE / rel), str(OUT / rel)], capture_output=True, text=True)
    diff_txt += r.stdout
(PATCH / 'DIFF_vs_live.patch').write_text(diff_txt, encoding='utf-8')

manifest = {
    'work': str(W),
    'base': 'ko-30d-split-2026-12-27/base/live/checkout (iwinv 라이브 스냅샷 2026-12-27 17:13 KST · 27파일 · md5 라이브 일치 · 참고용 제거 전)',
    'out': 'ko-30d-split-2026-12-27/out/checkout',
    'changed_count': len(changed),
    'same_count': len(same),
    'removed_count': 0,
    'added_count': 0,
    'changed': changed,
    'same_files': same,
    'diff_lines': len(diff_txt.splitlines()),
    'diff_md5': hashlib.md5(diff_txt.encode('utf-8')).hexdigest(),
}
(W / 'qa' / 'patch_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
print('changed', len(changed), list(changed))
print('same', len(same), 'diff lines', manifest['diff_lines'], 'diff md5', manifest['diff_md5'])
