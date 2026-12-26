# -*- coding: utf-8 -*-
"""비(非)유산 책 무변경 확인 — 같은 주문을 v19·v20 html 로 각각 DOM 렌더해 쪽 글을 비교한다.
 (baby wait 자연 기다림 · baby mid 임신 중(20주) · baby care 시술 · love 연애 중)"""
import json, pathlib, sys
W = pathlib.Path('/workspace/work/paljagyeol/v20-loss-care-2026-12-27')
sys.path.insert(0, str(W / 'cs')); sys.path.insert(0, str(W / 'scripts'))
from checkout import pdfgen
from playwright.sync_api import sync_playwright
from items_200 import PEOPLE

V19HTML = pathlib.Path('/workspace/work/paljagyeol/v19-fix-2026-12-27/build/topic_maker_v2.v19.html')
V20HTML = (W / 'build/topic_maker_v2.v20.html').resolve()

CASES = [
    ('baby_wait_nonloss', 'baby', '자연스럽게 기다리고 있어요', None,
     ['기다리는 게 너무 힘들어요', '아이 기운이 가장 강한 때는 언제인가요?', '시험관을 준비하는데 마음이 편한 달이 있을까요?']),
    ('baby_mid_nonloss', 'baby', '지금 임신 중이에요', 20,
     ['임신 중인데 체력이 딸려요', '출산 준비는 언제부터 할까요?', '아이와 나는 어떤 결일까요?']),
    ('baby_early_nonloss', 'baby', '지금 임신 중이에요', 8,
     ['입덧이 너무 심해요', '아이 기운이 가장 강한 때는 언제인가요?', '출산 준비는 언제부터 할까요?']),
    ('love_dating', 'love', '연애 중이에요', None,
     ['지금 만나는 사람과 결혼까지 갈 수 있을까요?', '이 사람과 오래 갈까요?', '먼저 연락해도 괜찮을까요?']),
]

JS_READ = r"""() => {
  const pgs = Array.from(document.querySelectorAll('#strip > .pg'));
  return pgs.map(p => (p.innerText || '').replace(/\s+/g, ' ').trim());
}"""

def run(html, topic, label, week, qs, P):
    with sync_playwright() as p:
        b = pdfgen._launch(p)
        ctx = b.new_context(viewport={'width': 1200, 'height': 1600}, device_scale_factor=1.0)
        page = ctx.new_page(); page.set_default_timeout(60000)
        perr = []; page.on('pageerror', lambda e: perr.append(str(e)[:200]))
        page.goto(html.as_uri(), wait_until='domcontentloaded'); page.wait_for_timeout(200)
        page.click(f'button[data-t="{topic}"]'); page.wait_for_timeout(120)
        page.fill('#nm', P['name']); page.fill('#yy', str(P['y'])); page.fill('#mm', str(P['m'])); page.fill('#dd', str(P['d'])); page.fill('#tt', P['time'])
        try: page.select_option('#city', label=P['city'])
        except Exception: page.select_option('#city', index=0)
        page.check('#fem' if P['gender'] == 'female' else '#mal')
        opts = page.eval_on_selector_all('#sta option', 'els=>els.map(e=>e.textContent.trim())')
        chosen = [i for i, o in enumerate(opts) if o == label][0]
        page.select_option('#sta', index=chosen)
        if week and page.query_selector('#wk'): page.fill('#wk', str(week))
        for i, q in enumerate(qs[:3], 1): page.fill(f'#q{i}', q)
        page.click('#dr'); page.wait_for_timeout(450)
        page.fill('#fn', 'nonloss-check'); page.click('#mk')
        try:
            page.wait_for_function("""() => { const pr=document.getElementById('pr'); if(pr && !pr.disabled) return true;
                const er=document.getElementById('err'); if(er && !er.hidden && (er.textContent||'').trim()) return true;
                const msg=document.getElementById('msg'); if(msg && /CARDGEN_GUARD|ANS_GUARD|CARDGEN_FATAL/.test(msg.textContent||'')) return true; return false; }""", timeout=60000)
        except Exception: pass
        if page.get_attribute('#pr', 'disabled') is not None:
            msg = (page.inner_text('#msg') or '').strip(); err = (page.inner_text('#err') or '').strip()
            b.close(); return {'ok': False, 'error': (msg or err or 'disabled')[:400], 'perr': perr[-2:]}
        try: page.wait_for_function("() => { const n=document.querySelectorAll('#strip > .pg').length; return n>0 && n===window.__CARDMD_PAGES; }", timeout=15000)
        except Exception: pass
        txt = page.evaluate(JS_READ)
        meta = page.evaluate("() => (window.__CARDDATA && window.__CARDDATA.meta) ? {loss: !!window.__CARDDATA.meta.loss, sit: window.__CARDDATA.meta.sit, early: window.__CARDDATA.meta.early} : null")
        b.close()
        return {'ok': True, 'pages': len(txt), 'text': txt, 'meta': meta}

out = {}
for name, topic, label, week, qs in CASES:
    P = PEOPLE[topic]
    r19 = run(V19HTML, topic, label, week, qs, P)
    r20 = run(V20HTML, topic, label, week, qs, P)
    diffs = []
    if r19.get('ok') and r20.get('ok'):
        n = max(r19['pages'], r20['pages'])
        for i in range(n):
            a = r19['text'][i] if i < r19['pages'] else '<없음>'
            b = r20['text'][i] if i < r20['pages'] else '<없음>'
            if a != b:
                diffs.append({'page': i + 1, 'v19': a[:300], 'v20': b[:300]})
    out[name] = {'v19': {k: r19.get(k) for k in ('ok', 'pages', 'meta', 'error')}, 'v20': {k: r20.get(k) for k in ('ok', 'pages', 'meta', 'error')},
                 'identical': (r19.get('ok') and r20.get('ok') and r19['pages'] == r20['pages'] and not diffs), 'n_diff_pages': len(diffs), 'diffs': diffs[:5]}
    print(name, 'v19', r19.get('ok'), r19.get('pages'), r19.get('meta'), '| v20', r20.get('ok'), r20.get('pages'), r20.get('meta'),
          '| identical', out[name]['identical'], 'diffpages', len(diffs), flush=True)
    for d in diffs[:5]:
        print('   p%d v19: %s' % (d['page'], d['v19'][:160])); print('   p%d v20: %s' % (d['page'], d['v20'][:160]))
(W / 'out' / 'nonloss_check.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
