# -*- coding: utf-8 -*-
"""해외(JA/EN) v3.1 서버 호환 사본 — 단위·통합 테스트 (2026-12-27 overseas_server_v1).

전부 사본(out/checkout)에서만 실행. 라이브 서버·외부 호출 0 (임시 SQLite + Flask test client + sink 메일).
결과: qa/unit_tests.json
"""
import ast
import hashlib
import json
import os
import pathlib
import re
import shutil
import sqlite3
import sys
import tempfile
import uuid

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v1-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'; QA.mkdir(parents=True, exist_ok=True)
INPUTS = W / 'inputs'; BUILD = W / 'build'

TMP = pathlib.Path(tempfile.mkdtemp(prefix='overseas-srv-test-'))
SECRET = 'test-latpeed-secret-' + uuid.uuid4().hex
os.environ.update({
    'CHECKOUT_DATA_DIR': str(TMP / 'data'),
    'CHECKOUT_BACKUP_DIR': str(TMP / 'backups'),
    'LATPEED_WEBHOOK_SECRET': SECRET,
    'EMAIL_PROVIDER': 'sink',
    'EMAIL_SINK_DIR': str(TMP / 'sink'),
    'MAIL_FROM': 'Paljagyeol <report@example.invalid>',
    'PUBLIC_BASE_URL': 'https://api.paljagyeol.com',
    'PORTONE_MODE': 'mock',
    'REPORT_RETENTION_DAYS': '30',
    'AUTO_REFUND_ENABLED': 'false',
    'ENABLE_MOCK_CHECKOUT_UI': 'false',
    'ALLOWED_ORIGINS': 'https://paljagyeol.com,https://api.paljagyeol.com',
    'SITE_INDEX_PATH': str(BUILD / 'index_site' / 'index.html'),
})
(BUILD / 'index_site').mkdir(parents=True, exist_ok=True)
if not (BUILD / 'index_site' / 'index.html').exists():
    shutil.copyfile(W / 'base' / 'index.live_a03f802e.html', BUILD / 'index_site' / 'index.html')

sys.path.insert(0, str(OUT))
from checkout import alerts, app as appmod, cities, config, db, latpeed, mail_i18n, pdfgen  # noqa: E402

RESULTS = []


def check(name, cond, detail=''):
    ok = bool(cond)
    RESULTS.append({'name': name, 'ok': ok, 'detail': str(detail)[:400]})
    print(('  PASS ' if ok else '  FAIL ') + name + ((' — ' + str(detail)[:200]) if detail else ''), flush=True)
    return ok


def section(t):
    print('\n== ' + t, flush=True)


def last_order():
    c = sqlite3.connect(db.db_path()); c.row_factory = sqlite3.Row
    try:
        r = c.execute('SELECT * FROM orders ORDER BY id DESC LIMIT 1').fetchone()
        return dict(r) if r else None
    finally:
        c.close()


# ---------------------------------------------------------------- A. 도시 표/파싱
section('A. 도시 표 · parse_city_text')

live_src = (W / 'base' / 'live_now' / 'latpeed.py').read_text(encoding='utf-8')
tree = ast.parse(live_src)
live_consts = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') in ('CITY_NAMES', 'CITY_ALIASES'):
        live_consts[node.targets[0].id] = ast.literal_eval(node.value)
OLD_NAMES = live_consts['CITY_NAMES']; OLD_ALIASES = live_consts['CITY_ALIASES']
check('A1 142곳 (0~72 기존 73 + 73~141 새 69)', len(latpeed.CITY_NAMES) == 142 and len(cities.CITY_TABLE) == 142, len(latpeed.CITY_NAMES))
check('A2 기존 한국 73곳 이름·순서 그대로(0~72)', latpeed.CITY_NAMES[:73] == OLD_NAMES)
new69 = json.loads((INPUTS / 'new_cities_69.json').read_text(encoding='utf-8'))
ncd = {x['id']: x for x in new69}
bad = []
for i in range(73, 142):
    row = cities.CITY_TABLE[i]; x = ncd[i]
    if not (row[0] == i and row[1] == x['send'] and row[3] == x['ja'] and row[4] == x['tz'] and abs(row[5] - x['lon']) < 1e-9):
        bad.append(i)
