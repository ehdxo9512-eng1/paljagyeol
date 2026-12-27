# -*- coding: utf-8 -*-
"""v5_quick_pick 390×844 무결제 검증 (로컬 사본 서빙 · 라이브 무변경 · GET 프록시만).

검사:
 ① 상태 23가지(연애4·직업6·임신3·재물6·관계4) 탭 → 260ms 자동 다음(2단계) 이동
 ② 기타(5주제) → 멈춤(1단계 유지 · 기타 입력칸 열림/포커스) · 빈 다음=오류 · 기타 입력 후 다음 → 2단계
 ③ 모바일(coarse pointer) 고민 입력칸 #xw 자동 포커스 0 — 자동 이동 직후 · 예시 칩 클릭 후에도 0
 ④ 뒤로 가기: 2단계 → #bk → 1단계(상태 유지) → 다른 상태 재선택 자동 이동 → #bk → 1단계 → #bk → 이전 화면
 ⑤ 콘솔/페이지 에러 0 · 가로 넘침 0
 + 참고: 데스크톱(fine pointer)에서는 기존처럼 자동 포커스 동작하는지(게이트 확인) · 5주제 결과까지 회귀
"""
import json
import os
import sys
import time
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from harness import serve, H  # noqa

OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
HTML_NAME = os.environ.get('TONE_HTML', 'index_tone_v1.html')
QA_SUFFIX = os.environ.get('QA_SUFFIX', '')
serve((OUT / HTML_NAME).read_bytes(), overrides={
    '/reviews_section.css': (OUT / 'reviews_section.css').read_bytes(),
    '/reviews_section.js': (OUT / 'reviews_section.js').read_bytes(),
    '/mongsil_library.css': (OUT / 'mongsil_library.css').read_bytes(),
    '/mongsil_library.js': (OUT / 'mongsil_library.js').read_bytes(),
})
H.start_server = lambda: None   # harness 가 이미 띄움 (사본 서빙)
W = H.W
QA = OUT / 'qa'
CAP = QA / 'captures_v5_reg'
CAP.mkdir(parents=True, exist_ok=True)
RESULT = {'at_kst': time.strftime('%Y-%m-%d %H:%M:%S'), 'viewport': '390x844 (is_mobile=True, has_touch=True → pointer:coarse)',
          'target': HTML_NAME + ' (visual-tone 사본) + 4 asset overrides, assets proxied read-only from live',
          'base': H.BASE}

# 23 non-etc states across 5 topics
STATES = [
    ('love', 'solo'), ('love', 'date'), ('love', 'back'), ('love', 'married'),
    ('work', 'prep'), ('work', 'move'), ('work', 'free'), ('work', 'student'), ('work', 'biz'), ('work', 'rest'),
    ('baby', 'wait'), ('baby', 'ivf'), ('baby', 'preg'),
    ('wealth', 'salary'), ('wealth', 'side'), ('wealth', 'biz'), ('wealth', 'asset'), ('wealth', 'leave'), ('wealth', 'rest'),
    ('relation', 'family'), ('relation', 'work'), ('relation', 'friend'), ('relation', 'group'),
]
TOPICS = ['love', 'work', 'baby', 'wealth', 'relation']

ST_JS = r"""() => {
  const g=id=>document.getElementById(id);
  const vis=e=>{ if(!e) return false; const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') return false; const r=e.getBoundingClientRect(); return r.width>0&&r.height>0; };
  const h1=g('hq1'), h2=g('hq2'), xw=g('xw'), ae=document.activeElement;
  const btns=[...document.querySelectorAll('#xa button[data-k]')];
  const stepEl=g('step');
  let stepOver=null;
  if(stepEl){ stepOver = stepEl.scrollWidth > stepEl.clientWidth + 1; }
  return {
    coarse: matchMedia('(pointer:coarse)').matches,
    hq1: vis(h1), hq2: vis(h2), hqn: g('hqn')?g('hqn').textContent:null,
    pressed: btns.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k),
    pressedCount: btns.filter(b=>b.getAttribute('aria-pressed')==='true').length,
    activeId: ae?ae.id:null, activeTag: ae?ae.tagName:null, activeIsXw: !!(ae&&ae.id==='xw'),
    focusLog: (window.__fLog||[]).slice(),
    xetcWrapHidden: g('xetcwrap')?g('xetcwrap').hidden:null,
    xetcVisible: vis(g('xetc')), xetcValue: g('xetc')?g('xetc').value:null,
    chips: [...document.querySelectorAll('#xq button')].map(b=>b.textContent.trim()),
    erShown: (()=>{const e=stepEl?stepEl.querySelector('.er'):null; return !!(e&&!e.hidden&&e.textContent.trim());})(),
    erText: (()=>{const e=stepEl?stepEl.querySelector('.er'):null; return e?e.textContent.trim():null;})(),
    xwValue: xw?xw.value:null,
    xwFocused: !!(xw&&document.activeElement===xw),
    scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
    bodyScrollW: document.body.scrollWidth, stepOver: stepOver,
    docOverflow: document.documentElement.scrollWidth > innerWidth + 1,
    bkVisible: (()=>{const b=g('bk'); if(!b) return null; const cs=getComputedStyle(b); return cs.visibility!=='hidden' && cs.display!=='none';})(),
    q1: (g('q1')||{}).value||'',
  };
}"""

