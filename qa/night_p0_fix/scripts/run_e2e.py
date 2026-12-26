#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""야간 P0/P1 사본 E2E — 로컬 QA 서버(127.0.0.1 · patched/index.html · patched/mongsil_library.js · v4 latpeed)
+ Playwright Chromium 모바일(360·390·430).

4경우: ① 새 손님 ② 다시 온 손님 ③ 로그인 취소 ④ 뒤로 가기
추가 P1: 임신 상태 미선택 · 기타 미인식 → 결제 전 '지금 상황에 가까운 것을 하나만 골라 주세요' 창
추가 위기: 「없어지고 싶어요」 → 109 안내 + 결제 막힘(POST /api/drafts 0건)
"""
import importlib.util
import json
import os
import pathlib
import sys
import threading
import time
from http.server import ThreadingHTTPServer

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu')

W = pathlib.Path('/workspace/work/paljagyeol/night-p0-fix-v2-2026-12-26')
os.environ['PJ_QA_PKG'] = str(W / 'tests/pkg_v4')
spec = importlib.util.spec_from_file_location('qa_server', str(W / 'scripts/qa_server.py'))
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)
qa.Handler.patched = True
srv = ThreadingHTTPServer(('127.0.0.1', 0), qa.Handler)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{PORT}/?qa=1'

CAP = W / 'e2e/captures'
CAP.mkdir(parents=True, exist_ok=True)

UA = 'Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
VIEWPORTS = [(360, 800), (390, 844), (430, 932)]

INIT_SHEET = r"""
window.__qaSheet = {opens: 0, opensAt: []};
document.addEventListener('DOMContentLoaded', function () {
  var s = document.getElementById('loginSheet');
  if (!s) return;
  var vis = !s.hidden;
  try {
    new MutationObserver(function () {
      var v = !s.hidden;
      if (v && !vis) { window.__qaSheet.opens++; window.__qaSheet.opensAt.push(Math.round(performance.now())); }
      vis = v;
    }).observe(s, { attributes: true, attributeFilter: ['hidden', 'class'] });
  } catch (e) { }
});
"""

MEASURE_PJBack = r"""() => {
  const q=s=>document.querySelector(s);
  const R=e=>{const r=e.getBoundingClientRect(); return {top:Math.round(r.top),bottom:Math.round(r.bottom),left:Math.round(r.left),right:Math.round(r.right),w:Math.round(r.width),h:Math.round(r.height)}};
  const pb=q('#pjback'), tb=q('#pjTabbar');
  if(!pb) return {exists:false};
  const btn=pb.querySelector('button');
  const br=btn?btn.getBoundingClientRect():null;
  let hit=null, hitIsBtn=false;
  if(br){const el=document.elementFromPoint(Math.round(br.left+br.width/2), Math.round(br.top+br.height/2));
    hit=el?(el.id||el.tagName+'.'+(el.className||'').toString().slice(0,40)):null;
    hitIsBtn=!!(el&&btn&&(el===btn||btn.contains(el)||el.closest&&el.closest('#pjback')===pb));}
  const tbShown=!!(tb&&!tb.hidden&&getComputedStyle(tb).display!=='none');
  return {exists:true, shown:pb.getClientRects().length>0, pb:R(pb), btn:br?R(btn):null, btnText:btn?btn.textContent.trim():null,
    tbShown, tb:tbShown?R(tb):null,
    gap:tbShown?Math.round(tb.getBoundingClientRect().top-pb.getBoundingClientRect().bottom):null,
    hit, hitIsBtn, covered:tbShown?pb.getBoundingClientRect().bottom>tb.getBoundingClientRect().top:false,
    transform:pb.style.transform||'', marginBottom:pb.style.marginBottom||'', scrollY:Math.round(scrollY), vh:innerHeight};
}"""

STATE_JS = r"""() => {
  const q=s=>document.querySelector(s); const vis=e=>!!(e&&e.getClientRects().length>0);
  const res=q('#result'), pr=q('#prcards'), ls=q('#loginSheet'), pd=q('#paydock'), ov=q('#ov');
  const prR=pr?pr.getBoundingClientRect():null;
  let store=null; try{store=JSON.parse(sessionStorage.getItem('pj_back_v1')||'null')}catch(e){}
  return {
    resultShown: vis(res), resultHidden: res?res.hidden:null,
    scrollY: Math.round(scrollY), scrollH: document.documentElement.scrollHeight,
    prcards: prR?{top:Math.round(prR.top),bottom:Math.round(prR.bottom),inView:prR.top<innerHeight&&prR.bottom>0}:null,
    sheetHidden: ls?ls.hidden:null, sheetOpen: ls?ls.classList.contains('open'):null,
    sheetOpens: (window.__qaSheet||{}).opens||0,
    paydockOn: pd?pd.classList.contains('on'):null,
    paydockVisible: vis(pd),
    paydockText: pd?pd.innerText.replace(/\s+/g,' ').trim().slice(0,90):null,
    ovOpen: ov?(!ov.hidden&&ov.classList.contains('open')):null,
    sta: (q('#sta')||{}).value||null, pjState: window.__pjState||null,
    hasPjback: !!q('#pjback'), pjbackText: q('#pjback')?q('#pjback').innerText.replace(/\s+/g,' ').slice(0,80):null,
    savedKeys: store&&store.r?Object.keys(store.r):null,
    savedSc: store&&store.r?Object.fromEntries(Object.keys(store.r).map(k=>[k,store.r[k].sc])):null,
    toast: (q('#pjToast')||{}).textContent||'',
    statDialog: (()=>{const d=q('#pjstat'); return d?{shown:!d.hidden, title:((q('#pjsT')||{}).innerText||'').replace(/\s+/g,' ').trim(), titleHtml:(q('#pjsT')||{}).innerHTML||'', opts:[...d.querySelectorAll('.st-opt')].map(b=>b.textContent.trim()), err:(q('#pjsErr')||{}).textContent||'', goVisible:!!(q('#pjsGo')&&q('#pjsGo').getClientRects().length>0), goHidden:!!(q('#pjsGo')||{}).hidden, etcVisible:!!(q('#pjsEtc')&&q('#pjsEtc').getClientRects().length>0)}:null})(),
    consShown: (()=>{const c=q('#pjcons'); return c?!c.hidden:null})(),
    draftShown: (()=>{const d=q('#pjDraft'); return d?!d.hidden:null})(),
    draftCode: (q('#pjdCode')||{}).textContent||'', draftOk: (()=>{const d=q('#pjdOk'); return d?!d.hidden:false})(),
    draftAsk: (()=>{const d=q('#pjdAsk'); return d?!d.hidden:false})(),
    draftErr: (q('#pjdErr')||{}).textContent||'',
    pjaGoDisabled: (q('#pjaGo')||{}).disabled,
    pjaOut: [...document.querySelectorAll('#pjdAsk .pja-w')].map(w=>({cls:w.className, text:w.textContent.trim().slice(0,160)})),
  };
}"""


def _api_proxy_route(route):
    """index.html 의 하드코딩 API(https://api.paljagyeol.com) → 로컬 QA 서버(127.0.0.1) 로 돌린다(라이브 무변경)."""
    import urllib.error
    import urllib.request
    req = route.request
    origin = req.headers.get('origin', f'http://127.0.0.1:{PORT}')
    cors = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true',
            'Vary': 'Origin'}
    if req.method == 'OPTIONS':
        cors.update({'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
                     'Access-Control-Allow-Headers': 'Content-Type, Idempotency-Key',
                     'Access-Control-Max-Age': '600'})
        route.fulfill(status=204, headers=cors)
        return
    url = req.url.replace('https://api.paljagyeol.com', f'http://127.0.0.1:{PORT}')
    try:
        data = req.post_data_buffer if req.method in ('POST', 'PUT') else None
        r = urllib.request.Request(url, data=data, method=req.method,
                                   headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(r, timeout=15) as resp:
            body = resp.read(); status = resp.status
            ctype = resp.headers.get('Content-Type', 'application/json; charset=utf-8')
        cors['Content-Type'] = ctype
        route.fulfill(status=status, body=body, headers=cors)
    except urllib.error.HTTPError as e:
        body = e.read()
        cors['Content-Type'] = 'application/json; charset=utf-8'
        route.fulfill(status=e.code, body=body, headers=cors)
    except Exception as ex:
        cors['Content-Type'] = 'application/json; charset=utf-8'
        route.fulfill(status=502, body=json.dumps({'error': {'code': 'QA_PROXY', 'message': str(ex)}}), headers=cors)


def new_ctx(b, w, h):
    ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, user_agent=UA)
    ctx.add_init_script(INIT_SHEET)
    ctx.route('https://api.paljagyeol.com/**', _api_proxy_route)
    return ctx