check('A3 새 69곳(name=send·ja·tz·lon) = new_cities_69.json', not bad, bad[:5])


def screen_table(path):
    s = pathlib.Path(path).read_text(encoding='utf-8')
    i = s.find('b=[["서울","Seoul"')
    seg = s[i + 2:s.find(',m=e=>', i)]
    seg = re.sub(r'(?<=[\[,])-\.', '-0.', seg)
    return s, json.loads(seg)


sja, t_ja = screen_table(BUILD / 'v31_ja.html')
sen, t_en = screen_table(BUILD / 'v31_en.html')
check('A4 화면 CITY 표(ja/en 동일) 142행 = 서버 표(name·tz·lon)', t_ja == t_en and len(t_ja) == 142 and all(
    t_ja[i][0] == cities.CITY_TABLE[i][1] and t_ja[i][2] == cities.CITY_TABLE[i][4] and abs(float(t_ja[i][3]) - cities.CITY_TABLE[i][5]) < 1e-9
    for i in range(142)))


def nyc_opts(s):
    i = s.find(r'<select id=\"nyC\"')
    j = s.find(r'<\/select>', i)
    seg = s[i:j].replace('\\', '')
    return {int(m.group(1)): (m.group(2), m.group(3)) for m in re.finditer(r'<option value="(\d+)" data-c="([^"]*)"[^>]*>([^<]*)</option>', seg)}


oja, oen = nyc_opts(sja), nyc_opts(sen)
check('A5 #nyC 111곳(0~41+73~141) data-c·ja/en 라벨 = 서버 표', sorted(oja) == sorted(oen) == list(cities.NYC_IDS) and all(
    oja[i][0] == cities.CITY_TABLE[i][1] and oja[i][1] == cities.CITY_TABLE[i][3] and oen[i][1] == cities.CITY_TABLE[i][2]
    for i in cities.NYC_IDS))

bad_old = [n for n in OLD_NAMES if latpeed.parse_city_text(n) != (n, True)]
check('A6 기존 한국 73곳 이름 전수 매칭(정본=같은 이름)', not bad_old, bad_old[:5])
bad_alias = []
for k, v in OLD_ALIASES.items():
    if k == 'osaka':
        continue
    got = latpeed.parse_city_text(k)
    if got != (v, True):
        bad_alias.append((k, v, got))
check('A7 기존 별칭 전수 회귀 0 (osaka 제외)', not bad_alias, bad_alias[:6])
check('A8 "osaka" 별칭 제거 — Osaka 는 86번 도시', 'osaka' not in latpeed.CITY_ALIASES and cities.city_key('osaka') not in latpeed.CITY_ALIASES
      and latpeed.parse_city_text('Osaka') == ('Osaka', True) and cities.CITY_BY_NAME['Osaka'][0] == 86
      and cities.CITY_BY_NAME['Osaka'][4] == 'Asia/Tokyo' and abs(cities.CITY_BY_NAME['Osaka'][5] - 135.5) < 1e-9)

bad_send = [x['send'] for x in new69 if latpeed.parse_city_text(x['send']) != (x['send'], True)]
bad_ja = [x['ja'] for x in new69 if latpeed.parse_city_text(x['ja']) != (x['send'], True)]
check('A9 새 69곳 send 이름 전수 매칭', not bad_send, bad_send[:6])
check('A10 새 69곳 ja 표시 이름 전수 매칭', not bad_ja, bad_ja[:6])

spot = {
    'Washington, D.C.': 'Washington, D.C.', 'Washington DC': 'Washington, D.C.', 'washington, d.c.': 'Washington, D.C.',
    'Washington D.C.': 'Washington, D.C.', 'New York': '뉴욕', 'Los Angeles': '로스앤젤레스', 'London': '런던', 'Tokyo': '도쿄',
    'Osaka': 'Osaka', '오사카': 'Osaka', '大阪': 'Osaka', '서울': '서울', '부산': '부산', '수원': '수원',
}
spot_res = {k: latpeed.parse_city_text(k) for k in spot}
check('A11 주요 도시 매핑(쉼표 포함 Washington, D.C. 그대로)', all(spot_res[k] == (spot[k], True) for k in spot),
      {k: v for k, v in spot_res.items() if v != (spot[k], True)})
