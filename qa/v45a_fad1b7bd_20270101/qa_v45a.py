# -*- coding: utf-8 -*-
"""v45a(fad1b7bd) 격리 검수 — 라이브 v45(0ccccb4d) 대비 틀린 글만 수정(레이아웃 무변경) 격리 검증 (라이브/DB 무변경 · 지출 0).

- https://paljagyeol.com/ 요청만 후보(또는 live) index.html 로 주입
- /api/kakao/coupon → 상태(none/ready/used/off) 모의 응답
- /api/drafts POST → 모의 {"code":"QATEST01"} (실 DB 무변경), 요청 payload 기록
- /ev → 204, latpeed 요청 차단
- window.open 가로채 결제 URL 기록
"""
import hashlib, json, os, pathlib, re, sys, time
from urllib.parse import urlsplit, parse_qs

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
from playwright.sync_api import sync_playwright

WD = pathlib.Path(__file__).resolve().parent.parent
EV = WD / "evidence"
SH = WD / "shots"
EV.mkdir(exist_ok=True); SH.mkdir(exist_ok=True)

V45A_MD5 = "fad1b7bd95a639f690013ad1c3de75dd"; V45A_SIZE = 1229048
LIVE_MD5 = "0ccccb4d6a8ffb572e2c8c2a19a8ce3d"; LIVE_SIZE = 1229018
V45A = (WD / "src/index.html").read_bytes()
LIVE = (WD / "tmp/live_index.html").read_bytes()
READY_ITEMS = {
    "topic_990": {"amount": 792, "url": "https://www.latpeed.com/products/nmmWR?coupon_code=KAKAO20"},
    "newyear_990": {"amount": 2392, "url": "https://www.latpeed.com/products/edFxr?coupon_code=KAKAO20"},
    "topic_9900": {"amount": 7920, "url": "https://www.latpeed.com/products/gm68X?coupon_code=KAKAO20"},
    "topic_19800": {"amount": 15840, "url": "https://www.latpeed.com/products/3yJN5?coupon_code=KAKAO20"},
}
PAYLOADS = {
    "none": {"state": "none"},
    "ready": {"state": "ready", "items": READY_ITEMS},
    "used": {"state": "used"},
    "off": {"state": "off"},
}
TOPIC_WORRY = {
    "love": "그 사람과 다시 이어질 수 있을까요?",
    "work": "이직을 해도 될까요?",
    "wealth": "돈이 자꾸 새요",
    "relation": "도와줄 사람은 언제 나타날까요?",
    "baby": "아이 소식이 언제 올까요",
}
TOPIC_LABEL = {"love": "내 연애 사주", "work": "내 일 사주", "wealth": "내 재물 사주", "relation": "내 사람 사주", "baby": "우리 아이 이야기"}
PGS = {
    "love": {"9900": "37", "19800": "46"},
    "work": {"9900": "35", "19800": "46"},
    "wealth": {"9900": "42", "19800": "48~50"},
    "relation": {"9900": "36", "19800": "43"},
    "baby0": {"9900": "37", "19800": "46"},
    "baby3": {"9900": "19~21", "19800": "28~30"},
}
WIDTHS = [(390, 844), (320, 568)]
DESK = (1536, 743)
CAPS = {
    "love": {"10": "990원에서 더 보기", "11": "990원에서 더 보기", "12": "990원에서 더 보기", "13": "9,900원에서 더 보기", "14": "9,900원에서 더 보기", "15": "9,900원에서 더 보기", "16": "19,800원에서 더 보기"},
    "work": {"10": "990원에서 더 보기", "11": "990원에서 더 보기", "12": "990원에서 더 보기", "13": "9,900원에서 더 보기", "14": "9,900원에서 더 보기", "15": "9,900원에서 더 보기", "16": "19,800원에서 더 보기"},
    "wealth": {"10": "990원에서 더 보기", "11": "990원에서 더 보기", "12": "990원에서 더 보기", "13": "9,900원에서 더 보기", "14": "9,900원에서 더 보기", "15": "19,800원에서 더 보기", "16": "19,800원에서 더 보기"},
    "relation": {"10": "990원에서 더 보기", "11": "990원에서 더 보기", "12": "990원에서 더 보기", "13": "9,900원에서 더 보기", "14": "9,900원에서 더 보기", "15": "19,800원에서 더 보기", "16": "19,800원에서 더 보기"},
    "baby0": {"10": "990원에서 더 보기", "11": "990원에서 더 보기", "12": "990원에서 더 보기", "13": "9,900원에서 더 보기", "14": "9,900원에서 더 보기", "15": "19,800원에서 더 보기", "16": "19,800원에서 더 보기"},
    "baby3": {"10": "990원에서 더 보기", "11": "990원에서 더 보기", "12": "990원에서 더 보기", "13": "9,900원에서 더 보기", "14": "9,900원에서 더 보기", "15": "19,800원에서 더 보기", "16": "19,800원에서 더 보기"},
}
P15_TITLE = {"love": "앞으로 열두 달, 달마다의 흐름과 할 일", "work": "앞으로 열두 달, 달마다의 흐름과 할 일",
             "wealth": "집 안의 돈, 함께 쓰는 살림", "relation": "가족과 나, 가까운 사이",
             "baby0": "앞으로 열두 달, 달마다의 흐름과 할 일", "baby3": "몸과 마음의 리듬"}
P15_LINE = {"love": "달마다 해 볼 일과 피할 일을 적었어요", "work": "달마다 해 볼 일과 피할 일을 적었어요",
            "wealth": "나이 들수록 남는 돈까지 이어서 적었어요", "relation": "가까운 사이의 합과 충을 함께 적었어요",
            "baby0": "달마다 해 볼 일과 피할 일을 적었어요", "baby3": "지금 내 결에 맞는 쉼과 리듬을 살펴봐요"}
EXPECT_PAGE_H = {390: 693.0, 320: 568.6, 1536: 845.5}


R = {"started_at": time.strftime("%Y-%m-%d %H:%M:%S KST"), "checks": {}, "fails": [], "cases": {}, "meta": {}}
FAILS = []
BEFORE = {}
_bp = EV / "before_v45a.json"
if _bp.exists():
    try:
        BEFORE = json.loads(_bp.read_text(encoding="utf-8"))
    except Exception:
        BEFORE = {}
SEL = sys.argv[1] if len(sys.argv) > 1 else "all"


def save():
    R["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S KST")
    R["n_pass"] = sum(1 for v in R["checks"].values() if v["pass"])
    R["n_total"] = len(R["checks"])
    R["fails"] = FAILS
    out = EV / ("qa_v45a_%s.json" % SEL)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, out)


def add(key, ok, detail=None):
    R["checks"][key] = {"pass": bool(ok), "detail": detail}
    if not ok:
        FAILS.append(key)
        print("FAIL", key, json.dumps(detail, ensure_ascii=False)[:300], flush=True)
    return ok