def attach(page):
    log = {'console': [], 'pageerror': [], 'failed': []}
    page.on('console', lambda m: log['console'].append({'type': m.type, 'text': m.text[:200]}))
    page.on('pageerror', lambda e: log['pageerror'].append(str(e)[:300]))
    page.on('requestfailed', lambda r: log['failed'].append({'url': r.url[:160], 'err': r.failure}))
    return log


def stats():
    with qa._lock:
        return dict(qa.STATS), list(qa.LAST_DRAFTS)


def reset_stats():
    with qa._lock:
        qa.STATS.clear()
        qa.LAST_DRAFTS.clear()


def fill_love(page, worry=None, status='date', etc_text=None):
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(1100)
    page.fill('#xn', '테스트')
    page.click('#xy')
    page.keyboard.type('1995', delay=20); page.keyboard.type('05', delay=20); page.keyboard.type('15', delay=20)
    page.wait_for_timeout(200)
    page.check('#xu'); page.wait_for_timeout(100)
    page.click('#xs button:nth-child(2)'); page.wait_for_timeout(80)
    page.click('#xi button[data-v="m"]'); page.wait_for_timeout(80)
    page.fill('#xpq', '서울'); page.wait_for_timeout(650)
    page.click('#xpl li[role=option]'); page.wait_for_timeout(250)
    page.click('.gcta[data-go]'); page.wait_for_timeout(700)
    if etc_text is not None:
        page.click('#xa .hopt[data-k="etc"]'); page.wait_for_timeout(200)
        page.fill('#xetc', etc_text); page.wait_for_timeout(150)
    elif status:
        page.click(f'#xa .hopt[data-k="{status}"]'); page.wait_for_timeout(150)
    page.click('#hnext1'); page.wait_for_timeout(550)
    if worry:
        page.fill('#xw', worry); page.wait_for_timeout(350)
    page.click('#hq2 [data-go]')
    page.wait_for_function("!document.getElementById('result').hidden", timeout=30000)
    page.wait_for_timeout(1300)


