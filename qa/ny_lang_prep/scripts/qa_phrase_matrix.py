# -*- coding: utf-8 -*-
"""v1/v2 JA/EN 무료+유료 렌더 텍스트에서 뮤즈 8건(문구) 반영 여부·차트 라벨을 실측."""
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

PHRASES={'ja':['分野ごとに一行ずつ','わたしに一行ずつ','やってみるとよいことまで','やってみたいことまで','閲覧用リンク','見るためのリンク','人の話だけを聞いて署名する','人の話だけで聞いて署名する','名前と立場が認められる日','名前と立場が立つ日','いちばん明るい月','比較的明るい月','資格と勉強をこの時に仕上げます','資格と勉強をこの時に終えます','助けと学びに恵まれる月','助けと学びが入ってくる月'],
 'en':['A month to be careful','Why be careful this month?','A month to take care','Why take care in this month?','slow you down','turn into slack','turn into delay',"Don't let comfort","Don't let leaning",'brighter month','brightest month','A month to go deep into one thing','A month to sink deep into one thing','Good month to keep going','Good month to carry on','Paperwork and helpers are close at hand','Papers and help are close this month','Steady work leaves something to show','What you make steadily remains as results',"Lean on others, but don't put things off",'You get absorbed in one thing','Small and often suits you better than big and rare']}

def main():
    srv, port=start(); base=f'http://127.0.0.1:{port}'; out={}
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        for ver in ['v1','v2']:
            for lang in ['ja','en']:
                ctx=b.new_context(viewport={'width':390,'height':844}, timezone_id='Asia/Seoul', locale='ja-JP' if lang=='ja' else 'en-US')
                pg=ctx.new_page(); pg.goto(f'{base}/index.{ver}_{lang}.html#newyear', wait_until='load', timeout=60000); pg.wait_for_timeout(1500)
                pg.evaluate("""()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}"""); pg.wait_for_timeout(200)
                pg.fill('#nyY','1995'); pg.fill('#nyM','9'); pg.fill('#nyD','5'); pg.fill('#nyTi','14:30'); pg.click('#nyGo'); pg.wait_for_timeout(500)
                free=pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
                pg.evaluate("window.pjNewYearUnlock()"); pg.wait_for_timeout(500)
                paid=pg.evaluate("document.querySelector('#nyRes').innerText.replace(/\\s+/g,' ')")
                svg=pg.evaluate("""()=>[...new Set([...document.querySelectorAll('#nyRes svg text')].map(t=>(t.textContent||'').trim()).filter(s=>s&&s.length<=16))]""")
                svg_all=pg.evaluate("""()=>[...document.querySelectorAll('#nyRes svg text')].map(t=>(t.textContent||'').trim())""")
                cnt={k: (free.count(k), paid.count(k)) for k in PHRASES[lang]}
                out[f'{ver}_{lang}']={'free_len':len(free),'paid_len':len(paid),'counts_free_paid':cnt,'svg_labels':svg,'svg_texts_sample':svg_all[:40]}
                print(ver, lang, 'free', len(free), 'paid', len(paid))
                print('   labels:', svg[:24])
                for k,(f,pa) in cnt.items():
                    if f or pa: print(f'   {k!r} free={f} paid={pa}')
                ctx.close()
        b.close()
    srv.shutdown(); (QA/'qa_phrase_matrix.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__=='__main__': main()
