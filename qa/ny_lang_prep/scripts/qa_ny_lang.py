# -*- coding: utf-8 -*-
"""ny_lang v1/v2 빌드 사본 검수 — Playwright 390×844 (JA/EN 무료·유료) + 서버 추출 시뮬레이션 + 타임존 실측."""
import ast, functools, http.server, json, os, pathlib, re, socketserver, sys, threading, urllib.parse, urllib.request

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu")
from playwright.sync_api import sync_playwright

HERE = pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27')
OUT = HERE / 'out'; QA = HERE / 'qa'; QA.mkdir(exist_ok=True)
BASE = HERE / 'base' / 'index.live_a03f802e.html'
LIVE = HERE / 'base' / 'live'
ARGS = ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']
REMOTE = 'https://paljagyeol.com'

# live pdfgen.py 에서 NEWYEAR_EXTRACT_JS / NEWYEAR_CHECK_EXPECT 상수를 읽기만 한다(실행 X)
src = (LIVE / 'pdfgen.py').read_text(encoding='utf8')
tree = ast.parse(src)
CONSTS = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', '') in ('NEWYEAR_EXTRACT_JS', 'NEWYEAR_CHECK_EXPECT'):
        CONSTS[node.targets[0].id] = ast.literal_eval(node.value)
NEWYEAR_EXTRACT_JS = CONSTS['NEWYEAR_EXTRACT_JS']; NEWYEAR_CHECK_EXPECT = CONSTS['NEWYEAR_CHECK_EXPECT']

class Handler(http.server.SimpleHTTPRequestHandler):
    def _send(self, code, body=b'', ctype='application/json; charset=utf-8'):
        self.send_response(code); self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store'); self.end_headers()
        if body: self.wfile.write(body)
    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        if p == '/ev': return self._send(204)
        if p == '/api/auth/me': return self._send(200, json.dumps({'loggedIn': False}).encode())
        if p == '/api/reviews': return self._send(200, json.dumps({"ok": True, "total": 0, "page": 1, "pages": 1, "average": 0, "reviews": []}).encode())
        if p == '/api/config': return self._send(200, json.dumps({'ok': True}).encode())
        # 없는 정적 파일(/img/* 등)은 라이브에서 읽기 전용 프록시
        local = pathlib.Path(self.translate_path(p))
        if not local.exists() and p.startswith('/img/'):
            try:
                req = urllib.request.Request(REMOTE + p, headers={'User-Agent': 'Mozilla/5.0 paljagyeol-qa'})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read(); ct = r.headers.get('Content-Type', 'application/octet-stream')
                return self._send(200, data, ct)
            except Exception:
                return self._send(404, b'not found', 'text/plain')
        return super().do_GET()
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n: self.rfile.read(n)
        return self._send(200, json.dumps({'ok': True}).encode())
    def log_message(self, *a): pass

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True

def start_server():
    h = functools.partial(Handler, directory=str(OUT))
    srv = Server(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]

JS_IMG = r"""() => {
  const imgs = [...document.querySelectorAll('#nyRes img, #ovBody img')].filter(i=>i.getClientRects().length);
  const seen = new Map();
  for (const i of imgs) seen.set(i.src, {src:i.src, complete:i.complete, nw:i.naturalWidth, nh:i.naturalHeight, alt:i.getAttribute('alt'), cls:(i.className||''), w:Math.round(i.getBoundingClientRect().width), h:Math.round(i.getBoundingClientRect().height)});
  const bgBroken = [];
  return {count: seen.size, items:[...seen.values()], broken:[...seen.values()].filter(x=>!x.complete||x.nw===0)};
}"""

JS_OVERFLOW = r"""() => {
  const vw = document.documentElement.clientWidth; const out=[];
  const roots=[document.getElementById('ovBody')||document.body];
  for (const root of roots) for (const e of root.querySelectorAll('*')) {
    if (!e.getClientRects().length) continue;
    const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') continue;
    const r=e.getBoundingClientRect();
    if (r.right > vw + 1 || r.left < -1) out.push({why:'offscreen', tag:e.tagName, cls:(e.className||'').toString().slice(0,50), t:(e.innerText||'').replace(/\s+/g,' ').slice(0,40), l:Math.round(r.left), r:Math.round(r.right)});
    if (e.scrollWidth > e.clientWidth + 2 && cs.overflowX!=='auto' && cs.overflowX!=='scroll') out.push({why:'scrollw', tag:e.tagName, cls:(e.className||'').toString().slice(0,50), t:(e.innerText||'').replace(/\s+/g,' ').slice(0,40), sw:e.scrollWidth, cw:e.clientWidth});
  }
  return out.slice(0,80);
}"""

