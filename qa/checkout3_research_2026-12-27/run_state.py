# -*- coding: utf-8 -*-
"""라이브 topic_maker_v2.html(2d7b0c1e)에서 연애 상태별 유료 책(19,800원·질문 3개) DOM을 만들어
얼굴 그림(.ph 사진 페이지)이 실제로 들어가는지 확인한다."""
import json, os, sys, pathlib, time
sys.path.insert(0, '/workspace/work/paljagyeol/v22-final-2026-12-27/scripts')
from items_300 import PEOPLE
from playwright.sync_api import sync_playwright

CHROME = '/workspace/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell'
LIB = '/workspace/.localroot/usr/lib/x86_64-linux-gnu'
HTML = '/workspace/work/paljagyeol/v22-final-2026-12-27/build/topic_maker_v2.v22.html'
OUT = pathlib.Path('/workspace/work/paljagyeol/checkout3-research-2026-12-27/states')
OUT.mkdir(parents=True, exist_ok=True)

STATES = [('single', '0'), ('crush', '1'), ('dating', '2'), ('before_marriage', '3'), ('breakup', '4'), ('married', '5')]
QS = {
 'single': ['제 인연은 언제쯤 나타나나요?', '어떤 사람이 저와 잘 맞을까요?', '새로운 사람을 만나려면 어떻게 해야 할까요?'],
 'crush': ['지금 썸 타는 사람과 잘 될 수 있을까요?', '고백하면 받아줄까요?', '그 사람 마음이 궁금해요'],
 'dating': ['지금 만나는 사람과 결혼까지 갈 수 있을까요?', '우리 사이가 잘 유지될까요?', '다음에 만날 약속을 언제 잡을까요?'],
 'before_marriage': ['결혼 준비가 잘 될까요?', '배우자와 앞으로 잘 지낼 수 있을까요?', '결혼 날짜를 언제로 잡으면 좋을까요?'],
 'breakup': ['헤어진 사람과 재회할 수 있을까요?', '다시 연락해도 될까요?', '이별을 어떻게 잊어야 할까요?'],
 'married': ['남편과 요즘 대화가 줄었어요', '부부 사이가 다시 좋아질까요?', '올해 부부에게 좋은 달은 언제인가요?'],
}
JS = r"""() => {
  const strip = document.getElementById('strip');
  const pgs = Array.from(strip.querySelectorAll(':scope > .pg'));
  return pgs.map((p, i) => {
    const imgs = Array.from(p.querySelectorAll('img')).map(im => ({alt: im.getAttribute('alt')||'', src: (im.getAttribute('src')||'').slice(0,60), nw: im.naturalWidth, nh: im.naturalHeight}));
    const h = p.querySelector('h2,h1');
    return {i: i+1, cls: p.className, h: h ? h.innerText.replace(/\s+/g,' ').trim().slice(0,60) : '',
            img: imgs, hasFace: /얼굴/.test(p.innerText) || imgs.some(x=>/얼굴/.test(x.alt)),
            txt: p.innerText.replace(/\s+/g,' ').trim().slice(0, 140)};
  });
}"""

def run(lik):
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--disable-dev-shm-usage'], env={**os.environ, 'LD_LIBRARY_PATH': LIB+':'+os.environ.get('LD_LIBRARY_PATH','')})
        ctx = b.new_context(viewport={'width': 1200, 'height': 1600})
        pg = ctx.new_page(); pg.set_default_timeout(90000)
        perr = []; pg.on('pageerror', lambda e: perr.append(str(e)[:200]))
        pg.goto('file://' + HTML, wait_until='domcontentloaded'); pg.wait_for_timeout(300)
        pg.click('button[data-t="love"]'); pg.wait_for_timeout(200)
        P = PEOPLE['love']
        pg.fill('#nm', P['name']); pg.fill('#yy', str(P['y'])); pg.fill('#mm', str(P['m'])); pg.fill('#dd', str(P['d']))
        pg.fill('#tt', P['time'])
        try: pg.select_option('#city', label=P['city'])
        except Exception: pg.select_option('#city', index=0)
        pg.check('#fem' if P['gender']=='female' else '#mal')
        for sname, sval in STATES:
            pg.select_option('#sta', value=sval)
            try: pg.select_option('#lik', value=lik)
            except Exception as e: print('lik select fail', e)
            lw_vis = pg.evaluate("()=>{const l=document.getElementById('lw'); return l? getComputedStyle(l).display : null}")
            for i, q in enumerate(QS[sname], 1):
                pg.fill(f'#q{i}', q)
            pg.click('#dr'); pg.wait_for_timeout(400)
            pg.fill('#fn', 'res-' + sname)
            pg.click('#mk')
            try:
                pg.wait_for_function("""() => { const pr=document.getElementById('pr'); if(pr && !pr.disabled) return true;
                    const er=document.getElementById('err'); if(er && !er.hidden && (er.textContent||'').trim()) return true; return false; }""", timeout=90000)
            except Exception: pass
            if pg.get_attribute('#pr', 'disabled') is not None:
                msg = (pg.inner_text('#msg') or '').strip(); err=(pg.inner_text('#err') or '').strip()
                print('FAIL', lik, sname, (msg or err)[:200]); res[sname]={'ok':False,'err':(msg or err)[:300]}; continue
            try:
                pg.wait_for_function("() => { const n=document.querySelectorAll('#strip > .pg').length; return n>0 && n===window.__CARDMD_PAGES; }", timeout=20000)
            except Exception: pass
            pages = pg.evaluate(JS)
            face_pages = [x for x in pages if x['hasFace']]
            res[sname] = {'ok':True, 'sta':sval, 'lik':lik, 'lw_vis':lw_vis, 'pages': len(pages),
                          'face_pages': [{'i':x['i'],'cls':x['cls'],'h':x['h'],'img':x['img'],'txt':x['txt'][:120]} for x in face_pages],
                          'all': [{'i':x['i'],'cls':x['cls'],'h':x['h'],'img':[y['alt'] for y in x['img']]} for x in pages]}
            print(lik, sname, 'pages', len(pages), 'facePages', len(face_pages), [x['h'] for x in face_pages], 'lw', lw_vis, flush=True)
        (OUT / f'love_{lik}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        print('pageerrors', perr[:3])
        b.close()

if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'm')
