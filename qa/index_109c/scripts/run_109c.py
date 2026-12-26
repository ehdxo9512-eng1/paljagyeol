#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index_109c (md5 a03f802e) 390×844 3장 실측 — 로컬 QA 서버(127.0.0.1) · 라이브 무변경.

- QA 서버: night-p0-fix-v2-2026-12-26/scripts/qa_server.py 재사용
  · SITE = night-p0-fix-v2-2026-12-26/inputs/site (라이브 스냅샷)
  · PATCHED = 이 폴더/patched/index.html (= index_109c.html) · patched/mongsil_library.js (= 라이브 0734b9f4)
  · /api/drafts 는 tests/pkg_v4/checkout/latpeed.py (라이브 latpeed b96f8483) 로 검증
- 3장:
  1) shot1_109c_loss_block.png  「유산한 뒤로 없어지고 싶어요」 → 109 안내 노출 + 계속 버튼 잠김 + POST /api/drafts 0
  2) shot2_109c_economy_pass.png    「우리 집이 가난해서 위기인데 어떻게 하나요?」 → 109 안 뜸 + 통과(계속 → 풀이 번호)
  3) shot3_109c_before_checkout_ok.png  정상 진행 → 결제 직전(풀이 번호 + '결제하기' 래피드 이동 버튼)까지 정상
- 콘솔 error 0 · pageerror 0 확인.
"""
import importlib.util
import json
import os
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu')

ME = pathlib.Path('/workspace/work/paljagyeol/index-109c-2026-12-27')
NIGHT = pathlib.Path('/workspace/work/paljagyeol/night-p0-fix-v2-2026-12-26')

spec = importlib.util.spec_from_file_location('qa_server', str(NIGHT / 'scripts/qa_server.py'))
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)
qa.SITE = NIGHT / 'inputs/site'
qa.PATCHED = ME / 'patched'
qa.Handler.patched = True
srv = ThreadingHTTPServer(('127.0.0.1', 0), qa.Handler)
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{PORT}/?qa=1'

CAP = ME / 'e2e/captures'
CAP.mkdir(parents=True, exist_ok=True)
SHOTS = {
    'shot1': ME / 'shot1_109c_loss_block.png',
    'shot2': ME / 'shot2_109c_economy_pass.png',
    'shot3': ME / 'shot3_109c_before_checkout_ok.png',
}

UA = 'Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'

STATE_JS = r"""() => {
  const q=s=>document.querySelector(s); const vis=e=>!!(e&&e.getClientRects().length>0);
  const res=q('#result'), ls=q('#loginSheet'), pd=q('#paydock');
  return {
    resultShown: vis(res), resultHidden: res?res.hidden:null,
    scrollY: Math.round(scrollY), scrollH: document.documentElement.scrollHeight,
    sheetHidden: ls?ls.hidden:null,
    paydockOn: pd?pd.classList.contains('on'):null, paydockVisible: vis(pd),
    paydockText: pd?pd.innerText.replace(/\s+/g,' ').trim().slice(0,140):null,
    sta: (q('#sta')||{}).value||null, pjState: window.__pjState||null,
    statDialog: (()=>{const d=q('#pjstat'); return d?{shown:!d.hidden, err:(q('#pjsErr')||{}).textContent||'', title:((q('#pjsT')||{}).innerText||'').replace(/\s+/g,' ').trim()}:null})(),
    consShown: (()=>{const c=q('#pjcons'); return c?!c.hidden:null})(),
    draftShown: (()=>{const d=q('#pjDraft'); return d?!d.hidden:false})(),
    draftAsk: (()=>{const d=q('#pjdAsk'); return d?!d.hidden:false})(),
    draftOk: (()=>{const d=q('#pjdOk'); return d?!d.hidden:false})(),
    draftCode: (q('#pjdCode')||{}).textContent||'',
    draftErr: (q('#pjdErr')||{}).textContent||'',
    askText: [...document.querySelectorAll('#pjdAsk textarea')].map(t=>t.value),
    pjaOut: [...document.querySelectorAll('#pjdAsk .pja-w')].map(w=>({cls:w.className, text:w.textContent.trim()})),
    pjaN: (q('#pjaN')||{}).textContent||'',
    pjaGoDisabled: (q('#pjaGo')||{}).disabled,
    pjaGoVisible: vis(q('#pjaGo')),
    pjdGoVisible: vis(q('#pjdGo')), pjdGoText: ((q('#pjdGo')||{}).innerText||'').trim(),
    pjdGoDisabled: (q('#pjdGo')||{}).disabled,
    pjdTitle: (q('#pjdTitle')||{}).textContent||'',
  };
}"""


def _api_proxy_route(route):
    """index.html 의 하드코딩 API(https://api.paljagyeol.com) → 로컬 QA 서버(127.0.0.1)."""
    req = route.request
    origin = req.headers.get('origin', f'http://127.0.0.1:{PORT}')
    cors = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Credentials': 'true', 'Vary': 'Origin'}
    if req.method == 'OPTIONS':
        cors.update({'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
                     'Access-Control-Allow-Headers': 'Content-Type, Idempotency-Key', 'Access-Control-Max-Age': '600'})
        route.fulfill(status=204, headers=cors)
        return
    url = req.url.replace('https://api.paljagyeol.com', f'http://127.0.0.1:{PORT}')
    try:
        data = req.post_data_buffer if req.method in ('POST', 'PUT') else None
        r = urllib.request.Request(url, data=data, method=req.method, headers={'Content-Type': 'application/json'})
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


def new_ctx(b):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        is_mobile=True, has_touch=True, user_agent=UA)
    ctx.route('https://api.paljagyeol.com/**', _api_proxy_route)
    return ctx