JS_ROUNDUP = r"""() => ({
  docSw: document.documentElement.scrollWidth, docCw: document.documentElement.clientWidth,
  ovBodySw: (document.getElementById('ovBody')||{}).scrollWidth||null, ovBodyCw: (document.getElementById('ovBody')||{}).clientWidth||null,
})"""

JS_VISIBLE_KO = r"""() => {
  const out=[]; const w=document.createTreeWalker(document.getElementById('ov')||document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n=w.nextNode())) { const t=(n.nodeValue||'').trim(); if(!t) continue; const p=n.parentElement; if(!p||['SCRIPT','STYLE','NOSCRIPT'].includes(p.tagName)) continue;
    if (p.closest('[hidden]')) continue; const r=p.getBoundingClientRect(); if (!r.width && !r.height) continue;
    if (/[가-힣]/.test(t)) out.push((p.id||p.className||p.tagName)+' :: '+t.slice(0,80)); }
  return [...new Set(out)].slice(0,80);
}"""

def newyear_flow(pg, birth, time_text, shot_prefix=None):
    # age gate hide
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.wait_for_timeout(300)
    pg.fill('#nyY', str(birth['y'])); pg.fill('#nyM', str(birth['m'])); pg.fill('#nyD', str(birth['d']))
    if time_text:
        pg.fill('#nyTi', time_text)
    pg.click('#nyGo')
    pg.wait_for_timeout(500)
    err = pg.evaluate("(()=>{const e=document.getElementById('nyErr'); return e&&!e.hidden? e.textContent : null})()")
    has_res = pg.evaluate("!!document.querySelector('#nyRes')")
    return err, has_res

