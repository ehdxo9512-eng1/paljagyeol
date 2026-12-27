# -*- coding: utf-8 -*-
"""가상 주문(JA·EN) 재열람 report.html · 멈춤 report_hold.html 렌더 + KO 회귀 (2026-12-27 overseas_server_v4).

- 전부 로컬 사본(out/checkout) · 임시 SQLite · Flask test client · 라이브 호출 0.
- 가상 주문(개인정보 0 — example.invalid 메일 · 이름 テスト/Test · 생일 1990 샘플).
- 산출물:
    qa/renders/{lang}_report.html · {lang}_report_hold_city.html · {lang}_report_hold_review.html
    qa/renders/ko_order_seed.json (v3 base 대조용) · v3_ko_outputs.json · v4_ko_outputs.json
    qa/render_checks.json
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v4-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'
REN = QA / 'renders'; REN.mkdir(parents=True, exist_ok=True)
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)

TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov4-virtual-'))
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

JA_NAME = mail_i18n.t('ja', 'email.product_name.newyear_990', '')   # 2027年 新年の運勢
EN_NAME = mail_i18n.t('en', 'email.product_name.newyear_990', '')   # 2027 New Year reading

CASES = {
    'ja': {
        'tok_report': 'VRTJA20261227REPORT000001',
        'tok_city': 'VRTJA20261227HOLDCITY0001',
        'tok_review': 'VRTJA20261227HOLDREV00001',
        'name': 'テスト', 'product_name': JA_NAME,
        'amount': 680, 'currency': 'JPY', 'amount_text': '¥680',
        'birth': {'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'unknownTime': False,
                  'calendar': 'solar', 'leap': False, 'city': 'Osaka', 'gender': 'female'},
    },
    'en': {
        'tok_report': 'VRTEN20261227REPORT000001',
        'tok_city': 'VRTEN20261227HOLDCITY0001',
        'tok_review': 'VRTEN20261227HOLDREV00001',
        'name': 'Test', 'product_name': EN_NAME,
        'amount': 499, 'currency': 'USD', 'amount_text': '$4.99',
        'birth': {'y': 1990, 'm': 2, 'd': 4, 'time': '00:30', 'unknownTime': False,
                  'calendar': 'solar', 'leap': False, 'city': 'Washington, D.C.', 'gender': 'male'},
    },
}


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def seed_order(lang, token, amount, currency, name, birth, paid_at, product_name, **extra):
    pid = 'PAY-' + token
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
checks = {'meta': {'work': str(W), 'retention_days': 30, 'virtual': True}, 'langs': {}, 'ko': {}}
render_meta = {}

STUB_SCREEN = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': 'stub',
                          'data': {'html': '<div>stub</div>', 'css': '', 'check': {}}}, ensure_ascii=False)

for lang, cdef in CASES.items():
    tok, ctok, rtok = cdef['tok_report'], cdef['tok_city'], cdef['tok_review']
    # 1) 재열람 report.html — paid · screen ready (화면 제공)
    seed_order(lang, tok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], screen_status='ready', screen_json=STUB_SCREEN)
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
        'tokens': {'report': tok, 'hold_city': ctok, 'hold_review': rtok},
        'product_name': cdef['product_name'], 'amount_text': cdef['amount_text'],
        'report_status': r_rep.status_code, 'report_bytes': len(rep_html), 'report_hangul': hangul(rep_html),
        'hold_city_status': r_city.status_code, 'hold_city_bytes': len(city_html), 'hold_city_hangul': hangul(city_html),
        'hold_review_status': r_rev.status_code, 'hold_review_bytes': len(rev_html), 'hold_review_hangul': hangul(rev_html),
        'hold_city_notice': mail_i18n.t(lang, 'hold.notice.city_hold', ''),
        'hold_review_notice': mail_i18n.t(lang, 'hold.notice.pending_review', ''),
    }
    print(lang, json.dumps(checks['langs'][lang], ensure_ascii=False)[:600], flush=True)
    render_meta[lang] = {
        'report_html': str(REN / f'{lang}_report.html'),
        'hold_city_html': str(REN / f'{lang}_report_hold_city.html'),
        'hold_review_html': str(REN / f'{lang}_report_hold_review.html'),
    }

# ---------------------------------------------------------------------------
# KO — v3 base(base/v3/checkout) 와 같은 시드로 렌더 비교
#   report.html 은 report.foot.disclaimer 1곳만 다르고 그 밖은 0바이트 동일해야 한다.
#   report_hold.html · 만료 · 404 · API 등 나머지는 전부 0바이트 동일.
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
    # 순서 고정(시각 1초 흔들림 방지): 화면을 열기(mark_first_opened) 전에 API 응답을 먼저 뽑는다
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


v4_ko = ko_outputs(client)
(REN / 'v4_ko_outputs.json').write_text(json.dumps(v4_ko, ensure_ascii=False), encoding='utf-8')

sub = subprocess.run([sys.executable, str(W / 'scripts' / 'ko_regression_base.py')], capture_output=True, text=True, timeout=600)
print('v3 base subprocess rc', sub.returncode, sub.stdout[-300:], sub.stderr[-500:], flush=True)
v3_ko = json.loads((REN / 'v3_ko_outputs.json').read_text(encoding='utf-8'))

OLD_D = '팔자결 · 방향을 살피는 참고용 이야기이며, 건강·법·돈 결정은 전문가와 상의해 주세요.'
NEW_D = '팔자결 · 건강·법·돈 결정은 전문가와 상의해 주세요.'

cmp = {}
for k in v4_ko:
    a, b = v3_ko.get(k), v4_ko[k]
    if k.startswith('report::'):
        # disclaimer 1곳만 다름: v4 에서 새 문장을 옛 문장으로 되돌리면 v3 와 0바이트 동일해야 한다
        same_except = (b.replace(NEW_D, OLD_D) == a)
        cmp[k] = {'same': a == b, 'same_except_disclaimer': same_except,
                  'disclaimer_new_count': b.count(NEW_D), 'disclaimer_old_count': b.count(OLD_D),
                  'v3_bytes': len(a.encode('utf-8')), 'v4_bytes': len(b.encode('utf-8'))}
    else:
        cmp[k] = {'same': a == b, 'v3_bytes': len(a.encode('utf-8')), 'v4_bytes': len(b.encode('utf-8'))}

disclaimer_only_ok = all(v.get('same_except_disclaimer') for k, v in cmp.items() if k.startswith('report::'))
others_same = all(v['same'] for k, v in cmp.items() if not k.startswith('report::'))
changed_reports = [k for k, v in cmp.items() if k.startswith('report::') and not v['same']]
checks['ko'] = {
    'compare': cmp,
    'report_disclaimer_only_ok': disclaimer_only_ok,
    'others_identical': others_same,
    'changed_report_keys': changed_reports,
    'report_total': sum(1 for k in cmp if k.startswith('report::')),
    'report_diff_1line_only': all(cmp[k]['same_except_disclaimer'] for k in changed_reports),
}
print('KO:', json.dumps({k: v for k, v in checks['ko'].items() if k != 'compare'}, ensure_ascii=False), flush=True)
print('KO changed reports:', changed_reports, flush=True)

(QA / 'render_checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'render_meta.json').write_text(json.dumps(render_meta, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
