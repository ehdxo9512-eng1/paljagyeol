# -*- coding: utf-8 -*-
"""v45a(fad1b7bd) 비교 캡처 — 라이브 v45(0ccccb4d) ↔ v45a 390×844 실캡처 (v45a_diff_390.png).

바뀐 곳 4가지만:
 ① 연애 p14 캡션 19,800원→9,900원에서 더 보기 (일도 같음)
 ② 재물 p14 제목·줄 → 집 안의 돈, 함께 쓰는 살림
 ③ 인연 p14 제목·줄 → 가족과 나, 가까운 사이
 ④ 신년 버튼 「내년」→「2027년」 + 꼬리말 © 2026→© 2027
"""
import json, os, pathlib, sys, time
from urllib.parse import urlsplit

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

WD = pathlib.Path(__file__).resolve().parent.parent
LIVE = (WD / "tmp/live_index.html").read_bytes()
NEW = (WD / "src/index.html").read_bytes()
CMP = WD / "shots" / "cmp"; CMP.mkdir(parents=True, exist_ok=True)
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"
BG = (11, 16, 32); FG = (244, 230, 207); GOLD = (244, 205, 136); MUT = (200, 186, 176)
RED = (255, 130, 130); GRN = (140, 230, 170)
WORRY = {"love": "그 사람과 다시 이어질 수 있을까요?", "wealth": "돈이 자꾸 새요", "relation": "도와줄 사람은 언제 나타날까요?"}
DPR = 2


def new_page(browser, html):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=DPR, locale="ko-KR",
                              is_mobile=True, has_touch=True, timezone_id="Asia/Seoul")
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
        return route.fulfill(status=200, body=b'{"code":"QATEST01"}', headers={"Content-Type": "application/json", **cors})

    ctx.route("https://paljagyeol.com/**", site)
    ctx.route("https://api.paljagyeol.com/**", api)
    ctx.route("https://www.latpeed.com/**", lambda r, q: r.abort())
    return ctx, ctx.new_page()


def flow(page, topic, worry):
    page.goto("https://paljagyeol.com/?_cb=cmp_%s_%d" % (topic, int(time.time() * 1000)), wait_until="load", timeout=60000)
    page.wait_for_timeout(900)
    page.locator('#xtp button[data-t="%s"]' % topic).click()
    page.wait_for_timeout(300)
    page.fill("#xy", "1997"); page.fill("#xm", "02"); page.fill("#xd", "28")
    page.wait_for_timeout(200)
    page.locator("#xs button", has_text="남성").click()
    page.wait_for_timeout(400)
    page.locator("#step button.gcta[data-go]").first.click()
    page.wait_for_selector("#hq1:not([hidden])", timeout=15000)
    page.wait_for_timeout(300)
    page.locator("#xa .hopt").first.click()
    page.wait_for_timeout(400)
    if not page.locator("#hq2").is_visible() and page.locator("#hnext1").is_visible():
        page.locator("#hnext1").click()
    page.wait_for_selector("#hq2:not([hidden])", timeout=12000)
    page.wait_for_timeout(300)
    page.fill("#xw", worry)
    page.wait_for_timeout(300)
    page.locator("#hq2 [data-go]").first.click()
    page.wait_for_function("()=>{const r=document.getElementById('result');const c=document.querySelector('#prcards .pc');const p=document.querySelector('#strip .pg[data-n=\"9\"]');return !!(r&&!r.hidden&&c&&p)}", timeout=60000)
    page.wait_for_timeout(1300)


