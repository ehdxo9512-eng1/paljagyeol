# -*- coding: utf-8 -*-
"""bundle_conv_v1 QA — 번들 사본(build/index.html)을 로컬 서버로 띄워:
  T1 신년 결제 자리(첫 달 공개·4줄·PDF 없음) — 기본 라이브(base)와 비교
  T2 연애 상품 항목 이름(상태별) + 회귀(타 주제·비연애 등)
  T3 free_answer_v2 화면 연결(선택형 답·{n}·love_row2) + 기존 경로 회귀 0
  T4 ?draft= 자동 부착(990·신년) — /api/drafts 는 가짜 응답으로 가로챔(라이브 호출 0)
모든 외부 요청은 abort(로컬 정적 서버만 사용). 라이브 무변경."""
import json, os, sys, threading, time, functools, http.server, socketserver, pathlib

B = pathlib.Path('/workspace/work/paljagyeol/bundle-conv-v1-2026-12-27')
OUT = B / 'out'
CAP = B / 'qa' / 'bundle_conv_v1' / 'captures'
CAP.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory, port):
    handler = functools.partial(Quiet, directory=str(directory))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


S_BUNDLE = serve(B / 'sim' / 'web', 8901)
S_BASE = serve(B / 'sim' / 'webbase', 8902)
URL_B = 'http://127.0.0.1:8901/index.html'
URL_BASE = 'http://127.0.0.1:8902/index.html'

res = {'t1_newyear': {}, 't2_love_names': {}, 't3_free_answer': {}, 't4_draft': {}, 'regression': {}}


def new_page(pw, fake_code='ABCD2345'):
    b = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2,
                        user_agent='Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36')
    pg = ctx.new_page()
    errs = {'pageerror': [], 'console': []}
    pg.on('pageerror', lambda e: errs['pageerror'].append(str(e)[:300]))
    pg.on('console', lambda m: errs['console'].append(m.text[:200]) if m.type == 'error' else None)

    def route(r):
        u = r.request.url
        if u.startswith('http://127.0.0.1:'):
            return r.continue_()
        if '/api/drafts' in u:
            return r.fulfill(status=200, content_type='application/json',
                             body=json.dumps({'ok': True, 'code': fake_code, 'expiresAt': '2026-12-28T00:00:00+00:00'}))
        return r.abort()
    pg.route('**/*', route)
    return b, pg, errs


def jclick(pg, sel, last=False):
    ok = pg.evaluate("""([sel,last])=>{const L=[...document.querySelectorAll(sel)]; const e=last?L[L.length-1]:L[0]; if(!e) return false; e.click(); return true;}""", [sel, last])
    if not ok:
        raise RuntimeError('jclick not found: ' + sel)
    return ok


def goto(pg, url):
    pg.goto(url, wait_until='load', timeout=60000)
    try:
        pg.wait_for_function("()=>{const g=document.getElementById('gate'); return !g || g.hidden; }", timeout=10000)
    except Exception:
        pass
    pg.wait_for_timeout(500)


NY_JS = r"""()=>{
  const R=document.getElementById('nyRes'); if(!R) return null;
  const open=R.querySelector('#nyOpen1');
  const first=open?open.querySelector('.ny-row'):null;
  const lock=R.querySelector('.ny-lock'), msg=R.querySelector('.ny-lockmsg');
  const kids=msg?[...msg.children].map(e=>e.tagName+'.'+(e.className||'')):[];
  return {
    paid: (typeof window.pjNewYearPaid==='function')?window.pjNewYearPaid():null,
    openCount:R.querySelectorAll('.ny-open').length,
    openHead:(R.querySelector('.ny-openh')||{}).innerText||null,
    firstLabel: first?(first.querySelector('.ny-rowh b')||{}).innerText:null,
    firstText: first?first.innerText.replace(/\s+/g,' ').trim():null,
    firstCls: first?first.className:null,
    fullRowsAll:R.querySelectorAll('.ny-all .ny-row.full').length,
    fullRowsInLock:R.querySelectorAll('.ny-lock .ny-row.full').length,
    lockMo:R.querySelectorAll('.ny-locklist .ny-mo').length,
    lockBlur:R.querySelectorAll('.ny-locklist .ny-mo.blur').length,
    lockMoLabels:[...R.querySelectorAll('.ny-locklist .ny-mo b')].map(x=>x.innerText),
    four:[...R.querySelectorAll('.ny-4 li')].map(x=>x.innerText.trim()),
    fourN:R.querySelectorAll('.ny-4').length,
    buyTxt:(document.getElementById('nyBuy')||{}).innerText||null,
    noPdf:(R.querySelector('.ny-nopdf')||{}).innerText||null,
    msgKids:kids,
    lockHd:(R.querySelector('.ny-lockhd')||{}).innerText||null,
    twoFace:/두 사람 얼굴/.test(R.innerText),
    hasTopInOpen:!!(first&&first.classList.contains('top')),
    openHasPhrase:/확실하게 밀고 나갈 것/.test(first?first.innerText:''),
    allTextLen:R.innerText.length
  };
}"""


