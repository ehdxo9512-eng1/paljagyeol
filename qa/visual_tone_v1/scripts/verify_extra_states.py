# -*- coding: utf-8 -*-
import json, os, pathlib
from harness import serve, H, drive
OUT=pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
serve((OUT/os.environ.get('TONE_HTML','index_tone_v1.html')).read_bytes(), overrides={
 '/reviews_section.css':(OUT/'reviews_section.css').read_bytes(),'/reviews_section.js':(OUT/'reviews_section.js').read_bytes(),
 '/mongsil_library.css':(OUT/'mongsil_library.css').read_bytes(),'/mongsil_library.js':(OUT/'mongsil_library.js').read_bytes()})
JS="""()=>{const pgs=[...document.querySelectorAll('#strip > .pg')]; const small=[]; const t=document.getElementById('strip').innerText;
 return {n:pgs.length, cham:t.includes('참고'), nlh:document.querySelectorAll('.mz-col.nl,.mz-row.nl').length,
   im16:(document.querySelector('#strip .pg[data-n="16"]')||{}).dataset, im9:(document.querySelector('#strip .pg[data-n="9"]')||{}).dataset,
   exfold:(document.querySelector('#strip .pg.p5x .fold.exfold')||{}).open, mz13pane:document.querySelectorAll('#strip .pg[data-n="12"] .mz-pane').length,
   mz14pane:document.querySelectorAll('#strip .pg[data-n="14"] .mz-pane').length, mstfold:(document.querySelector('#strip .pg.mst details.mstfold')||{}).open,
   docOver:document.documentElement.scrollWidth>innerWidth+1}}"""
res={}
cases=[('baby','preg',('1997','09','05','오후 2:30')),('love','date',('1997','09','05','오후 2:30')),('work','biz',('1994','07','21','오전 9:10')),('wealth','asset',('1994','07','21','오전 9:10')),('relation','group',('1994','07','21','오전 9:10'))]
with H.sync_playwright() as pw:
    for topic,stk,birth in cases:
        S=H.Session(pw); pg=S.page
        try:
            drive(pg,S,topic,stk,birth); pg.wait_for_timeout(400)
            r=pg.evaluate(JS); r['errs']=S.clean_errs(); res[f'{topic}:{stk}']=r
            print(topic,stk,'pages',r['n'],'cham',r['cham'],'nlh',r['nlh'],'im9',r['im9'].get('im'),'im16',r['im16'].get('im'),'exf',r['exfold'],'mz13',r['mz13pane'],'mz14',r['mz14pane'],'mstf',r['mstfold'],'over',r['docOver'],'errs',len(r['errs']['pageerror']),len(r['errs']['console']),len(r['errs']['requestfailed']))
        except Exception as e:
            print('ERR',topic,stk,repr(e)[:200]); res[f'{topic}:{stk}']={'error':repr(e)[:300]}
        S.close()
json.dump(res, open(OUT/'qa'/('extra_states%s.json'%os.environ.get('QA_SUFFIX','')),'w'), ensure_ascii=False, indent=1)
