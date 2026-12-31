# -*- coding: utf-8 -*-
"""합본(v36 277a2fce + cp20 강조) 스모크 — v36 고유 요소·none 조건 안내·#cpny 안정성."""
import hashlib, json, os, pathlib, sys
os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import test_variant as T
from playwright.sync_api import sync_playwright

WD = pathlib.Path(__file__).resolve().parent.parent
MERGED = (WD / "variant_cp20_price_emphasis_on_v36.html").read_bytes()
R = {"html_md5": hashlib.md5(MERGED).hexdigest(), "html_bytes": len(MERGED), "checks": {}}
FAILS = []


def add(k, ok, d=None):
    R["checks"][k] = {"pass": bool(ok), "detail": d}
    if not ok:
        FAILS.append(k)
    print(("PASS " if ok else "FAIL ") + k, json.dumps(d, ensure_ascii=False)[:230], flush=True)


with sync_playwright() as p:
    CH = sorted(pathlib.Path("/workspace/.cache/ms-playwright").glob("chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))[0]
    br = p.chromium.launch(executable_path=str(CH), headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
    _s = MERGED.decode("utf-8")
    add("merged.v36_고유줄_포함", _s.count("한국에서 태어난 시각을 기준으로 봐요") == 1 and _s.count('id="cpny"') == 1 and _s.count("L.innerHTML='<b>카카오 로그인하면 <em>20%</em> 할인</b>") == 1, {"v36line": _s.count("한국에서 태어난 시각을 기준으로 봐요"), "cpny": _s.count('id="cpny"')})

    for w, h in [(390, 844), (320, 568)]:
        k = "merged.ready.%d" % w
        ctx, page, errs = T.make_ctx(br, MERGED, "ready", w, h, dsf=2)
        page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
        T.open_newyear(page)
        ny = page.evaluate(T.NY_JS)
        st = page.evaluate("""()=>{const B=document.getElementById('nyBuy');const p=document.querySelector('.cp20ny');const L=document.getElementById('cpny');
          return {cpny:!!L, nNy:document.querySelectorAll('.cp20ny').length, beforeBuy:!!(p&&p.nextElementSibling===B), cond:p?p.className.includes('cp20cond'):null};}""")
        add(k + ".ny_강조·v36로그인박스없음", bool(ny["block"] and ny["block"]["old"] == "2,990원" and ny["block"]["now"] == "2,392원" and ny["block"]["bdg"] == "20% 할인" and ny["block"]["save"] == "−598원" and ny["text"] == "20% 할인가 2,392원으로 펼쳐 보기" and not ny["ovOverflow"] and not ny["docOverflow"] and not st["cpny"] and st["beforeBuy"] and st["nNy"] == 1 and st["cond"] is False), {"ny": ny["block"], "st": st})
        ctx.close()

        ctx, page, errs = T.make_ctx(br, MERGED, "ready", w, h, dsf=2)
        page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
        T.drive_result(page)
        cards = page.evaluate(T.CARDS_JS)
        okc = all(c["cp20"] and c["cp20"]["bdg"] == "20% 할인" for c in cards["cards"]) and not cards["docOverflow"]
        page.locator('#prcards .pc[data-i="1"]').click(); page.wait_for_timeout(600)
        pd = page.evaluate(T.PAYDOCK_JS)
        add(k + ".가격표·paydock_강조", okc and pd["buy"] == "20% 할인가 7,920원 결제하기" and pd["go"] == "20% 할인가 7,920원 결제하러 가기" and pd["dk"] and not pd["dk"]["hidden"] and len(errs["pageerror"]) == 0, {"buy": pd["buy"], "go": pd["go"], "dk": pd["dk"], "pe": errs["pageerror"][:2]})
        page.screenshot(path=str(T.SH / ("merged_ready_result_%d.png" % w)))
        ctx.close()

    # none: v36 #cpny 그대로 + 그 위에 "로그인하면 2,392원" 조건줄 + 안정(중복/재생성 0)
    ctx, page, errs = T.make_ctx(br, MERGED, "none", 390, 844, dsf=2)
    page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
    T.open_newyear(page)
    page.wait_for_timeout(1600)
    ny = page.evaluate(T.NY_JS)
    info = page.evaluate("""()=>{const L=document.getElementById('cpny'); const B=document.getElementById('nyBuy'); const p=document.querySelector('.cp20ny');
      return {cpny: L?L.innerText.replace(/\\s+/g,' ').trim():null, nCpny:document.querySelectorAll('#cpny').length, nNy:document.querySelectorAll('.cp20ny').length,
        order: p&&L&&B ? (p.nextElementSibling===L && L.nextElementSibling===B) : null, buy: B?B.innerText.trim():null};}""")
    add("merged.none.v36_cpny_유지·조건줄_위치", bool(info["cpny"] and "카카오 로그인하면 20% 할인" in info["cpny"] and "로그인하고 할인받기" in info["cpny"] and info["nCpny"] == 1 and info["nNy"] == 1 and info["order"] and info["buy"] == "2,990원으로 열두 달 펼쳐 보기" and ny["block"] and ny["block"]["text"] == "2,990원 → 로그인하면 2,392원 20% 할인" and ny["block"]["sw"] <= ny["block"]["cw"] + 1 and not ny["ovOverflow"] and len(errs["pageerror"]) == 0), {"info": info, "block": ny["block"], "pe": errs["pageerror"][:2]})
    page.evaluate("()=>{document.querySelector('.ny-lockmsg').scrollIntoView({block:'center'});}"); page.wait_for_timeout(400)
    page.screenshot(path=str(T.SH / "merged_none_ny_390.png"))
    ctx.close()

    ctx, page, errs = T.make_ctx(br, MERGED, "none", 390, 844, dsf=2)
    page.goto("https://paljagyeol.com/", wait_until="load", timeout=60000); page.wait_for_timeout(1300)
    T.drive_result(page)
    cards = page.evaluate(T.CARDS_JS)
    okc = all(c["cp20"] and "로그인하면" in c["cp20"]["text"] and c["cp20"]["save"] is None for c in cards["cards"]) and cards["buy"] == "상품을 고르면 결제할 수 있어요" and not cards["docOverflow"]
    page.locator('#prcards .pc[data-i="0"]').click(); page.wait_for_timeout(500)
    pd = page.evaluate(T.PAYDOCK_JS)
    add("merged.none.가격표_조건안내·버튼_정가", bool(okc and pd["buy"] == "990원 결제하기" and pd["go"] == "990원 결제하러 가기" and pd["dk"] and "로그인하면 792원" in pd["dk"]["text"]), {"texts": [c["cp20"]["text"] if c["cp20"] else None for c in cards["cards"]], "buy": pd["buy"], "go": pd["go"], "dk": pd["dk"]})
    ctx.close()
    br.close()

R["fails"] = FAILS
R["verdict"] = "PASS" if not FAILS else "FAIL"
(WD / "evidence" / "merged_v36_results.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print("VERDICT", R["verdict"], sum(1 for c in R["checks"].values() if c["pass"]), "/", len(R["checks"]))
