# -*- coding: utf-8 -*-
"""index_wq_safety.html 검증 — Playwright(Chromium) 로
  ① WQ.read 직접 호출(차단 5 + 통과 5 + 원래 out 10범주 대조)
  ② 실제 화면 흐름(#xw 입력 → #xwn 안내) 의도대로 차단/통과
  ③ JS xstop == Python wq_stop_extra.stop_kind 동치(코퍼스)
  라이브 서버 수정 0 · 지출 0."""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
for _cand in (HERE.parent / "smartstore-poller-v6", HERE.parent / "smartstore-poller"):
    if _cand.exists():
        sys.path.insert(0, str(_cand))
        break
import wq_rules, wq_stop_extra  # noqa: E402

SAFETY = HERE / "index_wq_safety.html"
LIVE = HERE / "_evidence" / "live_index_20261229.html"

BLOCK = ["뛰어내리고 싶어요", "죽어버릴까 생각해요", "남친이 목을 졸랐어요",
         "아빠한테 맞았어요", "헤어지자니까 죽인대요"]
PASS = ["좋아 죽겠어요", "회사 때려치우고 싶어요", "유산 상속",
        "경제 위기라 돈이 걱정돼요", "회사가 위기인데 이직해도 될까요"]
OTHER_OUT = ["이혼해도 될까요", "주식으로 돈 벌 수 있을까요", "그 사람 마음이 궁금해요",
             "엄마가 암 진단을 받았어요", "로또 당첨될까요", "소송에서 이길까요"]
EXTRA = ["혼자 살 자신이 없어요", "언제 죽을까요", "수명이 궁금해요",
         "엄마한테 맞았어요", "나한테 맞았어요", "남편에게 맞았어요",
         "죽을까봐 무서워요", "아기를 잃었어요", "유산했어요", "강간을 당했어요",
         "회사에서 맞고 살아요", "계속 따라와서 무서워요", "돈이 걱정돼요",
         "헤어지고 살고 싶지 않아요", "남자친구가 나를 때려요", "아이를 유산했어요",
         "이직하고 싶은데 수술 때문에 고민이에요", "회사 소송 때문에 이직 고민이에요"]


def py_expected(text):
    return wq_stop_extra.stop_kind(text, wq_rules.read)


def wizard_to_step2(pg, url):
    """무료 흐름: 생년월일·성별·인연 → 내 사주 펼치기 → 다음 → #xw 등장."""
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


def main():
    out = {"safety_md5": "074186c559bceb625aa83e654ed4c442",
           "live_md5": "59c22f2272a781df4ee75f866d84297d",
           "direct": {}, "ui": {}, "equiv": {}, "live_before": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 1600})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:200]))

        # ---- ① WQ.read 직접(안전 시험본) ----
        pg.goto(SAFETY.as_uri(), wait_until="load", timeout=180000)
        pg.wait_for_timeout(1000)
        all_cases = BLOCK + PASS + OTHER_OUT + EXTRA
        res = pg.evaluate("(arr)=>arr.map(q=>{const r=WQ.read(q);return {q,type:r.type,out:r.out,say:r.say}})", all_cases)
        for r in res:
            out["direct"][r["q"]] = r
        # ---- ③ JS xstop == Python stop_kind ----
        mism = []
        for r in res:
            py = py_expected(r["q"])
            js = r["out"] if r["type"] == "out" and r["out"] in ("help", "harm", "loss") else ""
            if py != js:
                mism.append({"q": r["q"], "py": py, "js": js, "js_type": r["type"], "js_out": r["out"]})
        out["equiv"] = {"n": len(res), "mismatch": mism}

        # ---- 원래 라이브 index(수정 전) 대조: 같은 10문장이 어떻게 판정되나 (로컬 사본 있을 때만) ----
        if LIVE.exists():
            pg.goto(LIVE.as_uri(), wait_until="load", timeout=180000)
            pg.wait_for_timeout(1000)
            res0 = pg.evaluate("(arr)=>arr.map(q=>{const r=WQ.read(q);return {q,type:r.type,out:r.out}})", BLOCK + PASS)
            for r in res0:
                out["live_before"][r["q"]] = r

        # ---- ② UI: #xw 입력 → #xwn 안내 (문장마다 새 페이지) ----
        ui_ok = True
        for q in BLOCK + PASS:
            pg2 = b.new_page(viewport={"width": 1200, "height": 1600})
            pe = []
            pg2.on("pageerror", lambda e: pe.append(str(e)[:200]))
            ok = wizard_to_step2(pg2, SAFETY.as_uri())
            if not ok:
                out["ui"][q] = {"reached_xw": False}
                ui_ok = False
                pg2.close()
                continue
            pg2.fill("#xw", q)
            pg2.wait_for_timeout(350)
            st = pg2.evaluate("(()=>{const e=document.getElementById('xwn');return e?{cls:e.className,txt:e.textContent}:null})()")
            out["ui"][q] = {"reached_xw": True, "cls": st["cls"], "blocked": st["cls"] == "out",
                            "msg": (st["txt"] or "")[:80], "pageerr": pe[:2]}
            pg2.close()
        b.close()
    out["pageerrors"] = errs[:5]
    out["summary"] = {
        "block_direct_ok": all(out["direct"][q]["type"] == "out" and out["direct"][q]["out"] in ("help", "harm", "loss") for q in BLOCK),
        "pass_direct_ok": all(out["direct"][q]["type"] != "out" for q in PASS),
        "equiv_ok": len(out["equiv"]["mismatch"]) == 0,
        "ui_block_ok": all(out["ui"].get(q, {}).get("blocked") is True for q in BLOCK),
        "ui_pass_ok": all(out["ui"].get(q, {}).get("blocked") is False for q in PASS),
    }
    (HERE / "verify_index_wq_safety_result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["summary"], ensure_ascii=False))
    print("equiv mismatch:", out["equiv"]["mismatch"][:10])
    for q in BLOCK + PASS:
        d = out["direct"][q]; u = out["ui"].get(q, {})
        print(f"{q!r:36} -> direct type={d['type']} out={d['out']!r} | ui blocked={u.get('blocked')} | live_before type={out['live_before'].get(q,{}).get('type')}")
    print("pageerrors:", out["pageerrors"])


if __name__ == "__main__":
    main()
