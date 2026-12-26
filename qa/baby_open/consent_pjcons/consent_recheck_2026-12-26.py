# -*- coding: utf-8 -*-
"""라이브 paljagyeol.com 임신·아기(baby) 흐름 — 민감정보 동의 창이 결제 전에 반드시 거쳐지는지 Playwright 실측.
결제 제출 0: /api/drafts 요청은 라우트로 차단(abort)하고, 래피드 결제 페이지로는 진행하지 않는다."""
import json, time, pathlib
from playwright.sync_api import sync_playwright

OUT = pathlib.Path('/workspace/work/paljagyeol/baby-open-2026-12-26/consent_recheck_2026-12-26')
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://paljagyeol.com/?v=' + str(int(time.time()))
R = {}

def snap(pg):
    return pg.evaluate("""()=>{
      const q=id=>document.getElementById(id);
      const hidden=id=>{const e=q(id); return e? !!e.hidden : null};
      const c=q('pjcCk'),o=q('pjcOk');
      const buy=q('buy');
      return {
        url: location.href.slice(0,90),
        consHidden: hidden('pjcons'),
        consVisible: q('pjcons') ? (()=>{const e=q('pjcons'); const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return !e.hidden && cs.display!=='none' && cs.visibility!=='hidden' && r.width>0 && r.height>0;})() : null,
        ckChecked: c? c.checked : null, okDisabled: o? o.disabled : null,
        sheetHidden: hidden('pjDraft'),
        askHidden: hidden('pjdAsk'),
        buy: buy? {text:buy.innerText, disabled:buy.disabled, dataUrl:buy.getAttribute('data-url')} : null,
        topic: (window.__pjState||{}).topic||null,
        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth
      };
    }""")

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = ctx.new_page()
    errs = []; cerr = []; drafts = []; allreq = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: cerr.append(m.text[:200]) if m.type == 'error' else None)
    def onreq(r):
        allreq.append(r.method + ' ' + r.url[:120])
        if '/api/drafts' in r.url:
            drafts.append(r.method + ' ' + r.url[:120])
    pg.on('request', onreq)
    # /api/drafts 는 절대 서버로 보내지 않는다 (결제/풀이번호 발급 0)
    pg.route('**/api/drafts*', lambda route: (drafts.append('BLOCKED ' + route.request.url[:120]), route.abort()))

    pg.goto(BASE, wait_until='domcontentloaded', timeout=60000)
    pg.wait_for_timeout(2500)
    pg.click('#xtp button[data-t="baby"]')
    pg.wait_for_timeout(200)
    pg.fill('#xn', '테스트')
    pg.fill('#xy', '1992'); pg.fill('#xm', '08'); pg.fill('#xd', '14')
    pg.click('#xs button:nth-child(2)'); pg.wait_for_timeout(80)
    pg.click('#xpq'); pg.keyboard.type('서울', delay=5); pg.wait_for_timeout(800)
    pg.locator('#xpl li[data-v]').first.click(); pg.wait_for_timeout(200)
    pg.fill('#xti', '09:20'); pg.wait_for_timeout(120)
    pg.locator('.gcta').click()
    pg.wait_for_timeout(900)
    # 1단계: 임신 중
    pg.locator('#xa .hopt[data-k="preg"]').click(); pg.wait_for_timeout(150)
    R['step1'] = pg.evaluate("()=>document.querySelector('#step').innerText.replace(/\\n+/g,' | ').slice(0,300)")
    pg.locator('#hnext1').click(); pg.wait_for_timeout(400)
    R['step2'] = pg.evaluate("()=>document.querySelector('#step').innerText.replace(/\\n+/g,' | ').slice(0,400)")
    # 2단계: 고민 한 줄
    try:
        pg.fill('#xw', '남은 기간 마음 편히 지내려면 어떻게 할까요')
    except Exception as e:
        R['xw_fill_err'] = str(e)[:200]
        ch = pg.locator('#xq button').first
        ch.click(); pg.wait_for_timeout(150)
    pg.wait_for_timeout(120)
    pg.locator('#hq2 [data-go]').click()
    pg.wait_for_selector('#result:not([hidden])', timeout=30000)
    pg.wait_for_timeout(1500)

    R['after_result'] = pg.evaluate("""()=>{
      const lock=document.getElementById('lock');
      const pcs=[...document.querySelectorAll('#prcards .pc')].map(c=>({i:c.dataset.i, txt:(c.innerText||'').replace(/\\n+/g,' | ').slice(0,140), pressed:c.getAttribute('aria-pressed')}));
      const buy=document.getElementById('buy');
      return {pcs, buy: buy?{text:buy.innerText, disabled:buy.disabled, dataUrl:buy.getAttribute('data-url')}:null,
        lockVisible: lock? lock.offsetParent!==null:null,
        swap: document.getElementById('pjcons')? 'pjcons-exists':'no-pjcons',
        lockText: lock? lock.innerText.replace(/\\n+/g,' | ').slice(0,500):null};
    }""")
    R['snap_result_before_select'] = snap(pg)

    # ── 1) 990원 카드 선택 직후: 동의 창이 뜨나? (결제 버튼 누르기 전)
    pg.locator('#prcards .pc[data-i="0"]').click(); pg.wait_for_timeout(300)
    R['snap_990_selected'] = snap(pg)
    pg.screenshot(path=str(OUT / 'consent_01_990_selected_390.png'))
    R['step_990_buy_before_click'] = snap(pg)['buy']

    # ── 2) 990원 결제 버튼 클릭 (동의 전)
    pg.locator('#buy').click(); pg.wait_for_timeout(500)
    R['snap_990_after_buy_click'] = snap(pg)
    R['cons_modal_text'] = pg.evaluate("()=>document.getElementById('pjcons')?document.getElementById('pjcons').innerText.replace(/\\n+/g,' | '):null")
    pg.screenshot(path=str(OUT / 'consent_02_990_modal_390.png'))
    print('990 after buy click:', json.dumps(R['snap_990_after_buy_click'], ensure_ascii=False))
    print('drafts so far:', drafts)

    # 동의 체크 안 한 상태에서 '동의하고 계속하기' 클릭 시도(disabled) → 아무 일도 없어야
    pg.evaluate("()=>{const o=document.getElementById('pjcOk'); if(o) o.click();}")
    pg.wait_for_timeout(300)
    R['snap_990_after_ok_disabled_click'] = snap(pg)
    R['drafts_after_disabled_ok'] = list(drafts)
    print('after disabled-ok click:', json.dumps(R['snap_990_after_ok_disabled_click'], ensure_ascii=False), drafts)

    # 그만두기
    pg.locator('#pjcNo').click(); pg.wait_for_timeout(400)
    R['snap_990_after_no'] = snap(pg)
    print('after 그만두기:', json.dumps(R['snap_990_after_no'], ensure_ascii=False), drafts)

    # ── 3) 9,900원 카드 선택 → 결제 버튼 클릭 → 동의 창 다시
    pg.locator('#prcards .pc[data-i="1"]').click(); pg.wait_for_timeout(300)
    R['snap_9900_selected'] = snap(pg)
    pg.locator('#buy').click(); pg.wait_for_timeout(500)
    R['snap_9900_after_buy_click'] = snap(pg)
    pg.screenshot(path=str(OUT / 'consent_03_9900_modal_390.png'))
    print('9900 after buy click:', json.dumps(R['snap_9900_after_buy_click'], ensure_ascii=False), drafts)

    # ── 4) 동의 체크 → 동의하고 계속하기 → 시트가 열리는지(결제 진행 단계), 이때도 /api/drafts 0
    pg.locator('#pjcCk').check(); pg.wait_for_timeout(200)
    R['snap_9900_checked'] = snap(pg)
    pg.locator('#pjcOk').click(); pg.wait_for_timeout(700)
    R['snap_9900_after_agree'] = snap(pg)
    R['sheet_text_after_agree'] = pg.evaluate("()=>{const d=document.getElementById('pjDraft'); return d? d.innerText.replace(/\\n+/g,' | ').slice(0,400):null}")
    R['drafts_after_agree'] = list(drafts)
    pg.screenshot(path=str(OUT / 'consent_04_9900_after_agree_390.png'))
    print('after agree:', json.dumps(R['snap_9900_after_agree'], ensure_ascii=False))
    print('sheet text:', (R['sheet_text_after_agree'] or '')[:200])
    print('drafts after agree:', drafts)

    # 시트 닫기 (결제 진행 안 함)
    try:
        pg.locator('#pjdX').click(); pg.wait_for_timeout(300)
    except Exception as e:
        R['close_err'] = str(e)[:200]
    R['snap_after_close'] = snap(pg)
    R['drafts_final'] = list(drafts)
    R['allreq_drafts'] = [x for x in allreq if 'drafts' in x]
    R['allreq_latpeed'] = [x for x in allreq if 'latpeed' in x]
    R['errs'] = errs; R['cerrs'] = cerr[:5]
    print('FINAL drafts:', drafts, 'latpeed reqs:', R['allreq_latpeed'])
    ctx.close(); b.close()

(OUT / 'consent_result.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
print('saved', OUT / 'consent_result.json')
