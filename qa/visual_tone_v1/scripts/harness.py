# -*- coding: utf-8 -*-
"""공용 구동 헬퍼 — v5 하네스(qa_v5) 재사용. 사본 서빙 바이트만 교체."""
import sys, pathlib
sys.path.insert(0, '/workspace/work/paljagyeol/v5-quick-pick-2026-12-27/scripts')
import qa_v5 as H

V5 = pathlib.Path('/workspace/work/paljagyeol/v5-quick-pick-2026-12-27/inputs/index_v5_quick_pick.html')

def serve(html_bytes=None, overrides=None):
    """overrides: dict path->bytes for /reviews_section.css etc."""
    if html_bytes is not None:
        H.V5_BYTES = html_bytes
    if overrides:
        orig_get = H.ProxyHandler.do_GET
        def do_GET(self):
            path = self.path.split('?')[0]
            if path in overrides:
                body = overrides[path]
                self._send(200, 'application/octet-stream' if path.endswith('.js') else 'text/css; charset=utf-8', body)
                return
            orig_get(self)
        H.ProxyHandler.do_GET = do_GET
    H.start_server()

def drive(pg, S, topic='love', stk='solo', birth=('1997','09','05','오후 2:30'), gender='여성', chip=None, worry=None):
    H.goto_start(pg, session=S)
    pg.locator(f'#xtp button[data-t="{topic}"]').click()
    pg.wait_for_timeout(250)
    pg.fill('#xn', '검수')
    pg.fill('#xy', birth[0]); pg.fill('#xm', birth[1]); pg.fill('#xd', birth[2])
    pg.locator('#xs button', has_text=gender).click()
    if topic == 'love':
        pg.locator('#xi button[data-v="m"]').click()
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울');
      if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));}
      document.getElementById('xpq').value='서울특별시';}""")
    if birth[3]:
        pg.fill('#xti', birth[3])
    pg.wait_for_timeout(200)
    pg.locator('#app [data-go]').first.click()
    pg.wait_for_selector('#hq1', timeout=10000)
    pg.wait_for_timeout(400)
    pg.locator(f'#xa button[data-k="{stk}"]').click()
    pg.wait_for_selector('#hq2:not([hidden])', timeout=5000)
    pg.wait_for_timeout(400)
    if chip:
        pg.locator('#xq button', has_text=chip).first.click()
        pg.wait_for_timeout(250)
    elif worry:
        pg.fill('#xw', worry)
        pg.wait_for_timeout(250)
    pg.locator('#hq2 [data-go]').click()
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=30000)
    pg.wait_for_timeout(1000)