check('A12 Washington, D.C. = 102번(America/New_York, -77.04)',
      cities.CITY_BY_NAME['Washington, D.C.'][0] == 102 and cities.CITY_BY_NAME['Washington, D.C.'][4] == 'America/New_York'
      and abs(cities.CITY_BY_NAME['Washington, D.C.'][5] + 77.04) < 1e-9)

unknowns = ['Atlantis', '999', 'Atlantis, Nowhere', 'Xanadu', 'Faketown', 'Narnia', '12345']
unk_res = {u: latpeed.parse_city_text(u) for u in unknowns}
check('A13 모르는 도시 = (None, False) — 서울 fallback 없음', all(v == (None, False) for v in unk_res.values()), unk_res)
check('A14 "”/빈 문자열 = (None, False)', latpeed.parse_city_text('') == (None, False) and latpeed.parse_city_text(None) == (None, False))
check('A15 Atlanta(새 도시) ≠ Atlantis(모름)', latpeed.parse_city_text('Atlanta') == ('Atlanta', True) and latpeed.parse_city_text('Atlantis') == (None, False))

# ---------------------------------------------------------------- B. /api/drafts
section('B. POST /api/drafts (결제 전 검증)')
app = appmod.create_app()


class StubWorker:
    def __init__(self):
        self.calls = []

    def enqueue(self, token):
        self.calls.append(token)


WKR = StubWorker()
appmod.set_worker(WKR)
client = app.test_client()

BASE_BODY = {
    'productId': 'newyear_990', 'topic': 'newyear', 'name': '', 'birth': {'y': 1995, 'm': 9, 'd': 5},
    'lunar': False, 'leap': False, 'time': '02:30', 'unknownTime': False, 'city': '서울', 'lang': 'ja',
    'gender': 'female', 'babyStatus': None, 'worries': [],
}


def post_draft(**kw):
    body = dict(BASE_BODY); body.update(kw)
    return client.post('/api/drafts', json=body)


def draft_payload(code):
    row = db.get_draft(code)
    return json.loads(row['payload_json']) if row else None


fail = []
for i in cities.NYC_IDS:
    name = cities.CITY_NAMES[i]
    r = post_draft(city=name)
    j = r.get_json() or {}
    if r.status_code != 200 or not j.get('code'):
        fail.append((i, name, r.status_code, j)); continue
    p = draft_payload(j['code'])
    if not p or p.get('city') != name:
        fail.append((i, name, 'stored', p and p.get('city')))
check('B1 #nyC 111곳 data-c 그대로 /api/drafts 통과 + 저장 도시 일치', not fail, fail[:5])

fail = []
for n in OLD_NAMES:
    r = post_draft(city=n)
    j = r.get_json() or {}
    p = draft_payload(j.get('code')) if r.status_code == 200 else None
    if r.status_code != 200 or not p or p.get('city') != n:
        fail.append((n, r.status_code))
check('B2 기존 한국 73곳(42+31) 전수 통과', not fail, fail[:5])

r = post_draft(city='Osaka'); p = draft_payload(r.get_json()['code'])
check('B3 Osaka → city "Osaka" 저장(도쿄 아님)', r.status_code == 200 and p['city'] == 'Osaka' and p.get('lang') == 'ja', p['city'])
r = post_draft(city='Washington, D.C.', lang='en'); j = r.get_json(); p = draft_payload(j['code']) if j.get('code') else None
check('B4 Washington, D.C. → 통과·그대로 저장', r.status_code == 200 and p and p['city'] == 'Washington, D.C.' and p['lang'] == 'en',
      (r.status_code, p and p.get('city')))

for bad_city in ('Atlantis', '999'):
    r = post_draft(city=bad_city); j = r.get_json() or {}
    check(f'B5 모르는 도시 "{bad_city}" → 422 INVALID_CITY', r.status_code == 422 and (j.get('error') or {}).get('code') == 'INVALID_CITY',
          (r.status_code, j))
r = post_draft(city='Atlantis'); check('B6 차단 시 풀이 번호 미발급', not (r.get_json() or {}).get('code'))

