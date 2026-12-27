# -*- coding: utf-8 -*-
"""해외(JA/EN) 서버 v3 — v3.2 표지·JA 한 줄·새 mail_refund_ja_en·환불/메일 산세리프 폰트 + v2 기능 회귀 테스트.

전부 사본(out/checkout)에서만 실행. 라이브 서버·외부 호출 0 (임시 SQLite + Flask test client).
결과: qa/unit_tests.json
"""
import json
import os
import pathlib
import re
import sqlite3
import sys
import tempfile
import uuid
from datetime import datetime, timedelta, timezone

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'; QA.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov3-unit-'))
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
from checkout import app as appmod, config, db, delivery, mail_i18n  # noqa: E402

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
J = json.loads((OUT / 'checkout' / 'i18n' / 'mail_refund_ja_en.json').read_text(encoding='utf-8'))


def iso(dt):
    return dt.astimezone(timezone.utc).replace(microsecond=0).isoformat()


NOW = datetime.now(timezone.utc)


def seed(token, lang, amount=680, currency='JPY', paid_at=None, status='paid', name='テスト',
         screen_json=None, product_id='newyear_990', product_name='2027 신년운세 (화면으로 보기)',
         deliverable_type='screen'):
    paid_at = paid_at or NOW
    db.create_order({
        'order_token': token, 'payment_id': 'PAY-' + token, 'idempotency_key': 'IDEM-' + token,
        'payload_hash': 'H-' + token, 'product_id': product_id, 'product_name': product_name,
        'amount': amount, 'currency': currency, 'status': status, 'requested_pay_method': 'card',
        'paid_method': 'card', 'topic': 'newyear', 'lang': lang, 'customer_name': name,
        'birth_json': json.dumps({'y': 1990, 'm': 6, 'd': 15, 'time': '23:30', 'calendar': 'solar', 'city': 'Seoul'}),
        'deliverable_type': deliverable_type, 'screen_status': 'ready' if screen_json else 'none',
        'pdf_status': 'ready' if deliverable_type == 'pdf' else 'none',
        'pdf_path': '/tmp/virtual-nonexistent.pdf' if deliverable_type == 'pdf' else None,
        'screen_json': screen_json, 'email_to': 'test@example.invalid', 'email_status': 'none',
        'created_at': iso(paid_at), 'updated_at': iso(paid_at), 'paid_at': iso(paid_at),
    })
    return db.get_by_token(token)


STUB_SCREEN = json.dumps({'type': 'newyear', 'productId': 'newyear_990', 'title': '2027 신년운세',
                          'data': {'html': '<div class="ny-res">SCREEN-BODY</div>', 'css': '.ny-res{color:#fff}',
                                   'check': {'two': 2, 'why': 6, 'steps': 0, 'rows': 12, 'flow': 24, 'bad': False}}},
                         ensure_ascii=False)

# ---------------------------------------------------------------- A. 소스·키
section('A. mail_refund_ja_en.json 키 사용 점검')
check('A1 ja/en 키 59/59 완전 일치 · 값 한글 0', set(J['ja']) == set(J['en']) and len(J['ja']) == 59
      and not mail_i18n.korean_leaks('ja') and not mail_i18n.korean_leaks('en'),
      (len(J['ja']), len(J['en']), mail_i18n.korean_leaks('ja')[:3]))
used = set()
for p in list((OUT / 'checkout' / 'templates').glob('*.html')) + [OUT / 'checkout' / 'delivery.py', OUT / 'checkout' / 'app.py']:
    txt = p.read_text(encoding='utf-8')
    for m in re.finditer(r"['\"]((?:email|expired|refund|ny_screen|report_404)\.[a-zA-Z0-9_.]+)['\"]", txt):
        k = m.group(1)
        if k.endswith('.html') or k == 'refund.s':   # 템플릿 파일명 · f키 조립용 접두('refund.s' ~ n) 제외
            continue
        used.add(k)
missing = sorted(k for k in used if k not in J['ja'])
check('A2 코드·템플릿이 쓰는 키 전부 JSON 에 존재(오타 0)', not missing, missing[:8])
check('A3 ny_screen.footer1 은 JSON 에 없음(일부러 빈 자리) · ny_screen_footer1() == ""',
      'ny_screen.footer1' not in J['ja'] and mail_i18n.ny_screen_footer1('ja') == '' and mail_i18n.ny_screen_footer1('en') == '')