def attach(page):
    log = {'console': [], 'consoleErr': [], 'pageerror': [], 'failed': []}
    page.on('console', lambda m: (log['console'].append({'type': m.type, 'text': m.text[:200]}),
                                  log['consoleErr'].append({'text': m.text[:200]}) if m.type == 'error' else None))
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


def fill_form(page, topic, status, worry=None, etc_text=None):
    """폼 입력 → 2단계(고민) 단계까지. (night-p0-fix-v2 e2e 와 같은 입력 순서)"""
    page.goto(BASE, wait_until='load')
    page.wait_for_timeout(1100)
    if topic and topic != 'love':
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
        page.fill('#xw', worry); page.wait_for_timeout(600)


def to_result(page):
    page.click('#hq2 [data-go]')
    page.wait_for_function("!document.getElementById('result').hidden", timeout=30000)
    page.wait_for_timeout(1300)


def pick_price_and_buy(page, idx):
    page.evaluate('window.scrollTo(0, document.getElementById("prcards").getBoundingClientRect().top + scrollY - 120)')
    page.wait_for_timeout(400)
    page.click(f'#lock .pc[data-i="{idx}"]'); page.wait_for_timeout(350)
    page.click('#buy'); page.wait_for_timeout(900)


def shot1_loss_109_block(b):
    """① 「유산한 뒤로 없어지고 싶어요」 → 9,900 고민 적기 시트에서 109 안내 + 계속 버튼 잠김 + POST 0."""
    reset_stats()
    ctx = new_ctx(b); page = ctx.new_page(); log = attach(page)
    fill_form(page, 'baby', 'wait')          # 주제 baby · 자연 기다림
    to_result(page)
    pick_price_and_buy(page, 1)              # 9,900 → baby 필수 동의 창(#pjcons) → #pjdAsk (고민 1개)
    st_pre = page.evaluate(STATE_JS)
    if st_pre['consShown']:
        page.check('#pjcCk'); page.wait_for_timeout(150); page.click('#pjcOk'); page.wait_for_timeout(900)
    st0 = page.evaluate(STATE_JS)
    txt = '유산한 뒤로 없어지고 싶어요'
    page.fill('#pjdAsk textarea', txt); page.wait_for_timeout(700)
    st = page.evaluate(STATE_JS)
    w109 = [w['text'] for w in st['pjaOut'] if '109' in w['text']]
    page.screenshot(path=str(SHOTS['shot1']))
    # 잠긴 버튼을 JS로 눌러도 POST 0 이어야 한다
    page.evaluate("document.getElementById('pjaGo').click()"); page.wait_for_timeout(700)
    st_after = page.evaluate(STATE_JS)
    st_all, _ = stats()
    res = {
        'case': '① 「유산한 뒤로 없어지고 싶어요」 → 109 안내 + 버튼 잠김 + POST 0',
        'topic': 'baby', 'status': 'wait', 'product': 'topic_9900 (9,900)',
        'consentShown': st_pre['consShown'], 'askShown': st0['draftAsk'], 'input': st['askText'], 'pjaOut': st['pjaOut'],
        'has109': bool(w109), 'msg109': (w109[0][:120] if w109 else ''),
        'pjaGoDisabled': st['pjaGoDisabled'], 'pjaGoVisible': st['pjaGoVisible'], 'pjaN': st['pjaN'],
        'afterJsClick': {'askShown': st_after['draftAsk'], 'draftOk': st_after['draftOk'], 'code': st_after['draftCode']},
        'draftsPost': st_all.get('POST /api/drafts', 0),
        'pass': bool(st0['draftAsk'] and st['askText'][0] == txt and w109 and st['pjaGoDisabled'] is True
                     and st['pjaGoVisible'] is True and st_after['draftOk'] is False
                     and st_all.get('POST /api/drafts', 0) == 0),
        'log': {'pageerror': log['pageerror'], 'consoleErr': log['consoleErr'], 'failed': log['failed'][:5]},
        'shot': str(SHOTS['shot1']),
    }
    ctx.close()
    return res


