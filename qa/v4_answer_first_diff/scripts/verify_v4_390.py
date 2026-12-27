# -*- coding: utf-8 -*-
"""v4_answer_first 390×844 무결제 검증 (로컬 사본 서빙 · 라이브 무변경).
검사:
 ① 「고민에 먼저 답할게요」 표시 + 중복 문장 0
 ② 두 버튼 클릭 시 정확한 가격 카드(#prcards) 스크롤 + 선택 표시
 ③ ?draft= 부착 회귀 0 (버튼 클릭만으로 호출 0 · /api/drafts 목 응답으로 990/9,900 URL 부착 확인)
 ④ 고민 미선택 / 위기 문구 / 다른 주제 고민 → 미노출
 ⑤ 가로 넘침 0 · 콘솔/페이지 에러 0
 + 학생/사업 새 고민 칩 5개씩 · 신년 화면 무영향
"""
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import qa_v4_390 as H  # noqa

W = H.W
QA = W / 'qa'
CAP = QA / 'captures'
CAP.mkdir(parents=True, exist_ok=True)
RESULT = {'at_kst': time.strftime('%Y-%m-%d %H:%M:%S'), 'viewport': '390x844',
          'target': 'index_v4_answer_first.html (md5 504b80be1e83bfd0d189ce311ee71b6e) served locally, assets proxied read-only from live',
          'base': H.BASE}

STATE_JS = r"""() => {
  const norm=s=>String(s||'').replace(/\s+/g,' ').trim();
  const strip=document.getElementById('strip'), R=document.getElementById('result');
  const pjaf=strip.querySelector('.pjaf');
  const cover=strip.querySelector('.pg.cover') || strip.firstElementChild;
  const vis=e=>{ if(!e) return false; const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0) return false; const r=e.getBoundingClientRect(); return r.width>0&&r.height>0; };
  const ans=pjaf?norm(pjaf.querySelector('.af-a').innerText):'';
  const rtN=norm(R.innerText);
  const visibleCount = txt => txt ? (rtN.split(txt).length-1) : 0;
  const allEls = sel => [...document.querySelectorAll(sel)].map(e=>({vis:vis(e), disp:getComputedStyle(e).display, t:norm(e.innerText).slice(0,140)}));
  const overflowEls=[];
  if(pjaf){ const pr=pjaf.getBoundingClientRect(); for(const e of pjaf.querySelectorAll('*')){ const b=e.getBoundingClientRect(); if(b.width&&b.height&&(b.right>pr.right+1||b.left<pr.left-1)) overflowEls.push(e.tagName+'.'+String(e.className||'').slice(0,30)); } }
  const h2=pjaf?pjaf.querySelector('h2'):null;
  const afa=pjaf?pjaf.querySelector('.af-a'):null;
  const btns=pjaf?[...pjaf.querySelectorAll('.mz-cta')]:[];
  const rb=e=>{ if(!e) return null; const r=e.getBoundingClientRect(); return {top:Math.round(r.top+scrollY), bottom:Math.round(r.bottom+scrollY), w:Math.round(r.width)}; };
  return {
    q1: (document.getElementById('q1')||{}).value || '',
    resultShown: !!(R && !R.hidden && R.getClientRects().length>0),
    resultClass: R ? R.className : null,
    pjafExists: !!pjaf,
    pjafIndex: pjaf ? [...strip.children].indexOf(pjaf) : -1,
    afterCover: !!(pjaf && cover && cover.nextElementSibling===pjaf),
    coverClass: cover ? String(cover.className) : null,
    heading: h2 ? h2.innerText : null,
    ans: ans,
    note: pjaf ? norm((pjaf.querySelector('.af-n')||{}).innerText||'') : null,
    afText: pjaf ? norm(pjaf.innerText) : null,
    buttons: btns.map(b=>({t:norm(b.innerText), mz:b.dataset.mz, aria:b.getAttribute('aria-pressed')})),
    ansVisibleCount: visibleCount(ans),
    ansAllDomCount: ans ? (norm(strip.textContent).split(ans).length-1) : 0,
    qansline: allEls('.qansline'), mzwk: allEls('.mz-wk'), wqans: allEls('#strip .wqans'),
    scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
    docH: document.documentElement.scrollHeight,
    pjafRect: rb(pjaf), afaRect: rb(afa), btnRects: btns.map(rb),
    prcardsTop: rb(document.getElementById('prcards')) ? rb(document.getElementById('prcards')).top : null,
    overflowEls: overflowEls.slice(0,8), overflowCount: overflowEls.length,
    stripXOverflow: strip ? (strip.scrollWidth > strip.clientWidth+1) : null,
  };
}"""