check('A4 브랜드 임시 표기 — ja 八字結 · en Paljagyeol', mail_i18n.brand('ja') == '八字結' and mail_i18n.brand('en') == 'Paljagyeol')

# ---------------------------------------------------------------- B. delivery.build_message
section('B. delivery.build_message — 신년 메일 ja/en · ko 회귀')
oja = seed('TJA000000000000000000000001', 'ja', 680, 'JPY', name='テスト')
oen = seed('TEN000000000000000000000001', 'en', 499, 'USD', name='Test')
oko = seed('TKO000000000000000000000001', 'ko', 2990, 'KRW', name='홍길동')
mja, men, mko = delivery.build_message(oja), delivery.build_message(oen), delivery.build_message(oko)

check('B1 ja 제목 = email.subject.newyear_990', mja['subject'] == J['ja']['email.subject.newyear_990'], mja['subject'])
check('B2 en 제목 = email.subject.newyear_990', men['subject'] == J['en']['email.subject.newyear_990'], men['subject'])
check('B3 ja 메일 HTML·텍스트·제목 한글 0', not KO.findall(mja['html']) and not KO.findall(mja['text']) and not KO.findall(mja['subject']),
      len(KO.findall(mja['html'])))
check('B4 en 메일 HTML·텍스트·제목 한글 0', not KO.findall(men['html']) and not KO.findall(men['text']) and not KO.findall(men['subject']))
check('B5 ja 금액 ¥680 (JPY) · en $4.99 (USD 499센트→소수)',
      '¥680' in mja['html'] and '■ 金額：¥680' in mja['text'] and '$4.99' in men['html'] and 'Amount: $4.99' in men['text'],
      (mja['text'].splitlines()[4:6], men['text'].splitlines()[4:6]))
check('B6 ja 텍스트 = JSON 키 그대로 조합(인사·리드·상품·금액·방법·불릿·링크·면책·문의)',
      all(s in mja['text'] for s in [
          'テスト様、八字結です。', '2027年 新年の運勢ができあがりました。下のリンクからすぐにご覧いただけます。',
          '■ 商品：2027年 新年の運勢', '■ 金額：¥680', '■ ご覧になる方法：画面で読む',
          '・リンクは今日から30日間開いています。', '・期間のうちに、画面を保存しておくことをおすすめします。',
          f'・今すぐ読む：https://api.paljagyeol.com/report/{oja["order_token"]}/screen',
          '健康・法律・お金に関する決めごとは、必ず専門家にご相談ください。', 'お問い合わせ：ehdxo9518@gmail.com・八字結']),
      mja['text'][:400])
check('B7 en 텍스트 = JSON 키 그대로 조합', all(s in men['text'] for s in [
    'Hi Test, this is Paljagyeol.', 'Your 2027 New Year reading is ready, and you can open it with the link below.',
    'Item: 2027 New Year reading', 'Amount: $4.99', 'How to read: on screen',
    'The link stays open for 30 days from today.',
    'Please save or screenshot anything you want to keep before then.',
    f'Read it now: https://api.paljagyeol.com/report/{oen["order_token"]}/screen',
    'For decisions about health, law or money, please consult a qualified professional.',
    'Questions? ehdxo9518@gmail.com | Paljagyeol']), men['text'][:400])
check('B8 ja/en HTML — lang 속성·버튼·안내·라벨·문의', 'lang="ja"' in mja['html'] and '結果を見る' in mja['html']
      and 'リンクは今日から30日間開いています。' in mja['html'] and '商品' in mja['html'] and '金額' in mja['html']
      and 'lang="en"' in men['html'] and 'Open my reading' in men['html']
      and 'This link stays open for 30 days from today.' in men['html'] and 'Item' in men['html'] and 'Amount' in men['html']
      and mja['attachments'] == [] and men['attachments'] == [])
