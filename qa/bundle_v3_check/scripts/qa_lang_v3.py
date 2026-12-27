# -*- coding: utf-8 -*-
"""newyear_lang_v3 / v3.1 JA·EN 빌드 QA (index_bundle_v3.html 697f7486 기반) — 390×844, 로컬 정적 서버, 라이브 호출 0.
 - 오류 0 · 가로 넘침 0 · 깨진 이미지 0 · EN 표지 lantern_end.jpg 로드 · #nyC 도시 칸(값 0..41 + 73..141 = 111곳)
 - 도시 필수(시각 입력 시) · 서울 vs 도쿄/오사카(1990-06-15 23:30) · 서울 vs 뉴욕/LA(1990-02-04 00:30) 결과 차이
 - 서버 신년 화면 추출(live pdfgen.NEWYEAR_EXTRACT_JS)을 그대로 실행 → 도시 미전달 시 실패 여부 / 도시 고르면 통과 여부
 - /api/drafts 로 가는 신년 결제 본문(buildPayload): v3 city=서울 고정 / v3.1 고른 도시 이름 + lang
"""
import ast, functools, http.server, json, os, pathlib, re, socketserver, sys, threading, hashlib

B = pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27')
BUILD = B / 'build'; QA = B / 'qa'; CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)
LIVE = pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27/base/live')
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa

# live pdfgen.py 에서 NEWYEAR_EXTRACT_JS / NEWYEAR_CHECK_EXPECT 만 읽는다(실행 X)
src = (LIVE / 'pdfgen.py').read_text(encoding='utf8')
tree = ast.parse(src)
CONSTS = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') in ('NEWYEAR_EXTRACT_JS', 'NEWYEAR_CHECK_EXPECT'):
        CONSTS[node.targets[0].id] = ast.literal_eval(node.value)
NEWYEAR_EXTRACT_JS = CONSTS['NEWYEAR_EXTRACT_JS']; NEWYEAR_CHECK_EXPECT = CONSTS['NEWYEAR_CHECK_EXPECT']

# 빌드 산출을 build/ 에 index.<name>.html 로 복사하고, 사이트 정적 파일은 pages-repo 심볼릭 링크
for f in ['v3_ja', 'v3_en', 'v31_ja', 'v31_en']:
    (BUILD / f'index.{f}.html').write_bytes((BUILD / f'{f}.html').read_bytes())
for f in ['assets', 'done.html', 'fonts', 'i18n', 'img', 'mongsil_library.css', 'mongsil_library.js', 'privacy.html', 'refund.html', 'reviews_section.css', 'reviews_section.js', 'robots.txt', 'sitemap.xml', 'terms.html', 'qa-img']:
    p = BUILD / f
    if not p.exists():
        p.symlink_to(pathlib.Path('/workspace/work/paljagyeol/pages-repo') / f)


class Handler(http.server.SimpleHTTPRequestHandler):
    def _send(self, code, body=b'', ctype='application/json; charset=utf-8'):
        self.send_response(code); self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers()
        if body: self.wfile.write(body)
    def do_GET(self):
        import urllib.parse
        p = urllib.parse.urlparse(self.path).path
        if p == '/ev': return self._send(204)
        if p == '/api/auth/me': return self._send(200, json.dumps({'loggedIn': False}).encode())
        if p == '/api/reviews': return self._send(200, json.dumps({"ok": True, "total": 0, "page": 1, "pages": 1, "average": 0, "reviews": []}).encode())
        if p == '/api/config': return self._send(200, json.dumps({'ok': True}).encode())
        return super().do_GET()
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n: self.rfile.read(n)
        return self._send(200, json.dumps({'ok': True}).encode())
    def log_message(self, *a): pass

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True

