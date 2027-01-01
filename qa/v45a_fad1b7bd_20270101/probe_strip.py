# -*- coding: utf-8 -*-
"""v45a 프로브 — 각 주제별 result strip 페이지(data-n, class, h2, mz-line, cap, height)와
문구(내년/2027/2026/nybr/footer)를 live(v45 0ccccb4d) vs v45a(fad1b7bd)로 나란히 출력."""
import json, os, pathlib, sys, time
from urllib.parse import urlsplit

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
from playwright.sync_api import sync_playwright

WD = pathlib.Path(__file__).resolve().parent.parent
LIVE = (WD / "tmp/live_index.html").read_bytes()
NEW = (WD / "src/index.html").read_bytes()

STRIP_JS = r"""() => {
 const strip=document.getElementById('strip');
 const mz=[...strip.querySelectorAll(':scope > .pg.mz')];
 const vis=e=>!!(e&&e.getClientRects().length && getComputedStyle(e).visibility!=='hidden' && getComputedStyle(e).display!=='none');
 const pages=mz.map(e=>{
   const r=e.getBoundingClientRect(); const q=s=>e.querySelector(s);
   const h2=q('h2'), line=q('.mz-line'), cap=q('.lk-cap'), cta=q('.mz-cta');
   const txt=e.innerText.replace(/\s+/g,' ').trim();
   return {n:e.getAttribute('data-n'), cls:e.className.trim(), h:+r.height.toFixed(1), w:+r.width.toFixed(1),
     h2: h2?h2.innerText.replace(/\s+/g,' ').trim():null, line: line?line.innerText.replace(/\s+/g,' ').trim():null,
     cap: cap?cap.innerText.replace(/\s+/g,' ').trim():null,
     cta: cta&&vis(cta)?cta.innerText.replace(/\s+/g,' ').trim():null,
     skVis: [...e.querySelectorAll('.mz-sk')].filter(vis).length,
     ovX: e.scrollWidth-e.clientWidth, ovY: e.scrollHeight-e.clientHeight,
     txtHasNaenae: txt.includes('내년'), txt: txt.slice(0,160)};
 });
 const alltxt = document.body.innerText || '';
 return {n:mz.length, pages,
   stripH: +strip.getBoundingClientRect().height.toFixed(1),
   nybr: (document.querySelector('.nybr')||{}).innerText,
   foot: [...document.querySelectorAll('.fcopy')].map(e=>e.innerText.trim()),
   overflow: Math.max(0, document.documentElement.scrollWidth-innerWidth),
   bodyNaenae: (alltxt.match(/내년/g)||[]).length,
   htmlCopy2026: (document.documentElement.outerHTML.match(/<span class="yr">2026<\/span>/g)||[]).length,
   htmlCopy2027: (document.documentElement.outerHTML.match(/<span class="yr">2027<\/span>/g)||[]).length
 };
}"""

TOPIC_WORRY = {"love": "그 사람과 다시 이어질 수 있을까요?", "work": "이직을 해도 될까요?", "wealth": "돈이 자꾸 새요", "relation": "도와줄 사람은 언제 나타날까요?"}


def new_page(browser, w, h, html):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 900 else 1,
                              locale="ko-KR", is_mobile=w < 900, has_touch=w < 900, timezone_id="Asia/Seoul")
    cors = {"Access-Control-Allow-Origin": "https://paljagyeol.com", "Access-Control-Allow-Credentials": "true"}

    def site(route, req):
        p = urlsplit(req.url).path
        if p == "/ev":
            return route.fulfill(status=204, body=b"")
        if p in ("/", "/index.html"):
            return route.fulfill(status=200, body=html, headers={"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"})
        return route.continue_()

    def api(route, req):
        p = urlsplit(req.url).path
        if p == "/api/kakao/coupon":
            return route.fulfill(status=200, body=b'{"state":"none"}', headers={"Content-Type": "application/json", **cors})
        if req.method != "GET":
            return route.fulfill(status=200, body=b'{"code":"QATEST01"}', headers={"Content-Type": "application/json", **cors})
        return route.continue_()

    ctx.route("https://paljagyeol.com/**", site)
    ctx.route("https://api.paljagyeol.com/**", api)
    ctx.route("https://www.latpeed.com/**", lambda r, q: r.abort())
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)[:200]))
    return ctx, page, errs


