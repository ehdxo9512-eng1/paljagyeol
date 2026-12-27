# -*- coding: utf-8 -*-
"""v3.2 자산 390px 실측 — EN 표지(내 일간 그림 10종) · JA 지난 링크 제목 1줄 · 환불·메일 글씨체.

- EN: build/v32_en.html#newyear 를 390×844 로 열어 생일 10종(일간 10종) → .nx-cover 캡처 10장 + 이미지 로드 확인
- JA: qa/renders/ja_expired.html → h1 「保管期間が終了しました」 줄 수 1 확인
- 글씨체: 390px 에서 환불·메일 body computed font-family 와 실제 로드 폰트(document.fonts) 확인
결과: qa/v3_checks.json · qa/captures/en_cover_ilgan_*_390.png · qa/captures/ja_expired_h1_390.png
"""
import hashlib
import json
import os
import pathlib
import sys

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
BUILD = W / 'build'
QA = W / 'qa'
CAP = QA / 'captures'; CAP.mkdir(parents=True, exist_ok=True)
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa: E402

out = {'en_covers': {}, 'ja_expired_h1': {}, 'fonts': {}}

with sync_playwright() as pw:
    browser = pw.chromium.launch()

    # ---------- EN 표지 10종 (일간 그림) ----------
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(30000)
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)[:150]))
    page.goto((BUILD / 'v32_en.html').as_uri() + '#newyear', wait_until='load')
    page.wait_for_timeout(1500)
    page.evaluate("() => { if (typeof pjNewYearUnlock === 'function') pjNewYearUnlock(); }")
    seen = {}
    for d in range(1, 31):
        page.fill('#nyY', '1990'); page.fill('#nyM', '6'); page.fill('#nyD', str(d))
        page.click('#nyGo'); page.wait_for_timeout(350)
        try:
            page.wait_for_function("() => { const im=document.querySelector('#nyRes .nx-cover img') || document.querySelector('.nx-cover img'); return im && im.complete && im.naturalWidth>0; }", timeout=15000)
        except Exception:
            pass
        info = page.evaluate("() => { const im=document.querySelector('#nyRes .nx-cover img') || document.querySelector('.nx-cover img'); return im ? {src: im.getAttribute('src'), nw: im.naturalWidth, nh: im.naturalHeight} : null; }")
        if not info:
            continue
        name = info['src'].rsplit('/', 1)[-1]
        if name in seen:
            continue
        el = page.locator('#nyRes .nx-cover').first
        if el.count() == 0:
            el = page.locator('.nx-cover').first
        p = CAP / f'en_cover_ilgan_{len(seen)}_390.png'
        el.scroll_into_view_if_needed(); page.wait_for_timeout(150)
        el.screenshot(path=str(p))
        seen[name] = {'day': d, 'src': info['src'], 'naturalWidth': info['nw'], 'naturalHeight': info['nh'],
                      'png': str(p.relative_to(W)), 'md5': hashlib.md5(p.read_bytes()).hexdigest(),
                      'bytes': p.stat().st_size}
        print('cover', len(seen), d, name, info['nw'], info['nh'], flush=True)
        if len(seen) == 10:
            break
    imgs = page.evaluate("() => [...document.querySelectorAll('img')].filter(i=>i.src.includes('ilgan_')).map(i=>i.src)")
    out['en_covers'] = {
        'count': len(seen), 'covers': seen,
        'distinct_ilgan_files': sorted(seen.keys()),
        'all_10_loaded': len(seen) == 10 and all(v['naturalWidth'] > 0 for v in seen.values()),
        'page_w': page.evaluate('() => document.documentElement.scrollWidth'),
        'html_has_ilgan_D': "'ilgan_'+o.D+'.jpg" in (BUILD / 'v32_en.html').read_text(encoding='utf-8'),
        'pageerrors': errs[:5],
    }
    ctx.close()

    # ---------- JA 지난 링크 제목 1줄 ----------
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(30000)
    failed = []
    page.on('requestfailed', lambda r: failed.append(r.url[:120]))
    page.goto((QA / 'renders' / 'ja_expired.html').as_uri(), wait_until='load')
    page.wait_for_timeout(400)
    info = page.evaluate("""() => {
      const h=document.querySelector('h1'); const cs=getComputedStyle(h);
      const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.45;
      const r=h.getBoundingClientRect();
      const range=document.createRange(); range.selectNodeContents(h);
      const rects=[...range.getClientRects()].filter(x=>x.width>0);
      return {text:h.innerText, h1_h:Math.round(r.height), lineHeight:Math.round(lh), line_boxes:rects.length,
              lines_est:Math.max(1, Math.round(r.height/lh)), w:Math.round(r.width),
              scrollW:document.documentElement.scrollWidth, font:cs.fontFamily, fontSize:cs.fontSize};
    }""")
    el = page.locator('h1'); el.screenshot(path=str(CAP / 'ja_expired_h1_390.png'))
    out['ja_expired_h1'] = {**info, 'single_line': info['lines_est'] == 1 and info['line_boxes'] == 1,
                            'png': 'qa/captures/ja_expired_h1_390.png', 'failed_requests': failed[:5]}
    print('ja expired h1', out['ja_expired_h1'], flush=True)
    ctx.close()

    # ---------- 글씨체: 환불 ja/en · 메일 ja/en ----------
    for lg in ('ja', 'en'):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
        page = ctx.new_page(); page.set_default_timeout(30000)
        page.goto((QA / 'renders' / f'{lg}_refund.html').as_uri(), wait_until='load')
        try:
            page.wait_for_load_state('networkidle', timeout=8000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        fi = page.evaluate("""() => {
          const q=s=>document.querySelector(s); const b=q('body'), h=q('h1'), p=q('main p');
          const fam=e=>e?getComputedStyle(e).fontFamily:null;
          return {body_family:fam(b), h1_family:fam(h), p_family:fam(p),
                  body_font:getComputedStyle(b).fontFamily,
                  fonts_loaded:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+':'+f.weight).slice(0,20),
                  has_link:!!document.querySelector('link[href*="fonts.googleapis.com"]'),
                  noto_loaded:document.fonts.check('16px "Noto Sans KR"') && (document.fonts.check('16px "Noto Sans JP"'))};
        }""")
        page.goto((QA / 'renders' / f'{lg}_email.html').as_uri(), wait_until='load')
        try:
            page.wait_for_load_state('networkidle', timeout=8000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        mi = page.evaluate("""() => {
          const q=s=>document.querySelector(s); const b=q('body'), p=q('p'), card=b&&b.firstElementChild;
          const fam=e=>e?getComputedStyle(e).fontFamily:null;
          return {body_family:fam(b), p_family:fam(p), card_family:fam(card),
                  has_link:!!document.querySelector('link[href*="fonts.googleapis.com"]'),
                  fonts_loaded:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+':'+f.weight).slice(0,20)};
        }""")
        out['fonts'][lg] = {'refund': fi, 'email': mi}
        print('fonts', lg, json.dumps(out['fonts'][lg], ensure_ascii=False)[:600], flush=True)
        ctx.close()

    browser.close()

(QA / 'v3_checks.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('DONE')