def fill_topic(page, topic, status=None, etc_text=None, worry=None):
    """love 외 주제(work·wealth·relation·baby) 폼 입력 → 결과."""
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(1100)
    page.click(f'#xtp button[data-t="{topic}"]'); page.wait_for_timeout(350)
    page.fill('#xn', '테스트')
    page.click('#xy')
    page.keyboard.type('1995', delay=20); page.keyboard.type('05', delay=20); page.keyboard.type('15', delay=20)
    page.wait_for_timeout(200)
    page.check('#xu'); page.wait_for_timeout(100)
    page.click('#xs button:nth-child(2)' if topic != 'love' else '#xs button:nth-child(1)'); page.wait_for_timeout(80)
    if topic == 'love':
        page.click('#xi button[data-v="m"]'); page.wait_for_timeout(80)
    page.fill('#xpq', '서울'); page.wait_for_timeout(650)
    page.click('#xpl li[role=option]'); page.wait_for_timeout(250)
    page.click('.gcta[data-go]'); page.wait_for_timeout(700)
    if etc_text is not None:
        page.click('#xa .hopt[data-k="etc"]'); page.wait_for_timeout(200)
        page.fill('#xetc', etc_text); page.wait_for_timeout(150)
    elif status:
        page.click(f'#xa .hopt[data-k="{status}"]'); page.wait_for_timeout(150)
    page.click('#hnext1'); page.wait_for_timeout(550)
    if worry:
        page.fill('#xw', worry); page.wait_for_timeout(350)
    page.click('#hq2 [data-go]')
    page.wait_for_function("!document.getElementById('result').hidden", timeout=30000)
    page.wait_for_timeout(1300)


def scroll_paydock(page):
    """결과 화면을 내려가며 #paydock.on 이 뜨는 첫 자리를 찾는다(로그인 시트 자동 오픈 감시)."""
    h = page.evaluate('document.documentElement.scrollHeight')
    y = 0
    on = False
    while y < h and not on:
        page.evaluate(f'window.scrollTo(0,{y})'); page.wait_for_timeout(140)
        on = bool(page.evaluate("document.getElementById('paydock').classList.contains('on')"))
        y += 400
        h = page.evaluate('document.documentElement.scrollHeight')
    page.wait_for_timeout(700)
    return {'paydockOn': on, 'scrollY': page.evaluate('scrollY')}


def scroll_to_price_cards(page):
    """가격 카드(#prcards)가 화면에 보이는 '가격 화면' 자리로 이동."""
    page.evaluate("""() => { const pr=document.getElementById('prcards');
        window.scrollTo(0, Math.max(0, Math.round(pr.getBoundingClientRect().top + scrollY - 110))); }""")
    page.wait_for_timeout(800)
    return page.evaluate('Math.round(scrollY)')


def wait_result_back(page, timeout=12000):
    try:
        page.wait_for_function("""() => { const r=document.getElementById('result'); const l=document.getElementById('lock');
            return r && !r.hidden && r.getClientRects().length>0 && l && l.querySelector('.pc'); }""", timeout=timeout)
        return True
    except Exception:
        return False


