# -*- coding: utf-8 -*-
"""bundle v3 (index_bundle_v3.html, md5 697f748651d82f5e81fd44026f973b67) QA — 로컬 정적 서버(sim/web), 라이브 호출 0.
 T1 첫 화면 상단: <style>/CSS 원문 글자 노출 0
 T2 /api/drafts 가짜 응답({"code":"ABCD2345"}) 상태에서 990·2,990·9,900·19,800 결제 이동 URL 에 ?draft=ABCD2345 부착
 T3 연애 4상태 카드 첫 줄(기혼 「내 부부 사주 한 판」) + 솔로 카드 스크린샷
"""
import json, os, sys, threading, time, functools, http.server, socketserver, pathlib, re, hashlib

B = pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27')
CAP = B / 'qa' / 'captures'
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


S = serve(B / 'sim' / 'web', 8911)
URL = 'http://127.0.0.1:8911/index.html'
res = {'meta': {}, 't1_top': {}, 't2_draft': {}, 't3_cards': {}}


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


res['meta'] = {
    'input': str(B / 'inputs' / 'index_bundle_v3.html'),
    'input_md5': md5(B / 'inputs' / 'index_bundle_v3.html'),
    'sim_index_md5': md5(B / 'sim' / 'web' / 'index.html'),
    'sim_index_bytes': (B / 'sim' / 'web' / 'index.html').stat().st_size,
}


class Ctx:
    def __init__(self, pw, fake_code='ABCD2345', api_ok=True):
        self.b = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        self.ctx = self.b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2,
                                       user_agent='Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36',
                                       locale='ko-KR', timezone_id='Asia/Seoul')
        self.pg = self.ctx.new_page()
        self.errs = {'pageerror': [], 'console': []}
        self.pg.on('pageerror', lambda e: self.errs['pageerror'].append(str(e)[:300]))
        self.pg.on('console', lambda m: self.errs['console'].append(m.text[:200]) if m.type == 'error' else None)
        self.draft_reqs = []
        self.aborted = []
        self.latpeed = []
        pg = self.pg

        def route(r):
            u = r.request.url
            if u.startswith('http://127.0.0.1:8911/'):
                return r.continue_()
            if '/api/drafts' in u:
                try:
                    self.draft_reqs.append({'url': u, 'method': r.request.method, 'body': (r.request.post_data or '')[:2000]})
                except Exception as e:
                    self.draft_reqs.append({'url': u, 'err': str(e)})
                if api_ok and fake_code:
                    return r.fulfill(status=200, content_type='application/json',
                                     body=json.dumps({'code': fake_code}))  # 응답 본문은 정확히 {"code":"ABCD2345"}
                return r.fulfill(status=500, content_type='application/json', body=json.dumps({'ok': False, 'error': {'code': 'QA_FAKE'}}))
            if 'latpeed.com' in u:
                self.latpeed.append(u)
            self.aborted.append(u[:160])
            return r.abort()
        pg.route('**/*', route)

    def goto(self, url=URL):
        self.pg.goto(url, wait_until='load', timeout=60000)
        try:
            self.pg.wait_for_function("()=>{const g=document.getElementById('gate'); return !g || g.hidden; }", timeout=10000)
        except Exception:
            pass
        self.pg.wait_for_timeout(500)


def jclick(pg, sel, last=False):
    ok = pg.evaluate("""([sel,last])=>{const L=[...document.querySelectorAll(sel)]; const e=last?L[L.length-1]:L[0]; if(!e) return false; e.click(); return true;}""", [sel, last])
    if not ok:
        raise RuntimeError('jclick not found: ' + sel)
    return ok


HELLO = r"""()=>{let s=''; try{s=typeof hello==='function'?hello():'';}catch(e){} return s;}"""


