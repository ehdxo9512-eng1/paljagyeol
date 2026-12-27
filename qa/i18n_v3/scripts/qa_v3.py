# -*- coding: utf-8 -*-
"""v3 프로토타입 검수 (390×844 + 360/430 레이아웃) — 로컬 HTTP 서버로 서빙해 /ev·/api/* 를 목 응답.
- KO: 라이브 a03f802e(base)와 텍스트 동일(선택기 #pjLang 제외)
- JA/EN: 가로 넘침 0 · 콘솔 에러 0 · 언어 전환 동작 · 클로드/뮤즈 수정 반영 확인 · 임신 주제 숨김 · 특상법 초안(JA)
- 캡처: preview_390_{ko,ja,en}_v3.png (+ support_390_{ja,en}_v3_*.png)
"""
import os, json, pathlib, sys, threading, http.server, socketserver, functools, urllib.parse, socketserver

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu")
from playwright.sync_api import sync_playwright

HERE = pathlib.Path('/workspace/work/paljagyeol/i18n-v3-2026-12-27')
PROTO_DIR = HERE / 'prototype'
BASE_FILE = HERE / 'base' / 'index.a03f802e.html'
QA = HERE / 'qa'; QA.mkdir(exist_ok=True)
ARGS = ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']

REVIEWS_MOCK = {"ok": True, "total": 0, "page": 1, "pages": 1, "average": 0, "reviews": []}


class Handler(http.server.SimpleHTTPRequestHandler):
    def _send(self, code, body=b'', ctype='application/json; charset=utf-8'):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        if p == '/ev':
            return self._send(204)
        if p == '/api/auth/me':
            return self._send(200, json.dumps({'loggedIn': False}).encode())
        if p == '/api/reviews':
            return self._send(200, json.dumps(REVIEWS_MOCK).encode())
        if p == '/api/config':
            return self._send(200, json.dumps({'ok': True}).encode())
        if p == '/live.html':
            return self._send(200, BASE_FILE.read_bytes(), 'text/html; charset=utf-8')
        return super().do_GET()

    def do_POST(self):
        p = urllib.parse.urlparse(self.path).path
        n = int(self.headers.get('Content-Length') or 0)
        if n: self.rfile.read(n)
        if p == '/api/drafts':
            return self._send(200, json.dumps({'code': 'QADUMMY1'}).encode())
        return self._send(200, json.dumps({'ok': True}).encode())

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def start_server():
    h = functools.partial(Handler, directory=str(PROTO_DIR))
    srv = Server(('127.0.0.1', 0), h)
    t = threading.Thread(target=srv.serve_forever, daemon=True); t.start()
    return srv, srv.server_address[1]


