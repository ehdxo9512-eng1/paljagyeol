# -*- coding: utf-8 -*-
import os, pathlib, threading, functools, http.server, socketserver, json
B=pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27'); BUILD=B/'build'
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.localroot/usr/lib/x86_64-linux-gnu:'+os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
REPO=pathlib.Path('/workspace/work/paljagyeol/pages-repo'); CT={'.jpg':'image/jpeg','.png':'image/png','.json':'application/json; charset=utf-8'}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        if self.path.startswith('/api/'): 
            self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b'{"ok":true}'); return
        return super().do_GET()
    def do_POST(self):
        n=int(self.headers.get('Content-Length') or 0); self.rfile.read(n)
        self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b'{"ok":true}'); return
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(H,directory=str(BUILD)))
threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_address[1]}'
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=b.new_context(viewport={'width':390,'height':844},locale='ja-JP',timezone_id='Asia/Seoul')
    pg=ctx.new_page(); reqs=[]
    def route(r):
        u=r.request.url
        if u.startswith(U+'/'): return r.continue_()
        if u.startswith('https://paljagyeol.com/'):
            fp=REPO/u.split('paljagyeol.com/',1)[1].split('?')[0]
            if fp.is_file(): return r.fulfill(status=200,content_type=CT.get(fp.suffix.lower(),'application/octet-stream'),body=fp.read_bytes())
            return r.fulfill(status=404,body=b'')
        if '/api/drafts' in u:
            reqs.append(r.request.post_data); return r.fulfill(status=200,content_type='application/json',body='{"ok":true,"code":"ABCD2345"}')
        return r.abort()
    pg.route('**/*',route)
    pg.goto(U+'/index.v31_ja.html#newyear',wait_until='load'); pg.wait_for_timeout(1600)
    pg.evaluate("()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){};const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}")
    pg.wait_for_timeout(300)
    pg.fill('#nyY','1995'); pg.fill('#nyM','9'); pg.fill('#nyD','5'); pg.fill('#nyTi','02:30'); pg.select_option('#nyC','86'); pg.wait_for_timeout(200)
    print('nyTi value', pg.evaluate("()=>document.getElementById('nyTi').value"), 'nyC', pg.evaluate("()=>{const c=document.getElementById('nyC'); return [c.value, c.options[c.selectedIndex].textContent, c.options[c.selectedIndex].getAttribute('data-c')]}"))
    pg.locator('#nyGo').click(); pg.wait_for_timeout(800)
    print('err', pg.evaluate("(()=>{const e=document.getElementById('nyErr'); return e&&!e.hidden?e.textContent:null})()"), 'hasRes', pg.evaluate("!!document.querySelector('#nyRes')"))
    print('nyBuy count', pg.locator('#nyBuy').count(), 'nyBuy visible', pg.locator('#nyBuy').is_visible() if pg.locator('#nyBuy').count() else None)
    print('text head', pg.evaluate("(()=>{const r=document.querySelector('#nyRes'); return r? r.innerText.slice(0,300):''})()"))
    print('buttons', pg.evaluate("()=>[...document.querySelectorAll('#nyRes button, #nyBuy, [id^=nyB]')].map(b=>b.id+':'+b.getAttribute('data-url')+':'+b.offsetParent).slice(0,10)"))
    if pg.locator('#nyBuy').count():
        pg.locator('#nyBuy').scroll_into_view_if_needed(); pg.wait_for_timeout(200); pg.locator('#nyBuy').click(); pg.wait_for_timeout(1500)
        print('sheet', pg.evaluate("()=>({ok:!document.getElementById('pjdOk').hidden, bad:!document.getElementById('pjdBad').hidden, code:(document.getElementById('pjdCode')||{}).innerText||'', err:(document.getElementById('pjdErr')||{}).innerText||''})"))
        print('req', reqs[-1] if reqs else None)
    b.close()
srv.shutdown()
