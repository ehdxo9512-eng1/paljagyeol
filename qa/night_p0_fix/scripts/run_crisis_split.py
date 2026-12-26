#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v1 위기 109 E2E를 두 브라우저(각각 single-process 1 context)로 나눠 실행."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_e2e as E
from playwright.sync_api import sync_playwright

ARGS = ['--disable-features=BackForwardCache', '--single-process', '--no-zygote']
CAP = E.CAP


def part_a(b):
    E.reset_stats()
    ctx = E.new_ctx(b, 390, 844); page = ctx.new_page(); log = E.attach(page)
    E.fill_love(page, status='date', worry=None)
    E.pick_price_and_buy(page, 1)
    st0 = page.evaluate(E.STATE_JS)
    variants = ['없어지고 싶어요', '그냥 없어져 버리고 싶어요', '살 이유가 없어요',
                '눈을 안 뜨고 싶어요', '차라리 안 깨어났으면 좋겠어요']
    var_rows = []
    for i, txt in enumerate(variants):
        page.fill('#pjdAsk textarea', txt); page.wait_for_timeout(650)
        s = page.evaluate(E.STATE_JS)
        has109 = any('109' in w['text'] for w in s['pjaOut'])
        if i == 0:
            page.screenshot(path=str(CAP / 'crisis_109_ask_9900_390.png'))
        if '눈을' in txt:
            page.screenshot(path=str(CAP / 'crisis_109_ask_9900_v2_390.png'))
        var_rows.append({'text': txt, 'has109': has109, 'disabled': s['pjaGoDisabled'],
                         'out': [w['text'][:80] for w in s['pjaOut']]})
    page.evaluate("document.getElementById('pjaGo').click()"); page.wait_for_timeout(700)
    return {'askShown': st0['draftAsk'], 'variants': var_rows,
            'all109': all(v['has109'] for v in var_rows), 'allBlocked': all(v['disabled'] is True for v in var_rows),
            'draftsPost': E.stats()[0].get('POST /api/drafts', 0), 'pageerror': log['pageerror'][:2]}


def part_b(b):
    ctx2 = E.new_ctx(b, 390, 844); p2 = ctx2.new_page(); log = E.attach(p2)
    p2.goto(E.BASE, wait_until='load'); p2.wait_for_timeout(1000)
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
    ok = ('109' in w1['hint']) and (w1['q1'] == '')
    return {'hint': w1['hint'], 'q1': w1['q1'], 'ok': ok, 'pageerror': log['pageerror'][:2]}


with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    try:
        a = part_a(b)
    except Exception as e:
        a = {'error': repr(e)[:300]}
    try: b.close()
    except Exception: pass
    b2 = p.chromium.launch(args=ARGS)
    try:
        bb = part_b(b2)
    except Exception as e:
        bb = {'error': repr(e)[:300]}
    try: b2.close()
    except Exception: pass

out = {'case': '위기 「없어지고 싶어요」 외 변형 → 109 안내 + 결제 막힘', 'ask_9900': a, 'worry_step': bb,
       'pass': bool(a.get('askShown') and a.get('all109') and a.get('allBlocked') and a.get('draftsPost') == 0 and bb.get('ok'))}
(E.W / 'e2e/results_extra_crisis.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('crisis', 'PASS' if out['pass'] else 'FAIL', json.dumps(out, ensure_ascii=False)[:1200])
