# -*- coding: utf-8 -*-
"""해외(JA/EN) 서버 v6 — 30일 기준 = 처음 받은 때(first_delivered_at) + 번역 2파일 교체 + KO 문구 2곳.

전부 사본(out/checkout)에서만 실행. 라이브 서버·외부 호출 0 (임시 SQLite + Flask test client + sink 메일).
결과: qa/unit_tests.json
"""
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import sys
import tempfile
import uuid
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v6-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'; QA.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov6-unit-'))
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
    'SITE_INDEX_PATH': str(W / 'build' / 'index.live_a03f802e.html'),
    'SITE_INDEX_PATH_JA': str(W / 'build' / 'v32_ja.html'),
    'SITE_INDEX_PATH_EN': str(W / 'build' / 'v32_en.html'),
})
sys.path.insert(0, str(OUT))
from checkout import app as appmod, config, db, delivery, latpeed, library_api, mail_i18n, maintenance  # noqa: E402

RESULTS = []


def check(name, cond, detail=''):
    ok = bool(cond)
    RESULTS.append({'name': name, 'ok': ok, 'detail': str(detail)[:400]})
    print(('  PASS ' if ok else '  FAIL ') + name + ((' — ' + str(detail)[:200]) if detail else ''), flush=True)
    return ok


def section(t):
    print('\n== ' + t, flush=True)


KO = re.compile(r'[가-힣]')
app = appmod.create_app()
client = app.test_client()
RPATH = OUT / 'checkout' / 'i18n' / 'report_hold_ja_en.json'
MPATH = OUT / 'checkout' / 'i18n' / 'mail_refund_ja_en.json'
J = json.loads(RPATH.read_text(encoding='utf-8'))
JM = json.loads(MPATH.read_text(encoding='utf-8'))
J_V5 = json.loads((W / 'base' / 'v5' / 'report_hold.v5.json').read_text(encoding='utf-8'))
JM_V5 = json.loads((W / 'base' / 'v5' / 'mail_refund.v5.json').read_text(encoding='utf-8'))
JA_NAME = mail_i18n.t('ja', 'email.product_name.newyear_990', '')
EN_NAME = mail_i18n.t('en', 'email.product_name.newyear_990', '')

NEW_MD5 = {
    'report_hold_ja_en.json': 'a28e0472f39effcdc4542e7b0f170b48',
    'mail_refund_ja_en.json': 'ad63a11ee315654e968e3621bd240c55',
}


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


NOW = datetime.now(timezone.utc)


def lt_pid(token):
    return 'lt-' + hashlib.sha256(token.encode('utf-8')).hexdigest()[:16]