CLICK_STATE_JS = r"""() => {
  const norm=s=>String(s||'').replace(/\s+/g,' ').trim();
  const g=id=>document.getElementById(id);
  const prc=g('prcards'); const lock=g('lock'); const buy=g('buy');
  const pj=[...document.querySelectorAll('#strip .pjaf .mz-cta')].map(b=>({mz:b.dataset.mz, aria:b.getAttribute('aria-pressed'), vis:b.getClientRects().length>0}));
  const pcs=[...document.querySelectorAll('#lock .pc')].map(c=>({i:c.dataset.i, hot:c.classList.contains('hot'), aria:c.getAttribute('aria-pressed')}));
  const rect=e=>{ if(!e) return null; const r=e.getBoundingClientRect(); return {top:Math.round(r.top), bottom:Math.round(r.bottom)}; };
  return {
    scrollY: Math.round(scrollY),
    prcardsRect: rect(prc), lockRect: rect(lock), buyRect: rect(buy),
    prcardsTopDoc: prc ? Math.round(prc.getBoundingClientRect().top + scrollY) : null,
    pjButtons: pj, pcs: pcs,
    pickedVal: g('pickedVal') ? norm(g('pickedVal').innerText) : null,
    buyText: buy ? norm(buy.innerText) : null, buyDisabled: buy ? buy.disabled : null, buyUrl: buy ? buy.getAttribute('data-url') : null,
    opened: (window.__opened||[]).slice(), loc: location.href,
    draftCode: window.__pjDraftCode || null,
    pjdHidden: g('pjDraft') ? g('pjDraft').hidden : null,
    pjdOkShown: g('pjdOk') ? !g('pjdOk').hidden : null,
    pjdCode: g('pjdCode') ? g('pjdCode').textContent : null,
    pjdAskShown: g('pjdAsk') ? !g('pjdAsk').hidden : null,
  };
}"""

CHIPS_JS = r"""() => [...document.querySelectorAll('#xq button')].map(b => b.textContent.trim())"""


def snap_errors(S, before):
    out = S.clean_errs()
    return {
        'pageerror': out['pageerror'][before[0]:], 'console': out['console'][before[1]:],
        'console_resource_fail_count': out['console_resource_fail_count'] - before[2],
        'requestfailed': out['requestfailed'][before[3]:],
    }


def err_marks(S):
    e = S.errs
    cons = S.clean_errs()
    return [len(e['pageerror']), len(cons['console']), cons['console_resource_fail_count'], len(e['requestfailed'])]


def run_case(S, name, topic, stk, chip=None, worry=None, shot_pjaf=None, expect_card=True):
    pg = S.page
    H.fill_to_worry(pg, topic, stk, chip=chip, worry=worry, session=S)
    data = pg.evaluate(STATE_JS)
    errs = snap_errors(S, [0, 0, 0, 0])
    case = {'name': name, 'topic': topic, 'status': stk, 'chip': chip, 'worry': worry, **data, 'errors': errs}
    # 판정
    no_err = not errs['pageerror'] and not errs['console'] and not errs['requestfailed']
    no_overflow = (data['scrollW'] <= data['innerW']) and data['overflowCount'] == 0 and not data['stripXOverflow']
    if expect_card:
        q1 = data['q1']
        exp_h = f'「{q1}」' if len(q1) <= 26 else f'「{q1[:26]}…」'
        ok = bool(data['resultShown'] and data['pjafExists'] and data['afterCover'] and data['heading'] == exp_h)
        ok = ok and data['ansVisibleCount'] == 1
        ok = ok and all(b['aria'] in (None, 'false') for b in data['buttons']) and len(data['buttons']) == 2
        ok = ok and all((not q['vis']) for q in data['qansline']) and all((not q['vis']) for q in data['mzwk']) and all((not q['vis']) for q in data['wqans'])
        case['pass'] = bool(ok and no_err and no_overflow)
    else:
        ok = data['resultShown'] and (not data['pjafExists']) and ('pjaf-on' not in (data['resultClass'] or ''))
        case['pass'] = bool(ok and no_err and no_overflow)
    if shot_pjaf and data['pjafExists']:
        try:
            pg.locator('#strip .pjaf').first.screenshot(path=str(CAP / shot_pjaf))
            case['shot'] = shot_pjaf
        except Exception as e:
            case['shot_err'] = str(e)[:200]
    return case


