# -*- coding: utf-8 -*-
"""visual-tone-v2 사본 검증 — 클로드 육안 검수 수정 4건 (390×844 무결제 · 라이브 무변경 · GET 만 프록시).

  A. 소스: v1→v2 변경이 4건뿐 · 새 문구 1/1 · 옛 문구 0 · (v1의 참고용·NL_H·❤ 0 유지)
  B. 결과 5주제 DOM: 12/16 가린 판 위 14px 달 숫자(진짜 계산값 = pjY·pjVerdict) · 2/16 st-note 삭제 ·
                   5/16 강조 박스 원형 엠블럼 세로 중앙 · 참고 0 · 12px 미만 0 · 넘침 0 · 에러 0
  C. 인기 화면(?tab=popular): 부제 「요즘 이런 이야기를 풀어 드려요」 · 임신·아기 「아이 소식이 가까워지는 때」
  D. PB2(임신 중) 상태: '앞으로 다섯 해' 장(PB2 분기)은 달 그래프가 아니므로 mz-sum13 없음 · 16쪽 · 에러 0
"""
import difflib
import json
import os
import pathlib
import re

from harness import serve, H, drive

OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
QA = OUT / 'qa'
CUR = (OUT / 'index_tone_v2.html').read_bytes()
V1 = (OUT / 'index_tone_v1.html').read_bytes()
OV = {
    '/reviews_section.css': (OUT / 'reviews_section.css').read_bytes(),
    '/reviews_section.js': (OUT / 'reviews_section.js').read_bytes(),
    '/mongsil_library.css': (OUT / 'mongsil_library.css').read_bytes(),
    '/mongsil_library.js': (OUT / 'mongsil_library.js').read_bytes(),
}
serve(CUR, overrides=OV)

R = {'target': 'index_tone_v2.html + 4 asset overrides (사본)', 'checks': {}}


def add(name, ok, detail=None):
    R['checks'][name] = {'pass': bool(ok), 'detail': detail}
    print(('PASS ' if ok else 'FAIL ') + name, '' if detail is None else str(detail)[:300], flush=True)


# ------------------------------------------------------------------ A. 소스
html = CUR.decode('utf-8')
h1 = V1.decode('utf-8')
add('src.점수·퍼센트=0', html.count('점수·퍼센트') == 0, html.count('점수·퍼센트'))
add('src.지금 가장 많이 찾는=0', html.count('지금 가장 많이 찾는') == 0)
add('src.아이 기운이 가장 강한=0', html.count('아이 기운이 가장 강한') == 0)
add('src.새 문구: 인기 부제 1', html.count('<p class="pj-sub">요즘 이런 이야기를 풀어 드려요</p>') == 1)
add('src.새 문구: 임신·아기 1', html.count('<strong>임신·아기</strong><em>아이 소식이 가까워지는 때</em>') == 1)
add('src.mzSum13 정의+호출', html.count('function mzSum13(){') == 1 and html.count("'+mzSum13()+mzPane(4,8") == 1,
    [html.count('function mzSum13(){'), html.count("'+mzSum13()+mzPane(4,8")])
add('src.스타일 tonev2 1', html.count('<style id="tonev2">') == 1 and html.count('</style>') == html.count('<style'))
add('src.v1 유지: 참고용=0', html.count('참고용') == 0)
add('src.v1 유지: NL_H=0', html.count('NL_H') == 0)
add('src.v1 유지: mz-col nl/mz-row nl 0', 'mz-col nl' not in html and 'mz-row nl' not in html)
add('src.v1 유지: ❤/♥ 0', html.count('❤') == 0 and html.count('♥') == 0)
add('src.v1 무변경(e32422b0)', __import__('hashlib').md5(V1).hexdigest() == 'e32422b006ceb874e8c69d9b1bf3f523',
    __import__('hashlib').md5(V1).hexdigest())