def seed(token, lang='ko', amount=2990, currency='KRW', paid_at=NOW, created_at=None, status='paid', name='테스트',
         product_id='newyear_990', product_name=None, deliverable_type='screen', screen_status='none',
         screen_json=None, email_status='none', payment_id=None, first_delivered_at=None, **extra):
    if product_name is None:
        product_name = JA_NAME if lang == 'ja' else EN_NAME if lang == 'en' else '2027 신년운세 (화면으로 보기)'
    pid = payment_id or (lt_pid(token) if lang in ('ja', 'en') else 'PAY-' + token)
    c_at = created_at or paid_at or NOW
    fields = {
        'order_token': token, 'payment_id': pid, 'idempotency_key': 'IDEM-' + token,
        'payload_hash': 'H-' + token, 'product_id': product_id, 'product_name': product_name,
        'amount': amount, 'currency': currency, 'status': status, 'requested_pay_method': 'card',
        'paid_method': 'card', 'topic': 'newyear', 'lang': lang, 'customer_name': name,
        'birth_json': json.dumps({'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'calendar': 'solar', 'city': 'Osaka'}),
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

tpl_r_all = (OUT / 'checkout' / 'templates' / 'report.html').read_text(encoding='utf-8')
tpl_e_all = (OUT / 'checkout' / 'templates' / 'report_expired.html').read_text(encoding='utf-8')
tpl_h_all = (OUT / 'checkout' / 'templates' / 'report_hold.html').read_text(encoding='utf-8')
tpl_s_all = (OUT / 'checkout' / 'templates' / 'screen.html').read_text(encoding='utf-8')
tpl_r_ja = tpl_r_all.split('{% else %}')[0]
tpl_r_ko = tpl_r_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
tpl_e_ja = tpl_e_all.split('{% else %}')[0]
tpl_e_ko = tpl_e_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
tpl_h_ko = tpl_h_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
v5_r = (W / 'base' / 'v5' / 'report.v5.html').read_text(encoding='utf-8')
v5_e = (W / 'base' / 'v5' / 'report_expired.v5.html').read_text(encoding='utf-8')
v5_h = (W / 'base' / 'v5' / 'report_hold.v5.html').read_text(encoding='utf-8')
v5_r_ja = v5_r.split('{% else %}')[0]
v5_r_ko = v5_r.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
v5_e_ja = v5_e.split('{% else %}')[0]
v5_e_ko = v5_e.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]

OLD_P1_JA = J_V5['ja']['hold.p1']
OLD_P1_EN = J_V5['en']['hold.p1']
OLD_EXP_JA = JM_V5['ja']['expired.p1'].split('{retention_days}')[0]
OLD_EXP_EN = JM_V5['en']['expired.p1'].split('{retention_days}')[0]

# ---------------------------------------------------------------- A. 입력·번역 2파일 교체
section('A. 입력·번역 2파일 교체 — Discord 1586648328089632869 첨부 2파일(お届けした日から / from the day we deliver)')
check('A1 report_hold_ja_en.json = 첨부 그대로(md5 a28e0472… · 12,650B · 76키×ja/en)',
      hashlib.md5(RPATH.read_bytes()).hexdigest() == NEW_MD5['report_hold_ja_en.json']
      and RPATH.read_bytes() == (W / 'inputs' / 'report_hold_ja_en.json').read_bytes()
      and len(J['ja']) == 76 and len(J['en']) == 76, hashlib.md5(RPATH.read_bytes()).hexdigest())
check('A2 mail_refund_ja_en.json = 첨부 그대로(md5 ad63a11e… · 9,958B · 59키×ja/en)',
      hashlib.md5(MPATH.read_bytes()).hexdigest() == NEW_MD5['mail_refund_ja_en.json']
      and MPATH.read_bytes() == (W / 'inputs' / 'mail_refund_ja_en.json').read_bytes()
      and len(JM['ja']) == 59 and len(JM['en']) == 59, hashlib.md5(MPATH.read_bytes()).hexdigest())
check('A3 겹침 0 · 합친 사전 135키/언어 · korean_leaks [] (ja/en)',
      not (set(JM['ja']) & set(J['ja'])) and not (set(JM['en']) & set(J['en']))
      and len(mail_i18n.string_map('ja')) == 135 and len(mail_i18n.string_map('en')) == 135
      and mail_i18n.korean_leaks('ja') == [] and mail_i18n.korean_leaks('en') == [])
check('A4 「お届けした日から」/「from the day we deliver」 통일 — expired.p1 · report.foot.retention 4곳',
      'お届けした日から' in JM['ja']['expired.p1'] and 'お届けした日から' in J['ja']['report.foot.retention']
      and 'from the day we deliver' in JM['en']['expired.p1'] and 'from the day we deliver' in J['en']['report.foot.retention'],
      (JM['ja']['expired.p1'], JM['en']['expired.p1'], J['ja']['report.foot.retention'], J['en']['report.foot.retention']))
merged_vals = list(mail_i18n.string_map('ja').values()) + list(mail_i18n.string_map('en').values())
check('A5 옛 문구 0 — 「お支払いの日から」·「day of payment」 잔존 없음(합친 135키 × 2)',
      not any('お支払いの日から' in v for v in merged_vals)
      and not any('day of payment' in v.lower() for v in merged_vals))
check('A5b 메일 본문 「今日から」/「from today」 4키는 그대로(발송 당일 메일에 오는 글 — 처음 받은 날 = 오늘 이라 어긋나지 않음 · 클로드 미변경)',
      '今日から' in JM['ja']['email.text.screen.bullet1'] and '今日から' in JM['ja']['email.html.note.days']
      and 'from today' in JM['en']['email.text.screen.bullet1'].lower()
      and 'from today' in JM['en']['email.html.note.days'].lower()
      and JM['ja']['email.html.note.days'] == JM_V5['ja']['email.html.note.days']
      and JM['en']['email.html.note.days'] == JM_V5['en']['email.html.note.days'])
for lg in ('ja', 'en'):
    rh_old, rh_new = J_V5[lg], J[lg]
    mr_old, mr_new = JM_V5[lg], JM[lg]
    removed_rh = sorted(set(rh_old) - set(rh_new))
    added_rh = sorted(set(rh_new) - set(rh_old))
    changed_rh = sorted(k for k in rh_old if k in rh_new and rh_old[k] != rh_new[k])
    removed_mr = sorted(set(mr_old) - set(mr_new))
    added_mr = sorted(set(mr_new) - set(mr_old))
    changed_mr = sorted(k for k in mr_old if k in mr_new and mr_old[k] != mr_new[k])
    check(f'A6[{lg}] v5→v6 키 차이 = report_hold: 제거 hold.p1 · 변경 report.foot.retention · mail_refund: 변경 expired.p1 (그 외 0)',
          removed_rh == ['hold.p1'] and added_rh == [] and changed_rh == ['report.foot.retention']
          and removed_mr == [] and added_mr == [] and changed_mr == ['expired.p1'],
          (removed_rh, added_rh, changed_rh, removed_mr, added_mr, changed_mr))
check('A7 자리표시자 {retention_days} 유지 · hold.p1 키 제거(두 언어) · 보관일수 외 자리표시자 변화 0',
      '{retention_days}' in JM['ja']['expired.p1'] and '{retention_days}' in JM['en']['expired.p1']
      and '{retention_days}' in J['ja']['report.foot.retention'] and '{retention_days}' in J['en']['report.foot.retention']
      and mail_i18n.has('ja', 'hold.p1') is False and mail_i18n.has('en', 'hold.p1') is False
      and mail_i18n.placeholders(JM['ja']['expired.p1']) == mail_i18n.placeholders(JM_V5['ja']['expired.p1'])
      and mail_i18n.placeholders(J['ja']['report.foot.retention']) == mail_i18n.placeholders(J_V5['ja']['report.foot.retention']))

# ---------------------------------------------------------------- B. mail_i18n business rows
section('B. mail_i18n.business_rows_no_hangul — 환불 화면 s10 이름표 중 한글 없는 행만 (v5 그대로)')
for lg in ('ja', 'en'):
    allrows = mail_i18n.refund_business_rows(lg)
    norows = mail_i18n.business_rows_no_hangul(lg)
    check(f'B1[{lg}] refund_business_rows 6행 · no_hangul = 2행 · 모든 값 한글 0',
          len(allrows) == 6 and len(norows) == 2 and all(not KO.search(v) for _, v in norows))
    check(f'B2[{lg}] no_hangul = (事業者名/Business name, 事業者登録番号/Business registration no.)',
          norows[0][1] == ('八字結' if lg == 'ja' else 'Paljagyeol')
          and norows[1][1] == '244-05-03811', norows)
check('B3 ko → [] · t(ko, ...) default 그대로',
      mail_i18n.business_rows_no_hangul('ko') == [] and mail_i18n.t('ko', 'x', 'D') == 'D')

# ---------------------------------------------------------------- C. JA/EN report_hold.html
section('C. report_hold.html — ja/en 멈춤 화면: hold.p1 없음(v5 그대로) + 사업자 정보(한글 0)')
for lg, tok, amt, cur in (('ja', 'V5JA-HOLDCITY-0001', 680, 'JPY'), ('en', 'V5EN-HOLDCITY-0001', 499, 'USD')):
    amt_txt = '¥680' if lg == 'ja' else '$4.99'
    name = 'テスト' if lg == 'ja' else 'Test'
    seed(tok, lg, amt, cur, screen_status='hold', hold_reason=latpeed.CITY_HOLD_REASON, name=name)
    r = client.get(f'/report/{tok}'); h = r.get_data(as_text=True)
    check(f'C1[{lg}] 도시 보류 200 · lang={lg} · title/brand/h1 = JSON 키',
          r.status_code == 200 and f'<html lang="{lg}">' in h and f'<title>{J[lg]["hold.title"]}</title>' in h
          and f'<div class="brand">{J[lg]["hold.brand"]}</div>' in h and f'<h1>{J[lg]["hold.h1"]}</h1>' in h)
    check(f'C2[{lg}] notice = hold.notice.city_hold · 문의 mailto · hold.p1 없음(제거 유지)',
          J[lg]['hold.notice.city_hold'] in h and mail_i18n.has(lg, 'hold.p1') is False
          and (OLD_P1_JA if lg == 'ja' else OLD_P1_EN) not in h
          and f'href="mailto:{config.CONTACT_EMAIL}"' in h and f'>{config.CONTACT_EMAIL}</a>' in h)
    refund_word = '全額返金' if lg == 'ja' else 'full refund'
    check(f'C3[{lg}] 「보내기 전 전액 환불」 문구 1회만(notice 안)', h.count(refund_word) == 1, h.count(refund_word))
    check(f'C4[{lg}] 메타 = 상품 · 금액({amt_txt}) · 주문번호(19자 lt-) · 홈 버튼 · 한글 0',
          J[lg]['hold.meta.product'].replace('{order.productName}', JA_NAME if lg == 'ja' else EN_NAME) in h
          and J[lg]['hold.meta.amount'].replace('{amount_text}', amt_txt) in h
          and J[lg]['hold.meta.order_id'].replace('{order.orderId}', lt_pid(tok)) in h
          and J[lg]['hold.btn.home'] in h and not KO.findall(h), len(KO.findall(h)))
    biz_head = mail_i18n.t(lg, 'refund.s10.h2', '')
    rows = mail_i18n.business_rows_no_hangul(lg)
    sep = '：' if lg == 'ja' else ': '
    check(f'C5[{lg}] 하단 사업자 정보 = 환불 화면 이름표 그대로(사업자정보 + 2행)',
          f'<div class="biz">' in h and f'<div class="biz-t">{biz_head}</div>' in h
          and all(f'<div class="biz-row">{lbl}{sep}{val}</div>' in h for lbl, val in rows)
          and len(rows) == 2, (biz_head, rows))
    check(f'C6[{lg}] 한글 값 4행(대표자·주소·통신판매업·호스팅)은 빠짐(한글 0 기준)',
          '인형준' not in h and '경기도' not in h and '스마일서브' not in h and '제2026' not in h)
    check(f'C7[{lg}] 산세리프 스택 + Google Fonts link',
          '"Noto Sans KR","Noto Sans JP",sans-serif' in h and 'fonts.googleapis.com' in h)
    tok2 = tok.replace('HOLDCITY', 'HOLDREV0')
    seed(tok2, lg, amt, cur, product_id='topic_9900', email_status='pending_review', deliverable_type='pdf',
         screen_status='none', name=name)
    r2 = client.get(f'/report/{tok2}'); h2 = r2.get_data(as_text=True)
    check(f'C8[{lg}] 한 권씩 확인 중 보류 200 · notice = hold.notice.pending_review · p1 없음 · 한글 0 · 전액환불 1회',
          r2.status_code == 200 and J[lg]['hold.notice.pending_review'] in h2
          and (OLD_P1_JA if lg == 'ja' else OLD_P1_EN) not in h2
          and not KO.findall(h2) and h2.count(refund_word) == 1)
    check(f'C9[{lg}] 두 보류 notice 가 서로 바뀌지 않음(city≠review) · 사업자 정보 양쪽 다',
          J[lg]['hold.notice.pending_review'] not in h and J[lg]['hold.notice.city_hold'] not in h2
          and biz_head in h2 and '244-05-03811' in h2)

# ---------------------------------------------------------------- D. JA/EN report.html
section('D. report.html — ja/en 재열람: 새 30일 문구(お届けした日から / from the day we deliver) + v5 유지')
for lg, tok, amt, cur in (('ja', 'V5JA-REPORT-0001', 680, 'JPY'), ('en', 'V5EN-REPORT-0001', 499, 'USD')):
    amt_txt = '¥680' if lg == 'ja' else '$4.99'
    name = 'テスト' if lg == 'ja' else 'Test'
    o = seed(tok, lg, amt, cur, screen_status='ready', screen_json=STUB, name=name)
    r = client.get(f'/report/{tok}'); h = r.get_data(as_text=True)
    check(f'D1[{lg}] 200 · lang={lg} · title/brand/sub = JSON',
          r.status_code == 200 and f'<html lang="{lg}">' in h and f'<title>{J[lg]["report.title"]}</title>' in h
          and f'<div class="brand">{J[lg]["report.brand"]}</div>' in h and f'<div class="sub">{J[lg]["report.sub"]}</div>' in h)
    check(f'D2[{lg}] 주문 카드 = 라벨 4개 · 금액 {amt_txt} · 주문번호(19자 lt-) · 상품명',
          all(f'<span class="k">{J[lg][k]}</span>' in h for k in
              ('report.row.amount_label', 'report.row.order_id_label', 'report.row.paymethod_label', 'report.row.createdat_label'))
          and f'<span class="v">{amt_txt}</span>' in h and lt_pid(tok) in h
          and (JA_NAME if lg == 'ja' else EN_NAME) in h)
    check(f'D3[{lg}] 정적 버튼·환불·재생성·하단 고지 = JSON 키 그대로',
          J[lg]['report.btn.screen'] in h and J[lg]['report.btn.copy'] in h and J[lg]['report.btn.retry'] in h
          and J[lg]['report.refund.label'] in h and J[lg]['report.refund.ready_hint'] in h
          and J[lg]['report.refund.summary'] in h and J[lg]['report.refund.btn'] in h and J[lg]['report.refund.hint'] in h
          and J[lg]['report.refund_closed.label'] in h and J[lg]['report.regen.btn'] in h
          and J[lg]['report.foot.disclaimer'] in h and J[lg]['report.foot.lead_bold'] in h)
    want_ret = J[lg]['report.foot.retention'].replace('{retention_days}', '30')
    check(f'D4[{lg}] retention 30일 문구 = 새 번역 그대로 · 「お届けした日から」/「from the day we deliver」 · 옛 문구 0',
          want_ret in h
          and (('お届けした日から' in h) if lg == 'ja' else ('from the day we deliver' in h))
          and (('お支払いの日から' not in h) if lg == 'ja' else ('day of payment' not in h.lower()))
          and J[lg]['report.foot.lead'] in h and J[lg]['report.regen.hint'] in h
          and f'href="mailto:{config.CONTACT_EMAIL}"' in h, want_ret)
    check(f'D5[{lg}] 결제수단 라벨 = card + PayPal (카카오페이·토스페이 없음)',
          '"report.paylabel.paypal": "PayPal"' in h and '"report.paylabel.card":' in h
          and 'kakaopay' not in h.lower() and 'tosspay' not in h.lower() and '카카오' not in h and '토스' not in h)
    check(f'D6[{lg}] PDF 버튼·다운로드·링크 다시 찾기 미노출',
          'downloadBtn' not in h and 'report.btn.download' not in h and 'report.status.pdf_' not in h
          and '/checkout#find' not in h and 'report.foot.find_link' not in h and 'report.foot.pdf_lifetime' not in h)
    check(f'D7[{lg}] 한글 0 · 참고용/参考用 0 · {amt_txt} 있음', not KO.findall(h)
          and '참고용' not in h and '参考用' not in h and amt_txt in h, len(KO.findall(h)))
    check(f'D8[{lg}] JS 사전 T 내장(135키) · lang/locale 상수 · {J[lg]["report.status.loading"]}',
          '"report.status.loading"' in h and f'const LANG = "{lg}";' in h
          and (('const LOCALE = "ja-JP";') if lg == 'ja' else ('const LOCALE = "en-US";')) in h
          and '"email.subject.newyear_990"' in h and J[lg]['report.status.loading'] in h
          and mail_i18n.string_map(lg).get('report.status.loading') == J[lg]['report.status.loading'])
    check(f'D9[{lg}] regenLeft 자리표시자 안 남음',
          J[lg]['report.regen.summary'].replace('{regenLeft}', '') in h and '{regenLeft}</summary>' not in h)
    check(f'D10[{lg}] v5 유지: .main font-family:inherit · .v.oid 12px nowrap · #errBox report.err.* · render() 뒤 표시',
          'font-family:inherit' in tpl_r_ja and '<span class="v oid">{{ order.orderId }}</span>' in tpl_r_ja
          and '.row .v.oid { font-size:12px; white-space:nowrap; word-break:normal; overflow-wrap:normal; }' in tpl_r_ja
          and 'j.error.message' not in tpl_r_ja and "T['report.err.retry_fail']" in tpl_r_ja
          and "if (errMsg) { $('errBox').hidden = false; $('errBox').textContent = errMsg; }" in tpl_r_ja)

check('D11 report.html ja/en 분기 = v5 와 0줄 차이(해외 화면 무변경 — 번역 JSON 으로만 문구 변경)',
      tpl_r_ja == v5_r_ja)
r_lines_v5 = v5_r_ko.splitlines(); r_lines_v6 = tpl_r_ko.splitlines()
r_diff = [(i + 1, a, b) for i, (a, b) in enumerate(zip(r_lines_v5, r_lines_v6)) if a != b]
check('D12 report.html KO 분기 = 딱 1줄(결제일로부터 → 처음 받은 날부터) · 줄 수 동일 · 그 외 0',
      len(r_lines_v5) == len(r_lines_v6) and len(r_diff) == 1
      and '결제일로부터' in r_diff[0][1] and '처음 받은 날부터' in r_diff[0][2],
      [(n, a[:80], b[:80]) for n, a, b in r_diff])
check('D13 report_expired.html ja/en 분기 = v5 와 0줄 차이(expired.p1 문구는 JSON 으로 바뀜)',
      tpl_e_ja == v5_e_ja)
e_lines_v5 = v5_e_ko.splitlines(); e_lines_v6 = tpl_e_ko.splitlines()
e_diff = [(i + 1, a, b) for i, (a, b) in enumerate(zip(e_lines_v5, e_lines_v6)) if a != b]
check('D14 report_expired.html KO 분기 = 딱 1줄(결제일로부터 → 처음 받은 날부터) · 줄 수 동일 · 그 외 0',
      len(e_lines_v5) == len(e_lines_v6) and len(e_diff) == 1
      and '결제일로부터' in e_diff[0][1] and '처음 받은 날부터' in e_diff[0][2],
      [(n, a[:80], b[:80]) for n, a, b in e_diff])
check('D15 report_hold.html = v5 와 0바이트 동일(무변경) · screen.html 도 0바이트 동일(범위 밖 — 결제일로부터 문구 잔존 기록)',
      tpl_h_all == v5_h and (OUT / 'checkout' / 'templates' / 'screen.html').read_bytes()
      == (W / 'base' / 'v5' / 'checkout' / 'templates' / 'screen.html').read_bytes()
      and tpl_s_all.count('결제일로부터') == 2)

# ---------------------------------------------------------------- E. KO 회귀 + 파일·코드 확인
section('E. KO 회귀 — v5 대비 문구 2곳만 변경 · 바뀐 파일 9개 · 30일 기준 코드')
rc_path = QA / 'render_checks.json'
if rc_path.exists():
    rc = json.loads(rc_path.read_text(encoding='utf-8'))
    k = rc['ko']
    check('E1 KO 렌더 22종(v5 base 대조) — 문구 되돌리면 22/22 0바이트 동일 · 바뀐 키 = report.html 8 + report_expired 1',
          k['identical_after_reverse'] is True and k['total'] == 22 and k['report_total'] == 11
          and k['changed_keys'] == ['report::order', 'report::expired', 'report::refunded', 'report::pending',
                                    'report::failed', 'report::cancelled', 'report::screen_failed', 'report::opened',
                                    'expired_screen::expired']
          and k['new_phrase_total_v6'] == 9 and k['old_left_v6'] == ['screen::order'], k)
else:
    check('E0 render_checks.json 없음(render_virtual_order_v6.py 먼저 실행)', False)

base_v5 = W / 'base' / 'v5' / 'checkout'
changed, same = [], 0
for p in sorted((OUT / 'checkout').rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:
        continue
    rel = p.relative_to(OUT / 'checkout')
    q = base_v5 / rel
    if not q.exists() or q.read_bytes() != p.read_bytes():
        changed.append(str(rel))
    else:
        same += 1
EXPECT_CHANGED = ['app.py', 'db.py', 'delivery.py', 'i18n/mail_refund_ja_en.json', 'i18n/report_hold_ja_en.json',
                  'library_api.py', 'maintenance.py', 'templates/report.html', 'templates/report_expired.html']
check('E2 v5 → v6 바뀐 파일 = 딱 9개(나머지 23개 0바이트 동일 · 제거 0)',
      changed == EXPECT_CHANGED and same == 23, (changed, same))

app_src = (OUT / 'checkout' / 'app.py').read_text(encoding='utf-8')
db_src = (OUT / 'checkout' / 'db.py').read_text(encoding='utf-8')
del_src = (OUT / 'checkout' / 'delivery.py').read_text(encoding='utf-8')
lib_src = (OUT / 'checkout' / 'library_api.py').read_text(encoding='utf-8')
mnt_src = (OUT / 'checkout' / 'maintenance.py').read_text(encoding='utf-8')
check('E3 app.is_expired = db.retention_base_iso (first_delivered_at → paid_at → created_at) · 옛 paid_at 기준 0',
      'base = _dt(db.retention_base_iso(o))' in app_src
      and 'base = _dt(o.get("paid_at")) or _dt(o.get("created_at"))' not in app_src)
check('E4 db: SCHEMA·_MIGRATE_COLUMNS 에 first_delivered_at · RETENTION_BASE_SQL = COALESCE(first_delivered_at, paid_at, created_at) · list_purgeable 이 그 SQL 사용',
      'first_delivered_at TEXT' in db_src
      and '"first_delivered_at": "TEXT"' in db_src
      and 'RETENTION_BASE_SQL = "COALESCE(first_delivered_at, paid_at, created_at)"' in db_src
      and 'f"AND {RETENTION_BASE_SQL} <= ? ORDER BY id"' in db_src
      and 'AND COALESCE(paid_at, created_at) <= ? ORDER BY id' not in db_src)
check('E5 db.complete_email = first_delivered_at=COALESCE(first_delivered_at, ?) — 최초 1회만 기록(재발송 불변)',
      'first_delivered_at=COALESCE(first_delivered_at, ?)' in db_src)
check('E6 delivery._expired · library_api._order_open_state = db.retention_base_iso (같은 기준)',
      'datetime.fromisoformat(db.retention_base_iso(order))' in del_src
      and 'base = _dt(db.retention_base_iso(order))' in lib_src)
check('E7 maintenance.purge_expired_orders = db.list_purgeable(cutoff) 그대로 · 같은 기준 주석 · 다른 파기 조회 없음',
      'rows = db.list_purgeable(cutoff)' in mnt_src and 'first_delivered_at' in mnt_src
      and 'list_purgeable' in mnt_src and mnt_src.count('list_purgeable(') == 1)
check('E8 결제 SLA(paid_at 기준)는 그대로 — list_sla_exceeded · list_delay_exceeded · app over_sla 는 COALESCE(paid_at, created_at)/paid_at 유지',
      db_src.count('AND COALESCE(paid_at, created_at) <= ?') == 2
      and 'paid_at = _dt(o.get("paid_at")) or _dt(o.get("created_at"))' in app_src)
check('E9 mock backdate 도 first_delivered_at 을 같이 돌린다',
      'if order.get("first_delivered_at"):' in app_src
      and 'fields["first_delivered_at"] = shift(order["first_delivered_at"])' in app_src)
check('E10 public_order 키 변화 0 (KO 렌더 bytes 영향 없음) — public_order 에 firstDeliveredAt 없음',
      'firstDeliveredAt' not in app_src)

# ---------------------------------------------------------------- G. 가상 주문 렌더
section('G. 가상 주문 렌더(qa/render_checks.json) — ja/en 한글 0 · 새 문구 · 지연 발송 200 / 만료 410')
if rc_path.exists():
    rc = json.loads(rc_path.read_text(encoding='utf-8'))
    for lg, amt in (('ja', '¥680'), ('en', '$4.99')):
        c = rc['langs'][lg]
        check(f'G1[{lg}] report · hold_city · hold_review · expired · delayed · pdf_expired 한글 0',
              all(c[k] == 0 for k in ('report_hangul', 'hold_city_hangul', 'hold_review_hangul',
                                      'expired_hangul', 'delayed_hangul', 'pdf_expired_hangul')),
              (c['report_hangul'], c['hold_city_hangul'], c['hold_review_hangul'], c['expired_hangul'], c['delayed_hangul']))
        rh = (QA / 'renders' / f'{lg}_report.html').read_text(encoding='utf-8')
        ch = (QA / 'renders' / f'{lg}_report_hold_city.html').read_text(encoding='utf-8')
        rv = (QA / 'renders' / f'{lg}_report_hold_review.html').read_text(encoding='utf-8')
        eh = (QA / 'renders' / f'{lg}_report_expired.html').read_text(encoding='utf-8')
        dh = (QA / 'renders' / f'{lg}_report_delayed.html').read_text(encoding='utf-8')
        check(f'G2[{lg}] 금액 {amt} · report/delayed 200 · expired 410 · pdf_expired 410 · 주문번호 19자 lt-',
              amt in rh and amt in ch and amt in rv and c['report_status'] == 200
              and c['hold_city_status'] == 200 and c['hold_review_status'] == 200
              and c['expired_status'] == 410 and c['delayed_status'] == 200 and c['pdf_expired_status'] == 410
              and c['report_payment_id'] in rh and len(c['report_payment_id']) == 19)
        want_foot = mail_i18n.t(lg, 'report.foot.retention', '').replace('{retention_days}', '30')
        want_exp = mail_i18n.t(lg, 'expired.p1', '').replace('{retention_days}', '30')
        phrase_ok = (('お届けした日から' in rh and 'お届けした日から' in eh and 'お届けした日から' in dh
                      and 'お届けした日から' in (QA / 'renders' / f'{lg}_expired_api.txt').read_text(encoding='utf-8'))
                     if lg == 'ja' else
                     ('from the day we deliver' in rh and 'from the day we deliver' in eh and 'from the day we deliver' in dh
                      and 'from the day we deliver' in (QA / 'renders' / f'{lg}_expired_api.txt').read_text(encoding='utf-8')))
        check(f'G3[{lg}] 렌더 문구: report/delayed foot = 「お届けした日から」/「from the day we deliver」 · expired/PDF 만료도 동일 · 옛 문구 0',
              want_foot in rh and want_foot in dh and want_exp in eh and want_exp in dh + eh
              and c['foot_phrase_in_report'] is True and c['foot_phrase_in_delayed'] is True
              and c['expired_phrase_in_page'] is True and c['expired_phrase_in_pdf'] is True
              and c['old_wording_in_report'] is False and c['old_wording_in_expired'] is False
              and c['old_wording_in_pdf_expired'] is False and phrase_ok, (want_foot, want_exp))
        check(f'G4[{lg}] hold notice = JSON 값 그대로 · 사업자 정보 2행 · hold.p1 키 없음',
              c['hold_city_notice'] in ch and c['hold_review_notice'] in rv
              and c['biz_head'] in ch and c['biz_head'] in rv
              and all(v in ch for _, v in c['biz_rows']) and len(c['biz_rows']) == 2
              and c['hold_has_p1_key'] is False)
        check(f'G5[{lg}] 지연 발송(결제 40일 전 · 처음 받은 때 10일 전) = 200 재열람(만료 아님)',
              c['delayed_status'] == 200 and len(dh) == len(rh) and len(dh) > 5000)
else:
    check('G0 render_checks.json 없음', False)

# ---------------------------------------------------------------- N. 30일 기준 신규 3시나리오
section('N. 30일 기준 = 처음 받은 때(first_delivered_at) — 마이그레이션 + 신규 3시나리오')

# N0 마이그레이션: v5 스키마의 기존 DB → init_db 시 first_delivered_at 자동 추가 · 기존 행 보존 · 멱등
legacy_dir = TMP / 'legacy'; legacy_dir.mkdir(parents=True, exist_ok=True)
legacy_db = legacy_dir / 'checkout.db'
v5_db_src = (W / 'base' / 'v5' / 'checkout' / 'db.py').read_text(encoding='utf-8')
m = re.search(r'SCHEMA = """(.*?)"""', v5_db_src, re.S)
assert m, 'v5 SCHEMA not found'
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
check('N0a v5 스키마 기존 DB 마이그레이션 — first_delivered_at 컬럼 자동 추가 · 기존 행·값 보존 · 새 컬럼 NULL',
      'first_delivered_at' in cols_after and legacy_row is not None
      and legacy_row.get('first_delivered_at') is None
      and legacy_row.get('paid_at') == iso(NOW - timedelta(days=3))
      and legacy_row.get('product_name') == '2027 신년운세 (화면으로 보기)')
db.init_db(str(legacy_db))
db.init_db(orig_db)
cols_back = [r[1] for r in sqlite3.connect(orig_db).execute('PRAGMA table_info(orders)').fetchall()]
check('N0b init_db 두 번 호출 멱등(오류 0) · 테스트 DB 복귀 후에도 컬럼 존재 · 기존(v5) 데이터는 first_delivered_at NULL',
      'first_delivered_at' in cols_back and db.get_by_token('LEGACY-ORDER-0001') is None)

# ---- ① 결제 후 이틀 지연 발송 → 발송일 + 30일 전엔 만료/파기 아님, 이후에만 만료/파기
t1 = 'V6-N1-DELAY2D-000001'
seed(t1, 'ko', paid_at=NOW - timedelta(days=2), screen_status='ready', screen_json=STUB,
     email_status='queued', product_name='2027 신년운세 (화면으로 보기)')
pre = db.get_by_token(t1)
check('N1a [①] 결제 2일 전 주문 · 발송 전 first_delivered_at NULL · 만료 아님(paid 2일)',
      pre.get('first_delivered_at') is None and appmod.is_expired(pre) is False)
t_before = datetime.now(timezone.utc)
res1 = delivery.deliver(t1)
t_after = datetime.now(timezone.utc)
o1 = db.get_by_token(t1)
fd1 = datetime.fromisoformat(o1['first_delivered_at']) if o1.get('first_delivered_at') else None
check('N1b [①] 발송 성공 → first_delivered_at = 지금(메일 나간 시각) 기록 · email_sent_at 과 같음 · paid_at(2일 전)과 다름',
      res1.get('sent') is True and o1['email_status'] == 'sent' and fd1 is not None
      and o1['email_sent_at'] == o1['first_delivered_at']
      and abs((fd1 - t_before).total_seconds()) <= 5 and (t_after - fd1).total_seconds() <= 5
      and o1['first_delivered_at'] != o1['paid_at'],
      (res1, o1.get('first_delivered_at'), o1.get('email_sent_at'), o1.get('paid_at')))

t2 = 'V6-N1-BOUNDARY-0001'
deliv_d0 = NOW - timedelta(days=29, hours=22)     # 결제 32일 전 + 2일 지연 발송 = 29일 22시간 전
seed(t2, 'ko', paid_at=NOW - timedelta(days=32), screen_status='ready', screen_json=STUB,
     email_status='sent', first_delivered_at=deliv_d0, email_sent_at=iso(deliv_d0),
     product_name='2027 신년운세 (화면으로 보기)')
o2 = db.get_by_token(t2)
cutoff = iso(NOW - timedelta(days=30))
purgeable = {r['order_token'] for r in db.list_purgeable(cutoff)}
r_rep2 = client.get(f'/report/{t2}')
r_api2 = client.get(f'/api/orders/{t2}')
check('N1c [①] 결제 32일 전 · 발송일(29일 22시간 전) 기준 30일 전 → 만료 아님 (paid_at 만 보면 만료일 것)',
      appmod.is_expired(o2, NOW) is False and appmod.is_expired(o2, NOW + timedelta(hours=1)) is False
      and appmod.is_expired(o2, NOW + timedelta(hours=2)) is True
      and delivery._expired(o2) is False)
check('N1d [①] 재열람 /report/<token> 200 · /api/orders/<token> 200 (410 아님)',
      r_rep2.status_code == 200 and r_api2.status_code == 200, (r_rep2.status_code, r_api2.status_code))
check('N1e [①] 파기 대상 조회(list_purgeable)에 없음 · maintenance.purge_expired_orders(NOW) 가 파기하지 않음',
      t2 not in purgeable
      and t2 not in maintenance.purge_expired_orders(NOW)['tokens']
      and db.get_by_token(t2).get('purged_at') is None)
# 30일 경계: 발송 30일+1분 전 → 만료
db.update_order(t2, first_delivered_at=iso(NOW - timedelta(days=30, minutes=1)),
                email_sent_at=iso(NOW - timedelta(days=30, minutes=1)))
o2b = db.get_by_token(t2)
purgeable2 = {r['order_token'] for r in db.list_purgeable(cutoff)}
check('N1f [①] 발송 30일+1분 경과 → 만료 True · /report 410 · 파기 대상에 포함',
      appmod.is_expired(o2b, NOW) is True and client.get(f'/report/{t2}').status_code == 410
      and t2 in purgeable2)
p_res = maintenance.purge_expired_orders(NOW)
o2c = db.get_by_token(t2)
check('N1g [①] maintenance 파기 실행 → tokens 포함 · purged_at 기록 · birth_json {} · /report 410',
      t2 in p_res['tokens'] and o2c.get('purged_at') and o2c.get('purge_reason') == 'retention_expired'
      and o2c.get('birth_json') == '{}' and client.get(f'/report/{t2}').status_code == 410,
      (o2c.get('purged_at'), o2c.get('purge_reason')))
# ①② 경계 한 판 더: 발송 29일 23시간 59분 전 → 아직 아님(데이터로 확인)
t2b = 'V6-N1-BOUNDARY2-001'
seed(t2b, 'ko', paid_at=NOW - timedelta(days=32), screen_status='ready', screen_json=STUB, email_status='sent',
     first_delivered_at=NOW - timedelta(days=29, hours=23, minutes=59),
     product_name='2027 신년운세 (화면으로 보기)')
check('N1h [①] 발송 29일 23시간 59분 경과 = 아직 만료 아님 · 발송 30일 0분 정확히 = 만료(>=)',
      appmod.is_expired(db.get_by_token(t2b), NOW) is False
      and appmod.is_expired(dict(db.get_by_token(t2b), first_delivered_at=iso(NOW - timedelta(days=30))), NOW) is True)

# ---- ② 재발송·재열람해도 first_delivered_at·만료일 불변
t3 = 'V6-N2-RESEND-000001'
seed(t3, 'ko', paid_at=NOW - timedelta(days=29), screen_status='ready', screen_json=STUB,
     email_status='queued', product_name='2027 신년운세 (화면으로 보기)')
r_send1 = delivery.deliver(t3)
o3 = db.get_by_token(t3)
check('N2a [②] 첫 발송 → first_delivered_at 기록 · email_attempts 1',
      r_send1.get('sent') is True and o3.get('first_delivered_at') and int(o3.get('email_attempts') or 0) == 1
      and o3.get('email_status') == 'sent', (r_send1, o3.get('email_attempts')))
# 첫 발송이 29일 전이었다고 놓고(경계 확인용) — 만료일 = first_delivered_at + 30일 = NOW + 1일
first_val = iso(NOW - timedelta(days=29))
db.update_order(t3, first_delivered_at=first_val, email_sent_at=first_val)
o3 = db.get_by_token(t3)
expiry_before = datetime.fromisoformat(o3['first_delivered_at']) + timedelta(days=30)
sink = TMP / 'sink'
mails_before = len(list(sink.glob('*.eml'))) if sink.exists() else 0
# 재발송 #1 — 이미 보낸 주문을 큐에 다시 넣고 delivery.deliver
db.update_order(t3, email_status='queued')
r_send2 = delivery.deliver(t3)
o3b = db.get_by_token(t3)
expiry_after1 = datetime.fromisoformat(o3b['first_delivered_at']) + timedelta(days=30)
mails_after1 = len(list(sink.glob('*.eml'))) if sink.exists() else 0
check('N2b [②] 재발송 #1 — 실제로 다시 나감(email_attempts 2 · email_sent_at 갱신 · sink +1)',
      r_send2.get('sent') is True and not r_send2.get('already')
      and int(o3b.get('email_attempts') or 0) == 2 and o3b['email_sent_at'] != first_val
      and mails_after1 == mails_before + 1, (r_send2, o3b.get('email_attempts'), mails_after1 - mails_before))
check('N2c [②] 재발송해도 first_delivered_at = 처음 값 그대로 · 만료일(first+30일) 불변',
      o3b['first_delivered_at'] == first_val and expiry_after1 == expiry_before)
# 재발송 #2 + 재열람(페이지·화면 API)
db.update_order(t3, email_status='queued')
r_send3 = delivery.deliver(t3)
o3c = db.get_by_token(t3)
r_pg3 = client.get(f'/report/{t3}')
r_sc3 = client.get(f'/report/{t3}/screen')
o3d = db.get_by_token(t3)
check('N2d [②] 재발송 #2 + 재열람(GET report·screen) 후에도 first_delivered_at 불변 · email_attempts 3',
      r_send3.get('sent') is True and int(o3c.get('email_attempts') or 0) == 3
      and r_pg3.status_code == 200 and r_sc3.status_code == 200
      and o3d['first_delivered_at'] == first_val
      and datetime.fromisoformat(o3d['first_delivered_at']) + timedelta(days=30) == expiry_before,
      (o3d.get('first_delivered_at'), first_val))
check('N2e [②] 재발송 후 만료 판정도 처음 받은 때 기준 — 지금은 아님(29일)·NOW+2일엔 만료(31일) (재발송 시각으로 늘어났다면 False)',
      appmod.is_expired(o3d, NOW) is False and appmod.is_expired(o3d, NOW + timedelta(days=2)) is True
      and delivery._expired(o3d) is False)
# 재발송 해도 이 주문은 지금은 파기 대상 아님(만료 전)
check('N2f [②] 재발송해도 지금 파기 대상 아님(list_purgeable 미포함)',
      t3 not in {r['order_token'] for r in db.list_purgeable(cutoff)})

# ---- ③ 옛 주문(first_delivered_at IS NULL) → paid_at 폴백 (없으면 created_at)
legacy_specs = [
    ('V6-N3-OLD-31D-00001', dict(paid_at=NOW - timedelta(days=31)), True),
    ('V6-N3-OLD-29D-00001', dict(paid_at=NOW - timedelta(days=29)), False),
    ('V6-N3-CREATED-31-001', dict(paid_at=None, created_at=NOW - timedelta(days=31)), True),
    ('V6-N3-CREATED-29-001', dict(paid_at=None, created_at=NOW - timedelta(days=29)), False),
    ('V6-N3-FIRST-WIN-001', dict(paid_at=NOW - timedelta(days=40), first_delivered_at=NOW - timedelta(days=5)), False),
    ('V6-N3-FIRST-OLD-001', dict(paid_at=NOW - timedelta(days=5), first_delivered_at=NOW - timedelta(days=31)), True),
]
state_rows = {}
for tok, kw, want_exp in legacy_specs:
    kw2 = dict(kw)
    seed(tok, 'ko', screen_status='ready', screen_json=STUB, email_status='sent',
         product_name='2027 신년운세 (화면으로 보기)', **kw2)
    o = db.get_by_token(tok)
    exp_app = appmod.is_expired(o, NOW)
    exp_del = delivery._expired(o)
    openable, reason, _, _ = library_api._order_open_state(o)
    in_purge = tok in {r['order_token'] for r in db.list_purgeable(cutoff)}
    state_rows[tok] = dict(want=want_exp, app=exp_app, deliv=exp_del, lib_reason=reason, openable=openable, purge=in_purge)
    check(f'N3[{tok}] 폴백(first={o.get("first_delivered_at") is not None} · paid={o.get("paid_at") is not None} · created={o.get("created_at")}) → 만료 {want_exp} · 앱·배달·보관함·파기 모두 같은 판정',
          exp_app is want_exp and exp_del is want_exp and (reason == 'expired') is want_exp
          and openable is (not want_exp) and in_purge is want_exp, state_rows[tok])
t_old31, t_old29, t_cr31, t_cr29, t_fw, t_fo = [s[0] for s in legacy_specs]
check('N3a [③] 옛 주문(first NULL · paid 31일) = 만료 · /report 410 · paid 29일 = 200',
      client.get(f'/report/{t_old31}').status_code == 410 and client.get(f'/report/{t_old29}').status_code == 200)
check('N3b [③] paid_at 도 없으면 created_at 폴백 (created 31일 → 만료 · 29일 → 아님)',
      state_rows[t_cr31]['app'] is True and state_rows[t_cr29]['app'] is False)
check('N3c [③] first_delivered_at 이 있으면 paid_at 보다 우선 (paid 40일·처음 5일 → 아님 / paid 5일·처음 31일 → 만료)',
      state_rows[t_fw]['app'] is False and state_rows[t_fo]['app'] is True
      and client.get(f'/report/{t_fw}').status_code == 200
      and client.get(f'/report/{t_fo}').status_code == 410)

# N4 파기 실행도 같은 기준 — 지연 발송 주문은 안 지우고, 처음 받은 지 30일 지난 주문만 지운다
p2 = maintenance.purge_expired_orders(NOW)
purged_now = set(p2['tokens'])
o_fw = db.get_by_token(t_fw); o_fo = db.get_by_token(t_fo)
o_old31 = db.get_by_token(t_old31); o_cr31 = db.get_by_token(t_cr31); o_cr29 = db.get_by_token(t_cr29)
check('N4 [③+파기] purge_expired_orders(NOW) — 만료(paid31·created31·first31)만 실제 파기 · paid 40일이라도 처음 5일은 보존(200)',
      {t_old31, t_cr31, t_fo} <= purged_now
      and not ({t_old29, t_cr29, t_fw} & purged_now)
      and o_fw.get('purged_at') is None and client.get(f'/report/{t_fw}').status_code == 200
      and o_fo.get('purged_at') is not None and o_fo.get('purge_reason') == 'retention_expired'
      and o_old31.get('purged_at') is not None and o_cr31.get('purged_at') is not None
      and o_cr29.get('purged_at') is None,
      sorted(purged_now)[:20])

# N5 mock backdate 도 first_delivered_at 을 같이 돌린다
t4 = 'V6-N5-BACKDATE-0001'
seed(t4, 'ko', paid_at=NOW, screen_status='ready', screen_json=STUB, email_status='sent',
     first_delivered_at=NOW, email_sent_at=iso(NOW), product_name='2027 신년운세 (화면으로 보기)')
rb = client.post(f'/api/mock/orders/{t4}/backdate', json={'daysAgo': 10})
o4 = db.get_by_token(t4)
d_fd = (datetime.fromisoformat(o4['first_delivered_at']) - datetime.fromisoformat(iso(NOW - timedelta(days=10)))).total_seconds()
d_pd = (datetime.fromisoformat(o4['paid_at']) - datetime.fromisoformat(iso(NOW - timedelta(days=10)))).total_seconds()
check('N5 mock backdate(daysAgo 10) → first_delivered_at·paid_at 함께 10일 전으로 이동(만료 테스트 호환)',
      rb.status_code == 200 and abs(d_fd) <= 5 and abs(d_pd) <= 5, (rb.status_code, d_fd, d_pd))

# N6 발송 실패·미설정은 first_delivered_at 을 기록하지 않는다 — 성공한 첫 발송에만 기록
t5 = 'V6-N6-FAILNOSET-001'
seed(t5, 'ko', paid_at=NOW, screen_status='ready', screen_json=STUB, email_status='queued',
     product_name='2027 신년운세 (화면으로 보기)')
orig_send = delivery.mailer.send_email
try:
    delivery.mailer.send_email = lambda **kw: {'sent': False, 'reason': 'not_configured'}
    rf = delivery.deliver(t5)
finally:
    delivery.mailer.send_email = orig_send
o5 = db.get_by_token(t5)
check('N6a 발송 실패(not_configured) → first_delivered_at NULL 유지 · email_status not_configured',
      rf.get('sent') is False and o5.get('first_delivered_at') is None and o5.get('email_status') == 'not_configured',
      (rf, o5.get('email_status'), o5.get('first_delivered_at')))
db.enqueue_email(t5)
rs = delivery.deliver(t5)
o5b = db.get_by_token(t5)
check('N6b 키 등록 뒤 재발송 성공 → 그때가 first_delivered_at(처음 받은 때) · email_sent_at 과 같음',
      rs.get('sent') is True and o5b.get('first_delivered_at') and o5b['first_delivered_at'] == o5b['email_sent_at'])

# ---------------------------------------------------------------- H. 패치 매니페스트
section('H. 패치 매니페스트(patch/) 확인')
pm_path = QA / 'patch_manifest_v6.json'
if pm_path.exists():
    pm = json.loads(pm_path.read_text(encoding='utf-8'))
    check('H1 바뀐 9파일 md5·크기 기록 · DIFF_vs_v5.patch 존재 · 제거 0 · 동일 23',
          len(pm['changed']) == 9 and (W / 'patch' / 'DIFF_vs_v5.patch').exists()
          and pm['removed'] == [] and pm['unchanged_count'] == 23
          and all(v['v6']['md5'] and v['v6']['bytes'] > 0 for v in pm['changed'].values()), list(pm['changed']))
    for rel in pm['changed']:
        check(f'H2[{rel}] 패치 사본 = out 사본과 0바이트 동일',
              (W / 'patch' / 'checkout' / rel).read_bytes() == (OUT / 'checkout' / rel).read_bytes())
    im = json.loads((QA / 'inputs_meta.json').read_text(encoding='utf-8'))
    check('H3 inputs_meta = 새 첨부 2파일 md5·sha256·Discord 메시지 id 1586648328089632869',
          im['source_message_id'] == '1586648328089632869'
          and im['mail_refund_ja_en.json']['md5'] == NEW_MD5['mail_refund_ja_en.json']
          and im['report_hold_ja_en.json']['md5'] == NEW_MD5['report_hold_ja_en.json'])
else:
    check('H0 patch_manifest_v6.json 없음(make_patch_v6.py 먼저 실행)', False)

# ---------------------------------------------------------------- 요약
passed = sum(1 for r in RESULTS if r['ok'])
(QA / 'unit_tests.json').write_text(json.dumps({'passed': passed, 'failed': len(RESULTS) - passed, 'total': len(RESULTS),
                                                'results': RESULTS}, ensure_ascii=False, indent=1), encoding='utf-8')
print('\n== TOTAL %d PASS / %d FAIL' % (passed, len(RESULTS) - passed))
sys.exit(0 if passed == len(RESULTS) else 1)