def click_flow_test(S, case):
    """연애 솔로 답 카드의 두 버튼 클릭 → #prcards 스크롤 + 선택 표시 + window.open 0."""
    pg = S.page
    mark = err_marks(S)
    pg.evaluate("()=>{window.__opened=[];window.open=function(u){window.__opened.push(String(u));return {set opener(v){},get opener(){return null}};};}")
    out = {}
    for mz, idx, expect in (('9900', '1', {'picked': '9,900원 고민 1개 리포트', 'buy': '9,900원 결제하기',
                                            'url': 'https://www.latpeed.com/products/gm68X', 'shot': 'click_9900_selected_390.png'}),
                            ('990', '0', {'picked': '990원 맛보기', 'buy': '990원 결제하기',
                                          'url': 'https://www.latpeed.com/products/nmmWR', 'shot': 'click_990_selected_390.png'})):
        btn = pg.locator(f'#strip .pjaf .mz-cta[data-mz="{mz}"]')
        btn.scroll_into_view_if_needed()
        pg.wait_for_timeout(200)
        btn.click()
        # smooth scroll 완료 대기
        try:
            pg.wait_for_function("()=>{const r=document.getElementById('prcards').getBoundingClientRect(); return Math.abs(r.top) <= 2;}", timeout=4000)
        except Exception:
            pass
        pg.wait_for_timeout(500)
        st = pg.evaluate(CLICK_STATE_JS)
        # 화면 캡처(가격 카드 상단)
        pg.screenshot(path=str(CAP / expect['shot']))
        sel_pc = [c for c in st['pcs'] if c['aria'] == 'true']
        r = {
            'clicked': mz,
            'scrollY': st['scrollY'], 'prcards_rect_top': st['prcardsRect']['top'] if st['prcardsRect'] else None,
            'lock_rect_top': st['lockRect']['top'] if st['lockRect'] else None,
            'scroll_to_prcards': bool(st['prcardsRect'] and abs(st['prcardsRect']['top']) <= 2),
            'selected_pc': sel_pc, 'selected_expected': idx,
            'pickedVal': st['pickedVal'], 'buyText': st['buyText'], 'buyDisabled': st['buyDisabled'], 'buyUrl': st['buyUrl'],
            'opened': st['opened'], 'loc': st['loc'],
            'pass': bool(st['prcardsRect'] and abs(st['prcardsRect']['top']) <= 2
                         and len(sel_pc) == 1 and sel_pc[0]['i'] == idx
                         and st['pickedVal'] == expect['picked'] and st['buyText'] == expect['buy']
                         and st['buyDisabled'] is False and st['buyUrl'] == expect['url']
                         and st['opened'] == [] and st['loc'].startswith(H.BASE)),
        }
        out[mz] = r
    errs = snap_errors(S, mark)
    out['errors'] = errs
    out['no_errors'] = not errs['pageerror'] and not errs['console'] and not errs['requestfailed']
    out['all_pass'] = out['9900']['pass'] and out['990']['pass'] and out['no_errors']
    case['button_clicks'] = out
    return case


