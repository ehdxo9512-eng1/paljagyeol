# -*- coding: utf-8 -*-
"""순수 한국어 서버 30일 분리 패치 — 단위 검증 (라이브 무변경 · 전부 로컬 사본).

  A. 분리·파일 검증 — 라이브 스냅샷 대비 바뀐 7파일 · 해외(JA/EN)/PayPal 코드 0
  B. 기존 KO 회귀 — 라이브 렌더 19종 vs 패치 렌더 19종 (문구 되돌리면 0바이트 동일)
  C. 30일 신규 — 마이그레이션 멱등 · 지연 발송 · 재발송 불변 · 옛 주문 폴백 · 경계 · 파기 · mock backdate
  H. 패치 매니페스트
  U. 해외(JA/EN) 첫 화면 URL 구조 체크(qa/i18n_urls_checks.json)
결과: qa/unit_tests.json
"""
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import sys

sys.dont_write_bytecode = True
import tempfile
import uuid
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/ko-30d-split-2026-12-27')
BASE = W / 'base' / 'live'
OUT = W / 'out'
QA = W / 'qa'
REN = QA / 'renders'
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ko30-unit-'))
os.environ.update({
    'CHECKOUT_DATA_DIR': str(TMP / 'data'),
    'CHECKOUT_BACKUP_DIR': str(TMP / 'backups'),
    'LATPEED_WEBHOOK_SECRET': 'test-' + uuid.uuid4().hex,
    'EMAIL_PROVIDER': 'sink',
    'EMAIL_SINK_DIR': str(TMP / 'sink'),
    'PUBLIC_BASE_URL': 'https://api.paljagyeol.com',
    'PORTONE_MODE': 'mock',
    'REPORT_RETENTION_DAYS': '30',
    'ENABLE_MOCK_CHECKOUT_UI': 'false',
    'SITE_INDEX_PATH': str(W / 'inputs' / 'live_site' / 'index.html'),
})
sys.path.insert(0, str(OUT))
from checkout import app as appmod, config, db, delivery, library_api, maintenance  # noqa: E402

RESULTS = []


def check(name, cond, detail=''):
    ok = bool(cond)
    RESULTS.append({'name': name, 'ok': ok, 'detail': str(detail)[:400]})
    print(('  PASS ' if ok else '  FAIL ') + name + ((' — ' + str(detail)[:200]) if detail else ''), flush=True)
    return ok


def section(t):
    print('\n== ' + t, flush=True)


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


NOW = datetime.now(timezone.utc)
app = appmod.create_app()
client = app.test_client()


def seed(token, amount=2990, currency='KRW', paid_at=NOW, created_at=None, status='paid', name='테스트',
         product_id='newyear_990', product_name='2027 신년운세 (화면으로 보기)', deliverable_type='screen',
         screen_status='none', screen_json=None, email_status='none', payment_id=None, first_delivered_at=None,
         **extra):
    c_at = created_at or paid_at or NOW
    fields = {
        'order_token': token, 'payment_id': payment_id or ('PAY-' + token), 'idempotency_key': 'IDEM-' + token,
        'payload_hash': 'H-' + token, 'product_id': product_id, 'product_name': product_name,
        'amount': amount, 'currency': currency, 'status': status, 'requested_pay_method': 'card',
        'paid_method': 'card', 'topic': 'newyear', 'customer_name': name,
        'birth_json': json.dumps({'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'calendar': 'solar', 'city': '서울'}),
        'deliverable_type': deliverable_type, 'screen_status': screen_status, 'pdf_status': 'none',
        'screen_json': screen_json, 'email_to': 'test@example.invalid', 'email_status': email_status,
        'created_at': iso(c_at), 'updated_at': iso(c_at),
        'paid_at': iso(paid_at) if paid_at else None,
        'entry_channel': 'unknown',
    }
    if first_delivered_at:
        fields['first_delivered_at'] = iso(first_delivered_at)
    fields.update(extra)
    db.create_order(fields)
    return db.get_by_token(token)


STUB = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': 'stub',
                   'data': {'html': '<div>stub</div>', 'css': '', 'check': {}}}, ensure_ascii=False)