def new_page(browser, w, h, state, src="v45a", mobile=None):
    html = V45A if src == "v45a" else LIVE
    payload = PAYLOADS[state]
    if mobile is None:
        mobile = w < 900
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mobile else 1, locale="ko-KR",
                              is_mobile=mobile, has_touch=mobile, timezone_id="Asia/Seoul")
    log = {"evs": [], "posts": [], "drafts": [], "api": []}
    cors = {"Access-Control-Allow-Origin": "https://paljagyeol.com", "Access-Control-Allow-Credentials": "true"}

    def site(route, req):
        u = urlsplit(req.url); p = u.path
        if p == "/ev":
            log["evs"].append(parse_qs(u.query).get("s", [""])[0])
            return route.fulfill(status=204, body=b"")
        if req.method != "GET":
            log["posts"].append({"u": req.url[:160], "m": req.method})
        if p in ("/", "/index.html"):
            return route.fulfill(status=200, body=html, headers={"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"})
        return route.continue_()

    def api(route, req):
        u = urlsplit(req.url); p = u.path
        log["api"].append({"p": p, "m": req.method})
        if p == "/api/kakao/coupon":
            return route.fulfill(status=200, body=json.dumps(payload).encode(), headers={"Content-Type": "application/json", **cors})
        if p == "/api/drafts" and req.method == "POST":
            try:
                body = json.loads(req.post_data or "{}")
            except Exception:
                body = {}
            log["drafts"].append(body)
            return route.fulfill(status=200, body=json.dumps({"code": "QATEST01"}).encode(), headers={"Content-Type": "application/json", **cors})
        if req.method != "GET":
            log["posts"].append({"u": req.url[:160], "m": req.method})
        return route.continue_()

    ctx.route("https://paljagyeol.com/**", site)
    ctx.route("https://api.paljagyeol.com/**", api)
    ctx.route("https://www.latpeed.com/**", lambda r, q: r.abort())
    page = ctx.new_page()
    page.add_init_script("window.__opened=[]; window.open=function(u){window.__opened.push(String(u)); return {set opener(v){}, get opener(){return null}, close(){}, focus(){}, closed:false};};")
    errs = {"pageerror": [], "console": []}
    page.on("pageerror", lambda e: errs["pageerror"].append(str(e)[:250]))
    page.on("console", lambda m: errs["console"].append(m.text[:250]) if m.type == "error" else None)
    return ctx, page, errs, log


def goto(page, tag):
    url = "https://paljagyeol.com/?_cb=q45_%s_%d" % (tag, int(time.time() * 1000))
    resp = page.goto(url, wait_until="load", timeout=60000)
    page.wait_for_timeout(1000)
    return {"status": resp.status if resp else None}


def do_main_flow(page, topic, worry="", hopt_idx=0):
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



def do_newyear_flow(page):
    page.locator('.gqnew[data-ovl="newyear"]').first.click()
    page.wait_for_timeout(800)
    page.fill("#nyY", "1997"); page.fill("#nyM", "02"); page.fill("#nyD", "28")
    page.locator("#nyU").check()
    page.wait_for_timeout(200)
    page.locator("#nyGo").click()
    page.wait_for_selector("#nyRes", timeout=20000)
    page.wait_for_timeout(1000)


RES_JS = r"""()=>{
 const q=s=>document.querySelector(s);
 const vis=e=>!!(e&&e.getClientRects().length&&!e.hidden&&getComputedStyle(e).visibility!=='hidden');
 const R=e=>{if(!e)return null;const r=e.getBoundingClientRect();return {t:+r.top.toFixed(1),b:+r.bottom.toFixed(1),l:+r.left.toFixed(1),r:+r.right.toFixed(1),w:+r.width.toFixed(1),h:+r.height.toFixed(1)}};
 const txt=document.body.innerText||'';
 const cnt=(re)=>{const m=txt.match(re);return m?m.length:0};
 const pd=document.getElementById('paydock');
 const pdk=[...document.querySelectorAll('#paydock .pdk-c')].map(b=>{
   const strong=b.querySelector('strong'), s=strong?strong.querySelector('s'):null, span=b.querySelector('span');
   return {pressed:b.getAttribute('aria-pressed'), strong:strong?strong.innerText.replace(/\s+/g,' ').trim():null, hasS:!!s, span:span?span.innerText.replace(/\s+/g,' ').trim():null, txt:b.innerText.replace(/\s+/g,' ').trim()};
 });
 const go=pd?pd.querySelector('.pdk-go'):null; const cs=go?getComputedStyle(go):null;
 const h=pd?pd.querySelector('.pdk-h'):null, sl=pd?pd.querySelector('.pdk-s'):null, dk=pd?pd.querySelector('.cp20dk'):null;
 const pcs=[...document.querySelectorAll('#prcards .pc')].map(c=>({i:c.getAttribute('data-i'),pressed:c.getAttribute('aria-pressed'),strong:c.querySelector('strong')?.innerText.trim(),txt:c.innerText.replace(/\s+/g,' ').trim().slice(0,120)}));
 const imgs=[...document.images].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0,w:i.naturalWidth,vis:vis(i)}));
 return {
  bodyLen: txt.length,
  has792: cnt(/792/g), has7920: cnt(/7,920/g), has15840: cnt(/15,840/g), has2392: cnt(/2,392/g),
  has20: cnt(/20% 할인/g), hasCouponWord: cnt(/쿠폰/g),
  prcards: !!q('#prcards'), pcs,
  buy: (()=>{const b=document.getElementById('buy');return b?{txt:b.textContent.trim(),disabled:b.disabled,url:b.getAttribute('data-url')}:null})(),
  picked: (()=>{const e=document.getElementById('pickedVal');return e?e.textContent.trim():null})(),
  cpbox: (()=>{const b=q('#cpbox');return b&&vis(b)?b.innerText.replace(/\s+/g,' ').trim():null})(),
  cpbar: (()=>{const b=q('#cpbar');return b?{hidden:b.hidden,vis:vis(b),txt:(b.innerText||'').replace(/\s+/g,' ').trim().slice(0,140)}:null})(),
  cpny: (()=>{const b=q('#cpny');return b&&vis(b)?b.innerText.replace(/\s+/g,' ').trim():null})(),
  cp20ny: (()=>{const b=q('.cp20ny');return b&&vis(b)?b.innerText.replace(/\s+/g,' ').trim():null})(),
  paydock: pd?{cls:pd.className,on:pd.classList.contains('on'),box:R(pd),h:h?h.innerText.trim():null,s:sl?sl.innerText.trim():null,
    btns:pdk, go:go?{txt:go.innerText.trim(),bgImg:cs.backgroundImage,bgColor:cs.backgroundColor,color:cs.color}:null,
    dk:dk?{hidden:dk.hidden,vis:vis(dk),txt:dk.innerText.replace(/\s+/g,' ').trim()}:null}:null,
  ny: (()=>{const y=document.getElementById('nyBuy');return y?{txt:y.textContent.trim(),url:y.getAttribute('data-url'),vis:vis(y)}:null})(),
  nyDockGo: (()=>{const y=document.getElementById('nyDockGo');return y?{txt:y.textContent.trim(),vis:vis(y)}:null})(),
  nyChip: (()=>{const y=document.querySelector('#nyRes .ny-chip');return y?{txt:y.innerText.trim(),vis:vis(y)}:null})(),
  nyRes: !!q('#nyRes'),
  overflow: Math.max(0, document.documentElement.scrollWidth-innerWidth), iw:innerWidth,
  imgsBad: imgs.filter(i=>!i.ok).map(i=>i.src).slice(0,10), imgsVis: imgs.filter(i=>i.vis).length, imgsVisOK: imgs.filter(i=>i.vis&&i.ok).length,
  opened: window.__opened||[]
 };
}"""


