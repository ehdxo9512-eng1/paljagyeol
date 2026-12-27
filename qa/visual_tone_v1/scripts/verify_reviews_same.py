# -*- coding: utf-8 -*-
"""후기 데이터(글·별점·날짜·이름) 전/후 동일성 검사 — 모양만 바꿨다는 증거."""
import json, pathlib
import harness
from harness import H
OUT=pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
JS="""()=>({cards:[...document.querySelectorAll('#reviews .rv-card')].map(c=>({
   name:c.querySelector('.rv-name').textContent, chip:(c.querySelector('.rv-chip.topic')||{}).textContent||'',
   score:(c.querySelector('.rv-score')||{}).textContent||'', date:(c.querySelector('.rv-date')||{}).textContent||'',
   text:c.querySelector('.rv-text').textContent})),
  sum:document.getElementById('rvSumOnly').textContent, n:document.getElementById('rvSumOnlyN').textContent})"""
res={}
for mode in ['before','after']:
    H.ProxyHandler.do_GET = H.ProxyHandler.do_GET  # noop
    if mode=='after':
        harness.serve((OUT/'index_tone_v1.html').read_bytes(), overrides={
            '/reviews_section.css':(OUT/'reviews_section.css').read_bytes(),'/reviews_section.js':(OUT/'reviews_section.js').read_bytes(),
            '/mongsil_library.css':(OUT/'mongsil_library.css').read_bytes(),'/mongsil_library.js':(OUT/'mongsil_library.js').read_bytes()})
    else:
        harness.serve()
    with H.sync_playwright() as pw:
        S=H.Session(pw); pg=S.page
        pg.goto(H.BASE, wait_until='load', timeout=60000); pg.wait_for_timeout(2500)
        res[mode]=pg.evaluate(JS)
        S.close()
    H._server.shutdown(); H._server.server_close()
same = res['before']['cards']==res['after']['cards']
print('cards same:', same, '| n', len(res['after']['cards']))
print('before sum:', repr(res['before']['sum']), '| after sum:', repr(res['after']['sum']))
for a,b in zip(res['before']['cards'], res['after']['cards']):
    print(' ', a['name'], a['score'], a['date'], '| same:', a==b)
json.dump({'same': same, 'before': res['before'], 'after': res['after']}, open(OUT/'qa'/'reviews_same.json','w'), ensure_ascii=False, indent=1)
