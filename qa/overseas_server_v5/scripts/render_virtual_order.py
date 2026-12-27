# -*- coding: utf-8 -*-
"""가상 주문(JA·EN) 재열람 report.html · 멈춤 report_hold.html 렌더 + KO 회귀 (2026-12-27 overseas_server_v5).

- 전부 로컬 사본(out/checkout) · 임시 SQLite · Flask test client · 라이브 호출 0.
- 가상 주문(개인정보 0 — example.invalid 메일 · 이름 テスト/Test · 생일 1990 샘플).
- v5: 해외 주문 payment_id 는 실제 형식 `lt-` + 16 hex = 19자 (latpeed.py 1682/1974행 · 라이브 9건 전부 19자).
      (v4 는 `PAY-` + token 29자 가상 번호라 390px 에서 주문번호가 두 줄로 꺾였다 — 실제 형식으로 바꿈.)
- 산출물:
    qa/renders/{lang}_report.html · {lang}_report_hold_city.html · {lang}_report_hold_review.html
    qa/renders/ko_order_seed.json · v4_ko_outputs.json · v5_ko_outputs.json
    qa/render_checks.json · qa/render_meta.json
"""
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v5-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'
REN = QA / 'renders'; REN.mkdir(parents=True, exist_ok=True)
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)

TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov5-virtual-'))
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
sys.path.insert(0, str(OUT))
from checkout import app as appmod, db, latpeed, mail_i18n  # noqa: E402

KO_RE = re.compile(r'[가-힣]')
app = appmod.create_app()
client = app.test_client()

JA_NAME = mail_i18n.t('ja', 'email.product_name.newyear_990', '')
EN_NAME = mail_i18n.t('en', 'email.product_name.newyear_990', '')

CASES = {
    'ja': {
        'tok_report': 'VRTJA20261227REPORT000001',
        'tok_city': 'VRTJA20261227HOLDCITY0001',
        'tok_review': 'VRTJA20261227HOLDREV00001',
        'name': 'テスト', 'product_name': JA_NAME,
        'amount': 680, 'currency': 'JPY', 'amount_text': '¥680',
        'birth': {'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'unknownTime': False,
                  'calendar': 'solar', 'leap': False, 'city': 'Osaka', 'gender': 'female'},
        'pid_report': 'lt-3f9a1c7e5b2d4806',
    },
    'en': {
        'tok_report': 'VRTEN20261227REPORT000001',
        'tok_city': 'VRTEN20261227HOLDCITY0001',
        'tok_review': 'VRTEN20261227HOLDREV00001',
        'name': 'Test', 'product_name': EN_NAME,
        'amount': 499, 'currency': 'USD', 'amount_text': '$4.99',
        'birth': {'y': 1990, 'm': 2, 'd': 4, 'time': '00:30', 'unknownTime': False,
                  'calendar': 'solar', 'leap': False, 'city': 'Washington, D.C.', 'gender': 'male'},
        'pid_report': 'lt-8c4d2e6f0a1b3579',
    },
}


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def lt_pid(token):
    """실제 latpeed payment_id 형식: 'lt-' + sha256[:16] (19자)."""
    return 'lt-' + hashlib.sha256(token.encode('utf-8')).hexdigest()[:16]


def seed_order(lang, token, amount, currency, name, birth, paid_at, product_name, payment_id=None, **extra):
    pid = payment_id or lt_pid(token)
    fields = {
        'order_token': token, 'payment_id': pid, 'idempotency_key': 'IDEM-' + pid,
        'payload_hash': 'VIRTUAL-' + pid, 'product_id': 'newyear_990',
        'product_name': product_name, 'amount': amount, 'currency': currency,
        'status': 'paid', 'requested_pay_method': 'card', 'paid_method': 'card', 'topic': 'newyear',
        'lang': lang, 'customer_name': name, 'birth_json': json.dumps(birth, ensure_ascii=False),
        'deliverable_type': 'screen', 'screen_status': 'none', 'email_to': 'test@example.invalid',
        'email_status': 'none', 'created_at': iso(paid_at), 'updated_at': iso(paid_at), 'paid_at': iso(paid_at),
        'entry_channel': 'unknown',
    }
    fields.update(extra)
    db.create_order(fields)
    return db.get_by_token(token)


def save(name, text):
    (REN / name).write_text(text, encoding='utf-8')


NOW = datetime.now(timezone.utc)
checks = {'meta': {'work': str(W), 'retention_days': 30, 'virtual': True,
                   'payment_id_format': 'lt- + 16 hex (19 chars) — latpeed.py 1682/1974'},
          'langs': {}, 'ko': {}, 'order_id_probe': {}}
render_meta = {}

STUB_SCREEN = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': 'stub',
                          'data': {'html': '<div>stub</div>', 'css': '', 'check': {}}}, ensure_ascii=False)