def scroll_dock(page):
    page.evaluate("()=>{const p=document.querySelector('#strip .pg[data-n=\"9\"]'); window.scrollTo(0, Math.round(p.getBoundingClientRect().top+scrollY));}")
    page.wait_for_timeout(650)


def dock_state(page):
    return page.evaluate(RES_JS)


def sheet_state(page):
    return page.evaluate("""()=>{const g=id=>document.getElementById(id); const v=e=>!!(e&&e.getClientRects().length&&!e.hidden&&getComputedStyle(e).visibility!=='hidden');
      return {draftVis:v(g('pjDraft')), ask:v(g('pjdAsk')), ok:v(g('pjdOk')), bad:v(g('pjdBad')), load:v(g('pjdLoad')),
        item:g('pjdItem')?g('pjdItem').innerText.trim():null, code:g('pjdCode')?g('pjdCode').innerText.trim():null,
        pjaGoDisabled:g('pjaGo')?g('pjaGo').disabled:null, askN:g('pjaF')?g('pjaF').querySelectorAll('textarea').length:0};}""")


def click_dock_button(page, idx):
    page.locator("#paydock .pdk-c").nth(idx).click()
    page.wait_for_timeout(350)


def run_click_test(page, log, idx, label):
    """idx: 0/1/2. pdk-c[idx] 선택 후 pdk-go 클릭 → 시트 → 상품 확인."""
    out = {"idx": idx}
    # scroll so dock on
    scroll_dock(page)
    d0 = dock_state(page)
    if not d0["paydock"]["on"]:
        out["dock_not_on"] = d0["paydock"]
        return out
    click_dock_button(page, idx)
    d1 = dock_state(page)
    out["go_after_sel"] = d1["paydock"]["go"]["txt"]
    out["pressed_idx"] = [i for i, b in enumerate(d1["paydock"]["btns"]) if b["pressed"] == "true"]
    page.locator("#paydock .pdk-go").click()
    page.wait_for_timeout(700)
    s0 = sheet_state(page)
    out["sheet0"] = s0
    if s0["ask"]:
        # clear prefilled worries then fill using example chips
        page.evaluate("()=>{const ts=[...document.querySelectorAll('#pjaF textarea')]; ts.forEach(t=>{t.value=''; t.dispatchEvent(new Event('input',{bubbles:true}));});}")
        page.wait_for_timeout(250)
        need = s0["askN"]
        n_click = 0
        for k in range(10):
            if n_click >= need:
                break
            page.evaluate("(k)=>{const bs=[...document.querySelectorAll('#pjaC button')].filter(b=>!/직접/.test(b.textContent)); if(bs[k]) bs[k].click();}", n_click)
            page.wait_for_timeout(250)
            n_click += 1
        s1 = sheet_state(page)
        out["ask_state"] = s1
        if not s1["pjaGoDisabled"]:
            page.locator("#pjaGo").click()
    # wait for ok
    try:
        page.wait_for_function("()=>{const g=id=>document.getElementById(id); const o=g('pjdOk'); return !!(o&&!o.hidden&&o.getClientRects().length)}", timeout=6000)
    except Exception:
        pass
    page.wait_for_timeout(300)
    s2 = sheet_state(page)
    out["sheet_ok"] = s2
    if s2["ok"]:
        page.locator("#pjdGo").click()
        page.wait_for_timeout(500)
        out["opened"] = page.evaluate("()=>window.__opened.slice()")
    # close
    try:
        if page.locator("#pjdX").is_visible():
            page.locator("#pjdX").click()
            page.wait_for_timeout(350)
    except Exception:
        pass
    out["drafts"] = list(log["drafts"])
    return out


def check_dock_basics(prefix, d, state, topic, worry, pgs_key=None):
    pd = d["paydock"]
    ok_on = add(prefix + ".dock_on", pd and pd["on"], {"cls": pd["cls"] if pd else None, "box": pd["box"] if pd else None})
    if not pd or not pd["on"]:
        return
    h = (pd.get("h") or "").strip()
    s = (pd.get("s") or "").strip()
    if worry:
        add(prefix + ".headline=고민「」", h.startswith("「") and h.endswith("」") and len(h) > 3, {"h": h})
        add(prefix + ".subtitle=핵심만 먼저", s == "핵심만 먼저 봐요. 고민 답은 9,900원부터예요", {"s": s})
    else:
        add(prefix + ".headline=주제이름", h == TOPIC_LABEL[topic], {"h": h, "want": TOPIC_LABEL[topic]})
        add(prefix + ".subtitle=타고난나와사주한판", s == "타고난 나와 사주 한 판을 먼저 봐요", {"s": s})
    # buttons
    btns = pd["btns"]
    add(prefix + ".pdk_버튼3", len(btns) == 3, {"n": len(btns)})
    if len(btns) == 3:
        add(prefix + ".추천없음(dock)", "추천" not in " ".join(b["txt"] for b in btns), {"txts": [b["txt"] for b in btns]})
        pr = {"none": ["990원", "9,900원", "19,800원"], "used": ["990원", "9,900원", "19,800원"],
              "ready": ["990원 792원", "9,900원 7,920원", "19,800원 15,840원"]}[state]
        for i, want in enumerate(pr):
            add(prefix + ".pdk%d_가격" % i, btns[i]["strong"] == want, {"got": btns[i]["strong"], "want": want})
        add(prefix + ".pdk0_이름", btns[0]["span"] == "핵심 한 장", {"got": btns[0]["span"]})
        add(prefix + ".pdk1_이름", btns[1]["span"] == (PGS[pgs_key or topic]["9900"] + "쪽 책"), {"got": btns[1]["span"], "want": PGS[pgs_key or topic]["9900"] + "쪽 책"})
        add(prefix + ".pdk2_이름", btns[2]["span"] == (PGS[pgs_key or topic]["19800"] + "쪽 책"), {"got": btns[2]["span"], "want": PGS[pgs_key or topic]["19800"] + "쪽 책"})
        add(prefix + ".990_기본선택(pdk0)", btns[0]["pressed"] == "true", {"pressed": [b["pressed"] for b in btns]})
    want_go = {"none": "990원으로 핵심 한 장 보기", "used": "990원으로 핵심 한 장 보기", "ready": "792원으로 핵심 한 장 보기"}[state]
    add(prefix + ".dock_go_문구", pd["go"]["txt"] == want_go, {"got": pd["go"]["txt"], "want": want_go})
    add(prefix + ".dock_go_활성(그라디언트)", "gradient" in (pd["go"]["bgImg"] or ""), {"bg": pd["go"]["bgImg"][:80], "color": pd["go"]["color"]})
    if state == "ready":
        dk = pd.get("dk")
        add(prefix + ".ready_할인줄_792", bool(dk and dk["vis"] and "792" in dk["txt"] and "20% 할인" in dk["txt"]), {"dk": dk})
    if state == "used":
        alltxt = " ".join(b["txt"] for b in btns) + " " + pd["go"]["txt"] + " " + (pd.get("dk") or {}).get("txt", "")
        add(prefix + ".used_dock_792없음", ("792" not in alltxt) and ("7,920" not in alltxt) and ("15,840" not in alltxt), {"txt": alltxt})
        add(prefix + ".used_할인줄_없음", not (pd.get("dk") and pd["dk"].get("vis")), {"dk": pd.get("dk")})
    if state in ("none",):
        dk = pd.get("dk")
        add(prefix + ".none_조건줄_로그인하면792", bool(dk and dk.get("vis") and "792" in dk["txt"]), {"dk": dk})
    add(prefix + ".가로넘침0", d["overflow"] == 0, {"overflow": d["overflow"]})