def run_case1(b, w, h):
    """① 새 손님 — paydock 첫 등장에 로그인 시트 자동 오픈 0 · 가격 화면 그대로 · 로그인 없이 990 결제(번호 발급)."""
    reset_stats()
    ctx = new_ctx(b, w, h); page = ctx.new_page(); log = attach(page)
    fill_love(page, status='date', worry='좋아하는 사람이 있는데 고백해도 될까요')
    sc = scroll_paydock(page)
    st = page.evaluate(STATE_JS)
    n_after_scroll = st['sheetOpens']
    page.screenshot(path=str(CAP / f'case1_new_guest_{w}.png'))
    # 990 카드 선택 → #buy → 풀이 번호 (로그인 없이)
    page.click('#lock .pc[data-i="0"]'); page.wait_for_timeout(350)
    page.click('#buy')
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(STATE_JS)
    code = st2['draftCode']
    st_all, drafts = stats()
    res = {
        'case': '① 새 손님', 'width': w,
        'paydockOn': sc['paydockOn'], 'paydockVisible': st['paydockVisible'], 'paydockText': st['paydockText'],
        'sheetAutoOpens': n_after_scroll, 'sheetHidden': st['sheetHidden'],
        'draftCode': code, 'draftCodeValid': bool(code and len(code) == 8),
        'draftsPost': st_all.get('POST /api/drafts', 0),
        'sheetOpensTotal': st2['sheetOpens'],
        'pass': (sc['paydockOn'] and st['paydockVisible'] and n_after_scroll == 0 and st['sheetHidden'] is True
                 and len(code) == 8 and st_all.get('POST /api/drafts', 0) == 1 and st2['sheetOpens'] == 0),
        'log': {'pageerror': log['pageerror'][:2], 'consoleErr': [c for c in log['console'] if c['type'] == 'error'][:3]},
    }
    page.screenshot(path=str(CAP / f'case1_new_guest_{w}_code.png'))
    ctx.close()
    return res


def run_case2(b, w, h):
    """② 다시 온 손님 — pj_back_v1 저장(스크롤 포함) → 홈 복귀 → #pjback 탭바 위·클릭 가능 → 결과·가격 복원."""
    reset_stats()
    ctx = new_ctx(b, w, h); page = ctx.new_page(); log = attach(page)
    fill_love(page, status='date', worry='좋아하는 사람이 있는데 고백해도 될까요')
    scroll_paydock(page)
    scroll_to_price_cards(page)
    page.wait_for_timeout(600)
    st = page.evaluate(STATE_JS)
    saved_sc = (st['savedSc'] or {}).get('love')
    # 홈으로 다시 옴(같은 탭 주소로 이동 — 다시 온 손님)
    page.goto(BASE, wait_until='load'); page.wait_for_timeout(1900)
    m = page.evaluate(MEASURE_PJBack)
    page.screenshot(path=str(CAP / f'case2_returning_{w}_pjback.png'))
    # 실제 마우스로 첫 버튼 클릭(스크롤 없이)
    clicked = False
    if m.get('exists') and m.get('btn'):
        page.mouse.click(m['btn']['left'] + m['btn']['w'] / 2, m['btn']['top'] + m['btn']['h'] / 2)
        clicked = True
    ok_back = wait_result_back(page)
    page.wait_for_timeout(1900)   # 스크롤 재적용(0.7s·1.6s) 대기
    st2 = page.evaluate(STATE_JS)
    sc_after = st2['scrollY']
    res = {
        'case': '② 다시 온 손님', 'width': w,
        'savedSc': saved_sc, 'afterClickScrollY': sc_after,
        'scrollRestored': (saved_sc is not None and abs(sc_after - saved_sc) <= 120),
        'pjback': m,
        'pjbackAboveTabbar': bool(m.get('exists') and not m.get('covered') and (m.get('gap') or -999) >= 0),
        'pjbackClickable': bool(m.get('hitIsBtn')),
        'resultRestored': ok_back and st2['resultShown'],
        'pricesRestored': bool(st2['prcards'] and st2['prcards']['inView']),
        'sheetAutoOpens': st2['sheetOpens'], 'sheetHidden': st2['sheetHidden'],
        'pass': bool(m.get('exists') and not m.get('covered') and m.get('hitIsBtn') and clicked
                     and ok_back and st2['resultShown']
                     and (saved_sc is not None and abs(sc_after - saved_sc) <= 120)
                     and bool(st2['prcards'] and st2['prcards']['inView'])
                     and st2['sheetOpens'] == 0),
        'log': {'pageerror': log['pageerror'][:2], 'consoleErr': [c for c in log['console'] if c['type'] == 'error'][:3]},
    }
    page.screenshot(path=str(CAP / f'case2_returning_{w}_restored.png'))
    ctx.close()
    return res


def _open_login_sheet(page):
    page.evaluate('window.scrollTo(0, document.body.scrollHeight)'); page.wait_for_timeout(500)
    page.click('#pjSaveBtn'); page.wait_for_timeout(800)
    return page.evaluate("() => { const s=document.getElementById('loginSheet'); return {shown: s&&!s.hidden, opens:(window.__qaSheet||{}).opens}; }")


def _prices_intact(page):
    return page.evaluate("""() => { const pc=[...document.querySelectorAll('#prcards .pc')]; const b=document.getElementById('buy');
        return {cards: pc.length, lockPc: document.querySelectorAll('#lock .pc').length,
                buyUrl: b?b.getAttribute('data-url'):null, buyDisabled: b?b.disabled:null}; }""")