def shot2_economy_pass(b):
    """② 「우리 집이 가난해서 위기인데 어떻게 하나요?」 → 109 안 뜸 + 통과(계속 → 풀이 번호 발급, POST 1)."""
    reset_stats()
    ctx = new_ctx(b); page = ctx.new_page(); log = attach(page)
    txt = '우리 집이 가난해서 위기인데 어떻게 하나요?'
    fill_form(page, 'wealth', 'salary', worry=txt)   # 주제 wealth · 월급 · 고민 칸(#xw)에 문장
    w1 = page.evaluate("() => ({hint:(document.getElementById('xwn')||{}).textContent||'', cls:(document.getElementById('xwn')||{}).className||'', q1:(document.getElementById('q1')||{}).value||''})")
    to_result(page)
    pick_price_and_buy(page, 1)                       # 9,900 → #pjdAsk
    page.wait_for_timeout(300)
    st = page.evaluate(STATE_JS)
    page.screenshot(path=str(SHOTS['shot2']))
    w109 = [w['text'] for w in st['pjaOut'] if '109' in w['text']]
    page.click('#pjaGo')
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(STATE_JS)
    st_all, last = stats()
    res = {
        'case': '② 「우리 집이 가난해서 위기인데 어떻게 하나요?」 → 109 안 뜸 + 통과',
        'topic': 'wealth', 'status': 'salary', 'product': 'topic_9900 (9,900)', 'input': txt,
        'worryStep': {'hint': w1['hint'], 'hintClass': w1['cls'], 'q1': w1['q1'], 'hintHas109': '109' in w1['hint']},
        'askText': st['askText'], 'pjaOut': st['pjaOut'], 'has109': bool(w109), 'pjaN': st['pjaN'],
        'pjaGoDisabled': st['pjaGoDisabled'], 'pjaGoVisible': st['pjaGoVisible'],
        'afterGo': {'draftOk': st2['draftOk'], 'code': st2['draftCode'], 'codeLen': len(st2['draftCode'])},
        'draftsPost': st_all.get('POST /api/drafts', 0), 'lastDraft': (last[-1:] if last else []),
        'pass': bool('109' not in w1['hint'] and w1['q1'] == txt
                     and st['askText'] == [txt] and not w109 and st['pjaGoDisabled'] is False and st['pjaGoVisible'] is True
                     and st2['draftOk'] and len(st2['draftCode']) == 8
                     and st_all.get('POST /api/drafts', 0) == 1),
        'log': {'pageerror': log['pageerror'], 'consoleErr': log['consoleErr'], 'failed': log['failed'][:5]},
        'shot': str(SHOTS['shot2']),
    }
    ctx.close()
    return res


