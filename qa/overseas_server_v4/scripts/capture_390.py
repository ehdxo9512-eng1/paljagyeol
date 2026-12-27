# -*- coding: utf-8 -*-
"""가상 주문 렌더 PNG 캡처 + 390px 실측 — 390×844 · full_page (2026-12-27 overseas_server_v4).

qa/renders/{lang}_report.html · {lang}_report_hold_city.html · {lang}_report_hold_review.html
  → qa/captures/{lang}_report_390.png · {lang}_report_hold_city_390.png · {lang}_report_hold_review_390.png
측정: 가로 넘침 0 · 한글 0(innerText) · 콘솔 에러 0 · 페이지 에러 0 · 실패 요청 0 · 산세리프 폰트(계산된 font-family + document.fonts 로드)
report.html 은 JS 상태별 문구도 전부 확인(T 상태 바꿔 render() 호출 → innerText 한글 0 · 키 문구 표시)
결과: qa/captures_manifest.json · qa/report_state_checks.json
"""
import hashlib
import json
import os
import pathlib
import re
import sys

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v4-2026-12-27')
QA = W / 'qa'
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa: E402

KO_RE = re.compile(r'[가-힣]')
meta = json.loads((QA / 'render_meta.json').read_text(encoding='utf-8'))
J = json.loads((W / 'inputs' / 'report_hold_ja_en.json').read_text(encoding='utf-8'))

SHOTS = [
    ('ja', 'report_html', 'ja_report', True),
    ('ja', 'hold_city_html', 'ja_report_hold_city', False),
    ('ja', 'hold_review_html', 'ja_report_hold_review', False),
    ('en', 'report_html', 'en_report', True),
    ('en', 'hold_city_html', 'en_report_hold_city', False),
    ('en', 'hold_review_html', 'en_report_hold_review', False),
]

FONT_JS = """() => {
  const q = s => document.querySelector(s);
  const fam = e => e ? getComputedStyle(e).fontFamily : null;
  const loaded = [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ':' + f.weight);
  return {
    body: fam(q('body')), p: fam(q('p')), h1: fam(q('h1')), brand: fam(q('.brand')),
    status_title: fam(q('#stTitle')), summary: fam(q('summary')),
    fonts_loaded: [...new Set(loaded)].slice(0, 30),
    loaded_families: [...new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family))],
    has_google_link: !!document.querySelector('link[href*="fonts.googleapis.com"]'),
  };
}"""

STATE_TESTS = {
    'pending': {'patch': {'status': 'pending'}, 'keys': ['report.status.pending.title', 'report.status.pending.msg']},
    'failed': {'patch': {'status': 'failed'}, 'keys': ['report.status.failed.title', 'report.status.failed.msg']},
    'cancelled': {'patch': {'status': 'cancelled'}, 'keys': ['report.status.cancelled.title', 'report.status.cancelled.msg']},
    'refunded': {'patch': {'status': 'refunded', 'refundedAt': '2026-12-27T05:00:00+00:00'},
                 'keys': ['report.status.refunded.title', 'report.status.refunded.msg']},
    'pending_review': {'patch': {'pendingReview': True},
                       'keys': ['report.status.pending_review.title', 'report.status.pending_review.msg']},
    'screen_failed': {'patch': {'screenStatus': 'failed'},
                      'keys': ['report.status.screen_failed.title', 'report.status.retry_msg_fail']},
    'screen_processing': {'patch': {'screenStatus': 'processing'},
                          'keys': ['report.status.screen_processing.title', 'report.status.screen_processing.msg']},
    'screen_ready': {'patch': {}, 'keys': ['report.status.screen_ready.title', 'report.status.screen_ready.msg']},
    'refund_closed': {'patch': {'canRefund': False},
                      'keys': ['report.refund_closed.msg', 'report.refund_closed.hint']},
    'regen_used': {'patch': {'regenRemaining': 0}, 'keys': ['report.regen.used']},
}

