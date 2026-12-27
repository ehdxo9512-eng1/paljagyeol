import os, pathlib, threading, functools, http.server, socketserver
B=pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27')
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.localroot/usr/lib/x86_64-linux-gnu:'+os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(Q,directory=str(B/'sim'/'topic')))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/topic_maker_v2.html'
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    pg=b.new_context(viewport={'width':1200,'height':1600}, timezone_id='Asia/Seoul').new_page()
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(f'http://127.0.0.1:{srv.server_address[1]}/') else r.abort())
    pg.goto(URL, wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    names=['chart','read','go','ctx','months','days','score','dawn','CITY','cur','span','dt','mod','report2','grid','jday','termAt','yearMonths','dayP','god','rel']
    print(pg.evaluate("(ns)=>ns.map(n=>n+':'+typeof window[n]).join(' ')", names))
    b.close()
srv.shutdown()