for lang, cdef in CASES.items():
    tok, ctok, rtok = cdef['tok_report'], cdef['tok_city'], cdef['tok_review']
    # 0) 주문번호 줄바꿈 측정용 — 실제 최대 길이 27자(pj- + 24 hex, mock 경로 app.py 700행) 도 같은 화면으로 렌더
    tok27 = 'VRT' + lang.upper() + '20261227ID27CHARS00001'
    pid27 = 'pj-' + hashlib.sha256(('pj27' + lang + tok27).encode('utf-8')).hexdigest()[:24]
    assert len(pid27) == 27
    seed_order(lang, tok27, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], screen_status='ready', screen_json=STUB_SCREEN,
               payment_id=pid27)
    r27 = client.get(f'/report/{tok27}')
    save(f'{lang}_report_oid27.html', r27.get_data(as_text=True))
    checks['order_id_probe'][f'{lang}_oid27'] = {'status': r27.status_code, 'payment_id': pid27,
                                                 'len': 27, 'bytes': len(r27.get_data(as_text=True))}

    # 1) 재열람 report.html — paid · screen ready (화면 제공) · 실제 형식 19자 lt- payment_id
    seed_order(lang, tok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], payment_id=cdef['pid_report'], screen_status='ready', screen_json=STUB_SCREEN)
    r_rep = client.get(f'/report/{tok}')
    rep_html = r_rep.get_data(as_text=True)
    save(f'{lang}_report.html', rep_html)
    # 2) 멈춤 report_hold.html — 도시 보류(city hold · 수동 확인)
    seed_order(lang, ctok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], screen_status='hold', hold_reason=latpeed.CITY_HOLD_REASON)
    r_city = client.get(f'/report/{ctok}')
    city_html = r_city.get_data(as_text=True)
    save(f'{lang}_report_hold_city.html', city_html)
    # 3) 멈춤 report_hold.html — 한 권씩 확인 중(pending_review 보류)
    seed_order(lang, rtok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], product_id='topic_9900', email_status='pending_review',
               screen_status='none', deliverable_type='pdf')
    r_rev = client.get(f'/report/{rtok}')
    rev_html = r_rev.get_data(as_text=True)
    save(f'{lang}_report_hold_review.html', rev_html)

    def hangul(s):
        return len(KO_RE.findall(s))

    checks['langs'][lang] = {
        'tokens': {'report': tok, 'hold_city': ctok, 'hold_review': rtok, 'oid27': tok27},
        'report_payment_id': cdef['pid_report'],
        'product_name': cdef['product_name'], 'amount_text': cdef['amount_text'],
        'report_status': r_rep.status_code, 'report_bytes': len(rep_html), 'report_hangul': hangul(rep_html),
        'hold_city_status': r_city.status_code, 'hold_city_bytes': len(city_html), 'hold_city_hangul': hangul(city_html),
        'hold_review_status': r_rev.status_code, 'hold_review_bytes': len(rev_html), 'hold_review_hangul': hangul(rev_html),
        'hold_city_notice': mail_i18n.t(lang, 'hold.notice.city_hold', ''),
        'hold_review_notice': mail_i18n.t(lang, 'hold.notice.pending_review', ''),
        'hold_city_has_p1': mail_i18n.t(lang, 'hold.p1', '') in city_html,
        'hold_review_has_p1': mail_i18n.t(lang, 'hold.p1', '') in rev_html,
        'biz_head': mail_i18n.t(lang, 'refund.s10.h2', ''),
        'biz_rows': [[l, v] for l, v in mail_i18n.business_rows_no_hangul(lang)],
    }
    print(lang, json.dumps(checks['langs'][lang], ensure_ascii=False)[:700], flush=True)
    render_meta[lang] = {
        'report_html': str(REN / f'{lang}_report.html'),
        'report_oid27_html': str(REN / f'{lang}_report_oid27.html'),
        'hold_city_html': str(REN / f'{lang}_report_hold_city.html'),
        'hold_review_html': str(REN / f'{lang}_report_hold_review.html'),
    }

# ---------------------------------------------------------------------------
# KO — v4 base(base/v4/checkout) 와 같은 시드로 렌더 비교 → 전부 0바이트 동일(무변경)
# ---------------------------------------------------------------------------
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
    'hold_city': dict(token='VRTKO20261227HOLDCITY00001', paid_at=NOW, status='paid', product_name='2027 신년운세 (화면으로 보기)',
                      amount=2990, currency='KRW', product_id='newyear_990', email_status='none',
                      screen_status='hold', hold_reason=latpeed.CITY_HOLD_REASON),
    'screen_failed': dict(token='VRTKO20261227SCREENFAIL001', paid_at=NOW, status='paid', product_name='2027 신년운세 (화면으로 보기)',
                          amount=2990, currency='KRW', product_id='newyear_990', email_status='none',
                          screen_status='failed', screen_error='stub fail'),
    'review_flag': dict(token='VRTKO20261227REVIEWFLAG001', paid_at=NOW, status='paid', product_name='상세 풀이 (한 주제 · PDF)',
                        amount=19800, currency='KRW', product_id='topic_19800', email_status='pending_review',
                        deliverable_type='pdf', screen_status='none'),
    'opened': dict(token='VRTKO20261227OPENED000001', paid_at=NOW, status='paid', screen_status='ready',
                   screen_json=STUB_SCREEN, product_name='2027 신년운세 (화면으로 보기)', amount=2990, currency='KRW',
                   product_id='newyear_990', email_status='none', first_opened_at=iso(NOW)),
}

