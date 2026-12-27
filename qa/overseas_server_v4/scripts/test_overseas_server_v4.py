# -*- coding: utf-8 -*-
"""해외(JA/EN) 서버 v4 — report.html · report_hold.html 언어 분기(report_hold_ja_en.json) + KO report.foot.disclaimer 사본 패치.

전부 사본(out/checkout)에서만 실행. 라이브 서버·외부 호출 0 (임시 SQLite + Flask test client).
결과: qa/unit_tests.json
"""
import hashlib
import json
import os
import pathlib
import re
import sys
import tempfile
import uuid
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v4-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'; QA.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov4-unit-'))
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
from checkout import app as appmod, config, db, delivery, latpeed, mail_i18n  # noqa: E402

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
JA_NAME = mail_i18n.t('ja', 'email.product_name.newyear_990', '')
EN_NAME = mail_i18n.t('en', 'email.product_name.newyear_990', '')
OLD_D = '팔자결 · 방향을 살피는 참고용 이야기이며, 건강·법·돈 결정은 전문가와 상의해 주세요.'
NEW_D = '팔자결 · 건강·법·돈 결정은 전문가와 상의해 주세요.'


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


NOW = datetime.now(timezone.utc)


def seed(token, lang, amount=680, currency='JPY', paid_at=None, status='paid', name='テスト',
         product_id='newyear_990', product_name=None, deliverable_type='screen', screen_status='none',
         screen_json=None, email_status='none', **extra):
    paid_at = paid_at or NOW
    if product_name is None:
        product_name = JA_NAME if lang == 'ja' else EN_NAME if lang == 'en' else '2027 신년운세 (화면으로 보기)'
    fields = {
        'order_token': token, 'payment_id': 'PAY-' + token, 'idempotency_key': 'IDEM-' + token,
        'payload_hash': 'H-' + token, 'product_id': product_id, 'product_name': product_name,
        'amount': amount, 'currency': currency, 'status': status, 'requested_pay_method': 'card',
        'paid_method': 'card', 'topic': 'newyear', 'lang': lang, 'customer_name': name,
        'birth_json': json.dumps({'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'calendar': 'solar', 'city': 'Osaka'}),
        'deliverable_type': deliverable_type, 'screen_status': screen_status, 'pdf_status': 'none',
        'screen_json': screen_json, 'email_to': 'test@example.invalid', 'email_status': email_status,
        'created_at': iso(paid_at), 'updated_at': iso(paid_at), 'paid_at': iso(paid_at) if status != 'pending' else None,
        'entry_channel': 'unknown',
    }
    fields.update(extra)
    db.create_order(fields)
    return db.get_by_token(token)


STUB = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': 'stub',
                   'data': {'html': '<div>stub</div>', 'css': '', 'check': {}}}, ensure_ascii=False)

# ---------------------------------------------------------------- A. 입력 JSON
section('A. report_hold_ja_en.json — 입력 그대로 · 키/값/자리표시자')
check('A1 report_hold_ja_en.json md5 = 58a3a3d708887b0c828d2b902455db71 (Discord 1586629146623352943 첨부 그대로)',
      hashlib.md5(RPATH.read_bytes()).hexdigest() == '58a3a3d708887b0c828d2b902455db71'
      and RPATH.read_bytes() == (W / 'inputs' / 'report_hold_ja_en.json').read_bytes(),
      hashlib.md5(RPATH.read_bytes()).hexdigest())
check('A2 top 키 ja/en 두 벌 · 각 77키 · 두 벌 키 집합 완전 일치', set(J) == {'ja', 'en'}
      and len(J['ja']) == 77 and len(J['en']) == 77 and set(J['ja']) == set(J['en']),
      (sorted(J), len(J['ja']), len(J['en'])))
check('A3 ja/en 값에 한글 0 · JSON 문자열에 참고용/参考用 0',
      not any(KO.search(v) for lg in ('ja', 'en') for v in J[lg].values())
      and '참고용' not in json.dumps(J, ensure_ascii=False) and '参考用' not in json.dumps(J, ensure_ascii=False))
