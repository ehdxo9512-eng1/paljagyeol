# -*- coding: utf-8 -*-
import json, pathlib, sys
sys.path.insert(0, '/workspace/work/paljagyeol/visual-tone-v1-2026-12-27/scripts')
from harness import serve, H, drive
WD = pathlib.Path('/workspace/work/paljagyeol/p17-hq-2026-12-27')
serve((WD/'index_p17_hq.html').read_bytes())
out={}
with H.sync_playwright() as pw:
    for topic, stk, birth in [('love','solo',('1997','09','05','오후 2:30')),('wealth','salary',('1994','07','21','오전 9:10'))]:
        S=H.Session(pw); pg=S.page
        drive(pg,S,topic,stk,birth); pg.wait_for_timeout(500)
        out[topic]=pg.evaluate("""()=>{
          const els=[...document.querySelectorAll('[data-im="veil_love_neutral"]')];
          const imgs=[...document.querySelectorAll('img')].filter(i=>/lantern_end/.test(i.getAttribute('src')||''));
          return {elCount:els.length, els:els.map(e=>({tag:e.tagName, cls:(e.className||'').slice(0,60), inStrip: !!e.closest('#strip'), n: e.dataset.n||null,
              src: (e.querySelector('img')||e).getAttribute ? (e.querySelector('img')||e).getAttribute('src'):null,
              nw: (e.querySelector('img')||e).naturalWidth||null, nh: (e.querySelector('img')||e).naturalHeight||null,
              complete:(e.querySelector('img')||e).complete??null})),
            imgsCount: imgs.length, imgsSample: imgs.slice(0,8).map(i=>({src:i.getAttribute('src'), nw:i.naturalWidth, cls:(i.closest('section')||{}).className||'', n:(i.closest('section')||{dataset:{}}).dataset.n||null}))};
        }""")
        print('==', topic, json.dumps(out[topic], ensure_ascii=False)[:1500])
        S.close()
