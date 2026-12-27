# -*- coding: utf-8 -*-
"""연애 상태별 유료 책에서 9,900원 trim 후에도 얼굴 그림 쪽이 남는지 확인."""
import json, os, sys, pathlib
sys.path.insert(0, '/workspace/work/paljagyeol/v22-final-2026-12-27/scripts')
from items_300 import PEOPLE
from playwright.sync_api import sync_playwright
CHROME='/workspace/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell'
LIB='/workspace/.localroot/usr/lib/x86_64-linux-gnu'
HTML='/workspace/work/paljagyeol/v22-final-2026-12-27/build/topic_maker_v2.v22.html'
OUT=pathlib.Path('/workspace/work/paljagyeol/checkout3-research-2026-12-27/states')
STATES=[('single','0'),('crush','1'),('dating','2'),('before_marriage','3'),('breakup','4'),('married','5')]
QS={'single':['제 인연은 언제쯤 나타나나요?','어떤 사람이 저와 잘 맞을까요?','새로운 사람을 만나려면 어떻게 해야 할까요?'],
 'crush':['지금 썸 타는 사람과 잘 될 수 있을까요?','고백하면 받아줄까요?','그 사람 마음이 궁금해요'],
 'dating':['지금 만나는 사람과 결혼까지 갈 수 있을까요?','우리 사이가 잘 유지될까요?','서로에게 서운한 게 생기면 어떻게 해야 할까요?'],
 'before_marriage':['결혼 준비가 잘 될까요?','배우자와 앞으로 잘 지낼 수 있을까요?','결혼 후에 부딪히는 일은 무엇일까요?'],
 'breakup':['헤어진 사람과 재회할 수 있을까요?','다시 연락해도 될까요?','이별을 어떻게 잊어야 할까요?'],
 'married':['남편과 요즘 대화가 줄었어요','부부 사이가 다시 좋아질까요?','올해 부부에게 좋은 달은 언제인가요?']}
JS=r"""() => {
  const strip=document.getElementById('strip');
  const pgs=Array.from(strip.querySelectorAll(':scope > .pg'));
  const ph=pgs.filter(p=>p.classList.contains('ph')).map(p=>({h:(p.querySelector('h2')||{}).innerText||'', img:Array.from(p.querySelectorAll('img')).map(im=>im.getAttribute('src')), txt:p.innerText.replace(/\s+/g,' ').trim().slice(0,160)}));
  return {pages:pgs.length, ph:ph, heads:pgs.map(p=>{const h=p.querySelector('h2,h1'); return h?h.innerText.replace(/\s+/g,' ').trim().slice(0,30):''})};
}"""
res={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--disable-dev-shm-usage'],env={**os.environ,'LD_LIBRARY_PATH':LIB+':'+os.environ.get('LD_LIBRARY_PATH','')})
    ctx=b.new_context(viewport={'width':1200,'height':1600}); pg=ctx.new_page(); pg.set_default_timeout(90000)
    pg.goto('file://'+HTML, wait_until='domcontentloaded'); pg.wait_for_timeout(300)
    pg.click('button[data-t="love"]'); pg.wait_for_timeout(200)
    P=PEOPLE['love']
    pg.fill('#nm',P['name']); pg.fill('#yy',str(P['y'])); pg.fill('#mm',str(P['m'])); pg.fill('#dd',str(P['d'])); pg.fill('#tt',P['time'])
    try: pg.select_option('#city', label=P['city'])
    except Exception: pg.select_option('#city', index=0)
    pg.check('#fem' if P['gender']=='female' else '#mal'); pg.select_option('#lik', value='m')
    for sname,sval in STATES:
        pg.select_option('#sta', value=sval)
        for i,q in enumerate(QS[sname],1): pg.fill(f'#q{i}', q)
        pg.click('#dr'); pg.wait_for_timeout(400); pg.fill('#fn','trim-'+sname); pg.click('#mk')
        try: pg.wait_for_function("()=>{const pr=document.getElementById('pr'); return pr && !pr.disabled;}", timeout=90000)
        except Exception: pass
        if pg.get_attribute('#pr','disabled') is not None:
            res[sname]={'ok':False}; print('FAIL',sname); continue
        try: pg.wait_for_function("()=>{const n=document.querySelectorAll('#strip > .pg').length; return n>0 && n===window.__CARDMD_PAGES;}", timeout=20000)
        except Exception: pass
        before=pg.evaluate(JS)
        tr=pg.evaluate("()=>{ try{ return window.__deepTrim9900? window.__deepTrim9900(): null; }catch(e){ return {err:String(e)}; } }")
        after=pg.evaluate(JS)
        res[sname]={'ok':True,'before_pages':before['pages'],'after_pages':after['pages'],'trim_removed':(tr or {}).get('removed'),
                    'ph_before':before['ph'],'ph_after':after['ph'],'over':(tr or {}).get('over')}
        print(sname,'pages',before['pages'],'->',after['pages'],'| ph after:',[(x['h'],x['img']) for x in after['ph']],'| over',(tr or {}).get('over'))
        # reload to reset strip state for next state? click mk regenerates strip anyway
(OUT/'love_trim9900.json').write_text(json.dumps(res,ensure_ascii=False,indent=1),encoding='utf-8')
b.close()