PH = re.compile(r'\{([a-zA-Z0-9_.]+)\}')
check('A4 자리표시자 ja/en 동일 · report.row.amount_value = {amount_text} · hold.meta.amount 에 {amount_text}',
      all(sorted(PH.findall(J['ja'][k])) == sorted(PH.findall(J['en'][k])) for k in J['ja'])
      and J['ja']['report.row.amount_value'] == '{amount_text}' and J['en']['report.row.amount_value'] == '{amount_text}'
      and '{amount_text}' in J['ja']['hold.meta.amount'] and '{amount_text}' in J['en']['hold.meta.amount'])
check('A5 report.paylabel.paypal 있음(PayPal) · report.paylabel.card 있음',
      J['ja'].get('report.paylabel.paypal') == 'PayPal' and J['en'].get('report.paylabel.paypal') == 'PayPal'
      and bool(J['ja'].get('report.paylabel.card')) and bool(J['en'].get('report.paylabel.card')),
      (J['ja'].get('report.paylabel.paypal'), J['en'].get('report.paylabel.paypal')))
absent = ['report.btn.download', 'report.paylabel.kakaopay', 'report.paylabel.tosspay', 'report.foot.find_link',
          'report.foot.pdf_lifetime', 'report.status.pdf_ready.title', 'report.status.pdf_ready.msg',
          'report.status.pdf_failed.title', 'report.status.pdf_creating.title', 'report.status.pdf_creating.msg',
          'report.foot.retention_unlimited']
check('A6 PDF·카카오페이·토스페이·링크 다시 찾기 키 없음(해외 분기 미노출 — JSON 에서 빠진 17키)',
      all(k not in J['ja'] for k in absent), [k for k in absent if k in J['ja']])
check('A7 하단 고지(report.foot.disclaimer) ja/en — 参考用 없음 · 전문가 상의 문장',
      '参考用' not in J['ja']['report.foot.disclaimer'] and '専門家' in J['ja']['report.foot.disclaimer']
      and '参考' not in J['ja']['report.foot.disclaimer']
      and 'consult' in J['en']['report.foot.disclaimer'] and 'reference' not in J['en']['report.foot.disclaimer'].lower())
check('A8 hold.notice.pending_review / hold.notice.city_hold 둘 다 있고 서로 다름',
      bool(J['ja'].get('hold.notice.pending_review')) and bool(J['ja'].get('hold.notice.city_hold'))
      and J['ja']['hold.notice.pending_review'] != J['ja']['hold.notice.city_hold'])
check('A9 hold.* 12항목 중 hold.notice·hold.foot.biz1/biz2 만 JSON 에 없음(예상대로)',
      sorted(k for k in ['hold.title', 'hold.brand', 'hold.h1', 'hold.p1', 'hold.contact', 'hold.btn.home',
                         'hold.meta.product', 'hold.meta.amount', 'hold.meta.order_id',
                         'hold.notice.pending_review', 'hold.notice.city_hold'] if k not in J['ja']) == [])

# 키 사용 커버리지 — 템플릿·JS·app.py 가 쓰는 키 전부 JSON 에 있고, JSON 키 전부가 어딘가에 쓰인다
tpl_r_all = (OUT / 'checkout' / 'templates' / 'report.html').read_text(encoding='utf-8')
tpl_h_all = (OUT / 'checkout' / 'templates' / 'report_hold.html').read_text(encoding='utf-8')
tpl_r_ja = tpl_r_all.split('{% else %}')[0]
tpl_h_ja = tpl_h_all.split('{% else %}')[0]
tkeys = set(re.findall(r"mi18n(?:_fmt|_contact_html)?\(lang, '([a-z0-9_.]+)'", tpl_r_ja + tpl_h_ja))
jkeys = set(re.findall(r"T\['([a-z0-9_.]+)'\]", tpl_r_ja)) | set(re.findall(r"\bfmt\('([a-z0-9_.]+)'", tpl_r_ja))
appkeys = set(re.findall(r"mail_i18n\.t\(ln, \"(hold\.notice\.[a-z_]+)\"", (OUT / 'checkout' / 'app.py').read_text(encoding='utf-8')))
used = tkeys | jkeys | appkeys
check('A10 템플릿·JS·app.py 가 쓰는 report_hold 키 = JSON 77키 전부 · 빠짐 0 · 안 쓰는 키 0',
      used == set(J['ja']) and len(used) == 77, sorted(set(J['ja']) - used) + sorted(used - set(J['ja'])))