# 이름 없음 → greet.noname
oja_nn = dict(oja); oja_nn['customer_name'] = ''
nan = delivery.build_message(oja_nn)
check('B9 ja 이름 없음 → email.text.greet.noname (八字結です。)', nan['text'].startswith('八字結です。') and 'テスト' not in nan['text'])
oen_nn = dict(oen); oen_nn['customer_name'] = '   '
nenn = delivery.build_message(oen_nn)
check('B10 en 이름 없음 → email.text.greet.noname', nenn['text'].startswith('Hello, this is Paljagyeol.'))
check('B11 ko 신년 메일은 기존 한국어 그대로 (회귀 0)',
      mko['subject'] == '[팔자결] 2027 신년 풀이가 준비됐어요' and '■ 금액: 2,990원' in mko['text']
      and '결과 바로 보기' in mko['html'] and '홍길동님, 팔자결입니다.' in mko['text'] and '<html lang="ko">' in mko['html'])
check('B12 금액 표기 — JPY 1,800→"1,800" · USD 499→"4.99" · KRW 2990→"2,990"',
      delivery._money_value({'amount': 1800, 'currency': 'JPY'}, 'ja') == '1,800'
      and delivery._money_value({'amount': 499, 'currency': 'USD'}, 'en') == '4.99'
      and delivery._money_value({'amount': 2990, 'currency': 'KRW'}, 'ko') == '2,990')
# ja/en 이지만 신년이 아닌 상품(범위 밖)은 한국어 그대로(누출 방지용 아님 — 범위 명시용)
check('B13 신년 외 상품·PDF 는 이 패치 범위 밖(한국어 유지) — ja 여도 newyear 아니면 기존 경로',
      delivery._is_newyear({'product_id': 'topic_990', 'topic': 'love'}) is False
      and delivery._is_newyear({'product_id': 'newyear_990'}) is True)

# ---------------------------------------------------------------- C. 화면 템플릿 — 신년 결과 화면
section('C. 신년 결과 화면 newyear_screen.html — ja/en 분기 · footer1 빈 줄 없음')
tja = seed('TJA000000000000000000000002', 'ja', 680, 'JPY', name='テスト', screen_json=STUB_SCREEN)
ten = seed('TEN000000000000000000000002', 'en', 499, 'USD', name='Test', screen_json=STUB_SCREEN)
tko = seed('TKO000000000000000000000002', 'ko', 2990, 'KRW', name='홍길동', screen_json=STUB_SCREEN)
rja = client.get(f'/report/{tja["order_token"]}/screen'); hja = rja.get_data(as_text=True)
ren = client.get(f'/report/{ten["order_token"]}/screen'); hen = ren.get_data(as_text=True)
rko = client.get(f'/report/{tko["order_token"]}/screen'); hko = rko.get_data(as_text=True)
check('C1 ja 화면 200 · <html lang="ja"> · 제목·헤딩·이름접미(テスト様)',
      rja.status_code == 200 and 'lang="ja"' in hja and J['ja']['ny_screen.title'] in hja
      and f"<b>{J['ja']['ny_screen.h']}</b>" in hja and '<span>テスト様</span>' in hja)
check('C2 en 화면 200 · <html lang="en"> · 제목·헤딩·이름(Test)',
      ren.status_code == 200 and 'lang="en"' in hen and J['en']['ny_screen.title'] in hen
      and f"<b>{J['en']['ny_screen.h']}</b>" in hen and '<span>Test</span>' in hen)
check('C3 ja 화면 한글 0', not KO.findall(hja), len(KO.findall(hja)))
check('C4 en 화면 한글 0', not KO.findall(hen), len(KO.findall(hen)))
fja = re.search(r'<p class="scr-f">(.*?)</p>', hja, re.S).group(1)
fen = re.search(r'<p class="scr-f">(.*?)</p>', hen, re.S).group(1)
check('C5 ja footer = footer2만 · <br>·빈 줄 자리 없음(footer1 미렌더)',
      fja == J['ja']['ny_screen.footer2'].replace('{retention_days}', '30') and '<br' not in fja and '\n' not in fja, repr(fja))
check('C6 en footer = footer2만 · <br> 없음', fen == J['en']['ny_screen.footer2'].replace('{retention_days}', '30')
      and '<br' not in fen and '\n' not in fen, repr(fen))