def love_flow(pg, stk, worry=None, url=URL):
    pg.goto(url, wait_until='load', timeout=60000)
    try:
        pg.wait_for_function("()=>{const g=document.getElementById('gate'); return !g || g.hidden; }", timeout=10000)
    except Exception:
        pass
    pg.wait_for_timeout(400)
    pg.locator('#xtp button[data-t="love"]').click(); pg.wait_for_timeout(250)
    pg.fill('#xn', '검수'); pg.fill('#xy', '1994'); pg.fill('#xm', '07'); pg.fill('#xd', '21')
    pg.locator('#xs button', has_text='여성').click()
    jclick(pg, '#xi button[data-v="m"]')
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울'); if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} document.getElementById('xpq').value='서울특별시';}""")
    pg.fill('#xti', '오전 9:10'); pg.wait_for_timeout(200)
    jclick(pg, '#app [data-go]'); pg.wait_for_timeout(700)
    jclick(pg, f'#xa button[data-k="{stk}"]'); pg.wait_for_timeout(250)
    jclick(pg, '#hnext1'); pg.wait_for_timeout(500)
    if worry:
        pg.evaluate("""(w)=>{const e=document.getElementById('xw'); if(e){e.value=w; e.dispatchEvent(new Event('input',{bubbles:true})); e.dispatchEvent(new Event('change',{bubbles:true}));}}""", worry)
        pg.wait_for_timeout(250)
    jclick(pg, '#step [data-go]', last=True)
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=30000)
    pg.wait_for_timeout(700)


PATCH_OPEN = "()=>{window.__opened=[];window.open=function(u){window.__opened.push(u);return {set opener(v){},get opener(){return null}};};}"


def sheet_state(pg):
    return pg.evaluate("""()=>({code:(document.getElementById('pjdCode')||{}).innerText||null, okHidden:document.getElementById('pjdOk').hidden,
       loadHidden:document.getElementById('pjdLoad').hidden, badHidden:document.getElementById('pjdBad').hidden, askHidden:document.getElementById('pjdAsk').hidden,
       global:window.__pjDraftCode||null, err:(document.getElementById('pjdErr')||{}).innerText||'', title:(document.getElementById('pjdTitle')||{}).innerText||''})""")


def buy_990(pg):
    pg.locator('#prcards .pc[data-i="0"]').click(); pg.wait_for_timeout(200)
    pg.locator('#buy').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    pg.locator('#buy').click(); pg.wait_for_timeout(1500)


def buy_paid(pg, idx, worries):
    pg.locator(f'#prcards .pc[data-i="{idx}"]').click(); pg.wait_for_timeout(200)
    pg.locator('#buy').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
    pg.locator('#buy').click(); pg.wait_for_timeout(800)
    # ask view — 고민 칸
    ask = pg.evaluate("()=>({askHidden:document.getElementById('pjdAsk').hidden, need:document.querySelectorAll('#pjaF textarea').length, chips:[...document.querySelectorAll('#pjaC button')].slice(0,8).map(b=>b.innerText)})")
    tas = pg.locator('#pjaF textarea')
    for i in range(min(len(worries), tas.count())):
        tas.nth(i).fill(worries[i])
        pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
    go_disabled = pg.evaluate("()=>document.getElementById('pjaGo').disabled")
    pg.evaluate("()=>document.getElementById('pjaGo').click()")
    pg.wait_for_timeout(1500)
    return ask, go_disabled