for lg in ('ko', 'ja', 'en'):
    r = post_draft(lang=lg); j = r.get_json()
    row = db.get_draft(j['code']) if j.get('code') else None
    p = draft_payload(j['code']) if row else {}
    check(f'B7 lang="{lg}" → payload·draft_codes.lang 저장', r.status_code == 200 and row and row['lang'] == lg and p.get('lang') == lg,
          (r.status_code, row and row['lang']))
r = post_draft(lang='fr'); j = r.get_json() or {}
check('B8 lang="fr" → 400 LANG_INVALID', r.status_code == 400 and (j.get('error') or {}).get('code') == 'LANG_INVALID', (r.status_code, j))
body = dict(BASE_BODY); body.pop('lang'); r = client.post('/api/drafts', json=body); j = r.get_json()
row = db.get_draft(j['code']) if j.get('code') else None
check('B9 lang 없음 → 기본 ko', r.status_code == 200 and row and row['lang'] == 'ko', (r.status_code, row and row['lang']))
body = dict(BASE_BODY); body.pop('city'); r = client.post('/api/drafts', json=body); j = r.get_json()
p = draft_payload(j['code']) if j.get('code') else None
check('B10 city 없음 → 기존 한국 화면 호환 기본 서울', r.status_code == 200 and p and p['city'] == '서울', (r.status_code, p and p.get('city')))

# ---------------------------------------------------------------- C. DB 컬럼·마이그레이션
section('C. DB 컬럼(orders.lang · hold_reason · draft_codes.lang) · 기존 DB 마이그레이션')
c = sqlite3.connect(db.db_path())
o_cols = {r[1]: r for r in c.execute('PRAGMA table_info(orders)').fetchall()}
d_cols = {r[1]: r for r in c.execute('PRAGMA table_info(draft_codes)').fetchall()}
c.close()
check('C1 orders.lang NOT NULL DEFAULT ko', 'lang' in o_cols and o_cols['lang'][3] == 1 and o_cols['lang'][4] == "'ko'", o_cols.get('lang'))
check('C2 orders.hold_reason TEXT', 'hold_reason' in o_cols)
check('C3 draft_codes.lang NOT NULL DEFAULT ko', 'lang' in d_cols and d_cols['lang'][3] == 1 and d_cols['lang'][4] == "'ko'", d_cols.get('lang'))

# 기존(패치 전) 모양의 DB 파일 → init_db 가 컬럼을 자동으로 붙이는지
old_db = TMP / 'old_schema.db'
c = sqlite3.connect(old_db)
c.executescript('''
CREATE TABLE orders (id INTEGER PRIMARY KEY AUTOINCREMENT, order_token TEXT NOT NULL UNIQUE, payment_id TEXT NOT NULL UNIQUE,
  idempotency_key TEXT NOT NULL UNIQUE, payload_hash TEXT NOT NULL, product_id TEXT NOT NULL, product_name TEXT NOT NULL,
  amount INTEGER NOT NULL, currency TEXT NOT NULL DEFAULT 'KRW', status TEXT NOT NULL DEFAULT 'pending', requested_pay_method TEXT NOT NULL,
  topic TEXT, entry_channel TEXT NOT NULL DEFAULT 'unknown', birth_json TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  questions_json TEXT NOT NULL DEFAULT '[]', deliverable_type TEXT NOT NULL DEFAULT 'pdf', pdf_status TEXT NOT NULL DEFAULT 'none',
  screen_status TEXT NOT NULL DEFAULT 'none');
CREATE TABLE draft_codes (code TEXT PRIMARY KEY, payload_json TEXT NOT NULL, product_id TEXT NOT NULL, created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL, used_at TEXT, order_token TEXT);
INSERT INTO orders(order_token,payment_id,idempotency_key,payload_hash,product_id,product_name,amount,requested_pay_method,birth_json,created_at,updated_at)
  VALUES('t1','p1','k1','h1','topic_990','x',990,'card','{}','2026-12-27T00:00:00+00:00','2026-12-27T00:00:00+00:00');
INSERT INTO draft_codes(code,payload_json,product_id,created_at,expires_at) VALUES('ABCD2345','{}','topic_990','2026-12-27T00:00:00+00:00','2026-12-28T00:00:00+00:00');
''')
c.commit(); c.close()
prev = db._DB_PATH
db.init_db(str(old_db))
c = sqlite3.connect(str(old_db)); c.row_factory = sqlite3.Row
o_cols2 = {r[1] for r in c.execute('PRAGMA table_info(orders)').fetchall()}
d_cols2 = {r[1] for r in c.execute('PRAGMA table_info(draft_codes)').fetchall()}
row_old = dict(c.execute("SELECT lang, hold_reason FROM orders WHERE order_token='t1'").fetchone())
row_dr = dict(c.execute("SELECT lang FROM draft_codes WHERE code='ABCD2345'").fetchone())
c.close()
check('C4 기존 DB 에 lang·hold_reason 자동 ALTER + 기존 행 lang=ko', 'lang' in o_cols2 and 'hold_reason' in o_cols2
      and 'lang' in d_cols2 and row_old['lang'] == 'ko' and row_old['hold_reason'] is None and row_dr['lang'] == 'ko',
      (row_old, row_dr))
