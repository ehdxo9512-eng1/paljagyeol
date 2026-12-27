# -*- coding: utf-8 -*-
"""해외(JA/EN) 서버 v5 — 클로드 수정 4건 + 뮤즈 질문(주문번호 줄바꿈) + 30일 기준일 실측 기록.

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
from datetime import datetime, timezone

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v5-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'; QA.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov5-unit-'))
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
from checkout import app as appmod, config, db, latpeed, mail_i18n  # noqa: E402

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
NEW_D = '팔자결 · 건강·법·돈 결정은 전문가와 상의해 주세요.'


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


NOW = datetime.now(timezone.utc)


def lt_pid(token):
    return 'lt-' + hashlib.sha256(token.encode('utf-8')).hexdigest()[:16]


def seed(token, lang, amount=680, currency='JPY', paid_at=None, status='paid', name='テスト',
         product_id='newyear_990', product_name=None, deliverable_type='screen', screen_status='none',
         screen_json=None, email_status='none', payment_id=None, **extra):
    paid_at = paid_at or NOW
    if product_name is None:
        product_name = JA_NAME if lang == 'ja' else EN_NAME if lang == 'en' else '2027 신년운세 (화면으로 보기)'
    pid = payment_id or (lt_pid(token) if lang in ('ja', 'en') else 'PAY-' + token)
    fields = {
        'order_token': token, 'payment_id': pid, 'idempotency_key': 'IDEM-' + token,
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

tpl_r_all = (OUT / 'checkout' / 'templates' / 'report.html').read_text(encoding='utf-8')
tpl_h_all = (OUT / 'checkout' / 'templates' / 'report_hold.html').read_text(encoding='utf-8')
tpl_r_ja = tpl_r_all.split('{% else %}')[0]
tpl_h_ja = tpl_h_all.split('{% else %}')[0]
tpl_r_ko = tpl_r_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
tpl_h_ko = tpl_h_all.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
v4_r = (W / 'base' / 'v4' / 'report.v4.html').read_text(encoding='utf-8')
v4_h = (W / 'base' / 'v4' / 'report_hold.v4.html').read_text(encoding='utf-8')

# ---------------------------------------------------------------- A. 입력·사전 무변경
section('A. 입력·사전 — v4 그대로 (새 첨부 없음)')
check('A1 report_hold_ja_en.json md5 = 58a3a3d708887b0c828d2b902455db71 (v4 그대로)',
      hashlib.md5(RPATH.read_bytes()).hexdigest() == '58a3a3d708887b0c828d2b902455db71'
      and RPATH.read_bytes() == (W / 'inputs' / 'report_hold_ja_en.json').read_bytes(),
      hashlib.md5(RPATH.read_bytes()).hexdigest())
check('A2 mail_refund_ja_en.json md5 = e4f7f2569a706372316d318a127f0ed2 (v4 그대로)',
      hashlib.md5(MPATH.read_bytes()).hexdigest() == 'e4f7f2569a706372316d318a127f0ed2')
check('A3 77키 × ja/en · 겹침 0 · 합친 사전 136키/언어 · korean_leaks []',
      len(J['ja']) == 77 and len(J['en']) == 77 and not (set(JM['ja']) & set(J['ja']))
      and len(mail_i18n.string_map('ja')) == 136 and mail_i18n.korean_leaks('ja') == [] and mail_i18n.korean_leaks('en') == [])

# ---------------------------------------------------------------- B. mail_i18n business rows
section('B. mail_i18n.business_rows_no_hangul — 환불 화면 s10 이름표 중 한글 없는 행만')
for lg in ('ja', 'en'):
    allrows = mail_i18n.refund_business_rows(lg)
    norows = mail_i18n.business_rows_no_hangul(lg)
    check(f'B1[{lg}] refund_business_rows 6행 그대로(환불 화면 무변경) · no_hangul = 2행 · 모든 값 한글 0',
          len(allrows) == 6 and len(norows) == 2 and all(not KO.search(v) for _, v in norows)
          and allrows[0][0] == mail_i18n.REFUND_BUSINESS_LABELS[lg][0], (allrows, norows))
    check(f'B2[{lg}] no_hangul = (事業者名/Business name, 事業者登録番号/Business registration no.)',
          norows[0][1] == ('八字結' if lg == 'ja' else 'Paljagyeol')
          and norows[1][1] == '244-05-03811', norows)
check('B3 ko → [] (해외 전용) · t(ko, ...) default 그대로',
      mail_i18n.business_rows_no_hangul('ko') == [] and mail_i18n.t('ko', 'x', 'D') == 'D')

# ---------------------------------------------------------------- C. JA/EN report_hold.html
section('C. report_hold.html — ja/en 멈춤 화면: hold.p1 제거 + 사업자 정보(한글 0)')
for lg, tok, amt, cur in (('ja', 'V5JA-HOLDCITY-0001', 680, 'JPY'), ('en', 'V5EN-HOLDCITY-0001', 499, 'USD')):
    amt_txt = '¥680' if lg == 'ja' else '$4.99'
    name = 'テスト' if lg == 'ja' else 'Test'
    o = seed(tok, lg, amt, cur, screen_status='hold', hold_reason=latpeed.CITY_HOLD_REASON, name=name)
    r = client.get(f'/report/{tok}'); h = r.get_data(as_text=True)
    check(f'C1[{lg}] 도시 보류 200 · lang={lg} · title/brand/h1 = JSON 키',
          r.status_code == 200 and f'<html lang="{lg}">' in h and f'<title>{J[lg]["hold.title"]}</title>' in h
          and f'<div class="brand">{J[lg]["hold.brand"]}</div>' in h and f'<h1>{J[lg]["hold.h1"]}</h1>' in h)
    check(f'C2[{lg}] notice = hold.notice.city_hold · 문의 mailto · hold.p1 없음(중복 제거)',
          J[lg]['hold.notice.city_hold'] in h and J[lg]['hold.p1'] not in h
          and f'href="mailto:{config.CONTACT_EMAIL}"' in h and f'>{config.CONTACT_EMAIL}</a>' in h)
    refund_word = '全額返金' if lg == 'ja' else 'full refund'
    check(f'C3[{lg}] 「보내기 전 전액 환불」 문구 1회만(notice 안) — 이전 2회 → 1회',
          h.count(refund_word) == 1, h.count(refund_word))
    check(f'C4[{lg}] 메타 = 상품 · 금액({amt_txt}) · 주문번호(19자 lt-) · 홈 버튼 · 한글 0',
          J[lg]['hold.meta.product'].replace('{order.productName}', JA_NAME if lg == 'ja' else EN_NAME) in h
          and J[lg]['hold.meta.amount'].replace('{amount_text}', amt_txt) in h
          and J[lg]['hold.meta.order_id'].replace('{order.orderId}', lt_pid(tok)) in h
          and J[lg]['hold.btn.home'] in h and not KO.findall(h), len(KO.findall(h)))
    biz_head = J and mail_i18n.t(lg, 'refund.s10.h2', '')
    rows = mail_i18n.business_rows_no_hangul(lg)
    sep = '：' if lg == 'ja' else ': '
    check(f'C5[{lg}] 하단 사업자 정보 = 환불 화면 이름표 그대로(사업자정보 + 2행) · 값 = 八字結/Paljagyeol · 244-05-03811',
          f'<div class="biz">' in h and f'<div class="biz-t">{biz_head}</div>' in h
          and all(f'<div class="biz-row">{lbl}{sep}{val}</div>' in h for lbl, val in rows)
          and (f'事業者名：八字結' if lg == 'ja' else 'Business name: Paljagyeol') in h
          and (f'事業者登録番号：244-05-03811' if lg == 'ja' else 'Business registration no.: 244-05-03811') in h,
          (biz_head, rows))
    check(f'C6[{lg}] 한글 값 4행(대표자·주소·통신판매업·호스팅)은 빠짐(한글 0 기준) — 인형준·경기도·스마일서브 0',
          '인형준' not in h and '경기도' not in h and '스마일서브' not in h and '제2026' not in h)
    check(f'C7[{lg}] reference/참고용/参考用 0 · 원 단위 없음 · 산세리프 스택 + Google Fonts link',
          '참고용' not in h and '参考用' not in h and '원<' not in h
          and '"Noto Sans KR","Noto Sans JP",sans-serif' in h and 'fonts.googleapis.com' in h and 'Noto+Sans+JP' in h)
    # pending_review 보류
    tok2 = tok.replace('HOLDCITY', 'HOLDREV0')
    o2 = seed(tok2, lg, amt, cur, product_id='topic_9900', email_status='pending_review', deliverable_type='pdf',
              screen_status='none', name=name)
    r2 = client.get(f'/report/{tok2}'); h2 = r2.get_data(as_text=True)
    check(f'C8[{lg}] 한 권씩 확인 중 보류 200 · notice = hold.notice.pending_review · p1 없음 · 한글 0 · 전액환불 1회',
          r2.status_code == 200 and J[lg]['hold.notice.pending_review'] in h2 and J[lg]['hold.p1'] not in h2
          and not KO.findall(h2) and h2.count(refund_word) == 1, (h2.count(refund_word), len(KO.findall(h2))))
    check(f'C9[{lg}] 두 보류 notice 가 서로 바뀌지 않음(city≠review) · 사업자 정보 양쪽 다',
          J[lg]['hold.notice.pending_review'] not in h and J[lg]['hold.notice.city_hold'] not in h2
          and biz_head in h2 and '244-05-03811' in h2)

# ---------------------------------------------------------------- D. JA/EN report.html
section('D. report.html — ja/en 재열람: Copy link 글씨체 · 주문번호 한 줄 · #errBox 해외 오류 문구')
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
    check(f'D4[{lg}] <b> 문구 그대로 · retention 30일 문구 · 문의 mailto',
          J[lg]['report.foot.lead'] in h
          and J[lg]['report.foot.retention'].replace('{retention_days}', '30') in h
          and J[lg]['report.regen.hint'] in h
          and J[lg]['report.refund_closed.msg'].split('{contact_email}')[0].rstrip() in h
          and f'href="mailto:{config.CONTACT_EMAIL}"' in h)
    check(f'D5[{lg}] 결제수단 라벨 = card + PayPal (카카오페이·토스페이 없음)',
          '"report.paylabel.paypal": "PayPal"' in h and '"report.paylabel.card":' in h
          and 'kakaopay' not in h.lower() and 'tosspay' not in h.lower() and '카카오' not in h and '토스' not in h)
    check(f'D6[{lg}] PDF 버튼·다운로드·링크 다시 찾기 미노출',
          'downloadBtn' not in h and 'report.btn.download' not in h and 'report.status.pdf_' not in h
          and '/checkout#find' not in h and 'report.foot.find_link' not in h and 'report.foot.pdf_lifetime' not in h)
    check(f'D7[{lg}] 한글 0 · 참고용/参考用 0 · {amt_txt} 있음', not KO.findall(h)
          and '참고용' not in h and '参考用' not in h and amt_txt in h, len(KO.findall(h)))
    check(f'D8[{lg}] JS 사전 T 내장(136키) · lang/locale 상수 · {J[lg]["report.status.loading"]}',
          '"report.status.loading"' in h and f'const LANG = "{lg}";' in h
          and (('const LOCALE = "ja-JP";') if lg == 'ja' else ('const LOCALE = "en-US";')) in h
          and '"email.subject.newyear_990"' in h and J[lg]['report.status.loading'] in h)
    check(f'D9[{lg}] regenLeft 자리표시자 안 남음',
          J[lg]['report.regen.summary'].replace('{regenLeft}', '') in h and '{regenLeft}</summary>' not in h)
    # v5-1 Copy link 버튼 글씨체 원인 수정
    check(f'D10[{lg}] .main 에 font-family:inherit — <button> Copy link 도 body 산세리프 상속',
          'font-family:inherit' in tpl_r_ja and '.main { display:block; width:100%; text-align:center; padding:17px 16px; border-radius:14px; border:0; cursor:pointer; font-family:inherit;' in tpl_r_ja)
    # v5-2 주문번호 한 줄
    check(f'D11[{lg}] 주문번호 = .v.oid (12px · white-space:nowrap · word-break:normal) · 인라인 break-all 제거',
          '<span class="v oid">{{ order.orderId }}</span>' in tpl_r_ja and 'class="v oid"' in h
          and '.row .v.oid { font-size:12px; white-space:nowrap; word-break:normal; overflow-wrap:normal; }' in tpl_r_ja
          and 'font-size:12.5px;word-break:break-all' not in h)
    # v5-3 #errBox 해외 오류 문구
    check(f'D12[{lg}] #errBox/regenErr 서버 한국어 j.error.message 미사용 → T.report.err.retry_fail/refund_fail/regen_fail',
          'j.error.message' not in tpl_r_ja and '.error.message' not in tpl_r_ja
          and tpl_r_ja.count("T['report.err.retry_fail']") >= 2 and tpl_r_ja.count("T['report.err.refund_fail']") >= 2
          and tpl_r_ja.count("T['report.err.regen_fail']") >= 2
          and tpl_r_ja.count("T['report.err.regen_birth_required']") == 1)
    check(f'D13[{lg}] 오류 표시는 render() 뒤에 errBox 노출(render 가 hidden=true 로 지운 뒤 다시 표시)',
          tpl_r_ja.count("if (errMsg) { $('errBox').hidden = false; $('errBox').textContent = errMsg; }") == 2
          and tpl_r_ja.count('errMsg = T[') == 4)
check('D14 report.html ja/en 분기에서만 변경 — ko 분기는 v4 와 0줄 차이 · 줄 수 동일',
      tpl_r_ko == v4_r.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0]
      and len(tpl_r_ko.splitlines()) == len(v4_r.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0].splitlines()))
check('D15 report_hold.html ko 분기도 v4 와 0줄 차이(그대로)',
      tpl_h_ko == v4_h.split('{% else %}', 1)[1].rsplit('{% endif %}', 1)[0])

# ---------------------------------------------------------------- E. KO — v4 와 0바이트 동일
section('E. KO 회귀 — v4 대비 0바이트 동일(무변경)')
rc_path = QA / 'render_checks.json'
if rc_path.exists():
    rc = json.loads(rc_path.read_text(encoding='utf-8'))
    k = rc['ko']
    check('E1 KO 렌더 22종(v4 base) — 전부 v4 와 0바이트 동일 · 바뀐 키 0',
          k['all_identical'] is True and k['changed_keys'] == [] and k['total'] == 22, (k['total'], k['changed_keys']))
    check('E2 KO 재열람 11상태 모두 동일 · 재열람 7 + 멈춤·만료 등 4',
          k['report_total'] == 11 and k['all_identical'] is True)
else:
    check('E0 render_checks.json 없음(render_virtual_order.py 먼저 실행)', False)

# 파일 단위 대조: v4 → v5 바뀐 파일 = 4개
base_v4 = W / 'base' / 'v4' / 'checkout'
changed, same = [], 0
for p in sorted((OUT / 'checkout').rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:
        continue
    rel = p.relative_to(OUT / 'checkout')
    q = base_v4 / rel
    if not q.exists() or q.read_bytes() != p.read_bytes():
        changed.append(str(rel))
    else:
        same += 1
check('E3 v4 → v5 바뀐 파일 = app.py · mail_i18n.py · templates/report.html · templates/report_hold.html 4개뿐',
      changed == ['app.py', 'mail_i18n.py', 'templates/report.html', 'templates/report_hold.html'], (changed, same))
check('E4 30일 기준일 실측 코드 위치 — app.py is_expired: base = paid_at or created_at · timedelta(days=days)',
      'base = _dt(o.get("paid_at")) or _dt(o.get("created_at"))' in (OUT / 'checkout' / 'app.py').read_text(encoding='utf-8')
      and 'return (now - base) >= timedelta(days=days)' in (OUT / 'checkout' / 'app.py').read_text(encoding='utf-8'))

# ---------------------------------------------------------------- F. 390px 캡처 실측
section('F. 390×844 PNG 캡처 — 넘침 0 · 한글 0 · 산세리프 · Copy link 글씨체 · 주문번호 한 줄')
cm_path = QA / 'captures_manifest.json'
sc_path = QA / 'report_state_checks.json'
cf_path = QA / 'copy_font_checks.json'
ow_path = QA / 'order_id_wrap.json'
if cm_path.exists():
    cm = json.loads(cm_path.read_text(encoding='utf-8'))
    need = ['ja_report', 'ja_report_hold_city', 'ja_report_hold_review', 'ja_report_oid27',
            'en_report', 'en_report_hold_city', 'en_report_hold_review', 'en_report_oid27']
    check('F1 캡처 8장(6 + 최대길이 27자 2) 존재 · page_w 390 · 가로 넘침 0',
          all(n in cm for n in need)
          and all(cm[n]['page_w'] == 390 and cm[n]['h_overflow'] is False for n in need),
          [(n, cm.get(n, {}).get('page_w'), cm.get(n, {}).get('h_overflow')) for n in need if n not in cm or cm[n]['page_w'] != 390 or cm[n]['h_overflow']])
    check('F2 한글 0(innerText) · 콘솔 에러 0 · 페이지 에러 0 · 실패 요청 0',
          all(cm[n]['hangul_text'] == 0 and not cm[n]['console_errors'] and not cm[n]['page_errors']
              and not cm[n]['failed_requests'] for n in need),
          [(n, cm[n]['hangul_text'], cm[n]['console_errors'][:1], cm[n]['page_errors'][:1], cm[n]['failed_requests'][:1]) for n in need
           if cm[n]['hangul_text'] or cm[n]['console_errors'] or cm[n]['page_errors'] or cm[n]['failed_requests']])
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
        check(f'F3[{n}] 산세리프 폰트 일치 — body Noto Sans KR/JP · h1/brand Hahmlet · 실제 로드', ok,
              (f['body'], f['h1'], fams))
    if sc_path.exists():
        sc = json.loads(sc_path.read_text(encoding='utf-8'))
        for lg in ('ja', 'en'):
            st = sc.get(lg, {})
            ok = len(st) == 10 and all(v['hangul'] == 0 for v in st.values()) \
                 and all(all(v['keys_present'].values()) for v in st.values())
            check(f'F4[{lg}] report.html JS 10상태 전부 한글 0 · 문구 키 표시', ok,
                  {k: (v['hangul'], [kk for kk, vv in v['keys_present'].items() if not vv]) for k, v in st.items() if v['hangul'] or not all(v['keys_present'].values())})
            check(f'F5[{lg}] 상태별 버튼 표시 — ready: screen+copy · failed: retry · 그 외: 없음',
                  st['screen_ready']['buttons'] == {'screen': True, 'copy': True, 'retry': False}
                  and st['screen_failed']['buttons'] == {'screen': False, 'copy': False, 'retry': True}
                  and st['pending']['buttons'] == {'screen': False, 'copy': False, 'retry': False}
                  and st['refund_closed']['cards']['refund_closed'] is True
                  and st['refund_closed']['cards']['refund'] is False)
    if cf_path.exists():
        cf = json.loads(cf_path.read_text(encoding='utf-8'))
        for n in ('ja_report', 'en_report', 'ja_report_oid27', 'en_report_oid27'):
            c = cf.get(n, {})
            cb = c.get('copyBtn', {}); sb = c.get('screenBtn', {})
            pf = c.get('platform_fonts', {})
            pfc = [x['family'] for x in pf.get('copyBtn', [])]
            pfs = [x['family'] for x in pf.get('screenBtn', [])]
            check(f'F6[{n}] Copy link 버튼(#copyBtn) — 계산 font-family = body · #screenBtn 과 같음 · 플랫폼 폰트 Noto Sans(serif 아님)',
                  c.get('copyFontMatchesBody') is True and c.get('copyFontMatchesScreenBtn') is True
                  and cb.get('fontFamily') == '"Noto Sans KR", "Noto Sans JP", sans-serif'
                  and cb.get('fontWeight') == sb.get('fontWeight')
                  and pfc and pfs and set(pfc) <= set(pfs) and all('Noto Sans' in f for f in pfc), (cb, sb, pfc, pfs))
    bf_path = QA / 'copy_font_before_v4.json'
    if bf_path.exists():
        bf = json.loads(bf_path.read_text(encoding='utf-8'))
        check('F6b v4(수정 전) EN Copy link = font-family Arial · 플랫폼 FreeSerif → v5 는 body 스택 · Noto Sans 로 교체',
              bf['copy']['fontFamily'] == 'Arial' and bf['platform_fonts']['copyBtn'][0]['family'] == 'FreeSerif'
              and bf['platform_fonts']['screenBtn'][0]['family'].startswith('Noto Sans'), bf)
    else:
        check('F6b copy_font_before_v4.json 없음', False)
    if ow_path.exists():
        ow = json.loads(ow_path.read_text(encoding='utf-8'))
        for n, L in (('ja_report', 19), ('en_report', 19), ('ja_report_oid27', 27), ('en_report_oid27', 27)):
            o = ow.get(n) or {}
            check(f'F7[{n}] 주문번호 {L}자 — 한 줄({o.get("lines")}줄) · 12px nowrap · vWidth ≤ avail · 넘침 0',
                  o.get('len') == L and o.get('lines') == 1 and o.get('whiteSpace') == 'nowrap'
                  and o.get('fontSize') == '12px' and o.get('vWidth', 999) <= o.get('avail', 0)
                  and o.get('docScrollW') == 390, o)
else:
    check('F0 captures_manifest.json 없음(capture_390.py 먼저 실행)', False)

# ---------------------------------------------------------------- G. 렌더 산출물
section('G. 가상 주문 렌더(qa/render_checks.json) — ja/en 한글 0 · hold p1 0 · 사업자 정보')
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
        check(f'G2[{lg}] 금액 {amt} · 3파일 200 · 주문번호 19자 lt- · hold p1 0',
              amt in rh and amt in ch and amt in rv and c['report_status'] == 200
              and c['hold_city_status'] == 200 and c['hold_review_status'] == 200
              and c['hold_city_has_p1'] is False and c['hold_review_has_p1'] is False
              and c['report_payment_id'] in rh and len(c['report_payment_id']) == 19)
        check(f'G3[{lg}] hold notice = JSON 값 그대로 · 사업자 정보 머리/행 표시',
              c['hold_city_notice'] in ch and c['hold_review_notice'] in rv
              and c['biz_head'] in ch and c['biz_head'] in rv
              and all(v in ch for _, v in c['biz_rows']) and len(c['biz_rows']) == 2)
else:
    check('G0 render_checks.json 없음', False)

# ---------------------------------------------------------------- G2. #errBox 실제 브라우저 오류 분기
section('G2. #errBox/ regenErr 실제 브라우저 클릭 — 서버 한국어 대신 report.err.* 표시')
eu_path = QA / 'error_ui_checks.json'
if eu_path.exists():
    eu = json.loads(eu_path.read_text(encoding='utf-8'))
    for lg in ('ja', 'en'):
        r = eu.get(lg, {})
        check(f'G4[{lg}] 다시 만들기·환불·생일 고치기 — 가짜 서버 응답(error.message 한국어)에도 표시 문구 = T.report.err.* · 보임 · 한글 0 · 서버 원문 미노출',
              all(r.get(k, {}).get('ok') is True for k in ('retry', 'refund', 'regen'))
              and r['retry']['text'] == J[lg]['report.err.retry_fail']
              and r['refund']['text'] == J[lg]['report.err.refund_fail']
              and r['regen']['text'] == J[lg]['report.err.regen_fail'],
              {k: (r.get(k, {}).get('ok'), r.get(k, {}).get('text')) for k in ('retry', 'refund', 'regen')})
else:
    check('G4 error_ui_checks.json 없음(probe_error_ui.py 먼저 실행)', False)

# ---------------------------------------------------------------- I. 사실 확인 산출물
section('I. 사실 확인 2건 — 30일 기준일 · 주문번호 길이 (qa/factcheck_30d.json · qa/order_id_length.json)')
fc = json.loads((QA / 'factcheck_30d.json').read_text(encoding='utf-8'))
check('I1 30일 기준일 = paid_at (없으면 created_at) +30일 · 발송·받은 날·첫 열람 아님 · 라이브·v4/v5 코드 줄 번호 기록',
      'paid_at' in fc['answer'] and 'created_at' in fc['answer']
      and fc['v4_v5_local_code']['app.py · is_expired'][2]['line'] == 255
      and fc['live_server_readonly_2026-12-27_16_2x_KST']['app.py is_expired']['base_line'] == 207
      and fc['live_server_readonly_2026-12-27_16_2x_KST']['env']['REPORT_RETENTION_DAYS'] == 30
      and fc['live_server_readonly_2026-12-27_16_2x_KST']['env']['MAINTENANCE_INTERVAL_SECONDS'] == 3600)
check('I2 재발송·지연 시 기준 불변(리셋 없음) · 발송 지연(pending_review·city hold)에도 paid_at 고정',
      fc['reset_on_resend_or_delay'].startswith('아니다'))
oilen = json.loads((QA / 'order_id_length.json').read_text(encoding='utf-8'))
check('I3 주문번호 실제 형식 19자(lt-+16hex · 라이브 9건 전부) · 코드상 최대 27자(pj-+24hex) — v4 가상 29자만 두 줄',
      oilen['real_formats']['latpeed(해외 포함 실제 주문 전부)']['length'] == 19
      and oilen['real_formats']['pj mock/portone 경로']['length'] == 27
      and oilen['v4_virtual_id']['length'] == 29
      and oilen['measure_390px_v4_en_report']['PAY_29chars']['lines'] == 2
      and oilen['measure_390px_v4_en_report']['lt_19chars']['lines'] == 1
      and oilen['measure_390px_v4_en_report']['pj_27chars']['lines'] == 1)
check('I4 v5 조정 반영 = 12px · white-space:nowrap (19·27·29자 모두 390px 한 줄 · 넘침 0)',
      '.row .v.oid { font-size:12px; white-space:nowrap;' in tpl_r_ja
      and oilen['v5_fix_applied']['measure_after_390px']['PAY_29chars']['lines'] == 1
      and oilen['v5_fix_applied']['measure_after_390px']['pj_27chars']['lines'] == 1)

# ---------------------------------------------------------------- H. 패치 매니페스트
section('H. 패치 매니페스트(patch/) 확인')
pm_path = QA / 'patch_manifest_v5.json'
if pm_path.exists():
    pm = json.loads(pm_path.read_text(encoding='utf-8'))
    check('H1 바뀐 4파일 md5·크기 기록 · DIFF_vs_v4.patch 존재',
          len(pm['changed']) == 4 and (W / 'patch' / 'DIFF_vs_v4.patch').exists()
          and all(v['v5']['md5'] and v['v5']['bytes'] > 0 for v in pm['changed'].values()), list(pm['changed']))
    for rel in pm['changed']:
        check(f'H2[{rel}] 패치 사본 = out 사본과 0바이트 동일',
              (W / 'patch' / 'checkout' / rel).read_bytes() == (OUT / 'checkout' / rel).read_bytes())
else:
    check('H0 patch_manifest_v5.json 없음(make_patch.py 먼저 실행)', False)

# ---------------------------------------------------------------- 요약
passed = sum(1 for r in RESULTS if r['ok'])
(QA / 'unit_tests.json').write_text(json.dumps({'passed': passed, 'failed': len(RESULTS) - passed, 'total': len(RESULTS),
                                                'results': RESULTS}, ensure_ascii=False, indent=1), encoding='utf-8')
print('\n== TOTAL %d PASS / %d FAIL' % (passed, len(RESULTS) - passed))
sys.exit(0 if passed == len(RESULTS) else 1)