IMG_JS = r"""async ()=>{
  const urls=[...new Set([...document.images].map(i=>i.currentSrc||i.src).filter(u=>u&&u.startsWith('https://paljagyeol.com/')))];
  const res=await Promise.all(urls.map(u=>new Promise(r=>{const i=new Image(); i.onload=()=>r({u:u.split('/').slice(3).join('/'), w:i.naturalWidth, h:i.naturalHeight, ok:i.naturalWidth>0}); i.onerror=()=>r({u:u.split('/').slice(3).join('/'), ok:false}); i.src=u;})));
  return {n:res.length, ok:res.filter(x=>x.ok).length, bad:res.filter(x=>!x.ok).map(x=>x.u), list:res};
}"""

def check_images(page):
    try:
        return page.evaluate(IMG_JS)
    except Exception as e:
        return {"error": repr(e)[:200], "n": 0, "bad": ["eval_error"]}


def verify_clicks(prefix, state, clicks, click_mode):
    want_coupon = (state == "ready")
    for ev in clicks:
        if ev.get("go_direct"):
            pre = prefix + ".바로단추"
            so = ev.get("sheet_ok") or {}
            witem = "맛보기 · 20% 할인가 792원" if want_coupon else "맛보기 · 990원"
            add(pre + ".시트열림_990", bool(so.get("ok") and so.get("item") == witem and so.get("code") == "QATEST01"), {"so": so, "want": witem})
            op = (ev.get("opened") or [""])[-1]
            add(pre + ".URL_nmmWR", "products/nmmWR" in op and "draft=QATEST01" in op and (("coupon_code=KAKAO20" in op) == want_coupon), {"url": op})
            d = (ev.get("drafts") or [{}])[-1]
            add(pre + ".draft요청_990", d.get("productId") == "topic_990", {"productId": d.get("productId")})
            continue
        idx = ev.get("idx")
        pre = prefix + ".클릭%d" % idx
        codestr = {0: ["990원으로 핵심 한 장 보기", "792원으로 핵심 한 장 보기"],
                   1: ["9,900원으로 고민 답 받기", "7,920원으로 고민 답 받기"],
                   2: ["19,800원으로 고민 답 3개 받기", "15,840원으로 고민 답 3개 받기"]}[idx][1 if state == "ready" else 0]
        add(pre + ".선택후_단추문구", ev.get("go_after_sel") == codestr, {"got": ev.get("go_after_sel"), "want": codestr})
        add(pre + ".선택표시", ev.get("pressed_idx") == [idx], {"pressed": ev.get("pressed_idx")})
        so = ev.get("sheet_ok") or {}
        item = ({0: "맛보기 · 990원", 1: "고민 1개 리포트 · 9,900원", 2: "고민 3개 리포트 · 19,800원"} if state != "ready" else
                {0: "맛보기 · 20% 할인가 792원", 1: "고민 1개 리포트 · 20% 할인가 7,920원", 2: "고민 3개 리포트 · 20% 할인가 15,840원"})[idx]
        add(pre + ".시트제목_상품", bool(so.get("ok") and so.get("item") == item and so.get("code") == "QATEST01"), {"so": so, "want": item})
        op = (ev.get("opened") or [""])[-1]
        code = {0: "nmmWR", 1: "gm68X", 2: "3yJN5"}[idx]
        okurl = ("products/" + code) in op and "draft=QATEST01" in op and (("coupon_code=KAKAO20" in op) == want_coupon)
        add(pre + ".URL_%s" % code, okurl, {"url": op})
        pid = {0: "topic_990", 1: "topic_9900", 2: "topic_19800"}[idx]
        d = (ev.get("drafts") or [{}])[-1]
        add(pre + ".draft요청_%s" % pid, d.get("productId") == pid, {"productId": d.get("productId")})


STRIP_JS = r"""() => {
 const strip=document.getElementById('strip');
 const mz=[...strip.querySelectorAll(':scope > .pg.mz')];
 const vis=e=>!!(e&&e.getClientRects().length && getComputedStyle(e).visibility!=='hidden' && getComputedStyle(e).display!=='none');
 const cntIn=(s,sub)=>{let n=0,i=0; while((i=s.indexOf(sub,i))>=0){n++;i+=sub.length;} return n;};
 const pages=mz.map(e=>{
   const r=e.getBoundingClientRect(); const q=s=>e.querySelector(s); const qa=s=>[...e.querySelectorAll(s)];
   const h2=q('h2'), line=q('.mz-line'), cap=q('.lk-cap'), cta=q('.mz-cta'), ts=q('.ts-q'), pane=q('.mz-pane');
   const h2r=h2?h2.getBoundingClientRect():null;
   const txt=e.innerText.replace(/\s+/g,' ').trim();
   return {n:e.getAttribute('data-n'), cls:e.className.trim(), h:+r.height.toFixed(1), w:+r.width.toFixed(1),
     h2: h2?h2.innerText.replace(/\s+/g,' ').trim():null, h2vis: vis(h2),
     h2fit: h2? (h2.scrollWidth<=h2.clientWidth+1 && h2r.bottom <= r.bottom+0.5 && h2r.top >= r.top-0.5):null,
     line: line?line.innerText.replace(/\s+/g,' ').trim():null, linevis: vis(line),
     cap: cap?cap.innerText.replace(/\s+/g,' ').trim():null, capvis: vis(cap),
     cta: cta&&vis(cta)?cta.innerText.replace(/\s+/g,' ').trim():null,
     ts: ts&&vis(ts)?ts.innerText.replace(/\s+/g,' ').trim():null,
     paneH: pane?+pane.getBoundingClientRect().height.toFixed(1):null,
     skVis: qa('.mz-sk').filter(vis).length,
     ovX: e.scrollWidth - e.clientWidth, ovY: e.scrollHeight - e.clientHeight,
     c990: cntIn(txt,'990원에서 더 보기'), c99: cntIn(txt,'9,900원에서 더 보기'), c198: cntIn(txt,'19,800원에서 더 보기')};
 });
 const gap = mz.length>1 ? +(mz[1].getBoundingClientRect().top - mz[0].getBoundingClientRect().bottom).toFixed(1) : null;
 const span = arr => arr.length? +(arr[arr.length-1].getBoundingClientRect().bottom - arr[0].getBoundingClientRect().top).toFixed(1) : null;
 const seven = mz.filter(e=>!e.classList.contains('mz16'));
 const alltxt = mz.map(e=>e.innerText).join(' ');
 return {n: mz.length, gap, sevenCount: seven.length, span7: span(seven), sum7: +seven.reduce((s,e)=>s+e.getBoundingClientRect().height,0).toFixed(1),
   stripH: +strip.getBoundingClientRect().height.toFixed(1),
   lastH: mz.length? +mz[mz.length-1].getBoundingClientRect().height.toFixed(1):null,
   c990: cntIn(alltxt,'990원에서 더 보기'), c99: cntIn(alltxt,'9,900원에서 더 보기'), c198: cntIn(alltxt,'19,800원에서 더 보기'),
   pages: pages};
}"""