def run_lang(browser, base_url, lang, ver='v2', shots=True, birth=None, tz='Asia/Seoul'):
    birth = birth or {'y': 1995, 'm': 9, 'd': 5}
    res = {'lang': lang, 'ver': ver, 'tz': tz, 'birth': birth}
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, timezone_id=tz, locale='ja-JP' if lang == 'ja' else 'en-US')
    pg = ctx.new_page(); errs=[]; failed=[]; cons=[]
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('requestfailed', lambda r: failed.append((r.url[:140], str(r.failure)[:80])))
    pg.on('console', lambda m: cons.append((m.type, m.text[:160])))
    url = f'{base_url}/index.{ver}_{lang}.html#newyear'
    pg.goto(url, wait_until='load', timeout=60000); pg.wait_for_timeout(1800)
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.wait_for_timeout(400)
    res['ovT'] = pg.evaluate("(()=>{const t=document.getElementById('ovT'); return t?t.textContent:null})()")
    res['ov_open'] = pg.evaluate("(()=>{const o=document.getElementById('ov'); return o?(!o.hidden && o.classList.contains('open')):null})()")
    res['city_state'] = pg.evaluate("(()=>{const c=document.getElementById('city'), x=document.getElementById('xp'); const oc=c&&c.options[c.selectedIndex]; return {cityVal:c?c.value:null, cityText:oc?oc.textContent:null, xpVal:x?x.value:null, hasXp:!!x, nyCityInput:!!document.querySelector('#ovBody #city, #ovBody select#xp, #ovBody #xpq')}})()")
    # 1) 무료 (24시간 표기 '14:30')
    err, has_res = newyear_flow(pg, birth, '14:30')
    res['free'] = {'err': err, 'has_res': has_res}
    if has_res:
        res['free']['ovT'] = pg.evaluate("(()=>{const t=document.getElementById('ovT'); return t?t.textContent:null})()")
        res['free']['res_title'] = pg.evaluate("(()=>{const t=document.querySelector('#nyRes .ny-title'); return t?t.innerText.replace(/\\s+/g,' ').trim():null})()")
        res['free']['text_len'] = pg.evaluate("document.querySelector('#nyRes').innerText.length")
        res['free']['text_head'] = pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ').slice(0,260)")
        res['free']['imgs'] = pg.evaluate(JS_IMG)
        res['free']['overflow'] = pg.evaluate(JS_OVERFLOW)
        res['free']['roundup'] = pg.evaluate(JS_ROUNDUP)
        res['free']['ko_left'] = pg.evaluate(JS_VISIBLE_KO)
        res['free']['check'] = pg.evaluate("""()=>{const e=document.getElementById('nyRes'); return {two:e.querySelectorAll('.ny-two>.ny-t').length, why:e.querySelectorAll('.ny-c').length, steps:e.querySelectorAll('.ny-act ol li').length, rows:e.querySelectorAll('.ny-row').length, flow:e.querySelectorAll('.ny-row dl dd').length, buyBtn:e.querySelectorAll('#nyBuy,.ny-buy').length, lock:e.querySelectorAll('.ny-lock').length}}""")
        if shots:
            pg.screenshot(path=str(QA / f'ny_{lang}_390.png'))
            pg.screenshot(path=str(QA / f'ny_{lang}_390_free_full.png'), full_page=False)
    # 2) 유료 (unlock)
    pg.evaluate("window.pjNewYearUnlock && window.pjNewYearUnlock()")
    pg.wait_for_timeout(700)
    res['paid'] = {}
    res['paid']['has_res'] = pg.evaluate("!!document.querySelector('#nyRes')")
    res['paid']['text_len'] = pg.evaluate("document.querySelector('#nyRes') ? document.querySelector('#nyRes').innerText.length : 0")
    res['paid']['imgs'] = pg.evaluate(JS_IMG)
    res['paid']['overflow'] = pg.evaluate(JS_OVERFLOW)
    res['paid']['roundup'] = pg.evaluate(JS_ROUNDUP)
    res['paid']['ko_left'] = pg.evaluate(JS_VISIBLE_KO)
    res['paid']['cover'] = pg.evaluate("""()=>{const c=document.querySelector('#nyRes .nx-cover'); if(!c) return null; const i=c.querySelector('img'); const r=c.getBoundingClientRect(); return {imgSrc:i?i.src:null, nw:i?i.naturalWidth:0, nh:i?i.naturalHeight:0, complete:i?i.complete:null, rect:{w:Math.round(r.width),h:Math.round(r.height)}, caption:(c.innerText||'').replace(/\\s+/g,' ').trim().slice(0,120)}}""")
    res['paid']['end'] = pg.evaluate("""()=>{const c=document.querySelector('#nyRes .nx-cover.nx-end'); if(!c) return null; const i=c.querySelector('img'); return {imgSrc:i?i.src:null, nw:i?i.naturalWidth:0, nh:i?i.naturalHeight:0, complete:i?i.complete:null}}""")
    res['paid']['chart_labels'] = pg.evaluate("""()=>{const out=[]; document.querySelectorAll('#nyRes svg text').forEach(t=>{const s=(t.textContent||'').trim(); if(s&&s.length<=14) out.push(s)}); return [...new Set(out)].slice(0,60)}""")
    res['paid']['check'] = pg.evaluate("""()=>{const e=document.getElementById('nyRes'); return {two:e.querySelectorAll('.ny-two>.ny-t').length, why:e.querySelectorAll('.ny-c').length, steps:e.querySelectorAll('.ny-act ol li').length, rows:e.querySelectorAll('.ny-row').length, flow:e.querySelectorAll('.ny-row dl dd').length, best:e.querySelectorAll('.ny-best').length, buyBtn:e.querySelectorAll('#nyBuy,.ny-buy').length, lock:e.querySelectorAll('.ny-lock').length}}""")
    res['paid']['text_all'] = pg.evaluate("document.querySelector('#nyRes').innerText")
    if shots:
        pg.evaluate("window.scrollTo(0,0); (document.getElementById('ovBody')||window).scrollTo ? (document.getElementById('ovBody')||window).scrollTo(0,0) : null")
        pg.wait_for_timeout(250)
        pg.screenshot(path=str(QA / f'ny_{lang}_390_paid.png'))
        # 표지 요소 단독 캡처
        try:
            pg.locator('#nyRes .nx-cover').first.screenshot(path=str(QA / f'ny_{lang}_390_cover.png'))
        except Exception as e:
            res['cover_shot_err'] = str(e)[:120]
        # 맨 끝(등불) 캡처 및 결과 전체 길이
        try:
            pg.locator('#nyRes .nx-cover.nx-end').first.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            pg.locator('#nyRes .nx-cover.nx-end').first.screenshot(path=str(QA / f'ny_{lang}_390_end.png'))
        except Exception as e:
            res['end_shot_err'] = str(e)[:120]
        # 신년 결과 영역 전체 캡처(긴 이미지)
        try:
            pg.locator('#nyRes').screenshot(path=str(QA / f'ny_{lang}_390_paid_result_full.png'))
        except Exception as e:
            res['full_shot_err'] = str(e)[:120]
    res['pageerrors'] = errs[:5]; res['requestfailed'] = failed[:8]; res['console_errors'] = [c for c in cons if c[0]=='error'][:6]
    ctx.close()
    return res

