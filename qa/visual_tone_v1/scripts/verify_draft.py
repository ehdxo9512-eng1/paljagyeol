# -*- coding: utf-8 -*-
"""?draft= 회귀 — 사본에서 /api/drafts POST 는 route 목(QATEST01) → 990 nmmWR?draft=QATEST01 · 9900 gm68X?draft=QATEST01."""
import json, os, pathlib
from harness import serve, H, drive
OUT=pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
serve((OUT/os.environ.get('TONE_HTML','index_tone_v1.html')).read_bytes(), overrides={
 '/reviews_section.css':(OUT/'reviews_section.css').read_bytes(),'/reviews_section.js':(OUT/'reviews_section.js').read_bytes(),
 '/mongsil_library.css':(OUT/'mongsil_library.css').read_bytes(),'/mongsil_library.js':(OUT/'mongsil_library.js').read_bytes()})
out={}
with H.sync_playwright() as pw:
    S=H.Session(pw, mock_draft=True); pg=S.page
    drive(pg,S,'love','solo',('1997','09','05','오후 2:30'), chip='새 인연은 언제쯤')
    pg.evaluate("()=>{window.__opened=[];window.open=function(u){window.__opened.push(String(u));return {set opener(v){},get opener(){return null}};};}")
    for mz, exp in (('990','https://www.latpeed.com/products/nmmWR?draft=QATEST01'),('9900','https://www.latpeed.com/products/gm68X?draft=QATEST01')):
        pg.evaluate("()=>{window.__opened=[];}")
        btn=pg.locator(f'#strip .pjaf .mz-cta[data-mz="{mz}"]'); btn.scroll_into_view_if_needed(); pg.wait_for_timeout(200); btn.click()
        try: pg.wait_for_function("()=>{const r=document.getElementById('prcards').getBoundingClientRect(); return Math.abs(r.top)<=2;}", timeout=5000)
        except Exception: pass
        pg.wait_for_timeout(500)
        pg.locator('#buy').scroll_into_view_if_needed(); pg.wait_for_timeout(200); pg.locator('#buy').click(); pg.wait_for_timeout(700)
        if mz=='9900':
            ask=pg.evaluate("()=>({askShown:!document.getElementById('pjdAsk').hidden, goDisabled:document.getElementById('pjaGo').disabled})")
            if ask['askShown'] and not ask['goDisabled']: pg.evaluate("()=>document.getElementById('pjaGo').click()")
        try: pg.wait_for_selector('#pjdOk:not([hidden])', timeout=15000)
        except Exception: pass
        pg.wait_for_timeout(300)
        st=pg.evaluate("()=>({ok:!document.getElementById('pjdOk').hidden, code:document.getElementById('pjdCode').textContent})")
        pg.evaluate("()=>document.getElementById('pjdGo').click()"); pg.wait_for_timeout(600)
        opened=pg.evaluate("()=>(window.__opened||[]).slice()"); 
        pg.evaluate("()=>{const x=document.getElementById('pjdX'); if(x)x.click();}"); pg.wait_for_timeout(300)
        out[mz]={'ok':st['ok'],'code':st['code'],'opened':opened,'expect':exp,'pass':bool(st['ok'] and st['code']=='QATEST01' and opened and opened[-1]==exp)}
        print(mz, out[mz])
    out['drafts_posted']=len(S.drafts_posted); out['drafts_products']=[d.get('productId') for d in S.drafts_posted]
    print('drafts posted', out['drafts_posted'], out['drafts_products'])
    out['errs']=S.clean_errs()
    out['all_pass']=bool(all(out[k]['pass'] for k in ('990','9900')) and out['drafts_posted']==2 and not out['errs']['pageerror'] and not out['errs']['console'] and not out['errs']['requestfailed'])
    print('ALL_PASS', out['all_pass'])
    json.dump(out, open(OUT/'qa'/('draft_regression%s.json'%os.environ.get('QA_SUFFIX','')),'w'), ensure_ascii=False, indent=1)
    S.close()