db.init_db(prev)  # 원래 테스트 DB 로 복귀

# ---------------------------------------------------------------- D. 웹훅 경로(결제 후)
section('D. 래피드 웹훅 — 정상 도시 · 모르는 도시 HOLD · 직접 설문 경로')


def wh_draft(code, amount=2990, pid=None):
    pid = pid or ('pay-' + uuid.uuid4().hex[:12])
    payload = {'type': 'NORMAL_PAYMENT', 'payment': {
        'id': pid, 'paymentId': pid, 'status': 'SUCCESS', 'amount': amount,
        'email': 'buyer@example.com', 'method': 'card',
        'forms': [{'question': '풀이 번호', 'answer': code}]}}
    r = client.post(f'/api/latpeed/webhook?secret={SECRET}', json=payload)
    return r, last_order()


def wh_direct(forms, amount=2990, pid=None):
    pid = pid or ('pay-' + uuid.uuid4().hex[:12])
    payload = {'type': 'NORMAL_PAYMENT', 'payment': {
        'id': pid, 'paymentId': pid, 'status': 'SUCCESS', 'amount': amount,
        'email': 'buyer@example.com', 'method': 'card', 'forms': forms}}
    r = client.post(f'/api/latpeed/webhook?secret={SECRET}', json=payload)
    return r, last_order()


# D1. 초안 경로 — Osaka + lang ja
WKR.calls.clear()
r = post_draft(city='Osaka', lang='ja'); code = (r.get_json() or {}).get('code')
r, o = wh_draft(code)
ev = [e['type'] for e in db.list_events(o['order_token'])]
check('D1 초안 경로 Osaka(ja): paid·lang ja·city Osaka·queued', r.status_code == 200 and o['status'] == 'paid' and o['lang'] == 'ja'
      and json.loads(o['birth_json'])['city'] == 'Osaka' and o['screen_status'] == 'queued' and o['hold_reason'] is None,
      (r.status_code, o['lang'], json.loads(o['birth_json'])['city'], o['screen_status']))
check('D2 정상 주문은 워커 큐에 들어감(1회)', o['order_token'] in WKR.calls and 'order_held_manual_review' not in ev, (len(WKR.calls), ev[:6]))

# D3. 초안 경로 — 도시 미매칭(패치 전/손상 초안 가정) → HOLD
WKR.calls.clear()
bad_payload = dict(BASE_BODY, city='Atlantis', lang='en'); bad_payload.pop('sensitiveConsentAt', None)
created = db.create_draft(bad_payload, 'newyear_990', ttl_hours=24, lang='en')
r, o = wh_draft(created['code'])
tok = o['order_token']; ev = [e['type'] for e in db.list_events(tok)]
check('D3 초안 경로 도시 미매칭 → paid 이지만 screen_status=hold·hold_reason', r.status_code == 200 and o['status'] == 'paid'
      and o['screen_status'] == 'hold' and o['hold_reason'] == 'CITY_UNRECOGNIZED' and json.loads(o['birth_json'])['city'] == 'Atlantis',
      (r.status_code, o['screen_status'], o['hold_reason']))