print('=== T1 첫 화면 상단 <style>/CSS 원문 노출', flush=True)
with sync_playwright() as pw:
    c = Ctx(pw, fake_code='ABCD2345')
    pg = c.pg
    c.goto()
    top = pg.evaluate(r"""()=>{
      const vh=innerHeight, vw=innerWidth;
      const vis=[];
      const w=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false); let n;
      while((n=w.nextNode())){ const t=(n.nodeValue||'').trim(); if(!t) continue; const e=n.parentElement; if(!e) continue;
        const cs=getComputedStyle(e); if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0) continue;
        if(e.closest('script,style,noscript,template')) continue;
        const r=e.getBoundingClientRect(); if(r.width<=0||r.height<=0) continue;
        if(r.top<vh && r.bottom>0){ vis.push({t:t.slice(0,120), top:Math.round(r.top), tag:e.tagName, cls:String(e.className).slice(0,40), ff:cs.fontFamily.slice(0,30)}); }
      }
      const cssRe=/[{}]|color-scheme|--e\d|@media|font-family|;\s*$|z-index|px;|:root|display:|!important/;
      const hits=vis.filter(x=>cssRe.test(x.t));
      // 상단 꾸밈 글(신년 네 줄 등)이 실제로 스타일 적용된 요소인지: style 태그 수·짝
      const html=document.documentElement.outerHTML;
      const nOpen=(html.match(/<style[\s>]/g)||[]).length, nClose=(html.match(/<\/style>/g)||[]).length;
      const bodyText=document.body.innerText||'';
      const rawHits=bodyText.split('\n').map(s=>s.trim()).filter(s=>s && /[{}]|color-scheme|--e\d|@media|font-family|:\s*\w+;/.test(s)).slice(0,20);
      return {vh, vw, scrollY:scrollY, visCount:vis.length, visTop:vis.slice(0,25).map(x=>x.t), cssHits:hits.slice(0,20), cssHitCount:hits.length,
        styleOpen:nOpen, styleClose:nClose, rawCssTextLines:rawHits, bodyScrollWidth:document.documentElement.scrollWidth, innerWidth:innerWidth,
        title:document.title, bg:getComputedStyle(document.body).backgroundColor};
    }""")
    pg.screenshot(path=str(CAP / 't1_top_390.png'))
    # 스크롤 없이 최상단 첫 화면(390x844)에서 「<style>」 문자열·CSS 조각이 글자로 보이는지
    txt = pg.evaluate("()=>document.body.innerText.slice(0,600)")
    top['screenshot'] = str(CAP / 't1_top_390.png')
    top['first600'] = txt
    top['errors'] = c.errs
    res['t1_top'] = top
    print(json.dumps({k: top[k] for k in top if k not in ('first600',)}, ensure_ascii=False)[:2000], flush=True)
    print('first600:', repr(txt[:600]), flush=True)
    c.b.close()