check('C7 ko 화면은 기존 한국어 그대로 (title·h·footer·님)',
      '<html lang="ko">' in hko and '<title>2027 신년 결 · 팔자결</title>' in hko and '<b>2027 신년 결</b>' in hko
      and '<span>홍길동님</span>' in hko
      and '<p class="scr-f">사주를 바탕으로 한 참고용 풀이예요. 풀이 글은 AI로 만들었어요.<br>이 화면은 받은 링크로 30일 동안 다시 볼 수 있어요.</p>' in hko)
check('C8 ja/en 화면에 auto-phrase 줄바꿈 보정 CSS 들어감(390px 넘침 방지)', 'word-break:auto-phrase' in hja and 'word-break:auto-phrase' in hen
      and 'word-break:auto-phrase' not in hko)

# ---------------------------------------------------------------- D. 만료·404 화면
section('D. 만료(report_expired) · 미발견(report_404) 화면')
eja = seed('EJA000000000000000000000001', 'ja', 680, 'JPY', paid_at=NOW - timedelta(days=40))
een = seed('EEN000000000000000000000001', 'en', 499, 'USD', paid_at=NOW - timedelta(days=40))
eko = seed('EKO000000000000000000000001', 'ko', 2990, 'KRW', paid_at=NOW - timedelta(days=40))
ra = client.get(f'/report/{eja["order_token"]}'); ha = ra.get_data(as_text=True)
rb = client.get(f'/report/{een["order_token"]}'); hb = rb.get_data(as_text=True)
rc = client.get(f'/report/{eko["order_token"]}'); hc = rc.get_data(as_text=True)
check('D1 ja 만료 410 · lang ja · title/h1/p1/p1b/연락처', ra.status_code == 410 and 'lang="ja"' in ha
      and J['ja']['expired.title'] in ha and J['ja']['expired.h1'] in ha
      and J['ja']['expired.p1'].replace('{retention_days}', '30') in ha and J['ja']['expired.p1b'] in ha
      and 'ehdxo9518@gmail.com' in ha)
check('D2 en 만료 410 · lang en · 한글 0', rb.status_code == 410 and 'lang="en"' in hb and J['en']['expired.h1'] in hb
      and not KO.findall(hb))
check('D3 ja 만료 한글 0', not KO.findall(ha), len(KO.findall(ha)))
check('D4 ko 만료는 기존 한국어 그대로(제목·h1·문의)',
      rc.status_code == 410 and '<html lang="ko">' in hc and '<title>팔자결 · 보관 기간 만료</title>' in hc
      and '<h1>보관 기간이 지나 삭제되었어요</h1>' in hc and 'PDF로 내려받아 저장하셨다면' in hc)
r4ja = client.get('/report/VIRTUAL-NOT-FOUND?lang=ja'); h4ja = r4ja.get_data(as_text=True)
r4en = client.get('/report/VIRTUAL-NOT-FOUND?lang=en'); h4en = r4en.get_data(as_text=True)
r4ko = client.get('/report/VIRTUAL-NOT-FOUND'); h4ko = r4ko.get_data(as_text=True)
check('D5 404 ja — ?lang=ja · 제목·h1·문의(mailto) · 한글 0', r4ja.status_code == 404 and 'lang="ja"' in h4ja
      and J['ja']['report_404.title'] in h4ja and J['ja']['report_404.1'] in h4ja
      and 'mailto:ehdxo9518@gmail.com' in h4ja and not KO.findall(h4ja))
check('D6 404 en — ?lang=en · 한글 0', r4en.status_code == 404 and 'lang="en"' in h4en
      and J['en']['report_404.1'] in h4en and 'mailto:ehdxo9518@gmail.com' in h4en and not KO.findall(h4en))
check('D7 404 ko(기본)는 기존 한국어 그대로', r4ko.status_code == 404 and '<html lang="ko">' in h4ko
      and '<title>팔자결 · 찾을 수 없음</title>' in h4ko and '주문을 찾을 수 없어요' in h4ko)
check('D8 미지원 lang(예: fr) → ko(기본)', client.get('/report/NOPE?lang=fr').get_data(as_text=True) == h4ko)
r4h = client.get('/no-such-page?lang=ja'); check('D9 전역 404 핸들러도 ?lang=ja 반영', r4h.status_code == 404 and J['ja']['report_404.1'] in r4h.get_data(as_text=True))