def ny_flow(pg, url, y, m, d, ti='오후 2:30', shot=None):
    goto(pg, url)
    pg.locator('.gqnew').first.click()
    pg.wait_for_timeout(700)
    pg.fill('#nyY', str(y)); pg.fill('#nyM', str(m)); pg.fill('#nyD', str(d))
    if ti: pg.fill('#nyTi', ti)
    pg.wait_for_timeout(300)
    pg.locator('#nyGo').click()
    pg.wait_for_selector('#nyRes', timeout=15000)
    pg.wait_for_timeout(500)
    locked = pg.evaluate(NY_JS)
    if shot:
        try:
            pg.locator('#nyRes').screenshot(path=str(CAP / shot))
        except Exception as e:
            print('shot err', e)
    return locked


def ny_unlocked_first(pg):
    """결제 뒤 화면(잠금 해제) 열두 달 중 첫 달·top 여부."""
    pg.evaluate("()=>window.pjNewYearUnlock()")
    pg.wait_for_timeout(600)
    return pg.evaluate(r"""()=>{
      const rows=[...document.querySelectorAll('#nyRes .ny-all .ny-row.full')];
      const first=rows[0]||null;
      return {n:rows.length, labels:rows.map(r=>(r.querySelector('.ny-rowh b')||{}).innerText),
        firstText:first?first.innerText.replace(/\s+/g,' ').trim():null,
        firstCls:first?first.className:null,
        topIdx:rows.findIndex(r=>r.classList.contains('top')),
        firstTag:first?(first.querySelector('.ny-tag')||{}).innerText:null};
    }""")


# ---------------- T1 ----------------
print('=== T1 신년 결제 자리', flush=True)
with sync_playwright() as pw:
    b, pg, errs = new_page(pw)
    for i, (y, m, d, ti) in enumerate([(1995, 3, 14, '오후 2:30'), (1990, 11, 3, '오전 7:40'), (1988, 8, 8, '')]):
        if i > 0:
            goto(pg, URL_B)
            pg.locator('.gqnew').first.click(); pg.wait_for_timeout(600)
        elif i == 0:
            pass
        locked = ny_flow(pg, URL_B if i == 0 else URL_B, y, m, d, ti, shot=('t1_newyear_locked_%d.png' % i) if i == 0 else None) if i == 0 else None
        if i > 0:
            pg.fill('#nyY', str(y)); pg.fill('#nyM', str(m)); pg.fill('#nyD', str(d))
            if ti: pg.fill('#nyTi', ti)
            if not ti: pg.check('#nyU')
            pg.locator('#nyGo').click(); pg.wait_for_selector('#nyRes', timeout=15000); pg.wait_for_timeout(500)
            locked = pg.evaluate(NY_JS)
        unlocked = ny_unlocked_first(pg)
        unlocked['diff'] = ('SAME' if (locked.get('firstText') == unlocked['firstText'] and locked.get('firstCls') == unlocked['firstCls'])
                            else 'DIFF')
        res['t1_newyear'][f'case{i}_{y}-{m}-{d}'] = {'locked': locked, 'unlocked': unlocked}
        print(' case', i, 'firstLabel', locked['firstLabel'], '| lockMo', locked['lockMo'], '| four', len(locked['four']),
              '| noPdf', locked['noPdf'], '| topIdx', unlocked['topIdx'], '| diff', unlocked['diff'], flush=True)
        print('   firstCls', locked['firstCls'], 'vs paid', unlocked['firstCls'], '| openHasPhrase', locked['openHasPhrase'])
    # baseline (라이브) 잠금 화면 — 첫 달 미공개 확인
    goto(pg, URL_BASE)
    pg.locator('.gqnew').first.click(); pg.wait_for_timeout(700)
    pg.fill('#nyY', '1995'); pg.fill('#nyM', '03'); pg.fill('#nyD', '14'); pg.fill('#nyTi', '오후 2:30'); pg.wait_for_timeout(300)
    pg.locator('#nyGo').click(); pg.wait_for_selector('#nyRes', timeout=15000); pg.wait_for_timeout(500)
    base_locked = pg.evaluate(NY_JS)
    pg.locator('#nyRes').screenshot(path=str(CAP / 't1_newyear_base_locked.png'))
    base_unlocked = ny_unlocked_first(pg)
    res['regression']['newyear_base_locked'] = base_locked
    res['regression']['newyear_base_paid'] = {k: base_unlocked[k] for k in ('n', 'labels', 'topIdx', 'firstText', 'firstCls')}
    print(' base locked: openCount', base_locked.get('openCount'), 'lockMo', base_locked['lockMo'], 'four', len(base_locked['four']), 'noPdf', base_locked['noPdf'], flush=True)
    print(' errors', errs['pageerror'][:3], [e for e in errs['console'] if 'Failed to load resource' not in e][:3])
    res['t1_newyear']['errors'] = errs
    b.close()