check('D4 HOLD 는 워커 큐에 안 들어감 + 운영 이벤트 기록', len(WKR.calls) == 0 and 'order_held_manual_review' in ev, (WKR.calls, ev[:8]))
r = client.get(f'/api/orders/{tok}/screen'); j = r.get_json() or {}
check('D5 HOLD 주문 화면 API → 409 CITY_HOLD', r.status_code == 409 and (j.get('error') or {}).get('code') == 'CITY_HOLD', (r.status_code, j))
r = client.post(f'/api/orders/{tok}/retry'); j = r.get_json() or {}
check('D6 HOLD 주문 재시도 → 409 CITY_HOLD(우회 불가)', r.status_code == 409 and (j.get('error') or {}).get('code') == 'CITY_HOLD', (r.status_code, j))
r = client.post(f'/api/orders/{tok}/regenerate', json={}); j = r.get_json() or {}
check('D7 HOLD 주문 무료 재생성 → 409 CITY_HOLD', r.status_code == 409 and (j.get('error') or {}).get('code') == 'CITY_HOLD', (r.status_code, j))
r = client.get(f'/report/{tok}'); body = r.get_data(as_text=True)
check('D8 재열람 페이지 → 보류 안내(직접 확인) 200', r.status_code == 200 and '직접 확인하고 있어요' in body, r.status_code)
r = client.get(f'/report/{tok}/screen'); body = r.get_data(as_text=True)
check('D9 화면 페이지 → 409 도시 확인 안내', r.status_code == 409 and '도시 정보를 확인하고 있어요' in body, r.status_code)
r = client.get(f'/api/latpeed/result?code={created["code"]}'); j = r.get_json() or {}
check('D10 풀이 번호 조회 → state pending_review + 안내', r.status_code == 200 and j.get('state') == 'pending_review' and '도시 정보를 확인하고 있어요' in (j.get('message') or ''),
      (r.status_code, j.get('state'), (j.get('message') or '')[:60]))
o2 = db.get_by_token(tok)
check('D11 지갑 기록(결제 통계) 은 paid 유지 · 잠금 유지', o2['status'] == 'paid' and o2['screen_status'] == 'hold')

# D12. 초안 경로 PDF 상품(topic_9900 9,900) 도시 미매칭 → pdf_status hold
WKR.calls.clear()
pdf_body = {'productId': 'topic_9900', 'topic': 'wealth', 'name': '', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'lunar': False, 'leap': False,
            'time': '14:30', 'unknownTime': False, 'city': 'Atlantis', 'lang': 'ko', 'gender': 'female', 'statusLabel': '직장에서 월급 받아요',
            'worries': ['모으기 좋은 때가 궁금해요']}
created_p = db.create_draft(pdf_body, 'topic_9900', ttl_hours=24, lang='ko')
r, o = wh_draft(created_p['code'], amount=9900)
check('D12 PDF 상품 도시 미매칭 → pdf_status=hold · 큐 0', r.status_code == 200 and o['pdf_status'] == 'hold' and o['hold_reason'] == 'CITY_UNRECOGNIZED'
      and len(WKR.calls) == 0, (r.status_code, o['pdf_status'], o['hold_reason']))

# D13. 직접 설문 경로 — Washington, D.C.
WKR.calls.clear()
forms = [
    {'question': '생년월일', 'answer': '1995-09-05'},
    {'question': '태어난 시각', 'answer': '오후 2:30'},
    {'question': '태어난 도시', 'answer': 'Washington, D.C.'},
    {'question': '성별', 'answer': '여성'},
]
r, o = wh_direct(forms)
check('D13 직접 설문 도시 "Washington, D.C." → paid·queued·city 그대로', r.status_code == 200 and o['status'] == 'paid'
      and o['screen_status'] == 'queued' and json.loads(o['birth_json'])['city'] == 'Washington, D.C.' and o['hold_reason'] is None,
      (r.status_code, o and o['screen_status'], o and json.loads(o['birth_json']).get('city')))

# D14. 직접 설문 — 모르는 도시 → HOLD
WKR.calls.clear()
forms_bad = [dict(f) for f in forms]; forms_bad[2]['answer'] = 'Atlantis'
r, o = wh_direct(forms_bad); tok2 = o['order_token']; ev2 = [e['type'] for e in db.list_events(tok2)]
check('D14 직접 설문 도시 "Atlantis" → HOLD(자동 계산 금지)·큐 0·알림 이벤트', r.status_code == 200 and o['status'] == 'paid'
      and o['screen_status'] == 'hold' and o['hold_reason'] == 'CITY_UNRECOGNIZED' and len(WKR.calls) == 0
      and 'order_held_manual_review' in ev2, (r.status_code, o['screen_status'], o['hold_reason'], WKR.calls))

