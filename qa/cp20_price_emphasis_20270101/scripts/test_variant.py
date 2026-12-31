# -*- coding: utf-8 -*-
"""cp20_price_emphasis 격리 검증 — 라이브 무변경.

- 대상: variant_cp20_price_emphasis.html (라이브 98ede735 원본에서 빌드)
- 대조(before): src/live_index.html (98ede735 그대로)
- API 모킹: /api/kakao/coupon → ready | none | used | off (Playwright route, 외부 결제 0)
- 검증: 390×844 · 320×568 / ready·none·used·off / 가로넘침 0 / pageerror 0 /
        알약 잉크 정중앙 오차 ≤1px (DSF3 픽셀 실측) / 전·후 비교 이미지
"""
import json
import math
import os
import pathlib
import re
import sys
import time

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

WD = pathlib.Path(__file__).resolve().parent.parent
LIVE = (WD / "src" / "live_index.html").read_bytes()
VAR_PATH = pathlib.Path(os.environ.get("TEST_HTML") or (WD / "variant_cp20_price_emphasis.html"))
VAR = VAR_PATH.read_bytes()
OUT_JSON = pathlib.Path(os.environ.get("TEST_OUT") or (WD / "evidence" / "test_results.json"))
SECTIONS = set((os.environ.get("TEST_SECTIONS") or "ready,reg,before,pills").split(","))
SH = WD / "shots"
EV = WD / "evidence"
SH.mkdir(exist_ok=True)
EV.mkdir(exist_ok=True)

COUPON_ITEMS = {
    "topic_990": {"amount": 792, "url": "https://www.latpeed.com/products/nmmWR?coupon_code=KAKAO20"},
    "newyear_990": {"amount": 2392, "url": "https://www.latpeed.com/products/edFxr?coupon_code=KAKAO20"},
    "topic_9900": {"amount": 7920, "url": "https://www.latpeed.com/products/gm68X?coupon_code=KAKAO20"},
    "topic_19800": {"amount": 15840, "url": "https://www.latpeed.com/products/3yJN5?coupon_code=KAKAO20"},
}

DEADLINE_RE = r"(까지|마감|남은|남아|한정|소진|임박|선착순|개\s*남|D-\d)"
ALLOWED_STRUCK = {"990원", "2,990원", "9,900원", "19,800원"}

R = {"started_at": time.strftime("%Y-%m-%d %H:%M:%S KST"), "checks": {}, "shots": [], "pills": {}}
if OUT_JSON.exists():
    try:
        prev = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        R = prev
    except Exception:
        pass
R["html_md5"] = __import__("hashlib").md5(VAR).hexdigest()
R["html_bytes"] = len(VAR)
FAILS = [k for k, v in R["checks"].items() if not v.get("pass")]


def add(name, ok, detail=None):
    R["checks"][name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        FAILS.append(name)
    print(("PASS " if ok else "FAIL ") + name, json.dumps(detail, ensure_ascii=False)[:260], flush=True)


def make_ctx(browser, html, state, w, h, dsf=2):
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dsf, locale="ko-KR",
                              is_mobile=w < 800, has_touch=w < 800, timezone_id="Asia/Seoul")

    def api(route, req):
        u = req.url
        hdr = {"Access-Control-Allow-Origin": "https://paljagyeol.com", "Access-Control-Allow-Credentials": "true"}
        if u.split("?")[0].endswith("/api/kakao/coupon"):
            body = {"state": state}
            if state == "ready":
                body["items"] = COUPON_ITEMS
            return route.fulfill(status=200, content_type="application/json", headers=hdr, body=json.dumps(body))
        if u.split("?")[0].endswith("/api/kakao/free-trial"):
            return route.fulfill(status=200, content_type="application/json", headers=hdr, body=json.dumps({"state": "off"}))
        if u.split("?")[0].endswith("/api/auth/me"):
            return route.fulfill(status=200, content_type="application/json", headers=hdr, body=json.dumps({"loggedIn": state == "ready"}))
        if u.split("?")[0].endswith("/api/reviews"):
            return route.fulfill(status=200, content_type="application/json", headers=hdr, body=json.dumps({"items": [], "total": 0}))
        return route.fulfill(status=404, content_type="application/json", headers=hdr, body=b"{}")

    def site(route, req):
        from urllib.parse import urlsplit
        p = urlsplit(req.url).path
        if p in ("/", "/index.html"):
            return route.fulfill(status=200, body=html, headers={"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"})
        if p == "/ev":
            return route.fulfill(status=204, body=b"")
        if p.endswith(".html"):
            return route.fulfill(status=404, body=b"")
        return route.continue_()

    ctx.route("https://api.paljagyeol.com/**", api)
    ctx.route("https://paljagyeol.com/**", site)
    ctx.route("https://www.latpeed.com/**", lambda r, q: r.abort())
    ctx.route("https://pf.kakao.com/**", lambda r, q: r.fulfill(status=204, body=b""))
    page = ctx.new_page()
    errs = {"pageerror": [], "console": []}
    page.on("pageerror", lambda e: errs["pageerror"].append(str(e)[:300]))
    page.on("console", lambda m: errs["console"].append(m.text[:160]) if m.type == "error" else None)
    return ctx, page, errs