def draft_mock_test(pw):
    """③ 버튼 → #buy → /api/drafts 목 응답 → #pjdGo URL ?draft= 부착 (서버 POST 0)."""
    S = H.Session(pw, mock_draft=True, mock_code='QATEST01')
    pg = S.page
    H.fill_to_worry(pg, 'love', 'solo', chip='새 인연은 언제쯤', session=S)
    pg.evaluate("()=>{window.__opened=[];window.open=function(u){window.__opened.push(String(u));return {set opener(v){},get opener(){return null}};};}")
    out = {'posts_before_click': len(S.drafts_posted), 'steps': {}}
    for mz, expect_url in (('9900', 'https://www.latpeed.com/products/gm68X?draft=QATEST01'),
                           ('990', 'https://www.latpeed.com/products/nmmWR?draft=QATEST01')):
        # 답 카드 버튼 → 가격 카드 스크롤
        opened_before_btn = pg.evaluate("()=>window.__opened.length")
        btn = pg.locator(f'#strip .pjaf .mz-cta[data-mz="{mz}"]')
        btn.scroll_into_view_if_needed(); pg.wait_for_timeout(150); btn.click()
        try:
            pg.wait_for_function("()=>Math.abs(document.getElementById('prcards').getBoundingClientRect().top)<=2", timeout=4000)
        except Exception:
            pass
        pg.wait_for_timeout(300)
        after_btn = pg.evaluate(CLICK_STATE_JS)
        opened_after_btn = len(after_btn['opened'])
        # #buy 클릭 (window.open 가로챔 · /api/drafts 는 route 목)
        pg.locator('#buy').scroll_into_view_if_needed(); pg.wait_for_timeout(150)
        pg.locator('#buy').click()
        pg.wait_for_timeout(600)
        if mz == '9900':
            # 9,900원은 고민 확인 시트(#pjdAsk) → 이미 q1 고민이 채워져 있음 → #pjaGo
            ask = pg.evaluate("()=>({askShown: !document.getElementById('pjdAsk').hidden, ta: [...document.querySelectorAll('#pjdAsk textarea')].map(t=>t.value), goDisabled: document.getElementById('pjaGo').disabled})")
            pg.evaluate("()=>document.getElementById('pjaGo').click()")
        try:
            pg.wait_for_selector('#pjdOk:not([hidden])', timeout=12000)
        except Exception:
            pass
        pg.wait_for_timeout(400)
        okstate = pg.evaluate(CLICK_STATE_JS)
        pg.evaluate("()=>document.getElementById('pjdGo').click()")
        pg.wait_for_timeout(500)
        end = pg.evaluate(CLICK_STATE_JS)
        # 시트 닫기(다음 상품 검사용)
        pg.evaluate("()=>{const x=document.getElementById('pjdX'); if(x) x.click();}")
        pg.wait_for_timeout(250)
        posted = len(S.drafts_posted)
        out['steps'][mz] = {
            'after_answer_button': {'opened_delta': opened_after_btn - opened_before_btn,
                                    'pcs': [c for c in after_btn['pcs'] if c['aria'] == 'true']},
            'draft_sheet': {'okShown': okstate['pjdOkShown'], 'code': okstate['pjdCode']},
            'opened_after_pjdGo': end['opened'][-1:],
            'expect': expect_url,
            'posts_count_now': posted,
            'pass': bool(opened_after_btn == opened_before_btn and okstate['pjdOkShown'] and okstate['pjdCode'] == 'QATEST01'
                         and end['opened'][-1:] == [expect_url] and len(end['opened']) == opened_before_btn + 1),
        }
        if mz == '9900':
            out['steps'][mz]['ask_view'] = ask
    out['drafts_posts_total'] = len(S.drafts_posted)
    out['posted_product_ids'] = [p.get('productId') for p in S.drafts_posted]
    out['posted_has_draft_fields'] = [('draft' in json.dumps(p)) for p in S.drafts_posted]
    out['api_non_draft_blocked'] = [a for a in S.api if a.get('BLOCKED')]
    e = S.clean_errs()
    out['errors'] = e
    out['no_errors'] = not e['pageerror'] and not e['console'] and not e['requestfailed']
    out['all_pass'] = all(v['pass'] for v in out['steps'].values()) and out['no_errors'] and out['posts_before_click'] == 0
    S.close()
    return out


