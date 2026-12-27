# -*- coding: utf-8 -*-
"""p17 고화질 교체 사본 검증 — 5주제 결과 페이지(17쪽 = 카드 data-n=16) 실제 로딩 확인.

- 사본(index_p17_hq.html)을 로컬 프록시(qa_v5 하네스)로 서빙, 자산은 https://paljagyeol.com GET 프록시(읽기 전용).
- 무결제 · api 쓰기 route 차단 · 390×844 mobile DPR2.
- 확인: 5주제 17쪽(mz16) img src=img/lantern_end.jpg · naturalWidth 810 × naturalHeight 1440 · complete · HTTP 200 ·
        콘솔/페이지/요청 에러 0 · 가로 넘침 0 · veil_love_neutral.jpg 참조/요청 0.
"""
import json
import pathlib
import sys
import time

sys.path.insert(0, '/workspace/work/paljagyeol/visual-tone-v1-2026-12-27/scripts')
from harness import serve, H, drive  # noqa

WD = pathlib.Path('/workspace/work/paljagyeol/p17-hq-2026-12-27')
QA = WD / 'qa'
CAP = WD / 'captures'
QA.mkdir(parents=True, exist_ok=True)
CAP.mkdir(parents=True, exist_ok=True)

CUR = (WD / 'index_p17_hq.html').read_bytes()
serve(CUR)

R = {'at_kst': time.strftime('%Y-%m-%d %H:%M:%S'), 'copy_md5': 'e933e4aa9e225641ba8c02263634b2dc',
     'live_md5_untouched_expected': '7e520cc7b53bd5eccb6e3b1108475cfc', 'checks': {}, 'topics': {}}
ok_all = True


def add(name, ok, detail=None):
    global ok_all
    R['checks'][name] = {'pass': bool(ok), 'detail': detail}
    ok_all = ok_all and bool(ok)
    print(('PASS ' if ok else 'FAIL ') + name, json.dumps(detail, ensure_ascii=False)[:500], flush=True)


# 소스 단언
src = CUR.decode('utf-8')
add('src.veil_love_neutral.jpg=0', src.count('veil_love_neutral.jpg') == 0, src.count('veil_love_neutral.jpg'))
add('src.se map lantern_end', 'veil_love_neutral:"img/lantern_end.jpg"' in src)

TOPICS = [('love', 'solo', ('1997', '09', '05', '오후 2:30')),
          ('wealth', 'salary', ('1994', '07', '21', '오전 9:10')),
          ('work', 'prep', ('1994', '07', '21', '오전 9:10')),
          ('baby', 'wait', ('1994', '07', '21', '오전 9:10')),
          ('relation', 'family', ('1994', '07', '21', '오전 9:10'))]

JS = r"""() => {
  const pgs=[...document.querySelectorAll('#strip > .pg')];
  const all=[];
  pgs.forEach(p=>{
    const im=p.dataset.im; const img=p.querySelector(':scope > img');
    if(im==='veil_love_neutral' || (img && /lantern_end/.test(img.getAttribute('src')||''))){
      all.push({n:p.dataset.n, cls:p.className, im:im,
                src: img? img.getAttribute('src'):null, cur: img? img.currentSrc:null,
                complete: img? img.complete:null,
                nw: img? img.naturalWidth:null, nh: img? img.naturalHeight:null,
                boxW: img? +img.getBoundingClientRect().width.toFixed(1):null,
                boxH: img? +img.getBoundingClientRect().height.toFixed(1):null,
                vis: img? !!(img.offsetParent||img.getClientRects().length):null,
                text: p.innerText.replace(/\s+/g,' ').trim().slice(0,110)});
    }
  });
  const broken=[...document.querySelectorAll('#strip > .pg > img')].filter(i=>i.complete && i.naturalWidth===0).map(i=>({src:i.getAttribute('src'), im:i.parentElement.dataset.im}));
  const over=[...document.querySelectorAll('#strip > .pg')].filter(p=>p.scrollWidth>p.clientWidth+1).map(p=>({n:p.dataset.n,sw:p.scrollWidth,cw:p.clientWidth}));
  const veilLeft=[...document.querySelectorAll('#strip img')].filter(i=>/veil_love_neutral/.test(i.getAttribute('src')||'')).length;
  return {nPages: pgs.length, docOverflow: document.documentElement.scrollWidth > innerWidth + 1,
          matches: all, broken, over, veilLeft};
}"""

with H.sync_playwright() as pw:
    for topic, stk, birth in TOPICS:
        S = H.Session(pw)
        pg = S.page
        drive(pg, S, topic, stk, birth)
        pg.wait_for_timeout(600)
        info = pg.evaluate(JS)
        errs = S.clean_errs()
        # 17쪽(카드 data-n=16) 캡처
        sel = '#strip .pg[data-n="16"][data-im="veil_love_neutral"]'
        cap = None
        try:
            loc = pg.locator(sel).first
            loc.scroll_into_view_if_needed()
            pg.wait_for_timeout(400)
            cap = str(CAP / f'p17_{topic}_390.png')
            loc.screenshot(path=cap)
        except Exception as e:  # noqa
            print('cap err', topic, e)
        info['errs'] = errs
        info['capture'] = cap
        R['topics'][topic] = info
        m = [x for x in info['matches'] if x['n'] == '16']
        ok = (len(m) == 1 and m[0]['src'] == 'img/lantern_end.jpg' and m[0]['nw'] == 810 and m[0]['nh'] == 1440
              and m[0]['complete'] is True)
        add(f'{topic}.p17.lantern_end_810', ok, m)
        add(f'{topic}.no_broken_img', len(info['broken']) == 0, info['broken'][:5])
        add(f'{topic}.no_overflow', len(info['over']) == 0 and not info['docOverflow'],
            {'over': info['over'], 'docOverflow': info['docOverflow']})
        add(f'{topic}.veil_src_left=0', info['veilLeft'] == 0, info['veilLeft'])
        add(f'{topic}.errors=0', not errs['pageerror'] and not errs['console'] and not errs['requestfailed'], errs)
        print('   pages', info['nPages'], 'matches', len(info['matches']), flush=True)
        S.close()

# 자산 로그: /img/lantern_end.jpg 요청 200 확인 (+ veil_love_neutral.jpg 요청 0)
asked = [x for x in H._ASSET_LOG if 'lantern_end.jpg' in x['path']]
notasked = [x for x in H._ASSET_LOG if 'veil_love_neutral.jpg' in x['path']]
add('asset.lantern_end_200', len(asked) >= 1 and all(x['status'] == 200 for x in asked),
    {'count': len(asked), 'statuses': sorted(set(x['status'] for x in asked))})
add('asset.veil_love_neutral_not_requested', len(notasked) == 0, len(notasked))

R['ok_all'] = ok_all
(QA / 'verify_p17_hq.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
print('OK_ALL', ok_all, 'checks', len(R['checks']), 'fail', [k for k, v in R['checks'].items() if not v['pass']])