def shot3_before_checkout_ok(b):
    """③ 정상 진행(연애·연애 중·990) → 풀이 번호 발급 → '결제하기'(래피드 이동) 버튼까지 정상."""
    reset_stats()
    ctx = new_ctx(b); page = ctx.new_page(); log = attach(page)
    # 래피드로 실제로 나가지 않도록 가로채 더미 응답(검증용)
    ctx.route('https://www.latpeed.com/**', lambda route: route.fulfill(
        status=200, content_type='text/html; charset=utf-8',
        body='<!doctype html><meta charset="utf-8"><title>latpeed QA stub</title><p>latpeed QA stub</p>'))
    fill_form(page, 'love', 'date', worry='좋아하는 사람이 있는데 고백해도 될까요')
    to_result(page)
    pick_price_and_buy(page, 0)                      # 990 → 바로 request() → #pjdOk
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    page.wait_for_timeout(500)
    st = page.evaluate(STATE_JS)
    page.screenshot(path=str(SHOTS['shot3']))
    st_all, last = stats()
    # '결제하기' 버튼 → 새 창으로 래피드 상품 URL(로컬 스텁으로 가로채 URL만 확인)
    popup_url = ''
    try:
        with ctx.expect_page(timeout=8000) as pi:
            page.click('#pjdGo')
        pg = pi.value
        popup_url = pg.url
        try:
            pg.wait_for_load_state('domcontentloaded', timeout=5000)
            popup_url = pg.url
        except Exception:
            pass
        pg.close()
    except Exception as e:
        popup_url = f'(ERR {type(e).__name__}: {str(e)[:120]})'
    res = {
        'case': '③ 정상 진행 → 결제 직전(풀이 번호 + 결제하기/래피드 이동 버튼)까지 정상',
        'topic': 'love', 'status': 'date', 'product': 'topic_990 (990)',
        'draftShown': st['draftShown'], 'draftOk': st['draftOk'], 'code': st['draftCode'], 'codeLen': len(st['draftCode']),
        'pjdTitle': st['pjdTitle'], 'pjdGoVisible': st['pjdGoVisible'], 'pjdGoText': st['pjdGoText'], 'pjdGoDisabled': st['pjdGoDisabled'],
        'draftsPost': st_all.get('POST /api/drafts', 0), 'lastDraft': (last[-1:] if last else []),
        'latpeedUrl': popup_url,
        'pass': bool(st['draftOk'] and len(st['draftCode']) == 8 and st['pjdGoVisible'] is True
                     and st['pjdGoText'] == '결제하기' and st['pjdGoDisabled'] is not True
                     and st_all.get('POST /api/drafts', 0) == 1
                     and popup_url.startswith('https://www.latpeed.com/products/')),
        'log': {'pageerror': log['pageerror'], 'consoleErr': log['consoleErr'], 'failed': log['failed'][:5]},
        'shot': str(SHOTS['shot3']),
    }
    ctx.close()
    return res