# ---------------------------------------------------------------- E. 환불 안내
section('E. 환불 안내 refund.html — ko 원문 유지 · ja/en 키 그대로 · s9/s10')
live = (W / 'base' / 'refund.live.html').read_bytes()
rko_f = client.get('/refund'); ko_f = rko_f.get_data()
check('E1 /refund (ko) = 라이브 refund.html 과 0바이트 차이', rko_f.status_code == 200 and ko_f == live, (len(ko_f), len(live)))
check('E2 out/site/refund.html = 라이브 원본 그대로(md5)', (OUT / 'site' / 'refund.html').read_bytes() == live)
for lg in ('ja', 'en'):
    rf = client.get(f'/refund?lang={lg}').get_data(as_text=True)
    ja = lg == 'ja'
    s_h2 = [J[lg][f'refund.s{i}.h2'] for i in range(1, 9)]
    s_p = [J[lg][f'refund.s{i}.p1'] for i in range(1, 9)]
    biz_m = re.search(r'<ul class="biz"[^>]*>.*?</ul>', rf, re.S)
    outside = rf.replace(biz_m.group(0), '') if biz_m else rf
    check(f'E3[{lg}] 제목·h1·뒤로·s1~s8 h2/p1 모두 JSON 키 그대로', J[lg]['refund.title'] in rf and J[lg]['refund.h1'] in rf
          and J[lg]['refund.back'] in rf and all(x in rf for x in s_h2)
          and all(x.replace('{contact}', 'ehdxo9518@gmail.com') in rf for x in s_p))
    check(f'E4[{lg}] s9 = 이메일 주소만 (한국 전화번호 없음)', J[lg]['refund.s9.h2'] in rf and 'ehdxo9518@gmail.com' in rf
          and '0508' not in rf and '전화' not in rf and '電話' not in rf and 'phone' not in rf.lower())
    labels = mail_i18n.REFUND_BUSINESS_LABELS[lg]
    biz_li = re.findall(r'<li>(.*?)</li>', biz_m.group(0)) if biz_m else []
    check(f'E5[{lg}] s10 이름표 6개 정확히 지시대로', J[lg]['refund.s10.h2'] in rf and len(biz_li) == 6
          and all(biz_li[i].startswith(labels[i]) for i in range(6)), biz_li[:2])
    check(f'E6[{lg}] s10 값 = 한국어 페이지 기존 값 · 상호만 임시 {mail_i18n.brand(lg)} · 나머지 한글 값 유지',
          f'{labels[0]}：{mail_i18n.brand(lg)}' in rf if ja else f'{labels[0]}: {mail_i18n.brand(lg)}' in rf,
          biz_li[0] if biz_li else None)
    check(f'E7[{lg}] 한글은 s10 블록 안에만 (블록 밖 0자)', not KO.findall(outside), len(KO.findall(outside)))
    check(f'E8[{lg}] 용어 링크 = JSON (terms/privacy)', J[lg]['refund.link.terms'] in rf and J[lg]['refund.link.privacy'] in rf)
    check(f'E9[{lg}] s10 블록에 예외 표기(data-i18n-excuse) 있음', 'data-i18n-excuse="s10-ko-values"' in rf)