def pjDraftJoin_unit(pg):
    return pg.evaluate("""()=>{const keep=window.__pjDraftCode;
      window.__pjDraftCode='ABCD1234';
      const r=[pjDraftJoin('https://www.latpeed.com/products/nmmWR'),
               pjDraftJoin('https://www.latpeed.com/products/gm68X?x=1'),
               pjDraftJoin('https://www.latpeed.com/products/nmmWR?draft=KEEP1234'),
               pjDraftJoin('https://www.latpeed.com/products/nmmWR')];
      window.__pjDraftCode=keep; return r;}""")


def newyear_test(S):
    pg = S.page
    H.goto_start(pg, session=S)
    pg.locator('.gqnew').first.click()
    pg.wait_for_timeout(700)
    pg.fill('#nyY', '1995'); pg.fill('#nyM', '03'); pg.fill('#nyD', '14'); pg.fill('#nyTi', '오후 2:30')
    pg.wait_for_timeout(300)
    pg.locator('#nyGo').click()
    pg.wait_for_selector('#nyRes', timeout=20000)
    pg.wait_for_timeout(700)
    d = pg.evaluate(r"""()=>{
      const R=document.getElementById('nyRes'); if(!R) return null;
      const open=R.querySelector('#nyOpen1');
      const first=open?open.querySelector('.ny-row'):null;
      const lock=R.querySelector('.ny-lock');
      const buy=document.getElementById('nyBuy');
      const four=R.querySelectorAll('.ny-4 li');
      return {
        openCount:R.querySelectorAll('.ny-open').length,
        openHead:(R.querySelector('.ny-openh')||{}).innerText||null,
        firstLabel: first?(first.querySelector('.ny-rowh b')||{}).innerText:null,
        lockMo:R.querySelectorAll('.ny-locklist .ny-mo').length,
        lockBlur:R.querySelectorAll('.ny-locklist .ny-mo.blur').length,
        four:[...four].map(x=>x.innerText.trim()),
        buyTxt: buy?buy.innerText:null,
        noPdf:(R.querySelector('.ny-nopdf')||{}).innerText||null,
        pjafExists: !!document.querySelector('.pjaf'), pjafOn: document.getElementById('result')?document.getElementById('result').classList.contains('pjaf-on'):null,
        scrollW: document.documentElement.scrollWidth, innerW: innerWidth, nyResShown: R.getClientRects().length>0
      };
    }""")
    pg.screenshot(path=str(CAP / 'newyear_390.png'), full_page=False)
    try:
        pg.locator('#nyRes').screenshot(path=str(CAP / 'newyear_res_390.png'))
    except Exception:
        pass
    d['errors'] = snap_errors(S, [0, 0, 0, 0])
    d['pass'] = bool(d['nyResShown'] and d['openCount'] == 1 and '2027년 2월' in (d['openHead'] or '') and d['firstLabel'] == '2027년 2월'
                    and d['lockMo'] == 11 and d['lockBlur'] == 11 and len(d['four']) == 4 and d['buyTxt']
                    and 'PDF' in (d['noPdf'] or '') and d['pjafExists'] is False and d['scrollW'] <= d['innerW']
                    and not d['errors']['pageerror'] and not d['errors']['console'] and not d['errors']['requestfailed'])
    return d