srv = Server(('127.0.0.1', 0), functools.partial(Handler, directory=str(BUILD)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE_URL = f'http://127.0.0.1:{srv.server_address[1]}'

JS_IMG = r"""() => {
  const imgs = [...document.querySelectorAll('#nyRes img, #ovBody img')].filter(i=>i.getClientRects().length);
  const seen = new Map();
  for (const i of imgs) seen.set(i.src, {src:i.src.slice(-70), complete:i.complete, nw:i.naturalWidth, nh:i.naturalHeight, cls:(i.className||''), w:Math.round(i.getBoundingClientRect().width), h:Math.round(i.getBoundingClientRect().height)});
  return {count: seen.size, items:[...seen.values()], broken:[...seen.values()].filter(x=>!x.complete||x.nw===0)};
}"""
JS_OVERFLOW = r"""() => {
  const vw = document.documentElement.clientWidth; const out=[];
  for (const e of document.querySelectorAll('#ovBody *, #nyRes *')) {
    if (!e.getClientRects().length) continue;
    const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') continue;
    if (e.closest('svg') && e.tagName!=='svg') continue;
    const r=e.getBoundingClientRect();
    if (r.right > vw + 1 || r.left < -1) out.push({why:'offscreen', tag:e.tagName, cls:(e.className||'').toString().slice(0,50), t:(e.innerText||'').replace(/\s+/g,' ').slice(0,40), l:Math.round(r.left), r:Math.round(r.right)});
    if (e.scrollWidth > e.clientWidth + 2 && cs.overflowX!=='auto' && cs.overflowX!=='scroll') out.push({why:'scrollw', tag:e.tagName, cls:(e.className||'').toString().slice(0,50), t:(e.innerText||'').replace(/\s+/g,' ').slice(0,40), sw:e.scrollWidth, cw:e.clientWidth});
  }
  return out.slice(0,40);
}"""
JS_ROUND = r"""() => ({docSw: document.documentElement.scrollWidth, docCw: document.documentElement.clientWidth})"""
JS_KO = r"""() => { const out=[]; const w=document.createTreeWalker(document.getElementById('nyRes')||document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n=w.nextNode())) { const t=(n.nodeValue||'').trim(); if(!t) continue; const p=n.parentElement; if(!p||['SCRIPT','STYLE','NOSCRIPT'].includes(p.tagName)) continue;
    if (p.closest('[hidden]')) continue; const r=p.getBoundingClientRect(); if (!r.width && !r.height) continue;
    if (/[가-힣]/.test(t)) out.push(t.slice(0,80)); }
  return [...new Set(out)].slice(0,40); }"""
JS_CHECK = r"""() => { const e=document.getElementById('nyRes'); if(!e) return null; return {two:e.querySelectorAll('.ny-two>.ny-t').length, why:e.querySelectorAll('.ny-c').length, steps:e.querySelectorAll('.ny-act ol li').length, rows:e.querySelectorAll('.ny-row').length, flow:e.querySelectorAll('.ny-row dl dd').length, buyBtn:e.querySelectorAll('#nyBuy,.ny-buy').length, lock:e.querySelectorAll('.ny-lock').length}; }"""


def make_ctx(browser, lang):
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, timezone_id='Asia/Seoul', locale='ja-JP' if lang == 'ja' else 'en-US',
                              is_mobile=True, has_touch=True, user_agent='Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    pg = ctx.new_page(); errs = {'pageerror': [], 'console': []}
    pg.on('pageerror', lambda e: errs['pageerror'].append(str(e)[:300]))
    pg.on('console', lambda m: errs['console'].append(m.text[:200]) if m.type == 'error' else None)
    req = {'draft': [], 'aborted': []}
    REPO = pathlib.Path('/workspace/work/paljagyeol/pages-repo')
    CT = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json; charset=utf-8', '.js': 'application/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ico': 'image/x-icon'}
    def route(r):
        u = r.request.url
        if u.startswith(BASE_URL + '/'):
            return r.continue_()
        if u.startswith('https://paljagyeol.com/'):
            # 사이트 자체 절대 주소(img 등)는 pages-repo 로컬 사본에서 읽는다(네트워크 0)
            rel = u.split('paljagyeol.com/', 1)[1].split('#')[0].split('?')[0]
            fp = REPO / rel
            if fp.is_file():
                return r.fulfill(status=200, content_type=CT.get(fp.suffix.lower(), 'application/octet-stream'), body=fp.read_bytes())
            req['aborted'].append('MISSING_LOCAL:' + u[:120])
            return r.fulfill(status=404, body=b'')
        if '/api/drafts' in u:
            try: req['draft'].append(json.loads(r.request.post_data or '{}'))
            except Exception: req['draft'].append({'raw': (r.request.post_data or '')[:500]})
            return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'code': 'ABCD2345'}))
        req['aborted'].append(u[:120])
        return r.abort()
    pg.route('**/*', route)
    return ctx, pg, errs, req