# ---------------------------------------------------------------- F. API 만료·환불 메시지
section('F. API 만료·환불 메시지 ja/en (expired.api.* · expired.html.refunded.screen)')
for lg, amt, cur, tok in (('ja', 680, 'JPY', 'AJA000000000000000000000001'), ('en', 499, 'USD', 'AEN000000000000000000000001')):
    eo = seed(tok, lg, amt, cur, paid_at=NOW - timedelta(days=40))
    r = client.get(f'/api/orders/{eo["order_token"]}/screen')
    check(f'F1[{lg}] /api/orders/<token>/screen 만료 → 410 · expired.api.REPORT_EXPIRED',
          r.status_code == 410 and r.get_json()['error']['message'] == J[lg]['expired.api.REPORT_EXPIRED'], r.get_json())
    r = client.get(f'/api/orders/{eo["order_token"]}')
    check(f'F2[{lg}] /api/orders/<token> 만료 → 410 · 같은 메시지', r.status_code == 410
          and r.get_json()['error']['message'] == J[lg]['expired.api.REPORT_EXPIRED'])
    ro = seed('R' + tok[1:], lg, amt, cur, status='refunded', screen_json=STUB_SCREEN)
    r = client.get(f'/api/orders/{ro["order_token"]}/screen'); j = r.get_json()
    check(f'F3[{lg}] 환불 주문 화면 API → 410 · expired.api.ORDER_REFUNDED', r.status_code == 410
          and j['error']['message'] == J[lg]['expired.api.ORDER_REFUNDED'], j)
    r = client.get(f'/report/{ro["order_token"]}/screen'); body = r.get_data(as_text=True)
    check(f'F4[{lg}] 환불 주문 화면 페이지 → 410 · expired.html.refunded.screen 그대로',
          r.status_code == 410 and body == J[lg]['expired.html.refunded.screen'], body[:120])
    r = client.get(f'/report/{ro["order_token"]}/pdf')
    check(f'F5a[{lg}] (화면 상품) PDF 라우트 → 409 화면 상품 안내(기존 순서 그대로)', r.status_code == 409)
    ro_pdf = seed('P' + tok[1:], lg, amt, cur, status='refunded', deliverable_type='pdf',
                  product_id='topic_9900', product_name='자세히 보기 (한 주제 · PDF 21~26쪽)')
    r = client.get(f'/report/{ro_pdf["order_token"]}/pdf'); body = r.get_data(as_text=True)
    check(f'F5[{lg}] 환불 주문 PDF → 410 · expired.html.refunded.screen', r.status_code == 410
          and body == J[lg]['expired.html.refunded.screen'], (r.status_code, body[:80]))
    r = client.post('/api/orders/lookup', json={'code': 'ABCD2345', 'birth': {'y': 1990, 'm': 6, 'd': 15}, 'payMethod': 'card'})
    # (없는 번호 — 코드 조회는 별도. _lookup_order_result 단위로 확인)
    out = appmod._lookup_order_result(dict(eo, status='refunded'), 'ABCD2345')
    check(f'F6[{lg}] _lookup_order_result 환불 메시지 = expired.api.ORDER_REFUNDED_2', out['message'] == J[lg]['expired.api.ORDER_REFUNDED_2'], out['message'])
    out2 = appmod._lookup_order_result(eo, 'ABCD2345')
    check(f'F7[{lg}] _lookup_order_result 만료 메시지 = expired.api.REPORT_EXPIRED_alt', out2['message'] == J[lg]['expired.api.REPORT_EXPIRED_alt'], out2['message'])
# ko 메시지 그대로
eko2 = seed('KEX000000000000000000000001', 'ko', 2990, 'KRW', paid_at=NOW - timedelta(days=40))
r = client.get(f'/api/orders/{eko2["order_token"]}/screen')
check('F8 ko 만료 API 메시지 = 기존 한국어 그대로', r.status_code == 410 and r.get_json()['error']['message'] == '보관 기간이 지나 삭제된 주문입니다.', r.get_json())
roko = seed('KRF000000000000000000000001', 'ko', 2990, 'KRW', status='refunded', screen_json=STUB_SCREEN)
r = client.get(f'/report/{roko["order_token"]}/screen')
check('F9 ko 환불 화면 HTML = 기존 한국어 그대로', r.status_code == 410
      and r.get_data(as_text=True) == '<h1>환불된 주문입니다</h1><p>환불이 완료되어 화면 열람이 닫혔어요.</p>')

# ---------------------------------------------------------------- G. 가상 주문 렌더 산출물 점검(있으면)
section('G. 가상 주문 렌더 산출물(qa/render_checks.json · ko_regression) 확인')
rc_path = QA / 'render_checks.json'
if rc_path.exists():
    rc = json.loads(rc_path.read_text(encoding='utf-8'))
    for lg in ('ja', 'en'):
        c = rc['langs'][lg]
        check(f'G1[{lg}] 메일·화면·만료·404 한글 0', c['email_hangul_html'] == 0 and c['email_hangul_text'] == 0
              and c['email_hangul_subject'] == 0 and c['screen_hangul'] == 0 and c['expired_hangul'] == 0
              and c['not_found_hangul'] == 0)
        check(f'G2[{lg}] 화면 footer1 빈 줄 없음(footer2만·br 0)', c['screen_footer1_absent_ok'] is True and c['screen_footer_has_br'] is False)
        check(f'G3[{lg}] 환불 s10 밖 한글 0 · s9 이메일만', c['refund_hangul_outside_s10'] == 0 and c['refund_s9_email_only'] is True)
    check('G4 ko 회귀 전부 0바이트 동일', rc['ko']['all_same'] is True and rc['ko']['refund_identical_to_live'] is True,
          [k for k, v in rc['ko']['compare'].items() if not v['same']])
    check('G5 환불 ko 파일 원본 그대로', rc['langs']['ja']['refund_ko_untouched'] is True)
