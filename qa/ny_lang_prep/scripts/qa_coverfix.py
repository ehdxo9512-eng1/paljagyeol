# -*- coding: utf-8 -*-
import functools, http.server, json, os, pathlib, socketserver, threading, urllib.parse, urllib.request
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu")
from playwright.sync_api import sync_playwright
HERE=pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27'); OUT=HERE/'out'; QA=HERE/'qa'; REMOTE='https://paljagyeol.com'
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        p=urllib.parse.urlparse(self.path).path
        if p=='/ev': self.send_response(204); self.end_headers(); return
        if p in ('/api/auth/me','/api/reviews','/api/config'):
            b=json.dumps({'loggedIn':False,'ok':True,'total':0,'reviews':[]}).encode(); self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b); return
        local=pathlib.Path(self.translate_path(p))
        if not local.exists() and p.startswith('/img/'):
            try:
                req=urllib.request.Request(REMOTE+p, headers={'User-Agent':'Mozilla/5.0 paljagyeol-qa'})
                with urllib.request.urlopen(req, timeout=30) as r: data=r.read(); ct=r.headers.get('Content-Type','image/jpeg')
                self.send_response(200); self.send_header('Content-Type',ct); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
            except Exception: pass
        return super().do_GET()
    def log_message(self,*a): pass
class S(socketserver.ThreadingTCPServer): allow_reuse_address=True; daemon_threads=True
srv=S(('127.0.0.1',0), functools.partial(H, directory=str(OUT))); threading.Thread(target=srv.serve_forever, daemon=True).start(); port=srv.server_address[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
    ctx=b.new_context(viewport={'width':390,'height':844}, timezone_id='Asia/Seoul', locale='en-US'); pg=ctx.new_page()
    pg.goto(f'http://127.0.0.1:{port}/index.v2_en_coverfix.html#newyear', wait_until='load', timeout=60000); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}""")
    pg.fill('#nyY','1995'); pg.fill('#nyM','9'); pg.fill('#nyD','5'); pg.fill('#nyTi','14:30'); pg.click('#nyGo'); pg.wait_for_timeout(500)
    pg.evaluate("window.pjNewYearUnlock()"); pg.wait_for_timeout(500)
    pg.evaluate("()=>new Promise(r=>{const t0=Date.now(); const tick=()=>{const im=[...document.querySelectorAll('#nyRes img')]; if(im.every(i=>i.complete&&i.naturalWidth>0)||Date.now()-t0>15000) r(im.map(i=>({src:i.src,nw:i.naturalWidth,nh:i.naturalHeight,ok:i.complete}))); else setTimeout(tick,200)}; tick();})")
    info=pg.evaluate("""()=>{const c=document.querySelector('#nyRes .nx-cover'); const i=c.querySelector('img'); return {src:i.src, nw:i.naturalWidth, nh:i.naturalHeight, complete:i.complete, broken:[...document.querySelectorAll('#nyRes img')].filter(x=>!x.complete||x.naturalWidth===0).length}}""")
    pg.locator('#nyRes .nx-cover').first.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.locator('#nyRes .nx-cover').first.screenshot(path=str(QA/'ny_en_390_cover_fixed_proposal.png'))
    pg.evaluate("document.querySelector('#nyRes .nx-cover').scrollIntoView({block:'start'})"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(QA/'ny_en_390_paid_fixed_proposal.png'))
    print(json.dumps(info, ensure_ascii=False))
    b.close()
srv.shutdown()
