# -*- coding: utf-8 -*-
"""해외 법적 6장 + sitemap 사본 QA — 390×844 · 한글 0(본문, s10 사업자 값 예외) · 산세리프 폰트 · 가로 넘침 0 · 링크 실재."""
import hashlib
import html as _html
import json
import os
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))

from playwright.sync_api import sync_playwright

W = pathlib.Path('/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27')
OUT = W / 'out' / 'site'
QA = W / 'qa'
CAPS = QA / 'captures'
CAPS.mkdir(parents=True, exist_ok=True)
HANGUL = re.compile(r'[가-힣]')

summary = {'pages': {}, 'sitemap': {}, 'index_links': {}, 'pass': 0, 'fail': 0, 'checks': []}


def check(name, ok, detail=None):
    summary['checks'].append({'name': name, 'ok': bool(ok), 'detail': detail})
    if ok:
        summary['pass'] += 1
    else:
        summary['fail'] += 1
    print(('PASS ' if ok else 'FAIL ') + name, '' if ok else detail)


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


# ---------- 1. 정적 검사 ----------
legal = ['refund.ja.html', 'terms.ja.html', 'privacy.ja.html', 'refund.en.html', 'terms.en.html', 'privacy.en.html']
for fn in legal:
    p = OUT / fn
    check(f'{fn} exists', p.exists())
    s = p.read_text(encoding='utf-8')
    # 본문 중 s10 biz 블록을 뺀 텍스트에 한글이 없는지
    body = s[s.index('<body'):]
    biz = re.search(r'<ul class="biz"[^>]*>.*?</ul>', body, flags=re.S)
    outside = body.replace(biz.group(0), '') if biz else body
    # 제목/본문 밖 태그 속성(data-i18n-excuse) 은 한글 아님
    hn_out = HANGUL.findall(re.sub(r'<[^>]+>', '', outside))
    hn_biz = HANGUL.findall(re.sub(r'<[^>]+>', '', biz.group(0))) if biz else []
    check(f'{fn} 본문 한글 0 (s10 사업자 값 제외)', len(hn_out) == 0, ''.join(hn_out[:20]))
    check(f'{fn} s10 사업자 정보 블록 = refund와 동일 예외(data-i18n-excuse)',
          biz is not None and 'data-i18n-excuse="s10-ko-values"' in biz.group(0) and len(hn_biz) > 0,
          {'biz_hangul': len(hn_biz)})
    check(f'{fn} 산세리프 스택 (body Noto Sans KR/JP + sans-serif, h1 Hahmlet + sans-serif fallback)',
          'font:17px/1.75 "Noto Sans KR","Noto Sans JP",sans-serif' in s
          and 'h1{font:700 31px/1.3 Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif' in s
          and 'Gothic A1' not in s and 'Noto Serif' not in s)
    check(f'{fn} Google Fonts link (Hahmlet · Noto Sans JP · Noto Sans KR)', 'fonts.googleapis.com' in s and 'Hahmlet' in s)
    check(f'{fn} 자리표시자 잔여 0', '{contact}' not in s and '{biz_' not in s and '{date}' not in s,
          re.findall(r'\{[a-z_]+\}', s)[:5])
    # 내부 링크 존재
    hrefs = re.findall(r'href="([^"]+)"', s)
    internal = [h for h in hrefs if not h.startswith(('http', 'mailto:', '#'))]
    missing = [h for h in internal if not (OUT / h).exists()]
    check(f'{fn} 내부 링크 실재 ({internal})', len(missing) == 0, missing)
    check(f'{fn} 링크는 같은 언어(index/terms/refund/privacy .lang.html)',
          all(h.endswith(f'.{fn[-7:-5]}.html') for h in internal), internal)

# JSON 문장 그대로 들어갔는지 (전수)
tp = json.loads((W / 'inputs' / 'terms_privacy_ja_en.json').read_text(encoding='utf-8'))
mr = json.loads((W / 'inputs' / 'mail_refund_ja_en.json').read_text(encoding='utf-8'))
for lang in ('ja', 'en'):
    for doc in ('terms', 'privacy'):
        s = (OUT / f'{doc}.{lang}.html').read_text(encoding='utf-8')
        txt = _html.unescape(re.sub(r'<[^>]+>', '', s[s.index('<body'):]))
        missing = []
        for sec in tp[lang][doc]['sections']:
            if sec[0] not in txt:
                missing.append('H:' + sec[0])
            for p in sec[1]:
                p2 = re.sub(r'\{biz_[a-z_]+\}', '', p)
                frag = p2.split('：')[0] if '：' in p2 else (p2.split(':')[0] if p2.startswith('Business') or p2.startswith('Representative') or p2.startswith('Address') or p2.startswith('Mail') or p2.startswith('Hosting') else p2)
                if p.strip() == '{contact}':
                    ok = 'ehdxo9518@gmail.com' in txt
                else:
                    # 값 자리표시자를 뺀 나머지 조각이 전부 있는지 (콜론 앞뒤 분리)
                    pieces = [x for x in re.split(r'\{biz_[a-z_]+\}', p) if x.strip()]
                    ok = all(x in txt for x in pieces)
                if not ok:
                    missing.append('P:' + p[:40])
        check(f'{doc}.{lang} JSON 문장 누락 0', len(missing) == 0, missing[:5])
        check(f'{doc}.{lang} 제목 = JSON title', tp[lang][doc]['title'] in s)