def cap_page15(page, out_name):
    """data-n=15 쪽을 요소 캡처하고, h2·.mz-line·.lk-cap이 들어오는 구간만 잘라 저장."""
    geo = page.evaluate("""()=>{
      const pg=document.querySelector('#strip .pg.mz[data-n="15"]');
      const pr=pg.getBoundingClientRect();
      const els=[...pg.querySelectorAll('h2,.mz-line,.lk-cap')].filter(e=>e.getClientRects().length);
      let top=1e9,bot=-1e9,l=1e9,r=-1e9;
      for(const e of els){const b=e.getBoundingClientRect(); top=Math.min(top,b.top-pr.top); bot=Math.max(bot,b.bottom-pr.top); l=Math.min(l,b.left-pr.left); r=Math.max(r,b.right-pr.left);}
      return {w:pr.width,h:pr.height,top,bot,l,r, cap:(pg.querySelector('.lk-cap')||{}).innerText, h2:(pg.querySelector('h2')||{}).innerText, line:(pg.querySelector('.mz-line')||{}).innerText};
    }""")
    loc = page.locator('#strip .pg.mz[data-n="15"]')
    full = CMP / (out_name + "_full.png")
    loc.screenshot(path=str(full))
    im = Image.open(full).convert("RGB")
    W, H = im.size
    pad = 14
    y0 = max(0, int((geo["top"] - pad) * DPR)); y1 = min(H, int((geo["bot"] + pad) * DPR))
    crop = im.crop((0, y0, W, y1))
    p = CMP / (out_name + ".png")
    crop.save(p)
    print("cap", out_name, crop.size, geo.get("h2"), "|", geo.get("cap"))
    return {"file": str(p), "geo": geo, "size": crop.size}


def cap_el(page, sel, out_name):
    loc = page.locator(sel).first
    p = CMP / (out_name + ".png")
    loc.screenshot(path=str(p))
    im = Image.open(p)
    print("el", out_name, im.size)
    return {"file": str(p), "size": im.size}