else:
    check('G0 render_checks.json 없음(렌더 스크립트 먼저 실행 필요)', False)


# ---------------------------------------------------------------- H. v3.2 · 새 JSON · 폰트
section('H. v3.2 반영(v3.2 화면·새 mail_refund_ja_en·환불/메일 산세리프 폰트) 점검')
import hashlib
jpath = OUT / 'checkout' / 'i18n' / 'mail_refund_ja_en.json'
check('H1 새 mail_refund_ja_en.json md5 = e4f7f2569a706372316d318a127f0ed2 (입력 그대로)',
      hashlib.md5(jpath.read_bytes()).hexdigest() == 'e4f7f2569a706372316d318a127f0ed2')
check('H2 JA expired.h1 = 「保管期間が終了しました」 (이전 「保管期間が過ぎたため、削除しました」 아님)',
      J['ja']['expired.h1'] == '保管期間が終了しました' and J['ja']['expired.h1'] != '保管期間が過ぎたため、削除しました')
nyja = json.loads((W / 'inputs' / 'v32' / 'ny' / 'newyear_ja.json').read_text(encoding='utf-8'))
check('H3 v3.2 JA 사전 — 어색한 한 줄 수정 반영(새 문장 있고 옛 문장 없음)',
      nyja.get('친구에게 내 사람 이야기 다 털어놓기') == '友人に相手の話を何でも打ち明ける'
      and '友人に自分の相手の話を全部打ち明ける' not in nyja.values(),
      nyja.get('친구에게 내 사람 이야기 다 털어놓기'))
ja32 = (W / 'build' / 'v32_ja.html').read_text(encoding='utf-8')
en32 = (W / 'build' / 'v32_en.html').read_text(encoding='utf-8')
ja31 = (W / 'build' / 'v31_ja.html').read_text(encoding='utf-8')
en31 = (W / 'build' / 'v31_en.html').read_text(encoding='utf-8')
check('H4 v3.2 ja/en 빌드 md5 = 3810854e… / c7d550a9…',
      hashlib.md5((W / 'build' / 'v32_ja.html').read_bytes()).hexdigest().startswith('3810854e')
      and hashlib.md5((W / 'build' / 'v32_en.html').read_bytes()).hexdigest().startswith('c7d550a9'))
dj = sum(1 for a, b in zip(ja31.splitlines(), ja32.splitlines()) if a != b)
de = sum(1 for a, b in zip(en31.splitlines(), en32.splitlines()) if a != b)
check('H5 v3.1→v3.2 변경 줄 = ja 1줄(어색한 문장) · en 1줄(표지 ilgan) 만',
      dj == 1 and de == 1 and len(ja31.splitlines()) == len(ja32.splitlines()) and len(en31.splitlines()) == len(en32.splitlines()),
      (dj, de))
check('H6 v3.2 ja = 새 문장 포함 · 옛 문장 없음', '友人に相手の話を何でも打ち明ける' in ja32 and '友人に自分の相手の話を全部打ち明ける' not in ja32)
check('H7 v3.2 en 표지 = ilgan_<일간>.jpg (끝 그림 lantern_end.jpg 와 다름 · guide_cover.jpg 표지 아님)',
      "'ilgan_'+o.D+'.jpg" in en32 and "guide_cover.jpg\" alt=\"\"><figcaption><small>2027" not in en32.replace(' ', ''))