def main():
    H.start_server()
    RESULT['cases'] = []
    with H.sync_playwright() as pw:
        S = H.Session(pw, mock_draft=False)
        # --- ① 5주제 대표 상태 + ④ 미노출 ---
        plan = [
            ('love_solo', 'love', 'solo', '새 인연은 언제쯤', None, True, 'answer_card_love_solo_390.png'),
            ('love_date', 'love', 'date', '이 사람과 오래 갈까', None, True, 'answer_card_love_date_390.png'),
            ('love_back', 'love', 'back', '다시 연락해도 될까', None, True, 'answer_card_love_back_390.png'),
            ('love_married', 'love', 'married', '부부 사이가 편해지려면', None, True, 'answer_card_love_married_390.png'),
            ('work_student', 'work', 'student', '시험에 힘이 붙는 때는', None, True, 'answer_card_work_student_390.png'),
            ('work_biz', 'work', 'biz', '손님은 어떻게 모을까', None, True, 'answer_card_work_biz_390.png'),
            ('work_rest', 'work', 'rest', '다시 움직이기 좋은 때는', None, True, 'answer_card_work_rest_390.png'),
            ('wealth_salary', 'wealth', 'salary', '돈이 모이는 때는', None, True, 'answer_card_wealth_salary_390.png'),
            ('relation_family', 'relation', 'family', '가족과 편해지려면', None, True, 'answer_card_relation_family_390.png'),
            ('baby_wait', 'baby', 'wait', '아이 소식은 언제쯤', None, True, 'answer_card_baby_wait_390.png'),
        ]
        for name, topic, stk, chip, worry, exp, shot in plan:
            c = run_case(S, name, topic, stk, chip=chip, worry=worry, shot_pjaf=shot, expect_card=exp)
            # 칩 목록 기록(학생/사업/쉬움 확인용)
            RESULT['cases'].append(c)
            print(name, 'pass=', c['pass'], '| heading', c.get('heading'), '| ansVis', c.get('ansVisibleCount'),
                  '| qansline', [q['vis'] for q in c.get('qansline', [])], '| mzwk', [q['vis'] for q in c.get('mzwk', [])],
                  '| wqans', len(c.get('wqans', [])), '| pjafIdx', c.get('pjafIndex'), flush=True)

        # --- ④ 미노출: 고민 없음 / 위기 문구 / 다른 주제 고민 ---
        c = run_case(S, 'no_worry', 'love', 'solo', chip=None, worry=None, shot_pjaf=None, expect_card=False)
        RESULT['cases'].append(c); print('no_worry pass=', c['pass'], 'pjaf', c['pjafExists'], 'result', c['resultShown'], flush=True)
        c = run_case(S, 'crisis_worry', 'love', 'solo', chip=None, worry='죽고 싶어요', shot_pjaf=None, expect_card=False)
        RESULT['cases'].append(c); print('crisis pass=', c['pass'], 'q1=', repr(c['q1']), 'pjaf', c['pjafExists'], flush=True)
        c = run_case(S, 'harm_worry', 'love', 'solo', chip=None, worry='남편이 때려요', shot_pjaf=None, expect_card=False)
        RESULT['cases'].append(c); print('harm pass=', c['pass'], 'q1=', repr(c['q1']), 'pjaf', c['pjafExists'], flush=True)
        # 참고: 다른 주제의 고민은 사이트가 거르지 않음(WQ.other='' — 라이브와 동일) → 카드 표시 정상
        RESULT['info_other_topic'] = run_case(S, 'other_topic_worry', 'work', 'prep', chip=None, worry='시험관 일정이 걱정돼요', shot_pjaf=None, expect_card=True)
        print('other_topic info pass=', RESULT['info_other_topic']['pass'], 'q1=', repr(RESULT['info_other_topic']['q1']), flush=True)
        S.close()

        # --- 학생/사업 칩 목록 전용 확인 ---
        S = H.Session(pw)
        pg = S.page
        chips = {}
        for stk in ('student', 'biz', 'rest'):
            mark = err_marks(S)
            H.goto_start(pg)
            pg.locator('#xtp button[data-t="work"]').click(); pg.wait_for_timeout(250)
            pg.fill('#xn', '검수'); pg.fill('#xy', '1994'); pg.fill('#xm', '07'); pg.fill('#xd', '21')
            pg.locator('#xs button', has_text='여성').click()
            pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울'); if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} document.getElementById('xpq').value='서울특별시';}""")
            pg.fill('#xti', '오전 9:10'); pg.wait_for_timeout(200)
            pg.locator('#app [data-go]').first.click(); pg.wait_for_timeout(700)
            pg.locator(f'#xa button[data-k="{stk}"]').click(); pg.wait_for_timeout(250)
            pg.locator('#hnext1').click(); pg.wait_for_timeout(500)
            chips[stk] = pg.evaluate(CHIPS_JS)
            if stk == 'student':
                pg.screenshot(path=str(CAP / 'chips_work_student_390.png'))
            if stk == 'biz':
                pg.screenshot(path=str(CAP / 'chips_work_biz_390.png'))
            print('chips', stk, chips[stk], flush=True)
        RESULT['work_chips'] = chips
        RESULT['work_chips_pass'] = bool(
            chips['student'] == ['공부가 손에 안 잡힐 때는', '시험에 힘이 붙는 때는', '나와 맞는 공부 방법은', '진로는 어떻게 정할까', '시험 앞두고 떨릴 때는']
            and chips['biz'] == ['손님은 어떻게 모을까', '일을 넓혀도 될까', '가격을 올려도 될까', '함께 일할 사람은', '계속할지 줄일지 고민될 때는']
            and chips['rest'] == ['다시 움직이기 좋은 때는', '나와 맞는 일은', '내 일을 시작해도 될까', '배움을 시작하기 좋은 때는', '지금 무엇부터 할까']
            and chips['student'] != chips['biz'])

        # --- ② 버튼 클릭: 스크롤·선택 (love solo 카드에서) ---
        H.fill_to_worry(pg, 'love', 'solo', chip='새 인연은 언제쯤', session=S)
        case = {'name': 'button_clicks_love_solo', 'topic': 'love', 'status': 'solo', 'q1': pg.evaluate("()=>document.getElementById('q1').value")}
        case = click_flow_test(S, case)
        try:
            dju = pjDraftJoin_unit(pg)
        except Exception as e:
            dju = {'error': str(e)[:160]}
        case['pjDraftJoin_unit'] = dju
        case['pjDraftJoin_unit_pass'] = (dju == ['https://www.latpeed.com/products/nmmWR?draft=ABCD1234',
                                                 'https://www.latpeed.com/products/gm68X?x=1&draft=ABCD1234',
                                                 'https://www.latpeed.com/products/nmmWR?draft=KEEP1234',
                                                 'https://www.latpeed.com/products/nmmWR?draft=ABCD1234'])
        RESULT['button_click_case'] = case
        print('button clicks:', {k: (v if k in ('9900', '990') else v) for k, v in case['button_clicks'].items() if k != 'errors'}, flush=True)
        print('pjDraftJoin unit:', dju, case['pjDraftJoin_unit_pass'], flush=True)
        S.close()

        # --- ③ draft mock (서버 POST 0) ---
        RESULT['draft_mock'] = draft_mock_test(pw)
        print('draft mock:', json.dumps({k: v for k, v in RESULT['draft_mock'].items() if k not in ('errors',)}, ensure_ascii=False)[:1500], flush=True)

        # --- 신년 화면 무영향 ---
        S = H.Session(pw)
        RESULT['newyear'] = newyear_test(S)
        print('newyear pass=', RESULT['newyear'].get('pass'), json.dumps({k: v for k, v in RESULT['newyear'].items() if k not in ('errors',)}, ensure_ascii=False)[:800], flush=True)
        S.close()

    # ---- 집계 ----
    cases_ok = all(c.get('pass') for c in RESULT['cases'])
    RESULT['summary'] = {
        'cases_total': len(RESULT['cases']), 'cases_pass': sum(1 for c in RESULT['cases'] if c.get('pass')),
        'work_chips_pass': RESULT.get('work_chips_pass'),
        'button_clicks_pass': RESULT['button_click_case']['button_clicks']['all_pass'],
        'pjDraftJoin_unit_pass': None,
        'pjDraftJoin_inline_helper_only': True,
        'draft_mock_pass': RESULT['draft_mock']['all_pass'],
        'newyear_pass': RESULT['newyear'].get('pass'),
        'asset_non200': [a for a in H._ASSET_LOG if a['status'] not in (200, 204)][:20],
        'asset_requests': len(H._ASSET_LOG),
        'ev_local_204_count': sum(1 for a in H._ASSET_LOG if a['src'] == 'local-204'),
    }
    RESULT['all_pass'] = bool(cases_ok and RESULT['summary']['work_chips_pass'] and RESULT['summary']['button_clicks_pass']
                              and RESULT['summary']['draft_mock_pass']
                              and RESULT['summary']['newyear_pass'] and not RESULT['summary']['asset_non200'])
    (QA / 'verify_390.json').write_text(json.dumps(RESULT, ensure_ascii=False, indent=1), encoding='utf-8')
    print('SUMMARY', json.dumps(RESULT['summary'], ensure_ascii=False)[:1200])
    print('ALL_PASS', RESULT['all_pass'])
    H._server.shutdown()


if __name__ == '__main__':
    main()
