# -*- coding: utf-8 -*-
"""PDF 렌더 없이 브라우저에서 PAGE.fit 결과(빈 띠·글자 크기)를 들여다본다."""
import json, sys, pathlib
sys.path.insert(0, '/workspace/work/paljagyeol/unified-v27-2026-12-26/cs')
from checkout import pdfgen, config  # noqa
from playwright.sync_api import sync_playwright

name = sys.argv[1] if len(sys.argv) > 1 else 'work_19800_21'
REC = pathlib.Path('/workspace/work/paljagyeol/unified-v27-2026-12-26/out/rec') / (name + '.json')
rec = json.loads(REC.read_text(encoding='utf-8'))
HTML = pathlib.Path('/workspace/work/paljagyeol/unified-v27-2026-12-26/build/topic_maker_v2.unified_v27.html')

with sync_playwright() as p:
    browser = pdfgen._launch(p)
    ctx = browser.new_context(viewport={"width": 1200, "height": 1600}, device_scale_factor=1.0)
    page = ctx.new_page()
    page.add_init_script(pdfgen.GATE_GRAPH_INIT_JS)
    page.set_default_timeout(45000)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)[:300]))
    page.on("console", lambda m: errs.append('CONSOLE '+m.text[:300]) if m.type == 'error' else None)
    pdfgen._block_external(page)
    page.goto(HTML.as_uri(), wait_until="domcontentloaded")
    page.wait_for_timeout(150)
    topic = rec['topic']
    page.click(f'button[data-t="{topic}"]')
    page.wait_for_timeout(120)
    if rec.get('student'):
        page.evaluate("()=>{window.__WORK_STUDENT=1}")
    # rec에서 주문 값 재구성
    import re
    P = rec['person']
    # birth는 rec에 없으니 people30에서
    PPL = json.loads(pathlib.Path('/workspace/work/paljagyeol/b1-hotfix-2026-12-25/people30.json').read_text(encoding='utf-8'))
    # rec.i is people index for work/baby; for others rec.i is people index too
    pp = PPL[rec['i']]
    page.fill("#nm", pp['name']); page.fill("#yy", str(pp['y'])); page.fill("#mm", str(pp['m'])); page.fill("#dd", str(pp['d']))
    if not pp['time']:
        page.check("#unk")
    else:
        page.fill("#tt", str(pp['time']))
    try:
        page.select_option("#city", label=str(pp['city']))
    except Exception:
        page.select_option("#city", index=0)
    if pp['gender'] == 'male':
        page.check("#mal")
    else:
        page.check("#fem")
    opts = page.eval_on_selector_all("#sta option", "els=>els.map(e=>[e.value,e.textContent])")
    chosen = None
    for val, txt in opts:
        if str(txt).strip() == str(rec['canon']).strip():
            chosen = val; break
    if chosen is None: chosen = opts[0][0]
    page.select_option("#sta", chosen)
    if rec.get('week'): page.fill('#wk', str(rec['week']))
    for i, q in enumerate(rec['qs'][:3], 1):
        page.fill(f"#q{i}", q)
    page.click("#dr"); page.wait_for_timeout(450)
    page.fill("#fn", "dbg-" + name)
    page.click("#mk")
    try:
        page.wait_for_function("() => { const pr=document.getElementById('pr'); return pr && !pr.disabled; }", timeout=60000)
    except Exception as e:
        print('wait fail', e)
    page.wait_for_timeout(500)
    out = page.evaluate("""()=>{
      const out=[];
      document.querySelectorAll('#strip .pg').forEach((pg,i)=>{
        const d=pg.querySelector('.dp'); if(!d) return;
        const b=d.querySelector('.bd'); if(!b) return;
        const ks=[...b.children].filter(k=>k.offsetHeight>0);
        let ch=0; ks.forEach(k=>ch+=k.offsetHeight);
        const rg=parseFloat(getComputedStyle(b).rowGap);
        ch += (ks.length-1)*(isNaN(rg)?0:rg);
        out.push({pg:i+1, fs:getComputedStyle(d).fontSize, inline:d.style.fontSize||null, cls:d.className, ch:Math.round(ch), bch:b.clientHeight, dch:d.clientHeight,
                  gap:Math.round((b.clientHeight-ch)/2), kids:ks.length, rg:String(getComputedStyle(b).rowGap), over:(d.scrollHeight>d.clientHeight+1)||(b.scrollHeight>b.clientHeight+1)});
      });
      return out;
    }""")
    for o in out:
        if o['gap']>60 or o['inline']:
            print(o)
    print('total dp', len(out), 'errors', errs[:5])
    browser.close()