def open_ny(pg, name, lang):
    try:
        pg.goto('about:blank'); pg.wait_for_timeout(150)
    except Exception:
        pass
    pg.goto(f'{BASE_URL}/index.{name}.html#newyear', wait_until='load', timeout=60000)
    pg.wait_for_timeout(1600)
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.wait_for_timeout(300)
    if not pg.evaluate("()=>!!document.querySelector('#nyY')"):
        btn = pg.query_selector('button.gqnew[data-ovl="newyear"]')
        if btn: btn.click(); pg.wait_for_timeout(600)


def run(pg, lang, birth, time_text, city_val=None, shot=None, unknown=False):
    """신년 입력 → nyGo. city_val None 이면 도시 안 고름."""
    pg.evaluate("""()=>{const r=document.getElementById('nyRes'); if(r) r.remove(); const e=document.getElementById('nyErr'); if(e){e.hidden=true;e.textContent='';}}""")
    pg.fill('#nyY', str(birth['y'])); pg.fill('#nyM', str(birth['m'])); pg.fill('#nyD', str(birth['d']))
    if unknown:
        if not pg.is_checked('#nyU'): pg.locator('#nyU').click()
        pg.wait_for_timeout(150)
    else:
        if pg.is_checked('#nyU'): pg.locator('#nyU').click()
        pg.fill('#nyTi', time_text)
    if city_val is not None:
        pg.select_option('#nyC', str(city_val))
    else:
        pg.evaluate("()=>{const c=document.getElementById('nyC'); if(c) c.value='';}")
    pg.wait_for_timeout(200)
    pg.locator('#nyGo').click(); pg.wait_for_timeout(600)
    err = pg.evaluate("(()=>{const e=document.getElementById('nyErr'); return e&&!e.hidden? e.textContent : null})()")
    has = pg.evaluate("!!document.querySelector('#nyRes')")
    md5 = pg.evaluate("(()=>{const r=document.getElementById('nyRes'); return r? r.innerText : ''})()")
    head = (md5 or '').replace('\n', ' ')[:160]
    out = {'err': err, 'has_res': has, 'text_md5': hashlib.md5(md5.encode()).hexdigest()[:10] if has else None, 'text_len': len(md5 or ''), 'head': head}
    if shot and has:
        pg.screenshot(path=str(CAP / shot))
    return out


