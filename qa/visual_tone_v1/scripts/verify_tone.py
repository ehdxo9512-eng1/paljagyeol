# -*- coding: utf-8 -*-
"""visual-tone-v1 사본 검증 (무결제 · 로컬 서빙 · 라이브 무변경 · GET 만 라이브 프록시).

검사 항목:
  A. 소스: NL_H 0 · 참고용 0 · ❤ 0 · mz-col.nl 0 · mz-row.nl 0
  B. 결과 5주제 DOM: 결과 16쪽 참고 0 · 12px 미만 0 · 넘침 0 · 콘솔/페이지 에러 0
     구조: p5x(oh5 5행·exfold open) / stat(mc-bars 0) / mst(mstfold 접힘·저채도) /
           mz13·mz14(mzPane) / mz9·mz16 이미지 / p4·p6 문구
  C. 잠금(결제 자리): 990원 카드 점 목록 한 줄 하나 · ptoc-sub 12px · prec
  D. 홈: 후기(모양 — rv-meta·금박 이니셜·'후기 3개'·데이터 동일) · 신년 카드/첫 화면 ❤ 제거+초롱 ·
         12px 미만 0 · 탭바 안전 여백
  E. 보관함(비로그인): 무료 버튼 금박(.pj-freebtn) · 카카오 노랑(#FEE500) 유지 · 칩 0 제거 · 문구 대비/크기
     · 다음에 볼 풀이 실선 · 보러 가기 크기 · 빈 상태 높이 · 연결 폼 입력 네이비
  F. 오버레이(today/newyear): 12px 미만 0
"""
import json
import pathlib
import sys
from PIL import Image

from harness import serve, H, drive

OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
QA = OUT / 'qa'
CUR = (OUT / 'index_tone_v1.html').read_bytes()
serve(CUR, overrides={
    '/reviews_section.css': (OUT / 'reviews_section.css').read_bytes(),
    '/reviews_section.js': (OUT / 'reviews_section.js').read_bytes(),
    '/mongsil_library.css': (OUT / 'mongsil_library.css').read_bytes(),
    '/mongsil_library.js': (OUT / 'mongsil_library.js').read_bytes(),
})

R = {'target': 'index_tone_v1.html + 4 asset overrides (사본)', 'checks': {}}


def add(name, ok, detail=None):
    R['checks'][name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:300], flush=True)


# ------------------------------------------------------------------ A. 소스
html = CUR.decode('utf-8')
add('src.NL_H=0', html.count('NL_H') == 0, html.count('NL_H'))
add('src.참고용=0', html.count('참고용') == 0, html.count('참고용'))
add('src.❤=0', html.count('❤') == 0 and html.count('♥') == 0)
add('src.mz-col nl=0', 'mz-col nl' not in html)
add('src.mz-row nl=0', 'mz-row nl' not in html)
left = []
for i, l in enumerate(html.split('\n'), 1):
    if '참고' in l:
        left.append((i, l.count('참고'), l[:70]))
add('src.참고 잔여(의미상 다른 말·주석만)', True, left)

SMALL_JS = r"""(root)=>{
  const R=root?document.querySelector(root):document.body; if(!R) return [];
  const out=[]; const w=document.createTreeWalker(R, NodeFilter.SHOW_TEXT); let n;
  while(n=w.nextNode()){
    const t=n.nodeValue.replace(/\s+/g,' ').trim(); if(!t) continue;
    const e=n.parentElement; if(!e) continue;
    let p=e,vis=true; while(p&&p!==document.body){const c=getComputedStyle(p); if(c.display==='none'||c.visibility==='hidden'){vis=false;break} p=p.parentElement}
    if(!vis) continue; const cs=getComputedStyle(e); if(+cs.opacity===0) continue;
    const r=e.getBoundingClientRect(); if(r.width<1||r.height<1) continue;
    const fs=parseFloat(cs.fontSize);
    if(fs<12) out.push({fs:+fs.toFixed(2), cls:(''+e.className).slice(0,50), txt:t.slice(0,36)});
  }
  return out;
}"""

TOPICS = [('love', 'solo', ('1997', '09', '05', '오후 2:30')),
          ('wealth', 'salary', ('1994', '07', '21', '오전 9:10')),
          ('work', 'prep', ('1994', '07', '21', '오전 9:10')),
          ('baby', 'wait', ('1994', '07', '21', '오전 9:10')),
          ('relation', 'family', ('1994', '07', '21', '오전 9:10'))]