# ---------------------------------------------------------------- B. mail_i18n 합쳐 읽기
section('B. mail_i18n — mail_refund + report_hold 두 사전 합쳐 읽기(키 겹침 0)')
check('B1 mail_refund_ja_en.json 은 v3 그대로(md5 e4f7f2569a706372316d318a127f0ed2)',
      hashlib.md5(MPATH.read_bytes()).hexdigest() == 'e4f7f2569a706372316d318a127f0ed2')
check('B2 두 파일 키 겹침 0 · 합친 사전은 언어당 136키', not (set(JM['ja']) & set(J['ja']))
      and len(mail_i18n.string_map('ja')) == 136 and len(mail_i18n.string_map('en')) == 136,
      len(mail_i18n.string_map('ja')))
check('B3 mail_i18n.t 로 기존 메일 키 + 새 report 키 둘 다 읽힘',
      mail_i18n.t('ja', 'email.subject.newyear_990') == JM['ja']['email.subject.newyear_990']
      and mail_i18n.t('ja', 'report.foot.disclaimer') == J['ja']['report.foot.disclaimer']
      and mail_i18n.t('en', 'report.paylabel.paypal') == 'PayPal')
check('B4 korean_leaks ja/en = [] (합친 사전 전체) · ko/default 는 그대로',
      mail_i18n.korean_leaks('ja') == [] and mail_i18n.korean_leaks('en') == []
      and mail_i18n.t('ko', 'report.foot.disclaimer', 'DEFAULT') == 'DEFAULT'
      and mail_i18n.string_map('ko') == {})

# ---------------------------------------------------------------- C. JA/EN report_hold.html
section('C. report_hold.html — ja/en 멈춤 화면(도시 보류 · 한 권씩 확인 중)')
for lg, tok, amt, cur in (('ja', 'V4JA-HOLDCITY-0001', 680, 'JPY'), ('en', 'V4EN-HOLDCITY-0001', 499, 'USD')):
    amt_txt = '¥680' if lg == 'ja' else '$4.99'
    o = seed(tok, lg, amt, cur, screen_status='hold', hold_reason=latpeed.CITY_HOLD_REASON, name='テスト' if lg == 'ja' else 'Test')
    r = client.get(f'/report/{tok}'); h = r.get_data(as_text=True)
    check(f'C1[{lg}] 도시 보류 200 · lang={lg} · title/brand/h1 = JSON 키',
          r.status_code == 200 and f'<html lang="{lg}">' in h and f'<title>{J[lg]["hold.title"]}</title>' in h
          and f'<div class="brand">{J[lg]["hold.brand"]}</div>' in h and f'<h1>{J[lg]["hold.h1"]}</h1>' in h)
    check(f'C2[{lg}] notice = hold.notice.city_hold · p1 · 문의 mailto 링크(주소는 링크 안에)',
          J[lg]['hold.notice.city_hold'] in h and J[lg]['hold.p1'] in h
          and f'href="mailto:{config.CONTACT_EMAIL}"' in h
          and J[lg]['hold.contact'].split('{contact_email}')[0] in h
          and f'>{config.CONTACT_EMAIL}</a>' in h)
    check(f'C3[{lg}] 메타 = 주문 상품 · 금액({amt_txt}) · 주문번호 · 홈 버튼 · 한글 0',
          J[lg]['hold.meta.product'].replace('{order.productName}', JA_NAME if lg == 'ja' else EN_NAME) in h
          and J[lg]['hold.meta.amount'].replace('{amount_text}', amt_txt) in h
          and J[lg]['hold.meta.order_id'].replace('{order.orderId}', 'PAY-' + tok) in h
          and J[lg]['hold.btn.home'] in h and not KO.findall(h), len(KO.findall(h)))
    check(f'C4[{lg}] reference/참고용/参考用 0 · 원(₩·원) 단위 없음 · 산세리프 스택 + Google Fonts link',
          '참고용' not in h and '参考用' not in h and '원<' not in h
          and '"Noto Sans KR","Noto Sans JP",sans-serif' in h and 'fonts.googleapis.com' in h and 'Noto+Sans+JP' in h)
    # pending_review 보류
    tok2 = tok.replace('HOLDCITY', 'HOLDREV0')
    o2 = seed(tok2, lg, amt, cur, product_id='topic_9900', email_status='pending_review', deliverable_type='pdf',
              screen_status='none', name='テスト' if lg == 'ja' else 'Test')
    r2 = client.get(f'/report/{tok2}'); h2 = r2.get_data(as_text=True)
    check(f'C5[{lg}] 한 권씩 확인 중 보류 200 · notice = hold.notice.pending_review · 한글 0',
          r2.status_code == 200 and J[lg]['hold.notice.pending_review'] in h2 and not KO.findall(h2))
    check(f'C6[{lg}] 두 보류 notice 가 서로 바뀌지 않음(city≠review)',
          J[lg]['hold.notice.pending_review'] not in h and J[lg]['hold.notice.city_hold'] not in h2)