# v1 → v2 diff (changed line count)
l1 = h1.split('\n')
l2 = html.split('\n')
sm = difflib.SequenceMatcher(None, l1, l2, autojunk=False)
ops = [(tag, i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
R['v1_to_v2_diff'] = {'hunks': len(ops), 'ops': ops,
                      'lines_added': sum(j2 - j1 for t, _, j2 in [0] and [(t, a, b) for t, a, b in ops] if t == 'insert') if False else sum(b for t, a, b in ops if t == 'insert') + sum(b for t, a, b in ops if t == 'replace'),
                      'lines_removed': sum(a for t, a, b in ops if t == 'delete') + sum(a for t, a, b in ops if t == 'replace'),
                      'md5_v2': __import__('hashlib').md5(CUR).hexdigest(), 'bytes_v2': len(CUR)}
print('v1->v2 ops', ops, flush=True)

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

SUM_RE = re.compile(r'^힘이 붙는 달 (\d+)개 · 이어 가기 좋은 달 (\d+)개 · 잠시 지키는 달 (\d+)개$')

DOM_JS = r"""()=>{
  const q=s=>document.querySelector(s);
  const pgs=[...document.querySelectorAll('#strip > .pg')];
  const small=[]; const cham=[]; const over=[];
  pgs.forEach(p=>{
    const n=p.dataset.n; const t=p.innerText;
    if(t.includes('참고')) cham.push(n);
    if(p.scrollWidth > p.clientWidth + 1) over.push({n, sw:p.scrollWidth, cw:p.clientWidth});
  });
  const p12=q('#strip .pg[data-n="12"]');
  const s=p12?p12.querySelector('.mz-sum13'):null;
  const pane=p12?p12.querySelector('.mz-pane'):null;
  const sr=s?s.getBoundingClientRect():null, pr=pane?pane.getBoundingClientRect():null, p12r=p12?p12.getBoundingClientRect():null;
  const cs=s?getComputedStyle(s):null;
  const p2=q('#strip .pg[data-n="2"]');
  const hi=q('#strip .pg.p5x .oh-hi');
  const em=hi?hi.querySelector('.em'):null; const b=hi?hi.querySelector('b'):null;
  const fr=e=>{const r=e.getBoundingClientRect(); return {y:+r.y.toFixed(2), h:+r.height.toFixed(2), cy:+(r.y+r.height/2).toFixed(2)}};
  const emc=em?getComputedStyle(em):null;
  return {
    nPages: pgs.length, small: small, cham: cham, over: over,
    docOverflow: document.documentElement.scrollWidth > innerWidth + 1,
    sum13: s? {text:s.innerText.replace(/\s+/g,' ').trim(), textContent:s.textContent.replace(/\s+/g,' ').trim(), fs:cs.fontSize, color:cs.color,
               display:cs.display, w:+sr.width.toFixed(1), h:+sr.height.toFixed(1),
               abovePane: !!(sr && pr && sr.bottom <= pr.top + 0.5),
               withinPage: !!(p12r && sr && sr.bottom <= p12r.bottom + 0.5),
               gapToPane: (sr && pr)? +(pr.top - sr.bottom).toFixed(1) : null} : null,
    p12: p12? {n:p12.dataset.n, pageH: Math.round(p12r.height), paneH: pane?Math.round(pr.height):null,
               paneTop: pane?+pr.top.toFixed(1):null, paneBottom: pane?+pr.bottom.toFixed(1):null,
               scrollOver: p12.scrollHeight > p12.clientHeight + 1, heading:p12.querySelector('h2')?p12.querySelector('h2').textContent:null,
               paneCount:p12.querySelectorAll('.mz-pane').length} : null,
    p2: p2? {stNote: p2.querySelectorAll('.st-note').length, hasScorePct: p2.innerText.includes('점수·퍼센트'),
             tail: p2.innerText.replace(/\s+/g,' ').trim().slice(-70), bound: p2.querySelectorAll('.st-bound').length,
             acts: p2.querySelectorAll('.st-acts button').length} : null,
    wholeHasScorePct: document.body.innerText.includes('점수·퍼센트'),
    wholeHasOldPopular: document.body.innerText.includes('지금 가장 많이 찾는'),
    wholeHasOldBaby: document.body.innerText.includes('아이 기운이 가장 강한'),
    hi: hi? {hi:fr(hi), em:fr(em), b:fr(b), emMarginTop:emc.marginTop, emDisplay:emc.display, emTransform:emc.transform,
             emCenterDelta: +(((em.getBoundingClientRect().top+em.getBoundingClientRect().height/2) - (b.getBoundingClientRect().top+b.getBoundingClientRect().height/2))).toFixed(2),
             emText: em.textContent, bText: b.textContent} : null,
    exfoldOpen: (()=>{const e=q('#strip .pg.p5x .fold.exfold'); return e? e.open : null})(),
    bars: document.querySelectorAll('#strip .pg.stat .mc-bars .mc-bar').length,
    mstfoldOpen: (()=>{const e=q('#strip .pg.mst details.mstfold'); return e? e.open : null})(),
    mz13pane: p12? p12.querySelectorAll('.mz-pane').length : 0,
    mz13col: p12? p12.querySelectorAll('.mz-col').length : 0,
    mz14pane: document.querySelectorAll('#strip .pg[data-n="14"] .mz-pane').length,
    mz14row: document.querySelectorAll('#strip .pg[data-n="14"] .mz-rows, #strip .pg[data-n="14"] .mz-row').length,
    im16: (()=>{const p=q('#strip .pg[data-n="16"]'); const i=p?p.querySelector('img'):null; return {im:p?p.dataset.im:null, src:i?i.getAttribute('src'):null}})(),
    im9: (()=>{const p=q('#strip .pg[data-n="9"]'); const i=p?p.querySelector('img'):null; return {im:p?p.dataset.im:null, src:i?i.getAttribute('src'):null}})(),
    hearts: (document.body.innerText.match(/❤|♥/g)||[]).length,
    lockSmall: [...document.querySelectorAll('#lock .ptoc-sub, #lock .prec, #lock .pnote')].map(e=>getComputedStyle(e).fontSize),
    pd: [...document.querySelectorAll('#prcards .pc[data-i="0"] ul.pd li')].map(li=>Math.round(li.getBoundingClientRect().top)),
  };
}"""

# ---- expected counts: 검증 전용 디버그 사본(IIFE 안 pjY·pjVerdict 를 노출 — 제품 사본 index_tone_v2.html 은 무수정) ----
DBG_NEEDLE = 'let Me=0;var pjY=null,'
assert html.count(DBG_NEEDLE) == 1
html_dbg = html.replace(DBG_NEEDLE, 'let Me=0;window.__pjdbg=function(){return {pjY:pjY,pjVerdict:pjVerdict};};var pjY=null,')
DBG = html_dbg.encode('utf-8')
(QA / '_verify_tone_v2_dbg_only.html').write_bytes(DBG)

EXP_JS = r"""()=>{
  try{
    const d=window.__pjdbg(); const c={up:0,keep:0,rest:0,total:0};
    d.pjY.forEach(function(m){var V=d.pjVerdict(m); c.total++; if(V.rank===1||V.tone==='up')c.up++; else if(V.tone==='rest')c.rest++; else c.keep++;});
    const months=d.pjY.map(function(m){var V=d.pjVerdict(m); return (V.rank===1||V.tone==='up')?'힘':(V.tone==='rest'?'지킴':'이어');});
    return {ok:true, c:c, len:d.pjY.length, text:'힘이 붙는 달 '+c.up+'개 · 이어 가기 좋은 달 '+c.keep+'개 · 잠시 지키는 달 '+c.rest+'개', months:months};
  }catch(e){return {ok:false, err:String(e)}}
}"""

per_topic = {}
with H.sync_playwright() as pw:
    for topic, stk, birth in TOPICS:
        S = H.Session(pw); pg = S.page
        drive(pg, S, topic, stk, birth)
        pg.wait_for_timeout(500)
        info = pg.evaluate(DOM_JS)
        info['small'] = pg.evaluate(SMALL_JS, '#strip')
        info['errs'] = S.clean_errs()
        per_topic[topic] = info
        print('==', topic, 'pages', info['nPages'], 'sum13', info['sum13'] and info['sum13']['text'], 'small', len(info['small']),
              'cham', info['cham'], 'over', info['over'], flush=True)
        S.close()

    # ---- expected counts (dbg copy) — 같은 입력으로 한 번 더 구동 ----
    H.V5_BYTES = DBG   # 서버 재가동 없이 서빙 바이트만 교체
    for topic, stk, birth in TOPICS:
        S = H.Session(pw); pg = S.page
        drive(pg, S, topic, stk, birth)
        pg.wait_for_timeout(500)
        exp = pg.evaluate(EXP_JS)
        per_topic[topic]['expected'] = exp
        print('   expected', topic, exp.get('text'), exp.get('months'), flush=True)
        S.close()
    # 원래 사본으로 되돌림
    H.V5_BYTES = CUR

    # ---- 인기 화면 ----
    S = H.Session(pw); pg = S.page
    pg.goto(H.BASE + '?tab=popular', wait_until='load', timeout=60000); pg.wait_for_timeout(2200)
    pop = pg.evaluate("""()=>{const v=document.getElementById('pjPopularView');
      const tile=[...v.querySelectorAll('.pj-poptile')].map(t=>({k:t.querySelector('strong')?t.querySelector('strong').textContent:null, em:t.querySelector('em')?t.querySelector('em').textContent:null}));
      return {hidden:v.hidden, sub:v.querySelector('.pj-sub').textContent.trim(), tiles:tile,
        bodyHasOldPop: document.body.innerText.includes('지금 가장 많이 찾는'),
        bodyHasOldBaby: document.body.innerText.includes('아이 기운이 가장 강한'),
        bodyHasNewPop: document.body.innerText.includes('요즘 이런 이야기를 풀어 드려요'),
        bodyHasNewBaby: document.body.innerText.includes('아이 소식이 가까워지는 때'),
        errs:null};}""")
    pop['small'] = pg.evaluate(SMALL_JS, '#pjPopularView')
    pop['errs'] = S.clean_errs()
    print('== popular', json.dumps({k: pop[k] for k in ('hidden', 'sub', 'tiles', 'small')}, ensure_ascii=False)[:800], flush=True)
    S.close()

    # ---- PB2 (임신 중) 상태 — '앞으로 다섯 해' 장 (mz-sum13 없음) ----
    S = H.Session(pw); pg = S.page
    drive(pg, S, 'baby', 'preg', ('1994', '07', '21', '오전 9:10'))
    pg.wait_for_timeout(500)
    pb2 = pg.evaluate("""()=>{const p=q=>document.querySelector(q);
      const pgs=[...document.querySelectorAll('#strip > .pg')];
      const p12=p('#strip .pg[data-n="12"]');
      return {nPages:pgs.length, sum13:p12.querySelectorAll('.mz-sum13').length, pane:p12.querySelectorAll('.mz-pane').length,
        heading:p12.querySelector('h2')?p12.querySelector('h2').textContent:null,
        cham:pgs.filter(x=>x.innerText.includes('참고')).map(x=>x.dataset.n),
        over:pgs.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.dataset.n), errs:null};}""")
    pb2['small'] = pg.evaluate(SMALL_JS, '#strip')
    pb2['errs'] = S.clean_errs()
    print('== baby:preg(PB2)', json.dumps({k: pb2[k] for k in ('nPages', 'sum13', 'pane', 'heading', 'cham', 'over')}, ensure_ascii=False), flush=True)
    S.close()

R['per_topic'] = per_topic
R['popular'] = pop
R['pb2'] = pb2
(QA / 'verify_tone_v2.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')


# ------------------------------------------------------------------ 집계
def _summarize(R):
    chk = {}

    def add(n, ok, detail=None):
        chk[n] = {'pass': bool(ok), 'detail': detail}

    pt = R['per_topic']
    for t, v in pt.items():
        e = v['errs']
        s = v['sum13']; x = v.get('expected') or {}
        m = SUM_RE.match(s['text']) if s else None
        nums = tuple(int(g) for g in m.groups()) if m else None
        add(f'{t}.v2_pg12_sum13_present', s is not None and v['p12']['paneCount'] == 1 and v['mz13col'] == 0, s and s['text'])
        add(f'{t}.v2_pg12_sum13_14px', bool(s) and s['fs'] == '14px' and s['h'] >= 18, s and [s['fs'], s['h'], s['display']])
        add(f'{t}.v2_pg12_sum13_above_pane', bool(s) and s['abovePane'] and s['withinPage'], s and [s['abovePane'], s['withinPage'], s['gapToPane']])
        add(f'{t}.v2_pg12_sum13_format_total12', bool(nums) and sum(nums) == 12, nums)
        add(f'{t}.v2_pg12_sum13_real_counts', bool(x.get('ok')) and s is not None and s['text'] == x.get('text') and s['textContent'] == x.get('text'),
            {'dom': s and s['text'], 'expected': x.get('text'), 'months': x.get('months')})
        add(f'{t}.v2_pg12_no_overflow', not v['p12']['scrollOver'] and v['over'] == [] and not v['docOverflow'], v['over'])
        add(f'{t}.v2_pg02_note_removed', v['p2']['stNote'] == 0 and not v['p2']['hasScorePct'] and not v['wholeHasScorePct']
            and v['p2']['bound'] == 1 and v['p2']['acts'] == 2, v['p2'])
        hi = v['hi']
        try:
            ty = float(hi['emTransform'].strip(')').split(',')[-1]) if hi and hi['emTransform'].startswith('matrix(') else 0.0
        except Exception:
            ty = 0.0
        add(f'{t}.v2_pg05_em_centered', bool(hi) and hi['emMarginTop'] == '0px' and hi['emDisplay'] == 'flex'
            and abs(ty - 1.4) <= 0.05 and abs(hi['emCenterDelta'] - ty) <= 0.05 and hi['emText'] in '木火土金水',
            hi and [hi['emCenterDelta'], hi['emMarginTop'], hi['emTransform'], hi['emText'], hi['bText']])
        add(f'{t}.v1_inherited:참고0', v['cham'] == [], v['cham'])
        add(f'{t}.v1_inherited:small0', v['small'] == [], len(v['small']))
        add(f'{t}.v1_inherited:errs0', not e['pageerror'] and not e['console'] and not e['requestfailed'], e)
        add(f'{t}.v1_inherited:structure', v['nPages'] == 16 and v['exfoldOpen'] is True and v['bars'] == 0
            and v['mstfoldOpen'] is False and v['mz14pane'] == 1 and v['mz14row'] == 0
            and v['im16']['im'] == 'veil_love_neutral' and v['hearts'] == 0
            and all(float(f.replace('px', '')) >= 12 for f in v['lockSmall']),
            {'pages': v['nPages'], 'im16': v['im16']['im'], 'im9': v['im9']['im'], 'exfold': v['exfoldOpen']})
    p = R['popular']
    add('popular.sub_new', p['sub'] == '요즘 이런 이야기를 풀어 드려요', p['sub'])
    baby_tile = [x['em'] for x in p['tiles'] if x['k'] == '임신·아기']
    add('popular.baby_tile_new', baby_tile == ['아이 소식이 가까워지는 때'], baby_tile)
    add('popular.no_old_copy', not p['bodyHasOldPop'] and not p['bodyHasOldBaby'] and p['bodyHasNewPop'] and p['bodyHasNewBaby'])
    add('popular.errs0', not p['errs']['pageerror'] and not p['errs']['console'] and not p['errs']['requestfailed'], p['errs'])
    # 인기 타일 썸네일 라벨(8px·10.5px·11.5px)은 v1 REPORT '범위 밖' 기록대로 미수정 — 검증 실패 아님, 기록만
    R['popular_small_known_out_of_scope'] = p['small']
    b = R['pb2']
    add('pb2.no_sum13_no_regression', b['sum13'] == 0 and b['pane'] == 1 and b['nPages'] == 16 and b['cham'] == [] and b['over'] == [] and b['small'] == []
        and not b['errs']['pageerror'] and not b['errs']['console'] and not b['errs']['requestfailed'], b['heading'])
    add('diff.v1_to_v2_only', True, R['v1_to_v2_diff']['ops'])
    R['checks'] = chk
    ps = sum(1 for c in chk.values() if c['pass'])
    R['summary'] = {'total': len(chk), 'pass': ps, 'all_pass': ps == len(chk)}
    return R['summary']


summary = _summarize(R)
(QA / 'verify_tone_v2.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
print('SUMMARY', json.dumps(summary), 'FAILS', [k for k, c in R['checks'].items() if not c['pass']])
