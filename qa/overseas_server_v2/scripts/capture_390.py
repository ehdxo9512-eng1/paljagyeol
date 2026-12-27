# -*- coding: utf-8 -*-
"""가상 주문 렌더 PNG 캡처 — 390×844 뷰포트 · full_page (2026-12-27 overseas_server_v2).

qa/renders/{lang}_{email,newyear_screen,expired,404,refund}.html → qa/captures/{...}_390.png
결과: qa/captures_manifest.json
"""
import hashlib
import json
import pathlib
import sys

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v2-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(OUT))
from checkout import pdfgen  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

meta = json.loads((QA / 'render_meta.json').read_text(encoding='utf-8'))
SHOTS = [
    ('ja', 'email_html', 'ja_email'),
    ('ja', 'screen_html', 'ja_newyear_screen'),
    ('ja', 'expired_html', 'ja_expired'),
    ('ja', '404_html', 'ja_404'),
    ('ja', 'refund_html', 'ja_refund'),
    ('en', 'email_html', 'en_email'),
    ('en', 'screen_html', 'en_newyear_screen'),
    ('en', 'expired_html', 'en_expired'),
    ('en', '404_html', 'en_404'),
    ('en', 'refund_html', 'en_refund'),
]
manifest = {}
with sync_playwright() as pw:
    browser = pdfgen._launch(pw)
    for lang, key, name in SHOTS:
        src = pathlib.Path(meta[lang][key])
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        page = ctx.new_page()
        page.set_default_timeout(30000)
        failed = []
        page.on('requestfailed', lambda r: failed.append(r.url[:120]))
        page.goto(src.as_uri(), wait_until='load')
        try:
            page.wait_for_load_state('networkidle', timeout=8000)
        except Exception:
            pass
        page.wait_for_timeout(400)
        out = CAP / f'{name}_390.png'
        page.screenshot(path=str(out), full_page=True)
        dims = page.evaluate("() => ({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight})")
        overflow = page.evaluate("() => document.documentElement.scrollWidth > 390")
        extra = {}
        if name.endswith('newyear_screen'):
            # 첫 화면(390×844) · 마지막 화면(footer1 빈 줄 없음 확인) · footer 문단만
            page.evaluate('() => window.scrollTo(0, 0)'); page.wait_for_timeout(200)
            top = CAP / f'{name}_top390.png'
            page.screenshot(path=str(top), full_page=False)
            page.evaluate('() => window.scrollTo(0, document.documentElement.scrollHeight)'); page.wait_for_timeout(200)
            foot = CAP / f'{name}_foot390.png'
            page.screenshot(path=str(foot), full_page=False)
            el = page.query_selector('p.scr-f')
            elem = CAP / f'{name}_scr_f.png'
            if el:
                el.screenshot(path=str(elem))
            extra = {'top': str(top.relative_to(W)), 'foot': str(foot.relative_to(W)),
                     'scr_f_elem': str(elem.relative_to(W)) if el else None,
                     'scr_f_text': page.evaluate("() => { const e=document.querySelector('p.scr-f'); return e? {html:e.innerHTML, text:e.innerText, h:Math.round(e.getBoundingClientRect().height), br:e.querySelectorAll('br').length} : null; }")}
        manifest[name] = {'png': str(out.relative_to(W)), 'md5': hashlib.md5(out.read_bytes()).hexdigest(),
                          'bytes': out.stat().st_size, 'page_w': dims['w'], 'page_h': dims['h'],
                          'h_overflow': bool(overflow), 'failed_requests': failed[:5], **extra}
        print(name, out.stat().st_size, dims, 'overflow' if overflow else 'ok', failed[:2],
              ('scr-f: ' + json.dumps(extra.get('scr_f_text'), ensure_ascii=False)) if extra else '', flush=True)
        ctx.close()
    browser.close()
(QA / 'captures_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