TEXT_JS = r"""() => {
 const txt=(document.body.innerText||'');
 const cnt=(s)=>{let n=0,i=0; while((i=txt.indexOf(s,i))>=0){n++;i+=s.length;} return n;};
 const foot=[...document.querySelectorAll('.fcopy')].map(e=>({txt:(e.textContent||'').replace(/\s+/g,' ').trim(), vis:!!e.getClientRects().length}));
 const nyb=document.querySelector('.nybr');
 const html=document.documentElement.outerHTML;
 const hcnt=(s)=>{let n=0,i=0; while((i=html.indexOf(s,i))>=0){n++;i+=s.length;} return n;};
 return {naenae: cnt('내년'), ny2027: cnt('2027년 열두 달도 볼까요?'), c2026: cnt('2026') - cnt('제2026-용인기흥-02112호'), c2026biz: cnt('제2026-용인기흥-02112호'), c2027: cnt('2027'),
   old1: cnt('내 오행으로 보는 돈의 기운'), old2: cnt('사람에 지칠 때의 몸과 마음'),
   new1: cnt('집 안의 돈, 함께 쓰는 살림'), new2: cnt('가족과 나, 가까운 사이'),
   foot: foot, nyb: nyb?nyb.innerText.replace(/\s+/g,' ').trim():null,
   html_naenae: hcnt('내년 열두 달도'), html_2027ny: hcnt('2027년 열두 달도 볼까요?'),
   html_copy2027: hcnt('<span class="yr">2027</span>'), html_copy2026: hcnt('<span class="yr">2026</span>')};
}"""


def check_strip(prefix, st, topic, w, before=None, mobile=True):
    pages = st["pages"]
    seven = [p for p in pages if "mz16" not in p["cls"]]
    add(prefix + ".strip_쪽8", st["n"] == 8 and st["sevenCount"] == 7, {"n": st["n"], "seven": st["sevenCount"]})
    add(prefix + ".strip_h2_7", all(p["h2vis"] and p["h2"] for p in seven), {"h2": [p["h2"] for p in seven]})
    add(prefix + ".strip_h2_넘침0", all(p["h2fit"] for p in seven), {p["n"]: p["h2fit"] for p in seven})
    add(prefix + ".strip_line_7", all(p["linevis"] and p["line"] for p in seven), {p["n"]: p["line"] for p in seven})
    add(prefix + ".strip_cap_보임7", all(p["capvis"] and p["cap"] for p in seven), {p["n"]: p["cap"] for p in seven})
    caps = {p["n"]: p["cap"] for p in seven}
    want = CAPS[topic]
    add(prefix + ".strip_cap_7장_v45a", all(caps.get(k) == v for k, v in want.items()), {"got": caps, "want": want})
    c99 = sum(1 for p in seven if p["cap"] == "9,900원에서 더 보기")
    c198 = sum(1 for p in seven if p["cap"] == "19,800원에서 더 보기")
    want99 = 3 if topic in ("love", "work") else 2
    add(prefix + ".strip_9900수", c99 == want99 and c198 == (4 - want99), {"9,900": c99, "19,800": c198, "want9,900": want99})
    p15 = {p["n"]: p for p in seven}.get("15")
    add(prefix + ".15쪽_제목_v45a", bool(p15 and p15["h2"] == P15_TITLE[topic]), {"got": p15["h2"] if p15 else None, "want": P15_TITLE[topic]})
    add(prefix + ".15쪽_줄_v45a", bool(p15 and p15["line"] == P15_LINE[topic]), {"got": p15["line"] if p15 else None, "want": P15_LINE[topic]})
    add(prefix + ".strip_쪽_가로넘침0", all(p["ovX"] <= 0 for p in pages), {p["n"]: p["ovX"] for p in pages})
    add(prefix + ".strip_쪽_세로넘침0", all(p["ovY"] <= 1 for p in pages), {p["n"]: p["ovY"] for p in pages})
    SK_EXP = {"10": 4, "11": 3, "12": 3, "13": 8, "14": 9, "15": 9, "16": 8}
    add(prefix + ".strip_스켈레톤_v45유지", all(p["skVis"] == SK_EXP.get(p["n"]) for p in seven), {p["n"]: p["skVis"] for p in seven})
    p11 = [p for p in pages if p["n"] == "11"]
    want_cta = "20% 할인가 792원으로 이어 보기" if prefix.endswith(".ready.고민있음") else "990원으로 이어 보기"
    add(prefix + ".strip_11쪽_cta", bool(p11 and p11[0]["cta"] == want_cta), {"cta": p11[0]["cta"] if p11 else None, "want": want_cta})
    if before and "pages" in before:
        bmap = {p["n"]: p for p in before["pages"]}
        diffs = []
        for p in pages:
            b = bmap.get(p["n"])
            if not b:
                diffs.append((p["n"], "missing_in_before")); continue
            if abs(p["h"] - b["h"]) > 0.6:
                diffs.append((p["n"], "height", b["h"], p["h"]))
            if p["n"] == "15":
                continue
            for k in ("h2", "line", "cap", "cta"):
                if (p.get(k) or None) != (b.get(k) or None):
                    diffs.append((p["n"], k, b.get(k), p.get(k)))
        add(prefix + ".레이아웃_내용_v45동일", len(diffs) == 0, diffs[:8])
        add(prefix + ".strip높이_v45동일", abs((st.get("stripH") or 0) - (before.get("stripH") or -1)) <= 0.8, {"v45": before.get("stripH"), "v45a": st.get("stripH")})
        add(prefix + ".span7_v45동일", abs((st.get("span7") or 0) - (before.get("span7") or -1)) <= 0.8, {"v45": before.get("span7"), "v45a": st.get("span7")})
    else:
        eh = EXPECT_PAGE_H.get(w)
        if eh:
            add(prefix + ".쪽높이_기준", all(abs(p["h"] - eh) <= 0.6 for p in pages), {p["n"]: p["h"] for p in pages})


def check_texts(prefix, tx, need_nyb=True):
    if need_nyb:
        add(prefix + ".문구_2027열두달", tx["ny2027"] >= 1 and (tx["nyb"] or "").startswith("2027년 열두 달도 볼까요?"), {"ny2027": tx["ny2027"], "nyb": tx["nyb"]})
    else:
        add(prefix + ".문구_2027열두달", tx["html_2027ny"] >= 1 and tx["naenae"] == 0, {"html_2027ny": tx["html_2027ny"], "naenae": tx["naenae"]})
    add(prefix + ".문구_내년0", tx["naenae"] == 0 and tx["html_naenae"] == 0, {"naenae": tx["naenae"], "html_naenae": tx["html_naenae"]})
    add(prefix + ".footer_2027", len(tx["foot"]) >= 1 and all(("2027" in f["txt"] and "2026" not in f["txt"]) for f in tx["foot"]) and tx["html_copy2026"] == 0 and tx["html_copy2027"] >= 1,
        {"foot": tx["foot"], "copy2027": tx["html_copy2027"], "copy2026": tx["html_copy2026"]})
    add(prefix + ".본문_2026_0", tx["c2026"] == 0, {"c2026": tx["c2026"], "c2027": tx["c2027"]})
    add(prefix + ".옛제목_0", tx["old1"] == 0 and tx["old2"] == 0, {"old1": tx["old1"], "old2": tx["old2"]})