# refund.ja/en = v6 원본 + 하단 링크 2곳만 같은 언어로 교체(그 외 0바이트 동일)
for lg, want in (('ja', '957341b4aa2a91538061e63969efb9e0'), ('en', '9de0d523d19ef84afc078f2c6e1e6b7d')):
    v6 = (W / 'inputs' / f'refund.{lg}.html').read_text(encoding='utf-8')
    cur = (OUT / f'refund.{lg}.html').read_text(encoding='utf-8')
    back = cur.replace(f'terms.{lg}.html', 'terms.html').replace(f'privacy.{lg}.html', 'privacy.html')
    check(f'refund.{lg}.html = v6 원본({want[:8]}) 링크 2곳만 교체 · 나머지 0바이트 동일', back == v6 and cur != v6 and md5(W / 'inputs' / f'refund.{lg}.html') == want)
    check(f'refund.{lg}.html 링크 같은 언어(terms/privacy.{lg}.html)', f'href="terms.{lg}.html"' in cur and f'href="privacy.{lg}.html"' in cur)
# お届けした日から / from the day we deliver
check('terms.ja 「お届けした日から」 있음', 'お届けした日から' in (OUT / 'terms.ja.html').read_text(encoding='utf-8'))
check('terms.en 「from the day we deliver」 있음', 'from the day we deliver' in (OUT / 'terms.en.html').read_text(encoding='utf-8'))
for fn in legal:
    s = (OUT / fn).read_text(encoding='utf-8')
    check(f'{fn} 옛 문구 없음 (お支払いの日から / day of payment)', 'お支払いの日から' not in s and 'day of payment' not in s)

# sitemap
live_sm = (W / 'base' / 'sitemap.xml').read_text(encoding='utf-8')
new_sm = (OUT / 'sitemap.xml').read_text(encoding='utf-8')
check('sitemap KO 4 URL 원문 그대로 접두 보존', new_sm.startswith(live_sm[:live_sm.index('</urlset>')]))
ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
root = ET.fromstring(new_sm)
locs = [e.text for e in root.findall('s:url/s:loc', ns)]
want_new = ['https://paljagyeol.com/index.ja.html', 'https://paljagyeol.com/index.en.html',
            'https://paljagyeol.com/terms.ja.html', 'https://paljagyeol.com/terms.en.html',
            'https://paljagyeol.com/refund.ja.html', 'https://paljagyeol.com/refund.en.html',
            'https://paljagyeol.com/privacy.ja.html', 'https://paljagyeol.com/privacy.en.html']
check('sitemap XML 파싱 ok · URL 12개 (KO 4 + JA/EN 8)', len(locs) == 12 and all(u in locs for u in want_new), locs)
missing_files = [u for u in want_new if not (OUT / u.rsplit('/', 1)[1]).exists()]
check('sitemap JA/EN 8 URL 전부 out/site 파일 실재', len(missing_files) == 0, missing_files)
check('sitemap KO 4 URL 무변경', locs[:4] == ['https://paljagyeol.com/', 'https://paljagyeol.com/terms.html',
                                             'https://paljagyeol.com/refund.html', 'https://paljagyeol.com/privacy.html'], locs[:4])

