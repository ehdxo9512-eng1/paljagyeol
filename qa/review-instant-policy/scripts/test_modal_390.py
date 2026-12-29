# -*- coding: utf-8 -*-
"""격리 후기 패치 390px 실브라우저 시험 (2026-12-29).

- src/ 의 패치본(index.html · reviews_section.css/js)을 로컬 HTTP 서버로 올려 390×844 로 검사
- /api/reviews GET 은 라이브 공개 목록 스냅샷(logs/live_reviews_public.json), POST 는 201 published 모의
- 라이브 서버·DB 무접촉
"""
import json
import os
import pathlib
import sys
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))

from playwright.sync_api import sync_playwright  # noqa: E402

WD = pathlib.Path("/workspace/work/review-policy-instant-2026-12-29")
SITE = WD / "src"
SHOTS = WD / "screens"
SHOTS.mkdir(parents=True, exist_ok=True)
MOCK_GET = json.loads((WD / "logs" / "live_reviews_public.json").read_text(encoding="utf-8"))
UA = ("Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Mobile Safari/537.36")

R = {"at_kst": time.strftime("%Y-%m-%d %H:%M:%S"), "checks": {}, "facts": {}}
ok_all = True


def add(name, ok, detail=None):
    global ok_all
    ok_all = ok_all and bool(ok)
    R["checks"][name] = {"pass": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + " " + json.dumps(detail, ensure_ascii=False)[:500], flush=True)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(SITE)))
PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{PORT}"

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, user_agent=UA, locale="ko-KR", timezone_id="Asia/Seoul")
    page = ctx.new_page()
    errs = {"pageerror": [], "console": []}
    bad_res = []
    page.on("pageerror", lambda e: errs["pageerror"].append(str(e)))
    page.on("console", lambda m: errs["console"].append(m.text) if m.type == "error" else None)
    page.on("response", lambda r: bad_res.append({"status": r.status, "url": r.url}) if r.status >= 400 else None)

    post_seen = []
    post_reply = {"status": "published", "message": "후기가 게시됐어요."}

    def route_api(route):
        req = route.request
        if "/api/reviews" in req.url:
            if req.method == "GET":
                route.fulfill(status=200, content_type="application/json; charset=utf-8",
                              body=json.dumps(MOCK_GET, ensure_ascii=False))
            else:
                try:
                    post_seen.append(json.loads(req.post_data or "{}"))
                except Exception:
                    post_seen.append({})
                route.fulfill(status=201, content_type="application/json; charset=utf-8",
                              body=json.dumps({"ok": True, "id": 90 + len(post_seen), **post_reply},
                                              ensure_ascii=False))
        elif "/api/" in req.url:
            route.fulfill(status=404, content_type="application/json", body='{"ok":false}')
        else:
            route.continue_()

    page.route("**/*", route_api)

    page.goto(BASE + "/?qa=1&rt=" + str(int(time.time())), wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector("#reviews:not([hidden])", timeout=30000)
    page.wait_for_selector("#rvList .rv-card", timeout=30000)
    page.wait_for_timeout(800)

    add("load.review_cards", page.locator("#rvList .rv-card").count() == len(MOCK_GET["reviews"]),
        {"cards": page.locator("#rvList .rv-card").count(), "expected": len(MOCK_GET["reviews"])})

    # hooks·모달 존재
    hooks = page.evaluate("() => !!(window.__pjReviewsHooks && window.__pjReviewsHooks.openPolicy && window.__pjReviewsHooks.closePolicy)")
    add("js.hooks", hooks, hooks)

    # 390 폭 가로 넘침 0
    overflow = page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
    add("layout.no_horizontal_overflow", overflow["sw"] <= overflow["iw"], overflow)

    # 제목 옆 ? 버튼 위치·크기
    page.evaluate("() => document.getElementById('reviews').scrollIntoView({block:'start'})")
    page.wait_for_timeout(400)
    geo = page.evaluate("""() => {
      const r=(s)=>{const e=document.querySelector(s); if(!e) return null; const b=e.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),right:+b.right.toFixed(1),bottom:+b.bottom.toFixed(1)};};
      const t=document.getElementById('rvTitle'), btn=document.getElementById('rvPolicyBtn'), ic=document.querySelector('#rvPolicyBtn .rv-help-ic');
      return {title:r('#rvTitle'), btn:r('#rvPolicyBtn'), ic:r('#rvPolicyBtn .rv-help-ic'), titleText:t&&t.textContent.trim(),
              btnLabel:btn&&btn.getAttribute('aria-label'), btnTag:btn&&btn.tagName, icText:ic&&ic.textContent.trim(),
              hasHaspopup:btn&&btn.getAttribute('aria-haspopup'), controls:btn&&btn.getAttribute('aria-controls'),
              hidden:document.getElementById('rvPolicy').hidden };
    }""")
    R["facts"]["geo"] = geo
    add("title.text", geo["titleText"] == "후기", geo["titleText"])
    add("help.button_present", geo["btn"] is not None and geo["btnTag"] == "BUTTON" and geo["btnLabel"] == "후기 운영정책 보기", geo["btn"])
    add("help.circle_18px", geo["ic"] and abs(geo["ic"]["w"] - 18) <= 0.5 and abs(geo["ic"]["h"] - 18) <= 0.5, geo["ic"])
    add("help.touch_44px", geo["btn"] and geo["btn"]["w"] >= 44 and geo["btn"]["h"] >= 44, geo["btn"])
    gap = (geo["ic"]["x"] - geo["title"]["right"]) if geo["ic"] and geo["title"] else -99
    add("help.beside_title", 0 <= gap <= 14, {"gap_px": round(gap, 1), "title_right": geo["title"]["right"], "circle_left": geo["ic"]["x"]})
    add("help.aria", geo["hasHaspopup"] == "dialog" and geo["controls"] == "rvPolicy" and geo["icText"] == "?", geo)
    add("modal.initially_hidden", geo["hidden"] is True, geo["hidden"])

    # 제목 영역 캡처 (뷰포트 상단 260px 자르기 — clip 은 문서 좌표)
    doc_title_y = page.evaluate("() => document.getElementById('rvTitle').getBoundingClientRect().top + window.scrollY")
    ty = max(0, doc_title_y - 46)
    page.screenshot(path=str(SHOTS / "title_390.png"), clip={"x": 0, "y": ty, "width": 390, "height": 230}, full_page=True)
    add("shot.title_390", (SHOTS / "title_390.png").exists() and (SHOTS / "title_390.png").stat().st_size > 1000)

    # 탭 → 모달 열림
    page.locator("#rvPolicyBtn").click()
    page.wait_for_selector("#rvPolicy:not([hidden])", timeout=5000)
    page.wait_for_timeout(350)
    modal = page.evaluate("""() => {
      const q=(s)=>document.querySelector(s);
      const r=(e)=>{if(!e) return null; const b=e.getBoundingClientRect(); return {x:+b.x.toFixed(1),y:+b.y.toFixed(1),w:+b.width.toFixed(1),h:+b.height.toFixed(1),right:+b.right.toFixed(1),bottom:+b.bottom.toFixed(1)};};
      const pol=q('#rvPolicy'), panel=q('#rvPolicy .rv-panel'), close=q('#rvPolicyClose'), items=[...document.querySelectorAll('#rvPolicy .rvp-list li')];
      const pr=panel.getBoundingClientRect();
      const clipped=items.filter(li=>{const b=li.getBoundingClientRect(); return b.left<pr.left-0.5||b.right>pr.right+0.5||b.top<pr.top-0.5||b.bottom>pr.bottom+0.5;}).length;
      return {
        hidden: pol.hidden, role: pol.getAttribute('role'), ariaModal: pol.getAttribute('aria-modal'),
        title: (q('#rvPolicyTitle')||{}).textContent,
        panel: r(panel), close: r(close), closeText: close&&close.textContent.trim(),
        itemCount: items.length, itemsText: items.map(x=>x.textContent.trim()),
        clippedItems: clipped, panelScrollH: panel.scrollHeight, panelClientH: panel.clientHeight,
        panelScrollW: panel.scrollWidth, panelClientW: panel.clientWidth,
        bodyLock: document.body.classList.contains('rv-lock'),
        tabbarDisplay: q('#pjTabbar') ? getComputedStyle(q('#pjTabbar')).display : '(none)',
        vh: window.innerHeight, vw: window.innerWidth,
        activeId: document.activeElement && document.activeElement.id,
        docSW: document.documentElement.scrollWidth
      };
    }""")
    R["facts"]["modal"] = {k: modal[k] for k in ("title", "itemCount", "panel", "close", "clippedItems", "panelScrollH", "panelClientH", "panelScrollW", "panelClientW", "bodyLock", "tabbarDisplay", "activeId", "docSW")}
    joined = " ".join(modal["itemsText"])
    add("modal.opens", modal["hidden"] is False and modal["role"] == "dialog" and modal["ariaModal"] == "true", {"hidden": modal["hidden"], "role": modal["role"]})
    add("modal.title", modal["title"] == "후기 운영정책", modal["title"])
    add("modal.item_count", modal["itemCount"] == 10, modal["itemCount"])
    for kw in ("결제 후 제공되는 리포트 화면에만", "별점(1점~5점)", "작성 즉시 게시",
               "별점이 낮거나 불만을 적은 후기도 숨기지 않고 그대로 게시돼요",
               "도용", "도배", "허위정보", "개인정보·외부링크",
               "10시·14시·18시·22시", "크몽·포스타입", "24시간(1일) 이내",
               "별도의 만료 기한이 없고", "최신순",
               "평점은 공개된 후기의 고객 별점을 기준으로 산정돼요",
               "비공개 처리된 후기는 후기 목록에 표시되지 않아요", "1:1 문의"):
        add("modal.text:" + kw[:14], kw in joined, kw in joined)
    add("modal.old_avg_wording_gone", "후기를 작성하는 고객이 작성한 별점" not in joined)
    add("modal.old_hold_wording_gone", "검토 보류되거나 비공개" in joined)
    add("modal.close_button", modal["close"] is not None and modal["closeText"] == "닫기" and modal["close"]["h"] >= 44, modal["close"])
    add("modal.no_clip_items", modal["clippedItems"] == 0, {"clippedItems": modal["clippedItems"]})
    add("modal.no_scroll_needed", modal["panelScrollH"] <= modal["panelClientH"] + 1, {"scrollH": modal["panelScrollH"], "clientH": modal["panelClientH"]})
    add("modal.no_horizontal_overflow", modal["panelScrollW"] <= modal["panelClientW"] + 1 and modal["docSW"] <= modal["vw"], {"scrollW": modal["panelScrollW"], "clientW": modal["panelClientW"], "docSW": modal["docSW"]})
    add("modal.inside_viewport", modal["panel"]["y"] >= -0.5 and modal["panel"]["bottom"] <= modal["vh"] + 0.5 and modal["close"]["bottom"] <= modal["vh"] + 0.5, {"panel": modal["panel"], "vh": modal["vh"]})
    add("modal.body_lock", modal["bodyLock"] is True, modal["bodyLock"])
    add("modal.tabbar_hidden", modal["tabbarDisplay"] == "none", modal["tabbarDisplay"])
    add("modal.focus_on_close", modal["activeId"] in ("rvPolicyClose", "rvPolicyX"), modal["activeId"])

    page.screenshot(path=str(SHOTS / "modal_390.png"))
    import shutil
    shutil.copyfile(SHOTS / "modal_390.png", WD / "modal_390.png")
    add("shot.modal_390", (WD / "modal_390.png").exists() and (WD / "modal_390.png").stat().st_size > 5000,
        {"size": (WD / "modal_390.png").stat().st_size})

    # 닫기 버튼 → 닫힘 + 포커스 복귀
    page.locator("#rvPolicyClose").click()
    page.wait_for_timeout(250)
    closed = page.evaluate("""() => ({hidden: document.getElementById('rvPolicy').hidden,
      lock: document.body.classList.contains('rv-lock'), active: document.activeElement && document.activeElement.id})""")
    add("modal.closes_on_button", closed["hidden"] is True and closed["lock"] is False, closed)
    add("modal.focus_returns", closed["active"] == "rvPolicyBtn", closed["active"])

    # 다시 열고 Escape 로 닫기
    page.locator("#rvPolicyBtn").click()
    page.wait_for_selector("#rvPolicy:not([hidden])")
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)
    esc = page.evaluate("() => document.getElementById('rvPolicy').hidden")
    add("modal.closes_on_escape", esc is True, esc)

    # 다시 열고 바깥(dim) 탭으로 닫기
    page.locator("#rvPolicyBtn").click()
    page.wait_for_selector("#rvPolicy:not([hidden])")
    page.wait_for_timeout(150)
    page.locator("#rvPolicyDim").click(position={"x": 20, "y": 20})
    page.wait_for_timeout(200)
    dim_closed = page.evaluate("() => document.getElementById('rvPolicy').hidden")
    add("modal.closes_on_dim", dim_closed is True, dim_closed)

    # 후기 작성 시트 문구 + 모의 POST → 완료 문구 (published / pending / crisis / violence 4가지)
    HOLD_MSG = "후기를 잘 받았어요. 연락처나 주소(링크)처럼 확인이 필요한 말이 있어 살펴본 뒤 올려 드릴게요."
    HELP_MSG = ("적어 주신 글을 읽고 마음이 쓰였어요. 지금 많이 힘드시다면 풀이보다 먼저 이야기를 나눌 사람이 있으면 좋겠어요. "
                "자살예방 상담전화 109는 언제든 전화하실 수 있어요.")
    HARM_MSG = ("적어 주신 글을 읽고 걱정이 됐어요. 지금 위험하시면 112에 먼저 전화해 주세요. "
                "가정이나 연인 사이의 일은 여성긴급전화 1366, 아이 학교의 일은 117, 직장 안의 일은 1350에서 이야기를 들어 줘요.")

    def submit_review(code, body):
        page.locator("#rvWriteBtnBottom").click()
        page.wait_for_selector("#rvSheet:not([hidden])")
        page.fill("#rvCode", code)
        page.fill("#rvNick", "인형준")
        page.locator("#rvStars .rv-star").nth(4).click()
        page.fill("#rvText", body)
        page.check("#rvConsent")
        page.locator("#rvSubmit").click()
        page.wait_for_selector("#rvDone:not([hidden])", timeout=5000)
        return page.evaluate("() => document.getElementById('rvDoneT').textContent.trim()")

    page.locator("#rvWriteBtnBottom").click()
    page.wait_for_selector("#rvSheet:not([hidden])")
    ss = page.locator("#rvForm .rv-ss").inner_text()
    add("sheet.copy_instant", "바로 게시돼요" in ss and "확인 후" not in ss, ss.strip())
    page.fill("#rvCode", "ABCD2345")
    page.fill("#rvNick", "인형준")
    page.locator("#rvStars .rv-star").nth(4).click()
    page.fill("#rvText", "이번 패치 격리 시험용 정상 후기입니다. 바로 게시되는지 봐요.")
    page.check("#rvConsent")
    page.locator("#rvSubmit").click()
    page.wait_for_selector("#rvDone:not([hidden])", timeout=5000)
    done = page.evaluate("""() => ({t: document.getElementById('rvDoneT').textContent.trim(),
      hidden: document.getElementById('rvDone').hidden})""")
    add("sheet.post_done_message", done["t"] == "후기가 게시됐어요." and len(post_seen) == 1, {"done": done, "post_body": post_seen[-1] if post_seen else None})
    page.locator("#rvDoneClose").click()
    page.wait_for_timeout(200)

    # ② 보류(pending) → 「게시됐어요」가 아니라 보류 안내 문구
    post_reply = {"status": "pending", "message": HOLD_MSG}
    t_hold = submit_review("ABCD2346", "연락 주세요 010-2222-3333 으로 같이 얘기해요")
    add("sheet.pending_done_message", t_hold == HOLD_MSG and "게시됐" not in t_hold, t_hold)
    page.screenshot(path=str(SHOTS / "hold_390.png"))
    page.locator("#rvDoneClose").click()
    page.wait_for_timeout(200)

    # ③ 위기 → 도움 전화 안내(주문 취소 문장 없음)
    post_reply = {"status": "pending", "message": HELP_MSG}
    t_help = submit_review("ABCD2347", "요즘 너무 힘들어서 죽고 싶어요 정말로")
    add("sheet.crisis_done_message", t_help == HELP_MSG and "109" in t_help and "취소" not in t_help and "게시됐" not in t_help, t_help)
    page.locator("#rvDoneClose").click()
    page.wait_for_timeout(200)

    # ③ 폭력 → 긴급전화 안내(주문 취소 문장 없음)
    post_reply = {"status": "pending", "message": HARM_MSG}
    t_harm = submit_review("ABCD2348", "남편에게 매일 맞고 왔어요 정말로")
    add("sheet.violence_done_message", t_harm == HARM_MSG and "1366" in t_harm and "취소" not in t_harm and "게시됐" not in t_harm, t_harm)
    page.locator("#rvDoneClose").click()
    page.wait_for_timeout(200)

    # 서버가 message 를 비워 보내도 pending 이면 「게시됐어요」 폴백이 아니어야 한다(JS 폴백 확인)
    post_reply = {"status": "pending"}
    t_fb = submit_review("ABCD2349", "메시지 없는 보류 응답 폴백을 확인해요")
    add("sheet.pending_fallback_not_published", t_fb == HOLD_MSG and "게시됐" not in t_fb, t_fb)
    page.locator("#rvDoneClose").click()
    page.wait_for_timeout(200)
    add("sheet.post_count", len(post_seen) == 5, len(post_seen))

    # 콘솔 오류 — 리뷰 관련 오류 0 (로컬에 없는 다른 이미지·API 404 는 제외하고 기록)
    review_bad = [b for b in bad_res if "reviews_section" in b["url"]]
    R["facts"]["bad_responses"] = bad_res[:20]
    R["facts"]["pageerrors_all"] = errs["pageerror"][:10]
    R["facts"]["console_errors_count"] = len(errs["console"])
    non_asset_console = [e for e in errs["console"] if "Failed to load resource" not in e]
    add("assets.review_assets_no_404", len(review_bad) == 0, review_bad)
    add("js.review_related_errors_0", len(non_asset_console) == 0 and len(errs["pageerror"]) == 0, non_asset_console[:5])
    add("js.pageerrors_0", len(errs["pageerror"]) == 0, errs["pageerror"][:5])

    ctx.close()
    browser.close()

R["ok"] = ok_all
(WD / "logs" / "test_modal_390.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nALL_PASS" if ok_all else "\nSOME_FAILED")
srv.shutdown()
sys.exit(0 if ok_all else 1)