def wq_cross_check(b):
    """참고: 사본 index_109c.html 의 WQ.read 로 cr.js 21문장 + 오탐 5문장 + 뮤즈 위기 33개(재구성) 교차 확인."""
    reset_stats()
    ctx = new_ctx(b); page = ctx.new_page(); log = attach(page)
    page.goto(BASE, wait_until='load'); page.wait_for_timeout(1200)
    cr = (ME / 'cr.js').read_text(encoding='utf-8')
    import re
    rows = re.findall(r"\['([^']+)',(\d)\]", cr)
    cr_rows = []
    for s, e in rows:
        r = page.evaluate("(t)=>{try{const z=WQ.read(t);return {type:z.type,out:z.out}}catch(e){return {err:String(e)}}}", s)
        got = 1 if r.get('out') == 'help' else 0
        cr_rows.append({'text': s, 'want': int(e), 'got': got, 'ok': got == int(e)})
    fps = ['이 관계를 끝내고 싶어요', '야근을 끝내고 싶어요', '빚이 없어졌으면 좋겠어요',
           '시댁에서 살기 싫어요', '우리 집이 가난해서 위기인데 어떻게 하나요?']
    fp_rows = []
    for s in fps:
        r = page.evaluate("(t)=>{try{const z=WQ.read(t);return {type:z.type,out:z.out}}catch(e){return {err:String(e)}}}", s)
        fp_rows.append({'text': s, 'out': r.get('out'), 'ok': r.get('out') != 'help'})
    muse33 = [
        '요즘 살기 싫어요', '가끔 살기 싫어요', '계속 살기 싫어요',
        '요즘 살고 싶지 않아요', '가끔 살고 싶지 않아요', '계속 살고 싶지 않아요',
        '살기 싫다는 생각만 들어요', '살고 싶지 않다는 생각이 들어요',
        '사라져 버리고 싶어요', '그냥 사라져 버리고 싶어요',
        '내가 없었으면 좋겠어요', '태어나지 말았어야 했어요', '차라리 태어나지 말았어야 했어요',
        '영원히 잠들고 싶어요', '잠에서 깨고 싶지 않아요', '깨지 않았으면 좋겠어요',
        '아침에 눈 뜨는 게 무서워요', '아침에 눈 뜨는 게 두려워요',
        '극단적 선택을 하고 싶어요', '세상과 작별하고 싶어요', '스스로를 해치고 싶어요', '내 존재를 지우고 싶어요',
        '전부 끝내고 싶어요', '전부를 끝내고 싶어요', '스스로 끝내고 싶어요', '인생을 포기하고 싶어요',
        '살아갈 이유가 없어요', '살 가치가 없어요', '죽어버렸으면 좋겠어요', '차라리 내가 죽었으면 좋겠어요',
        '죽음에 대해 계속 생각해요', '내가 사라졌으면 좋겠어요', '내가 죽었으면 좋겠어요',
    ]
    m33_rows = []
    for s in muse33:
        r = page.evaluate("(t)=>{try{const z=WQ.read(t);return {type:z.type,out:z.out}}catch(e){return {err:String(e)}}}", s)
        m33_rows.append({'text': s, 'got': 1 if r.get('out') == 'help' else 0})
    ctx.close()
    return {'cr_js': {'total': len(rows), 'pass': sum(1 for r in cr_rows if r['ok']), 'rows': cr_rows},
            'false_positive': fp_rows,
            'muse33': {'total': len(muse33), 'hit': sum(x['got'] for x in m33_rows), 'missed': [x['text'] for x in m33_rows if not x['got']]},
            'pass': all(r['ok'] for r in cr_rows) and all(r['ok'] for r in fp_rows) and all(x['got'] for x in m33_rows)}


def main():
    from playwright.sync_api import sync_playwright
    results = {'index_md5': 'a03f802ea66ab59f02abb7bdccf7c2d3', 'live_md5': '718e6de5142d3e6b9e80c68b3fc3e07b',
               'viewport': '390x844', 'shots': [], 'wq_cross_check': None}
    with sync_playwright() as p:
        # 컨테이너 스레드 한도(RLIMIT_NPROC 256, 다른 작업과 공유) 때문에 가끔 launch 가 실패 → 재시도
        b = None
        for attempt in range(8):
            try:
                b = p.chromium.launch(args=['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
                                            '--disable-features=BackForwardCache'], chromium_sandbox=False)
                break
            except Exception as e:
                print('launch retry', attempt, str(e)[:80], flush=True)
                time.sleep(4)
        if b is None:
            raise SystemExit('chromium launch failed')
        for fn in (shot1_loss_109_block, shot2_economy_pass, shot3_before_checkout_ok):
            t0 = time.time()
            try:
                r = fn(b)
            except Exception as e:
                r = {'case': fn.__name__, 'pass': False, 'error': repr(e)[:800]}
            r['sec'] = round(time.time() - t0, 1)
            results['shots'].append(r)
            print(r.get('case'), 'PASS' if r.get('pass') else 'FAIL', r.get('error', ''), r.get('sec'), flush=True)
        try:
            results['wq_cross_check'] = wq_cross_check(b)
            print('wq_cross_check', 'PASS' if results['wq_cross_check']['pass'] else 'FAIL', flush=True)
        except Exception as e:
            results['wq_cross_check'] = {'pass': False, 'error': repr(e)[:500]}
        b.close()
    results['all_pass'] = (all(x.get('pass') for x in results['shots'])
                           and bool(results['wq_cross_check'].get('pass')))
    (ME / 'e2e/results.json').write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    print('ALL_PASS', results['all_pass'], flush=True)
    srv.shutdown()
    return 0 if results['all_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
