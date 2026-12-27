# -*- coding: utf-8 -*-
"""ny_v6_pages.zip 교체 검증 — out/site/index.ja.html · index.en.html (2026-12-27 19:1x).

- zip md5 a68629eb… · 702,365B · 구성 index.ja.html · index.en.html
- 추출본 md5 = out/site md5 (ja 03b92121 · en b966035b) · 0바이트 동일
- v5 빌드 대비 바뀐 것 = 2곳뿐 (NYC1 함수 1줄 추가 replace · 「나의 한 장」 figure 1줄 insert)
- 정적: lang/title/description/canonical/hreflang 4줄/og:url/nyonly CSS/푸터 6장 링크 · 나의 한 장 표기
- 390×844 무결제 렌더: 첫 화면 → 생일 입력 → 무료 결과 「나의 한 장」 표시 · 한글 0 · 가로 넘침 0 · 오류 0 · 결제/API 요청 0
- 라이브 무변경 읽기 전용 실측 + img/ilgan_0~9.jpg 200
결과: qa/index_v6_checks.json · 캡처 qa/captures/index.{ja,en}_card_390.png
"""
import difflib
import hashlib
import json
import os
import pathlib
import re
import sys
import zipfile

os.environ.setdefault('LD_LIBRARY_PATH',
                      '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa: E402
import requests  # noqa: E402

W = pathlib.Path('/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27')
OUT = W / 'out' / 'site'
QA = W / 'qa'
CAPS = QA / 'captures'
CAPS.mkdir(parents=True, exist_ok=True)
ZIP = W / 'inputs' / 'ny_v6_pages.zip'
PREV = W / 'inputs' / 'v5_extracted'
V6X = W / 'inputs' / 'v6_extracted'
HANGUL = re.compile(r'[가-힣]')

S = {'checks': [], 'pass': 0, 'fail': 0}


def check(name, ok, detail=None):
    S['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
    S['pass' if ok else 'fail'] += 1
    print(('PASS ' if ok else 'FAIL ') + name, '' if ok else detail)


def md5b(b):
    return hashlib.md5(b).hexdigest()


# 1. zip
zb = ZIP.read_bytes()
S['zip'] = {'md5': md5b(zb), 'bytes': len(zb)}
check('ny_v6_pages.zip md5 a68629eb… · 702,365B (첨부 1586685027150733433)',
      md5b(zb) == 'a68629eb5614799db2eb5548ed0a9205' and len(zb) == 702365, S['zip'])
zf = zipfile.ZipFile(ZIP)
S['zip_entries'] = sorted(i.filename for i in zf.infolist())
check('zip 구성 = index.ja.html · index.en.html 2개',
      S['zip_entries'] == ['index.en.html', 'index.ja.html'], S['zip_entries'])

S['index'] = {}
for lg in ('ja', 'en'):
    fn = f'index.{lg}.html'
    new_b = (OUT / fn).read_bytes()
    zip_b = zf.read(fn)
    ext_b = (V6X / fn).read_bytes()
    prev_b = (PREV / fn).read_bytes()
    S['index'][fn] = {'md5': md5b(new_b), 'bytes': len(new_b), 'zip_md5': md5b(zip_b),
                      'prev_v5_md5': md5b(prev_b), 'prev_v5_bytes': len(prev_b)}
    check(f'{fn} = zip 추출본 0바이트 동일 · out/site = inputs/v6_extracted 0바이트 동일 (md5 {md5b(new_b)})',
          new_b == zip_b == ext_b, S['index'][fn])
if True:
    check('index.ja.html md5 = 03b92121… (1,120,606B = 클로드 안내와 일치)',
          S['index']['index.ja.html']['md5'] == '03b92121bfd10d17a60b9fd9b523da99'
          and S['index']['index.ja.html']['bytes'] == 1120606, S['index']['index.ja.html'])
    check('index.en.html md5 = b966035b… (1,103,766B = 클로드 안내와 일치)',
          S['index']['index.en.html']['md5'] == 'b966035b715b09f3fce35938ee9c6745'
          and S['index']['index.en.html']['bytes'] == 1103766, S['index']['index.en.html'])

for lg in ('ja', 'en'):
    fn = f'index.{lg}.html'
    a = (PREV / fn).read_text(encoding='utf-8').splitlines()
    b = (OUT / fn).read_text(encoding='utf-8').splitlines()
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal':
            ops.append({'op': tag, 'old_lines': [i1 + 1, i2], 'new_lines': [j1 + 1, j2],
                        'old': a[i1:i2], 'new': b[j1:j2]})
    S['index'][fn]['diff_vs_v5'] = {
        'op_count': len(ops),
        'old_changed_lines': sum(o['old_lines'][1] - o['old_lines'][0] + 1 for o in ops),
        'new_changed_lines': sum(o['new_lines'][1] - o['new_lines'][0] + 1 for o in ops),
        'ops': [{'op': o['op'], 'old': [x[:160] for x in o['old']], 'new': [x[:160] for x in o['new']]} for o in ops]}
    d = S['index'][fn]['diff_vs_v5']
    check(f'{fn} v5 대비 바뀐 곳 = 2개뿐 (NYC1 함수 1줄 추가 · 「나의 한 장」 figure 1줄 insert) · 나머지 줄 0',
          d['op_count'] == 2 and [o['op'] for o in ops] == ['replace', 'insert']
          and ops[0]['old_lines'][1] - ops[0]['old_lines'][0] + 1 == 1
          and ops[0]['new_lines'][1] - ops[0]['new_lines'][0] + 1 == 2
          and any('function NYC1' in x for x in ops[0]['new'])
          and ops[1]['new_lines'][1] - ops[1]['new_lines'][0] + 1 == 1
          and 'ny1c' in ops[1]['new'][0] and "img/ilgan_" in ops[1]['new'][0],
          d['ops'])

    s = b and (OUT / fn).read_text(encoding='utf-8')
    check(f'{fn} <html lang="{lg}">', f'<html lang="{lg}">' in s)
    check(f'{fn} canonical = https://paljagyeol.com/{fn}',
          f'<link rel="canonical" href="https://paljagyeol.com/{fn}">' in s)
    check(f'{fn} hreflang ko/ja/en/x-default 4줄',
          all(f'hreflang="{x}" href="{u}"' in s for x, u in (
              ('ko', 'https://paljagyeol.com/'), ('ja', 'https://paljagyeol.com/index.ja.html'),
              ('en', 'https://paljagyeol.com/index.en.html'), ('x-default', 'https://paljagyeol.com/index.en.html'))))
    if lg == 'ja':
        title_ok = '<title>2027年 新年の運勢｜八字結</title>' in s
    else:
        title_ok = '<title>Your 2027 New Year reading | Paljagyeol</title>' in s
    check(f'{fn} og:url = https://paljagyeol.com/{fn} · title 언어별',
          f'<meta property="og:url" content="https://paljagyeol.com/{fn}">' in s and title_ok)
    check(f'{fn} #nyonly CSS에 #paypal-sheet 허용',
          'body>:not(#ov):not(#gate):not(#paypal-sheet){display:none!important}' in s)
    check(f'{fn} v5 fix5 마커 유지 — pointer:coarse 게이트 2 · hstep setTimeout 1',
          s.count('!matchMedia("(pointer:coarse)").matches') == 2
          and 'if(on&&o.k!=="etc")setTimeout(()=>{if(hstep===1&&je.s&&je.stk===o.k)setStep(2)},260);' in s)
    # 나의 한 장 (v6 신규)
    # 나의 한 장 (v6 신규)
    want_cap = 'あなたの一枚・生まれた日の文字' if lg == 'ja' else 'Your card · Your day of birth'
    check(f'{fn} 나의 한 장 figure — ny1c · img/ilgan_<D>.jpg · 문구 「{want_cap}」 · 무료(nyPaid)일 때만',
          '<figure class="ny1c"' in s and "+(nyPaid?'':'<figure class=" in s
          and want_cap in s and "img/ilgan_'+ch.D+'.jpg" in s)
    check(f'{fn} NY1C 10개 그림 문구 · NYC1() 함수 존재',
          'var NY1C=[[' in s and 'function NYC1(x)' in s and s.count('NY1C[ch.D]') >= 1
          and (lg != 'en' or 'function NYUP(x)' in s))
    # 푸터 6장 링크
    foot = re.search(r'<div class="ny-foot">.*?</div>', s, re.S)
    foot = foot.group(0) if foot else ''
    want = [f'refund.{lg}.html', f'terms.{lg}.html', f'privacy.{lg}.html']
    check(f'{fn} 푸터 링크 = {want} + mailto', all(f'href="{x}"' in foot for x in want)
          and 'mailto:ehdxo9518@gmail.com' in foot, foot[:200])
    missing = [x for x in want if not (OUT / x).exists()]
    check(f'{fn} 푸터 링크 대상 파일 실재', not missing, missing)

six = {f'{d}.{lg}.html' for lg in ('ja', 'en') for d in ('refund', 'terms', 'privacy')}
linked = set()
for lg in ('ja', 'en'):
    s = (OUT / f'index.{lg}.html').read_text(encoding='utf-8')
    foot = re.search(r'<div class="ny-foot">.*?</div>', s, re.S).group(0)
    linked |= {h for h in re.findall(r'href="([^"]+)"', foot) if h.endswith('.html')}
S['footer_six'] = {'expected': sorted(six), 'linked': sorted(linked), 'match': linked == six,
                   'files_exist': all((OUT / x).exists() for x in six)}
check('푸터 6장 링크 일치 — index.ja(3) + index.en(3) = refund/terms/privacy .ja/.en 6장 전부 · 파일 실재',
      linked == six and all((OUT / x).exists() for x in six), S['footer_six'])

# 2. 390×844 무결제 렌더 — 첫 화면 → 생일 입력 → 무료 결과 「나의 한 장」
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
    for lg in ('ja', 'en'):
        fn = f'index.{lg}.html'
        want_cap = 'あなたの一枚' if lg == 'ja' else 'Your card'
        city = '8' if lg == 'ja' else '32'  # 東京 / ニューヨーク
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        errs = []
        reqs = []
        q.on('pageerror', lambda e: errs.append(str(e)[:140]))
        img_cache = {}

        def _route(route, request):
            u = request.url
            if u.startswith('file:'):
                m = re.search(r'/img/ilgan_(\d+)\.jpg$', u)
                if m and not pathlib.Path(u[7:]).exists():
                    # 로컬 사본에 img/ 폴더 없음 → 라이브의 같은 그림(읽기 전용)으로 채워 실제 그림 표시 확인
                    if m.group(1) not in img_cache:
                        rr = requests.get(f'https://paljagyeol.com/img/ilgan_{m.group(1)}.jpg', timeout=30)
                        img_cache[m.group(1)] = (rr.status_code, rr.content)
                    st, body = img_cache[m.group(1)]
                    route.fulfill(status=st, content_type='image/jpeg', body=body)
                    return
                route.continue_()
                return
            reqs.append(u)
            route.abort()

        q.route('**/*', _route)
        q.goto(f'file://{OUT / fn}#newyear')
        q.wait_for_timeout(2600)  # gate 페이드 후 첫 화면(#ov)
        first = q.evaluate('''() => {
            const de = document.documentElement;
            const g = document.getElementById('gate');
            const gateGone = !g || getComputedStyle(g).display === 'none' || parseFloat(getComputedStyle(g).opacity) < 0.05;
            const visibleEls = [...document.querySelectorAll('body > *')].filter(e => getComputedStyle(e).display !== 'none');
            const ov = document.getElementById('ov');
            const txt = ov ? ov.innerText : '';
            return {visibleTop: visibleEls.map(e => e.id || e.tagName), gateGone,
                    hangul: (txt.match(/[\\uac00-\\ud7a3]/g) || []).length,
                    scrollW: de.scrollWidth, clientW: de.clientWidth,
                    foot: [...document.querySelectorAll('.ny-foot a')].map(a => a.getAttribute('href'))};
        }''')
        S['index'][fn]['first_390'] = {**first, 'pageerrors': list(errs)}
        check(f'{fn} 첫 화면 390×844 — 게이트 페이드 후 #ov만 · 오류 0 · 한글 0 · 가로 넘침 0 (scrollWidth={first["scrollW"]})',
              first['gateGone'] and all(x in ('ov', 'gate') for x in first['visibleTop'])
              and first['hangul'] == 0 and first['scrollW'] <= 390 and not errs,
              (first['visibleTop'], first['hangul'], first['scrollW'], errs))
        # 생일 입력 (1995-05-15 · 도시 선택) → 무료 결과
        q.fill('#nyY', '1995'); q.fill('#nyM', '5'); q.fill('#nyD', '15')
        q.select_option('#nyC', city)
        q.click('#nyGo')
        q.wait_for_selector('#nyRes', timeout=8000)
        q.wait_for_timeout(700)
        k = q.evaluate('''() => {
            const de = document.documentElement;
            const ov = document.getElementById('ov');
            const txt = ov ? ov.innerText : '';
            const f = document.querySelector('figure.ny1c');
            const img = f ? f.querySelector('img') : null;
            const over = [...document.querySelectorAll('#ov *')].filter(e => {
                const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
                return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0 && (r.right > 390.5 || r.left < -0.5);
            }).slice(0, 8).map(e => e.tagName + '#' + e.id + '.' + (e.className || '') + ':' + (e.innerText || '').slice(0, 24));
            return {figExists: !!f, figVisible: !!(f && f.getClientRects().length && getComputedStyle(f).display !== 'none'),
                    figText: f ? f.innerText : '', figImg: img ? img.getAttribute('src') : null,
                    figImgW: img ? img.getBoundingClientRect().width : 0, figImgNatural: img ? img.naturalWidth : 0,
                    title: (document.querySelector('.ny-title') || {}).innerText || '',
                    nyBuy: !!document.getElementById('nyBuy'),
                    scrollW: de.scrollWidth, over,
                    hangul: (txt.match(/[\\uac00-\\ud7a3]/g) || []).length,
                    foot: [...document.querySelectorAll('.ny-foot a')].map(a => a.getAttribute('href'))};
        }''')
        if k['figExists']:
            q.locator('figure.ny1c').screenshot(path=str(CAPS / f'index.{lg}_card_390.png'))
        # 「나의 한 장」 캡처(요소) + 결과 화면 상단 캡처
        q.screenshot(path=str(CAPS / f'index.{lg}_result_390.png'))
        c.close()
        ext = [u for u in reqs if not u.startswith('file:')]
        pay_api = [u for u in ext if not any(d in u for d in ('fonts.googleapis.com', 'fonts.gstatic.com', 'cdn.jsdelivr.net'))]
        S['index'][fn]['card_390'] = {**k, 'pageerrors': list(errs),
                                      'external_requests_blocked': sorted(set(ext)),
                                      'non_font_external_requests': pay_api}
        check(f'{fn} 무료 결과 「나의 한 장」 표시 — figure.ny1c 보임 · 문구에 「{want_cap}」 · img src=img/ilgan_N.jpg ({k["figImg"]}) · 그림 로드됨(naturalWidth {k.get("figImgNatural")})',
              k['figExists'] and k['figVisible'] and want_cap in k['figText']
              and bool(re.fullmatch(r'img/ilgan_[0-9]+\.jpg', k['figImg'] or '')) and k['figImgW'] > 100
              and k.get('figImgNatural', 0) > 0 and '丙' in k['figText'], k)
        check(f'{fn} 무료 결과 — 결제 버튼은 보이되 결제/API 요청 0 · 외부 요청은 폰트뿐(전부 차단) · 페이지 오류 0',
              k['nyBuy'] and not pay_api and not errs, (pay_api, errs, k['nyBuy']))
        check(f'{fn} 무료 결과 가로 넘침 0 (scrollWidth={k["scrollW"]}) · 넘침 엘리먼트 0', k['scrollW'] <= 390 and not k['over'], k['over'])
        check(f'{fn} 무료 결과 화면 한글 0 (「나의 한 장」 포함)', k['hangul'] == 0, k['hangul'])
        check(f'{fn} 무료 결과 푸터 링크 렌더 = refund/terms/privacy .{lg}.html + mailto',
              k['foot'] == [f'refund.{lg}.html', f'terms.{lg}.html', f'privacy.{lg}.html', 'mailto:ehdxo9518@gmail.com'], k['foot'])
    b.close()

# 3. 라이브 무변경 읽기 전용 실측 + 나의 한 장 그림 10장 실재
try:
    import requests
    live = {}
    for pth in ('/', '/index.html', '/index.ja.html', '/index.en.html', '/sitemap.xml', '/terms.html', '/refund.html', '/privacy.html'):
        r = requests.get('https://paljagyeol.com' + pth, timeout=40, headers={'User-Agent': 'Mozilla/5.0 (qa v6 readonly)'})
        live[pth] = {'status': r.status_code, 'bytes': len(r.content), 'md5': md5b(r.content)}
    S['live_readonly'] = live
    check('라이브 무변경 — / · /index.html md5 c3c5607f (1,100,225B · v5 배포본 그대로)',
          live['/']['md5'] == 'c3c5607f9d6560d09bbc4926cd2477b6' and live['/index.html']['md5'] == 'c3c5607f9d6560d09bbc4926cd2477b6')
    check('라이브 무변경 — /index.ja.html · /index.en.html 404 (해외 첫 화면 미배포)',
          live['/index.ja.html']['status'] == 404 and live['/index.en.html']['status'] == 404)
    check('라이브 무변경 — sitemap 43360f45 · terms a86cccbb · refund 5f0f7d45 · privacy df0ccbc4',
          live['/sitemap.xml']['md5'] == '43360f450ddef1bebaf72cd05c265000'
          and live['/terms.html']['md5'] == 'a86cccbb963ea138f912062e2dce1b4f'
          and live['/refund.html']['md5'] == '5f0f7d4505448c41ac5f59ac9dc3957b'
          and live['/privacy.html']['md5'] == 'df0ccbc42b931fd8b3636056cab4dc75')
    imgs = {}
    for i in range(10):
        r = requests.head(f'https://paljagyeol.com/img/ilgan_{i}.jpg', timeout=20, allow_redirects=True)
        imgs[i] = r.status_code
    S['live_ilgan_img'] = imgs
    check('나의 한 장 그림 10장 라이브 실재 — /img/ilgan_0~9.jpg 전부 200 (캡션 개체 ↔ 이미지 대응)', all(v == 200 for v in imgs.values()), imgs)
except Exception as e:  # noqa
    check('라이브 읽기 전용 실측', False, repr(e)[:200])

S['total'] = {'pass': S['pass'], 'fail': S['fail']}
(QA / 'index_v6_checks.json').write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"\n== TOTAL {S['pass']} PASS / {S['fail']} FAIL")
sys.exit(0 if S['fail'] == 0 else 1)
