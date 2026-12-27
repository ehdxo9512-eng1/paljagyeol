# -*- coding: utf-8 -*-
"""가상 주문(JA·EN) 렌더 + KO 회귀 (2026-12-27 overseas_server_v6).

- 전부 로컬 사본(out/checkout) · 임시 SQLite · Flask test client · 라이브 호출 0.
- 가상 주문(개인정보 0 — example.invalid 메일 · 이름 テスト/Test · 생일 1990 샘플).
- v6: 번역 2파일 교체(お届けした日から / from the day we deliver) + 30일 기준 = first_delivered_at.
  · {lang}_report.html               재열람(한국어 아님 · ja/en) — foot.retention 새 문구
  · {lang}_report_delayed.html       결제 40일 전 · 처음 받은 때 10일 전 → 아직 안 만료(200)
  · {lang}_report_expired.html       만료(410 report_expired.html) — expired.p1 새 문구
  · {lang}_expired_api.txt           GET /report/<만료>/pdf → expired.p1 문구(410)
  · {lang}_report_hold_city.html · {lang}_report_hold_review.html — v5 그대로(hold.p1 없음)
  · KO: qa/renders/ko_order_seed.json · v5_ko_outputs.json · v6_ko_outputs.json
- 산출물: qa/renders/* · qa/render_checks.json · qa/render_meta.json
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

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v6-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'
REN = QA / 'renders'; REN.mkdir(parents=True, exist_ok=True)

TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov6-virtual-'))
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
        'tok_expired': 'VRTJA20261227EXPIRED00001',
        'tok_delayed': 'VRTJA20261227DELAYED00001',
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
        'tok_expired': 'VRTEN20261227EXPIRED00001',
        'tok_delayed': 'VRTEN20261227DELAYED00001',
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
                   'payment_id_format': 'lt- + 16 hex (19 chars) — latpeed.py 1682/1974',
                   'retention_base': 'COALESCE(first_delivered_at, paid_at, created_at)'},
          'langs': {}, 'ko': {}}
render_meta = {}

STUB_SCREEN = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': 'stub',
                          'data': {'html': '<div>stub</div>', 'css': '', 'check': {}}}, ensure_ascii=False)

for lang, cdef in CASES.items():
    tok, ctok, rtok = cdef['tok_report'], cdef['tok_city'], cdef['tok_review']
    etok, dtok = cdef['tok_expired'], cdef['tok_delayed']

    # 1) 재열람 report.html — paid · screen ready
    seed_order(lang, tok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], payment_id=cdef['pid_report'], screen_status='ready', screen_json=STUB_SCREEN)
    r_rep = client.get(f'/report/{tok}')
    rep_html = r_rep.get_data(as_text=True)
    save(f'{lang}_report.html', rep_html)

    # 2) 멈춤 report_hold.html — 도시 보류(city hold)
    seed_order(lang, ctok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], screen_status='hold', hold_reason=latpeed.CITY_HOLD_REASON)
    r_city = client.get(f'/report/{ctok}')
    city_html = r_city.get_data(as_text=True)
    save(f'{lang}_report_hold_city.html', city_html)

    # 3) 멈춤 report_hold.html — 한 권씩 확인 중(pending_review)
    seed_order(lang, rtok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW,
               cdef['product_name'], product_id='topic_9900', email_status='pending_review',
               screen_status='none', deliverable_type='pdf')
    r_rev = client.get(f'/report/{rtok}')
    rev_html = r_rev.get_data(as_text=True)
    save(f'{lang}_report_hold_review.html', rev_html)

    # 4) 만료 — 결제 40일 전 · first_delivered_at 없음(옛 주문 폴백 paid_at) → 410 report_expired.html
    seed_order(lang, etok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'],
               NOW - timedelta(days=40), cdef['product_name'], screen_status='ready', screen_json=STUB_SCREEN)
    r_exp = client.get(f'/report/{etok}')
    exp_html = r_exp.get_data(as_text=True)
    save(f'{lang}_report_expired.html', exp_html)

    # 5) 지연 발송 — 결제 40일 전이지만 처음 받은 때(first_delivered_at) 10일 전 → 아직 안 만료(200)
    seed_order(lang, dtok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'],
               NOW - timedelta(days=40), cdef['product_name'], screen_status='ready', screen_json=STUB_SCREEN,
               first_delivered_at=iso(NOW - timedelta(days=10)))
    r_del = client.get(f'/report/{dtok}')
    del_html = r_del.get_data(as_text=True)
    save(f'{lang}_report_delayed.html', del_html)

    # 6) /report/<만료>/pdf → expired.p1 HTML 조각(410)
    r_pdf_exp = client.get(f'/report/{etok}/pdf')
    pdf_exp_text = r_pdf_exp.get_data(as_text=True)
    save(f'{lang}_expired_api.txt', pdf_exp_text)

    def hangul(s):
        return len(KO_RE.findall(s))

    phrase = mail_i18n.t(lang, 'expired.p1', '').split('{retention_days}')[0]
    foot_phrase = mail_i18n.t(lang, 'report.foot.retention', '')
    old_ja = 'お支払いの日から'
    old_en = 'day of payment'

    checks['langs'][lang] = {
        'tokens': {'report': tok, 'hold_city': ctok, 'hold_review': rtok, 'expired': etok, 'delayed': dtok},
        'report_payment_id': cdef['pid_report'],
        'product_name': cdef['product_name'], 'amount_text': cdef['amount_text'],
        'report_status': r_rep.status_code, 'report_bytes': len(rep_html), 'report_hangul': hangul(rep_html),
        'hold_city_status': r_city.status_code, 'hold_city_bytes': len(city_html), 'hold_city_hangul': hangul(city_html),
        'hold_review_status': r_rev.status_code, 'hold_review_bytes': len(rev_html), 'hold_review_hangul': hangul(rev_html),
        'expired_status': r_exp.status_code, 'expired_bytes': len(exp_html), 'expired_hangul': hangul(exp_html),
        'delayed_status': r_del.status_code, 'delayed_bytes': len(del_html), 'delayed_hangul': hangul(del_html),
        'pdf_expired_status': r_pdf_exp.status_code, 'pdf_expired_bytes': len(pdf_exp_text),
        'pdf_expired_hangul': hangul(pdf_exp_text),
        'expired_p1_rendered': phrase + '30',
        'expired_phrase_in_page': phrase in exp_html,
        'expired_phrase_in_pdf': phrase in pdf_exp_text,
        'foot_retention_rendered': foot_phrase.replace('{retention_days}', '30'),
        'foot_phrase_in_report': foot_phrase.replace('{retention_days}', '30') in rep_html,
        'foot_phrase_in_delayed': foot_phrase.replace('{retention_days}', '30') in del_html,
        'old_wording_in_report': (old_ja if lang == 'ja' else old_en) in rep_html,
        'old_wording_in_expired': (old_ja if lang == 'ja' else old_en) in exp_html,
        'old_wording_in_pdf_expired': (old_ja if lang == 'ja' else old_en) in pdf_exp_text,
        'hold_city_notice': mail_i18n.t(lang, 'hold.notice.city_hold', ''),
        'hold_review_notice': mail_i18n.t(lang, 'hold.notice.pending_review', ''),
        'hold_has_p1_key': mail_i18n.has(lang, 'hold.p1'),
        'biz_head': mail_i18n.t(lang, 'refund.s10.h2', ''),
        'biz_rows': [[l, v] for l, v in mail_i18n.business_rows_no_hangul(lang)],
    }
    print(lang, json.dumps(checks['langs'][lang], ensure_ascii=False)[:800], flush=True)
    render_meta[lang] = {
        'report_html': str(REN / f'{lang}_report.html'),
        'report_delayed_html': str(REN / f'{lang}_report_delayed.html'),
        'report_expired_html': str(REN / f'{lang}_report_expired.html'),
        'expired_api_txt': str(REN / f'{lang}_expired_api.txt'),
        'hold_city_html': str(REN / f'{lang}_report_hold_city.html'),
        'hold_review_html': str(REN / f'{lang}_report_hold_review.html'),
    }

# ---------------------------------------------------------------------------
# KO — v5 base(base/v5/checkout) 와 같은 시드로 렌더 비교
#   기대: 문구 2곳(처음 받은 날부터)만 바뀌고 나머지는 0바이트 동일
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


v6_ko = ko_outputs(client)
(REN / 'v6_ko_outputs.json').write_text(json.dumps(v6_ko, ensure_ascii=False), encoding='utf-8')

sub = subprocess.run([sys.executable, str(W / 'scripts' / 'ko_regression_base_v5.py')], capture_output=True, text=True, timeout=600)
print('v5 base subprocess rc', sub.returncode, sub.stdout[-300:], sub.stderr[-500:], flush=True)
v5_ko = json.loads((REN / 'v5_ko_outputs.json').read_text(encoding='utf-8'))

OLD_PHRASE = '결제일로부터'
NEW_PHRASE = '처음 받은 날부터'
cmp = {}
for k in v6_ko:
    a, b = v5_ko.get(k), v6_ko[k]
    b_rev = b.replace(NEW_PHRASE, OLD_PHRASE)
    cmp[k] = {
        'same': a == b,
        'same_after_phrase_reverse': a == b_rev,
        'v5_bytes': len(a.encode('utf-8')) if a is not None else None,
        'v6_bytes': len(b.encode('utf-8')),
        'old_count_v5': a.count(OLD_PHRASE) if a is not None else 0,
        'new_count_v6': b.count(NEW_PHRASE),
        'old_count_v6': b.count(OLD_PHRASE),
    }

checks['ko'] = {
    'compare': cmp,
    'total': len(cmp),
    'report_total': sum(1 for k in cmp if k.startswith('report::')),
    'identical_after_reverse': all(v['same_after_phrase_reverse'] for v in cmp.values()),
    'changed_keys': [k for k, v in cmp.items() if not v['same']],
    'phrase_only_changed': sorted(k for k, v in cmp.items() if not v['same']),
    'old_left_v6': [k for k, v in cmp.items() if v['old_count_v6'] > 0],
    'new_phrase_total_v6': sum(v['new_count_v6'] for v in cmp.values()),
    'new_phrase_total_v5': sum(v['old_count_v5'] for v in cmp.values()),
}
print('KO:', json.dumps({k: v for k, v in checks['ko'].items() if k != 'compare'}, ensure_ascii=False), flush=True)

(QA / 'render_checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'render_meta.json').write_text(json.dumps(render_meta, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