# ---------------- T2/T3 love flow ----------------
HERO = r"""async ({stk, worry, gender}) => {
  const $ = (s)=>document.querySelector(s);
  return true;
}"""


def love_flow(pg, url, stk, worry=None, xw_fill=True):
    goto(pg, url)
    pg.locator('#xtp button[data-t="love"]').click(); pg.wait_for_timeout(250)
    pg.fill('#xn', '검수'); pg.fill('#xy', '1995'); pg.fill('#xm', '03'); pg.fill('#xd', '14')
    pg.locator('#xs button', has_text='여성').click()
    jclick(pg, '#xi button[data-v="m"]')
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울'); if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} document.getElementById('xpq').value='서울특별시';}""")
    pg.fill('#xti', '오후 2:30'); pg.wait_for_timeout(200)
    jclick(pg, '#app [data-go]'); pg.wait_for_timeout(700)
    jclick(pg, f'#xa button[data-k="{stk}"]'); pg.wait_for_timeout(250)
    jclick(pg, '#hnext1'); pg.wait_for_timeout(500)
    if worry:
        ok = pg.evaluate("""(w)=>{const e=document.getElementById('xw'); if(!e) return false; e.value=w; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true})); return true;}""", worry)
        if not ok:
            print('   !! #xw 없음')
        pg.wait_for_timeout(250)
    jclick(pg, '#step [data-go]', last=True)
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=25000)
    pg.wait_for_timeout(700)


CARDS_JS = r"""()=>{
  const card=(i)=>document.querySelector('#prcards .pc[data-i="'+i+'"]');
  const li=(i)=>card(i)?[...card(i).querySelectorAll('li')].map(x=>x.innerText.trim()):[];
  const j=window.__pj && window.__pj.je ? window.__pj.je() : null;
  return {stk:j?j.stk:null, stl:j?j.stl:null, sti:j?j.sti:null,
    t:[0,1,2].map(i=>card(i)?(card(i).querySelector('strong')||{}).innerText+' / '+(card(i).querySelector('b')||{}).innerText:null),
    li990:li(0), li9900:li(1), li19800:li(2),
    twoFace:/두 사람 얼굴/.test(document.body.innerText),
    pageText:document.getElementById('result').innerText.replace(/\s+/g,' ').trim()};
}"""

