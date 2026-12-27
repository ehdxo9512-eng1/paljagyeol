# -*- coding: utf-8 -*-
import os, json, pathlib, threading, functools, http.server, socketserver
B=pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27'); CAP=B/'qa'/'captures'
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.localroot/usr/lib/x86_64-linux-gnu:'+os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
H=socketserver.ThreadingTCPServer(('127.0.0.1',8912),functools.partial(Q,directory=str(B/'sim'/'web')))
threading.Thread(target=H.serve_forever,daemon=True).start()
URL='http://127.0.0.1:8912/index.html'
def jc(pg,sel,last=False):
    pg.evaluate("([s,l])=>{const L=[...document.querySelectorAll(s)];const e=l?L[L.length-1]:L[0];if(e)e.click();}",[sel,last])
def flow(pg,stk,worry):
    pg.goto(URL,wait_until='load',timeout=60000); pg.wait_for_timeout(1200)
    pg.locator('#xtp button[data-t="love"]').click(); pg.wait_for_timeout(250)
    pg.fill('#xn','검수'); pg.fill('#xy','1994'); pg.fill('#xm','07'); pg.fill('#xd','21')
    pg.locator('#xs button',has_text='여성').click(); jc(pg,'#xi button[data-v="m"]')
    pg.evaluate("()=>{const xp=document.getElementById('xp');const o=[...xp.options].find(o=>o.textContent.trim()==='서울');if(o){xp.value=o.value;xp.dispatchEvent(new Event('change',{bubbles:true}));}document.getElementById('xpq').value='서울특별시';}")
    pg.fill('#xti','오전 9:10'); pg.wait_for_timeout(200); jc(pg,'#app [data-go]'); pg.wait_for_timeout(700)
    jc(pg,f'#xa button[data-k="{stk}"]'); pg.wait_for_timeout(250); jc(pg,'#hnext1'); pg.wait_for_timeout(500)
    if worry:
        pg.evaluate("(w)=>{const e=document.getElementById('xw');if(e){e.value=w;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}}",worry); pg.wait_for_timeout(250)
    jc(pg,'#step [data-go]',True)
    pg.wait_for_function("()=>{const r=document.getElementById('result');return r&&!r.hidden&&document.getElementById('prcards');}",timeout=30000)
    pg.wait_for_timeout(700)
out={}
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    c=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,locale='ko-KR',timezone_id='Asia/Seoul')
    pg=c.new_page(); pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith('http://127.0.0.1:8912/') else r.abort())
    for stk,w in [('solo','새 인연은 언제쯤'),('married',None)]:
        flow(pg,stk,w)
        card=pg.locator('#prcards .pc[data-i="0"]')
        card.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        card.screenshot(path=str(CAP/f't3_{stk}_990card_390.png'))
        out[stk]=pg.evaluate("()=>{const c=document.querySelector('#prcards .pc[data-i=\"0\"]');return {b:c.querySelector('b').innerText, lis:[...c.querySelectorAll('li')].map(x=>x.innerText.trim()), rect:c.getBoundingClientRect().toJSON(), scrollY:scrollY};}")
        print(stk,json.dumps(out[stk],ensure_ascii=False))
    b.close()
H.shutdown()
(B/'qa'/'solo_card_shot.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