print('\n=== T2 ?draft= (990 / 9,900 / 19,800 / 2,990)', flush=True)
with sync_playwright() as pw:
    c = Ctx(pw, fake_code='ABCD2345')
    pg = c.pg
    # 990
    love_flow(pg, 'solo', worry='새 인연은 언제쯤')
    pg.evaluate(PATCH_OPEN)
    buy_990(pg)
    s1 = sheet_state(pg)
    pg.screenshot(path=str(CAP / 't2_sheet_990.png'))
    jclick(pg, '#pjdGo'); pg.wait_for_timeout(600)
    o1 = pg.evaluate("()=>window.__opened.slice()")
    res['t2_draft']['990'] = {'sheet': s1, 'opened': o1, 'req': c.draft_reqs[-1] if c.draft_reqs else None}
    print(' 990', s1, o1, flush=True)
    # 9,900
    love_flow(pg, 'solo', worry='새 인연은 언제쯤')
    pg.evaluate(PATCH_OPEN)
    ask2, dis2 = buy_paid(pg, 1, ['새 인연은 언제쯤'])
    s2 = sheet_state(pg); jclick(pg, '#pjdGo'); pg.wait_for_timeout(600); o2 = pg.evaluate("()=>window.__opened.slice()")
    res['t2_draft']['9900'] = {'ask': ask2, 'goDisabledAfterFill': dis2, 'sheet': s2, 'opened': o2, 'req': c.draft_reqs[-1] if c.draft_reqs else None}
    print(' 9900', ask2, dis2, s2, o2, flush=True)
    # 19,800
    love_flow(pg, 'solo', worry='새 인연은 언제쯤')
    pg.evaluate(PATCH_OPEN)
    ask3, dis3 = buy_paid(pg, 2, ['새 인연은 언제쯤', '이 사람과 오래 갈까', '이별 후 언제쯤 마음이 편해질까'])
    s3 = sheet_state(pg); jclick(pg, '#pjdGo'); pg.wait_for_timeout(600); o3 = pg.evaluate("()=>window.__opened.slice()")
    res['t2_draft']['19800'] = {'ask': ask3, 'goDisabledAfterFill': dis3, 'sheet': s3, 'opened': o3, 'req': c.draft_reqs[-1] if c.draft_reqs else None}
    print(' 19800', ask3, dis3, s3, o3, flush=True)
    # 2,990 신년
    c.goto()
    pg.evaluate(PATCH_OPEN)
    pg.locator('.gqnew').first.click(); pg.wait_for_timeout(700)
    pg.fill('#nyY', '1995'); pg.fill('#nyM', '03'); pg.fill('#nyD', '14'); pg.fill('#nyTi', '오후 2:30'); pg.wait_for_timeout(300)
    pg.locator('#nyGo').click(); pg.wait_for_selector('#nyRes', timeout=20000); pg.wait_for_timeout(500)
    pg.locator('#nyBuy').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
    pg.locator('#nyBuy').click(); pg.wait_for_timeout(1500)
    s4 = sheet_state(pg)
    pg.screenshot(path=str(CAP / 't2_sheet_newyear2990.png'))
    jclick(pg, '#pjdGo'); pg.wait_for_timeout(600); o4 = pg.evaluate("()=>window.__opened.slice()")
    res['t2_draft']['newyear2990'] = {'sheet': s4, 'opened': o4, 'req': c.draft_reqs[-1] if c.draft_reqs else None}
    print(' newyear', s4, o4, flush=True)
    # 검증 요약
    exp = {'990': 'https://www.latpeed.com/products/nmmWR?draft=ABCD2345', '9900': 'https://www.latpeed.com/products/gm68X?draft=ABCD2345',
           '19800': 'https://www.latpeed.com/products/3yJN5?draft=ABCD2345', 'newyear2990': 'https://www.latpeed.com/products/edFxr?draft=ABCD2345'}
    for k, e in exp.items():
        got = res['t2_draft'][k]['opened']
        res['t2_draft'][k]['expect'] = e
        res['t2_draft'][k]['pass'] = (len(got) == 1 and got[0] == e)
    res['t2_draft']['requests'] = c.draft_reqs
    res['t2_draft']['real_external_hits'] = {'latpeed': c.latpeed, 'aborted_count': len(c.aborted), 'aborted_sample': c.aborted[:15]}
    res['t2_draft']['errors'] = c.errs
    print(' PASS:', {k: res['t2_draft'][k]['pass'] for k in exp}, flush=True)
    print(' errors', c.errs['pageerror'][:3], [e for e in c.errs['console'] if 'Failed to load resource' not in e][:3], flush=True)
    c.b.close()

print('\n=== T3 연애 4상태 카드 첫 줄 + 솔로 카드 캡처', flush=True)
CARD_JS = r"""()=>{
  const card=(i)=>document.querySelector('#prcards .pc[data-i="'+i+'"]');
  const li=(i)=>card(i)?[...card(i).querySelectorAll('li')].map(x=>x.innerText.trim()):[];
  return {t0:card(0)?(card(0).querySelector('b')||{}).innerText:null, t1:card(1)?(card(1).querySelector('b')||{}).innerText:null, t2:card(2)?(card(2).querySelector('b')||{}).innerText:null,
          li990:li(0), li9900:li(1), li19800:li(2)};
}"""
with sync_playwright() as pw:
    c = Ctx(pw, fake_code='ABCD2345')
    pg = c.pg
    for stk in ['solo', 'date', 'back', 'married']:
        love_flow(pg, stk, worry='새 인연은 언제쯤' if stk in ('solo', 'date') else None)
        d = pg.evaluate(CARD_JS)
        res['t3_cards'][stk] = d
        if stk == 'solo':
            pg.locator('#prcards').screenshot(path=str(CAP / 't3_solo_card_390.png'))
            pg.screenshot(path=str(CAP / 't3_solo_result_390.png'))
        if stk == 'married':
            pg.locator('#prcards').screenshot(path=str(CAP / 't3_married_card_390.png'))
        print(' ', stk, '| b:', d['t0'], '| li990[0]:', d['li990'][:2], flush=True)
    res['t3_cards']['errors'] = c.errs
    print(' errors', c.errs['pageerror'][:3], flush=True)
    c.b.close()

S.shutdown()
(B / 'qa' / 'qa_bundle_v3.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('\nSAVED qa/qa_bundle_v3.json')
