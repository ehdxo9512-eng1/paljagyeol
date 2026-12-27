# -*- coding: utf-8 -*-
"""가상 주문 렌더 PNG 캡처 + 390px 실측 — 390×844 · full_page (2026-12-27 overseas_server_v5).

qa/renders/{lang}_report.html · {lang}_report_hold_city.html · {lang}_report_hold_review.html · {lang}_report_oid27.html
  → qa/captures/{lang}_report_390.png · {lang}_report_hold_city_390.png · {lang}_report_hold_review_390.png · {lang}_report_oid27_390.png
측정: 가로 넘침 0 · 한글 0(innerText) · 콘솔 에러 0 · 페이지 에러 0 · 실패 요청 0 · 산세리프 폰트(계산된 font-family + document.fonts 로드)
v5 추가: Copy link 버튼(#copyBtn) 계산된 font-family · 실제 사용 플랫폼 폰트(CDP CSS.getPlatformFontsForNode) — #screenBtn(anchor) 과 같은 글씨체인지.
        주문번호 .v.oid 줄 수(range.getClientRects) — 19자 lt- · 27자 pj- 둘 다 1줄 · 넘침 0.
결과: qa/captures_manifest.json · qa/report_state_checks.json · qa/copy_font_checks.json · qa/order_id_wrap.json
"""
import hashlib
import json
import os
import pathlib
import re

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v5-2026-12-27')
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
    ('ja', 'report_oid27_html', 'ja_report_oid27', True),
    ('en', 'report_html', 'en_report', True),
    ('en', 'hold_city_html', 'en_report_hold_city', False),
    ('en', 'hold_review_html', 'en_report_hold_review', False),
    ('en', 'report_oid27_html', 'en_report_oid27', True),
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

COPY_FONT_JS = """() => {
  const b = document.getElementById('copyBtn');
  const s = document.getElementById('screenBtn');
  const msg = document.getElementById('stMsg');
  const cs = e => e ? getComputedStyle(e) : null;
  const cb = cs(b), sb = cs(s), mb = cs(msg);
  const info = e => e ? {fontFamily: cs(e).fontFamily, fontSize: cs(e).fontSize, fontWeight: cs(e).fontWeight,
                          letterSpacing: cs(e).letterSpacing, text: (e.innerText || '').trim().slice(0, 60),
                          visible: !e.hidden && e.offsetParent !== null} : null;
  return {copyBtn: info(b), screenBtn: info(s), stMsg: info(msg),
          copyFontMatchesBody: cb && cb.fontFamily === getComputedStyle(document.body).fontFamily,
          copyFontMatchesScreenBtn: cb && sb && cb.fontFamily === sb.fontFamily && cb.fontWeight === sb.fontWeight};
}"""

OID_JS = """() => {
  const v = document.querySelector('.v.oid');
  if (!v) return null;
  const r = v.getBoundingClientRect();
  const range = document.createRange(); range.selectNodeContents(v);
  const rects = [...range.getClientRects()];
  const cs = getComputedStyle(v);
  const row = v.closest('.row');
  return {text: v.textContent, len: v.textContent.length,
          vWidth: Math.round(r.width * 10) / 10, vHeight: Math.round(r.height * 10) / 10,
          lines: rects.length, lineWidths: rects.map(x => Math.round(x.width * 10) / 10),
          fontSize: cs.fontSize, whiteSpace: cs.whiteSpace, wordBreak: cs.wordBreak,
          rowWidth: Math.round(row.getBoundingClientRect().width * 10) / 10,
          avail: Math.round((row.getBoundingClientRect().width - row.querySelector('.k').getBoundingClientRect().width - 12) * 10) / 10,
          docScrollW: document.documentElement.scrollWidth, docClientW: document.documentElement.clientWidth};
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
copy_fonts = {}
oid_wrap = {}

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for lang, key, name, is_report in SHOTS:
        src = pathlib.Path(meta[lang][key])
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(30000)
        cdp = ctx.new_cdp_session(page)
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
            cf = page.evaluate(COPY_FONT_JS)
            try:
                cdp.send('DOM.enable'); cdp.send('CSS.enable')
                root = cdp.send('DOM.getDocument', {'depth': 1})['root']['nodeId']
                for sel, sk in (('#copyBtn', 'copyBtn'), ('#screenBtn', 'screenBtn')):
                    nid = cdp.send('DOM.querySelector', {'nodeId': root, 'selector': sel})['nodeId']
                    pf = cdp.send('CSS.getPlatformFontsForNode', {'nodeId': nid}).get('fonts', []) if nid else []
                    cf.setdefault('platform_fonts', {})[sk] = [{'family': f.get('familyName'), 'glyphs': f.get('glyphCount')} for f in pf]
            except Exception as e:
                cf['platform_fonts_error'] = str(e)[:200]
            entry['copy_font'] = cf
            copy_fonts[name] = cf
            oid = page.evaluate(OID_JS)
            entry['order_id'] = oid
            oid_wrap[name] = oid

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
            entry['states'] = st
            state_out[lang] = st
            page.evaluate("() => { state = JSON.parse(JSON.stringify(window.__baseState)); render(); clearTimeout(timer); }")
        manifest[name] = entry
        print(name, out_png.stat().st_size, dims, 'overflow!' if overflow else 'ok',
              'hangul', entry['hangul_text'], 'console', len(console_errors), 'pageerr', len(page_errors),
              'failed', failed[:2], 'oid', (entry.get('order_id') or {}).get('len'), (entry.get('order_id') or {}).get('lines'),
              'copyfont', (entry.get('copy_font') or {}).get('copyBtn', {}).get('fontFamily'), flush=True)
        ctx.close()
    browser.close()


(QA / 'captures_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'report_state_checks.json').write_text(json.dumps(state_out, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'copy_font_checks.json').write_text(json.dumps(copy_fonts, ensure_ascii=False, indent=1), encoding='utf-8')
(QA / 'order_id_wrap.json').write_text(json.dumps(oid_wrap, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
