# -*- coding: utf-8 -*-
"""KO 회귀 렌더 — 라이브(base/live/checkout) vs 순수 KO 30일 패치(out/checkout).

실행: python3 render_ko_split.py live | patched
- 라이브 모드: 가상 주문 시드(qa/renders/ko_order_seed.json)를 만들고 라이브 코드로 렌더 → qa/renders/live_ko_outputs.json
- 패치 모드: 같은 시드로 패치 코드 렌더 → qa/renders/patched_ko_outputs.json
- 전부 로컬 사본 · 임시 SQLite · Flask test client · 라이브 호출 0 · 개인정보 0(example.invalid)
"""
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
import tempfile
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/ko-30d-split-2026-12-27')
REN = W / 'qa' / 'renders'
REN.mkdir(parents=True, exist_ok=True)
WHICH = sys.argv[1]
assert WHICH in ('live', 'patched')
ROOT = (W / 'base' / 'live') if WHICH == 'live' else (W / 'out')

TMP = pathlib.Path(tempfile.mkdtemp(prefix=f'ko30-{WHICH}-'))
os.environ.update({
    'CHECKOUT_DATA_DIR': str(TMP / 'data'),
    'CHECKOUT_BACKUP_DIR': str(TMP / 'backups'),
    'PUBLIC_BASE_URL': 'https://api.paljagyeol.com',
    'ENABLE_MOCK_CHECKOUT_UI': 'false',
    'REPORT_RETENTION_DAYS': '30',
    'EMAIL_PROVIDER': 'sink',
    'EMAIL_SINK_DIR': str(TMP / 'sink'),
    'SITE_INDEX_PATH': str(W / 'inputs' / 'live_site' / 'index.html'),
    'PORTONE_MODE': 'mock',
    'LATPEED_WEBHOOK_SECRET': 'test-ko30',
})
sys.path.insert(0, str(ROOT))
from checkout import app as appmod, db  # noqa: E402

app = appmod.create_app()
c = app.test_client()

NOW = datetime(2026, 12, 27, 8, 30, 0, tzinfo=timezone.utc)


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


STUB_SCREEN = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': 'stub',
                          'data': {'html': '<div>stub</div>', 'css': '', 'check': {}}}, ensure_ascii=False)
ko_birth = {'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'unknownTime': False,
            'calendar': 'solar', 'leap': False, 'city': '서울', 'gender': 'female'}

KO_SPECS = {
    'order': dict(token='VRTKO20261227REPORT000001', paid_at=NOW, status='paid', screen_status='ready',
                  screen_json=STUB_SCREEN, product_name='2027 신년운세 (화면으로 보기)', amount=2990, currency='KRW',
                  product_id='newyear_990', email_status='none'),
    'expired': dict(token='VRTKO20261227EXPIRED000001', paid_at=NOW - timedelta(days=40), status='paid',
                    screen_status='ready', screen_json=STUB_SCREEN, product_name='2027 신년운세 (화면으로 보기)',
                    amount=2990, currency='KRW', product_id='newyear_990', email_status='none'),
    'refunded': dict(token='VRTKO20261227REFUNDED00001', paid_at=NOW, status='refunded', screen_status='ready',
                     screen_json=STUB_SCREEN, product_name='2027 신년운세 (화면으로 보기)', amount=2990,
                     currency='KRW', product_id='newyear_990', email_status='none', refunded_at=iso(NOW),
                     refund_reason='가상 환불 테스트'),
    'pending': dict(token='VRTKO20261227PENDING000001', paid_at=NOW, status='pending', product_name='2027 신년운세 (화면으로 보기)',
                    amount=2990, currency='KRW', product_id='newyear_990', email_status='none', paid_at_none=True),
    'failed': dict(token='VRTKO20261227FAILED0000001', paid_at=NOW, status='failed', product_name='2027 신년운세 (화면으로 보기)',
                   amount=2990, currency='KRW', product_id='newyear_990', email_status='none', fail_code='CARD_DECLINED',
                   fail_reason='가상 실패'),
    'cancelled': dict(token='VRTKO20261227CANCELLED0001', paid_at=NOW, status='cancelled', product_name='2027 신년운세 (화면으로 보기)',
                      amount=2990, currency='KRW', product_id='newyear_990', email_status='none'),
    'hold_review': dict(token='VRTKO20261227HOLDREVIEW001', paid_at=NOW, status='paid', product_name='상세 풀이 (한 주제 · PDF)',
                        amount=19800, currency='KRW', product_id='topic_19800', email_status='pending_review',
                        deliverable_type='pdf', screen_status='none'),
    'screen_failed': dict(token='VRTKO20261227SCREENFAIL001', paid_at=NOW, status='paid', product_name='2027 신년운세 (화면으로 보기)',
                          amount=2990, currency='KRW', product_id='newyear_990', email_status='none',
                          screen_status='failed', screen_error='stub fail'),
    'opened': dict(token='VRTKO20261227OPENED000001', paid_at=NOW, status='paid', screen_status='ready',
                   screen_json=STUB_SCREEN, product_name='2027 신년운세 (화면으로 보기)', amount=2990, currency='KRW',
                   product_id='newyear_990', email_status='none', first_opened_at=iso(NOW)),
}

