# -*- coding: utf-8 -*-
"""1문장 DOM 흐름 재현 후 #dr/#mk 상태·콘솔 에러 덤프. usage: python3 probe_one.py <id>"""
import json, pathlib, sys
W = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
sys.path.insert(0, str(W / 'cs'))
from checkout import pdfgen, latpeed
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(W / 'scripts'))
from items_200 import ITEMS as I200, PEOPLE as P200
from items_300 import ITEMS as I300, PEOPLE as P300

HTML = (W / 'build' / 'topic_maker_v2.v18.html').resolve()
iid = sys.argv[1]
allit = {it['id']: (it, P200) for it in I200}
allit.update({it['id']: (it, P300) for it in I300})
it, PEOPLE = allit[iid]
topic, s = it['topic'], it['sentence']
P = PEOPLE[topic]

with sync_playwright() as p:
    b = pdfgen._launch(p); ctx = b.new_context(viewport={'width': 1200, 'height': 1600}); page = ctx.new_page()
    page.set_default_timeout(60000)
    perr = []; cerr = []
    page.on('pageerror', lambda e: perr.append(str(e)[:300]))
    page.on('console', lambda m: cerr.append(m.text[:500]) if m.type in ('error', 'warning') or 'GUARD' in m.text else None)
    page.goto(HTML.as_uri(), wait_until='domcontentloaded'); page.wait_for_timeout(300)
    page.click(f'button[data-t="{topic}"]'); page.wait_for_timeout(150)
    page.fill('#nm', P['name']); page.fill('#yy', str(P['y'])); page.fill('#mm', str(P['m'])); page.fill('#dd', str(P['d']))
    page.fill('#tt', P['time'])
    try: page.select_option('#city', label=P['city'])
    except Exception: page.select_option('#city', index=0)
    page.check('#mal') if P['gender'] == 'male' else page.check('#fem')
    raw = ('기타 · ' + s) if topic != 'baby' else s
    mapped = latpeed._status_label_for(topic, raw)
    opts = page.eval_on_selector_all('#sta option', 'els=>els.map(e=>e.textContent.trim())')
    chosen = None
    if mapped:
        for i, o in enumerate(opts):
            if o == mapped: chosen = str(i); break
    page.select_option('#sta', index=(int(chosen) if chosen is not None else 0))
    page.evaluate("""() => { try{ const om=ANSWER.make; ANSWER.make=function(q,o){ const pg=om.apply(this,arguments); (window.__MKLOG=window.__MKLOG||[]).push({q:String(q).slice(0,20), qlen:String(q).length, asklen:o&&o.ask?String(o.ask).length:null, n:o&&o.n, bl: pg&&pg.body?pg.body.length:null, body: pg&&pg.body?pg.body.map(x=>x.slice(0,70)):null}); return pg; }; }catch(e){} }""")
    page.evaluate("""() => { const orig=window.__cardgenGuard; window.__cardgenGuard=function(strip){ const r=orig(strip); (window.__GLOGARR=window.__GLOGARR||[]).push({t:Date.now(), errs:r.errors.slice(0,8), n:strip.children.length, qq:[...strip.children].map((p,i)=>({i:i+1,cls:p.className,qq:p.classList.contains('qq'),c:p.querySelectorAll('.fill > .c').length})).filter(x=>x.qq||x.c>0).slice(0,12)}); return r; }; }""")
    page.evaluate("""() => { const oe=console.error; console.error=function(){ try{ if(String(arguments[0]).indexOf('cardgen guard')>=0){ const st=document.getElementById('strip'); window.__ERRLOG=(window.__ERRLOG||[]).concat([{msg:String(arguments[1]).slice(0,300), n:st.children.length, p37:(st.children[36]||{}).className, qq:[...st.children].map((p,i)=>({i:i+1,cls:p.className,c:p.querySelectorAll('.fill > .c').length})).filter(x=>x.cls.indexOf('qq')>=0||x.c>0)}]); } }catch(e){} return oe.apply(this,arguments); }; }""")
    qs = latpeed._questions_for(topic, 'topic_19800', [s])
    for i, q in enumerate(qs[:3], 1):
        page.fill(f'#q{i}', q)
    page.click('#dr'); page.wait_for_timeout(600)
    print('DR msg=', page.inner_text('#msg')[:300], '| err=', (page.inner_text('#err') or '')[:300])
    print('a1 len', len(page.input_value('#a1')), 'a2', len(page.input_value('#a2')), 'a3', len(page.input_value('#a3')))
    page.fill('#fn', 'probe')
    page.click('#mk'); page.wait_for_timeout(1000)
    try:
        page.wait_for_function("() => { const pr=document.getElementById('pr'); if(pr && !pr.disabled) return true; const msg=document.getElementById('msg'); return /CARDGEN_GUARD|ANS_GUARD|CARDGEN_FATAL/.test(msg.textContent||''); }", timeout=60000)
    except Exception: pass
    print('MK msg=', page.inner_text('#msg')[:800])
    print('ERR=', page.inner_text('#err')[:500])
    print('pageerrors', perr[-5:])
    print('console', [c for c in cerr[-6:]])
    print('deepErr', page.evaluate("()=>window.__DEEP25_ERR||window.__ANSWER_ERR||null"))
    print('guard', page.evaluate("()=>window.__DEEP_GUARD||null"))
    info = page.evaluate("""() => Array.from(document.querySelectorAll('#strip > .pg')).slice(33, 40).map((p,i)=>{const ld=p.querySelector('.ld');const h2=p.querySelector('h2');return {i:i+34, cls:p.className, ans:p.hasAttribute('data-ans')?1:0, h2:h2?h2.innerText.trim():'', ld:ld?ld.innerText.trim().slice(0,80):'', tx:p.innerText.replace(/\\s+/g,' ').slice(0,260)}})""")
    for x in info: print(x)
    print('a1 (raw)', page.input_value('#a1')[:500])
    rec = page.evaluate("""() => { const p=document.querySelectorAll('#strip > .pg')[36]; const out={cls:p.className, fill:[], html:p.innerHTML.slice(0,200)};
      p.querySelectorAll('.c').forEach((c,i)=>{const inner=c.children[1]; const cr=c.getBoundingClientRect(), ir=inner?inner.getBoundingClientRect():null; out.fill.push({i:i+1, cls:c.className, ch:c.children.length, inner:inner? inner.innerText.replace(/\s+/g,' ').slice(0,160):'', tg: inner? (ir.top-cr.top).toFixed(1):'', bg: inner? (cr.bottom-ir.bottom).toFixed(1):'', sh:c.scrollHeight, chh:c.clientHeight});});
      out.dos=[...p.querySelectorAll('.do > div')].map(d=>d.innerText.replace(/\s+/g,' ').slice(0,120));
      out.q=(p.querySelector('.q')||{}).innerText||''; return out; }""")
    import json as _j; print(_j.dumps(rec, ensure_ascii=False)[:4000])
    qq = page.evaluate("""() => Array.from(document.querySelectorAll('#strip > .pg')).map((p,i)=>({i:i+1,cls:p.className, cards:p.querySelectorAll('.fill > .c').length, qq:p.classList.contains('qq')})).filter(x=>x.qq||x.cards>0)""")
    print('qq/cards pages', qq[:20])
    g2 = page.evaluate("""() => { try{ const g=window.__cardgenGuard(document.getElementById('strip')); return {ok:g.ok, n:g.errors.length, e:g.errors.slice(0,10)}; }catch(e){ return 'ERR '+e.message } }""")
    print('guard now', g2)
    print('GLOGARR', page.evaluate('()=>window.__GLOGARR||null'))
    print('MKLOG', page.evaluate('()=>window.__MKLOG||null'))
    print('ERRLOG', str(page.evaluate('()=>window.__ERRLOG||null'))[:1500])
    b.close()
