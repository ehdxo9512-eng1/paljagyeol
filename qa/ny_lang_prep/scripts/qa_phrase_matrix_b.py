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
def start():
    srv=S(('127.0.0.1',0), functools.partial(H, directory=str(OUT))); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv, srv.server_address[1]
EN=['slow you down','turn into slack','turn into delay',"Don't let comfort","Don't let leaning",'Steady work leaves something to show','What you make steadily remains as results','You get absorbed in one thing','A month to go deep into one thing','A month to sink deep into one thing','Good month to keep going','Good month to carry on']
JA=['この時に仕上げます','この時に終えます','深く掘り下げる月','吸い込まれるように','満足に任せて']
def main():
    srv, port=start(); base=f'http://127.0.0.1:{port}'; out={}
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        for ver in ['v1','v2']:
            for lang in ['ja','en']:
                ctx=b.new_context(viewport={'width':390,'height':844}, timezone_id='Asia/Seoul', locale='ja-JP' if lang=='ja' else 'en-US')
                pg=ctx.new_page(); pg.goto(f'{base}/index.{ver}_{lang}.html#newyear', wait_until='load', timeout=60000); pg.wait_for_timeout(1500)
                pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}"""); pg.wait_for_timeout(200)
                pg.fill('#nyY','1995'); pg.fill('#nyM','3'); pg.fill('#nyD','15'); pg.fill('#nyTi','14:30'); pg.click('#nyGo'); pg.wait_for_timeout(500)
                free=pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
                pg.evaluate("window.pjNewYearUnlock()"); pg.wait_for_timeout(400)
                paid=pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
                keys= JA if lang=='ja' else EN
                cnt={k:(free.count(k),paid.count(k)) for k in keys}
                out[f'{ver}_{lang}']={'birth':'1995-03-15','counts':cnt,'head':free[:120]}
                print(ver, lang, {k:v for k,v in cnt.items() if v[0] or v[1]})
                ctx.close()
        b.close()
    srv.shutdown(); (QA/'qa_phrase_matrix_b.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__=='__main__': main()