SEED_PATH = REN / 'ko_order_seed.json'
if WHICH == 'live':
    ko_seed_rows = {}
    for key, sp in KO_SPECS.items():
        fields = {
            'order_token': sp['token'], 'payment_id': 'PAY-' + sp['token'], 'idempotency_key': 'IDEM-PAY-' + sp['token'],
            'payload_hash': 'VIRTUAL-PAY-' + sp['token'], 'product_id': sp['product_id'],
            'product_name': sp['product_name'], 'amount': sp['amount'], 'currency': sp['currency'],
            'status': sp['status'], 'requested_pay_method': 'card', 'paid_method': 'card', 'topic': 'newyear',
            'customer_name': '테스트', 'birth_json': json.dumps(ko_birth, ensure_ascii=False),
            'deliverable_type': sp.get('deliverable_type', 'screen'), 'screen_status': sp.get('screen_status', 'none'),
            'screen_json': sp.get('screen_json'), 'email_to': 'test@example.invalid', 'email_status': sp['email_status'],
            'created_at': iso(sp['paid_at']), 'updated_at': iso(sp['paid_at']),
            'paid_at': None if sp.get('paid_at_none') else iso(sp['paid_at']), 'entry_channel': 'unknown',
        }
        for opt in ('refunded_at', 'refund_reason', 'fail_code', 'fail_reason', 'screen_error', 'first_opened_at'):
            if sp.get(opt) is not None:
                fields[opt] = sp[opt]
        ko_seed_rows[key] = fields
    SEED_PATH.write_text(json.dumps(ko_seed_rows, ensure_ascii=False), encoding='utf-8')
else:
    ko_seed_rows = json.loads(SEED_PATH.read_text(encoding='utf-8'))

for fields in ko_seed_rows.values():
    db.create_order(fields)

out = {}
status = {}


def grab(key, r):
    status[key] = r.status_code
    return r.get_data(as_text=True)


for key, sp in KO_SPECS.items():
    out[f'report::{key}'] = grab(f'report::{key}', c.get(f'/report/{sp["token"]}'))
out['api_order'] = grab('api_order', c.get(f'/api/orders/{KO_SPECS["order"]["token"]}'))
out['api_expired'] = grab('api_expired', c.get(f'/api/orders/{KO_SPECS["expired"]["token"]}'))
out['api_screen_expired'] = grab('api_screen_expired', c.get(f'/api/orders/{KO_SPECS["expired"]["token"]}/screen'))
out['api_screen_refunded'] = grab('api_screen_refunded', c.get(f'/api/orders/{KO_SPECS["refunded"]["token"]}/screen'))
out['api_lookup_expired'] = grab('api_lookup_expired', c.post('/api/orders/lookup', json={
    'code': 'ABCD2345', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'payMethod': 'card'}))
out['404'] = grab('404', c.get('/report/VIRTUAL-NOT-FOUND'))
out['404_handler'] = grab('404_handler', c.get('/no-such-page'))
out['screen::order'] = grab('screen::order', c.get(f'/report/{KO_SPECS["order"]["token"]}/screen'))
out['expired_screen::expired'] = grab('expired_screen::expired', c.get(f'/report/{KO_SPECS["expired"]["token"]}/screen'))
out['refunded_screen::refunded'] = grab('refunded_screen::refunded', c.get(f'/report/{KO_SPECS["refunded"]["token"]}/screen'))
out['__status__'] = json.dumps(status, ensure_ascii=False)

dst = REN / f'{WHICH}_ko_outputs.json'
dst.write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print(WHICH, 'outputs', {k: len(v) for k, v in out.items()})