def run_main_case(browser, state, topic, w, h, worry, click_mode="none", shot=None, hopt_idx=0, pgs_key=None):
    key = "%s_%d" % (pgs_key or topic, w)
    prefix = "%d.%s.%s.%s" % (w, pgs_key or topic, state, "고민있음" if worry else "고민없음")
    ctx, page, errs, log = new_page(browser, w, h, state, "v45a")
    out = {"state": state, "topic": topic, "w": w, "h": h, "worry": worry, "pgs_key": pgs_key}
    try:
        goto(page, "%s_%s_%d_%s" % (topic, state, w, "w" if worry else "nw"))
        do_main_flow(page, topic, worry, hopt_idx)
        d0 = dock_state(page)
        st = page.evaluate(STRIP_JS)
        tx = page.evaluate(TEXT_JS)
        out["strip"] = st
        out["texts"] = tx
        before = BEFORE.get(key) if state == "none" else None
        check_strip(prefix, st, pgs_key or topic, w, before, mobile=(w < 900))
        check_texts(prefix, tx)
        tk = pgs_key or topic
        if tk == "wealth":
            add(prefix + ".새제목_본문_재물", tx["new1"] >= 1, {"new1": tx["new1"]})
        elif tk == "relation":
            add(prefix + ".새제목_본문_인연", tx["new2"] >= 1, {"new2": tx["new2"]})
        out["initial"] = {
            "pcs_pressed": [c["pressed"] for c in d0["pcs"]],
            "buy": d0["buy"], "picked": d0["picked"], "cpbox": d0["cpbox"], "cpbar": d0["cpbar"],
            "has792": d0["has792"], "has7920": d0["has7920"], "has15840": d0["has15840"],
            "imgsBad": d0["imgsBad"], "imgsVis": d0["imgsVis"], "imgsVisOK": d0["imgsVisOK"],
        }
        add(prefix + ".pageerror_0", len(errs["pageerror"]) == 0, errs["pageerror"][:3])
        ce = [e for e in errs["console"] if "ERR_FAILED" not in e]
        add(prefix + ".콘솔오류_0", len(ce) == 0, errs["console"][:3])
        imgs = check_images(page)
        out["images"] = {"n": imgs.get("n"), "ok": imgs.get("ok"), "bad": imgs.get("bad")}
        add(prefix + ".사진_깨짐0", imgs.get("n", 0) > 0 and len(imgs.get("bad", ["x"])) == 0, {"n": imgs.get("n"), "ok": imgs.get("ok"), "bad": imgs.get("bad")})
        if state == "used":
            add(prefix + ".used_본문에_792없음", d0["has792"] == 0 and d0["has7920"] == 0 and d0["has15840"] == 0,
                {"c792": d0["has792"], "c7920": d0["has7920"], "c15840": d0["has15840"]})
            add(prefix + ".used_쿠폰박스_없음", d0["cpbox"] is None and (d0["cpbar"] is None or not d0["cpbar"]["vis"]), {"cpbox": d0["cpbox"], "cpbar": d0["cpbar"]})
        if state == "ready":
            add(prefix + ".ready_쿠폰박스_적용", bool(d0["cpbox"] and "20% 쿠폰이 적용됐어요" in d0["cpbox"]), {"cpbox": d0["cpbox"]})
        if state == "none":
            add(prefix + ".none_조건부_792표시", d0["has792"] >= 1, {"c792": d0["has792"]})
        scroll_dock(page)
        d1 = dock_state(page)
        out["dock"] = d1["paydock"]
        check_dock_basics(prefix, d1, state, topic, worry, pgs_key)
        if shot:
            page.screenshot(path=str(SH / shot))
            out["shot"] = shot
        clicks = []
        if click_mode == "all3":
            for idx in (0, 1, 2):
                clicks.append(run_click_test(page, log, idx, "all%d" % idx))
                scroll_dock(page)
        elif click_mode == "go_only":
            scroll_dock(page)
            page.locator("#paydock .pdk-go").click()
            page.wait_for_timeout(700)
            s0 = sheet_state(page)
            c = {"go_direct": True, "sheet0": s0}
            try:
                page.wait_for_function("()=>{const g=id=>document.getElementById(id); const o=g('pjdOk'); return !!(o&&!o.hidden&&o.getClientRects().length)}", timeout=6000)
            except Exception:
                pass
            page.wait_for_timeout(300)
            s2 = sheet_state(page)
            c["sheet_ok"] = s2
            if s2["ok"]:
                page.locator("#pjdGo").click(); page.wait_for_timeout(500)
                c["opened"] = page.evaluate("()=>window.__opened.slice()")
                if page.locator("#pjdX").is_visible():
                    page.locator("#pjdX").click(); page.wait_for_timeout(300)
            c["drafts"] = list(log["drafts"])
            clicks.append(c)
        elif click_mode and click_mode.startswith("one"):
            idx = int(click_mode[-1])
            clicks.append(run_click_test(page, log, idx, "one%d" % idx))
        out["clicks"] = clicks
        if clicks:
            verify_clicks(prefix, state, clicks, click_mode)
        out["posts"] = log["posts"][:]
        out["evs"] = log["evs"][:]
        add(prefix + ".예상외POST_0", len([p for p in log["posts"] if "/api/drafts" not in p["u"]]) == 0, log["posts"][:3])
        out["after_errs"] = {"pageerror": errs["pageerror"][:3], "console": errs["console"][:5]}
    except Exception as e:
        out["error"] = repr(e)[:400]
        add(prefix + ".실행오류", False, out["error"])
    finally:
        ctx.close()
    R["cases"][prefix] = out
    save()
    print("CASE", prefix, "click=" + str(click_mode), "OK" if not any(f.startswith(prefix + ".") for f in FAILS) else "HAS_FAIL", flush=True)
    return out