print('\n=== T2 연애 상품 항목 이름', flush=True)
with sync_playwright() as pw:
    b, pg, errs = new_page(pw)
    for stk in ['solo', 'date', 'back', 'married']:
        love_flow(pg, URL_B, stk)
        d = pg.evaluate(CARDS_JS)
        res['t2_love_names'][stk] = {'je': {'stk': d['stk'], 'stl': d['stl'], 'sti': d['sti']}, 't': d['t'],
                                     'li9900': d['li9900'], 'li19800': d['li19800'], 'li990': d['li990'],
                                     'twoFace': d['twoFace']}
        print(' ', stk, '| je.stk', d['stk'], d['stl'], '| 9900 items:', [x for x in d['li9900']][:5], flush=True)
        if stk == 'married':
            pg.locator('#prcards').screenshot(path=str(CAP / 't2_love_cards_married.png'))
        if stk == 'solo':
            pg.locator('#prcards').screenshot(path=str(CAP / 't2_love_cards_solo.png'))
    # 회귀 — 라이브(base)와 비교(연애 solo·married)
    for stk in ['solo', 'date', 'back', 'married']:
        love_flow(pg, URL_BASE, stk)
        d = pg.evaluate(CARDS_JS)
        res['regression']['love_base_' + stk] = {'li9900': d['li9900'], 'li19800': d['li19800'], 'li990': d['li990'], 't': d['t']}
    # 비연애 주제 회귀 (wealth)
    goto(pg, URL_B)
    pg.locator('#xtp button[data-t="wealth"]').click(); pg.wait_for_timeout(250)
    pg.fill('#xn', '검수'); pg.fill('#xy', '1995'); pg.fill('#xm', '03'); pg.fill('#xd', '14')
    pg.locator('#xs button', has_text='여성').click()
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울'); if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} document.getElementById('xpq').value='서울특별시';}""")
    pg.fill('#xti', '오후 2:30'); pg.wait_for_timeout(200)
    jclick(pg, '#app [data-go]'); pg.wait_for_timeout(700)
    jclick(pg, '#xa button[data-k]'); pg.wait_for_timeout(200)
    jclick(pg, '#hnext1'); pg.wait_for_timeout(400)
    jclick(pg, '#step [data-go]', last=True)
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=25000)
    pg.wait_for_timeout(600)
    dw = pg.evaluate(CARDS_JS)
    res['regression']['wealth_bundle'] = {'li9900': dw['li9900'], 'li19800': dw['li19800'], 'li990': dw['li990']}
    goto(pg, URL_BASE)
    pg.locator('#xtp button[data-t="wealth"]').click(); pg.wait_for_timeout(250)
    pg.fill('#xn', '검수'); pg.fill('#xy', '1995'); pg.fill('#xm', '03'); pg.fill('#xd', '14')
    pg.locator('#xs button', has_text='여성').click()
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울'); if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} document.getElementById('xpq').value='서울특별시';}""")
    pg.fill('#xti', '오후 2:30'); pg.wait_for_timeout(200)
    jclick(pg, '#app [data-go]'); pg.wait_for_timeout(700)
    jclick(pg, '#xa button[data-k]'); pg.wait_for_timeout(200)
    jclick(pg, '#hnext1'); pg.wait_for_timeout(400)
    jclick(pg, '#step [data-go]', last=True)
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=25000)
    pg.wait_for_timeout(600)
    dwb = pg.evaluate(CARDS_JS)
    res['regression']['wealth_base'] = {'li9900': dwb['li9900'], 'li19800': dwb['li19800'], 'li990': dwb['li990']}
    res['regression']['wealth_same'] = res['regression']['wealth_bundle'] == res['regression']['wealth_base']
    print(' wealth regression same:', res['regression']['wealth_same'])
    print(' errors', errs['pageerror'][:3], [e for e in errs['console'] if 'Failed to load resource' not in e][:3])
    res['t2_love_names']['errors'] = errs
    b.close()