# ---------------------------------------------------------------- D. JA/EN report.html
section('D. report.html — ja/en 재열람(화면 제공 · 결제수단 card/PayPal · PDF 등 미노출)')
for lg, tok, amt, cur in (('ja', 'V4JA-REPORT-0001', 680, 'JPY'), ('en', 'V4EN-REPORT-0001', 499, 'USD')):
    amt_txt = '¥680' if lg == 'ja' else '$4.99'
    name = 'テスト' if lg == 'ja' else 'Test'
    o = seed(tok, lg, amt, cur, screen_status='ready', screen_json=STUB, name=name)
    r = client.get(f'/report/{tok}'); h = r.get_data(as_text=True)
    check(f'D1[{lg}] 200 · lang={lg} · title/brand/sub = JSON',
          r.status_code == 200 and f'<html lang="{lg}">' in h and f'<title>{J[lg]["report.title"]}</title>' in h
          and f'<div class="brand">{J[lg]["report.brand"]}</div>' in h and f'<div class="sub">{J[lg]["report.sub"]}</div>' in h)
    check(f'D2[{lg}] 주문 카드 = 라벨 4개 · 금액 {amt_txt} · 주문번호 · 상품명',
          all(f'<span class="k">{J[lg][k]}</span>' in h for k in
              ('report.row.amount_label', 'report.row.order_id_label', 'report.row.paymethod_label', 'report.row.createdat_label'))
          and f'<span class="v">{amt_txt}</span>' in h and 'PAY-' + tok in h
          and (JA_NAME if lg == 'ja' else EN_NAME) in h)
    check(f'D3[{lg}] 정적 버튼·환불·재생성·하단 고지 = JSON 키 그대로',
          J[lg]['report.btn.screen'] in h and J[lg]['report.btn.copy'] in h and J[lg]['report.btn.retry'] in h
          and J[lg]['report.refund.label'] in h and J[lg]['report.refund.ready_hint'] in h
          and J[lg]['report.refund.summary'] in h and J[lg]['report.refund.btn'] in h and J[lg]['report.refund.hint'] in h
          and J[lg]['report.refund_closed.label'] in h and J[lg]['report.regen.btn'] in h
          and J[lg]['report.foot.disclaimer'] in h and J[lg]['report.foot.lead_bold'] in h)
    check(f'D4[{lg}] <b> 들어간 문구는 굵게 그대로 · retention 30일 문구',
          J[lg]['report.foot.lead'] in h
          and J[lg]['report.foot.retention'].replace('{retention_days}', '30') in h
          and J[lg]['report.regen.hint'] in h
          and J[lg]['report.refund_closed.msg'].split('{contact_email}')[0].rstrip() in h
          and f'href="mailto:{config.CONTACT_EMAIL}"' in h)
    check(f'D5[{lg}] 결제수단 라벨 = card + PayPal (카카오페이·토스페이 없음)',
          f'"report.paylabel.paypal": "PayPal"' in h and f'"report.paylabel.card":' in h
          and 'kakaopay' not in h.lower() and 'tosspay' not in h.lower() and '카카오' not in h and '토스' not in h)
    check(f'D6[{lg}] PDF 버튼·다운로드·링크 다시 찾기 미노출 (downloadBtn 없음 · /checkout#find 없음)',
          'downloadBtn' not in h and 'report.btn.download' not in h and 'report.status.pdf_' not in h
          and '/checkout#find' not in h and 'report.foot.find_link' not in h and 'report.foot.pdf_lifetime' not in h)
    check(f'D7[{lg}] 한글 0 · 참고용/参考用 0 · {amt_txt} 있음 · 원 단위 없음',
          not KO.findall(h) and '참고용' not in h and '参考用' not in h and amt_txt in h
          and '원<' not in h and ' 원' not in h.replace('円', ''), len(KO.findall(h)))
    check(f'D8[{lg}] JS 사전 T 내장(136키) · lang/locale 상수 · {J[lg]["report.status.loading"]}',
          '"report.status.loading"' in h and f'const LANG = "{lg}";' in h
          and (('const LOCALE = "ja-JP";') if lg == 'ja' else ('const LOCALE = "en-US";')) in h
          and '"email.subject.newyear_990"' in h and J[lg]['report.status.loading'] in h)
    check(f'D9[{lg}] regenLeft 자리표시자 안 남음 · report.regen.summary 뒤 span#regenLeft',
          J[lg]['report.regen.summary'].replace('{regenLeft}', '') in h and '{regenLeft}</summary>' not in h)

