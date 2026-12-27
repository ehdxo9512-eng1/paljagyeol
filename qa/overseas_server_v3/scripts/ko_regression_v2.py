# -*- coding: utf-8 -*-
"""KO 회귀 대조용 — v2 사본(base/v2/checkout)으로 같은 가상 주문을 렌더한다.

render_virtual_order.py 가 저장한 qa/renders/ko_order_seed.json 을 읽어
v2 앱에서 화면·만료·404·API·메일을 그대로 뽑아 qa/renders/v2_ko_outputs.json 에 쓴다.
"""
import json
import os
import pathlib
import sys
import tempfile

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
REN = W / 'qa' / 'renders'
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov3-v2ko-'))
os.environ.update({
    'CHECKOUT_DATA_DIR': str(TMP / 'data'),
    'CHECKOUT_BACKUP_DIR': str(TMP / 'backups'),
    'PUBLIC_BASE_URL': 'https://api.paljagyeol.com',
    'ENABLE_MOCK_CHECKOUT_UI': 'false',
    'REPORT_RETENTION_DAYS': '30',
    'EMAIL_PROVIDER': 'sink',
    'EMAIL_SINK_DIR': str(TMP / 'sink'),
    'SITE_INDEX_PATH': str(W / 'build' / 'index.live_a03f802e.html'),
})
sys.path.insert(0, str(W / 'base' / 'v2'))
from checkout import app as appmod, db, delivery  # noqa: E402

seed = json.loads((REN / 'ko_order_seed.json').read_text(encoding='utf-8'))
app = appmod.create_app()
for key in ('order', 'expired', 'refunded'):
    db.create_order(seed[key])
c = app.test_client()
ko_tok = seed['order']['order_token']
ko_etok = seed['expired']['order_token']
ko_rtok = seed['refunded']['order_token']
ko = db.get_by_token(ko_tok)
ko_msg = delivery.build_message(ko)
out = {
    'screen': c.get(f'/report/{ko_tok}/screen').get_data(as_text=True),
    'report': c.get(f'/report/{ko_tok}').get_data(as_text=True),
    'expired': c.get(f'/report/{ko_etok}').get_data(as_text=True),
    'expired_screen': c.get(f'/report/{ko_etok}/screen').get_data(as_text=True),
    'refunded_screen': c.get(f'/report/{ko_rtok}/screen').get_data(as_text=True),
    'refunded_report': c.get(f'/report/{ko_rtok}').get_data(as_text=True),
    '404': c.get('/report/VIRTUAL-NOT-FOUND').get_data(as_text=True),
    '404_handler': c.get('/no-such-page').get_data(as_text=True),
    'api_order': c.get(f'/api/orders/{ko_tok}').get_data(as_text=True),
    'api_expired': c.get(f'/api/orders/{ko_etok}').get_data(as_text=True),
    'api_screen_expired': c.get(f'/api/orders/{ko_etok}/screen').get_data(as_text=True),
    'api_screen_refunded': c.get(f'/api/orders/{ko_rtok}/screen').get_data(as_text=True),
    'api_lookup_expired': c.post('/api/orders/lookup', json={
        'code': 'ABCD2345', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'payMethod': 'card'}).get_data(as_text=True),
    'delivery_subject': ko_msg['subject'],
    'delivery_text': ko_msg['text'],
    'delivery_html': ko_msg['html'],
}
(REN / 'v2_ko_outputs.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print('v2 ko outputs:', {k: len(v) for k, v in out.items()})