# D15. 직접 설문 — 도시 질문 없음(기존 한국 설문 호환) → 서울
WKR.calls.clear()
forms_nocity = [f for f in forms if f['question'] != '태어난 도시']
r, o = wh_direct(forms_nocity)
check('D15 직접 설문 도시 질문 없음 → 기존대로 서울·queued', r.status_code == 200 and o['status'] == 'paid' and o['screen_status'] == 'queued'
      and json.loads(o['birth_json'])['city'] == '서울' and o['hold_reason'] is None,
      (r.status_code, o and o['screen_status'], o and json.loads(o['birth_json']).get('city')))

# D16. 중복 웹훅(멱등) — HOLD 주문 재전송은 새 주문/알림 없음
cnt_before = sqlite3.connect(db.db_path()).execute('SELECT COUNT(*) FROM orders').fetchone()[0]
pid_dup = 'pay-dup-' + uuid.uuid4().hex[:8]
r1, o_first = wh_direct(forms_bad, pid=pid_dup)
WKR.calls.clear()
r, o_dup = wh_direct(forms_bad, pid=pid_dup)
cnt_after = sqlite3.connect(db.db_path()).execute('SELECT COUNT(*) FROM orders').fetchone()[0]
check('D16 같은 결제 재전송 → 중복 주문 0 · 큐 0', r1.status_code == 200 and r.status_code == 200 and cnt_after == cnt_before + 1
      and o_dup['order_token'] == o_first['order_token'] and len(WKR.calls) == 0, (cnt_before, cnt_after))

# ---------------------------------------------------------------- E. mail_refund_ja_en.json
section('E. mail_refund_ja_en.json 키 점검 · footer1 안전 처리 · refund s9/s10')
m = json.loads((INPUTS / 'mail_refund_ja_en.json').read_text(encoding='utf-8'))
ja = m['ja']; en = m['en']
check('E1 파일 md5 814d1ab5… · ja/en 각 59키 · 키 완전 일치', hashlib.md5((INPUTS / 'mail_refund_ja_en.json').read_bytes()).hexdigest() == '814d1ab5d9bc3e3646cf678bb0648568'
      and len(ja) == 59 and len(en) == 59 and set(ja) == set(en), (len(ja), len(en)))
ph = re.compile(r'\{([a-zA-Z0-9_]+)\}')
pdiff = [k for k in ja if set(ph.findall(str(ja[k]))) != set(ph.findall(str(en.get(k, ''))))]
check('E2 자리표시자 ja/en 일치', not pdiff, pdiff[:5])
check('E3 ja/en 값에 한글([가-힣]) 0건', mail_i18n.korean_leaks('ja') == [] and mail_i18n.korean_leaks('en') == [],
      mail_i18n.korean_leaks('ja')[:3] + mail_i18n.korean_leaks('en')[:3])
check('E4 ny_screen.footer1 키 부재(ja/en)', ('ny_screen.footer1' not in ja) and ('ny_screen.footer1' not in en)
      and not mail_i18n.has('ja', 'ny_screen.footer1') and not mail_i18n.has('en', 'ny_screen.footer1'))
check('E5 footer1 안전 처리: .get → "" (오류 0 · 한국어 누출 0)', mail_i18n.ny_screen_footer1('ja') == '' and mail_i18n.ny_screen_footer1('en') == ''
      and mail_i18n.t('ja', 'ny_screen.footer1', '') == '' and mail_i18n.t('ja', 'ny_screen.footer1') is None
      and mail_i18n.ny_screen_footer1('ko') == '')
check('E6 ny_screen.footer2 · name_suffix · h · title 존재', all(mail_i18n.has(lg, k) for lg in ('ja', 'en') for k in
      ('ny_screen.footer2', 'ny_screen.name_suffix', 'ny_screen.h', 'ny_screen.title')))