# ---------------- T3 free_answer ----------------
print('\n=== T3 free_answer_v2 연결', flush=True)
FA = json.loads((B / 'inputs' / 'free_answer_v2.json').read_text(encoding='utf-8'))['free_answer']
with sync_playwright() as pw:
    b, pg, errs = new_page(pw)
    # solo · 칩 질문 (free_answer에 있는 질문)
    q = '새 인연은 언제쯤'
    love_flow(pg, URL_B, 'solo', worry=q)
    d = pg.evaluate(CARDS_JS)
    txt = d['pageText']
    exp = FA['love']['솔로·썸'][q]
    mzsum = pg.evaluate("()=>{const e=document.querySelector('#strip .mz-sum');return e?e.innerText.replace(/\\s+/g,' '):null;}")
    import re as _re
    _m = _re.search(r'힘이 붙는 달 (\d+)개', mzsum or '')
    n_js = int(_m.group(1)) if _m else None
    exp_n = exp.replace('{n}', str(n_js)) if n_js is not None else exp
    wqb = pg.evaluate("()=>{const L=[...document.querySelectorAll('#result .wqans')].map(e=>e.innerText.replace(/\\s+/g,' ').slice(0,260));return L;}")
    res['t3_free_answer']['solo_chip'] = {'q': q, 'n_js': n_js, 'ans_expected': exp_n, 'in_page': exp_n[:30] in txt, 'wqans_bundle': wqb,
                                           'old_tpl_present': ('이야기라면, 상대 반응보다' in txt) or ('일로 마음이 흔들린다면' in txt),
                                           'mzsum': pg.evaluate("()=>{const e=document.querySelector('#strip .mz-sum');return e?e.innerText.replace(/\\s+/g,' '):null;}"),
                                           'has_n_left': '{n}' in txt}
    print(' solo chip in_page:', res['t3_free_answer']['solo_chip']['in_page'], '| n_js', n_js, '| old_tpl', res['t3_free_answer']['solo_chip']['old_tpl_present'], '| mzsum', res['t3_free_answer']['solo_chip']['mzsum'])
    pg.screenshot(path=str(CAP / 't3_free_answer_solo_chip.png'), full_page=False)
    # 직접 적은 고민 → 기존 템플릿 유지
    q2 = '이 사람과 자꾸 연락이 끊겨서 고민이에요'
    love_flow(pg, URL_B, 'solo', worry=q2)
    d2 = pg.evaluate(CARDS_JS)
    res['t3_free_answer']['custom_text_fallback'] = {'in_free_ans': q2 in FA['love']['솔로·썸'], 'len': len(d2['pageText']),
                                                      'has_undefined': ('undefined' in d2['pageText'] or 'NaN' in d2['pageText'])}
    print(' custom text fallback len', res['t3_free_answer']['custom_text_fallback']['len'])
    # date 상태 + row2 (실제로는 이렇게 보여요) — love_row2_by_status
    q3 = '이 사람과 오래 갈까'
    love_flow(pg, URL_B, 'date', worry=q3)
    d3 = pg.evaluate(CARDS_JS)
    t3 = d3['pageText']
    r2 = json.loads((B / 'inputs' / 'free_answer_v2.json').read_text(encoding='utf-8'))
    rk = [k for k in r2 if k.startswith('love_row2')][0]
    row2 = r2[rk]['연애 중']
    res['t3_free_answer']['date_chip_and_row2'] = {
        'chip_ans_in_page': (lambda _a, _t: (_a.replace('{n}', _t).replace('{n}', '')[:40] in t3) or (_a.split('{n}')[0][:24] in t3)) (FA['love']['연애 중'][q3], (__import__('re').search(r'힘이 붙는 달 (\d+)개', t3) or [None,''])[1] if __import__('re').search(r'힘이 붙는 달 (\d+)개', t3) else ''),
        'row2_in_page': [x[:24] in t3 for x in row2],
        'old_solo_row2_in_page': '처음엔 친구처럼' in t3,
        'cards_je': {'stk': d3['stk'], 'stl': d3['stl']},
    }
    print(' date chip/row2:', res['t3_free_answer']['date_chip_and_row2'])
    pg.screenshot(path=str(CAP / 't3_free_answer_date_chip.png'), full_page=False)
    # 라이브(base)에서는 같은 질문이 기존 답(회귀 비교용)
    love_flow(pg, URL_BASE, 'solo', worry=q)
    db = pg.evaluate(CARDS_JS)
    wqb0 = pg.evaluate("()=>{const L=[...document.querySelectorAll('#result .wqans')].map(e=>e.innerText.replace(/\\s+/g,' ').slice(0,260));return L;}")
    res['t3_free_answer']['base_solo_chip'] = {'old_tpl_present': ('이야기라면, 상대 반응보다' in db['pageText']) or ('일로 마음이 흔들린다면' in db['pageText']),
                                                'v2_in_page': exp_n[:30] in db['pageText'], 'wqans_base': wqb0}
    print(' base solo chip (should be old template, v2 not present):', res['t3_free_answer']['base_solo_chip'])
    # 비연애(wealth) 회귀: 번들 vs 베이스 결과 텍스트 앞부분 동일한지
    print(' errors', errs['pageerror'][:3], [e for e in errs['console'] if 'Failed to load resource' not in e][:3])
    res['t3_free_answer']['errors'] = errs
    b.close()