# ---------------------------------------------------------------- A. 분리·파일
section('A. 분리 검증 — 라이브 KO 스냅샷(base/live) 대비 바뀐 10파일 · 해외/PayPal 코드 0')
live_snap = json.loads((QA / 'live_snapshot.json').read_text(encoding='utf-8'))
def _pyfiles(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')


base_files = _pyfiles(BASE / 'checkout')
out_files = _pyfiles(OUT / 'checkout')
check('A1 라이브 스냅샷 27파일 md5 = 라이브 서버 md5 (snapshot_match_live True)',
      live_snap.get('snapshot_match_live') is True and len(live_snap['snapshot']) == 27
      and all(hashlib.md5((BASE / k).read_bytes()).hexdigest() == v['md5']
              for k, v in live_snap['snapshot'].items()),
      len(live_snap['snapshot']))
pm = json.loads((QA / 'patch_manifest.json').read_text(encoding='utf-8'))
check('A2 파일 목록 변화 0 (추가·제거 0) · 바뀐 10 · 동일 17',
      base_files == out_files and pm['changed_count'] == 10 and pm['same_count'] == 17
      and sorted(pm['changed']) == ['app.py', 'db.py', 'delivery.py', 'library_api.py', 'maintenance.py',
                                    'templates/newyear_report.html', 'templates/newyear_screen.html',
                                    'templates/report.html', 'templates/report_expired.html', 'templates/screen.html'],
      (len(out_files), pm['changed_count'], pm['same_count']))
check('A3 해외(JA/EN) 산출물 0 — i18n/ 폴더 · mail_i18n.py · cities.py 없음',
      not (OUT / 'checkout' / 'i18n').exists() and not (OUT / 'checkout' / 'mail_i18n.py').exists()
      and not (OUT / 'checkout' / 'cities.py').exists())
overseas_pat = re.compile(r'paypal|mail_i18n|report_hold_ja_en|mail_refund_ja_en|SITE_INDEX_PATH_JA|SITE_INDEX_PATH_EN|'
                          r'site_index_path_for|CITY_UNRECOGNIZED|hold_reason|LANG_INDEX_FILE', re.I)
hits = []
for p in (OUT / 'checkout').rglob('*'):
    if p.is_file():
        t = p.read_text(encoding='utf-8', errors='ignore')
        for m in overseas_pat.finditer(t):
            hits.append((p.relative_to(OUT / 'checkout').as_posix(), m.group(0)))
check('A4 해외(JA/EN)·PayPal 키워드 0 (코드·템플릿 전체 grep)', not hits, hits[:5])
# 해외 분기 흔적(ja/en 템플릿 분기) 0
branch_hits = []
for rel in ('templates/report.html', 'templates/report_expired.html'):
    t = (OUT / 'checkout' / rel).read_text(encoding='utf-8')
    if "lang in ('ja'" in t or 'ja-JP' in t or 'en-US' in t or 'mi18n' in t:
        branch_hits.append(rel)
check('A5 report·report_expired 에 ja/en 템플릿 분기 0 (순수 KO 템플릿)', not branch_hits, branch_hits)

# 템플릿 diff = 각 1줄만
b_r = (BASE / 'checkout' / 'templates' / 'report.html').read_text(encoding='utf-8').splitlines()
p_r = (OUT / 'checkout' / 'templates' / 'report.html').read_text(encoding='utf-8').splitlines()
b_e = (BASE / 'checkout' / 'templates' / 'report_expired.html').read_text(encoding='utf-8').splitlines()
p_e = (OUT / 'checkout' / 'templates' / 'report_expired.html').read_text(encoding='utf-8').splitlines()
d_r = [(i + 1, a, b) for i, (a, b) in enumerate(zip(b_r, p_r)) if a != b]
d_e = [(i + 1, a, b) for i, (a, b) in enumerate(zip(b_e, p_e)) if a != b]
check('A6 report.html 템플릿 = 112·115행 2줄만 (줄 수 동일 · 112 결제일로부터→처음 받은 날부터 · 115 참고용 제거)',
      len(b_r) == len(p_r) and [x[0] for x in d_r] == [112, 115]
      and '결제일로부터' in d_r[0][1] and '처음 받은 날부터' in d_r[0][2]
      and '방향을 살피는 참고용 이야기' in d_r[1][1] and '방향을 살피는 이야기' in d_r[1][2]
      and '참고용' not in d_r[1][2], [(x[0], x[1][:40], x[2][:40]) for x in d_r])
check('A7 report_expired.html 템플릿 = 21행 1줄만 (줄 수 동일)',
      len(b_e) == len(p_e) and len(d_e) == 1 and d_e[0][0] == 21
      and '결제일로부터' in d_e[0][1] and '처음 받은 날부터' in d_e[0][2], d_e)
b_s = (BASE / 'checkout' / 'templates' / 'screen.html').read_text(encoding='utf-8').splitlines()
p_s = (OUT / 'checkout' / 'templates' / 'screen.html').read_text(encoding='utf-8').splitlines()
d_s = [(i + 1, a, b) for i, (a, b) in enumerate(zip(b_s, p_s)) if a != b]
screen_now = '\n'.join(p_s)
check('A8 screen.html = 264·265·409·410행 4줄만 (줄 수 동일 · 결제일로부터→처음 받은 날부터 2 · 참고용 제거 2 · 나머지 427줄 0바이트 동일)',
      len(b_s) == len(p_s) == 431 and [x[0] for x in d_s] == [264, 265, 409, 410]
      and all('결제일로부터' in d_s[i][1] and '처음 받은 날부터' in d_s[i][2] for i in (0, 2))
      and all('방향을 살피는 참고용 이야기' in d_s[i][1] and '방향을 살피는 이야기' in d_s[i][2] for i in (1, 3))
      and '결제일로부터' not in screen_now
      and screen_now.count('처음 받은 날부터') == 2 and '참고용' not in screen_now, [x[0] for x in d_s])
b_nr = (BASE / 'checkout' / 'templates' / 'newyear_report.html').read_text(encoding='utf-8').splitlines()
p_nr = (OUT / 'checkout' / 'templates' / 'newyear_report.html').read_text(encoding='utf-8').splitlines()
d_nr = [(i + 1, a, b) for i, (a, b) in enumerate(zip(b_nr, p_nr)) if a != b]
b_ns = (BASE / 'checkout' / 'templates' / 'newyear_screen.html').read_text(encoding='utf-8').splitlines()
p_ns = (OUT / 'checkout' / 'templates' / 'newyear_screen.html').read_text(encoding='utf-8').splitlines()
d_ns = [(i + 1, a, b) for i, (a, b) in enumerate(zip(b_ns, p_ns)) if a != b]
check('A8b newyear_report.html 90·108행 2줄만(방향을 살피는 참고용 이야기→방향을 살피는 이야기) · '
      'newyear_screen.html 9행 1줄만(참고용 풀이예요→풀이예요) · 줄 수 동일',
      len(b_nr) == len(p_nr) == 112 and [x[0] for x in d_nr] == [90, 108]
      and all('방향을 살피는 참고용 이야기' in x[1] and '방향을 살피는 이야기' in x[2] and '참고용' not in x[2] for x in d_nr)
      and len(b_ns) == len(p_ns) == 9 and [x[0] for x in d_ns] == [9]
      and '참고용 풀이예요' in d_ns[0][1] and '풀이예요' in d_ns[0][2] and '참고용' not in d_ns[0][2],
      ([x[0] for x in d_nr], [x[0] for x in d_ns]))
ref_left = []
for p in (OUT / 'checkout').rglob('*'):
    if p.is_file() and '참고용' in p.read_text(encoding='utf-8', errors='ignore'):
        ref_left.append(p.relative_to(OUT / 'checkout').as_posix())
check('A8c 사본 전체(out/checkout) 「참고용」 0건 — 파일 grep', not ref_left, ref_left)
_live_ref_n = sum((BASE / 'checkout' / 'templates' / f).read_text(encoding='utf-8').count('참고용')
                  for f in ('report.html', 'screen.html', 'newyear_report.html', 'newyear_screen.html'))
check('A8d 라이브 스냅샷의 「참고용」 6곳 그대로(기준 보존) — report 1 · screen 2 · newyear_report 2 · newyear_screen 1',
      _live_ref_n == 6, _live_ref_n)
f_app = (OUT / 'checkout' / 'app.py').read_text(encoding='utf-8')
f_db = (OUT / 'checkout' / 'db.py').read_text(encoding='utf-8')
f_del = (OUT / 'checkout' / 'delivery.py').read_text(encoding='utf-8')
f_lib = (OUT / 'checkout' / 'library_api.py').read_text(encoding='utf-8')
check('A9 기준 코드 확인 — RETENTION_BASE_SQL COALESCE(first_delivered_at, paid_at, created_at) · retention_base_iso · '
      'app/delivery/library 각각 호출 · list_purgeable f-string SQL',
      'RETENTION_BASE_SQL = "COALESCE(first_delivered_at, paid_at, created_at)"' in f_db
      and 'base = _dt(db.retention_base_iso(o))' in f_app
      and 'base = datetime.fromisoformat(db.retention_base_iso(order))' in f_del
      and 'base = _dt(db.retention_base_iso(order))' in f_lib
      and 'f"AND {RETENTION_BASE_SQL} <= ? ORDER BY id"' in f_db
      and 'first_delivered_at=COALESCE(first_delivered_at, ?)' in f_db)
check('A10 결제 기준 SLA 는 그대로 — list_sla_exceeded·list_delay_exceeded COALESCE(paid_at, created_at) 2곳 유지 · '
      'public_order paid_at 그대로',
      'AND COALESCE(paid_at, created_at) <= ?' in (OUT / 'checkout' / 'db.py').read_text(encoding='utf-8')
      and (OUT / 'checkout' / 'db.py').read_text(encoding='utf-8').count('AND COALESCE(paid_at, created_at) <= ?') == 2)
check('A11 patch/checkout 10파일 = out 사본과 0바이트 동일 · DIFF_vs_live.patch 246줄 (210 + newyear_report·newyear_screen + report·screen 참고용 4줄 분)',
      all((W / 'patch' / 'checkout' / r).read_bytes() == (OUT / 'checkout' / r).read_bytes() for r in pm['changed'])
      and len((W / 'patch' / 'DIFF_vs_live.patch').read_text(encoding='utf-8').splitlines()) == 246
      and hashlib.md5((W / 'patch' / 'DIFF_vs_live.patch').read_bytes()).hexdigest() == pm['diff_md5'])

# ---------------------------------------------------------------- B. 기존 KO 회귀 렌더
section('B. 기존 KO 회귀 — 라이브 렌더 19종 vs 패치 렌더 19종 (문구 되돌리면 0바이트 동일)')
live_o = json.loads((REN / 'live_ko_outputs.json').read_text(encoding='utf-8'))
pat_o = json.loads((REN / 'patched_ko_outputs.json').read_text(encoding='utf-8'))
keys = [k for k in pat_o if k != '__status__']
OLD_PHRASE, NEW_PHRASE = '결제일로부터', '처음 받은 날부터'
REF_OLD, REF_NEW = '방향을 살피는 참고용 이야기', '방향을 살피는 이야기'
cmp = {}
for k in keys:
    a, b = live_o.get(k), pat_o[k]
    cmp[k] = {'same': a == b, 'same_after_reverse': a == b.replace(NEW_PHRASE, OLD_PHRASE).replace(REF_NEW, REF_OLD),
              'live_bytes': len(a.encode('utf-8')), 'patched_bytes': len(b.encode('utf-8')),
              'live_old': a.count(OLD_PHRASE), 'patched_old': b.count(OLD_PHRASE), 'patched_new': b.count(NEW_PHRASE),
              'live_ref': a.count(REF_OLD), 'patched_ref': b.count(REF_OLD)}
changed_keys = sorted(k for k, v in cmp.items() if not v['same'])
check('B1 19종 중 바뀐 것 = report 8종 + screen::order + expired_screen::expired (새 문구 10회 · 참고용 8→0) · 나머지 9종 0바이트 동일 · 옛 문구 0',
      changed_keys == sorted(['report::order', 'report::expired', 'report::refunded', 'report::pending',
                              'report::failed', 'report::cancelled', 'report::screen_failed', 'report::opened',
                              'screen::order', 'expired_screen::expired'])
      and sum(v['patched_new'] for v in cmp.values()) == 10
      and sum(v['live_old'] for v in cmp.values()) == 10
      and sum(v['patched_old'] for v in cmp.values()) == 0
      and sum(v['live_ref'] for v in cmp.values()) == 8
      and sum(v['patched_ref'] for v in cmp.values()) == 0, changed_keys)
check('B2 문구 되돌리면 19/19 0바이트 동일 (결제일로부터→처음 받은 날부터 · 참고용 8곳 복원 · 다른 변경 0)',
      all(v['same_after_reverse'] for v in cmp.values()),
      [k for k, v in cmp.items() if not v['same_after_reverse']])
check('B3 「결제일로부터」 남은 곳 0 (전체 19종) · screen::order 1회 포함 모든 렌더에 「처음 받은 날부터」 1회 · 「참고용」 0',
      all(cmp[k]['patched_old'] == 0 and cmp[k]['patched_new'] == 1 for k in changed_keys)
      and cmp['screen::order']['patched_new'] == 1 and cmp['screen::order']['same_after_reverse']
      and all(cmp[k]['patched_ref'] == 0 for k in keys))
st_p = json.loads(pat_o['__status__'])
st_l = json.loads(live_o['__status__'])
check('B4 상태코드 라이브 = 패치 19/19 동일 (200/410/404/400)',
      st_p == st_l, {k: (st_l[k], st_p[k]) for k in st_p if st_l[k] != st_p[k]})
check('B5 라이브 렌더 내용 정상 — report::expired 「보관 기간이 지나」 · hold_review 「한 권씩」 · api_order paidAt/orderToken 포함',
      '보관 기간이 지나 삭제되었어요' in pat_o['report::expired']
      and '한 권씩' in pat_o['report::hold_review']
      and 'orderToken' in pat_o['api_order'] and 'paidAt' in pat_o['api_order'])
check('B6 report::order·report::expired 「처음 받은 날부터 <b>30일</b>」 · screen::order 「다시 열어 보는 링크는 처음 받은 날부터 30일 동안 열려요」',
      '다시 열어 보는 링크는 처음 받은 날부터 <b>30일</b> 동안만 열려요' in pat_o['report::order']
      and '이 주문의 다시 보기 링크는 처음 받은 날부터 <b>30일</b> 동안만 열려요' in pat_o['report::expired']
      and '다시 열어 보는 링크는 처음 받은 날부터 30일 동안 열려요' in pat_o['screen::order']
      and '결제일로부터' not in pat_o['screen::order'])

old = json.loads((QA / 'old_ko_tests.json').read_text(encoding='utf-8'))
ot = old['tests']
check('B7 2026-12-23 기존 KO 테스트 6개 — 라이브·패치 결과 6/6 동일 (delay_alert 41/41 · operator_alert_discord 37/37 PASS · '
      '나머지 4개는 라이브 원본에서도 똑같이 실패 = 12/23 이후 코드 변경으로 낡은 테스트, 패치 영향 0)',
      all(v['same_result'] for v in ot.values())
      and ot['test_delay_alert']['patched']['tail'] == '41/41 passed, 0 failed'
      and ot['test_operator_alert_discord']['patched']['tail'] == '37/37 passed, 0 failed',
      {k: (v['live']['rc'], v['patched']['rc']) for k, v in ot.items()})

# ---------------------------------------------------------------- C. 30일 신규
section('C. 30일 기준 = 처음 받은 때(first_delivered_at) — 마이그레이션 + 신규 3시나리오')

# N0 마이그레이션
legacy_dir = TMP / 'legacy'; legacy_dir.mkdir(parents=True, exist_ok=True)
legacy_db = legacy_dir / 'checkout.db'
live_db_src = (BASE / 'checkout' / 'db.py').read_text(encoding='utf-8')
m = re.search(r'SCHEMA = """(.*?)"""', live_db_src, re.S)
assert m, 'live SCHEMA not found'
con = sqlite3.connect(str(legacy_db))
con.executescript(m.group(1))
assert 'first_delivered_at' not in [r[1] for r in con.execute('PRAGMA table_info(orders)').fetchall()]
legacy_fields = ('LEGACY-ORDER-0001', 'PAY-LEGACY-0001', 'IDEM-LEGACY-0001', 'H-LEGACY-0001', 'newyear_990',
                 '2027 신년운세 (화면으로 보기)', 2990, 'card', '{}', iso(NOW - timedelta(days=3)),
                 iso(NOW - timedelta(days=3)), 'paid', iso(NOW - timedelta(days=3)))
con.execute('INSERT INTO orders(order_token,payment_id,idempotency_key,payload_hash,product_id,product_name,'
            'amount,requested_pay_method,birth_json,created_at,updated_at,status,paid_at) '
            'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)', legacy_fields)
con.commit(); con.close()
orig_db = db.db_path()
db.init_db(str(legacy_db))
cols_after = [r[1] for r in sqlite3.connect(str(legacy_db)).execute('PRAGMA table_info(orders)').fetchall()]
legacy_row = db.get_by_token('LEGACY-ORDER-0001')
check('C0a 라이브 스키마 기존 DB 마이그레이션 — first_delivered_at 자동 추가 · 기존 행·값 보존 · 새 컬럼 NULL',
      'first_delivered_at' in cols_after and legacy_row is not None
      and legacy_row.get('first_delivered_at') is None
      and legacy_row.get('paid_at') == iso(NOW - timedelta(days=3))
      and legacy_row.get('product_name') == '2027 신년운세 (화면으로 보기)')
db.init_db(str(legacy_db))
db.init_db(str(legacy_db))
db.init_db(orig_db)
cols_back = [r[1] for r in sqlite3.connect(orig_db).execute('PRAGMA table_info(orders)').fetchall()]
check('C0b init_db 3회 호출 멱등(오류 0) · 테스트 DB 복귀 후 컬럼 존재 · 기존 행은 first_delivered_at NULL(paid_at 폴백)',
      'first_delivered_at' in cols_back and db.get_by_token('LEGACY-ORDER-0001') is None)

# ① 결제 후 이틀 지연 발송
t1 = 'KO30-N1-DELAY2D-000001'
seed(t1, paid_at=NOW - timedelta(days=2), screen_status='ready', screen_json=STUB, email_status='queued')
pre = db.get_by_token(t1)
check('C1a [①] 결제 2일 전 · 발송 전 first_delivered_at NULL · 만료 아님(paid 2일)',
      pre.get('first_delivered_at') is None and appmod.is_expired(pre) is False)
t_before = datetime.now(timezone.utc)
res1 = delivery.deliver(t1)
t_after = datetime.now(timezone.utc)
o1 = db.get_by_token(t1)
fd1 = datetime.fromisoformat(o1['first_delivered_at']) if o1.get('first_delivered_at') else None
check('C1b [①] 발송 성공 → first_delivered_at = 지금(메일 나간 시각) · email_sent_at 과 같음 · paid_at(2일 전)과 다름',
      res1.get('sent') is True and o1['email_status'] == 'sent' and fd1 is not None
      and o1['email_sent_at'] == o1['first_delivered_at']
      and abs((fd1 - t_before).total_seconds()) <= 5 and (t_after - fd1).total_seconds() <= 5
      and o1['first_delivered_at'] != o1['paid_at'],
      (res1, o1.get('first_delivered_at'), o1.get('email_sent_at'), o1.get('paid_at')))

t2 = 'KO30-N1-BOUNDARY-0001'
deliv_d0 = NOW - timedelta(days=29, hours=22)
seed(t2, paid_at=NOW - timedelta(days=32), screen_status='ready', screen_json=STUB,
     email_status='sent', first_delivered_at=deliv_d0, email_sent_at=iso(deliv_d0))
o2 = db.get_by_token(t2)
cutoff = iso(NOW - timedelta(days=30))
purgeable = {r['order_token'] for r in db.list_purgeable(cutoff)}
r_rep2 = client.get(f'/report/{t2}')
r_api2 = client.get(f'/api/orders/{t2}')
check('C1c [①] 결제 32일 전 · 발송일(29일 22시간 전) 기준 30일 전 → 만료 아님 (paid_at 만 보면 만료일 것)',
      appmod.is_expired(o2, NOW) is False and appmod.is_expired(o2, NOW + timedelta(hours=1)) is False
      and appmod.is_expired(o2, NOW + timedelta(hours=2)) is True and delivery._expired(o2) is False)
check('C1d [①] 재열람 /report/<token> 200 · /api/orders/<token> 200 (410 아님)',
      r_rep2.status_code == 200 and r_api2.status_code == 200, (r_rep2.status_code, r_api2.status_code))
check('C1e [①] 파기 대상 조회(list_purgeable)에 없음 · maintenance.purge_expired_orders(NOW) 가 파기하지 않음',
      t2 not in purgeable and t2 not in maintenance.purge_expired_orders(NOW)['tokens']
      and db.get_by_token(t2).get('purged_at') is None)
db.update_order(t2, first_delivered_at=iso(NOW - timedelta(days=30, minutes=1)),
                email_sent_at=iso(NOW - timedelta(days=30, minutes=1)))
o2b = db.get_by_token(t2)
purgeable2 = {r['order_token'] for r in db.list_purgeable(cutoff)}
check('C1f [①] 발송 30일+1분 경과 → 만료 True · /report 410 · 파기 대상 포함',
      appmod.is_expired(o2b, NOW) is True and client.get(f'/report/{t2}').status_code == 410 and t2 in purgeable2)
p_res = maintenance.purge_expired_orders(NOW)
o2c = db.get_by_token(t2)
check('C1g [①] maintenance 파기 실행 → tokens 포함 · purged_at · purge_reason=retention_expired · birth_json {} · /report 410',
      t2 in p_res['tokens'] and o2c.get('purged_at') and o2c.get('purge_reason') == 'retention_expired'
      and o2c.get('birth_json') == '{}' and client.get(f'/report/{t2}').status_code == 410,
      (o2c.get('purged_at'), o2c.get('purge_reason')))
t2b = 'KO30-N1-BOUNDARY2-001'
seed(t2b, paid_at=NOW - timedelta(days=32), screen_status='ready', screen_json=STUB, email_status='sent',
     first_delivered_at=NOW - timedelta(days=29, hours=23, minutes=59))
check('C1h [①] 경계: 발송 29일 23시간 59분 → 아님 · 정확히 30일 → 만료(>=)',
      appmod.is_expired(db.get_by_token(t2b), NOW) is False
      and appmod.is_expired(dict(db.get_by_token(t2b), first_delivered_at=iso(NOW - timedelta(days=30))), NOW) is True)

# ② 재발송·재열람 불변
t3 = 'KO30-N2-RESEND-000001'
seed(t3, paid_at=NOW - timedelta(days=29), screen_status='ready', screen_json=STUB, email_status='queued')
r_send1 = delivery.deliver(t3)
o3 = db.get_by_token(t3)
check('C2a [②] 첫 발송 → first_delivered_at 기록 · email_attempts 1 · email_status sent',
      r_send1.get('sent') is True and o3.get('first_delivered_at') and int(o3.get('email_attempts') or 0) == 1
      and o3.get('email_status') == 'sent', (r_send1, o3.get('email_attempts')))
first_val = iso(NOW - timedelta(days=29))
db.update_order(t3, first_delivered_at=first_val, email_sent_at=first_val)
o3 = db.get_by_token(t3)
expiry_before = datetime.fromisoformat(o3['first_delivered_at']) + timedelta(days=30)
sink = TMP / 'sink'
mails_before = len(list(sink.glob('*.eml'))) if sink.exists() else 0
db.update_order(t3, email_status='queued')
r_send2 = delivery.deliver(t3)
o3b = db.get_by_token(t3)
expiry_after1 = datetime.fromisoformat(o3b['first_delivered_at']) + timedelta(days=30)
mails_after1 = len(list(sink.glob('*.eml'))) if sink.exists() else 0
check('C2b [②] 재발송 #1 — 실제 재발송(email_attempts 2 · email_sent_at 갱신 · sink +1)',
      r_send2.get('sent') is True and not r_send2.get('already')
      and int(o3b.get('email_attempts') or 0) == 2 and o3b['email_sent_at'] != first_val
      and mails_after1 == mails_before + 1, (r_send2, o3b.get('email_attempts'), mails_after1 - mails_before))
check('C2c [②] 재발송해도 first_delivered_at = 처음 값 그대로 · 만료일(first+30일) 불변',
      o3b['first_delivered_at'] == first_val and expiry_after1 == expiry_before)
db.update_order(t3, email_status='queued')
r_send3 = delivery.deliver(t3)
o3c = db.get_by_token(t3)
r_pg3 = client.get(f'/report/{t3}')
r_sc3 = client.get(f'/report/{t3}/screen')
o3d = db.get_by_token(t3)
check('C2d [②] 재발송 #2 + 재열람(GET report·screen) 후에도 first_delivered_at 불변 · email_attempts 3',
      r_send3.get('sent') is True and int(o3c.get('email_attempts') or 0) == 3
      and r_pg3.status_code == 200 and r_sc3.status_code == 200 and o3d['first_delivered_at'] == first_val
      and datetime.fromisoformat(o3d['first_delivered_at']) + timedelta(days=30) == expiry_before,
      (o3d.get('first_delivered_at'), first_val))
check('C2e [②] 재발송 후 만료 판정도 처음 받은 때 기준 — 지금 아님(29일)·NOW+2일 만료(31일)',
      appmod.is_expired(o3d, NOW) is False and appmod.is_expired(o3d, NOW + timedelta(days=2)) is True
      and delivery._expired(o3d) is False)
check('C2f [②] 재발송해도 지금 파기 대상 아님(list_purgeable 미포함)',
      t3 not in {r['order_token'] for r in db.list_purgeable(cutoff)})

# ③ 옛 주문 폴백
legacy_specs = [
    ('KO30-N3-OLD-31D-00001', dict(paid_at=NOW - timedelta(days=31)), True),
    ('KO30-N3-OLD-29D-00001', dict(paid_at=NOW - timedelta(days=29)), False),
    ('KO30-N3-CREATED-31-001', dict(paid_at=None, created_at=NOW - timedelta(days=31)), True),
    ('KO30-N3-CREATED-29-001', dict(paid_at=None, created_at=NOW - timedelta(days=29)), False),
    ('KO30-N3-FIRST-WIN-001', dict(paid_at=NOW - timedelta(days=40), first_delivered_at=NOW - timedelta(days=5)), False),
    ('KO30-N3-FIRST-OLD-001', dict(paid_at=NOW - timedelta(days=5), first_delivered_at=NOW - timedelta(days=31)), True),
]
state_rows = {}
for tok, kw, want_exp in legacy_specs:
    seed(tok, screen_status='ready', screen_json=STUB, email_status='sent', **kw)
    o = db.get_by_token(tok)
    exp_app = appmod.is_expired(o, NOW)
    exp_del = delivery._expired(o)
    openable, reason, _, _ = library_api._order_open_state(o)
    in_purge = tok in {r['order_token'] for r in db.list_purgeable(cutoff)}
    state_rows[tok] = dict(want=want_exp, app=exp_app, deliv=exp_del, lib_reason=reason, openable=openable, purge=in_purge)
    check(f'C3[{tok}] 폴백(first={o.get("first_delivered_at") is not None} · paid={o.get("paid_at") is not None} · '
          f'created={o.get("created_at") is not None}) → 만료 {want_exp} · 앱·배달·보관함·파기 일치',
          exp_app is want_exp and exp_del is want_exp and (reason == 'expired') is want_exp
          and openable is (not want_exp) and in_purge is want_exp, state_rows[tok])
t_old31, t_old29, t_cr31, t_cr29, t_fw, t_fo = [s[0] for s in legacy_specs]
check('C3a [③] 옛 주문(first NULL · paid 31일) = 만료 · /report 410 · paid 29일 = 200',
      client.get(f'/report/{t_old31}').status_code == 410 and client.get(f'/report/{t_old29}').status_code == 200)
check('C3b [③] paid_at 도 없으면 created_at 폴백 (31일 → 만료 · 29일 → 아님)',
      state_rows[t_cr31]['app'] is True and state_rows[t_cr29]['app'] is False)
check('C3c [③] first_delivered_at 이 있으면 paid_at 보다 우선 (paid 40일·처음 5일 → 아님 / paid 5일·처음 31일 → 만료)',
      state_rows[t_fw]['app'] is False and state_rows[t_fo]['app'] is True
      and client.get(f'/report/{t_fw}').status_code == 200 and client.get(f'/report/{t_fo}').status_code == 410)
p2 = maintenance.purge_expired_orders(NOW)
purged_now = set(p2['tokens'])
o_fw = db.get_by_token(t_fw); o_fo = db.get_by_token(t_fo)
o_old31 = db.get_by_token(t_old31); o_cr31 = db.get_by_token(t_cr31); o_cr29 = db.get_by_token(t_cr29)
check('C4 [③+파기] purge_expired_orders(NOW) — 만료 3건만 실제 파기 · paid 40일이라도 처음 5일은 보존(200)',
      {t_old31, t_cr31, t_fo} <= purged_now and not ({t_old29, t_cr29, t_fw} & purged_now)
      and o_fw.get('purged_at') is None and client.get(f'/report/{t_fw}').status_code == 200
      and o_fo.get('purged_at') is not None and o_fo.get('purge_reason') == 'retention_expired'
      and o_old31.get('purged_at') is not None and o_cr31.get('purged_at') is not None
      and o_cr29.get('purged_at') is None, sorted(purged_now)[:20])

# N5 mock backdate
t4 = 'KO30-N5-BACKDATE-0001'
seed(t4, paid_at=NOW, screen_status='ready', screen_json=STUB, email_status='sent',
     first_delivered_at=NOW, email_sent_at=iso(NOW))
rb = client.post(f'/api/mock/orders/{t4}/backdate', json={'daysAgo': 10})
o4 = db.get_by_token(t4)
d_fd = (datetime.fromisoformat(o4['first_delivered_at']) - datetime.fromisoformat(iso(NOW - timedelta(days=10)))).total_seconds()
d_pd = (datetime.fromisoformat(o4['paid_at']) - datetime.fromisoformat(iso(NOW - timedelta(days=10)))).total_seconds()
check('C5 mock backdate(daysAgo 10) → first_delivered_at·paid_at 함께 10일 전 이동(만료 테스트 호환)',
      rb.status_code == 200 and abs(d_fd) <= 5 and abs(d_pd) <= 5, (rb.status_code, d_fd, d_pd))

# N6 발송 실패 → 기록 안 함, 성공한 첫 발송만
t5 = 'KO30-N6-FAILNOSET-001'
seed(t5, paid_at=NOW, screen_status='ready', screen_json=STUB, email_status='queued')
orig_send = delivery.mailer.send_email
try:
    delivery.mailer.send_email = lambda **kw: {'sent': False, 'reason': 'not_configured'}
    rf = delivery.deliver(t5)
finally:
    delivery.mailer.send_email = orig_send
o5 = db.get_by_token(t5)
check('C6a 발송 실패(not_configured) → first_delivered_at NULL 유지 · email_status not_configured',
      rf.get('sent') is False and o5.get('first_delivered_at') is None and o5.get('email_status') == 'not_configured',
      (rf, o5.get('email_status'), o5.get('first_delivered_at')))
db.enqueue_email(t5)
rs = delivery.deliver(t5)
o5b = db.get_by_token(t5)
check('C6b 키 등록 뒤 재발송 성공 → 그때가 first_delivered_at · email_sent_at 과 같음',
      rs.get('sent') is True and o5b.get('first_delivered_at') and o5b['first_delivered_at'] == o5b['email_sent_at'])

# ---------------------------------------------------------------- H. 패치 매니페스트
section('H. 패치 매니페스트(patch/) 확인')
check('H1 patch_manifest.json — 바뀐 10 · 동일 17 · 제거 0 · 추가 0 · DIFF 246줄 · changed 10파일 모두 recorded',
      pm['changed_count'] == 10 and pm['same_count'] == 17 and pm['removed_count'] == 0 and pm['added_count'] == 0
      and pm['diff_lines'] == 246
      and all(v['live']['md5'] and v['patched']['md5'] for v in pm['changed'].values()))

# ---------------------------------------------------------------- U. URL 구조 체크
section('U. 해외(JA/EN) 첫 화면 URL 구조 — 라이브 nginx·config·사이트 실측 체크')
up = QA / 'i18n_urls_checks.json'
if up.exists():
    uc = json.loads(up.read_text(encoding='utf-8'))
    for item in uc['checks']:
        check('U[' + item['id'] + '] ' + item['name'], item['ok'], item.get('detail', ''))
else:
    check('U0 qa/i18n_urls_checks.json 없음(check_i18n_urls.py 먼저 실행)', False)

# ---------------------------------------------------------------- 요약
passed = sum(1 for r in RESULTS if r['ok'])
(QA / 'unit_tests.json').write_text(json.dumps({'passed': passed, 'failed': len(RESULTS) - passed,
                                                'total': len(RESULTS), 'results': RESULTS},
                                               ensure_ascii=False, indent=1), encoding='utf-8')
print('\n== TOTAL %d PASS / %d FAIL' % (passed, len(RESULTS) - passed))
sys.exit(0 if passed == len(RESULTS) else 1)