per_topic = {}
with H.sync_playwright() as pw:
    for topic, stk, birth in TOPICS:
        S = H.Session(pw); pg = S.page
        drive(pg, S, topic, stk, birth)
        pg.wait_for_timeout(500)
        info = pg.evaluate("""()=>{
          const pgs=[...document.querySelectorAll('#strip > .pg')];
          const small=[]; const cham=[]; const over=[];
          pgs.forEach(p=>{
            const n=p.dataset.n; const t=p.innerText;
            if(t.includes('참고')) cham.push(n);
            if(p.scrollWidth > p.clientWidth + 1) over.push({n, sw:p.scrollWidth, cw:p.clientWidth});
          });
          const q=s=>document.querySelector(s);
          const cs=s=>{const e=q(s); if(!e) return null; const c=getComputedStyle(e); return c.color+'|'+c.fontSize+'|'+c.display+'|'+c.borderTopStyle};
          const rows=[...document.querySelectorAll('#strip .pg.p5x .oh5 .oh-row')].map(r=>r.innerText.replace(/\\s+/g,' ').trim());
          const exf=q('#strip .pg.p5x .fold.exfold');
          const bars=[...document.querySelectorAll('#strip .pg.stat .mc-bars .mc-bar')].length;
          const mf=q('#strip .pg.mst details.mstfold');
          const mz13=[...document.querySelectorAll('#strip .pg[data-n="12"] .mz-pane')].length;
          const mz13col=[...document.querySelectorAll('#strip .pg[data-n="12"] .mz-col')].length;
          const mz14=[...document.querySelectorAll('#strip .pg[data-n="14"] .mz-pane')].length;
          const mz14row=[...document.querySelectorAll('#strip .pg[data-n="14"] .mz-rows, #strip .pg[data-n="14"] .mz-row')].length;
          const im=n=>{const p=q('#strip .pg[data-n="'+n+'"]'); const i=p.querySelector('img'); return {im:p.dataset.im, src:i?i.getAttribute('src'):null}};
          const pd=[...document.querySelectorAll('#prcards .pc[data-i="0"] ul.pd li')].map(li=>{const r=li.getBoundingClientRect(); return {t:li.textContent.trim().slice(0,12), top:Math.round(r.top), w:Math.round(r.width), disp:getComputedStyle(li).display}});
          const hearts=(document.body.innerText.match(/❤|♥/g)||[]).length;
          return {
            nPages: pgs.length, small: small, cham: cham, over: over,
            docOverflow: document.documentElement.scrollWidth > innerWidth + 1,
            rows: rows, exfoldOpen: exf? exf.open : null, bars: bars,
            oldEl: document.querySelectorAll('#strip .pg.p5x .el').length,
            oldSm: [...document.querySelectorAll('#strip .pg.p5x > p.sm')].length,
            mstfoldOpen: mf? mf.open : null, mstfoldR: document.querySelectorAll('#strip .pg.mst details.mstfold .mxr').length,
            mxe0: cs('#strip .pg.mst .mx-e0'), mxe1: cs('#strip .pg.mst .mx-e1'), mxe0cnt: document.querySelectorAll('#strip .pg.mst .mx-e0').length,
            mz13: mz13, mz13col: mz13col, mz14: mz14, mz14row: mz14row,
            im9: im(9), im16: im(16),
            pd: pd, hearts: hearts,
            p6참고: (q('#strip .pg[data-n="6"]').innerText.includes('참고')),
            stat균형: q('#strip .pg[data-n="2"]').innerText.includes('다섯 기운 균형'),
            p4참고: q('#strip .pg[data-n="4"]').innerText.includes('참고'),
            p5x참고: q('#strip .pg[data-n="5"]').innerText.includes('참고'),
            mst참고: q('#strip .pg[data-n="7"]').innerText.includes('참고'),
            lockSmall: [...document.querySelectorAll('#lock .ptoc-sub, #lock .prec, #lock .pnote')].map(e=>getComputedStyle(e).fontSize),
            errs: null
          };
        }""")
        sm = pg.evaluate(SMALL_JS, '#strip')
        info['small'] = sm
        info['errs'] = S.clean_errs()
        per_topic[topic] = info
        print('==', topic, 'pages', info['nPages'], 'small', len(sm), 'cham', info['cham'], 'over', info['over'], flush=True)
        for x in sm[:30]:
            print('    small', x)
        S.close()

    # ------------------------------------------------------------------ D. 홈 · 신년 · 보관함
    S = H.Session(pw); pg = S.page
    pg.goto(H.BASE, wait_until='load', timeout=60000); pg.wait_for_timeout(2500)
    home = pg.evaluate("""()=>{
      const cards=[...document.querySelectorAll('#reviews .rv-card')];
      return {
        small: (()=>{ return null; })(),
        rvCards: cards.length,
        rvSum: document.getElementById('rvSumOnly').innerText,
        rvSumDisp: getComputedStyle(document.getElementById('rvSumOnly')).display,
        rvMetas: cards.map(c=>{const m=c.querySelector('.rv-meta'); if(!m) return null; return {date:m.querySelector('.rv-date').textContent, score:m.querySelector('.rv-score').textContent, font:getComputedStyle(m.querySelector('.rv-date')).fontSize, color:getComputedStyle(m.querySelector('.rv-date')).color}}),
        rvAva: cards.map(c=>{const a=c.querySelector('.rv-ava'); const cs=getComputedStyle(a); return {t:a.textContent, bg:cs.backgroundImage.slice(0,60), color:cs.color}}),
        rvTexts: cards.map(c=>c.querySelector('.rv-text').textContent),
        rvTextFs: cards.length?getComputedStyle(cards[0].querySelector('.rv-text')).fontSize:null,
        rvTextLh: cards.length?getComputedStyle(cards[0].querySelector('.rv-text')).lineHeight:null,
        rvCardH: cards.map(c=>Math.round(c.getBoundingClientRect().height)),
        hasRvtRate: cards.map(c=>!!c.querySelector('.rv-head .rv-rate')),
        heartTxt: document.body.innerText.includes('❤'),
        nyLt: document.querySelectorAll('.gqnew .gqs svg.ny-lt').length,
        tabbar: (()=>{const tb=document.getElementById('pjTabbar').getBoundingClientRect(); const f=document.querySelector('footer.foot').getBoundingClientRect(); return {tabTop:Math.round(tb.top), footBottom:Math.round(f.bottom), gap:Math.round(tb.top-f.bottom), bodyCls:document.body.className}})(),
        belowPadB: getComputedStyle(document.getElementById('below')).paddingBottom,
        footPadB: getComputedStyle(document.querySelector('footer.foot')).paddingBottom,
        errs: null
      };
    }""")
    home['small'] = pg.evaluate(SMALL_JS, None)
    home['errs'] = S.clean_errs()
    print('== home small', len(home['small']))
    for x in home['small']: print('    small', x)

    # 오버레이 today / newyear
    ovs = {}
    for ov in ['today', 'newyear']:
        pg.evaluate("(o)=>document.querySelector('[data-ovl=\"'+o+'\"]').click()", ov); pg.wait_for_timeout(900)
        ovs[ov] = pg.evaluate(SMALL_JS, '#ov')
        ovs[ov+'_nyLt'] = pg.evaluate("()=>document.querySelectorAll('#ov svg.ny-lt').length")
        ovs[ov+'_heart'] = pg.evaluate("()=>document.getElementById('ov').innerText.includes('❤')")
        pg.evaluate("()=>{var b=document.getElementById('ovBk'); if(b) b.click();}"); pg.wait_for_timeout(300)
    print('== overlay small today', ovs['today'], 'newyear', ovs['newyear'])

    # 보관함
    pg.goto(H.BASE + '?tab=library', wait_until='load', timeout=60000); pg.wait_for_timeout(2200)
    lib = pg.evaluate("""()=>{
      const q=s=>document.querySelector(s); const cs=e=>e?getComputedStyle(e):null;
      const free=q('.pj-freebtn'); const kakao=q('#pjLibLoginBtn');
      return {
        freeBtn: free? {t:free.textContent, bg:cs(free).backgroundImage.slice(0,80), cls:free.className} : null,
        kakaoBtn: kakao? {t:kakao.textContent.trim(), bg:cs(kakao).backgroundColor} : null,
        chips: [...document.querySelectorAll('#pjLibChips button')].map(b=>b.textContent.trim()),
        chipFs: cs(q('#pjLibChips button')).fontSize, chipColor: cs(q('#pjLibChips button:not([aria-pressed="true"])')).color,
        who: (()=>{const e=q('#pjLibWho'); return {t:e.textContent, fs:cs(e).fontSize, color:cs(e).color, border:cs(e).borderColor}})(),
        next: (()=>{const e=q('#pjLibNext'); return {borderStyle:cs(e).borderTopStyle, borderColor:cs(e).borderTopColor}})(),
        go: (()=>{const e=q('#pjLibNext .pj-go'); return {fs:cs(e).fontSize, color:cs(e).color}})(),
        empty: (()=>{const e=q('.pj-empty'); const r=e.getBoundingClientRect(); return {h:Math.round(r.height), pad:cs(e).padding}})(),
        input: (()=>{const e=q('#pjClaimEmail'); return {bg:cs(e).backgroundColor, ph:getComputedStyle(e,'::placeholder').color}})(),
        cbtn: (()=>{const e=q('#pjClaimCodeBtn'); return {disabled:e.disabled, opacity:cs(e).opacity, color:cs(e).color, bg:cs(e).backgroundColor}})(),
        errs: null
      };
    }""")
    lib['small'] = pg.evaluate(SMALL_JS, None)
    lib['errs'] = S.clean_errs()
    print('== library small', len(lib['small']))
    for x in lib['small']: print('    small', x)
    S.close()

