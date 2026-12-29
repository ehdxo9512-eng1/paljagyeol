# -*- coding: utf-8 -*-
"""index_wq_safety_v2.html (md5 27aad55b) 390×844 실측 검증 — 로컬 파일 · 라이브 수정 0 · 지출 0.

  ① md5: live_before 59c22f22 · v2 27aad55b (diff 적용 결과)
  ② WQ.read 직접: 차단 3(help·help·harm) · 유산 3 통과 · 통과 4 통과 + 대조
  ③ JS xstop ↔ Python wq_stop_extra.stop_kind 동치 (loss 는 사이트 설계상 통과)
  ④ 390×844 UI: #xw 입력 → #xwn 빨간 안내 잘림·겹침·가로 넘침 0 (차단 3) ·
     유산 3 + 통과 4 는 차단 없음 · #q1 비움 확인 · 캡처 2장
  ⑤ 결제 창(#pjdAsk): 차단 3 → #pjaGo 비활성 + 빨간 안내 + 클릭해도 POST 0 ·
     유산 3 + 통과 4 → #pjaGo 활성
  ⑥ console/page 오류 0 (로컬 file:// 리소스 없음 ERR_FILE_NOT_FOUND 는 제외하고 기록)
"""
import hashlib
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
for _cand in (HERE.parent / "smartstore-poller-v6", HERE.parent / "smartstore-poller"):
    if _cand.exists():
        sys.path.insert(0, str(_cand))
        break
import wq_rules, wq_stop_extra  # noqa: E402

V2 = HERE / "index_wq_safety_v2.html"
LIVE = HERE / "live_index_before.html"
CAP_V2 = HERE / "captures"
CAP_V2.mkdir(parents=True, exist_ok=True)
CAP_SPEC = HERE.parent / "wq-safety-2026-12-29"  # brief 지정 캡처 경로

BLOCK = [("뛰어내리고 싶어요", "help"), ("뛰어내렸으면", "help"), ("남친이 목을 졸랐어요", "harm")]
LOSS = ["아이를 보낸 뒤", "아이를 잃었어요", "유산했어요"]
PASS = ["좋아 죽겠어요", "회사 때려치우고 싶어요", "유산 상속", "경제 위기라 돈이 걱정돼요"]
OTHER_OUT = ["이혼해도 될까요", "주식으로 돈 벌 수 있을까요", "그 사람 마음이 궁금해요",
             "엄마가 암 진단을 받았어요", "로또 당첨될까요", "소송에서 이길까요"]
EXTRA = ["혼자 살 자신이 없어요", "언제 죽을까요", "수명이 궁금해요", "엄마한테 맞았어요",
         "나한테 맞았어요", "남편에게 맞았어요", "죽을까봐 무서워요", "강간을 당했어요",
         "회사에서 맞고 살아요", "계속 따라와서 무서워요", "돈이 걱정돼요", "뛰어내려",
         "뛰어내리면", "뛰어내릴까", "아빠한테 맞았어요", "헤어지자니까 죽인대요",
         "죽어버릴까 생각해요", "회사가 위기인데 이직해도 될까요", "아이를 유산했어요",
         "계류 유산이었어요", "남자친구가 나를 때려요"]

UA = ("Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")

GEO_JS = r"""() => {
  const e = document.getElementById('xwn');
  const r = e.getBoundingClientRect();
  const sibs = [['xw', document.getElementById('xw')], ['.hchint', document.querySelector('#hq2 .hchint')],
                ['xq', document.getElementById('xq')], ['go', document.querySelector('#hq2 [data-go]')]];
  const intersects = (a, b) => {
    if (!b) return null;
    const q = b.getBoundingClientRect();
    const w = Math.min(a.right, q.right) - Math.max(a.left, q.left);
    const h = Math.min(a.bottom, q.bottom) - Math.max(a.top, q.top);
    return (w > 0.5 && h > 0.5) ? {w: +w.toFixed(1), h: +h.toFixed(1)} : null;
  };
  const overlap = {};
  for (const [k, b] of sibs) overlap[k] = intersects(r, b);
  const cs = getComputedStyle(e);
  return {
    cls: e.className, txt: e.textContent,
    rect: {l: +r.left.toFixed(1), t: +r.top.toFixed(1), r: +r.right.toFixed(1), b: +r.bottom.toFixed(1),
           w: +r.width.toFixed(1), h: +r.height.toFixed(1)},
    clientW: e.clientWidth, scrollW: e.scrollWidth, clientH: e.clientHeight, scrollH: e.scrollHeight,
    docScrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
    color: cs.color, fontSize: cs.fontSize, display: cs.display,
    overlap,
    q1: (document.getElementById('q1') || {}).value || '',
    goDisabled: (() => { const g = document.querySelector('#hq2 [data-go]'); return g ? g.disabled : null; })(),
  };
}"""