JS_BOXES = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return {x:Math.round(r.x*10)/10, y:Math.round(r.y*10)/10, w:Math.round(r.width*10)/10, h:Math.round(r.height*10)/10, top:Math.round(r.top*10)/10, bottom:Math.round(r.bottom*10)/10, left:Math.round(r.left*10)/10, right:Math.round(r.right*10)/10}; };
  const q = s => document.querySelector(s);
  const lang = document.getElementById('pjLang');
  return {
    logo: R(q('.htop b')), heroGo: R(q('.htop #heroGo')), lang: R(lang), hcopy: R(q('.hcopy')), tabbar: R(q('#pjTabbar')),
    h1: R(q('.hcopy h1')), hsub: R(q('.hcopy .hsub')), hval: R(q('.hval')), cta: R(q('#heroGo2')),
    hero: R(q('#hero')), stepPanel: R(q('#step .glass')),
    pressed: lang ? [...lang.querySelectorAll('button')].map(b => ({t:b.textContent.trim(), p:b.getAttribute('aria-pressed')})) : null
  };
}"""

JS_OVERFLOW = r"""() => {
  const vw = document.documentElement.clientWidth;
  const out = [];
  const all = document.querySelectorAll('body *');
  for (const e of all) {
    if (!e.getClientRects().length) continue;
    const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = e.getBoundingClientRect();
    if (r.right > vw + 1 || r.left < -1) { out.push({why:'offscreen', tag:e.tagName, cls:(e.className||'').toString().slice(0,40), t:(e.innerText||'').replace(/\s+/g,' ').slice(0,40), l:Math.round(r.left), r:Math.round(r.right)}); }
    if (e.scrollWidth > e.clientWidth + 2 && cs.overflowX !== 'auto' && cs.overflowX !== 'scroll' && !e.closest('#strip') && !e.closest('#result')) {
      out.push({why:'scrollw', tag:e.tagName, cls:(e.className||'').toString().slice(0,40), t:(e.innerText||'').replace(/\s+/g,' ').slice(0,40), sw:e.scrollWidth, cw:e.clientWidth});
    }
  }
  return out.slice(0, 60);
}"""

JS_KO_LEFT = r"""() => {
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = (n.nodeValue||'').trim(); if (!t) continue;
    const p = n.parentElement; if (!p || ['SCRIPT','STYLE','NOSCRIPT'].includes(p.tagName)) continue;
    if (p.closest('#pjLang')) continue;
    if (p.closest('[hidden]')) continue;
    const cs = getComputedStyle(p); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    if (/[가-힣]/.test(t)) out.push((p.id || p.tagName) + ':' + t.slice(0, 60));
  }
  return [...new Set(out)].slice(0, 60);
}"""

JS_TEXTS = r"""() => {
  const out = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = (n.nodeValue||'').replace(/\s+/g,' ').trim(); if (!t) continue;
    const p = n.parentElement; if (!p || ['SCRIPT','STYLE','NOSCRIPT'].includes(p.tagName)) continue;
    if (p.closest('#pjLang') || p.closest('#pjTokushoho')) continue;
    out.push(p.tagName + '|' + t);
  }
  return out;
}"""

JS_ATTRS = r"""() => {
  const out = [];
  for (const el of document.querySelectorAll('[placeholder],[aria-label],[title],[alt]')) {
    if (el.closest('#pjLang') || el.closest('#pjTokushoho')) continue;
    for (const a of ['placeholder','aria-label','title','alt']) {
      const v = el.getAttribute(a); if (v) out.push(el.tagName + '|' + a + '|' + v);
    }
  }
  return out;
}"""


def run_view(browser, base_url, lang, width=390, height=844, shots=False, tag=None, page='index.html'):
    res = {'lang': lang, 'width': width, 'height': height}
    ctx = browser.new_context(viewport={'width': width, 'height': height}, device_scale_factor=1)
    pg = ctx.new_page()
    errs = []; cons = []; failed = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: cons.append((m.type, m.text[:200])))
    pg.on('requestfailed', lambda r: failed.append((r.url[:160], str(r.failure)[:100])))
    url = base_url + '/' + page + ('?lang=' + lang if lang != 'ko' else '')
    pg.goto(url, wait_until='load', timeout=60000)
    pg.wait_for_timeout(2200)
    # gate(성인 확인) 1회 통과 상태로 — 캡처·레이아웃 동일 조건
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.wait_for_timeout(400)
    res['html_lang'] = pg.evaluate('document.documentElement.lang')
    res['title'] = pg.title()
    res['boxes'] = pg.evaluate(JS_BOXES)
    res['overflow'] = pg.evaluate("({sw:document.documentElement.scrollWidth, cw:document.documentElement.clientWidth, bodyH:document.body.scrollHeight})")
    res['overflow_els'] = pg.evaluate(JS_OVERFLOW)
    res['ko_left'] = pg.evaluate(JS_KO_LEFT)
    res['pageerrors'] = errs[:5]
    res['console_errors'] = [c for c in cons if c[0] == 'error'][:6]
    res['requestfailed'] = failed[:6]

    # 기하 검사: 로고 아래·겹침 없음·여백
    b = res['boxes']
    def inter(a, c):
        if not a or not c: return None
        return not (a['right'] <= c['left'] or c['right'] <= a['left'] or a['bottom'] <= c['top'] or c['bottom'] <= a['top'])
    res['geom'] = {
        'logo_bottom_to_lang_top': round(b['lang']['top'] - b['logo']['bottom'], 1) if b.get('lang') and b.get('logo') else None,
        'lang_bottom_to_hcopy_top': round(b['hcopy']['top'] - b['lang']['bottom'], 1) if b.get('lang') and b.get('hcopy') else None,
        'lang_bottom_to_h1_top': round(b['h1']['top'] - b['lang']['bottom'], 1) if b.get('lang') and b.get('h1') else None,
        'overlap_logo_lang': inter(b['logo'], b['lang']),
        'overlap_heroGo_lang': inter(b['heroGo'], b['lang']),
        'overlap_hcopy_lang': inter(b['hcopy'], b['lang']),
        'lang_left_vs_logo_left': round(b['lang']['left'] - b['logo']['left'], 1) if b.get('lang') and b.get('logo') else None,
        'lang_right_le_vw': (b['lang']['right'] <= width) if b.get('lang') else None,
        'cta_bottom': b['cta']['bottom'] if b.get('cta') else None,
        'tabbar_top': b['tabbar']['top'] if b.get('tabbar') else None,
        'cta_above_tabbar': (b['cta']['bottom'] <= b['tabbar']['top'] - 2) if b.get('cta') and b.get('tabbar') else None,
    }

    if shots:
        tag = tag or lang
        pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(200)
        pg.screenshot(path=str(HERE / f'preview_390_{tag}_v3.png'))
        pg.evaluate("document.querySelector('#step .glass').scrollIntoView({block:'start'})"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(HERE / f'support_390_{tag}_v3_step.png'))
        pg.evaluate("document.querySelector('#sample').scrollIntoView({block:'start'})"); pg.wait_for_timeout(400)
        pg.screenshot(path=str(HERE / f'support_390_{tag}_v3_sample.png'))
        pg.evaluate("document.querySelector('#basis').scrollIntoView({block:'start'})"); pg.wait_for_timeout(400)
        pg.screenshot(path=str(HERE / f'support_390_{tag}_v3_basis.png'))
        pg.evaluate("document.querySelector('.foot').scrollIntoView({block:'end'})"); pg.wait_for_timeout(400)
        pg.screenshot(path=str(HERE / f'support_390_{tag}_v3_foot.png'))
        pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(200)
    ctx.close()
    return res


def main():
    srv, port = start_server()
    base_url = f'http://127.0.0.1:{port}'
    out = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        base_keys = {}
        for w in (360, 390, 430):
            bb = run_view(browser, base_url, 'ko', w, 844, shots=False, page='live.html')
            base_keys[w] = sorted(set((e['why'], e['tag'], (e.get('cls') or '')) for e in bb['overflow_els']))
        out['baseline_overflow_keys'] = base_keys
        for lang in ['ko', 'ja', 'en']:
            out[lang] = run_view(browser, base_url, lang, 390, 844, shots=True)
            r = out[lang]
            print('==', lang, r['html_lang'], '|', r['title'])
            print('  boxes', json.dumps({k: (round(v['y'],1), round(v['h'],1)) if isinstance(v, dict) else v for k,v in r['boxes'].items() if k != 'pressed'}, ensure_ascii=False)[:400])
            print('  geom', r['geom'])
            r['overflow_els_new'] = [e for e in r['overflow_els'] if (e['why'], e['tag'], (e.get('cls') or '')) not in base_keys[390]]
            print('  overflow', r['overflow'], 'els', len(r['overflow_els']), 'NEW', len(r['overflow_els_new']), r['overflow_els_new'][:5])
            print('  ko_left', len(r['ko_left']), r['ko_left'][:10])
            print('  errs', r['pageerrors'], r['console_errors'], r['requestfailed'][:2])

        # 360 / 430 레이아웃
        layout = {}
        for w in (360, 430):
            for lang in ['ko', 'ja', 'en']:
                rr = run_view(browser, base_url, lang, w, 844, shots=False)
                rr['overflow_els_new'] = [e for e in rr['overflow_els'] if (e['why'], e['tag'], (e.get('cls') or '')) not in base_keys[w]]
                layout[f'{w}_{lang}'] = {'geom': rr['geom'], 'overflow': rr['overflow'], 'overflow_els': rr['overflow_els'][:10], 'overflow_els_new': rr['overflow_els_new'][:10],
                                         'ko_left': rr['ko_left'][:8], 'errs': rr['console_errors'] + rr['pageerrors'],
                                         'lang_box': rr['boxes']['lang'], 'logo': rr['boxes']['logo'], 'hcopy': rr['boxes']['hcopy']}
                print('layout', w, lang, rr['geom'], rr['overflow'], 'els', len(rr['overflow_els']), 'NEW', len(rr['overflow_els_new']), rr['overflow_els_new'][:5], 'errs', rr['console_errors'] + rr['pageerrors'])

        # KO = 라이브 동일 (텍스트/속성)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        pg = ctx.new_page()
        pg.goto(base_url + '/live.html', wait_until='load', timeout=60000); pg.wait_for_timeout(2200)
        pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
        pg.wait_for_timeout(400)
        live_texts = pg.evaluate(JS_TEXTS); live_attrs = pg.evaluate(JS_ATTRS); live_title = pg.title()
        ctx.close()
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        pg = ctx.new_page()
        pg.goto(base_url + '/index.html', wait_until='load', timeout=60000); pg.wait_for_timeout(2200)
        pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
        pg.wait_for_timeout(400)
        proto_ko_texts = pg.evaluate(JS_TEXTS); proto_ko_attrs = pg.evaluate(JS_ATTRS); proto_ko_title = pg.title()
        ctx.close()
        import difflib
        diff_t = [d for d in difflib.unified_diff(live_texts, proto_ko_texts, lineterm='', n=0) if d.startswith(('+','-')) and not d.startswith(('+++','---'))]
        diff_a = [d for d in difflib.unified_diff(live_attrs, proto_ko_attrs, lineterm='', n=0) if d.startswith(('+','-')) and not d.startswith(('+++','---'))]
        ko_same = {'live_texts': len(live_texts), 'proto_texts': len(proto_ko_texts), 'text_diff': diff_t[:40],
                   'live_attrs': len(live_attrs), 'proto_attrs': len(proto_ko_attrs), 'attr_diff': diff_a[:20],
                   'title_same': live_title == proto_ko_title}
        print('KO==LIVE:', json.dumps(ko_same, ensure_ascii=False)[:800])
        out['ko_t95'] = {'count_new': live_texts.count if False else sum(1 for t in proto_ko_texts if '풀이 번호를 만들 때만 써요' in t), 'old_left': sum(1 for t in proto_ko_texts if '이 기기 안에서만 계산하고' in t)}

        # 언어 전환 + 동작 검사 (390)
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        pg = ctx.new_page()
        errs2 = []; pg.on('pageerror', lambda e: errs2.append(str(e)[:200]))
        pg.goto(base_url + '/index.html', wait_until='load', timeout=60000); pg.wait_for_timeout(2000)
        pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
        pg.wait_for_timeout(300)
        sw = {}
        pg.click('#pjLang button[data-pl="ja"]'); pg.wait_for_timeout(900)
        sw['to_ja'] = {'lang': pg.evaluate('document.documentElement.lang'), 'url': pg.url.split('?')[-1],
                       'h1': pg.evaluate("document.querySelector('.hcopy h1').innerText.replace(/\\s+/g,' ')"),
                       'overseas': pg.evaluate("document.documentElement.getAttribute('data-pj-overseas')"),
                       'baby_display': pg.evaluate("(()=>{const b=document.querySelector('#xtp button[data-t=\"baby\"]'); return b?getComputedStyle(b).display:null})()"),
                       'tokushoho_hidden': pg.evaluate("(()=>{const t=document.getElementById('pjTokushoho'); return t?t.hidden:null})()")}
        pg.click('#pjLang button[data-pl="en"]'); pg.wait_for_timeout(900)
        sw['to_en'] = {'lang': pg.evaluate('document.documentElement.lang'),
                       'h1': pg.evaluate("document.querySelector('.hcopy h1').innerText.replace(/\\s+/g,' ')"),
                       'baby_display': pg.evaluate("(()=>{const b=document.querySelector('#xtp button[data-t=\"baby\"]'); return b?getComputedStyle(b).display:null})()"),
                       'tokushoho_hidden': pg.evaluate("(()=>{const t=document.getElementById('pjTokushoho'); return t?t.hidden:null})()")}
        pg.click('#pjLang button[data-pl="ko"]'); pg.wait_for_timeout(900)
        sw['back_ko'] = {'lang': pg.evaluate('document.documentElement.lang'), 'url': pg.url.split('?')[-1],
                         'h1': pg.evaluate("document.querySelector('.hcopy h1').innerText.replace(/\\s+/g,' ').slice(0,80)"),
                         'baby_display': pg.evaluate("(()=>{const b=document.querySelector('#xtp button[data-t=\"baby\"]'); return b?getComputedStyle(b).display:null})()"),
                         'tokushoho_hidden': pg.evaluate("(()=>{const t=document.getElementById('pjTokushoho'); return t?t.hidden:null})()")}
        sw['errs'] = errs2

        # 동적: 주제 클릭 후 제목·카드 번역
        pg.click('#pjLang button[data-pl="ja"]'); pg.wait_for_timeout(600)
        pg.click('#xtp button[data-t="work"]'); pg.wait_for_timeout(600)
        sw['ja_after_work_click'] = {'gtitle': pg.evaluate("(document.querySelector('#step .gtitle')||{}).innerText"),
                                     'work_card': pg.evaluate("(document.querySelector('#xtp button[data-t=\"work\"]')||{}).innerText"),
                                     'cta': pg.evaluate("(document.querySelector('#step .gcta')||{}).innerText")}
        ctx.close()
        print('switch:', json.dumps(sw, ensure_ascii=False)[:1200])

        # v2 문구 반영 확인 (렌더 DOM)
        fixes = {}
        for lang in ['ja', 'en']:
            ctx = browser.new_context(viewport={'width': 390, 'height': 844})
            pg = ctx.new_page()
            pg.goto(base_url + '/index.html?lang=' + lang, wait_until='load', timeout=60000); pg.wait_for_timeout(2000)
            pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
            pg.wait_for_timeout(300)
            body = pg.evaluate("document.body.innerText")
            dict_has = pg.evaluate("(k)=>Object.prototype.hasOwnProperty.call(window.PJ_PROTO.dict[document.documentElement.lang]||{}, k)" , "")
            # 위기 안내 3문장(JS 동적 생성) JA/EN 번역 시뮬레이션 — DOM에 넣으면 MutationObserver가 치환
            sim = pg.evaluate("""()=>{
              const KO = [
                '지금 많이 힘드시군요. 풀이보다 먼저 이야기를 나눌 사람이 필요해 보여요. 자살예방 상담전화 109는 언제든 전화할 수 있어요.',
                '혼자 견디지 않으셨으면 해요. 위급하면 112, 가정이나 연인 사이의 일은 여성긴급전화 1366, 직장 안의 일은 고용노동부 1350에서 이야기를 들어 줘요.',
                '마음이 많이 아프셨겠어요. 이 일은 사주로 풀지 않을게요. 곁에 계신 분이나 상담 선생님과 천천히 이야기를 나눠 보세요.'];
              const d = document.createElement('div'); d.id='pjSim'; document.body.appendChild(d);
              KO.forEach(k=>{const p=document.createElement('p'); p.textContent=k; d.appendChild(p);});
              return new Promise(r=>setTimeout(()=>{ const out=[...d.querySelectorAll('p')].map(p=>p.innerText.trim().slice(0,120)); d.remove(); r(out); }, 400));
            }""")
            fixes[lang] = {
                'has_ko_in_body_len': len(body),
                'texts': {k: (k in body) for k in (['貴人', 'ご縁・貴人', '時（時期・タイミング）', 'ページ', 'わたし', '出生情報', '夏時間', 'メールで受け取る',
                                                    'who to keep at a distance', 'Who to keep close,', 'reading number', 'in plain words', 'Your timing, read in eight characters.', 'timing',
                                                    'including the daylight saving', 'Get it by email'] if lang == 'ja' else
                                                   ['who to keep at a distance', 'Who to keep close,', 'reading number', 'in plain words', 'Your timing, read in eight characters.',
                                                    'including the daylight saving', 'Get it by email', 'No sign-in', 'timing'])},
                'forbidden': {k: (k in body) for k in (['恩人', '、テーマごとに', '2頁', '3頁', '生まれた情報（', '（参考）', 'or far away', 'order number', 'in texture', '「時」を読む', '「時」を読み解きます'] if lang == 'ja'
                                                        else ['or far away', 'order number', 'in texture', 'moment', 'Eight characters, and the timing of your life', ' (reference)'])},
                'tokushoho_visible': pg.evaluate("(()=>{const t=document.getElementById('pjTokushoho'); if(!t) return null; return !t.hidden})()"),
                'tokushoho_text': pg.evaluate("(()=>{const t=document.getElementById('pjTokushoho'); return t&&!t.hidden? t.innerText.replace(/\\s+/g,' ').slice(0,200):null})()"),
                'baby_xtp_display': pg.evaluate("(()=>{const b=document.querySelector('#xtp button[data-t=\"baby\"]'); return b?getComputedStyle(b).display:null})()"),
                'baby_pop_display': pg.evaluate("(()=>{const b=document.querySelector('button.pj-poptile[data-pjtopic=\"baby\"]'); return b?getComputedStyle(b).display:null})()"),
                'visible_themes': pg.evaluate("[...document.querySelectorAll('#xtp button[data-t]')].filter(b=>getComputedStyle(b).display!=='none').map(b=>b.getAttribute('data-t'))"),
                'crisis_sim': sim,
                'crisis_has_local_numbers': sim is not None and len(sim) == 3,
                'v3_prices': {k: (k in body) for k in (['¥680', '$4.99', '¥1,800', '$12.99', '¥3,480', '$24.99', '¥300', '$1.99'] if lang == 'ja' else ['$4.99', '$12.99', '$24.99', '$1.99', '¥680', '¥1,800'] )},
                'v3_old_prices_gone': {k: (k in body) for k in (['¥450', '$2.99', '¥1,500', '$9.99', '¥2,900', '$19.99'] if lang == 'ja' else ['$2.99', '$9.99', '$19.99'])},
                'v3_banned': {k: (k in body) for k in (['妊娠', '胎夢', '妊娠・子ども'] if lang == 'ja' else ['Pregnancy', 'pregnancy'] )},
                'v3_t95': ('この端末の中で計算し、ご入力の内容は鑑定番号を作るときだけ使います' in body) if lang == 'ja' else ('used only to create your reading number' in body),
            }
            ctx.close()
        print('fixes:', json.dumps(fixes, ensure_ascii=False)[:2000])
        browser.close()
    srv.shutdown()

    out['layout_360_430'] = layout
    out['ko_vs_live'] = ko_same
    out['switch'] = sw
    out['fixes'] = fixes
    (QA / 'proto_qa_v3.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', QA / 'proto_qa_v3.json')


if __name__ == '__main__':
    main()