def flow(page, topic, worry, hopt_idx=0):
    page.goto("https://paljagyeol.com/?_cb=probe_%s_%d" % (topic, int(time.time() * 1000)), wait_until="load", timeout=60000)
    page.wait_for_timeout(900)
    page.locator('#xtp button[data-t="%s"]' % topic).click()
    page.wait_for_timeout(300)
    page.fill("#xy", "1997"); page.fill("#xm", "02"); page.fill("#xd", "28")
    page.wait_for_timeout(200)
    page.locator("#xs button", has_text="남성").click()
    page.wait_for_timeout(400)
    page.locator("#step button.gcta[data-go]").first.click()
    page.wait_for_selector("#hq1:not([hidden])", timeout=15000)
    page.wait_for_timeout(350)
    page.locator("#xa .hopt").nth(hopt_idx).click()
    page.wait_for_timeout(450)
    if not page.locator("#hq2").is_visible():
        if page.locator("#hnext1").is_visible():
            page.locator("#hnext1").click()
    page.wait_for_selector("#hq2:not([hidden])", timeout=12000)
    page.wait_for_timeout(350)
    if worry:
        page.fill("#xw", worry)
        page.wait_for_timeout(400)
    page.locator("#hq2 [data-go]").first.click()
    page.wait_for_function("()=>{const r=document.getElementById('result');const c=document.querySelector('#prcards .pc');const p=document.querySelector('#strip .pg[data-n=\"9\"]');return !!(r&&!r.hidden&&c&&p)}", timeout=60000)
    page.wait_for_timeout(1300)


def main():
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for label, html in (("live", LIVE), ("v45a", NEW)):
            for topic in ("love", "work", "wealth", "relation"):
                ctx, page, errs = new_page(b, 390, 844, html)
                try:
                    flow(page, topic, TOPIC_WORRY[topic])
                    st = page.evaluate(STRIP_JS)
                    st["errs"] = errs
                    out["%s_%s_390" % (label, topic)] = st
                    print(label, topic, "n", st["n"], "stripH", st["stripH"], "ov", st["overflow"], "naenae", st["bodyNaenae"], "copy2026", st["htmlCopy2026"])
                    for p in st["pages"]:
                        print("   ", p["n"], p["h"], "|", p["h2"], "|", p["cap"], "|", (p["line"] or "")[:40])
                    print("    nybr:", (st["nybr"] or "")[:50], "| foot:", st["foot"])
                except Exception as e:
                    print("ERR", label, topic, repr(e)[:300])
                    out["%s_%s_390" % (label, topic)] = {"error": repr(e)[:300]}
                finally:
                    ctx.close()
            # baby hopt 0 (자연 기다림 -> sta 0) and 2 (임신 중 -> sta 3, PB2)
            for hi, sta in ((0, 0), (2, 3)):
                ctx, page, errs = new_page(b, 390, 844, html)
                try:
                    flow(page, "baby", "아이 소식이 언제 올까요", hopt_idx=hi)
                    st = page.evaluate(STRIP_JS)
                    st["sta"] = page.evaluate("()=>document.getElementById('sta').value")
                    st["errs"] = errs
                    out["%s_baby_s%d_390" % (label, sta)] = st
                    print(label, "baby hopt", hi, "sta", st["sta"], "n", st["n"], "stripH", st["stripH"], "ov", st["overflow"], "naenae", st["bodyNaenae"])
                    for p in st["pages"]:
                        print("   ", p["n"], p["h"], "|", p["h2"], "|", p["cap"])
                except Exception as e:
                    print("ERR", label, "baby", hi, repr(e)[:300])
                    out["%s_baby_s%d_390" % (label, sta)] = {"error": repr(e)[:300]}
                finally:
                    ctx.close()
        b.close()
    (WD / "evidence/probe_strip.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