check('E7 refund.s9 / s10 = 제목(.h2)만, 본문 키 없음', all(mail_i18n.has(lg, 'refund.s9.h2') and mail_i18n.has(lg, 'refund.s10.h2')
      and not mail_i18n.has(lg, 'refund.s9.p1') and not mail_i18n.has(lg, 'refund.s10.p1') for lg in ('ja', 'en'))
      and mail_i18n.title_only_keys('ja') == ['refund.s9.h2', 'refund.s10.h2'] and mail_i18n.title_only_keys('en') == ['refund.s9.h2', 'refund.s10.h2'])
check('E8 fmt — {name}·{retention_days} 치환, 모르는 자리표시자는 그대로',
      mail_i18n.fmt('ja', 'email.text.greet', name='花子') == '花子様、八字結です。'
      and mail_i18n.fmt('en', 'email.text.greet.noname') == 'Hello, this is Paljagyeol.'
      and mail_i18n.fmt('en', 'ny_screen.footer2', retention_days=30, extra='x') == 'You can come back to this page with your link for 30 days.'
      and mail_i18n.fmt('ja', 'email.text.greet') == '{name}様、八字結です。')
check('E9 ko 요청은 default(문자열 없음) — 한국어 문구는 기존 코드/템플릿 그대로', mail_i18n.t('ko', 'email.text.greet') is None
      and mail_i18n.fmt('ko', 'email.text.greet', default='X', name='a') == 'X' and not mail_i18n.supports('ko'))

# ---------------------------------------------------------------- F. lang 전달 · index 경로
section('F. lang 전달 · 사이트 index 경로 · _newyear_birth_arg')
check('F1 site_index_path_for: ko=SITE_INDEX_PATH · ja/en 같은 폴더 index.ja/en.html',
      config.site_index_path_for('ko') == config.SITE_INDEX_PATH
      and config.site_index_path_for('ja') == config.SITE_INDEX_PATH.parent / 'index.ja.html'
      and config.site_index_path_for('en') == config.SITE_INDEX_PATH.parent / 'index.en.html'
      and config.site_index_path_for('fr') == config.SITE_INDEX_PATH)
os.environ['SITE_INDEX_PATH_JA'] = str(W / 'build' / 'v31_ja.html')
check('F2 env SITE_INDEX_PATH_JA 우선', config.site_index_path_for('ja') == (W / 'build' / 'v31_ja.html').resolve())
del os.environ['SITE_INDEX_PATH_JA']
arg = pdfgen._newyear_birth_arg({'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'calendar': 'solar', 'city': 'Osaka'})
arg_nocity = pdfgen._newyear_birth_arg({'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'calendar': 'solar'})
check('F3 _newyear_birth_arg 에 city 전달(빈 값이면 None)', arg.get('city') == 'Osaka' and arg.get('time') == '오후 11:30' and arg_nocity.get('city') is None,
      (arg.get('city'), arg.get('time'), arg_nocity.get('city')))
check('F4 NEWYEAR_EXTRACT_JS 가 #nyC·data-c 를 쓴다', "q('nyC')" in pdfgen.NEWYEAR_EXTRACT_JS and "getAttribute('data-c')" in pdfgen.NEWYEAR_EXTRACT_JS
      and '도시 정보가 없어' in pdfgen.NEWYEAR_EXTRACT_JS and '고른 도시를 화면에서 찾지 못했어요' in pdfgen.NEWYEAR_EXTRACT_JS)
check('F5 _screen_newyear 가 order.lang 으로 index 선택', 'site_index_path_for(lang)' in (OUT / 'checkout' / 'pdfgen.py').read_text(encoding='utf-8'))

# ---------------------------------------------------------------- 요약
passed = sum(1 for r in RESULTS if r['ok']); failed = [r for r in RESULTS if not r['ok']]
summary = {'time': '2026-12-27', 'sandbox': 'out/checkout (사본)', 'passed': passed, 'failed': len(failed),
           'results': RESULTS}
(QA / 'unit_tests.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
print('\n==== %d PASS / %d FAIL ====' % (passed, len(failed)), flush=True)
for r in failed:
    print('FAILED:', r['name'], '—', r['detail'], flush=True)
sys.exit(1 if failed else 0)