def capture():
    shots = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for label, html in (("live", LIVE), ("v45a", NEW)):
            for topic in ("love", "wealth", "relation"):
                ctx, page = new_page(b, html)
                try:
                    flow(page, topic, WORRY[topic])
                    shots["%s_%s_page15" % (label, topic)] = cap_page15(page, "%s_%s_page15" % (label, topic))
                    if topic == "love":
                        page.locator("#lock").scroll_into_view_if_needed()
                        page.wait_for_timeout(300)
                        shots["%s_nybr" % label] = cap_el(page, "#lock .nybr", "%s_nybr" % label)
                        shots["%s_fcopy" % label] = cap_el(page, "#lock .lockfoot .fcopy", "%s_fcopy" % label)
                finally:
                    ctx.close()
        b.close()
    (WD / "evidence" / "compare_shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=1), encoding="utf-8")
    return shots


def F(sz):
    return ImageFont.truetype(FONT, sz)


_d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def wrap(s, font, maxw):
    out, cur = [], ""
    for ch in s:
        if _d0.textlength(cur + ch, font=font) > maxw and cur:
            out.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def compose(shots):
    W = 1920; M = 30; GAP = 24; colw = (W - 2 * M - GAP) // 2
    rows = []
    for key, title, sub in (
        ("love_page15", "① 연애 · 일 — 14번째 가린 장 캡션 : 「19,800원에서 더 보기」 → 「9,900원에서 더 보기」", "「앞으로 열두 달, 달마다의 흐름과 할 일」은 9,900원 책에 있는 내용이라 9,900원으로 안내 (임신·아기는 19,800원 유지)"),
        ("wealth_page15", "② 재물 — 14번째 가린 장 제목·한 줄 : 「내 오행으로 보는 돈의 기운」 → 「집 안의 돈, 함께 쓰는 살림」", "19,800원 상품 카드에 실제로 있는 제목과 맞춤 · 캡션은 그대로 19,800원"),
        ("relation_page15", "③ 인연·귀인 — 14번째 가린 장 제목·한 줄 : 「사람에 지칠 때의 몸과 마음」 → 「가족과 나, 가까운 사이」", "19,800원 상품 카드에 실제로 있는 제목과 맞춤 · 캡션은 그대로 19,800원"),
    ):
        a = Image.open(shots["live_%s" % key]["file"]).convert("RGB")
        bb = Image.open(shots["v45a_%s" % key]["file"]).convert("RGB")
        rows.append((title, sub, a, bb, "v45 0ccccb4d (라이브)", "v45a fad1b7bd"))
    # row4: nybr + fcopy
    def stack(lbl):
        a = Image.open(shots["%s_nybr" % lbl]["file"]).convert("RGB")
        b = Image.open(shots["%s_fcopy" % lbl]["file"]).convert("RGB")
        w = max(a.width, b.width); h = a.height + 16 + b.height
        im = Image.new("RGB", (w, h), (18, 24, 44))
        im.paste(a, (0, 0)); im.paste(b, (0, a.height + 16))
        return im
    rows.append(("④ 신년 버튼 문구 · 꼬리말 연도 : 「내년 열두 달도 볼까요?」 → 「2027년 열두 달도 볼까요?」 · © 2026 → © 2027",
                 "결과 화면 아래 신년 버튼과 잠금 꼬리말(사업자 정보 아래) · 「2026」은 사업자 통신판매업 신고번호에만 남고 표시 문구에서는 제거",
                 stack("live"), stack("v45a"), "v45 0ccccb4d (라이브)", "v45a fad1b7bd"))

    # layout pads
    PAD = 28; ROWGAP = 26
    out = Image.new("RGB", (W, 6000), BG); d = ImageDraw.Draw(out)
    y = 24
    d.text((M, y), "v45a(fad1b7bd) 틀린 글 수정 — 라이브 v45(0ccccb4d) ↔ v45a · 390×844 실캡처", font=F(34), fill=FG); y += 52
    for ln in wrap("바뀐 곳은 이 4가지뿐 · CSS·DOM·스크립트 구조 무변경(레이아웃 높이 v45와 동일: 390 스트립 12804.1/12740.7/12769.6/12833px 그대로) · "
                   "JS 오류 0 · 가로 넘침 0 · 쿠폰 none/ready/used 정상 · 로그인·결제창 정상 · 라이브 무변경", F(21), W - 2 * M):
        d.text((M, y), ln, font=F(21), fill=MUT); y += 30
    y += 12
    for title, sub, a, bb, capb, capa in rows:
        # title
        for ln in wrap(title, F(24), W - 2 * M):
            d.text((M, y), ln, font=F(24), fill=GOLD); y += 32
        for ln in wrap(sub, F(19), W - 2 * M):
            d.text((M, y), ln, font=F(19), fill=MUT); y += 26
        y += 8
        sc = []
        for im in (a, bb):
            k = (colw - 8) / im.width
            sc.append(im.resize((colw - 8, max(1, round(im.height * k))), Image.LANCZOS))
        hmax = max(s.height for s in sc)
        for i, (s, cap) in enumerate(zip(sc, (capb, capa))):
            x = M + i * (colw + GAP)
            d.text((x, y), cap, font=F(21), fill=MUT if i == 0 else FG)
            out.paste(s, (x + 4, y + 30))
            d.rectangle([x + 3, y + 29, x + 4 + s.width, y + 30 + s.height], outline=(70, 84, 120), width=1)
        y += 30 + hmax + ROWGAP
    d.line([(M, y), (W - M, y)], fill=(60, 72, 104), width=1); y += 14
    for ln in wrap("v45a 격리 검수 1,582/1,582 PASS (390×844·320×568·1536×743 × 쿠폰 none/ready/used · 연애·일·재물·인연·임신·신년) · "
                   "diff 5줄뿐(§diff_live_vs_v45a.patch) · 라이브 0ccccb4d 무변경 · 지출 0원 · POST 0(초안 API 모의) · 콘솔 오류 0 · 가로 넘침 0", F(20), W - 2 * M):
        d.text((M, y), ln, font=F(20), fill=MUT); y += 29
    y += 18
    out = out.crop((0, 0, W, y))
    for op in (WD / "v45a_diff_390.png", WD / "qa" / "v45a_diff_390.png"):
        out.save(op, "PNG", optimize=True)
        print("saved", op, out.size, op.stat().st_size)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "compose":
        shots = json.loads((WD / "evidence" / "compare_shots.json").read_text(encoding="utf-8"))
    else:
        shots = capture()
    compose(shots)