# ---------------------------------------------------------------- E. KO — disclaimer 1곳만
section('E. KO report.html — report.foot.disclaimer 1곳(참고용 이야기 제거) 말고 무변경')
ko = seed('V4KO-REPORT-0001', 'ko', 2990, 'KRW', screen_status='ready', screen_json=STUB, name='테스트')
hko = client.get('/report/V4KO-REPORT-0001').get_data(as_text=True)
check('E1 ko 재열람 하단 고지 = 새 문장 1곳 · 옛 문장 0 · 참고용 0',
      hko.count(NEW_D) == 1 and OLD_D not in hko and '참고용' not in hko, hko.count(NEW_D))
check('E2 ko 재열람 나머지 = 기존 한국어 그대로(제목·버튼·환불·PDF·다시 찾기 없음/있음은 checkout_ui 그대로)',
      '<title>팔자결 · 주문 재열람</title>' in hko and '<div class="brand">팔자결</div>' in hko
      and 'PDF 저장' in hko and '카카오페이' in hko and '토스페이' in hko and 'PDF가 준비됐어요' in hko
      and 'report.btn.screen' not in hko and '"report.status.loading"' not in hko)
rc_path = QA / 'render_checks.json'
if rc_path.exists():
    rc = json.loads(rc_path.read_text(encoding='utf-8'))
    k = rc['ko']
    check('E3 KO 재열람 7상태 = v3 대비 disclaimer 1곳만(새 문장→옛 문장 되돌리면 0바이트 동일)',
          k['report_disclaimer_only_ok'] is True and k['report_diff_1line_only'] is True
          and sorted(k['changed_report_keys']) == sorted(
              ['report::order', 'report::refunded', 'report::pending', 'report::failed', 'report::cancelled',
               'report::screen_failed', 'report::opened']), k['changed_report_keys'])
    check('E4 KO 멈춤(보류·도시)·만료·404·화면·API·환불 = v3 와 0바이트 동일 (무변경)',
          k['others_identical'] is True and k['report_total'] == 11)
    for kk in ('report::hold_review', 'report::hold_city', 'report::review_flag', 'report::expired'):
        check(f'E5 {kk} = v3 와 0바이트 동일(disclaimer 없음)', k['compare'][kk]['same'] is True,
              k['compare'][kk])
    c = k['compare']['report::order']
    check('E6 ko 재열람은 바이트 수가 다르다(문장이 짧아짐) — 멈춤은 같은 바이트 수',
          c['v4_bytes'] < c['v3_bytes'] and k['compare']['report::hold_city']['v4_bytes'] == k['compare']['report::hold_city']['v3_bytes'],
          (c['v3_bytes'], c['v4_bytes']))
else:
    check('E0 render_checks.json 없음(render_virtual_order.py 먼저 실행)', False)

# 템플릿 소스 대조: ko 분기는 disclaimer 1줄 말고 0줄 차이 · hold ko 분기는 0줄 차이
v3_r = (W / 'base' / 'v3' / 'report.v3.html').read_text(encoding='utf-8')
v3_h = (W / 'base' / 'v3' / 'report_hold.v3.html').read_text(encoding='utf-8')
v4_r_ko = tpl_r_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
v4_h_ko = tpl_h_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
diff_r = [(a, b) for a, b in zip(v3_r.splitlines(), v4_r_ko.splitlines()) if a != b]
check('E7 report.html ko 분기 소스 — v3 와 다른 줄 정확히 1줄(disclaimer) · 줄 수 같음',
      len(diff_r) == 1 and len(v3_r.splitlines()) == len(v4_r_ko.splitlines())
      and diff_r[0][0].strip() == OLD_D and diff_r[0][1].strip() == NEW_D, diff_r[:2])
