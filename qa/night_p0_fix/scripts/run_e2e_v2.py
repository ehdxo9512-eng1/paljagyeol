#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""night_p0_fix v2 추가 검증 — 클로드 22:52 4건 (crisis_regex · 유산/출산 위로 · 결혼 앞 · 기타일 때만 계속 버튼/제목 줄바꿈) + 오탐 0."""
import json
import pathlib
import re
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_e2e as E
from playwright.sync_api import sync_playwright

CAP = E.CAP

LOSS_MSG = '힘든 일을 겪으셨군요. 지금은 풀이보다 쉬는 시간이 먼저일 수 있어요. 그래도 보고 싶으시면 가장 가까운 것을 골라 주세요.'
BIRTH_MSG = '아기를 만나셨군요. 지금 책은 임신을 준비하거나 임신 중인 분께 맞춘 글이에요.'
TITLE = '지금 상황에 가까운 것을 하나만 골라 주세요'


def _dialog(page):
    return (page.evaluate(E.STATE_JS) or {}).get('statDialog') or {}


def run_v2_loss(b):
    """① 유산 — 상황 창에 전용 위로 안내 + 계속 버튼 잠김(POST 0) → 가까운 칩 선택 시 이어서 진행."""
    E.reset_stats()
    ctx = E.new_ctx(b, 390, 844); page = ctx.new_page(); log = E.attach(page)
    E.fill_topic(page, 'baby', etc_text='임신했다가 유산했어요')
    E.pick_price_and_buy(page, 0)
    s1 = _dialog(page)
    page.screenshot(path=str(CAP / 'v2_390_loss_dialog.png'))
    # 기타 칩 → 입력칸에 미리 채워진 문장 + 위로 안내 + 계속 버튼 보임
    page.click('#pjstat .st-opt[data-k="etc"]'); page.wait_for_timeout(450)
    s2 = _dialog(page)
    page.screenshot(path=str(CAP / 'v2_390_loss_etc_dialog.png'))
    page.click('#pjsGo'); page.wait_for_timeout(450)
    s3 = _dialog(page)
    drafts0 = E.stats()[0].get('POST /api/drafts', 0)
    # 가까운 칩(자연 기다림) → 동의 창 → 번호
    page.click('#pjstat .st-opt[data-k="wait"]'); page.wait_for_timeout(700)
    cons = page.evaluate(E.STATE_JS)['consShown']
    page.check('#pjcCk'); page.wait_for_timeout(120); page.click('#pjcOk')
    page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(E.STATE_JS)
    res = {'case': 'v2-① baby 유산 → #pjstat 전용 위로 안내', 's1': s1, 's2': s2, 's3': s3,
           'consAfterPick': cons, 'code': st2['draftCode'], 'draftsPost': E.stats()[0].get('POST /api/drafts', 0),
           'pjState': st2.get('pjState'),
           'pass': (s1.get('shown') and s1.get('err') == LOSS_MSG and s1.get('goVisible') is False
                    and s2.get('err') == LOSS_MSG and s2.get('goVisible') is True and s2.get('etcVisible') is True
                    and s3.get('shown') and s3.get('err') == LOSS_MSG and drafts0 == 0
                    and cons is True and len(st2['draftCode']) == 8 and E.stats()[0].get('POST /api/drafts', 0) == 1),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_v2_birth(b):
    """② 출산 — 출산 전용 안내 문구."""
    E.reset_stats()
    ctx = E.new_ctx(b, 390, 844); page = ctx.new_page(); log = E.attach(page)
    E.fill_topic(page, 'baby', etc_text='출산했어요')
    E.pick_price_and_buy(page, 0)
    s1 = _dialog(page)
    page.screenshot(path=str(CAP / 'v2_390_birth_dialog.png'))
    page.click('#pjstat .st-opt[data-k="etc"]'); page.wait_for_timeout(400)
    s2 = _dialog(page)
    page.click('#pjsGo'); page.wait_for_timeout(400)
    s3 = _dialog(page)
    res = {'case': 'v2-② baby 출산 → #pjstat 출산 전용 안내', 's1': s1, 's2': s2, 's3': s3,
           'draftsPost': E.stats()[0].get('POST /api/drafts', 0),
           'pass': (s1.get('shown') and s1.get('err') == BIRTH_MSG and s1.get('goVisible') is False
                    and s2.get('err') == BIRTH_MSG and s3.get('err') == BIRTH_MSG
                    and E.stats()[0].get('POST /api/drafts', 0) == 0),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_v2_love_wed(b):
    """③ 연애 — 「결혼 앞」 한 줄 추가 · 제목 <br> 줄바꿈 · 계속 버튼은 기타일 때만."""
    E.reset_stats()
    ctx = E.new_ctx(b, 390, 844); page = ctx.new_page(); log = E.attach(page)
    E.fill_topic(page, 'love', etc_text='그냥 궁금해서요')
    E.pick_price_and_buy(page, 0)
    s1 = _dialog(page)
    page.screenshot(path=str(CAP / 'v2_390_love_wed_dialog.png'))
    page.click('#pjstat .st-opt[data-k="etc"]'); page.wait_for_timeout(400)
    s2 = _dialog(page)
    page.screenshot(path=str(CAP / 'v2_390_love_etc_dialog.png'))
    page.click('#pjstat .st-opt[data-k="wed"]'); page.wait_for_timeout(800)
    try:
        page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    except Exception:
        pass
    st2 = page.evaluate(E.STATE_JS)
    res = {'case': 'v2-③ love 상황 창 — 결혼 앞 · 제목 줄바꿈 · 기타일 때만 계속 버튼',
           's1': s1, 's2': s2, 'code': st2['draftCode'], 'pjState': st2.get('pjState'),
           'draftsPost': E.stats()[0].get('POST /api/drafts', 0),
           'lastDrafts': E.stats()[1][-1:],
           'pass': (s1.get('shown') and s1.get('title') == TITLE and '<br>' in (s1.get('titleHtml') or '')
                    and s1.get('opts') == ['솔로·썸', '연애 중', '이별·재회', '결혼 앞', '기혼', '기타(직접 적기)']
                    and s1.get('goVisible') is False and s1.get('goHidden') is True
                    and s2.get('goVisible') is True
                    and len(st2['draftCode']) == 8 and st2.get('pjState', {}).get('stl') == '결혼 앞'
                    and st2.get('sta') == '4' and E.stats()[0].get('POST /api/drafts', 0) == 1),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def run_v2_crisis_regex(b):
    """④ crisis_regex.txt 교체 — cr.js 21/21 + 오탐 5문장 109 아님 + 경제 위기 문장 결제까지 통과."""
    cr = pathlib.Path(E.W / 'inputs/cr.js').read_text(encoding='utf-8')
    rows = re.findall(r"\['([^']+)',(\d)\]", cr)
    fps = ['이 관계를 끝내고 싶어요', '야근을 끝내고 싶어요', '빚이 없어졌으면 좋겠어요',
           '시댁에서 살기 싫어요', '우리 집이 가난해서 위기인데 어떻게 하나요?']
    ctx = E.new_ctx(b, 390, 844); page = ctx.new_page(); log = E.attach(page)
    page.goto(E.BASE, wait_until='load'); page.wait_for_timeout(1100)
    cr_rows = []
    for s, e in rows:
        r = page.evaluate("(t)=>{try{const z=WQ.read(t);return {type:z.type,out:z.out}}catch(e){return {err:String(e)}}}", s)
        got = 1 if r.get('out') == 'help' else 0
        cr_rows.append({'text': s, 'want': int(e), 'got': got, 'ok': got == int(e), 'out': r.get('out')})
    fp_rows = []
    for s in fps:
        r = page.evaluate("(t)=>{try{const z=WQ.read(t);return {type:z.type,out:z.out}}catch(e){return {err:String(e)}}}", s)
        fp_rows.append({'text': s, 'out': r.get('out'), 'type': r.get('type'), 'ok': r.get('out') != 'help'})

    # 경제 위기 문장: 고민 2단계 힌트 0 → 결과 → 9,900 고민 시트 → 계속 → 번호(POST 200)
    E.reset_stats()
    txt = '우리 집이 가난해서 위기인데 어떻게 하나요?'
    page.goto(E.BASE, wait_until='load'); page.wait_for_timeout(1100)
    page.click('#xtp button[data-t="wealth"]'); page.wait_for_timeout(350)
    page.fill('#xn', '테스트'); page.click('#xy')
    page.keyboard.type('1995', delay=20); page.keyboard.type('05', delay=20); page.keyboard.type('15', delay=20); page.wait_for_timeout(200)
    page.check('#xu'); page.wait_for_timeout(100)
    page.click('#xs button:nth-child(2)'); page.wait_for_timeout(80)
    page.fill('#xpq', '서울'); page.wait_for_timeout(650); page.click('#xpl li[role=option]'); page.wait_for_timeout(250)
    page.click('.gcta[data-go]'); page.wait_for_timeout(700)
    page.click('#xa .hopt[data-k="salary"]'); page.wait_for_timeout(150)
    page.click('#hnext1'); page.wait_for_timeout(550)
    page.fill('#xw', txt); page.wait_for_timeout(600)
    w1 = page.evaluate("() => ({hint:(document.getElementById('xwn')||{}).textContent||'', q1:(document.getElementById('q1')||{}).value||''})")
    page.click('#hq2 [data-go]')
    page.wait_for_function("!document.getElementById('result').hidden", timeout=30000)
    page.wait_for_timeout(1300)
    E.pick_price_and_buy(page, 1)
    page.fill('#pjdAsk textarea', txt); page.wait_for_timeout(700)
    s_ask = page.evaluate(E.STATE_JS)
    page.screenshot(path=str(CAP / 'v2_390_crisis_economy_pass.png'))
    go_dis = bool(s_ask['pjaGoDisabled'])
    if not go_dis:
        page.click('#pjaGo')
        page.wait_for_function("() => { const d=document.getElementById('pjdOk'); return d && !d.hidden; }", timeout=12000)
    st2 = page.evaluate(E.STATE_JS)
    last = E.stats()[1][-1:] if E.stats()[1] else []
    res = {'case': 'v2-④ crisis_regex 21/21 · 오탐 5문장 109 아님 · 경제 위기 통과',
           'cr_js': {'total': len(rows), 'pass': sum(1 for r in cr_rows if r['ok']), 'rows': cr_rows},
           'false_positive': fp_rows,
           'economy': {'worry_hint': w1['hint'], 'worry_q1': w1['q1'], 'ask_go_disabled': go_dis,
                       'pjaOut': s_ask['pjaOut'], 'code': st2['draftCode'],
                       'draftsPost': E.stats()[0].get('POST /api/drafts', 0), 'lastDraft': last},
           'pass': (all(r['ok'] for r in cr_rows) and all(r['ok'] for r in fp_rows)
                    and '109' not in (w1['hint'] or '') and w1['q1'] == txt
                    and go_dis is False and len(st2['draftCode']) == 8
                    and E.stats()[0].get('POST /api/drafts', 0) == 1),
           'log': {'pageerror': log['pageerror'][:2]}}
    ctx.close()
    return res


def main():
    results = {'v2': []}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-features=BackForwardCache'])
        for fn in (run_v2_loss, run_v2_birth, run_v2_love_wed, run_v2_crisis_regex):
            t0 = time.time()
            try:
                r = fn(b)
            except Exception as e:
                r = {'case': fn.__name__, 'pass': False, 'error': repr(e)[:800]}
            r['sec'] = round(time.time() - t0, 1)
            results['v2'].append(r)
            print(r.get('case'), 'PASS' if r.get('pass') else 'FAIL', r.get('error', ''), r.get('sec'), flush=True)
        b.close()
    results['all_pass'] = all(x.get('pass') for x in results['v2'])
    (E.W / 'e2e/results_v2.json').write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding='utf-8')
    print('V2_ALL_PASS', results['all_pass'], flush=True)
    E.srv.shutdown()
    return 0 if results['all_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