def run_newyear_case(browser, state, w, h, shot=None):
    prefix = "%d.newyear.%s" % (w, state)
    ctx, page, errs, log = new_page(browser, w, h, state, "v45a")
    out = {"state": state, "topic": "newyear", "w": w, "h": h}
    try:
        goto(page, "ny_%s_%d" % (state, w))
        do_newyear_flow(page)
        d = dock_state(page)
        tx = page.evaluate(TEXT_JS)
        out["texts"] = tx
        check_texts(prefix, tx, need_nyb=False)
        out["strip_ny"] = page.evaluate("()=>({nybr:[...document.querySelectorAll('.nybr b')].map(e=>e.innerText.trim())})")
        out["state"] = {k: d[k] for k in ("cpbox", "cpbar", "cpny", "cp20ny", "ny", "nyDockGo", "nyChip", "nyRes", "paydock", "has792", "has2392", "has20", "hasCouponWord", "overflow", "imgsBad")}
        add(prefix + ".결과도달", d["nyRes"] is True and d["ny"] is not None, {"ny": d["ny"]})
        add(prefix + ".pageerror_0", len(errs["pageerror"]) == 0, errs["pageerror"][:3])
        ce = [e for e in errs["console"] if "ERR_FAILED" not in e]
        add(prefix + ".콘솔오류_0", len(ce) == 0, errs["console"][:3])
        add(prefix + ".paydock_미노출", not (d["paydock"] and d["paydock"]["on"]), {"cls": d["paydock"]["cls"] if d["paydock"] else None})
        add(prefix + ".가로넘침0", d["overflow"] == 0, {"overflow": d["overflow"]})
        if state == "none":
            add(prefix + ".none_가격_2,990원", d["ny"]["txt"] == "2,990원으로 열두 달 펼쳐 보기" and d["nyDockGo"]["txt"] == "2,990원 내용 보기", {"ny": d["ny"], "dock": d["nyDockGo"]})
            add(prefix + ".none_조건부_2,392", bool(d["cp20ny"] and "2,392" in d["cp20ny"] and "로그인하면" in d["cp20ny"]), {"cp20ny": d["cp20ny"], "cpny": d["cpny"]})
            add(prefix + ".none_792없음", d["has792"] == 0 and d["has15840"] == 0, {"c792": d["has792"]})
        if state == "ready":
            add(prefix + ".ready_nyBuy_할인가", d["ny"]["txt"] == "20% 할인가 2,392원으로 펼쳐 보기", {"ny": d["ny"]})
            add(prefix + ".ready_nyDockGo_2,392", d["nyDockGo"]["txt"] == "2,392원 내용 보기", {"d": d["nyDockGo"]})
            add(prefix + ".ready_nyDockGo_2,392_old792없음", d["has792"] == 0 and d["has15840"] == 0, {"c792": d["has792"]})
        if state == "used":
            add(prefix + ".used_정가_2,990원", d["ny"]["txt"] == "2,990원으로 열두 달 펼쳐 보기" and d["nyDockGo"]["txt"] == "2,990원 내용 보기", {"ny": d["ny"]})
            add(prefix + ".used_2392없음", d["has2392"] == 0 and d["has792"] == 0, {"c2392": d["has2392"], "c792": d["has792"]})
            add(prefix + ".used_cp20ny없음", d["cpny"] is None, {"cpny": d["cpny"]})
        if shot:
            page.screenshot(path=str(SH / shot))
            out["shot"] = shot
        out["evs"] = log["evs"][:]
        out["posts"] = log["posts"][:]
        add(prefix + ".POST_0", len(log["posts"]) == 0, log["posts"][:3])
    except Exception as e:
        out["error"] = repr(e)[:400]
        add(prefix + ".실행오류", False, out["error"])
    finally:
        ctx.close()
    R["cases"][prefix] = out
    save()
    print("CASE", prefix, "OK" if not any(f.startswith(prefix + ".") for f in FAILS) else "HAS_FAIL", flush=True)
    return out


def run_before(browser, topic, w, h, hopt_idx=0, key=None):
    """라이브(v45 0ccccb4d) 기준값 — layout 비교용 (같은 플로우, 상태 none)."""
    ctx, page, errs, log = new_page(browser, w, h, "none", "live")
    key = key or ("%s_%d" % (topic, w))
    try:
        goto(page, "bef_" + key)
        do_main_flow(page, topic, TOPIC_WORRY[topic], hopt_idx)
        st = page.evaluate(STRIP_JS)
        tx = page.evaluate(TEXT_JS)
        st["texts"] = tx
        st["errs"] = errs["pageerror"][:3]
        BEFORE[key] = st
        print("BEFORE", key, "stripH", st.get("stripH"), "span7", st.get("span7"), "caps", [p["cap"] for p in st["pages"]], "| naenae", tx["naenae"], "nyb", (tx["nyb"] or "")[:24], "copy2026", tx["html_copy2026"], flush=True)
    except Exception as e:
        print("BEFORE ERR", key, repr(e)[:300], flush=True)
        BEFORE[key] = {"error": repr(e)[:300]}
    finally:
        ctx.close()
    (EV / "before_v45a.json").write_text(json.dumps(BEFORE, ensure_ascii=False, indent=1), encoding="utf-8")