def server_extract_sim(browser, base_url, ver, lang):
    """라이브 pdfgen._screen_newyear 가 하는 순서 그대로: 페이지 열기 → 버튼 클릭 → NEWYEAR_EXTRACT_JS(생일 '오후 2:30' 한국어 표기 그대로)."""
    out = {'ver': ver, 'lang': lang}
    ctx = browser.new_context(viewport={'width': 1200, 'height': 1600}, timezone_id='Asia/Seoul')
    pg = ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    try:
        pg.goto(f'{base_url}/index.{ver}_{lang}.html', wait_until='domcontentloaded', timeout=60000)
        pg.wait_for_timeout(1200)
        pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
        btn = pg.query_selector('button.gqnew[data-ovl="newyear"]')
        out['gqnew_btn'] = bool(btn)
        if btn: btn.click()
        else: pg.evaluate("window.openOv? openOv('newyear'): null")
        pg.wait_for_timeout(600)
        out['nyY_present'] = bool(pg.query_selector('#nyY'))
        arg = {'y': 1990, 'm': 6, 'd': 15, 'time': '오후 2:30', 'unknownTime': False, 'lunar': False, 'leap': False}
        data = pg.evaluate(NEWYEAR_EXTRACT_JS, arg)
        chk = data.get('check') or {}
        out['check'] = chk
        out['expect'] = NEWYEAR_CHECK_EXPECT
        out['check_pass'] = all(chk.get(k) == v for k, v in NEWYEAR_CHECK_EXPECT.items())
        out['html_len'] = len(data.get('html') or ''); out['css_len'] = len(data.get('css') or '')
        t = data.get('html') or ''
        out['html_has_ko'] = len(re.findall('[가-힣]', t))
        out['html_has_undefined'] = bool(re.search('undefined|NaN|\\[object', re.sub('<[^>]+>','',t)))
        out['html_head'] = re.sub(r'<[^>]+>', ' ', t)[:400]
        out['err_screen'] = pg.evaluate("(()=>{const e=document.getElementById('nyErr'); return e&&!e.hidden?e.textContent:null})()")
    except Exception as e:
        out['exception'] = f'{type(e).__name__}: {str(e)[:200]}'
    out['pageerrors'] = errs[:3]
    ctx.close(); return out

def tz_matrix(browser, base_url, tz_list, lang='ja', ver='v2'):
    """같은 입력(벽시계 14:30)을 브라우저 타임존만 바꿔 계산 → 결과 동일한지 + 뉴욕 도시 지정 시 변화."""
    out = []
    for tz in tz_list:
        r = run_lang(browser, base_url, lang, ver=ver, shots=False, birth={'y': 1990, 'm': 6, 'd': 15}, tz=tz)
        out.append({'tz': tz, 'err': r['free']['err'], 'text_len': r['free']['text_len'], 'text_head': r['free']['text_head'],
                    'check': r['free']['check'], 'paid_text_len': r['paid']['text_len'], 'ovT': r.get('ovT'),
                    'city_state': r.get('city_state')})
    return out