res = {'meta': {}, 'langs': {}, 'server_extract_sim': {}, 'payload': {}}
for f in ['v3_ja', 'v3_en', 'v31_ja', 'v31_en']:
    p = BUILD / f'{f}.html'
    res['meta'][f] = {'md5': hashlib.md5(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size}

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
    for name, lang in [('v3_ja', 'ja'), ('v3_en', 'en'), ('v31_ja', 'ja'), ('v31_en', 'en')]:
        ctx, pg, errs, req = make_ctx(browser, lang)
        open_ny(pg, name, lang)
        d = {'lang': lang}
        d['ov_open'] = pg.evaluate("(()=>{const o=document.getElementById('ov'); return o?(!o.hidden && o.classList.contains('open')):null})()")
        d['nyC'] = pg.evaluate("""()=>{const c=document.getElementById('nyC'); if(!c) return null; const opts=[...c.options].map(o=>({v:o.value,n:o.textContent.trim(),dc:o.getAttribute('data-c')})); return {count:c.options.length, cities:opts.filter(o=>o.v!=='').length, vals:opts.filter(o=>o.v!=='').map(o=>+o.v), label:(document.querySelector('label[for="nyC"]')||{}).textContent||null, sample:opts.slice(0,3).concat(opts.filter(o=>['8','32','37','86','102','141'].includes(o.v))).slice(0,12)};}""")
        # 1) 도시 필수: 시각 입력 + 도시 안 고름
        d['require_city'] = run(pg, lang, {'y': 1990, 'm': 6, 'd': 15}, '14:30', None)
        # 2) 도시 고름(도쿄 8) + 14:30 → 무료 결과
        d['free'] = run(pg, lang, {'y': 1995, 'm': 9, 'd': 5}, '14:30', 8)
        if d['free']['has_res']:
            pg.wait_for_timeout(300)
            d['free']['imgs'] = pg.evaluate(JS_IMG)
            d['free']['overflow'] = pg.evaluate(JS_OVERFLOW)
            d['free']['round'] = pg.evaluate(JS_ROUND)
            d['free']['ko'] = pg.evaluate(JS_KO)
            d['free']['check'] = pg.evaluate(JS_CHECK)
            pg.evaluate("()=>window.scrollTo(0,0)")
            pg.screenshot(path=str(CAP / f'ny_{name}_free_390.png'))
            # 3) 유료(결제 화면) unlock
            pg.evaluate("()=>window.pjNewYearUnlock()"); pg.wait_for_timeout(700)
            d['paid'] = {'imgs': pg.evaluate(JS_IMG), 'overflow': pg.evaluate(JS_OVERFLOW), 'round': pg.evaluate(JS_ROUND), 'ko': pg.evaluate(JS_KO), 'check': pg.evaluate(JS_CHECK),
                         'cover': pg.evaluate("""()=>{const c=document.querySelector('#nyRes .nx-cover'); if(!c) return null; const i=c.querySelector('img'); return {src:i?i.src.slice(-40):null, nw:i?i.naturalWidth:0, nh:i?i.naturalHeight:0, complete:i?i.complete:null, caption:(c.innerText||'').replace(/\\s+/g,' ').trim().slice(0,80)}}"""),
                         'end': pg.evaluate("""()=>{const c=document.querySelector('#nyRes .nx-cover.nx-end'); if(!c) return null; const i=c.querySelector('img'); return {src:i?i.src.slice(-40):null, nw:i?i.naturalWidth:0, nh:i?i.naturalHeight:0, complete:i?i.complete:null}}""")}
            pg.evaluate("()=>{const o=document.getElementById('ov'); if(o) o.scrollTop=0; window.scrollTo(0,0);}"); pg.wait_for_timeout(200)
            pg.screenshot(path=str(CAP / f'ny_{name}_paid_390.png'))
            try: pg.locator('#nyRes .nx-cover').first.screenshot(path=str(CAP / f'ny_{name}_cover_390.png'))
            except Exception as e: d['paid']['cover_shot_err'] = str(e)[:100]
        # 4) 경계 날짜 대조 — 도시별
        a = {'1990-06-15 23:30': {}, '1990-02-04 00:30': {}}
        for cv, nm in [(0, '서울'), (8, '도쿄'), (86, '오사카')]:
            r = run(pg, lang, {'y': 1990, 'm': 6, 'd': 15}, '23:30', cv)
            a['1990-06-15 23:30'][f'{nm}({cv})'] = r
        for cv, nm in [(0, '서울'), (32, '뉴욕'), (37, 'LA')]:
            r = run(pg, lang, {'y': 1990, 'm': 2, 'd': 4}, '00:30', cv)
            a['1990-02-04 00:30'][f'{nm}({cv})'] = r
        # 도쿄 vs 오사카를 가르는 시각이 있는지도 한 번 더 본다(23:00 경계 근처)
        a['1990-06-15 23:15'] = {}
        for cv, nm in [(8, '도쿄'), (86, '오사카')]:
            a['1990-06-15 23:15'][f'{nm}({cv})'] = run(pg, lang, {'y': 1990, 'm': 6, 'd': 15}, '23:15', cv)
        d['boundary'] = a
        # 5) 결제 본문 (새로 연 잠금(무료) 상태에서 #nyBuy 클릭 → 가짜 /api/drafts)
        try:
            open_ny(pg, name, lang)
            rr = run(pg, lang, {'y': 1995, 'm': 9, 'd': 5}, '02:30', 86)
            buy = pg.query_selector('#nyBuy')
            if buy:
                buy.scroll_into_view_if_needed(); pg.wait_for_timeout(200); buy.click(); pg.wait_for_timeout(1200)
                sheet = pg.evaluate("()=>({ok:!document.getElementById('pjdOk').hidden, bad:!document.getElementById('pjdBad').hidden, code:(document.getElementById('pjdCode')||{}).innerText||'', err:(document.getElementById('pjdErr')||{}).innerText||''})")
                d['payload'] = {'flow_0230_osaka': rr, 'sheet': sheet, 'draft_req': req['draft'][-1] if req['draft'] else None}
                # 시각 모름 + 도시 없음 → 결제 본문(기본 도시)
                pg.evaluate("()=>{const M=document.getElementById('pjDraft'); if(M) M.hidden=true;}")
                pg.evaluate("()=>{const M=document.getElementById('pjDraft'); if(M) M.hidden=true;}")
                rr2 = run(pg, lang, {'y': 1995, 'm': 9, 'd': 5}, '', None, unknown=True)
                buy = pg.query_selector('#nyBuy')
                if buy:
                    buy.scroll_into_view_if_needed(); pg.wait_for_timeout(200); buy.click(); pg.wait_for_timeout(1200)
                    d['payload']['flow_unknown_nocity'] = rr2
                    d['payload']['draft_req2'] = req['draft'][-1] if req['draft'] else None
        except Exception as e:
            d['payload_err'] = f'{type(e).__name__}: {str(e)[:200]}'
        d['errors'] = errs
        d['aborted'] = req['aborted'][:6]
        res['langs'][name] = d
        print('==', name, '| nyC', (d['nyC'] or {}).get('count'), 'cities', (d['nyC'] or {}).get('cities'), 'vals', ((d['nyC'] or {}).get('vals') or [])[:6], '...', ((d['nyC'] or {}).get('vals') or [])[-3:], flush=True)
        print('   require_city:', d['require_city']['err'], 'has', d['require_city']['has_res'], flush=True)
        if d['free']['has_res']:
            print('   free imgs', d['free']['imgs']['count'], 'broken', len(d['free']['imgs']['broken']), 'overflow', len(d['free']['overflow']), 'round', d['free']['round'], 'ko', len(d['free']['ko']), 'check', d['free']['check'], flush=True)
            p = d['paid']; print('   paid imgs', p['imgs']['count'], 'broken', len(p['imgs']['broken']), 'overflow', len(p['overflow']), 'round', p['round'], 'ko', len(p['ko']), 'cover', p['cover'], 'end', p['end'], flush=True)
        else:
            print('   FREE FAIL:', d['free'], flush=True)
        for k, v in d['boundary'].items():
            print('   boundary', k, {kk: (vv['text_md5'], vv['err'], vv['has_res']) for kk, vv in v.items()}, flush=True)
        print('   payload:', json.dumps(d.get('payload'), ensure_ascii=False)[:900], flush=True)
        print('   errors', errs['pageerror'][:3], [e for e in errs['console'] if 'Failed to load resource' not in e][:3], flush=True)
        ctx.close()

    # 서버 추출 시뮬레이션 — live pdfgen.NEWYEAR_EXTRACT_JS 그대로
    print('\n=== server NEWYEAR_EXTRACT_JS sim', flush=True)
    for name, lang in [('v3_ja', 'ja'), ('v3_en', 'en'), ('v31_ja', 'ja'), ('v31_en', 'en')]:
        ctx = browser.new_context(viewport={'width': 1200, 'height': 1600}, timezone_id='Asia/Seoul')
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE_URL + '/') else r.abort())
        o = {'lang': lang, 'name': name}
        try:
            pg.goto(f'{BASE_URL}/index.{name}.html', wait_until='domcontentloaded', timeout=60000); pg.wait_for_timeout(1200)
            pg.evaluate("()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}")
            btn = pg.query_selector('button.gqnew[data-ovl="newyear"]'); o['gqnew_btn'] = bool(btn)
            if btn: btn.click(); pg.wait_for_timeout(600)
            arg = {'y': 1990, 'm': 6, 'd': 15, 'time': '오후 2:30', 'unknownTime': False, 'lunar': False, 'leap': False}
            try:
                data = pg.evaluate(NEWYEAR_EXTRACT_JS, arg); chk = data.get('check') or {}
                o['check'] = chk; o['check_pass'] = all(chk.get(k) == v for k, v in NEWYEAR_CHECK_EXPECT.items())
                o['html_len'] = len(data.get('html') or ''); o['css_len'] = len(data.get('css') or '')
            except Exception as e:
                o['extract_exception'] = f'{type(e).__name__}: {str(e)[:200]}'
            o['nyErr'] = pg.evaluate("(()=>{const e=document.getElementById('nyErr'); return e&&!e.hidden?e.textContent:null})()")
            # 도시를 골라 주면 통과하는지(#nyC 를 서버가 채운다면)
            pg.evaluate("()=>{const e=document.getElementById('nyErr'); if(e){e.hidden=true;e.textContent='';}}")
            pg.select_option('#nyC', '8'); pg.wait_for_timeout(150)
            try:
                data2 = pg.evaluate(NEWYEAR_EXTRACT_JS, arg); chk2 = data2.get('check') or {}
                o['with_city8_check'] = chk2; o['with_city8_pass'] = all(chk2.get(k) == v for k, v in NEWYEAR_CHECK_EXPECT.items())
                o['with_city8_html_len'] = len(data2.get('html') or ''); o['with_city8_html_ko'] = len(re.findall('[가-힣]', re.sub('<[^>]+>', '', data2.get('html') or '')))
            except Exception as e:
                o['with_city8_exception'] = f'{type(e).__name__}: {str(e)[:200]}'
            o['nyErr2'] = pg.evaluate("(()=>{const e=document.getElementById('nyErr'); return e&&!e.hidden?e.textContent:null})()")
            # 다른 도시(오사카 86) 골랐을 때 결과가 달라지는지도
            pg.evaluate("()=>{const r=document.getElementById('nyRes'); if(r) r.remove();}")
            pg.select_option('#nyC', '86'); pg.wait_for_timeout(150)
            try:
                data3 = pg.evaluate(NEWYEAR_EXTRACT_JS, arg); chk3 = data3.get('check') or {}
                o['with_city86_pass'] = all(chk3.get(k) == v for k, v in NEWYEAR_CHECK_EXPECT.items())
                o['city8_vs_city86_same_html'] = (data2.get('html') == data3.get('html'))
            except Exception as e:
                o['with_city86_exception'] = f'{type(e).__name__}: {str(e)[:200]}'
        except Exception as e:
            o['exception'] = f'{type(e).__name__}: {str(e)[:200]}'
        o['pageerrors'] = errs[:3]
        res['server_extract_sim'][name] = o
        print(' sim', name, '| gqnew', o.get('gqnew_btn'), '| extract:', 'OK' if 'check' in o else o.get('extract_exception'), '| nyErr:', o.get('nyErr'), '| with city8:', o.get('with_city8_pass'), o.get('with_city8_html_len'), o.get('with_city8_html_ko'), '| city8==city86 same html', o.get('city8_vs_city86_same_html'), flush=True)
        ctx.close()
    browser.close()

srv.shutdown()
(QA / 'qa_lang_v3.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('\nSAVED qa/qa_lang_v3.json')
