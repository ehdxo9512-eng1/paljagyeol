# -*- coding: utf-8 -*-
import sys, json, pathlib
sys.path.insert(0, '/workspace/work/paljagyeol/v5-quick-pick-2026-12-27/scripts')
import qa_v5 as H
from harness import drive, serve, H
serve()

OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27/qa/dom_v5')
OUT.mkdir(parents=True, exist_ok=True)

with H.sync_playwright() as pw:
    for topic,stk,birth in [('love','solo',('1997','09','05','오후 2:30')),('wealth','salary',('1994','07','21','오전 9:10')),('work','prep',('1994','07','21','오전 9:10')),('baby','wait',('1994','07','21','오전 9:10'))]:
        S=H.Session(pw); pg=S.page
        drive(pg,S,topic,stk,birth)
        pg.wait_for_timeout(500)
        html=pg.evaluate("()=>document.querySelector('#strip').outerHTML")
        (OUT/f'{topic}_strip.html').write_text(html,encoding='utf-8')
        info=pg.evaluate("""()=>[...document.querySelectorAll('#strip > .pg')].map(p=>({n:p.dataset.n,cls:p.className,text:p.innerText}))""")
        (OUT/f'{topic}_pages.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf-8')
        print(topic, len(html))
        S.close()