def main():
    srv, port = start_server(); base_url = f'http://127.0.0.1:{port}'
    out = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        # 1) v2 JA/EN 캡처 + 검사
        for lang in ['ja', 'en']:
            r = run_lang(browser, base_url, lang, ver='v2', shots=True, birth={'y': 1995, 'm': 9, 'd': 5})
            out[f'v2_{lang}'] = r
            print('==', lang, 'ovT=', r['ovT'], '| free err=', r['free']['err'], 'len=', r['free']['text_len'], 'paid len=', r['paid']['text_len'])
            print('   free imgs', r['free']['imgs']['count'], 'broken', len(r['free']['imgs']['broken']), '| paid imgs', r['paid']['imgs']['count'], 'broken', len(r['paid']['imgs']['broken']))
            print('   cover', r['paid']['cover'])
            print('   end', r['paid']['end'])
            print('   overflow free', len(r['free']['overflow']), 'paid', len(r['paid']['overflow']), r['paid']['overflow'][:3])
            print('   ko_left free', r['free']['ko_left'][:6])
            print('   ko_left paid', r['paid']['ko_left'][:8])
            print('   check free', r['free']['check'], 'paid', r['paid']['check'])
            print('   chart labels', r['paid']['chart_labels'][:20])
            print('   errs', r['pageerrors'], r['console_errors'], r['requestfailed'][:3])
        # 2) v1 JA/EN (8건 반영 전 비교) — 캡처 없이 핵심 텍스트만
        for lang in ['ja', 'en']:
            r1 = run_lang(browser, base_url, lang, ver='v1', shots=False)
            out[f'v1_{lang}'] = {k: r1[k] for k in ('lang','ver','free','paid','pageerrors','console_errors','requestfailed','ovT')}
        # 3) 서버 추출 시뮬레이션 (v2 JA/EN, v1 비교)
        out['server_extract_sim'] = {}
        for ver in ['v1', 'v2']:
            for lang in ['ja', 'en']:
                out['server_extract_sim'][f'{ver}_{lang}'] = server_extract_sim(browser, base_url, ver, lang)
                s = out['server_extract_sim'][f'{ver}_{lang}']
                print('sim', ver, lang, 'btn', s.get('gqnew_btn'), 'check_pass', s.get('check_pass'), s.get('check'), 'ko_chars', s.get('html_has_ko'), 'err', s.get('exception'), s.get('err_screen'))
        # 4) 타임존 매트릭스 (v2 ja) + 뉴욕 도시 지정 비교
        out['tz_matrix_v2_ja'] = tz_matrix(browser, base_url, ['Asia/Seoul', 'Asia/Tokyo', 'America/New_York', 'Europe/London'], lang='ja', ver='v2')
        for t in out['tz_matrix_v2_ja']:
            print('tz', t['tz'], 'len', t['text_len'], 'paid', t['paid_text_len'], 'err', t['err'], 'head', (t['text_head'] or '')[:80])
        # 5) 뉴욕 도시 지정(withBirth의 xp/city 경로) 시 결과 변화
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, timezone_id='America/New_York', locale='ja-JP')
        pg = ctx.new_page(); pg.goto(f'{base_url}/index.v2_ja.html#newyear', wait_until='load', timeout=60000); pg.wait_for_timeout(1500)
        pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
        pg.wait_for_timeout(300)
        # city/xp 초기값 확인
        st0 = pg.evaluate("""()=>{const c=document.getElementById('city'), x=document.getElementById('xp'); const oc=c.options[c.selectedIndex]; const ox=x.options[x.selectedIndex]; return {cityVal:c.value, cityText:oc?oc.textContent:null, xpVal:x.value, xpText:ox?ox.textContent:null, xpOptCount:x.options.length}}""")
        err, has = newyear_flow(pg, {'y':1990,'m':6,'d':15}, '14:30')
        t_seoul = pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
        # 뉴욕 옵션 찾기 → xp에 지정 (메인 폼의 해외 도시 검색 경로와 같은 값)
        opt = pg.evaluate("""()=>{const x=document.getElementById('xp'); for(const o of x.options){ if(o.textContent.indexOf('ニューヨーク')>=0||o.textContent.indexOf('뉴욕')>=0) return {v:o.value, t:o.textContent}; } return null}""")
        pg.evaluate("""(v)=>{const x=document.getElementById('xp'); x.value=v; x.dispatchEvent(new Event('change',{bubbles:true}));}""", opt['v'] if opt else '')
        pg.evaluate("window.pjNewYearUnlock(); document.getElementById('nyGo').click()"); pg.wait_for_timeout(500)
        t_ny = pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
        out['city_override_test'] = {'initial_state': st0, 'ny_option': opt, 'changed': t_seoul != t_ny,
                                     'seoul_len': len(t_seoul), 'ny_len': len(t_ny),
                                     'same_title': (t_seoul.split('\n')[0] == t_ny.split('\n')[0]) if t_seoul else None,
                                     'ny_head': t_ny[:200], 'seoul_head': t_seoul[:200]}
        print('city override:', json.dumps(out['city_override_test'], ensure_ascii=False)[:700])
        ctx.close()
        # 6) KO 라이브 기준(동일 입력) — 결과 문구 수 비교용
        rko = run_lang(browser, base_url, 'ja', ver='v2', shots=False, birth={'y':1995,'m':9,'d':5})
        browser.close()
    srv.shutdown()
    (QA / 'qa_ny_lang_result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', QA / 'qa_ny_lang_result.json')

if __name__ == '__main__':
    main()