RESULT_JS = r"""() => {
  const g=id=>document.getElementById(id);
  const r=g('result');
  const pjaf=document.querySelector('#strip .pjaf');
  const vis=e=>{ if(!e) return false; const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden') return false; const b=e.getBoundingClientRect(); return b.width>0&&b.height>0; };
  return {
    resultShown: !!(r && !r.hidden && r.getClientRects().length>0),
    pjafExists: !!pjaf, pjafVisible: vis(pjaf),
    q1: (g('q1')||{}).value||'',
    heading: pjaf?((pjaf.querySelector('h2')||{}).innerText||'').replace(/\s+/g,' ').trim():null,
    scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
    docOverflow: document.documentElement.scrollWidth > innerWidth + 1,
  };
}"""


def snap_errors(S, before):
    out = S.clean_errs()
    return {'pageerror': out['pageerror'][before[0]:], 'console': out['console'][before[1]:],
            'console_resource_fail_count': out['console_resource_fail_count'] - before[2],
            'requestfailed': out['requestfailed'][before[3]:]}


def err_marks(S):
    e = S.errs
    cons = S.clean_errs()
    return [len(e['pageerror']), len(cons['console']), cons['console_resource_fail_count'], len(e['requestfailed'])]


def no_errs(e):
    return not e['pageerror'] and not e['console'] and not e['requestfailed']


def install_focus_log(pg):
    pg.evaluate("""()=>{ window.__fLog=[]; if(!window.__fLogHook){ window.__fLogHook=true;
      document.addEventListener('focusin', e=>{ try{ if(e.target && e.target.id==='xw') window.__fLog.push('xw@'+Math.round(performance.now())); }catch(_){} }, true); } }""")


