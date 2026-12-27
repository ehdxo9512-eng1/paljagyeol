# -*- coding: utf-8 -*-
"""유료 화면 캡처(표지 이미지 로드 대기 후) + 도시(타임존) 지정 비교 실측."""
import functools, http.server, json, os, pathlib, re, socketserver, threading, urllib.parse, urllib.request, difflib
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu")
from playwright.sync_api import sync_playwright
HERE = pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27'); OUT=HERE/'out'; QA=HERE/'qa'
ARGS=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']; REMOTE='https://paljagyeol.com'
class H(http.server.SimpleHTTPRequestHandler):
    def _send(self, code, body=b'', ctype='application/json; charset=utf-8'):
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers()
        if body: self.wfile.write(body)
    def do_GET(self):
        p=urllib.parse.urlparse(self.path).path
        if p=='/ev': return self._send(204)
        if p=='/api/auth/me': return self._send(200, json.dumps({'loggedIn':False}).encode())
        if p=='/api/reviews': return self._send(200, json.dumps({"ok":True,"total":0,"page":1,"pages":1,"average":0,"reviews":[]}).encode())
        local=pathlib.Path(self.translate_path(p))
        if not local.exists() and (p.startswith('/img/') or p.startswith('/fonts/')):
            try:
                req=urllib.request.Request(REMOTE+p, headers={'User-Agent':'Mozilla/5.0 paljagyeol-qa'})
                with urllib.request.urlopen(req, timeout=30) as r: data=r.read(); ct=r.headers.get('Content-Type','application/octet-stream')
                return self._send(200, data, ct)
            except Exception: return self._send(404,b'nf','text/plain')
        return super().do_GET()
    def do_POST(self):
        n=int(self.headers.get('Content-Length') or 0)
        if n: self.rfile.read(n)
        return self._send(200, json.dumps({'ok':True}).encode())
    def log_message(self,*a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address=True; daemon_threads=True
def start():
    srv=S(('127.0.0.1',0), functools.partial(H, directory=str(OUT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv, srv.server_address[1]

WAIT_IMGS = """()=>new Promise(r=>{const t0=Date.now(); const tick=()=>{const im=[...document.querySelectorAll('#nyRes img')]; if(im.every(i=>i.complete&&i.naturalWidth>0)||Date.now()-t0>15000) r(im.map(i=>({src:i.src,complete:i.complete,nw:i.naturalWidth,nh:i.naturalHeight}))); else setTimeout(tick,200)}; tick();})"""

def fill_and_go(pg, birth, time_text='14:30'):
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.wait_for_timeout(250)
    pg.fill('#nyY', str(birth['y'])); pg.fill('#nyM', str(birth['m'])); pg.fill('#nyD', str(birth['d']))
    if time_text: pg.fill('#nyTi', time_text)
    pg.click('#nyGo'); pg.wait_for_timeout(500)

def open_ny(browser, base_url, lang, tz='Asia/Seoul'):
    ctx=browser.new_context(viewport={'width':390,'height':844}, device_scale_factor=1, timezone_id=tz, locale='ja-JP' if lang=='ja' else 'en-US')
    pg=ctx.new_page(); pg.goto(f'{base_url}/index.v2_{lang}.html#newyear', wait_until='load', timeout=60000); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.wait_for_timeout(250); return ctx, pg

def scroll_to(pg, sel):
    pg.evaluate("""(s)=>{const el=document.querySelector(s); if(!el) return; el.scrollIntoView({block:'start'});}""", sel); pg.wait_for_timeout(400)

def main():
    srv, port = start(); base=f'http://127.0.0.1:{port}'; out={}
    with sync_playwright() as p:
        b=p.chromium.launch(args=ARGS)
        # 1) 유료 캡처 (표지 로드 대기)
        out['paid_shots']={}
        for lang in ['ja','en']:
            ctx,pg=open_ny(b, base, lang)
            fill_and_go(pg, {'y':1995,'m':9,'d':5}, '14:30')
            pg.evaluate("window.pjNewYearUnlock()"); pg.wait_for_timeout(400)
            imgs=pg.evaluate(WAIT_IMGS)
            scroll_to(pg, '#nyRes .nx-cover')
            pg.screenshot(path=str(QA/f'ny_{lang}_390_paid.png'))
            pg.locator('#nyRes .nx-cover').first.screenshot(path=str(QA/f'ny_{lang}_390_cover.png'))
            # 차트 영역(열두 달의 힘)
            scroll_to(pg, '#nyRes .nx:nth-of-type(1)')
            try: pg.locator('#nyRes .nx').first.screenshot(path=str(QA/f'ny_{lang}_390_areas.png'))
            except Exception as e: out['paid_shots'].setdefault('errs',[]).append(str(e)[:100])
            # 열두 달의 힘(차트) — h3 '열두 달의 힘' 포함 섹션
            try:
                n=pg.locator('#nyRes .nx').count()
                pg.locator('#nyRes .nx').nth(1).screenshot(path=str(QA/f'ny_{lang}_390_chart.png'))
                out['paid_shots'][f'{lang}_nx_count']=n
            except Exception as e: out['paid_shots'].setdefault('errs',[]).append(str(e)[:100])
            # 맨 끝(등불)
            scroll_to(pg, '#nyRes .nx-cover.nx-end')
            pg.locator('#nyRes .nx-cover.nx-end').first.screenshot(path=str(QA/f'ny_{lang}_390_end.png'))
            out['paid_shots'][lang]={'imgs_after_wait': imgs,
                'cover': pg.evaluate("""()=>{const c=document.querySelector('#nyRes .nx-cover'); const i=c.querySelector('img'); return {src:i.src, complete:i.complete, nw:i.naturalWidth, nh:i.naturalHeight, alt:i.getAttribute('alt'), caption:c.innerText.replace(/\\s+/g,' ').trim().slice(0,120)}}"""),
                'all_broken': pg.evaluate("""()=>[...document.querySelectorAll('#nyRes img')].filter(i=>!i.complete||i.naturalWidth===0).length"""),
                'overflow': pg.evaluate("""()=>{const vw=document.documentElement.clientWidth; const o=[]; for(const e of document.querySelectorAll('#ovBody *')){ if(!e.getClientRects().length) continue; const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') continue; const r=e.getBoundingClientRect(); if(r.right>vw+1||r.left<-1) o.push([e.tagName,(e.className||'').toString().slice(0,40),Math.round(r.left),Math.round(r.right), (e.innerText||'').slice(0,30)]);} return o.slice(0,20)}""")}
            print('shots', lang, json.dumps(out['paid_shots'][lang], ensure_ascii=False)[:500])
            ctx.close()
        # 2) 타임존/도시 실측 — 같은 생일·시각, 기본(서울) vs 뉴욕/도쿄 지정
        out['city_tests']={}
        cases=[('normal', {'y':1990,'m':6,'d':15}, '14:30'), ('newyear_eve', {'y':1990,'m':1,'d':1}, '00:30'), ('lichun_edge', {'y':1990,'m':2,'d':4}, '00:30'), ('tokyo_late', {'y':1990,'m':6,'d':15}, '23:30')]
        for lang in ['ja','en']:
            for cname, birth, tt in cases:
                row={}
                for label, city_text in [('default_seoul', None), ('ny', '뉴욕'), ('tokyo', '도쿄')]:
                    ctx,pg=open_ny(b, base, lang, tz='Asia/Seoul')
                    if city_text:
                        opt=pg.evaluate("""(nm)=>{const x=document.getElementById('xp'); for (const o of x.options){ if(o.textContent.indexOf(nm)>=0) return o.value } return null}""", city_text)
                        pg.evaluate("""(v)=>{const x=document.getElementById('xp'); x.value=v; x.dispatchEvent(new Event('change',{bubbles:true}));}""", opt or '')
                    fill_and_go(pg, birth, tt)
                    free=pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
                    pg.evaluate("window.pjNewYearUnlock()"); pg.wait_for_timeout(350)
                    paid=pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
                    # 시주(時) 글자/일간 정보: 결과 상단 요약에 드러나는 십성
                    row[label]={'free_len':len(free), 'paid_len':len(paid), 'free_head':free[:120], 'paid_head':paid[:160]}
                    ctx.close()
                same_free = row['default_seoul']['free_len']==row['ny']['free_len'] and row['default_seoul']['free_head']==row['ny']['free_head']
                row['default_vs_ny_same_head']=same_free
                row['default_vs_tokyo_same_head']=row['default_seoul']['free_head']==row['tokyo']['free_head']
                out['city_tests'][f'{lang}_{cname}']=row
                print('city', lang, cname, 'free_len', row['default_seoul']['free_len'], row['ny']['free_len'], row['tokyo']['free_len'], '| same head seoul-ny', same_free, 'seoul-tokyo', row['default_vs_tokyo_same_head'])
                if not same_free: print('   seoul head:', row['default_seoul']['free_head'][:100]); print('   ny head   :', row['ny']['free_head'][:100])
        b.close()
    srv.shutdown()
    (QA/'qa_ny_paid_shots.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', QA/'qa_ny_paid_shots.json')
if __name__=='__main__': main()