def run_login_test(browser, w, h):
    """로그인 경로: 상단 「카톡 로그인」 누름 → /api/auth/kakao/login?next=… 이동 확인 (모의)."""
    prefix = "%d.login" % w
    ctx, page, errs, log = new_page(browser, w, h, "none", "v45a")
    hits = []
    out = None
    def api_login(route, req):
        hits.append(req.url[:400])
        return route.fulfill(status=200, body=b"<html><body>LOGIN_STUB</body></html>", headers={"Content-Type": "text/html; charset=utf-8"})
    try:
        page.route("https://api.paljagyeol.com/api/auth/kakao/login*", api_login)
        page.route("https://api.paljagyeol.com/api/auth/me*", lambda r, q: r.fulfill(status=200, body=b'{"ok":true,"d":{"loggedIn":false}}', headers={"Content-Type": "application/json", "Access-Control-Allow-Origin": "https://paljagyeol.com", "Access-Control-Allow-Credentials": "true"}))
        goto(page, "login_%d" % w)
        vis = page.evaluate("()=>{const b=document.querySelector('#cpbar .cpgo'); if(!b||!b.getClientRects().length) return false; const r=b.getBoundingClientRect(); const e=document.elementFromPoint(r.left+r.width/2, r.top+r.height/2); return !!(e&&e.closest('#cpbar .cpgo'));}")
        add(prefix + ".상단_카톡로그인_보임", vis is True, {"vis": vis})
        page.locator("#cpbar .cpgo").click()
        try:
            page.wait_for_function("()=>location.href.indexOf('/api/auth/kakao/login')>=0 || document.body.innerText.indexOf('LOGIN_STUB')>=0", timeout=8000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        url = page.url
        evs = log["evs"][:]
        out = {"hits": hits, "url": url[:300], "evs": evs, "pageerror": errs["pageerror"][:3]}
        add(prefix + ".kakao_login_이동", any("/api/auth/kakao/login" in u for u in hits) or "/api/auth/kakao/login" in url, out)
        add(prefix + ".ev_kf_tap", "kf_tap" in evs, {"evs": evs})
        if hits:
            from urllib.parse import urlsplit, parse_qs
            qs = parse_qs(urlsplit(hits[0]).query)
            add(prefix + ".next_파라미터", bool(qs.get("next") and qs["next"][0].startswith("/")), {"next": qs.get("next")})
        add(prefix + ".pageerror_0", len(errs["pageerror"]) == 0, errs["pageerror"][:3])
    except Exception as e:
        add(prefix + ".실행오류", False, repr(e)[:300])
    finally:
        ctx.close()
    R["cases"][prefix] = out or {}
    save()


def main():
    R["meta"] = {
        "v45a_md5": hashlib.md5(V45A).hexdigest(), "v45a_size": len(V45A),
        "live_md5": hashlib.md5(LIVE).hexdigest(), "live_size": len(LIVE),
    }
    add("meta.v45a_md5_일치", hashlib.md5(V45A).hexdigest() == V45A_MD5 and len(V45A) == V45A_SIZE, R["meta"])
    add("meta.live_md5_0ccccb4d", hashlib.md5(LIVE).hexdigest() == LIVE_MD5 and len(LIVE) == LIVE_SIZE, R["meta"])
    sel = sys.argv[1] if len(sys.argv) > 1 else "all"
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        if sel == "before":
            for topic in ("love", "work", "wealth", "relation"):
                run_before(b, topic, 390, 844)
            run_before(b, "baby", 390, 844, 0, "baby0_390")
            run_before(b, "baby", 390, 844, 2, "baby3_390")
            for topic in ("love", "wealth"):
                run_before(b, topic, 320, 568)
            run_before(b, "baby", 320, 568, 0, "baby0_320")
            run_before(b, "love", 1536, 743)
        elif sel == "w390":
            W, H = 390, 844
            for topic in ("love", "work", "wealth", "relation"):
                for state in ("none", "ready", "used"):
                    worry = TOPIC_WORRY[topic]
                    cm = "none"
                    if topic == "love" and state in ("none", "ready"):
                        cm = "all3"
                    elif state == "used":
                        cm = "one0"
                    elif state in ("none", "ready"):
                        cm = "go_only"
                    shot = None
                    if topic == "love" and state == "none":
                        shot = "v45a_result_love_none_390.png"
                    if topic == "love" and state in ("ready", "used"):
                        shot = "v45a_result_love_%s_390.png" % state
                    if topic in ("wealth", "relation") and state == "none":
                        shot = "v45a_result_%s_none_390.png" % topic
                    run_main_case(b, state, topic, W, H, worry, cm, shot)
            run_main_case(b, "none", "baby", 390, 844, TOPIC_WORRY["baby"], "none", "v45a_result_baby0_none_390.png", hopt_idx=0, pgs_key="baby0")
            run_main_case(b, "none", "baby", 390, 844, TOPIC_WORRY["baby"], "none", "v45a_result_baby3_none_390.png", hopt_idx=2, pgs_key="baby3")
        elif sel == "w320":
            W, H = 320, 568
            for topic in ("love", "work", "wealth", "relation"):
                for state in ("none", "ready", "used"):
                    worry = TOPIC_WORRY[topic]
                    cm = "none"
                    if topic == "love" and state == "none":
                        cm = "go_only"
                    if topic == "love" and state == "used":
                        cm = "one0"
                    shot = ("v45a_result_love_%s_320.png" % state) if topic == "love" else None
                    run_main_case(b, state, topic, W, H, worry, cm, shot)
            run_main_case(b, "none", "baby", 320, 568, TOPIC_WORRY["baby"], "none", None, hopt_idx=0, pgs_key="baby0")
        elif sel == "d1536":
            W, H = DESK
            run_main_case(b, "none", "love", W, H, TOPIC_WORRY["love"], "go_only", "v45a_result_love_none_1536.png")
            run_main_case(b, "ready", "love", W, H, TOPIC_WORRY["love"], "go_only", None)
            run_main_case(b, "used", "love", W, H, TOPIC_WORRY["love"], "one0", None)
            for topic in ("work", "wealth", "relation"):
                run_main_case(b, "none", topic, W, H, TOPIC_WORRY[topic], "none", "v45a_result_%s_none_1536.png" % topic)
            run_newyear_case(b, "none", W, H, "v45a_newyear_none_1536.png")
        elif sel == "ny":
            for (w, h) in WIDTHS:
                for state in ("none", "ready", "used"):
                    shot = ("v45a_newyear_%s_390.png" % state) if w == 390 else None
                    run_newyear_case(b, state, w, h, shot)
        elif sel == "login":
            for (w, h) in [(390, 844), (320, 568), DESK]:
                run_login_test(b, w, h)
        elif sel == "all":
            for topic in ("love", "work", "wealth", "relation"):
                run_before(b, topic, 390, 844)
            run_before(b, "baby", 390, 844, 0, "baby0_390")
            run_before(b, "baby", 390, 844, 2, "baby3_390")
            for topic in ("love", "wealth"):
                run_before(b, topic, 320, 568)
            run_before(b, "baby", 320, 568, 0, "baby0_320")
            run_before(b, "love", 1536, 743)
            W, H = 390, 844
            for topic in ("love", "work", "wealth", "relation"):
                for state in ("none", "ready", "used"):
                    worry = TOPIC_WORRY[topic]
                    cm = "all3" if (topic == "love" and state in ("none", "ready")) else ("one0" if state == "used" else ("go_only" if state in ("none", "ready") else "none"))
                    shot = None
                    if topic == "love" and state == "none": shot = "v45a_result_love_none_390.png"
                    if topic == "love" and state in ("ready", "used"): shot = "v45a_result_love_%s_390.png" % state
                    if topic in ("wealth", "relation") and state == "none": shot = "v45a_result_%s_none_390.png" % topic
                    run_main_case(b, state, topic, W, H, worry, cm, shot)
            run_main_case(b, "none", "baby", 390, 844, TOPIC_WORRY["baby"], "none", "v45a_result_baby0_none_390.png", hopt_idx=0, pgs_key="baby0")
            run_main_case(b, "none", "baby", 390, 844, TOPIC_WORRY["baby"], "none", "v45a_result_baby3_none_390.png", hopt_idx=2, pgs_key="baby3")
            W, H = 320, 568
            for topic in ("love", "work", "wealth", "relation"):
                for state in ("none", "ready", "used"):
                    cm = "go_only" if (topic == "love" and state == "none") else ("one0" if (topic == "love" and state == "used") else "none")
                    shot = ("v45a_result_love_%s_320.png" % state) if topic == "love" else None
                    run_main_case(b, state, topic, W, H, TOPIC_WORRY[topic], cm, shot)
            run_main_case(b, "none", "baby", 320, 568, TOPIC_WORRY["baby"], "none", None, hopt_idx=0, pgs_key="baby0")
            W, H = DESK
            run_main_case(b, "none", "love", W, H, TOPIC_WORRY["love"], "go_only", "v45a_result_love_none_1536.png")
            run_main_case(b, "ready", "love", W, H, TOPIC_WORRY["love"], "go_only", None)
            run_main_case(b, "used", "love", W, H, TOPIC_WORRY["love"], "one0", None)
            for topic in ("work", "wealth", "relation"):
                run_main_case(b, "none", topic, W, H, TOPIC_WORRY[topic], "none", None)
            run_newyear_case(b, "none", W, H, "v45a_newyear_none_1536.png")
            for (w, h) in WIDTHS:
                for state in ("none", "ready", "used"):
                    shot = ("v45a_newyear_%s_390.png" % state) if w == 390 else None
                    run_newyear_case(b, state, w, h, shot)
            for (w, h) in [(390, 844), (320, 568), DESK]:
                run_login_test(b, w, h)
        b.close()
    save()
    print("\n===== %s: %d/%d PASS =====" % (sel, R["n_pass"], R["n_total"]), flush=True)
    if FAILS:
        print("FAILS:", FAILS[:50])


if __name__ == "__main__":
    main()
