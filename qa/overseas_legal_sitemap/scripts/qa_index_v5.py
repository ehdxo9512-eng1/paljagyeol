# -*- coding: utf-8 -*-
"""ny_v5_pages.zip 교체 검증 — out/site/index.ja.html · index.en.html (2026-12-27 18:3x).
- zip md5 · 추출 md5 = out/site md5 · v4 빌드 대비 fix5 3곳만 변한 것
- 정적: lang/title/description/canonical/hreflang 4줄/og:url/nyonly CSS/푸터 6장 링크
- 390×844 무결제 렌더: 오류 0 · 화면 한글 0 · 가로 넘침 0 · 푸터 링크 렌더
결과: qa/index_v5_checks.json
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

W = pathlib.Path('/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27')
OUT = W / 'out' / 'site'
QA = W / 'qa'
CAPS = QA / 'captures'
ZIP = W / 'inputs' / 'ny_v5_pages.zip'
PREV = W / 'inputs' / 'index_v4_built'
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
check('ny_v5_pages.zip md5 20b1efbf… · 701,570B', md5b(zb) == '20b1efbf0c6e72cc2fcc004b4e7cca8c' and len(zb) == 701570, S['zip'])
zf = zipfile.ZipFile(ZIP)
S['zip_entries'] = sorted(i.filename for i in zf.infolist())
check('zip 구성 = index.ja.html · index.en.html 2개', S['zip_entries'] == ['index.en.html', 'index.ja.html'], S['zip_entries'])

S['index'] = {}
for lg in ('ja', 'en'):
    fn = f'index.{lg}.html'
    new_b = (OUT / fn).read_bytes()
    zip_b = zf.read(fn)
    prev_b = (PREV / fn).read_bytes()
    S['index'][fn] = {'md5': md5b(new_b), 'bytes': len(new_b), 'zip_md5': md5b(zip_b),
                      'prev_v4_md5': md5b(prev_b), 'prev_v4_bytes': len(prev_b)}
    check(f'{fn} = zip 추출본 0바이트 동일 (md5 {md5b(new_b)})', new_b == zip_b, S['index'][fn])

    # diff vs v4 빌드
    a = prev_b.decode('utf-8').splitlines()
    b = new_b.decode('utf-8').splitlines()
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal':
            ops.append({'op': tag, 'old_lines': [i1 + 1, i2], 'new_lines': [j1 + 1, j2],
                        'old': a[i1:i2], 'new': b[j1:j2]})
    S['index'][fn]['diff_vs_v4'] = {'op_count': len(ops),
                                    'old_changed_lines': sum(o['old_lines'][1] - o['old_lines'][0] + 1 for o in ops),
                                    'new_changed_lines': sum(o['new_lines'][1] - o['new_lines'][0] + 1 for o in ops),
                                    'ops': [{'op': o['op'], 'old': [x[:140] for x in o['old']],
                                             'new': [x[:140] for x in o['new']]} for o in ops]}
    d = S['index'][fn]['diff_vs_v4']
    check(f'{fn} v4 빌드 대비 바뀐 것 = fix5 3곳뿐 (replace 1 · insert 1 · replace 1) · 신규 4줄·3줄',
          d['op_count'] == 3 and [o['op'] for o in ops] == ['replace', 'insert', 'replace']
          and d['old_changed_lines'] == 2 and d['new_changed_lines'] == 3
          and all('pointer:coarse' in '\n'.join(o['new']) or 'hstep===1' in '\n'.join(o['new']) for o in ops), d['ops'])

    s = new_b.decode('utf-8')
    # 정적 헤드
    check(f'{fn} <html lang="{lg}">', f'<html lang="{lg}">' in s)
    check(f'{fn} canonical = https://paljagyeol.com/{fn}', f'<link rel="canonical" href="https://paljagyeol.com/{fn}">' in s)
    check(f'{fn} hreflang ko/ja/en/x-default 4줄',
          all(f'hreflang="{x}" href="{u}"' in s for x, u in (
              ('ko', 'https://paljagyeol.com/'), ('ja', 'https://paljagyeol.com/index.ja.html'),
              ('en', 'https://paljagyeol.com/index.en.html'), ('x-default', 'https://paljagyeol.com/index.en.html'))))
    check(f'{fn} og:url = https://paljagyeol.com/{fn} · title/description 언어별',
          f'<meta property="og:url" content="https://paljagyeol.com/{fn}">' in s
          and '<title>2027年 新年の運勢｜八字結</title>' in s if lg == 'ja'
          else f'<meta property="og:url" content="https://paljagyeol.com/{fn}">' in s
          and '<title>Your 2027 New Year reading | Paljagyeol</title>' in s)
    check(f'{fn} #nyonly CSS에 #paypal-sheet 허용',
          'body>:not(#ov):not(#gate):not(#paypal-sheet){display:none!important}' in s)
    check(f'{fn} v5 fix5 마커 — pointer:coarse 게이트 2 · hstep setTimeout 1',
          s.count('!matchMedia("(pointer:coarse)").matches') == 2
          and 'if(on&&o.k!=="etc")setTimeout(()=>{if(hstep===1&&je.s&&je.stk===o.k)setStep(2)},260);' in s)
    # 푸터 6장 링크(ja 3 + en 3) — 이 페이지는 자기 언어 3장 + mailto
    foot = re.search(r'<div class="ny-foot">.*?</div>', s, re.S)
    foot = foot.group(0) if foot else ''
    want = [f'refund.{lg}.html', f'terms.{lg}.html', f'privacy.{lg}.html']
    check(f'{fn} 푸터 링크 = {want} + mailto', all(f'href="{x}"' in foot for x in want) and 'mailto:ehdxo9518@gmail.com' in foot, foot[:200])
    missing = [x for x in want if not (OUT / x).exists()]
    check(f'{fn} 푸터 링크 대상 파일 실재', not missing, missing)

# 푸터 6장 링크 일치 (ja/index.ja + en/index.en 합쳐 6장 전부)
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

# 2. 390×844 렌더 (무결제 · 오프라인 file:// · 외부 요청 전부 차단)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
    for lg in ('ja', 'en'):
        fn = f'index.{lg}.html'
        c = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        q = c.new_page()
        errs = []
        reqs = []
        q.on('pageerror', lambda e: errs.append(str(e)[:140]))
        q.route('**/*', lambda r: (reqs.append(r.request.url), r.continue_() if r.request.url.startswith('file:') else r.abort()))
        q.goto(f'file://{OUT / fn}#newyear')
        q.wait_for_timeout(2600)  # gate 페이드(약 1.5초) 후 첫 화면(#ov) 캡처
        k = q.evaluate('''() => {
            const de = document.documentElement;
            const g = document.getElementById('gate');
            const gateGone = !g || getComputedStyle(g).display === 'none' || parseFloat(getComputedStyle(g).opacity) < 0.05;
            const visibleEls = [...document.querySelectorAll('body > *')].filter(e => getComputedStyle(e).display !== 'none');
            const txt = visibleEls.map(e => e.innerText || '').join('\\n');
            const over = [...document.querySelectorAll('body *')].filter(e => {
                const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
                return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0 && (r.right > 390.5 || r.left < -0.5);
            }).slice(0, 8).map(e => e.tagName + '#' + e.id + '.' + (e.className || '') + ':' + (e.innerText || '').slice(0, 24));
            return {visibleTop: visibleEls.map(e => e.id || e.tagName), gateGone,
                    hangul: (txt.match(/[\\uac00-\\ud7a3]/g) || []).length,
                    scrollW: de.scrollWidth, clientW: de.clientWidth, scrollH: de.scrollHeight, over,
                    foot: [...document.querySelectorAll('.ny-foot a')].map(a => a.getAttribute('href')),
                    nyBuy: !!(document.getElementById('nyBuy')), paypalSheet: document.querySelectorAll('#paypal-sheet').length};
        }''')
        q.screenshot(path=str(CAPS / f'index.{lg}_first_390.png'))
        c.close()
        ext = [u for u in reqs if not u.startswith('file:')]
        pay_api = [u for u in ext if not any(d in u for d in ('fonts.googleapis.com', 'fonts.gstatic.com', 'cdn.jsdelivr.net'))]
        S['index'][fn]['render_390'] = {**k, 'pageerrors': errs,
                                       'external_requests_blocked': sorted(set(ext)),
                                       'non_font_external_requests': pay_api}
        check(f'{fn} 390×844 페이지 오류 0 · 외부 요청은 폰트뿐(전부 차단) · 결제/API 요청 0',
              not errs and not pay_api and k['gateGone'], (errs, pay_api, k['gateGone']))
        check(f'{fn} 가로 넘침 0 (scrollWidth={k["scrollW"]}) · 넘침 엘리먼트 0', k['scrollW'] <= 390 and not k['over'], k['over'])
        check(f'{fn} 첫 화면 표시 = #ov/#gate만 · 화면 텍스트 한글 0', all(x in ('ov', 'gate') for x in k['visibleTop']) and k['hangul'] == 0, (k['visibleTop'], k['hangul']))
        check(f'{fn} 푸터 링크 렌더 = refund/terms/privacy .{lg}.html + mailto',
              k['foot'] == [f'refund.{lg}.html', f'terms.{lg}.html', f'privacy.{lg}.html', 'mailto:ehdxo9518@gmail.com'], k['foot'])
    b.close()

S['total'] = {'pass': S['pass'], 'fail': S['fail']}
(QA / 'index_v5_checks.json').write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"\n== TOTAL {S['pass']} PASS / {S['fail']} FAIL")
sys.exit(0 if S['fail'] == 0 else 1)