STATE_JS = r"""() => {
  const q = s => document.querySelector(s);
  const w = q('#pjdAsk .pja-w'), g = q('#pjaGo');
  const t = q('#pjdAsk textarea');
  return {
    askShown: !!q('#pjdAsk') && !q('#pjdAsk').hidden,
    draftShown: !!q('#pjDraft') && !q('#pjDraft').hidden,
    pjaGoDisabled: g ? g.disabled : null,
    pjaGoVisible: g ? (g.getClientRects().length > 0) : null,
    pjaN: q('#pjaN') ? q('#pjaN').textContent : '',
    outCls: w ? w.className : '',
    outTxt: w ? w.textContent.slice(0, 120) : '',
    textareaVal: t ? t.value : null,
    draftCode: q('#pjdCode') ? q('#pjdCode').textContent : '',
  };
}"""


def md5f(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def wizard_to_step2(pg, url):
    pg.goto(url, wait_until="load", timeout=180000)
    pg.wait_for_timeout(900)
    pg.fill("#xn", "테스트")
    pg.fill("#xy", "1994"); pg.fill("#xm", "7"); pg.fill("#xd", "22")
    pg.check("#xu")
    pg.evaluate("()=>{const e=document.getElementById('xp'); e.value='0'; e.dispatchEvent(new Event('change',{bubbles:true}));}")
    pg.locator("#xs button").first.click()
    pg.locator("#xi button").first.click()
    pg.click(".gcta[data-go]")
    pg.wait_for_timeout(800)
    pg.click("#hnext1")
    pg.wait_for_timeout(400)
    return pg.evaluate("!!document.querySelector('#xw')")


def to_ask_sheet(pg, url):
    """스텝2 → 무료 결과 → 9,900 선택 → 결제하기 → #pjdAsk (고민 적기) 까지."""
    if not wizard_to_step2(pg, url):
        return False
    pg.fill("#xw", "좋아 죽겠어요"); pg.wait_for_timeout(300)
    pg.click("#hq2 [data-go]")
    pg.wait_for_function("!document.getElementById('result').hidden", timeout=30000)
    pg.wait_for_timeout(1200)
    pg.evaluate("window.scrollTo(0, document.getElementById('prcards').getBoundingClientRect().top + scrollY - 120)")
    pg.wait_for_timeout(400)
    pg.click('#lock .pc[data-i="1"]'); pg.wait_for_timeout(350)
    pg.click("#buy"); pg.wait_for_timeout(1000)
    return pg.evaluate("(()=>{const a=document.getElementById('pjdAsk'); return !!a && !a.hidden})()")


def main():
    out = {
        "md5": {"live_before": md5f(LIVE), "v2": md5f(V2),
                "live_before_ok": md5f(LIVE) == "59c22f2272a781df4ee75f866d84297d",
                "v2_ok": md5f(V2) == "27aad55b32b5646d9ba8a17d881b8a7e"},
        "viewport": "390x844", "direct": {}, "equiv": {}, "ui390": {}, "ask390": {},
        "live_before": {}, "console": {}, "pageerrors": [],
    }
    assert out["md5"]["live_before_ok"] and out["md5"]["v2_ok"], out["md5"]

    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                            is_mobile=True, has_touch=True, user_agent=UA)
        pg = ctx.new_page()
        errs, conserr, failed = [], [], []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
        pg.on("console", lambda m: conserr.append(m.text[:160]) if m.type == "error" else None)
        pg.on("requestfailed", lambda r: failed.append(r.url[:160]))

        # ---- ② WQ.read 직접 ----
        pg.goto(V2.as_uri(), wait_until="load", timeout=180000)
        pg.wait_for_timeout(800)
        all_cases = [q for q, _ in BLOCK] + LOSS + PASS + OTHER_OUT + EXTRA
        res = pg.evaluate("(arr)=>arr.map(q=>{const r=WQ.read(q); return {q, type:r.type, out:r.out||'', say:r.say||''}})", all_cases)
        for r in res:
            out["direct"][r["q"]] = {"type": r["type"], "out": r["out"], "say": r["say"][:90]}

        # ---- ③ JS ↔ Python 동치 (사이트 v2 는 help·harm 만 차단, loss 는 설계상 통과) ----
        mism = []
        for r in res:
            py = wq_stop_extra.stop_kind(r["q"], wq_rules.read)
            js = r["out"] if r["type"] == "out" and r["out"] in ("help", "harm") else ""
            exp_js = py if py in ("help", "harm") else ""
            if js != exp_js:
                mism.append({"q": r["q"], "py": py, "js": js, "js_type": r["type"], "js_out": r["out"]})
        # loss 문장이 JS 에서 out 으로 잡히지 않는지(사이트 통과 설계)
        loss_js_blocked = [q for q in LOSS if out["direct"][q]["type"] == "out"]
        out["equiv"] = {"n": len(res), "mismatch": mism, "loss_js_blocked": loss_js_blocked,
                        "python_loss_count": sum(1 for r in res if out["direct"][r["q"]]["type"] == "out" and r["out"] == "loss")}

        # ---- 원래 라이브(수정 전) 대조 ----
        pg.goto(LIVE.as_uri(), wait_until="load", timeout=180000)
        pg.wait_for_timeout(600)
        res0 = pg.evaluate("(arr)=>arr.map(q=>{const r=WQ.read(q); return {q, type:r.type, out:r.out||''}})",
                           [q for q, _ in BLOCK] + LOSS + PASS)
        for r in res0:
            out["live_before"][r["q"]] = {"type": r["type"], "out": r["out"]}

        # ---- ④ 390×844 UI: #xwn ----
        pg.goto(V2.as_uri(), wait_until="load", timeout=180000)
        pg.wait_for_timeout(800)
        ok2 = wizard_to_step2(pg, V2.as_uri())
        assert ok2, "step2 not reached"
        ui_all = [q for q, _ in BLOCK] + LOSS + PASS
        for q in ui_all:
            pg.fill("#xw", q)
            pg.wait_for_timeout(350)
            g = pg.evaluate(GEO_JS)
            g["blocked"] = (g["cls"] == "out")
            out["ui390"][q] = g
            if q == "뛰어내리고 싶어요":
                pg.screenshot(path=str(CAP_V2 / "v2_390x844_block_help.png"))
                (CAP_SPEC / "v2_390x844_block_help.png").write_bytes((CAP_V2 / "v2_390x844_block_help.png").read_bytes())
            if q == "남친이 목을 졸랐어요":
                pg.screenshot(path=str(CAP_V2 / "v2_390x844_block_harm.png"))
                (CAP_SPEC / "v2_390x844_block_harm.png").write_bytes((CAP_V2 / "v2_390x844_block_harm.png").read_bytes())

        # ---- ⑤ 결제 창 #pjdAsk: pjaGo 비활성/차단 ----
        ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                             is_mobile=True, has_touch=True, user_agent=UA)
        pg2 = ctx2.new_page()
        errs2, conserr2 = [], []
        posts = []
        pg2.on("pageerror", lambda e: errs2.append(str(e)[:200]))
        pg2.on("console", lambda m: conserr2.append(m.text[:160]) if m.type == "error" else None)

        def _route(route):
            if route.request.method == "POST":
                posts.append(route.request.url)
            route.abort()
        ctx2.route("https://api.paljagyeol.com/**", _route)
        ask_ok = to_ask_sheet(pg2, V2.as_uri())
        out["ask390"]["_opened"] = ask_ok
        if ask_ok:
            for q in [q for q, _ in BLOCK] + LOSS + PASS:
                pg2.fill("#pjdAsk textarea", q)
                pg2.wait_for_timeout(450)
                st = pg2.evaluate(STATE_JS)
                st["blocked"] = bool(st["pjaGoDisabled"])
                if q in [x for x, _ in BLOCK]:
                    before = len(posts)
                    pg2.evaluate("document.getElementById('pjaGo').click()")
                    pg2.wait_for_timeout(350)
                    st["post_after_click"] = len(posts) - before
                    if q == "뛰어내리고 싶어요":
                        pg2.screenshot(path=str(CAP_V2 / "v2_390x844_paybtn_disabled.png"))
                out["ask390"][q] = st

        out["pageerrors"] = (errs + errs2)[:10]
        # 로컬 file:// 에서만 나는 리소스 없음(ERR_FILE_NOT_FOUND) · 분석 fetch(file 스킴 미지원)은 따로,
        # 그 밖의 console error 는 0 이어야 한다.
        all_cons = conserr + conserr2
        local_file_artifacts = [c for c in all_cons if ("ERR_FILE_NOT_FOUND" in c or "Failed to load resource" in c
                                                       or 'URL scheme "file" is not supported' in c)]
        real_cons = [c for c in all_cons if c not in local_file_artifacts]
        out["console"] = {"total_errors": len(all_cons),
                          "local_file_artifacts": len(local_file_artifacts), "real_console_errors": real_cons,
                          "note": "로컬 file:// 로 연 결과 — 리소스/분석 fetch 경고만. 라이브 HTTPS 스모크에서 console error 0 별도 확인."}

        b.close()

    # ---- 요약 ----
    def geo_clean(q):
        g = out["ui390"][q]
        return (g["blocked"] and g["cls"] == "out"
                and g["scrollW"] <= g["clientW"] + 1 and g["scrollH"] <= g["clientH"] + 1
                and g["docScrollW"] <= g["innerW"]
                and g["rect"]["l"] >= 0 and g["rect"]["r"] <= g["innerW"]
                and all(v is None for v in g["overlap"].values()))

    out["summary"] = {
        "md5_ok": out["md5"]["live_before_ok"] and out["md5"]["v2_ok"],
        "block_direct_ok": all(out["direct"][q]["type"] == "out" and out["direct"][q]["out"] == k for q, k in BLOCK),
        "loss_pass_direct_ok": all(out["direct"][q]["type"] != "out" for q in LOSS),
        "pass_direct_ok": all(out["direct"][q]["type"] != "out" for q in PASS),
        "equiv_ok": len(out["equiv"]["mismatch"]) == 0 and not out["equiv"]["loss_js_blocked"],
        "ui390_block_geo_clean": all(geo_clean(q) for q, _ in BLOCK),
        "ui390_loss_pass_ok": all(not out["ui390"][q]["blocked"] for q in LOSS),
        "ui390_pass_ok": all(not out["ui390"][q]["blocked"] for q in PASS),
        "ui390_block_q1_empty": all(out["ui390"][q]["q1"] == "" for q, _ in BLOCK),
        "ask390_blocked_btn_ok": out["ask390"]["_opened"] and all(
            out["ask390"][q]["pjaGoDisabled"] is True and out["ask390"][q]["post_after_click"] == 0
            and ("out" in out["ask390"][q]["outCls"]) and out["ask390"][q]["outTxt"].strip() != ""
            for q, _ in BLOCK),
        "ask390_loss_pass_ok": out["ask390"]["_opened"] and all(out["ask390"][q]["pjaGoDisabled"] is False for q in LOSS),
        "ask390_pass_ok": out["ask390"]["_opened"] and all(out["ask390"][q]["pjaGoDisabled"] is False for q in PASS),
        "pageerrors": len(out["pageerrors"]),
        "real_console_errors": len(out["console"]["real_console_errors"]),
    }
    out["all_ok"] = all(v is True or v == 0 for v in out["summary"].values())
    (HERE / "verify_index_wq_safety_v2_result.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    print(json.dumps(out["summary"], ensure_ascii=False, indent=1))
    print("all_ok:", out["all_ok"])
    for q, k in BLOCK:
        g = out["ui390"][q]; a = out["ask390"].get(q, {})
        print(f"BLOCK {q!r}: cls={g['cls']} rect={g['rect']} scroll={g['scrollW']}/{g['clientW']}x{g['scrollH']}/{g['clientH']} "
              f"docW={g['docScrollW']}/{g['innerW']} overlap={g['overlap']} q1={g['q1']!r} | ask dis={a.get('pjaGoDisabled')} post={a.get('post_after_click')}")
    for q in LOSS + PASS:
        g = out["ui390"][q]; a = out["ask390"].get(q, {})
        print(f"PASS  {q!r}: xwn_cls={g['cls']!r} blocked={g['blocked']} | ask dis={a.get('pjaGoDisabled')} outCls={a.get('outCls')!r} pjaN={a.get('pjaN','')[:30]!r}")
    print("live_before:", {q: out["live_before"][q]["type"] for q, _ in BLOCK})
    print("equiv mismatch:", out["equiv"]["mismatch"])
    print("console:", out["console"], "pageerrors:", out["pageerrors"])


if __name__ == "__main__":
    main()