check('E8 report_hold.html ko 분기 소스 = v3 원문 그대로(0줄 차이·줄 수 같음)',
      v3_h.rstrip('\n').splitlines() == v4_h_ko.rstrip('\n').splitlines(),
      (len(v3_h.splitlines()), len(v4_h_ko.splitlines())))

# 파일 단위 대조: v3 → v4 바뀐 파일 = 딱 5개
base_v3 = W / 'base' / 'v3' / 'checkout'
changed, same = [], 0
for p in sorted(OUT.joinpath('checkout').rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:
        continue
    rel = p.relative_to(OUT / 'checkout')
    q = base_v3 / rel
    if not q.exists() or q.read_bytes() != p.read_bytes():
        changed.append(str(rel))
    else:
        same += 1
check('E9 v3 → v4 바뀐 파일 = app.py · mail_i18n.py · templates/report.html · templates/report_hold.html · i18n/report_hold_ja_en.json 5개뿐',
      changed == ['app.py', 'i18n/report_hold_ja_en.json', 'mail_i18n.py', 'templates/report.html',
                  'templates/report_hold.html'], (changed, same))

# ---------------------------------------------------------------- F. 390px 캡처 실측
section('F. 390×844 PNG 캡처 — 넘침 0 · 한글 0 · 콘솔 에러 0 · 산세리프 폰트 일치')
cm_path = QA / 'captures_manifest.json'
sc_path = QA / 'report_state_checks.json'
if cm_path.exists():
    cm = json.loads(cm_path.read_text(encoding='utf-8'))
    need = ['ja_report', 'ja_report_hold_city', 'ja_report_hold_review',
            'en_report', 'en_report_hold_city', 'en_report_hold_review']
    check('F1 캡처 6장 존재 · page_w 390 · 가로 넘침 0', all(n in cm for n in need)
          and all(cm[n]['page_w'] == 390 and cm[n]['h_overflow'] is False for n in need),
          [(n, cm.get(n, {}).get('page_w'), cm.get(n, {}).get('h_overflow')) for n in need])
    check('F2 한글 0(innerText) · 콘솔 에러 0 · 페이지 에러 0 · 실패 요청 0',
          all(cm[n]['hangul_text'] == 0 and not cm[n]['console_errors'] and not cm[n]['page_errors']
              and not cm[n]['failed_requests'] for n in need),
          [(n, cm[n]['hangul_text'], cm[n]['console_errors'][:1], cm[n]['page_errors'][:1], cm[n]['failed_requests'][:1]) for n in need])
    for n in need:
        f = cm[n]['fonts']
        fams = f.get('loaded_families', [])
        want_jp = n.startswith('ja')
        ok = (f['body'] == '"Noto Sans KR", "Noto Sans JP", sans-serif'
              and f['p'] == '"Noto Sans KR", "Noto Sans JP", sans-serif'
              and f['h1'] == 'Hahmlet, "Noto Sans JP", "Noto Sans KR", sans-serif'
              and f['brand'] == 'Hahmlet, "Noto Sans JP", "Noto Sans KR", sans-serif'
              and 'Hahmlet' in fams and 'Noto Sans KR' in fams and (('Noto Sans JP' in fams) if want_jp else True)
              and f['has_google_link'] is True)
        check(f'F3[{n}] 산세리프 폰트 일치 — body Noto Sans KR/JP · h1/brand Hahmlet(산세리프 fallback) · 실제 로드',
              ok, (f['body'], f['h1'], fams))
    if sc_path.exists():
        sc = json.loads(sc_path.read_text(encoding='utf-8'))
        for lg in ('ja', 'en'):
            st = sc.get(lg, {})
            ok = len(st) == 10 and all(v['hangul'] == 0 for v in st.values()) \
                 and all(all(v['keys_present'].values()) for v in st.values())
            check(f'F4[{lg}] report.html JS 10상태(pending·failed·cancelled·refunded·pending_review·screen 3·refund_closed·regen_used) 한글 0 · 문구 키 전부 표시',
                  ok, {k: (v['hangul'], [kk for kk, vv in v['keys_present'].items() if not vv]) for k, v in st.items() if v['hangul'] or not all(v['keys_present'].values())})
            check(f'F5[{lg}] 상태별 버튼 표시 — ready: screen+copy · failed: retry · 그 외: 없음',
                  st['screen_ready']['buttons'] == {'screen': True, 'copy': True, 'retry': False}
                  and st['screen_failed']['buttons'] == {'screen': False, 'copy': False, 'retry': True}
                  and st['pending']['buttons'] == {'screen': False, 'copy': False, 'retry': False}
                  and st['refund_closed']['cards']['refund_closed'] is True
                  and st['refund_closed']['cards']['refund'] is False)
    else:
        check('F0 report_state_checks.json 없음(capture_390.py 먼저 실행)', False)
else:
    check('F0 captures_manifest.json 없음(capture_390.py 먼저 실행)', False)

# ---------------------------------------------------------------- G. 렌더 산출물 한글 0
section('G. 가상 주문 렌더(qa/render_checks.json) — ja/en 전부 한글 0')
if rc_path.exists():
    rc = json.loads(rc_path.read_text(encoding='utf-8'))
    for lg, amt in (('ja', '¥680'), ('en', '$4.99')):
        c = rc['langs'][lg]
        check(f'G1[{lg}] report · hold_city · hold_review 한글 0',
              c['report_hangul'] == 0 and c['hold_city_hangul'] == 0 and c['hold_review_hangul'] == 0,
              (c['report_hangul'], c['hold_city_hangul'], c['hold_review_hangul']))
        rh = (QA / 'renders' / f'{lg}_report.html').read_text(encoding='utf-8')
        ch = (QA / 'renders' / f'{lg}_report_hold_city.html').read_text(encoding='utf-8')
        rv = (QA / 'renders' / f'{lg}_report_hold_review.html').read_text(encoding='utf-8')
        check(f'G2[{lg}] 금액 {amt} = report · hold 둘 다 · 3파일 모두 status 200',
              amt in rh and amt in ch and amt in rv and c['report_status'] == 200
              and c['hold_city_status'] == 200 and c['hold_review_status'] == 200)
        check(f'G3[{lg}] hold notice = JSON 값 그대로(city·review 각각)',
              c['hold_city_notice'] in ch and c['hold_review_notice'] in rv
              and c['hold_city_notice'] == J[lg]['hold.notice.city_hold']
              and c['hold_review_notice'] == J[lg]['hold.notice.pending_review'])
else:
    check('G0 render_checks.json 없음', False)

# ---------------------------------------------------------------- H. 패치 매니페스트
section('H. 패치 매니페스트(patch/) 확인')
pm_path = QA / 'patch_manifest_v4.json'
if pm_path.exists():
    pm = json.loads(pm_path.read_text(encoding='utf-8'))
    check('H1 바뀐 5파일 md5·크기 기록 · DIFF_vs_v3.patch 존재',
          len(pm['changed']) == 5 and (W / 'patch' / 'DIFF_vs_v3.patch').exists()
          and all(v['v4']['md5'] and v['v4']['bytes'] > 0 for v in pm['changed'].values()), list(pm['changed']))
    for rel, v in pm['changed'].items():
        check(f'H2[{rel}] 패치 사본 = out 사본과 0바이트 동일',
              (W / 'patch' / 'checkout' / rel).read_bytes() == (OUT / 'checkout' / rel).read_bytes())
else:
    check('H0 patch_manifest_v4.json 없음(make_patch.py 먼저 실행)', False)

# ---------------------------------------------------------------- 요약
passed = sum(1 for r in RESULTS if r['ok'])
(QA / 'unit_tests.json').write_text(json.dumps({'passed': passed, 'failed': len(RESULTS) - passed, 'total': len(RESULTS),
                                                'results': RESULTS}, ensure_ascii=False, indent=1), encoding='utf-8')
print('\n== TOTAL %d PASS / %d FAIL' % (passed, len(RESULTS) - passed))
sys.exit(0 if passed == len(RESULTS) else 1)
