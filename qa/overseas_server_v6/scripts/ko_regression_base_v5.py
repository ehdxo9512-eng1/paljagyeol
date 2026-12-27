# -*- coding: utf-8 -*-
"""KO 회귀 대조용 — v5 사본(base/v5/checkout)으로 같은 가상 주문을 렌더한다.

render_virtual_order_v6.py 가 저장한 qa/renders/ko_order_seed.json 을 읽어
v5 앱에서 재열람·멈춤·만료·404·API·환불을 그대로 뽑아 qa/renders/v5_ko_outputs.json 에 쓴다.
(시드에 first_delivered_at 없음 — v5 스키마에 없는 컬럼이라 그대로 호환)
"""
import json
import os
import pathlib
import sys
import tempfile

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v6-2026-12-27')
REN = W / 'qa' / 'renders'
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov6-v5ko-'))
os.environ.update({
    'CHECKOUT_DATA_DIR': str(TMP / 'data'),
    'CHECKOUT_BACKUP_DIR': str(TMP / 'backups'),
    'PUBLIC_BASE_URL': 'https://api.paljagyeol.com',
    'ENABLE_MOCK_CHECKOUT_UI': 'false',
    'REPORT_RETENTION_DAYS': '30',
    'EMAIL_PROVIDER': 'sink',
    'EMAIL_SINK_DIR': str(TMP / 'sink'),
    'SITE_INDEX_PATH': str(W / 'build' / 'index.live_a03f802e.html'),
    'SITE_INDEX_PATH_JA': str(W / 'build' / 'v32_ja.html'),
    'SITE_INDEX_PATH_EN': str(W / 'build' / 'v32_en.html'),
})
sys.path.insert(0, str(W / 'base' / 'v5'))
from checkout import app as appmod, db  # noqa: E402

seed = json.loads((REN / 'ko_order_seed.json').read_text(encoding='utf-8'))
app = appmod.create_app()
for fields in seed.values():
    db.create_order(fields)
c = app.test_client()
out = {}
for key, fields in seed.items():
    out[f'report::{key}'] = c.get(f'/report/{fields["order_token"]}').get_data(as_text=True)
out['api_order'] = c.get(f'/api/orders/{seed["order"]["order_token"]}').get_data(as_text=True)
out['api_expired'] = c.get(f'/api/orders/{seed["expired"]["order_token"]}').get_data(as_text=True)
out['api_screen_expired'] = c.get(f'/api/orders/{seed["expired"]["order_token"]}/screen').get_data(as_text=True)
out['api_screen_refunded'] = c.get(f'/api/orders/{seed["refunded"]["order_token"]}/screen').get_data(as_text=True)
out['api_lookup_expired'] = c.post('/api/orders/lookup', json={
    'code': 'ABCD2345', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'payMethod': 'card'}).get_data(as_text=True)
out['404'] = c.get('/report/VIRTUAL-NOT-FOUND').get_data(as_text=True)
out['404_handler'] = c.get('/no-such-page').get_data(as_text=True)
out['refund_ko'] = c.get('/refund').get_data(as_text=True)
out['screen::order'] = c.get(f'/report/{seed["order"]["order_token"]}/screen').get_data(as_text=True)
out['expired_screen::expired'] = c.get(f'/report/{seed["expired"]["order_token"]}/screen').get_data(as_text=True)
out['refunded_screen::refunded'] = c.get(f'/report/{seed["refunded"]["order_token"]}/screen').get_data(as_text=True)
(REN / 'v5_ko_outputs.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print('v5 ko outputs:', {k: len(v) for k, v in out.items()})
