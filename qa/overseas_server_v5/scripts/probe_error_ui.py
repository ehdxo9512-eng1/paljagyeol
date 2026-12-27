# -*- coding: utf-8 -*-
"""v5 — 해외 report.html #errBox / regenErr 오류 문구 실제 브라우저 확인 (390×844).

qa/renders/{lang}_report.html 을 열고 window.fetch 를 가짜 응답(ok:false + 서버 한국어 error.message)으로 바꾼 뒤
다시 만들기(retry) · 환불(refund) · 생일 고치기(regenerate) 버튼을 실제로 눌러:
  · #errBox / #regenErr 가 보이는지(hidden=false · offsetParent)
  · 문구가 T.report.err.retry_fail / refund_fail / regen_fail 인지 · 한글 0 인지 · 서버 한국어 원문이 안 나오는지
결과: qa/error_ui_checks.json · qa/captures/{lang}_report_err_390.png
"""
import json
import os
import pathlib
import re

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v5-2026-12-27')
QA = W / 'qa'
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa: E402

KO = re.compile(r'[가-힣]')
J = json.loads((W / 'inputs' / 'report_hold_ja_en.json').read_text(encoding='utf-8'))
KO_MSG = {
    'retry': '결제 완료된 주문만 다시 만들 수 있습니다.',
    'refund': '이미 열람하거나 내려받은 맞춤 리포트는 단순 변심으로 취소할 수 없어요.',
    'regen': '무료 재생성은 1회까지 가능합니다. 추가 문의는 환불/고객센터로 부탁드려요.',
}

out = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang in ('ja', 'en'):
        src = QA / 'renders' / f'{lang}_report.html'
        ctx = browser.new_context(viewport={'width': 390, 'height': 844})
        page = ctx.new_page(); page.set_default_timeout(20000)
        page.on('dialog', lambda d: d.accept())
        page.goto(src.as_uri(), wait_until='load')
        try:
            page.evaluate('() => document.fonts.ready')
        except Exception:
            pass
        page.wait_for_timeout(400)
        res = {}
        # --- retry
        page.evaluate("""() => {
          window.__origFetch = window.fetch;
          window.fetch = async (url, opts) => {
            if (String(url).endsWith('/retry')) return { ok:false, status:409, json: async () => ({error:{code:'ORDER_NOT_PAID', message: window.__koMsgRetry}}) };
            return window.__origFetch(url, opts);
          };
          window.__koMsgRetry = %s;
          state = Object.assign({}, state, {screenStatus:'failed'});
          render(); clearTimeout(timer);
        }""" % json.dumps(KO_MSG['retry'], ensure_ascii=False))
        page.click('#retryBtn')
        page.wait_for_timeout(400)
        r = page.evaluate("""() => { const e = document.getElementById('errBox');
          return {hidden:e.hidden, visible: !e.hidden && e.offsetParent !== null, text:e.textContent,
                  bodyHasServerMsg: document.body.innerText.includes(window.__koMsgRetry)}; }""")
        r['expected'] = J[lang]['report.err.retry_fail']
        r['ok'] = (r['visible'] and r['text'] == r['expected'] and len(KO.findall(r['text'])) == 0 and not r['bodyHasServerMsg'])
        res['retry'] = r
        page.screenshot(path=str(CAP / f'{lang}_report_err_390.png'), full_page=True)
        # --- refund
        page.evaluate("""() => {
          window.fetch = async (url, opts) => {
            if (String(url).endsWith('/refund')) return { ok:false, status:409, json: async () => ({error:{code:'ALREADY_OPENED', message: window.__koMsgRefund}}) };
            return window.__origFetch(url, opts);
          };
          window.__koMsgRefund = %s;
          state = Object.assign({}, state, {screenStatus:'ready', canRefund:true});
          render(); clearTimeout(timer);
          document.getElementById('refundCard').hidden = false;
          document.getElementById('refundDetails').open = true;
        }""" % json.dumps(KO_MSG['refund'], ensure_ascii=False))
        page.wait_for_timeout(150)
        page.click('#refundBtn')
        page.wait_for_timeout(400)
        r = page.evaluate("""() => { const e = document.getElementById('errBox');
          return {hidden:e.hidden, visible: !e.hidden && e.offsetParent !== null, text:e.textContent,
                  bodyHasServerMsg: document.body.innerText.includes(window.__koMsgRefund)}; }""")
        r['expected'] = J[lang]['report.err.refund_fail']
        r['ok'] = (r['visible'] and r['text'] == r['expected'] and len(KO.findall(r['text'])) == 0 and not r['bodyHasServerMsg'])
        res['refund'] = r
        # --- regenerate
        page.evaluate("""() => {
          window.fetch = async (url, opts) => {
            if (String(url).endsWith('/regenerate')) return { ok:false, status:409, json: async () => ({error:{code:'FREE_REGENERATION_EXHAUSTED', message: window.__koMsgRegen}}) };
            return window.__origFetch(url, opts);
          };
          window.__koMsgRegen = %s;
          state = Object.assign({}, state, {screenStatus:'ready', regenRemaining:1});
          render(); clearTimeout(timer);
          document.getElementById('regenCard').hidden = false;
          document.getElementById('regenDetails').open = true;
          document.getElementById('fixY').value = '1990'; document.getElementById('fixM').value = '6'; document.getElementById('fixD').value = '15';
        }""" % json.dumps(KO_MSG['regen'], ensure_ascii=False))
        page.wait_for_timeout(150)
        page.click('#regenBtn')
        page.wait_for_timeout(400)
        r = page.evaluate("""() => { const e = document.getElementById('regenErr');
          return {hidden:e.hidden, visible: !e.hidden && e.offsetParent !== null, text:e.textContent,
                  bodyHasServerMsg: document.body.innerText.includes(window.__koMsgRegen)}; }""")
        r['expected'] = J[lang]['report.err.regen_fail']
        r['ok'] = (r['visible'] and r['text'] == r['expected'] and len(KO.findall(r['text'])) == 0 and not r['bodyHasServerMsg'])
        res['regen'] = r
        out[lang] = res
        print(lang, {k: (v['ok'], v['visible'], v['text']) for k, v in res.items()}, flush=True)
        ctx.close()
    browser.close()

(QA / 'error_ui_checks.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE', all(v['ok'] for r in out.values() for v in r.values()))