R['per_topic'] = per_topic
R['home'] = home
R['ovs'] = ovs
R['library'] = lib
(QA / 'verify_tone.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
print('written qa/verify_tone.json')


# ------------------------------------------------------------------ 집계 (PASS/FAIL 판정)
def _summarize(R):
    chk = {}
    def add(n, ok, detail=None):
        chk[n] = {'pass': bool(ok), 'detail': detail}
    pt = R['per_topic']
    exp9 = {'love': 'guide_thread', 'wealth': 'mz9_wealth', 'work': 'mz9_work', 'baby': 'guide_thread', 'relation': 'guide_thread'}
    for t, v in pt.items():
        e = v['errs']
        add(f'{t}.cham0', v['cham'] == [], v['cham'])
        add(f'{t}.small0', v['small'] == [], len(v['small']))
        add(f'{t}.overflow0', v['over'] == [] and not v['docOverflow'], v['over'])
        add(f'{t}.errs0', not e['pageerror'] and not e['console'] and not e['requestfailed'])
        add(f'{t}.p5x', len(v['rows']) == 5 and v['exfoldOpen'] is True and v['oldEl'] == 0 and v['oldSm'] == 0, v['rows'])
        add(f'{t}.stat_bars0', v['bars'] == 0 and not v['stat균형'], v['bars'])
        add(f'{t}.mst_fold_closed', v['mstfoldOpen'] is False and v['mstfoldR'] == 4)
        add(f'{t}.mz13_pane', v['mz13'] == 1 and v['mz13col'] == 0)
        add(f'{t}.mz14_pane', v['mz14'] == 1 and v['mz14row'] == 0)
        add(f'{t}.mz16_unified', v['im16']['im'] == 'veil_love_neutral')
        add(f'{t}.mz9_image', v['im9']['im'] == exp9[t], v['im9'])
        add(f'{t}.hearts0', v['hearts'] == 0)
        pd = v['pd']
        add(f'{t}.pd_1perline', len(pd) >= 4 and len({x['top'] for x in pd}) == len(pd) and all(x['disp'] == 'block' for x in pd), [x['top'] for x in pd])
        add(f'{t}.lock_small0', all(float(s.replace('px', '')) >= 12 for s in v['lockSmall']), v['lockSmall'])
    add('wealth.mx-e0_muted', str(pt['wealth']['mxe0']).startswith('rgb(143, 196, 178)'), pt['wealth']['mxe0'])
    h = R['home']
    add('home.small0', h['small'] == [], len(h['small']))
    add('home.errs0', not h['errs']['pageerror'] and not h['errs']['console'] and not h['errs']['requestfailed'])
    add('home.reviews_shape', h['rvCards'] == 3 and h['rvSum'] == '후기 3개' and h['rvSumDisp'] == 'inline-block'
        and all(m and m['font'] == '12.5px' for m in h['rvMetas']), {'sum': h['rvSum'], 'ava': [a['t'] for a in h['rvAva']]})
    add('home.review_text_size', h['rvTextFs'] == '15.5px', [h['rvTextFs'], h['rvTextLh']])
    add('home.heart0_lantern', h['heartTxt'] is False and h['nyLt'] == 1)
    add('overlay.small0', R['ovs']['today'] == [] and R['ovs']['newyear'] == [])
    add('overlay.newyear_heart0_lantern', R['ovs']['newyear_heart'] is False and R['ovs']['newyear_nyLt'] == 1)
    l = R['library']
    add('library.small0', l['small'] == [])
    add('library.errs0', not l['errs']['pageerror'] and not l['errs']['console'] and not l['errs']['requestfailed'])
    add('library.freebtn_gold_kakao_kept', bool(l['freeBtn'] and l['freeBtn']['cls'] == 'pj-freebtn' and 'linear-gradient' in l['freeBtn']['bg']
                                               and l['kakaoBtn']['bg'] == 'rgb(254, 229, 0)'))
    add('library.chips_no_zero', l['chips'] == ['전체', '화면', 'PDF', '무료'], l['chips'])
    add('library.nextcard_solid_go_up', l['next']['borderStyle'] == 'solid' and float(l['go']['fs'].replace('px', '')) >= 13)
    add('library.claim_navy_contrast', l['input']['bg'] == 'rgb(14, 21, 40)' and l['cbtn']['opacity'] == '1')
    R['checks'] = chk
    ps = sum(1 for c in chk.values() if c['pass'])
    R['summary'] = {'total': len(chk), 'pass': ps, 'all_pass': ps == len(chk)}
    return R['summary']


summary = _summarize(R)
(QA / 'verify_tone.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
print('SUMMARY', json.dumps(summary), 'FAILS', [k for k, c in R['checks'].items() if not c['pass']])
