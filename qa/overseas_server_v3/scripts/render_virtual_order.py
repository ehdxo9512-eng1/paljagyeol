# -*- coding: utf-8 -*-
"""가상 주문 1건(JA · EN) 전체 렌더 + KO 회귀 확인 (2026-12-27 overseas_server_v2).

- 전부 로컬 사본(out/checkout) · 임시 SQLite · Flask test client · file:// 스크린샷. 라이브 호출 0.
- 가상 주문(개인정보 0 — example.invalid 메일 · 이름 テスト/Test · 생일 1990 샘플).
- 산출물:
    qa/renders/{lang}_email.html · {lang}_email.txt · {lang}_email_subject.txt
    qa/renders/{lang}_newyear_screen.html · {lang}_expired.html · {lang}_404.html · {lang}_refund.html
    qa/captures/{lang}_{email,newyear_screen,expired,404,refund}_390.png
    qa/render_checks.json
    qa/renders/v1_ko_outputs.json (v1 대조용) · qa/ko_regression.json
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

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'
REN = QA / 'renders'; REN.mkdir(parents=True, exist_ok=True)
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)

TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov3-virtual-'))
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
from checkout import app as appmod, db, delivery, mail_i18n, pdfgen  # noqa: E402
from flask import Flask  # noqa: E402

KO_RE = re.compile(r'[가-힣]')
app = appmod.create_app()
client = app.test_client()

CASES = {
    'ja': {
        'token': 'VRTJA202612270000000000000001',
        'exp_token': 'VRTJA20261227EXPIRED00000001',
        'name': 'テスト',
        'amount': 680, 'currency': 'JPY',
        'birth': {'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'unknownTime': False,
                  'calendar': 'solar', 'leap': False, 'city': 'Osaka', 'gender': 'female'},
    },
    'en': {
        'token': 'VRTEN202612270000000000000001',
        'exp_token': 'VRTEN20261227EXPIRED00000001',
        'name': 'Test',
        'amount': 499, 'currency': 'USD',
        'birth': {'y': 1990, 'm': 2, 'd': 4, 'time': '00:30', 'unknownTime': False,
                  'calendar': 'solar', 'leap': False, 'city': 'Washington, D.C.', 'gender': 'male'},
    },
}


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def seed_order(lang, token, amount, currency, name, birth, paid_at, pid):
    fields = {
        'order_token': token, 'payment_id': pid, 'idempotency_key': 'IDEM-' + pid,
        'payload_hash': 'VIRTUAL-' + pid, 'product_id': 'newyear_990',
        'product_name': '2027 신년운세 (화면으로 보기)', 'amount': amount, 'currency': currency,
        'status': 'paid', 'requested_pay_method': 'card', 'paid_method': 'card', 'topic': 'newyear',
        'lang': lang, 'customer_name': name, 'birth_json': json.dumps(birth, ensure_ascii=False),
        'deliverable_type': 'screen', 'screen_status': 'none', 'email_to': 'test@example.invalid',
        'email_status': 'none', 'created_at': iso(paid_at), 'updated_at': iso(paid_at), 'paid_at': iso(paid_at),
        'entry_channel': 'unknown',
    }
    db.create_order(fields)
    return db.get_by_token(token)


NOW = datetime.now(timezone.utc)
checks = {'meta': {'work': str(W), 'retention_days': 30, 'virtual': True}, 'langs': {}, 'ko': {}}
render_meta = {}


def save(name, text):
    p = REN / name
    p.write_text(text, encoding='utf-8')
    return p


for lang, cdef in CASES.items():
    tok, etok = cdef['token'], cdef['exp_token']
    o = seed_order(lang, tok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'], NOW, 'PAY-' + tok)
    # 1) 신년 결과 화면 데이터(_screen_newyear) — 주문 언어 index(v32_ja/en)로 실제 발췌
    sj = pdfgen._screen_newyear(o)
    db.update_order(tok, screen_status='ready', screen_json=json.dumps(sj, ensure_ascii=False))
    o = db.get_by_token(tok)
    # 2) 메일 — delivery.build_message (제목·HTML·텍스트)
    msg = delivery.build_message(o)
    save(f'{lang}_email.html', msg['html'])
    save(f'{lang}_email.txt', msg['text'])
    save(f'{lang}_email_subject.txt', msg['subject'] + '\n')
    # 3) 화면 렌더 — /report/<token>/screen (신년 결과 화면 = newyear_screen.html 경유)
    r = client.get(f'/report/{tok}/screen')
    screen_html = r.get_data(as_text=True)
    save(f'{lang}_newyear_screen.html', screen_html)
    # 4) 지난 링크(만료) — 보관 기간 30일 지난 주문
    eo = seed_order(lang, etok, cdef['amount'], cdef['currency'], cdef['name'], cdef['birth'],
                    NOW - timedelta(days=40), 'PAY-' + etok)
    db.update_order(etok, screen_status='ready', screen_json=json.dumps(sj, ensure_ascii=False))
    r_exp = client.get(f'/report/{etok}')
    expired_html = r_exp.get_data(as_text=True)
    save(f'{lang}_expired.html', expired_html)
    r_exp_screen = client.get(f'/report/{etok}/screen')
    # 5) 404 — 없는 주문 링크
    r_404 = client.get(f'/report/VIRTUAL-NOT-FOUND?lang={lang}')
    html_404 = r_404.get_data(as_text=True)
    save(f'{lang}_404.html', html_404)
    # 6) 환불 안내 — 정적 사본(out/site/refund.<lang>.html) 그대로
    refund_html = (OUT / 'site' / f'refund.{lang}.html').read_text(encoding='utf-8')
    save(f'{lang}_refund.html', refund_html)

    # ---- 자동 검사 ----
    def hangul(s):
        return len(KO_RE.findall(s))

    # 신년 화면 footer(.scr-f): footer1 빈 자리 없음 + footer2만
    scr_f = re.search(r'<p class="scr-f">(.*?)</p>', screen_html, re.S)
    scr_f_inner = scr_f.group(1) if scr_f else None
    footer2_expected = mail_i18n.fmt(lang, 'ny_screen.footer2', '', retention_days=30)
    foot_ok = (scr_f_inner == footer2_expected and '<br' not in (scr_f_inner or '')
               and '\n' not in (scr_f_inner or ''))

    # 환불 s9/s10
    biz_m = re.search(r'<ul class="biz"[^>]*>.*?</ul>', refund_html, re.S)
    refund_outside_s10 = refund_html.replace(biz_m.group(0), '') if biz_m else refund_html
    s9_block = re.search(r'<h2>.*?</h2>\s*<p class="contact">(.*?)</p>', refund_html, re.S)
    s9_inner = s9_block.group(1) if s9_block else ''

    langs_checks = {
        'order_token': tok, 'product': 'newyear_990', 'name': cdef['name'],
        'amount': cdef['amount'], 'currency': cdef['currency'],
        'email_subject': msg['subject'],
        'email_subject_is_json': msg['subject'] == mail_i18n.t(lang, 'email.subject.newyear_990'),
        'email_html_bytes': len(msg['html']), 'email_text_bytes': len(msg['text']),
        'email_hangul_html': hangul(msg['html']), 'email_hangul_text': hangul(msg['text']),
        'email_hangul_subject': hangul(msg['subject']),
        'email_money': ('¥680' if lang == 'ja' else '$4.99') in msg['html'] and
                       (('¥680' if lang == 'ja' else '$4.99') in msg['text']),
        'email_has_screen_url': f"https://api.paljagyeol.com/report/{tok}/screen" in msg['html'] and
                                f"https://api.paljagyeol.com/report/{tok}/screen" in msg['text'],
        'email_has_contact': 'ehdxo9518@gmail.com' in msg['html'] and 'ehdxo9518@gmail.com' in msg['text'],
        'screen_status': r.status_code, 'screen_bytes': len(screen_html),
        'screen_hangul': hangul(screen_html),
        'screen_title_ok': mail_i18n.t(lang, 'ny_screen.title') in screen_html,
        'screen_h_ok': mail_i18n.t(lang, 'ny_screen.h') in screen_html,
        'screen_name_suffix_ok': mail_i18n.fmt(lang, 'ny_screen.name_suffix', '', name=cdef['name']) in screen_html,
        'screen_footer_scrf_inner': scr_f_inner,
        'screen_footer_expected': footer2_expected,
        'screen_footer1_absent_ok': foot_ok,
        'screen_footer_has_br': '<br' in (scr_f_inner or ''),
        'expired_status': r_exp.status_code, 'expired_screen_status': r_exp_screen.status_code,
        'expired_bytes': len(expired_html), 'expired_hangul': hangul(expired_html),
        'expired_h1_ok': mail_i18n.t(lang, 'expired.h1') in expired_html,
        'expired_p1_ok': mail_i18n.fmt(lang, 'expired.p1', '', retention_days=30) in expired_html,
        'expired_contact_ok': 'ehdxo9518@gmail.com' in expired_html,
        'not_found_status': r_404.status_code, 'not_found_bytes': len(html_404),
        'not_found_hangul': hangul(html_404),
        'not_found_h1_ok': mail_i18n.t(lang, 'report_404.1') in html_404,
        'refund_bytes': len(refund_html), 'refund_hangul_total': hangul(refund_html),
        'refund_hangul_outside_s10': hangul(refund_outside_s10),
        'refund_s10_block_present': bool(biz_m),
        'refund_s9_email_only': ('ehdxo9518@gmail.com' in s9_inner) and ('0508' not in refund_html)
                                and ('전화' not in refund_html) and ('電話' not in refund_html),
        'refund_s10_labels': [r.strip() for r in re.findall(r'<li>(.*?)</li>', biz_m.group(0))] if biz_m else [],
        'refund_s10_has_brand_tmp': mail_i18n.brand(lang) in (biz_m.group(0) if biz_m else ''),
        'refund_ko_untouched': (OUT / 'site' / 'refund.html').read_bytes() == (W / 'base' / 'refund.live.html').read_bytes(),
    }
    checks['langs'][lang] = langs_checks
    print(lang, json.dumps({k: v for k, v in langs_checks.items() if k not in ('refund_s10_labels', 'screen_footer_scrf_inner')},
                           ensure_ascii=False)[:1200], flush=True)

    # 스크린샷용 파일 경로 기록
    render_meta[lang] = {
        'email_html': str(REN / f'{lang}_email.html'),
        'screen_html': str(REN / f'{lang}_newyear_screen.html'),
        'expired_html': str(REN / f'{lang}_expired.html'),
        '404_html': str(REN / f'{lang}_404.html'),
        'refund_html': str(REN / f'{lang}_refund.html'),
    }

# ---------------------------------------------------------------------------
# KO 회귀 — 같은 ko 가상 주문을 v1(base/v1) 과 v2(out) 에서 각각 렌더해 0바이트 차이 확인
# ---------------------------------------------------------------------------
ko_birth = {'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'unknownTime': False,
            'calendar': 'solar', 'leap': False, 'city': '서울', 'gender': 'female'}
ko_tok = 'VRTKO202612270000000000000001'
ko_etok = 'VRTKO20261227EXPIRED00000001'
ko = seed_order('ko', ko_tok, 2990, 'KRW', '테스트', ko_birth, NOW, 'PAY-' + ko_tok)
ko_sj = pdfgen._screen_newyear(ko)
db.update_order(ko_tok, screen_status='ready', screen_json=json.dumps(ko_sj, ensure_ascii=False))
seed_order('ko', ko_etok, 2990, 'KRW', '테스트', ko_birth, NOW - timedelta(days=40), 'PAY-' + ko_etok)
db.update_order(ko_etok, screen_status='ready', screen_json=json.dumps(ko_sj, ensure_ascii=False))
ko_rtok = 'VRTKO20261227REFUNDED0000001'
seed_order('ko', ko_rtok, 2990, 'KRW', '테스트', ko_birth, NOW, 'PAY-' + ko_rtok)
db.update_order(ko_rtok, screen_status='ready', screen_json=json.dumps(ko_sj, ensure_ascii=False),
                status='refunded', refunded_at=iso(NOW), refund_reason='가상 환불 테스트')
ko = db.get_by_token(ko_tok)

ko_order_fields = {k: ko[k] for k in (
    'order_token', 'payment_id', 'idempotency_key', 'payload_hash', 'product_id', 'product_name',
    'amount', 'currency', 'status', 'requested_pay_method', 'paid_method', 'topic', 'lang',
    'customer_name', 'birth_json', 'deliverable_type', 'screen_status', 'email_to', 'email_status',
    'created_at', 'updated_at', 'paid_at', 'entry_channel')}
ko_order_fields['screen_json'] = ko['screen_json']
ko_exp_fields = {k: ko[k] for k in ko_order_fields if k != 'screen_json'}
ko_exp_fields.update({'order_token': ko_etok, 'payment_id': 'PAY-' + ko_etok, 'idempotency_key': 'IDEM-PAY-' + ko_etok,
                      'payload_hash': 'VIRTUAL-PAY-' + ko_etok, 'screen_json': ko['screen_json'],
                      'created_at': iso(NOW - timedelta(days=40)), 'updated_at': iso(NOW - timedelta(days=40)),
                      'paid_at': iso(NOW - timedelta(days=40))})
ko_ref_fields = {k: ko[k] for k in ko_order_fields if k != 'screen_json'}
ko_ref_fields.update({'order_token': ko_rtok, 'payment_id': 'PAY-' + ko_rtok, 'idempotency_key': 'IDEM-PAY-' + ko_rtok,
                      'payload_hash': 'VIRTUAL-PAY-' + ko_rtok, 'screen_json': ko['screen_json'],
                      'status': 'refunded', 'refunded_at': iso(NOW), 'refund_reason': '가상 환불 테스트'})
(REN / 'ko_order_seed.json').write_text(json.dumps({'order': ko_order_fields, 'expired': ko_exp_fields,
                                                    'refunded': ko_ref_fields}, ensure_ascii=False), encoding='utf-8')

# v3 outputs
v3_out = {
    'screen': client.get(f'/report/{ko_tok}/screen').get_data(as_text=True),
    'report': client.get(f'/report/{ko_tok}').get_data(as_text=True),
    'expired': client.get(f'/report/{ko_etok}').get_data(as_text=True),
    'expired_screen': client.get(f'/report/{ko_etok}/screen').get_data(as_text=True),
    'refunded_screen': client.get(f'/report/{ko_rtok}/screen').get_data(as_text=True),
    'refunded_report': client.get(f'/report/{ko_rtok}').get_data(as_text=True),
    '404': client.get('/report/VIRTUAL-NOT-FOUND').get_data(as_text=True),
    '404_handler': client.get('/no-such-page').get_data(as_text=True),
    'api_order': client.get(f'/api/orders/{ko_tok}').get_data(as_text=True),
    'api_expired': client.get(f'/api/orders/{ko_etok}').get_data(as_text=True),
    'api_screen_expired': client.get(f'/api/orders/{ko_etok}/screen').get_data(as_text=True),
    'api_screen_refunded': client.get(f'/api/orders/{ko_rtok}/screen').get_data(as_text=True),
    'api_lookup_expired': client.post('/api/orders/lookup', json={
        'code': 'ABCD2345', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'payMethod': 'card'}).get_data(as_text=True),
}
ko_msg = delivery.build_message(ko)
v3_out['delivery_subject'] = ko_msg['subject']
v3_out['delivery_text'] = ko_msg['text']
v3_out['delivery_html'] = ko_msg['html']
(REN / 'v3_ko_outputs.json').write_text(json.dumps(v3_out, ensure_ascii=False), encoding='utf-8')

# v2 subprocess (base/v2/checkout)
sub = subprocess.run([sys.executable, str(W / 'scripts' / 'ko_regression_v2.py')], capture_output=True, text=True, timeout=600)
print('v2 subprocess rc', sub.returncode, sub.stdout[-500:], sub.stderr[-500:], flush=True)
v2_base = json.loads((REN / 'v2_ko_outputs.json').read_text(encoding='utf-8'))
ko_reg = {}
for k in v3_out:
    a, b = v2_base.get(k), v3_out.get(k)
    ko_reg[k] = {'same': a == b, 'v2_bytes': len(a.encode('utf-8')) if a is not None else None,
                 'v3_bytes': len(b.encode('utf-8')) if b is not None else None}
ko_refund_same = client.get('/refund').get_data() == (W / 'base' / 'refund.live.html').read_bytes()
checks['ko'] = {'order_token': ko_tok, 'expired_token': ko_etok, 'refunded_token': ko_rtok, 'compare': ko_reg,
                'all_same': all(v['same'] for v in ko_reg.values()), 'refund_identical_to_live': ko_refund_same}
print('KO regression all_same:', checks['ko']['all_same'], 'refund==live:', ko_refund_same,
      json.dumps(ko_reg, ensure_ascii=False)[:600], flush=True)

(QA / 'render_checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'render_meta.json').write_text(json.dumps(render_meta, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