manifest = {}
state_out = {}

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang, key, name, is_report in SHOTS:
        src = pathlib.Path(meta[lang][key])
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(30000)
        console_errors, page_errors, failed = [], [], []
        page.on('console', lambda m: console_errors.append(m.text[:200]) if m.type == 'error' else None)
        page.on('pageerror', lambda e: page_errors.append(str(e)[:200]))
        page.on('requestfailed', lambda r: failed.append(r.url[:120]))
        page.goto(src.as_uri(), wait_until='load')
        try:
            page.wait_for_load_state('networkidle', timeout=10000)
        except Exception:
            pass
        try:
            page.evaluate('() => document.fonts.ready')
        except Exception:
            pass
        page.wait_for_timeout(500)
        out_png = CAP / f'{name}_390.png'
        page.screenshot(path=str(out_png), full_page=True)
        dims = page.evaluate("() => ({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight, cw: document.documentElement.clientWidth})")
        overflow = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth")
        text = page.evaluate("() => document.body.innerText")
        fonts = page.evaluate(FONT_JS)
        entry = {
            'png': str(out_png.relative_to(W)), 'md5': hashlib.md5(out_png.read_bytes()).hexdigest(),
            'bytes': out_png.stat().st_size, 'page_w': dims['w'], 'page_h': dims['h'],
            'h_overflow': bool(overflow), 'hangul_text': len(KO_RE.findall(text)),
            'console_errors': console_errors[:5], 'page_errors': page_errors[:5], 'failed_requests': failed[:5],
            'fonts': fonts,
        }
        if is_report:
            st = {}
            page.evaluate("() => { window.__baseState = JSON.parse(JSON.stringify(state)); }")
            for sname, spec in STATE_TESTS.items():
                r = page.evaluate("""(spec) => {
                  state = Object.assign({}, window.__baseState, spec.patch);
                  render();
                  clearTimeout(timer);
                  const txt = document.body.innerText;
                  const visible = el => el && !el.hidden && el.offsetParent !== null;
                  const out = {text: txt, meta: document.getElementById('metaBox').textContent,
                               title: document.getElementById('stTitle').innerText,
                               msg: document.getElementById('stMsg').textContent,
                               refundCard: visible(document.getElementById('refundCard')),
                               refundClosedCard: visible(document.getElementById('refundClosedCard')),
                               regenCard: visible(document.getElementById('regenCard')),
                               regenLeft: document.getElementById('regenLeft').textContent,
                               screenBtn: visible(document.getElementById('screenBtn')),
                               copyBtn: visible(document.getElementById('copyBtn')),
                               retryBtn: visible(document.getElementById('retryBtn'))};
                  return out;
                }""", spec)
                txt = r['text']
                exp = lambda k: (J[lang][k].replace('{contact_email}', 'ehdxo9518@gmail.com')
                                 .replace('{refundedAt}', '').replace('{amount_text}', '$4.99' if lang == 'en' else '¥680'))
                st[sname] = {
                    'hangul': len(KO_RE.findall(txt)),
                    'keys_present': {k: ((exp(k).rstrip() in txt) or (exp(k) == r['regenLeft'])) for k in spec['keys']},
                    'title': r['title'], 'msg': r['msg'], 'meta': r['meta'],
                    'cards': {'refund': r['refundCard'], 'refund_closed': r['refundClosedCard'], 'regen': r['regenCard']},
                    'regenLeft': r['regenLeft'],
                    'buttons': {'screen': r['screenBtn'], 'copy': r['copyBtn'], 'retry': r['retryBtn']},
                }
            # 화면 상태 문구(ready)도 본문 전체 텍스트로 한 번 더
            entry['states'] = st
            state_out[lang] = st
            # 원래 상태(ready)로 되돌려 놓는다
            page.evaluate("() => { state = JSON.parse(JSON.stringify(window.__baseState)); render(); clearTimeout(timer); }")
        manifest[name] = entry
        print(name, out_png.stat().st_size, dims, 'overflow!' if overflow else 'ok',
              'hangul', entry['hangul_text'], 'console', len(console_errors), 'pageerr', len(page_errors),
              'failed', failed[:2], 'fonts', fonts['body'], '|', fonts['h1'], flush=True)
        ctx.close()
    browser.close()


(QA / 'captures_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'report_state_checks.json').write_text(json.dumps(state_out, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