def main():
    H.start_server()
    RESULT['states'] = []

    with H.sync_playwright() as pw:
        # ================= ① 23 states auto-advance + ③ no auto-focus =================
        S = H.Session(pw)
        pg = S.page
        for topic, stk in STATES:
            H.goto_hq(pg, topic, session=S)
            install_focus_log(pg)
            mk = err_marks(S)
            pre = pg.evaluate(ST_JS)
            pg.locator(f'#xa button[data-k="{stk}"]').click()
            pg.wait_for_timeout(650)
            d = pg.evaluate(ST_JS)
            e = snap_errors(S, mk)
            ok = bool(pre['hq1'] and not pre['hq2'] and not pre['pressed']
                      and d['hq2'] and not d['hq1'] and d['hqn'] == '2'
                      and d['pressed'] == [stk] and not d['activeIsXw'] and d['focusLog'] == []
                      and not d['docOverflow'] and not d['stepOver']
                      and no_errs(e))
            RESULT['states'].append({'topic': topic, 'status': stk, 'coarse': d['coarse'],
                                     'pre_hq1': pre['hq1'], 'pre_hq2': pre['hq2'], 'pre_pressed': pre['pressed'],
                                     'hq1': d['hq1'], 'hq2': d['hq2'], 'hqn': d['hqn'], 'pressed': d['pressed'],
                                     'activeId': d['activeId'], 'activeTag': d['activeTag'], 'focusLog': d['focusLog'],
                                     'xwFocused': d['xwFocused'], 'chips': d['chips'],
                                     'scrollW': d['scrollW'], 'innerW': d['innerW'], 'stepOver': d['stepOver'],
                                     'errors': e, 'pass': ok})
            print('STATE', topic, stk, 'pass=', ok, '| hqn', d['hqn'], '| pressed', d['pressed'],
                  '| active', d['activeId'], '| focusLog', d['focusLog'], '| chips', len(d['chips']), flush=True)

        # ================= ② 기타: 멈춤 =================
        RESULT['etc'] = []
        for topic in TOPICS:
            H.goto_hq(pg, topic, session=S)
            install_focus_log(pg)
            mk = err_marks(S)
            pg.locator('#xa button[data-k="etc"]').click()
            pg.wait_for_timeout(650)
            stay = pg.evaluate(ST_JS)
            # 빈 채로 다음 → 오류 문구
            pg.locator('#hnext1').click()
            pg.wait_for_timeout(250)
            empty = pg.evaluate(ST_JS)
            # 기타 입력 후 다음 → 2단계
            pg.fill('#xetc', '아직 정리 중인 상황이에요')
            pg.wait_for_timeout(150)
            pg.locator('#hnext1').click()
            pg.wait_for_timeout(550)
            after = pg.evaluate(ST_JS)
            e = snap_errors(S, mk)
            ok = bool(stay['hq1'] and not stay['hq2'] and stay['hqn'] == '1' and stay['pressed'] == ['etc']
                      and stay['xetcWrapHidden'] is False and stay['xetcVisible']
                      and stay['activeId'] == 'xetc'
                      and empty['erShown'] and '적어' in (empty['erText'] or '') and empty['hq1'] and not empty['hq2']
                      and after['hq2'] and not after['hq1'] and after['hqn'] == '2' and after['pressed'] == ['etc']
                      and not after['activeIsXw'] and after['focusLog'] == []
                      and not stay['docOverflow'] and not after['docOverflow'] and no_errs(e))
            RESULT['etc'].append({'topic': topic, 'stay': {'hq1': stay['hq1'], 'hq2': stay['hq2'], 'hqn': stay['hqn'],
                                                           'pressed': stay['pressed'], 'xetcWrapHidden': stay['xetcWrapHidden'],
                                                           'xetcVisible': stay['xetcVisible'], 'activeId': stay['activeId'],
                                                           'focusLog': stay['focusLog']},
                                  'empty_next': {'erShown': empty['erShown'], 'erText': empty['erText'], 'hq1': empty['hq1'], 'hq2': empty['hq2']},
                                  'after_text_next': {'hq1': after['hq1'], 'hq2': after['hq2'], 'hqn': after['hqn'],
                                                      'pressed': after['pressed'], 'activeId': after['activeId'], 'focusLog': after['focusLog']},
                                  'errors': e, 'pass': ok})
            print('ETC', topic, 'pass=', ok, '| stay', stay['hq1'], stay['hq2'], stay['activeId'],
                  '| er', repr(empty['erText']), '| after', after['hq2'], after['hqn'], after['activeId'], flush=True)

        # ================= ③b 예시 칩 클릭 후 포커스 0 =================
        H.goto_hq(pg, 'love', session=S)
        install_focus_log(pg)
        mk = err_marks(S)
        pg.locator('#xa button[data-k="solo"]').click()
        pg.wait_for_timeout(650)
        chips = pg.evaluate("()=>[...document.querySelectorAll('#xq button')].map(b=>b.textContent.trim())")
        pg.locator('#xq button').first.click()
        pg.wait_for_timeout(350)
        c1 = pg.evaluate(ST_JS)
        pg.evaluate("()=>{try{document.activeElement.blur();}catch(e){}}")
        pg.locator('#xq button').nth(1).click()
        pg.wait_for_timeout(350)
        c2 = pg.evaluate(ST_JS)
        pg.screenshot(path=str(CAP / 'chip_click_mobile_390.png'))
        e = snap_errors(S, mk)
        chip_ok = bool(c1['xwValue'] == chips[0] and c2['xwValue'] == chips[1]
                       and not c1['activeIsXw'] and not c2['activeIsXw']
                       and c1['focusLog'] == [] and c2['focusLog'] == []
                       and not c1['docOverflow'] and not c2['docOverflow'] and no_errs(e))
        RESULT['chip_click'] = {'chips': chips, 'after_chip1': {'xwValue': c1['xwValue'], 'activeId': c1['activeId'],
                                                                'activeTag': c1['activeTag'], 'focusLog': c1['focusLog'], 'xwFocused': c1['xwFocused']},
                                'after_chip2': {'xwValue': c2['xwValue'], 'activeId': c2['activeId'],
                                                'activeTag': c2['activeTag'], 'focusLog': c2['focusLog'], 'xwFocused': c2['xwFocused']},
                                'errors': e, 'pass': chip_ok}
        print('CHIP focus pass=', chip_ok, '| c1', c1['activeId'], c1['focusLog'], '| c2', c2['activeId'], c2['focusLog'], flush=True)

        # ================= ④ 뒤로 가기 =================
        H.goto_hq(pg, 'love', session=S)
        install_focus_log(pg)
        mk = err_marks(S)
        pg.locator('#xa button[data-k="solo"]').click()
        pg.wait_for_timeout(650)
        s2 = pg.evaluate(ST_JS)
        bk_vis_step2 = s2['bkVisible']
        # 1차 뒤로 → 1단계 (상태 유지)
        pg.locator('#bk').click()
        pg.wait_for_timeout(350)
        b1 = pg.evaluate(ST_JS)
        # 다른 상태 선택 → 다시 자동 2단계
        pg.locator('#xa button[data-k="date"]').click()
        pg.wait_for_timeout(650)
        b2 = pg.evaluate(ST_JS)
        # 뒤로 → 1단계 → 같은 상태 한 번 더(토글 아웃 · 자동이동 안 함) 기록
        pg.locator('#bk').click()
        pg.wait_for_timeout(350)
        b3 = pg.evaluate(ST_JS)
        pg.locator('#xa button[data-k="date"]').click()
        pg.wait_for_timeout(650)
        b3_toggle = pg.evaluate(ST_JS)
        # 다시 date 선택(온) → 2단계 → 뒤로 → 뒤로(이전 화면)
        if not b3_toggle['hq2']:
            pg.locator('#xa button[data-k="date"]').click()
            pg.wait_for_timeout(650)
        b4 = pg.evaluate(ST_JS)
        pg.locator('#bk').click()
        pg.wait_for_timeout(350)
        b5 = pg.evaluate(ST_JS)
        pg.locator('#bk').click()
        pg.wait_for_timeout(500)
        prev = pg.evaluate("()=>({hq1: !!document.getElementById('hq1'), hq2: !!document.getElementById('hq2'), xy: (()=>{const e=document.getElementById('xy'); if(!e) return null; const r=e.getBoundingClientRect(); return r.width>0&&r.height>0;})(), hqBack: typeof window.__hqBack, scrollW: document.documentElement.scrollWidth, innerW: innerWidth})")
        pg.screenshot(path=str(CAP / 'back_prev_step_390.png'))
        e = snap_errors(S, mk)
        back_ok = bool(s2['hq2'] and bk_vis_step2
                       and b1['hq1'] and not b1['hq2'] and b1['hqn'] == '1' and b1['pressed'] == ['solo']
                       and b2['hq2'] and not b2['hq1'] and b2['hqn'] == '2' and b2['pressed'] == ['date']
                       and b3['hq1'] and not b3['hq2'] and b3['pressed'] == ['date']
                       and b4['hq2']
                       and b5['hq1'] and not b5['hq2']
                       and prev['hq1'] is False and prev['xy'] is True and prev['hqBack'] == 'object'
                       and not prev['scrollW'] > prev['innerW'] and no_errs(e))
        RESULT['back'] = {
            'bk_visible_step2': bk_vis_step2,
            'after_first_back': {'hq1': b1['hq1'], 'hq2': b1['hq2'], 'hqn': b1['hqn'], 'pressed': b1['pressed']},
            'reselect_other_state': {'hq1': b2['hq1'], 'hq2': b2['hq2'], 'hqn': b2['hqn'], 'pressed': b2['pressed']},
            'back_again': {'hq1': b3['hq1'], 'hq2': b3['hq2'], 'pressed': b3['pressed']},
            'same_state_retap_observation': {'hq1': b3_toggle['hq1'], 'hq2': b3_toggle['hq2'], 'pressed': b3_toggle['pressed']},
            'reselect_date_again': {'hq2': b4['hq2'], 'pressed': b4['pressed']},
            'back_to_step1_before_exit': {'hq1': b5['hq1'], 'hq2': b5['hq2']},
            'prev_step': prev,
            'errors': e, 'pass': back_ok}
        print('BACK pass=', back_ok, '| b1', b1['hqn'], b1['pressed'], '| b2', b2['hqn'], '| toggle', b3_toggle['hqn'], b3_toggle['pressed'],
              '| prev', prev, flush=True)

        # ================= 5주제 결과까지 회귀 (자동이동 후 칩 → 결과) =================
        RESULT['flows'] = []
        for topic, stk in [('love', 'solo'), ('work', 'prep'), ('baby', 'wait'), ('wealth', 'salary'), ('relation', 'family')]:
            H.goto_hq(pg, topic, session=S)
            mk = err_marks(S)
            pg.locator(f'#xa button[data-k="{stk}"]').click()
            pg.wait_for_selector('#hq2:not([hidden])', timeout=5000)
            pg.wait_for_timeout(450)
            chip_txt = pg.evaluate("()=>{const b=document.querySelector('#xq button'); return b?b.textContent.trim():null;}")
            pg.locator('#xq button').first.click()
            pg.wait_for_timeout(250)
            pg.locator('#hq2 [data-go]').click()
            pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden;}", timeout=30000)
            pg.wait_for_timeout(700)
            d = pg.evaluate(RESULT_JS)
            e = snap_errors(S, mk)
            ok = bool(d['resultShown'] and d['pjafExists'] and d['pjafVisible'] and d['q1'] == chip_txt
                      and not d['docOverflow'] and no_errs(e))
            if topic == 'love':
                pg.screenshot(path=str(CAP / 'result_love_solo_390.png'))
            RESULT['flows'].append({'topic': topic, 'status': stk, 'chip': chip_txt, **d, 'errors': e, 'pass': ok})
            print('FLOW', topic, stk, 'pass=', ok, '| q1', repr(d['q1']), '| pjaf', d['pjafExists'], d['pjafVisible'], flush=True)
        S.close()

        # ================= 참고: 데스크톱(fine pointer) 게이트 =================
        SD = H.Session(pw, mobile=False)
        pd = SD.page
        H.goto_hq(pd, 'love', session=SD)
        install_focus_log(pd)
        mk = err_marks(SD)
        pd.locator('#xa button[data-k="solo"]').click()
        pd.wait_for_timeout(700)
        d1 = pd.evaluate(ST_JS)
        pd.locator('#xq button').first.click()
        pd.wait_for_timeout(300)
        d2 = pd.evaluate(ST_JS)
        ed = snap_errors(SD, mk)
        desktop_ok = bool(d1['coarse'] is False and d1['hq2'] and d1['activeIsXw'] and 'xw@' in ' '.join(d1['focusLog'])
                          and d2['activeIsXw'] and no_errs(ed))
        RESULT['desktop_pointer_fine'] = {'coarse': d1['coarse'], 'hq2': d1['hq2'],
                                           'after_advance_activeId': d1['activeId'], 'after_advance_focusLog': d1['focusLog'],
                                           'after_chip_activeId': d2['activeId'], 'errors': ed, 'pass': desktop_ok,
                                           'note': 'fine pointer(데스크톱) 게이트 확인용 — 기존처럼 자동 포커스 동작'}
        print('DESKTOP gate pass=', desktop_ok, '| coarse', d1['coarse'], '| active', d1['activeId'], d1['focusLog'], '| chip active', d2['activeId'], flush=True)
        SD.close()

    # ---- 집계 ----
    st_pass = sum(1 for c in RESULT['states'] if c['pass'])
    etc_pass = sum(1 for c in RESULT['etc'] if c['pass'])
    fl_pass = sum(1 for c in RESULT['flows'] if c['pass'])
    RESULT['summary'] = {
        'states_total': len(RESULT['states']), 'states_pass': st_pass,
        'etc_total': len(RESULT['etc']), 'etc_pass': etc_pass,
        'chip_click_pass': RESULT['chip_click']['pass'],
        'back_pass': RESULT['back']['pass'],
        'flows_total': len(RESULT['flows']), 'flows_pass': fl_pass,
        'desktop_gate_pass': RESULT['desktop_pointer_fine']['pass'],
        'asset_requests': len(H._ASSET_LOG),
        'asset_non200': [a for a in H._ASSET_LOG if a['status'] not in (200, 204)][:20],
        'ev_local_204_count': sum(1 for a in H._ASSET_LOG if a['src'] == 'local-204'),
    }
    RESULT['all_pass'] = bool(st_pass == len(STATES) and etc_pass == len(TOPICS) and RESULT['chip_click']['pass']
                              and RESULT['back']['pass'] and fl_pass == 5 and not RESULT['summary']['asset_non200'])
    (QA / ('v5_regression_after%s.json' % QA_SUFFIX)).write_text(json.dumps(RESULT, ensure_ascii=False, indent=1), encoding='utf-8')
    print('SUMMARY', json.dumps(RESULT['summary'], ensure_ascii=False)[:1500])
    print('ALL_PASS', RESULT['all_pass'])


if __name__ == '__main__':
    main()