def _scroll_to_price_cards_check(page):
    page.evaluate("""() => { const pr=document.getElementById('prcards');
        window.scrollTo(0, Math.max(0, Math.round(pr.getBoundingClientRect().top + scrollY - 110))); }""")
    page.wait_for_timeout(500)
    page.click('#lock .pc[data-i="0"]'); page.wait_for_timeout(350)
    return page.evaluate("""() => { const pr=document.getElementById('prcards'); const r=pr.getBoundingClientRect();
        const b=document.getElementById('buy');
        return {inView: r.top<innerHeight && r.bottom>0, buyDisabled: b?b.disabled:null,
                buyUrl: b?b.getAttribute('data-url'):null, buyText: b?b.innerText.trim():null}; }""")


def run_case3(b, w, h):
    """③ 로그인 취소 — 카카오 취소로 되돌아오면 묻지 않고 보던 결과+보던 자리(스크롤) 자동 복원 · 자동 시트 0."""
    reset_stats()
    ctx = new_ctx(b, w, h); page = ctx.new_page(); log = attach(page)
    fill_love(page, status='date', worry='좋아하는 사람이 있는데 고백해도 될까요')
    scroll_paydock(page)
    scroll_to_price_cards(page)
    page.wait_for_timeout(600)
    ls = _open_login_sheet(page)   # '보관함에 담기'는 결과 하단 → 그 자리(하단)가 마지막 보던 자리
    page.wait_for_timeout(600)
    saved_sc = (page.evaluate(STATE_JS)['savedSc'] or {}).get('love')
    page.click('#pjSheetKakao')
    page.wait_for_url('**login=error**', timeout=15000)
    page.wait_for_load_state('load')
    ok_back = wait_result_back(page, timeout=14000)
    page.wait_for_timeout(2000)
    st = page.evaluate(STATE_JS)
    sc_after = st['scrollY']
    pi = _prices_intact(page)
    page.screenshot(path=str(CAP / f'case3_login_cancel_{w}.png'))
    prices_inview = _scroll_to_price_cards_check(page)
    page.screenshot(path=str(CAP / f'case3_login_cancel_{w}_price.png'))
    res = {
        'case': '③ 로그인 취소', 'width': w, 'urlAfter': page.url.replace(str(PORT), '<qa>'),
        'loginSheetOpenedByUser': bool(ls['shown']),
        'savedSc': saved_sc, 'afterReturnScrollY': sc_after,
        'scrollRestored': (saved_sc is not None and abs(sc_after - saved_sc) <= 120),
        'resultRestored': ok_back and st['resultShown'],
        'pricesIntact': pi, 'pricesInViewAfterScroll': prices_inview,
        'sheetAutoOpens': st['sheetOpens'], 'sheetHidden': st['sheetHidden'],
        'toast': st['toast'],
        'pass': bool(ls['shown'] and ok_back and st['resultShown']
                     and (saved_sc is not None and abs(sc_after - saved_sc) <= 120)
                     and pi['cards'] == 3 and pi['lockPc'] == 3
                     and prices_inview['inView'] and prices_inview['buyDisabled'] is False and bool(prices_inview['buyUrl'])
                     and st['sheetOpens'] == 0 and st['sheetHidden'] is True),
        'log': {'pageerror': log['pageerror'][:2], 'consoleErr': [c for c in log['console'] if c['type'] == 'error'][:3]},
    }
    ctx.close()
    return res


def run_case4(b, w, h):
    """④ 뒤로 가기 — 카카오 로그인 화면에서 브라우저 뒤로 가기로 복귀(리로드) → 보던 결과+보던 자리 자동 복원 · 자동 시트 0."""
    reset_stats()
    ctx = new_ctx(b, w, h); page = ctx.new_page(); log = attach(page)
    fill_love(page, status='date', worry='좋아하는 사람이 있는데 고백해도 될까요')
    scroll_paydock(page)
    scroll_to_price_cards(page)
    page.wait_for_timeout(600)
    ls = _open_login_sheet(page)
    page.wait_for_timeout(600)
    saved_sc = (page.evaluate(STATE_JS)['savedSc'] or {}).get('love')
    # 카카오 로그인 화면 대신 단순 페이지로 이동(히스토리 1칸 쌓임)
    page.route('**/api/auth/kakao/login**', lambda route: route.fulfill(
        status=200, content_type='text/html; charset=utf-8',
        body='<!doctype html><meta charset="utf-8"><title>카카오 로그인</title><p>카카오 로그인 화면(테스트)</p>'))
    page.click('#pjSheetKakao')
    page.wait_for_url('**/api/auth/kakao/login**', timeout=15000)
    page.wait_for_timeout(400)
    page.go_back(wait_until='load')
    page.wait_for_timeout(500)
    ok_back = wait_result_back(page, timeout=14000)
    page.wait_for_timeout(2000)
    st = page.evaluate(STATE_JS)
    sc_after = st['scrollY']
    pi = _prices_intact(page)
    page.screenshot(path=str(CAP / f'case4_back_{w}.png'))
    prices_inview = _scroll_to_price_cards_check(page)
    page.screenshot(path=str(CAP / f'case4_back_{w}_price.png'))
    res = {
        'case': '④ 뒤로 가기', 'width': w, 'urlAfterBack': page.url.replace(str(PORT), '<qa>'),
        'loginSheetOpenedByUser': bool(ls['shown']),
        'savedSc': saved_sc, 'afterBackScrollY': sc_after,
        'scrollRestored': (saved_sc is not None and abs(sc_after - saved_sc) <= 120),
        'resultRestored': ok_back and st['resultShown'],
        'pricesIntact': pi, 'pricesInViewAfterScroll': prices_inview,
        'sheetAutoOpens': st['sheetOpens'], 'sheetHidden': st['sheetHidden'],
        'toast': st['toast'],
        'pass': bool(ls['shown'] and ok_back and st['resultShown']
                     and (saved_sc is not None and abs(sc_after - saved_sc) <= 120)
                     and pi['cards'] == 3 and pi['lockPc'] == 3
                     and prices_inview['inView'] and prices_inview['buyDisabled'] is False and bool(prices_inview['buyUrl'])
                     and st['sheetOpens'] == 0 and st['sheetHidden'] is True),
        'log': {'pageerror': log['pageerror'][:2], 'consoleErr': [c for c in log['console'] if c['type'] == 'error'][:3]},
    }
    ctx.close()
    return res