for lg in ('ja', 'en'):
    rf = (OUT / 'site' / f'refund.{lg}.html').read_text(encoding='utf-8')
    r = client.get('/refund?lang=' + lg)
    check(f'H8[{lg}] 환불 = 산세리프 스택(Noto Sans KR/JP + Google Fonts link) · Gothic A1/Noto Serif 없음',
          'fonts.googleapis.com' in rf and 'Noto+Sans+JP' in rf and 'Noto+Sans+KR' in rf
          and '"Noto Sans KR","Noto Sans JP",sans-serif' in rf
          and 'Gothic A1' not in rf and 'Noto Serif JP' not in rf and r.get_data(as_text=True) == rf)
    check(f'H9[{lg}] 환불 h1 = Hahmlet → 안 되면 산세리프(Noto Sans JP/KR, serif 기본값 아님)',
          'Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif' in rf)
# mail HTML ja/en — build_message
oja = seed('V3JA000000000000000000000001', 'ja', 680, 'JPY', screen_json=STUB_SCREEN)
oen = seed('V3EN000000000000000000000001', 'en', 499, 'USD', screen_json=STUB_SCREEN)
mja = delivery.build_message(oja); men = delivery.build_message(oen)
for lg, m in (('ja', mja), ('en', men)):
    h = m['html']
    check(f'H10[{lg}] 메일 HTML = 같은 산세리프 스택 + Google Fonts link(card 에도 스택)',
          'fonts.googleapis.com' in h and "font-family:'Noto Sans KR','Noto Sans JP','Apple SD Gothic Neo',Arial,sans-serif" in h
          and 'font-family:' in h.split('<div style="max-width:560px')[1][:250])
    check(f'H11[{lg}] 메일 HTML 한글 0 유지', not KO.findall(h))
vk = QA / 'v3_checks.json'
if vk.exists():
    V = json.loads(vk.read_text(encoding='utf-8'))
    ec = V.get('en_covers', {})
    check('H12 EN 표지 10종(일간 그림 10장) 전부 로드 · 390px 넘침 0 · 서로 다른 파일 10개',
          ec.get('all_10_loaded') is True and ec.get('count') == 10 and ec.get('page_w') == 390
          and len(set(ec.get('distinct_ilgan_files') or [])) == 10, ec.get('distinct_ilgan_files'))
    jh = V.get('ja_expired_h1', {})
    check('H13 JA 지난 링크 제목 「保管期間が終了しました」 390px 에서 1줄',
          jh.get('text') == '保管期間が終了しました' and jh.get('single_line') is True, jh.get('lines_est'))
    for lg in ('ja', 'en'):
        ff = V.get('fonts', {}).get(lg, {})
        rf_ok = (ff.get('refund', {}).get('body_family', '').startswith('"Noto Sans KR", "Noto Sans JP", sans-serif')
                 and 'sans-serif' in ff.get('refund', {}).get('h1_family', '')
                 and ff.get('refund', {}).get('has_link') is True)
        em_ok = ('sans-serif' in ff.get('email', {}).get('p_family', '')
                 and 'Noto Sans' in ff.get('email', {}).get('p_family', '')
                 and ff.get('email', {}).get('has_link') is True)
        check(f'H14[{lg}] 390px 실측 — 환불 body 산세리프 · 메일 p 산세리프', rf_ok and em_ok,
              (ff.get('refund', {}).get('body_family'), ff.get('email', {}).get('p_family')))
    cm_path = QA / 'captures_manifest.json'
    if cm_path.exists():
        cm = json.loads(cm_path.read_text(encoding='utf-8'))
        bad = [k for k, v in cm.items() if v.get('h_overflow') or v.get('page_w', 0) > 390 or v.get('failed_requests')]
        check('H15 390px 캡처 10장 전부 넘침 0 · 실패 요청 0', not bad, bad)
else:
    check('H0 v3_checks.json 없음(qa_v3_assets.py 먼저 실행 필요)', False)

# ---------------------------------------------------------------- 요약
passed = sum(1 for r in RESULTS if r['ok'])
(QA / 'unit_tests.json').write_text(json.dumps({'passed': passed, 'failed': len(RESULTS) - passed, 'total': len(RESULTS),
                                                'results': RESULTS}, ensure_ascii=False, indent=1), encoding='utf-8')
print('\n== TOTAL %d PASS / %d FAIL' % (passed, len(RESULTS) - passed))
sys.exit(0 if passed == len(RESULTS) else 1)