ko_seed_rows = {}
for key, sp in KO_SPECS.items():
    fields = {
        'order_token': sp['token'], 'payment_id': 'PAY-' + sp['token'], 'idempotency_key': 'IDEM-PAY-' + sp['token'],
        'payload_hash': 'VIRTUAL-PAY-' + sp['token'], 'product_id': sp['product_id'],
        'product_name': sp['product_name'], 'amount': sp['amount'], 'currency': sp['currency'],
        'status': sp['status'], 'requested_pay_method': 'card', 'paid_method': 'card', 'topic': 'newyear',
        'lang': 'ko', 'customer_name': '테스트', 'birth_json': json.dumps(ko_birth, ensure_ascii=False),
        'deliverable_type': sp.get('deliverable_type', 'screen'), 'screen_status': sp.get('screen_status', 'none'),
        'screen_json': sp.get('screen_json'), 'email_to': 'test@example.invalid', 'email_status': sp['email_status'],
        'created_at': iso(sp['paid_at']), 'updated_at': iso(sp['paid_at']),
        'paid_at': None if sp.get('paid_at_none') else iso(sp['paid_at']), 'entry_channel': 'unknown',
    }
    for opt in ('hold_reason', 'refunded_at', 'refund_reason', 'fail_code', 'fail_reason', 'screen_error', 'first_opened_at'):
        if sp.get(opt) is not None:
            fields[opt] = sp[opt]
    ko_seed_rows[key] = fields
(REN / 'ko_order_seed.json').write_text(json.dumps(ko_seed_rows, ensure_ascii=False), encoding='utf-8')

for fields in ko_seed_rows.values():
    db.create_order(fields)


def ko_outputs(c):
    out = {}
    for key, sp in KO_SPECS.items():
        out[f'report::{key}'] = c.get(f'/report/{sp["token"]}').get_data(as_text=True)
    out['api_order'] = c.get(f'/api/orders/{KO_SPECS["order"]["token"]}').get_data(as_text=True)
    out['api_expired'] = c.get(f'/api/orders/{KO_SPECS["expired"]["token"]}').get_data(as_text=True)
    out['api_screen_expired'] = c.get(f'/api/orders/{KO_SPECS["expired"]["token"]}/screen').get_data(as_text=True)
    out['api_screen_refunded'] = c.get(f'/api/orders/{KO_SPECS["refunded"]["token"]}/screen').get_data(as_text=True)
    out['api_lookup_expired'] = c.post('/api/orders/lookup', json={
        'code': 'ABCD2345', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'payMethod': 'card'}).get_data(as_text=True)
    out['404'] = c.get('/report/VIRTUAL-NOT-FOUND').get_data(as_text=True)
    out['404_handler'] = c.get('/no-such-page').get_data(as_text=True)
    out['refund_ko'] = c.get('/refund').get_data(as_text=True)
    out['screen::order'] = c.get(f'/report/{KO_SPECS["order"]["token"]}/screen').get_data(as_text=True)
    out['expired_screen::expired'] = c.get(f'/report/{KO_SPECS["expired"]["token"]}/screen').get_data(as_text=True)
    out['refunded_screen::refunded'] = c.get(f'/report/{KO_SPECS["refunded"]["token"]}/screen').get_data(as_text=True)
    return out


v5_ko = ko_outputs(client)
(REN / 'v5_ko_outputs.json').write_text(json.dumps(v5_ko, ensure_ascii=False), encoding='utf-8')

sub = subprocess.run([sys.executable, str(W / 'scripts' / 'ko_regression_base.py')], capture_output=True, text=True, timeout=600)
print('v4 base subprocess rc', sub.returncode, sub.stdout[-300:], sub.stderr[-500:], flush=True)
v4_ko = json.loads((REN / 'v4_ko_outputs.json').read_text(encoding='utf-8'))

cmp = {}
for k in v5_ko:
    a, b = v4_ko.get(k), v5_ko[k]
    cmp[k] = {'same': a == b, 'v4_bytes': len(a.encode('utf-8')) if a is not None else None,
              'v5_bytes': len(b.encode('utf-8'))}

checks['ko'] = {
    'compare': cmp,
    'all_identical': all(v['same'] for v in cmp.values()),
    'changed_keys': [k for k, v in cmp.items() if not v['same']],
    'total': len(cmp),
    'report_total': sum(1 for k in cmp if k.startswith('report::')),
}
print('KO:', json.dumps({k: v for k, v in checks['ko'].items() if k != 'compare'}, ensure_ascii=False), flush=True)

(QA / 'render_checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'render_meta.json').write_text(json.dumps(render_meta, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