def pick_price_and_buy(page, idx=0):
    page.evaluate('window.scrollTo(0, document.getElementById("prcards").getBoundingClientRect().top + scrollY - 120)')
    page.wait_for_timeout(400)
    page.click(f'#lock .pc[data-i="{idx}"]'); page.wait_for_timeout(350)
    page.click('#buy'); page.wait_for_timeout(900)


def run_p1_baby_missing(b):
    """P1-a 임신 상태 미선택(안 골라도 돼요) → #buy → 상태 선택 창 → 고르면 바로 동의 창 → 번호."""
    reset_stats()
    ctx = new_ctx(b, 390, 844); page = ctx.new_page(); log = attach(page)
    fill_topic(page, 'baby', status=None, worry=None)  # 상태 안 고름
    pick_price_and_buy(page, 0)
    st = page.evaluate(STATE_JS)
    s1 = {'statShown': bool(st['statDialog'] and st['statDialog']['shown']), 'title': (st['statDialog'] or {}).get('title'),
          'opts': (st['statDialog'] or {}).get('opts'), 'consShown': st['consShown'],
          'draftsPost': stats()[0].get('POST /api/drafts', 0)}
    page.screenshot(path=str(CAP / 'p1_baby_missing_dialog_390.png'))
    # '자연 기다림' 선택 → 바로 동의 창 → 동의 → 번호
    page.click('#pjstat .st-opt[data-k="wait"]'); page.wait_for_timeout(700)
    st_mid = page.evaluate(STATE_JS)
    cons = bool(st_mid['consShown'])
    page.check('#pjcCk'); page.wait_for_timeout(150)
    page.click('#pjcOk')
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(STATE_JS)
    code = st2['draftCode']
    s2 = {'consAfterPick': cons, 'code': code, 'codeValid': len(code) == 8,
          'draftsPost': stats()[0].get('POST /api/drafts', 0), 'pjState': st2['pjState'],
          'lastDrafts': stats()[1][-1:]}
    page.screenshot(path=str(CAP / 'p1_baby_missing_after_pick_390.png'))
    res = {'case': 'P1-a 임신 상태 미선택 → 결제 전 선택 창', 's1': s1, 's2': s2,
           'pass': (s1['statShown'] and s1['title'] == '지금 상황에 가까운 것을 하나만 골라 주세요'
                    and s1['opts'] == ['자연 기다림', '시험관·시술', '임신 중', '기타(직접 적기)']
                    and s1['consShown'] is False and s1['draftsPost'] == 0
                    and s2['consAfterPick'] and s2['codeValid'] and s2['draftsPost'] == 1
                    and s2['lastDrafts'] and s2['lastDrafts'][0].get('status') == 200),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_p1_baby_unrecognized(b, text='출산이 무서워서 미뤄요'):
    """P1-b baby 기타 미인식(출산이 무서워서 미뤄요) → 결제 전 선택 창."""
    reset_stats()
    ctx = new_ctx(b, 390, 844); page = ctx.new_page(); log = attach(page)
    fill_topic(page, 'baby', etc_text=text)
    pick_price_and_buy(page, 0)
    st = page.evaluate(STATE_JS)
    s1 = {'statShown': bool(st['statDialog'] and st['statDialog']['shown']),
          'title': (st['statDialog'] or {}).get('title'), 'opts': (st['statDialog'] or {}).get('opts'),
          'consShown': st['consShown'], 'draftsPost': stats()[0].get('POST /api/drafts', 0)}
    page.screenshot(path=str(CAP / 'p1_baby_unrecognized_dialog_390.png'))
    page.click('#pjstat .st-opt[data-k="wait"]'); page.wait_for_timeout(700)
    cons = page.evaluate(STATE_JS)['consShown']
    page.check('#pjcCk'); page.wait_for_timeout(120); page.click('#pjcOk')
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(STATE_JS)
    res = {'case': f'P1-b baby 기타 미인식 「{text}」 → 결제 전 선택 창', 's1': s1,
           's2': {'consAfterPick': cons, 'code': st2['draftCode'], 'draftsPost': stats()[0].get('POST /api/drafts', 0)},
           'pass': (s1['statShown'] and s1['title'] == '지금 상황에 가까운 것을 하나만 골라 주세요'
                    and s1['consShown'] is False and s1['draftsPost'] == 0
                    and cons and len(st2['draftCode']) == 8 and stats()[0].get('POST /api/drafts', 0) == 1),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_p1_love_unrecognized(b, text='그냥 궁금해서요'):
    """P1-c love 기타 미인식 → 결제 전 선택 창 → 고르면 바로 번호."""
    reset_stats()
    ctx = new_ctx(b, 390, 844); page = ctx.new_page(); log = attach(page)
    fill_topic(page, 'love', etc_text=text)
    pick_price_and_buy(page, 0)
    st = page.evaluate(STATE_JS)
    s1 = {'statShown': bool(st['statDialog'] and st['statDialog']['shown']),
          'title': (st['statDialog'] or {}).get('title'), 'opts': (st['statDialog'] or {}).get('opts'),
          'draftsPost': stats()[0].get('POST /api/drafts', 0)}
    page.screenshot(path=str(CAP / 'p1_love_unrecognized_dialog_390.png'))
    page.click('#pjstat .st-opt[data-k="date"]'); page.wait_for_timeout(800)
    try:
        page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    except Exception:
        pass
    st2 = page.evaluate(STATE_JS)
    res = {'case': f'P1-c love 기타 미인식 「{text}」 → 결제 전 선택 창', 's1': s1,
           's2': {'code': st2['draftCode'], 'draftsPost': stats()[0].get('POST /api/drafts', 0),
                  'pjState': st2['pjState']},
           'pass': (s1['statShown'] and s1['title'] == '지금 상황에 가까운 것을 하나만 골라 주세요'
                    and s1['draftsPost'] == 0 and len(st2['draftCode']) == 8
                    and stats()[0].get('POST /api/drafts', 0) == 1),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_p1_baby_recognized(b, text='임신 준비 3주째예요'):
    """P1-d baby 기타 인식(임신 준비 3주째예요) → 선택 창 없이 동의 창 → 번호(200)."""
    reset_stats()
    ctx = new_ctx(b, 390, 844); page = ctx.new_page(); log = attach(page)
    fill_topic(page, 'baby', etc_text=text)
    pick_price_and_buy(page, 0)
    st = page.evaluate(STATE_JS)
    s1 = {'statShown': bool(st['statDialog'] and st['statDialog']['shown']), 'consShown': st['consShown'],
          'draftsPost': stats()[0].get('POST /api/drafts', 0)}
    page.check('#pjcCk'); page.wait_for_timeout(120); page.click('#pjcOk')
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(STATE_JS)
    res = {'case': f'P1-d baby 기타 인식 「{text}」 → 선택 창 없이 진행', 's1': s1,
           's2': {'code': st2['draftCode'], 'draftsPost': stats()[0].get('POST /api/drafts', 0)},
           'pass': (s1['statShown'] is False and s1['consShown'] is True
                    and len(st2['draftCode']) == 8 and stats()[0].get('POST /api/drafts', 0) == 1),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_crisis_109(b):
    """위기: 「없어지고 싶어요」 외 변형 — 고민 적기 시트(9,900)에서 109 안내 + 계속 버튼 잠김 + POST /api/drafts 0건."""
    out = {}
    # A) 9,900 고민 적기 시트
    reset_stats()
    ctx = new_ctx(b, 390, 844); page = ctx.new_page(); log = attach(page)
    fill_love(page, status='date', worry=None)
    pick_price_and_buy(page, 1)   # 9,900 → #pjdAsk(고민 1개)
    st0 = page.evaluate(STATE_JS)
    variants = ['없어지고 싶어요', '그냥 없어져 버리고 싶어요', '살 이유가 없어요',
                '눈을 안 뜨고 싶어요', '차라리 안 깨어났으면 좋겠어요']
    var_rows = []
    for i, txt in enumerate(variants):
        page.fill('#pjdAsk textarea', txt); page.wait_for_timeout(650)
        s = page.evaluate(STATE_JS)
        has109 = any('109' in w['text'] for w in s['pjaOut'])
        if i == 0:
            page.screenshot(path=str(CAP / 'crisis_109_ask_9900_390.png'))
        if '눈을' in txt:
            page.screenshot(path=str(CAP / 'crisis_109_ask_9900_v2_390.png'))
        var_rows.append({'text': txt, 'has109': has109, 'disabled': s['pjaGoDisabled'],
                         'out': [w['text'][:80] for w in s['pjaOut']]})
    # 잠긴 버튼을 JS로 눌러도 POST 0건이어야 한다
    page.evaluate("document.getElementById('pjaGo').click()"); page.wait_for_timeout(700)
    a = {'askShown': st0['draftAsk'], 'variants': var_rows,
         'all109': all(v['has109'] for v in var_rows), 'allBlocked': all(v['disabled'] is True for v in var_rows),
         'draftsPost': stats()[0].get('POST /api/drafts', 0)}
    # B) 2단계 고민 칸
    ctx2 = new_ctx(b, 390, 844); p2 = ctx2.new_page()
    p2.goto(BASE, wait_until='load'); p2.wait_for_timeout(1000)
    p2.fill('#xn', '테스트'); p2.click('#xy')
    p2.keyboard.type('1995', delay=20); p2.keyboard.type('05', delay=20); p2.keyboard.type('15', delay=20); p2.wait_for_timeout(150)
    p2.check('#xu'); p2.wait_for_timeout(100)
    p2.click('#xs button:nth-child(2)'); p2.wait_for_timeout(80)
    p2.click('#xi button[data-v="m"]'); p2.wait_for_timeout(80)
    p2.fill('#xpq', '서울'); p2.wait_for_timeout(650); p2.click('#xpl li[role=option]'); p2.wait_for_timeout(250)
    p2.click('.gcta[data-go]'); p2.wait_for_timeout(700)
    p2.click('#hnext1'); p2.wait_for_timeout(500)
    p2.fill('#xw', '없어지고 싶어요'); p2.wait_for_timeout(600)
    w1 = p2.evaluate("() => ({hint: (document.getElementById('xwn')||{}).textContent||'', q1: (document.getElementById('q1')||{}).value||''})")
    p2.screenshot(path=str(CAP / 'crisis_109_worry_step_390.png'))
    b_ok = ('109' in w1['hint']) and (w1['q1'] == '')
    out = {'case': '위기 「없어지고 싶어요」 외 변형 → 109 안내 + 결제 막힘', 'ask_9900': a,
           'worry_step': {'hint': w1['hint'], 'q1': w1['q1'], 'ok': b_ok},
           'pass': bool(a['askShown'] and a['all109'] and a['allBlocked'] and a['draftsPost'] == 0 and b_ok),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close(); ctx2.close()
    return out


def main():
    from playwright.sync_api import sync_playwright
    arg = sys.argv[1] if len(sys.argv) > 1 else 'all'
    results = {'cases': [], 'p1': [], 'crisis': None}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-features=BackForwardCache'] + os.environ.get('PJ_CHROME_ARGS', '').split())
        if arg == 'all' or arg.isdigit():
            for (w, h) in VIEWPORTS:
                if arg.isdigit() and int(arg) != w:
                    continue
                for fn in (run_case1, run_case2, run_case3, run_case4):
                    t0 = time.time()
                    try:
                        r = fn(b, w, h)
                    except Exception as e:
                        r = {'case': fn.__name__, 'width': w, 'pass': False, 'error': repr(e)[:500]}
                    r['sec'] = round(time.time() - t0, 1)
                    results['cases'].append(r)
                    print(w, r.get('case'), 'PASS' if r.get('pass') else 'FAIL', r.get('error', ''), r.get('sec'), flush=True)
        if arg in ('all', 'extra'):
            for fn in (run_p1_baby_missing, run_p1_baby_unrecognized, run_p1_love_unrecognized, run_p1_baby_recognized):
                t0 = time.time()
                try:
                    r = fn(b)
                except Exception as e:
                    r = {'case': fn.__name__, 'pass': False, 'error': repr(e)[:500]}
                r['sec'] = round(time.time() - t0, 1)
                results['p1'].append(r)
                print(r.get('case'), 'PASS' if r.get('pass') else 'FAIL', r.get('error', ''), r.get('sec'), flush=True)
            try:
                results['crisis'] = run_crisis_109(b)
            except Exception as e:
                results['crisis'] = {'case': 'crisis', 'pass': False, 'error': repr(e)[:500]}
            print(results['crisis'].get('case'), 'PASS' if results['crisis'].get('pass') else 'FAIL',
                  results['crisis'].get('error', ''), flush=True)
        b.close()

    all_pass = (all(c.get('pass') for c in results['cases'])
                and all(x.get('pass') for x in results['p1'])
                and bool(results['crisis'].get('pass') if results['crisis'] is not None else True))
    results['all_pass'] = all_pass
    out = (W / 'e2e/results.json') if arg == 'all' else (W / f'e2e/results_{arg}.json')
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    print('ALL_PASS', all_pass, '| cases', sum(1 for c in results['cases'] if c.get('pass')), '/', len(results['cases']),
          '| p1', sum(1 for c in results['p1'] if c.get('pass')), '/', len(results['p1']),
          '| crisis', results['crisis'].get('pass') if results['crisis'] is not None else None, flush=True)
    srv.shutdown()
    return 0 if all_pass else 1


if __name__ == '__main__':
    sys.exit(main())