def open_newyear(page):
    page.locator('.gqnew[data-ovl="newyear"]').first.click()
    page.wait_for_timeout(900)
    page.fill('#nyY', '1995'); page.fill('#nyM', '03'); page.fill('#nyD', '14'); page.fill('#nyTi', '오후 2:30')
    page.wait_for_timeout(250)
    page.locator('#nyGo').click()
    page.wait_for_selector('#nyRes', timeout=20000)
    page.wait_for_timeout(800)


def drive_result(page):
    page.locator('#xtp button[data-t="wealth"]').click(); page.wait_for_timeout(400)
    page.fill('#xy', "1997"); page.fill('#xm', "09"); page.fill('#xd', "05")
    page.locator('#xs button', has_text="남성").click()
    page.evaluate("()=>{const b=document.getElementById('xmoreb'); if(b&&b.getAttribute('aria-expanded')==='false') b.click();}")
    page.wait_for_timeout(400)
    page.fill('#xn', '검수')
    page.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울');
      if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} const q=document.getElementById('xpq'); if(q) q.value='서울';}""")
    page.fill('#xti', '오후 2:30'); page.wait_for_timeout(300)
    page.locator('#app [data-go]').first.click(); page.wait_for_selector('#hq1', timeout=20000); page.wait_for_timeout(600)
    page.locator('#xa button[data-k="salary"]').click()
    page.wait_for_selector('#hq2:not([hidden])', timeout=10000); page.wait_for_timeout(600)
    page.locator('#xq button').first.click(); page.wait_for_timeout(400)
    page.locator('#hq2 [data-go]').click()
    page.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden;}", timeout=60000)
    page.wait_for_timeout(1500)


NY_JS = """()=>{const g=id=>document.getElementById(id);const b=g('nyBuy');const r=b.getBoundingClientRect();const cs=getComputedStyle(b);
  const p=document.querySelector('.cp20ny');
  const ov=g('ov');
  return {text:b.innerText.trim(), h:Math.round(r.height), w:Math.round(r.width), fs:cs.fontSize,
    oneLine: r.height<=54.5, nyBuyScrollW:b.scrollWidth, nyBuyClientW:b.clientWidth,
    block: p?{hidden:p.hidden, text:p.innerText.replace(/\\s+/g,' ').trim(), h:Math.round(p.getBoundingClientRect().height), w:Math.round(p.getBoundingClientRect().width), sw:p.scrollWidth, cw:p.clientWidth,
      old:(p.querySelector('.cp20-old')||{}).innerText||null, now:(p.querySelector('.cp20-now')||{}).innerText||null, bdg:(p.querySelector('.cp20-bdg')||{}).innerText||null, save:(p.querySelector('.cp20-save')||{}).innerText||null,
      oldDeco: p.querySelector('.cp20-old')?getComputedStyle(p.querySelector('.cp20-old')).textDecorationLine:null}:null,
    dock:g('nyDockGo').innerText.trim(),
    ovOverflow: ov.scrollWidth>ov.clientWidth+1, docOverflow: document.documentElement.scrollWidth>innerWidth+1,
    iw: innerWidth};}"""

CARDS_JS = """()=>{const out={cards:[],docOverflow:document.documentElement.scrollWidth>innerWidth+1,iw:innerWidth};
  document.querySelectorAll('#prcards .pc').forEach(c=>{const cr=c.getBoundingClientRect();const s=c.querySelector('strong');const st=getComputedStyle(s);
    const b=c.querySelector('b').getBoundingClientRect();const p=c.querySelector('.cp20');const pk=c.querySelector('.pck');const pr=p?p.getBoundingClientRect():null;const pkr=pk?pk.getBoundingClientRect():null;
    out.cards.push({i:c.getAttribute('data-i'), cls:c.className, strong:s.innerText.trim(), strongDisp:st.display,
      strongVisible: st.display!=='none' && s.getClientRects().length>0,
      cp20: p?{text:p.innerText.replace(/\\s+/g,' ').trim(), w:Math.round(pr.width), h:Math.round(pr.height), sw:p.scrollWidth, cw:p.clientWidth,
        left:Math.round(pr.left), right:Math.round(pr.right), top:Math.round(pr.top), bottom:Math.round(pr.bottom),
        old:(p.querySelector('.cp20-old')||{}).innerText||null, now:(p.querySelector('.cp20-now')||{}).innerText||null, bdg:(p.querySelector('.cp20-bdg')||{}).innerText||null, save:(p.querySelector('.cp20-save')||{}).innerText||null,
        oldDeco: p.querySelector('.cp20-old')?getComputedStyle(p.querySelector('.cp20-old')).textDecorationLine:null,
        oldColor: p.querySelector('.cp20-old')?getComputedStyle(p.querySelector('.cp20-old')).color:null,
        nowColor: p.querySelector('.cp20-now')?getComputedStyle(p.querySelector('.cp20-now')).color:null,
        children:[...p.children].map(x=>{const rr=x.getBoundingClientRect();return {c:x.className,t:x.innerText.trim(),l:Math.round(rr.left),r:Math.round(rr.right),t2:Math.round(rr.top),b:Math.round(rr.bottom),fs:getComputedStyle(x).fontSize}})}:null,
      bTop:Math.round(b.top), bLeft:Math.round(b.left), bRight:Math.round(b.right),
      cardL:Math.round(cr.left), cardR:Math.round(cr.right), cardT:Math.round(cr.top),
      markL:pkr?Math.round(pkr.left):null, markR:pkr?Math.round(pkr.right):null,
      prec: c.querySelector('.prec')?{pos:getComputedStyle(c.querySelector('.prec')).position, r:(()=>{const q=c.querySelector('.prec').getBoundingClientRect();return [Math.round(q.left),Math.round(q.right),Math.round(q.top),Math.round(q.bottom)]})()}:null,
      cpamt: !!c.querySelector('.cpamt')});});
  out.buy=document.getElementById('buy').innerText.trim(); out.buyDisabled=document.getElementById('buy').disabled;
  const cb=document.getElementById('cpbox'); out.cpbox=cb?cb.innerText.replace(/\\s+/g,' ').trim().slice(0,80):null;
  const pd=document.getElementById('paydock'); out.pdCls=pd.className;
  out.chips=[...pd.querySelectorAll('.pdk-c')].map(b=>({html:b.innerHTML.slice(0,140), txt:b.innerText.replace(/\\s+/g,' ').trim(), sw:b.scrollWidth, cw:b.clientWidth}));
  return out;}"""

PAYDOCK_JS = """()=>{const pd=document.getElementById('paydock');const g=pd.querySelector('.pdk-go');const r=g.getBoundingClientRect();const cs=getComputedStyle(g);
  const dk=pd.querySelector('.cp20dk');const s=pd.querySelector('.pdk-s');
  return {cls:pd.className, go:g.innerText.trim(), goH:Math.round(r.height), goW:Math.round(r.width), goScrollH:g.scrollHeight, goClientH:g.clientHeight,
    s:s.innerText.trim(), pdH:Math.round(pd.getBoundingClientRect().height), sText:s.innerText.trim(),
    dk: dk?{hidden:dk.hidden, text:dk.innerText.replace(/\\s+/g,' ').trim(), h:Math.round(dk.getBoundingClientRect().height), w:Math.round(dk.getBoundingClientRect().width), sw:dk.scrollWidth, cw:dk.clientWidth}:null,
    buy:document.getElementById('buy').innerText.trim(), docOverflow:document.documentElement.scrollWidth>innerWidth+1};}"""


def ink_bbox(im, dsf, bx0, by0, bx1, by1):
    """im: viewport crop(RGB) · bx0..by1: 알약 박스의 device px 실좌표(소수 허용). 픽셀 잉크 bbox → 중심 오차."""
    a = np.asarray(im.convert("RGB")).astype(int)
    Hh, Ww = a.shape[:2]
    w_dev = bx1 - bx0
    h_dev = by1 - by0
    ins = 2.2 * dsf
    rr = min(w_dev, h_dev) / 2.0 - ins
    cy = (by0 + by1) / 2.0
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    cx_l = bx0 + h_dev / 2.0
    cx_r = bx1 - h_dev / 2.0
    px = np.clip(xx, cx_l, cx_r)
    inside = ((xx - px) ** 2 + (yy - cy) ** 2) <= rr * rr
    lum = a.sum(axis=2)
    vals = lum[inside]
    bg = np.median(vals)
    if bg > 420:
        mask = inside & (lum < bg - 170)
    else:
        mask = inside & (lum > bg + 170)
    if mask.sum() < 8:
        return {"ok": False, "bg_lum": float(bg)}
    ys, xs = np.where(mask)
    iy0, iy1, ix0, ix1 = ys.min(), ys.max(), xs.min(), xs.max()
    ink_cx = (ix0 + ix1 + 1) / 2.0
    ink_cy = (iy0 + iy1 + 1) / 2.0
    return {"ok": True, "ink_h": round((iy1 - iy0 + 1) / dsf, 2), "ink_w": round((ix1 - ix0 + 1) / dsf, 2),
            "dx": round((ink_cx - (bx0 + bx1) / 2.0) / dsf, 2), "dy": round((ink_cy - (by0 + by1) / 2.0) / dsf, 2),
            "top_gap": round((iy0 - by0) / dsf, 2), "bot_gap": round((by1 - (iy1 + 1)) / dsf, 2),
            "left_gap": round((ix0 - bx0) / dsf, 2), "right_gap": round((bx1 - (ix1 + 1)) / dsf, 2)}


def measure_pill(page, js_rect, dsf, tag, clip_doc=None):
    """viewport screenshot → device-px 실좌표로 자른 뒤 잉크 bbox 중심 vs 알약 박스 중심."""
    r = page.evaluate(js_rect)
    if not r:
        return {"ok": False, "reason": "no element"}
    vp = SH / ("_tmp_pill_%s.png" % tag)
    page.screenshot(path=str(vp))
    im = Image.open(vp).convert("RGB")
    ox = int(math.floor((r["x"] - 6) * dsf)); oy = int(math.floor((r["y"] - 6) * dsf))
    w = int(math.ceil((r["w"] + 12) * dsf)); h = int(math.ceil((r["h"] + 12) * dsf))
    crop = im.crop((ox, oy, ox + w, oy + h))
    bx0 = r["x"] * dsf - ox; by0 = r["y"] * dsf - oy
    bx1 = (r["x"] + r["w"]) * dsf - ox; by1 = (r["y"] + r["h"]) * dsf - oy
    res = ink_bbox(crop, dsf, bx0, by0, bx1, by1)
    res.update({"text": r.get("text"), "box_w": round(r["w"], 2), "box_h": round(r["h"], 2), "shot": str(vp)})
    crop.save(SH / ("pill_%s_dsf%d.png" % (tag, dsf)))
    return res


def pill_rect_js(sel, idx=0):
    return ("()=>{const e=document.querySelectorAll(%s)[%d]; if(!e)return null; const r=e.getBoundingClientRect();"
            "return {x:r.left,y:r.top,w:r.width,h:r.height,text:e.innerText.trim()};}" % (json.dumps(sel), idx))


def main():
    CH = sorted(pathlib.Path("/workspace/.cache/ms-playwright").glob("chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[0]
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(CH), headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])

        # ================= READY — 390 & 320, variant =================
        for w, h in ([(390, 844), (320, 568)] if "ready" in SECTIONS else []):
            key = "ready.%d" % w
            ctx, page, errs = make_ctx(browser, VAR, "ready", w, h, dsf=2)
            page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
            add(key + ".cpbar", "20% 쿠폰을 받았어요" in (page.evaluate("()=>{const b=document.getElementById('cpbar');return b?b.innerText.replace(/\\s+/g,' '):''}") or ""), None)

            # ---- 신년 오버레이
            open_newyear(page)
            ny = page.evaluate(NY_JS)
            R.setdefault("ny", {})[str(w)] = ny
            add(key + ".ny.비교블록", bool(ny["block"] and not ny["block"]["hidden"]
                and ny["block"]["old"] == "2,990원" and ny["block"]["now"] == "2,392원"
                and ny["block"]["bdg"] == "20% 할인" and ny["block"]["save"] == "−598원"
                and ny["block"]["oldDeco"] == "line-through"), ny["block"])
            add(key + ".ny.버튼문구", ny["text"] == "20% 할인가 2,392원으로 펼쳐 보기", ny["text"])
            add(key + ".ny.비교블록_한줄·넘침0", ny["block"] and ny["block"]["h"] <= 30 and ny["block"]["sw"] <= ny["block"]["cw"] + 1, {"h": ny["block"]["h"], "sw": ny["block"]["sw"], "cw": ny["block"]["cw"]})
            add(key + ".ny.가로넘침0·pageerror0", (not ny["ovOverflow"]) and (not ny["docOverflow"]) and len(errs["pageerror"]) == 0, {"ov": ny["ovOverflow"], "doc": ny["docOverflow"], "pe": errs["pageerror"][:2]})
            add(key + ".ny.버튼_한줄", ny["oneLine"] if w == 390 else True, {"h": ny["h"], "fs": ny["fs"], "note": "320은 2줄 허용(라이브도 2줄)" if w == 320 else ""})
            R.setdefault("ny_btn_h", {})[str(w)] = ny["h"]
            # scroll lock box into view like user's capture → shot
            page.evaluate("()=>{const e=document.querySelector('.ny-lockmsg'); e.scrollIntoView({block:'center'});}")
            page.wait_for_timeout(400)
            page.screenshot(path=str(SH / ("after_ny_2392_%d.png" % w)))
            R["shots"].append("after_ny_2392_%d.png" % w)
            add(key + ".ny.pageerror0", len(errs["pageerror"]) == 0, errs["pageerror"][:2])
            ny_txt = (ny["block"]["text"] if ny["block"] else "") + " " + ny["text"]
            add(key + ".ny.조건1·3", ny["block"]["old"] in ALLOWED_STRUCK and not re.search(DEADLINE_RE, ny_txt) and "로그인하면" not in ny_txt, {"txt": ny_txt})
            ctx.close()

            # ---- 결과 가격표
            ctx, page, errs = make_ctx(browser, VAR, "ready", w, h, dsf=2)
            page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
            drive_result(page)
            cards = page.evaluate(CARDS_JS)
            R.setdefault("cards", {})[str(w)] = cards
            exp = {0: ("990원", "792원", "20% 할인", "−198원"), 1: ("9,900원", "7,920원", "20% 할인", "−1,980원"), 2: ("19,800원", "15,840원", "20% 할인", "−3,960원")}
            for i in range(3):
                c = cards["cards"][i]
                e = exp[i]
                cp = c["cp20"]
                add(key + ".card%d.비교줄" % i, bool(cp and cp["old"] == e[0] and cp["now"] == e[1] and cp["bdg"] == e[2] and cp["save"] == e[3]
                    and cp["oldDeco"] == "line-through"), cp and {k: cp[k] for k in ("text", "old", "now", "bdg", "save")})
                add(key + ".card%d.원가_strong_숨김" % i, (not c["strongVisible"]) and "cp20on" in c["cls"], {"strong": c["strong"], "disp": c["strongDisp"]})
                inside = cp and cp["left"] >= c["cardL"] and cp["right"] <= c["cardR"] and cp["sw"] <= cp["cw"] + 1 and cp["top"] >= c["cardT"] and cp["bottom"] <= c["bTop"]
                add(key + ".card%d.카드안_넘침0" % i, bool(inside), cp and {"l": cp["left"], "r": cp["right"], "cardL": c["cardL"], "cardR": c["cardR"], "sw": cp["sw"], "cw": cp["cw"], "top": cp["top"], "bottom": cp["bottom"], "bTop": c["bTop"], "markL": c["markL"]})
                if c["prec"]:
                    add(key + ".card%d.추천_겹침0" % i, c["prec"]["pos"] == "static", c["prec"])
            add(key + ".가격표.가로넘침0·pageerror0", (not cards["docOverflow"]) and len(errs["pageerror"]) == 0, {"doc": cards["docOverflow"], "pe": errs["pageerror"][:2], "iw": cards["iw"]})
            add(key + ".cpbox_유지", bool(cards["cpbox"] and "20% 쿠폰이 적용됐어요" in cards["cpbox"]), cards["cpbox"])
            struck = [c["cp20"]["old"] for c in cards["cards"] if c["cp20"]]
            ctext = " ".join([c["cp20"]["text"] for c in cards["cards"] if c["cp20"]] + [cards["buy"], cards["cpbox"] or ""])
            add(key + ".가격표.조건1·3", len(struck) == 3 and set(struck) <= ALLOWED_STRUCK and not re.search(DEADLINE_RE, ctext) and "로그인하면" not in ctext, {"struck": struck})
            page.evaluate("()=>{const e=document.getElementById('pjdItem'); if(e) e.textContent='맛보기 · 990원';}")
            page.wait_for_timeout(450)
            sh_txt = page.evaluate("()=>{const e=document.getElementById('pjdItem'); return e?e.textContent:null;}")
            add(key + ".sheet_문구", sh_txt == "맛보기 · 20% 할인가 792원", sh_txt)

            # paydock full (no selection) chips
            pdj = page.evaluate("""()=>{const pd=document.getElementById('paydock');return {cls:pd.className,on:pd.classList.contains('on'),r:pd.getBoundingClientRect().top,
              chips:[...pd.querySelectorAll('.pdk-c')].map(b=>({html:b.innerHTML, txt:b.innerText.replace(/\\s+/g,' ').trim(), sw:b.scrollWidth, cw:b.clientWidth, sh:b.scrollHeight, ch:b.clientHeight}))};}""")
            R.setdefault("paydock_full", {})[str(w)] = pdj
            # scroll so price cards near bottom → paydock .on with chips
            page.evaluate("()=>{const p=document.getElementById('prcards'); const top=p.getBoundingClientRect().top + window.scrollY; window.scrollTo(0, Math.max(0, top - innerHeight + 30));}")
            page.wait_for_timeout(900)
            pdj2 = page.evaluate("""()=>{const pd=document.getElementById('paydock');return {cls:pd.className,on:pd.classList.contains('on'),docOverflow:document.documentElement.scrollWidth>innerWidth+1,
              chips:[...pd.querySelectorAll('.pdk-c')].map(b=>({html:b.innerHTML.slice(0,160), txt:b.innerText.replace(/\\s+/g,' ').trim(), sw:b.scrollWidth, cw:b.clientWidth}))};}""")
            R.setdefault("paydock_chips_on", {})[str(w)] = pdj2
            chips_ok = pdj2["on"] and len(pdj2["chips"]) == 3 and all("cp20-old" in c["html"] and ("792원" in c["html"] or "7,920원" in c["html"] or "15,840원" in c["html"]) for c in pdj2["chips"]) and all(c["sw"] <= c["cw"] + 1 for c in pdj2["chips"]) and not pdj2["docOverflow"]
            add(key + ".paydock.칩_취소선·할인가", chips_ok, pdj2)
            page.screenshot(path=str(SH / ("after_paydock_chips_%d.png" % w)))

            # select each card → #buy & paydock
            exp_buy = ["20% 할인가 792원 결제하기", "20% 할인가 7,920원 결제하기", "20% 할인가 15,840원 결제하기"]
            exp_go = ["20% 할인가 792원 결제하러 가기", "20% 할인가 7,920원 결제하러 가기", "20% 할인가 15,840원 결제하러 가기"]
            for i in range(3):
                page.locator('#prcards .pc[data-i="%d"]' % i).click(); page.wait_for_timeout(500)
                pd = page.evaluate(PAYDOCK_JS)
                R.setdefault("paydock_sel", {}).setdefault(str(w), {})[str(i)] = pd
                add(key + ".sel%d.buy문구" % i, pd["buy"] == exp_buy[i], pd["buy"])
                add(key + ".sel%d.pdkgo문구" % i, pd["go"] == exp_go[i], pd["go"])
                add(key + ".sel%d.비교줄" % i, bool(pd["dk"] and not pd["dk"]["hidden"] and pd["dk"]["sw"] <= pd["dk"]["cw"] + 1 and pd["dk"]["h"] <= 30), pd["dk"])
                add(key + ".sel%d.가로넘침0" % i, not pd["docOverflow"], pd["docOverflow"])
                if i == 0:
                    pdt = (pd["dk"]["text"] if pd["dk"] else "") + " " + pd["go"] + " " + pd["buy"]
                    add(key + ".paydock.조건1·3", "로그인하면" not in pdt and not re.search(DEADLINE_RE, pdt) and pd["dk"]["text"].startswith("990원 "), pdt)
            add(key + ".paydock.pageerror0", len(errs["pageerror"]) == 0, errs["pageerror"][:2])
            # final: select 990 for shot
            page.locator('#prcards .pc[data-i="0"]').click(); page.wait_for_timeout(500)
            page.locator('#prcards .pc[data-i="0"]').scroll_into_view_if_needed(); page.wait_for_timeout(400)
            page.screenshot(path=str(SH / ("after_topic_prices_%d.png" % w)))
            R["shots"].append("after_topic_prices_%d.png" % w)
            ctx.close()

        # ================= none(로그인 전 조건 안내) / used / off(정가 유지) =================
        for state in (["none", "used", "off"] if "reg" in SECTIONS else []):
            for w, h in [(390, 844), (320, 568)]:
                key = "%s.%d" % (state, w)
                ctx, page, errs = make_ctx(browser, VAR, state, w, h, dsf=2)
                page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1200)
                open_newyear(page)
                ny = page.evaluate(NY_JS)
                if state == "none":
                    blk = ny["block"]
                    add(key + ".ny.로그인하면_조건가", bool(blk and not blk["hidden"] and blk["text"] == "2,990원 → 로그인하면 2,392원 20% 할인"
                        and blk["old"] == "2,990원" and blk["now"] == "2,392원" and "로그인하면" in blk["text"] and blk["save"] is None
                        and blk["sw"] <= blk["cw"] + 1 and blk["h"] <= 48 and ny["text"] == "2,990원으로 열두 달 펼쳐 보기"), {"block": blk, "btn": ny["text"]})
                else:
                    add(key + ".ny.정가_그대로", ny["text"] == "2,990원으로 열두 달 펼쳐 보기" and ny["block"] is None, {"text": ny["text"], "block": ny["block"]})
                add(key + ".ny.가로넘침0·pe0", (not ny["ovOverflow"]) and (not ny["docOverflow"]) and len(errs["pageerror"]) == 0, errs["pageerror"][:2])
                if w == 390:
                    page.evaluate("()=>{const e=document.querySelector('.ny-lockmsg'); e.scrollIntoView({block:'center'});}"); page.wait_for_timeout(300)
                    page.screenshot(path=str(SH / ("%s_ny_390.png" % state)))
                ctx.close()

                ctx, page, errs = make_ctx(browser, VAR, state, w, h, dsf=2)
                page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1200)
                drive_result(page)
                cards = page.evaluate(CARDS_JS)
                if state == "none":
                    expc = ["990원 → 로그인하면 792원 20% 할인", "9,900원 → 로그인하면 7,920원 20% 할인", "19,800원 → 로그인하면 15,840원 20% 할인"]
                    okc = all(c["cp20"] and c["cp20"]["text"] == expc[i] and "로그인하면" in c["cp20"]["text"] and c["cp20"]["save"] is None
                              and c["cp20"]["sw"] <= c["cp20"]["cw"] + 1 and not c["strongVisible"] and "cp20on" in c["cls"]
                              and c["cp20"]["left"] >= c["cardL"] and c["cp20"]["right"] <= c["cardR"] for i, c in enumerate(cards["cards"]))
                    add(key + ".가격표.로그인하면_조건가", okc and cards["buy"] == "상품을 고르면 결제할 수 있어요" and not cards["docOverflow"],
                        {"texts": [c["cp20"]["text"] if c["cp20"] else None for c in cards["cards"]], "buy": cards["buy"], "doc": cards["docOverflow"]})
                    page.locator('#prcards .pc[data-i="0"]').click(); page.wait_for_timeout(500)
                    pd = page.evaluate(PAYDOCK_JS)
                    add(key + ".990_버튼은_정가·조건줄", pd["buy"] == "990원 결제하기" and pd["go"] == "990원 결제하러 가기"
                        and bool(pd["dk"] and not pd["dk"]["hidden"] and pd["dk"]["text"] == "990원 → 로그인하면 792원 20% 할인"), {"buy": pd["buy"], "go": pd["go"], "dk": pd["dk"]})
                else:
                    add(key + ".가격표.정가_그대로", all((not c["strongVisible"]) is False and c["cp20"] is None and not c["cpamt"] for c in cards["cards"])
                        and [c["strong"] for c in cards["cards"]] == ["990원", "9,900원", "19,800원"]
                        and cards["buy"] == "상품을 고르면 결제할 수 있어요", {"strong": [c["strong"] for c in cards["cards"]], "buy": cards["buy"], "cp20": [c["cp20"] for c in cards["cards"]]})
                    page.locator('#prcards .pc[data-i="0"]').click(); page.wait_for_timeout(500)
                    pd = page.evaluate(PAYDOCK_JS)
                    add(key + ".990_정가_유지", pd["buy"] == "990원 결제하기" and pd["go"] == "990원 결제하러 가기" and (pd["dk"] is None or pd["dk"]["hidden"]), {"buy": pd["buy"], "go": pd["go"], "dk": pd["dk"]})
                add(key + ".pe0·가로넘침0", len(errs["pageerror"]) == 0 and not pd["docOverflow"], {"pe": errs["pageerror"][:2], "doc": pd["docOverflow"]})
                ctx.close()
                print("regression", state, w, "done", flush=True)

        # ================= BEFORE shots (live 98ede735, ready) =================
        for w, h in ([(390, 844), (320, 568)] if "before" in SECTIONS else []):
            ctx, page, errs = make_ctx(browser, LIVE, "ready", w, h, dsf=2)
            page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
            open_newyear(page)
            ny = page.evaluate(NY_JS)
            R.setdefault("live_ny", {})[str(w)] = ny
            page.evaluate("()=>{const e=document.querySelector('.ny-lockmsg'); e.scrollIntoView({block:'center'});}"); page.wait_for_timeout(400)
            page.screenshot(path=str(SH / ("before_ny_2392_%d.png" % w)))
            ctx.close()
            ctx, page, errs = make_ctx(browser, LIVE, "ready", w, h, dsf=2)
            page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
            drive_result(page)
            page.locator('#prcards .pc[data-i="0"]').click(); page.wait_for_timeout(500)
            page.locator('#prcards .pc[data-i="0"]').scroll_into_view_if_needed(); page.wait_for_timeout(400)
            page.screenshot(path=str(SH / ("before_topic_prices_%d.png" % w)))
            ctx.close()

        # ================= PILL INK — DSF3 ready (390 & 320) =================
        for w, h in ([(390, 844), (320, 568)] if "pills" in SECTIONS else []):
            dsf = 3
            ctx, page, errs = make_ctx(browser, VAR, "ready", w, h, dsf=dsf)
            page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
            open_newyear(page)
            page.evaluate("()=>{document.querySelector('.ny-lockmsg').scrollIntoView({block:'center'});}"); page.wait_for_timeout(400)
            m = measure_pill(page, pill_rect_js(".cp20ny .cp20-bdg"), dsf, "ny_%d" % w)
            R["pills"]["ny_%d" % w] = m
            add("pill.ny.%d" % w, bool(m.get("ok") and abs(m["dx"]) <= 1.0 and abs(m["dy"]) <= 1.0), m)
            ctx.close()

            ctx, page, errs = make_ctx(browser, VAR, "ready", w, h, dsf=dsf)
            page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
            drive_result(page)
            for i in range(3):
                page.evaluate("(i)=>{document.querySelectorAll('#prcards .cp20-bdg')[i].scrollIntoView({block:'center'});}", i); page.wait_for_timeout(350)
                m = measure_pill(page, "()=>{const e=document.querySelectorAll('#prcards .cp20-bdg')[%d]; const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height,text:e.innerText.trim()};}" % i, dsf, "card%d_%d" % (i, w))
                R["pills"]["card%d_%d" % (i, w)] = m
                add("pill.card%d.%d" % (i, w), bool(m.get("ok") and abs(m["dx"]) <= 1.0 and abs(m["dy"]) <= 1.0), m)
            page.locator('#prcards .pc[data-i="0"]').click(); page.wait_for_timeout(500)
            page.evaluate("()=>{document.getElementById('paydock').scrollIntoView({block:'end'});}"); page.wait_for_timeout(400)
            m = measure_pill(page, pill_rect_js("#paydock .cp20dk .cp20-bdg"), dsf, "pdk_%d" % w)
            R["pills"]["pdk_%d" % w] = m
            add("pill.paydock.%d" % w, bool(m.get("ok") and abs(m["dx"]) <= 1.0 and abs(m["dy"]) <= 1.0), m)
            ctx.close()

        browser.close()

    FAILS = [k for k, v in R["checks"].items() if not v.get("pass")]
    R["fails"] = FAILS
    R["verdict"] = "PASS" if not FAILS else "FAIL"
    OUT_JSON.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nVERDICT", R["verdict"], sum(1 for c in R["checks"].values() if c["pass"]), "/", len(R["checks"]))
    if FAILS:
        print("FAILS:", FAILS)


if __name__ == "__main__":
    main()