# ---------------- T4 draft link ----------------
print('\n=== T4 ?draft= 자동 부착', flush=True)
with sync_playwright() as pw:
    b, pg, errs = new_page(pw, fake_code='ABCD2345')
    PATCH_OPEN = "()=>{window.__opened=[];window.open=function(u){window.__opened.push(u);return {set opener(v){},get opener(){return null}};};}"
    # 990 love
    love_flow(pg, URL_B, 'solo', worry=q)
    pg.evaluate(PATCH_OPEN)
    pg.locator('#prcards .pc[data-i="0"]').click(); pg.wait_for_timeout(200)
    pg.locator('#buy').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    pg.locator('#buy').click(); pg.wait_for_timeout(1500)
    sheet1 = pg.evaluate("()=>({code:(document.getElementById('pjdCode')||{}).innerText||null, okHidden:document.getElementById('pjdOk').hidden, global:window.__pjDraftCode||null, loadHidden:document.getElementById('pjdLoad').hidden, badHidden:document.getElementById('pjdBad').hidden, err:(document.getElementById('pjdErr')||{}).innerText})")
    jclick(pg, '#pjdGo'); pg.wait_for_timeout(500)
    opened1 = pg.evaluate("()=>window.__opened.slice()")
    res['t4_draft']['love990'] = {'sheet': sheet1, 'opened': opened1}
    print(' love990 sheet', sheet1, '| opened', opened1)
    pg.screenshot(path=str(CAP / 't4_draft_sheet_990.png'))
    # 신년
    goto(pg, URL_B)
    pg.evaluate(PATCH_OPEN)
    pg.locator('.gqnew').first.click(); pg.wait_for_timeout(700)
    pg.fill('#nyY', '1995'); pg.fill('#nyM', '03'); pg.fill('#nyD', '14'); pg.fill('#nyTi', '오후 2:30'); pg.wait_for_timeout(300)
    pg.locator('#nyGo').click(); pg.wait_for_selector('#nyRes', timeout=15000); pg.wait_for_timeout(500)
    pg.locator('#nyBuy').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.locator('#nyBuy').click(); pg.wait_for_timeout(1500)
    sheet2 = pg.evaluate("()=>({code:(document.getElementById('pjdCode')||{}).innerText||null, okHidden:document.getElementById('pjdOk').hidden, global:window.__pjDraftCode||null, badHidden:document.getElementById('pjdBad').hidden, err:(document.getElementById('pjdErr')||{}).innerText})")
    jclick(pg, '#pjdGo'); pg.wait_for_timeout(500)
    opened2 = pg.evaluate("()=>window.__opened.slice()")
    res['t4_draft']['newyear2990'] = {'sheet': sheet2, 'opened': opened2}
    print(' newyear sheet', sheet2, '| opened', opened2)
    # payGo 단독 확인 — window.__pjDraftCode 가 있을 때 #buy 를 가로채지 않고 payGo 로 가는 경로(가장 단순) : 버튼 data-url 에 helper 미부착 확인용
    res['t4_draft']['note'] = 'pjDraftJoin·payGo 는 IIFE 내부 함수라 page.evaluate 로 직접 못 부름 — 결제 시트의 래피드 열기(window.__opened)로만 검증'
    print(' errors', errs['pageerror'][:3], [e for e in errs['console'] if 'Failed to load resource' not in e][:3])
    res['t4_draft']['errors'] = errs
    b.close()

S_BUNDLE.shutdown(); S_BASE.shutdown()
(OUT / 'qa_bundle.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('\nSAVED out/qa_bundle.json')