# ---------- 2. 390×844 렌더 검사 ----------
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
    for fn in legal:
        lg = fn[-7:-5]
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        errs = []
        q.on('pageerror', lambda e: errs.append(str(e)[:120]))
        # 오프라인 렌더(폰트 요청만 허용하지 않고 전부 차단 → sans-serif 폴백 포함 확인)
        q.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        q.goto(f'file://{OUT / fn}')
        q.wait_for_timeout(300)
        info = q.evaluate('''() => {
            const de = document.documentElement, b = document.body;
            const vis = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
            const over = [...document.querySelectorAll('main *')].filter(e => vis(e) && (e.getBoundingClientRect().right > 390.5 || e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0) && !e.closest('svg'))
              .map(e => e.tagName + '.' + (e.className || '') + ':' + (e.innerText || '').slice(0, 24)).slice(0, 5);
            const txt = b.innerText;
            const bizTxt = document.querySelector('.biz') ? document.querySelector('.biz').innerText : '';
            const noBiz = bizTxt ? txt.replace(bizTxt, '') : txt;
            const allTextNodes = [];
            const walker = document.createTreeWalker(b, NodeFilter.SHOW_TEXT);
            let n; while ((n = walker.nextNode())) { if (n.parentElement.closest('.biz')) continue; if (n.nodeValue.trim()) allTextNodes.push(n.nodeValue); }
            return {
              lang: de.lang, title: document.title,
              scrollW: de.scrollWidth, clientW: de.clientWidth, scrollH: de.scrollHeight,
              over,
              hangulOutsideBiz: (noBiz.match(/[\\uac00-\\ud7a3]/g) || []).length,
              hangulBiz: (bizTxt.match(/[\\uac00-\\ud7a3]/g) || []).length,
              bodyFont: getComputedStyle(b).fontFamily,
              pFont: (document.querySelector('main p') ? getComputedStyle(document.querySelector('main p')).fontFamily : ''),
              h1Font: getComputedStyle(document.querySelector('h1')).fontFamily,
              h1: (document.querySelector('h1') || {}).innerText,
              h2n: document.querySelectorAll('main h2').length,
              small: (document.querySelector('small') || {}).innerText,
              linkCount: document.querySelectorAll('main a').length,
            };
        }''')
        out_png = CAPS / f'{fn.replace(".html", "")}_390.png'
        q.screenshot(path=str(out_png), full_page=True)
        c.close()
        summary['pages'][fn] = {**info, 'pageerrors': errs, 'capture': str(out_png.relative_to(W))}
        check(f'{fn} 390px 가로 넘침 0 (scrollWidth={info["scrollW"]})', info['scrollW'] <= 390 and not info['over'], info['over'])
        check(f'{fn} 화면 텍스트 한글 0 (s10 제외)', info['hangulOutsideBiz'] == 0, info['hangulOutsideBiz'])
        check(f'{fn} computed body/p = sans-serif 스택 · h1 = Hahmlet + sans-serif',
              'sans-serif' in info['bodyFont'] and 'sans-serif' in info['pFont'] and 'Hahmlet' in info['h1Font'] and 'sans-serif' in info['h1Font'],
              (info['bodyFont'], info['h1Font']))
        check(f'{fn} 페이지 오류 0', len(errs) == 0, errs)

    # index.ja/en — 헤드(canonical·hreflang) + 푸터 6장 링크 + 첫 화면 390 넘침/한글
    for lg in ('ja', 'en'):
        fn = f'index.{lg}.html'
        s = (OUT / fn).read_text(encoding='utf-8')
        links = re.findall(r'class="ny-foot".*?</div>', s, flags=re.S)
        foot = links[0] if links else ''
        need = [f'{d}.{lg}.html' for d in ('refund', 'terms', 'privacy')]
        check(f'{fn} 푸터에 {need} 링크', all(h in foot for h in need), need)
        check(f'{fn} canonical = https://paljagyeol.com/{fn}', f'<link rel="canonical" href="https://paljagyeol.com/{fn}">' in s)
        check(f'{fn} hreflang ko/ja/en/x-default 4줄',
              all(f'hreflang="{a}" href="{u}"' in s for a, u in (
                  ('ko', 'https://paljagyeol.com/'), ('ja', 'https://paljagyeol.com/index.ja.html'),
                  ('en', 'https://paljagyeol.com/index.en.html'), ('x-default', 'https://paljagyeol.com/index.en.html'))))
        check(f'{fn} #nyonly CSS에 #paypal-sheet 허용 · #ov/#gate만 노출',
              'body>:not(#ov):not(#gate):not(#paypal-sheet){display:none!important}' in s)
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        errs = []
        q.on('pageerror', lambda e: errs.append(str(e)[:120]))
        q.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        q.goto(f'file://{OUT / fn}#newyear')
        q.wait_for_timeout(800)
        k = q.evaluate('''() => {
            const ov = document.getElementById('ov');
            const vis = [...document.querySelectorAll('body > *')].filter(e => getComputedStyle(e).display !== 'none').map(e => e.id || e.tagName);
            const t = ov ? ov.innerText : '';
            return {visibleTop: vis, hangulOv: (t.match(/[\\uac00-\\ud7a3]/g) || []).length, scrollW: document.documentElement.scrollWidth,
                    foot: [...document.querySelectorAll('.ny-foot a')].map(a => a.getAttribute('href'))};
        }''')
        q.screenshot(path=str(CAPS / f'{fn.replace(".html", "")}_first_390.png'))
        c.close()
        summary['index_links'][fn] = k
        check(f'{fn} 첫 화면 390 넘침 0 · #ov/#gate만 표시', k['scrollW'] <= 390 and all(x in ('ov', 'gate') for x in k['visibleTop']), k['visibleTop'])
        check(f'{fn} 첫 화면(#ov) 한글 0', k['hangulOv'] == 0, k['hangulOv'])
        check(f'{fn} 푸터 링크 렌더 = refund/terms/privacy .{lg}.html + 문의 mailto',
              k['foot'] == [f'refund.{lg}.html', f'terms.{lg}.html', f'privacy.{lg}.html', 'mailto:ehdxo9518@gmail.com'], k['foot'])
        check(f'{fn} 페이지 오류 0', len(errs) == 0, errs)
    b.close()

(QA / 'legal_390_checks.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"\n== TOTAL {summary['pass']} PASS / {summary['fail']} FAIL")
sys.exit(0 if summary['fail'] == 0 else 1)
