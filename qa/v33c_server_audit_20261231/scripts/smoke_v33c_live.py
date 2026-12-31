#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v33c 실라이브 브라우저 스모크 (390×844 · 1536×743 · 비로그인 · 쓰기/POST 0).

- https://paljagyeol.com/?_cb=v33csmoke<ts> 실제 라이브 로드
- /ev?* 는 로컬 204 로 가로채 서버 프로브 0 (기록 이벤트 없음)
- API 는 실제 라이브 GET 호출 (POST 0 확인)
- 상단 띠(#cpbar) 노출·문구·받기·×·겹침 0·가로넘침 0 · 옛 무료 창/노란 버튼 0
  · pageerror 0 · 콘솔 JS 오류 0 · 390×844 스크린샷 live_v33c_390.png
"""
import hashlib
import importlib.util
import json
import os
import pathlib
import time
import urllib.parse

os.environ.setdefault("LD_LIBRARY_PATH",
                      "/workspace/.localroot/usr/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
from playwright.sync_api import sync_playwright  # noqa: E402

WD = pathlib.Path(__file__).resolve().parent.parent
EV = WD / "evidence"
SHOTS = WD / "shots"
SHOTS.mkdir(parents=True, exist_ok=True)

EXPECT_INDEX_MD5 = "1000ce64a7e0ff7188c7904dea196cb3"
EXPECT_INDEX_SIZE = 1198702
UA_MOBILE = ("Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/131.0.0.x Mobile Safari/537.36")

# stage1 모듈의 DB 스냅샷 함수 재사용 (읽기 전용)
spec = importlib.util.spec_from_file_location("stage1", str(pathlib.Path(__file__).resolve().parent / "deploy_v33c_stage1.py"))
stage1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage1)

EVAL_JS = r"""() => {
  const $ = (i) => document.getElementById(i);
  const cs = (el) => getComputedStyle(el);
  const visible = (el) => {
    if (!el) return false;
    const c = cs(el); const r = el.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && parseFloat(c.opacity || '1') > 0 && r.width > 0 && r.height > 0 && !el.hidden;
  };
  const R = (el) => { const r = el.getBoundingClientRect(); return {left: Math.round(r.left), top: Math.round(r.top), right: Math.round(r.right), bottom: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height)}; };
  const inter = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
  const cp = $('cpbar');
  const out = {has_cpbar: !!cp};
  if (cp) {
    out.hidden_attr = cp.hidden;
    out.display = cs(cp).display;
    out.visible = visible(cp);
    out.rect = R(cp);
    out.text = cp.innerText.replace(/\s+/g, ' ').trim();
    const p = cp.querySelector('p'), go = cp.querySelector('.cpgo'), x = cp.querySelector('.cpx');
    out.p_text = p ? p.innerText.replace(/\s+/g, ' ').trim() : null;
    out.go_text = go ? go.innerText.trim() : null;
    out.x_text = x ? x.innerText.trim() : null;
    out.go_rect = go ? R(go) : null;
    out.x_rect = x ? R(x) : null;
    const kids = [p, go, x].filter(Boolean).map(R);
    let childOverlap = 0;
    for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) if (inter(kids[i], kids[j]) > 0) childOverlap++;
    out.child_overlap = childOverlap;
    const cr = R(cp);
    out.children_inside_cpbar = kids.every(k => k.left >= cr.left - 1 && k.right <= cr.right + 1 && k.top >= cr.top - 1 && k.bottom <= cr.bottom + 1);
    out.children_in_viewport = kids.every(k => k.left >= 0 && k.right <= window.innerWidth);
    const overlaps = [];
    document.querySelectorAll('body *').forEach(el => {
      if (el === cp || cp.contains(el)) return;
      const c = cs(el);
      if (c.position === 'fixed' || c.position === 'sticky') {
        if (!visible(el)) return;
        const r = R(el);
        if (inter(r, cr) > 0) overlaps.push((el.id ? '#' + el.id : el.tagName) + '.' + String(el.className || '').slice(0, 30));
      }
    });
    out.fixed_sticky_overlaps = overlaps.slice(0, 12);
    const app = $('app');
    out.app_top = app ? Math.round(app.getBoundingClientRect().top) : null;
    out.app_starts_below_cpbar = app ? Math.round(app.getBoundingClientRect().top) >= Math.round(cr.bottom) - 1 : null;
  }
  out.kfree = !!$('kfree');
  out.kfpop = !!$('pjKfPop');
  out.kfbar = !!$('kfbar');
  out.kfov = !!$('kfOv');
  out.kfov_hidden = $('kfOv') ? ($('kfOv').hidden === true && cs($('kfOv')).display === 'none') : true;
  out.kfov_visible = $('kfOv') ? visible($('kfOv')) : false;
  out.kfup = !!$('kfUp');
  out.body_txt_990free = document.body.innerText.includes('990원 맛보기 무료');
  out.body_txt_free_pop = !!($('pjKfPop') && visible($('pjKfPop')));
  out.kfree_visible = $('kfree') ? visible($('kfree')) : false;
  out.kfbar_visible = $('kfbar') ? visible($('kfbar')) : false;
  out.scrollWidth = document.documentElement.scrollWidth;
  out.innerWidth = window.innerWidth;
  out.scrollHeight = document.documentElement.scrollHeight;
  out.title = document.title;
  out.gate = $('gate') ? {hidden: $('gate').hidden, display: cs($('gate')).display, opacity: cs($('gate')).opacity} : null;
  out.body_text_head = document.body.innerText.slice(0, 160).replace(/\n/g, ' | ');
  out.coupon_until = (window.C && window.C.state) ? String(window.C.state) : null;
  out.pjev_typeof = typeof window.PJEV;
  out.heroGo = $('heroGo2') ? $('heroGo2').innerText.trim() : ($('heroGo') ? $('heroGo').innerText.trim() : null);
  return out;
}"""


def run_viewport(browser, w, h, tag):
    page_errors, console_errors, requests, responses, ev_urls = [], [], [], [], []
    url = "https://paljagyeol.com/?_cb=v33csmoke%d" % int(time.time())
    ctx = browser.new_context(
        viewport={"width": w, "height": h},
        device_scale_factor=2 if w < 800 else 1,
        is_mobile=w < 800, has_touch=w < 800,
        user_agent=UA_MOBILE if w < 800 else None,
        locale="ko-KR", timezone_id="Asia/Seoul",
    )
    page = ctx.new_page()

    def route_ev(route):
        ev_urls.append(route.request.url)
        route.fulfill(status=204, headers={"Cache-Control": "no-store"}, body="")

    page.route("https://paljagyeol.com/ev?*", route_ev)
    page.on("pageerror", lambda e: page_errors.append(str(e)[:300]))
    page.on("console", lambda m: console_errors.append(m.text[:300]) if m.type == "error" else None)
    page.on("request", lambda r: requests.append({"method": r.method, "url": r.url[:200]}))
    page.on("response", lambda r: responses.append({"method": r.request.method, "status": r.status, "url": r.url[:200]}))

    resp = page.goto(url, wait_until="load", timeout=60000)
    goto_status = resp.status if resp else None
    cp_seen = False
    try:
        page.wait_for_selector("#cpbar", timeout=8000)
        cp_seen = True
    except Exception:
        pass
    page.wait_for_timeout(2600)  # 게이트 애니메이션·쿠폰 fetch 대기

    info = page.evaluate(EVAL_JS)
    info["goto_status"] = goto_status
    info["cp_seen_selector"] = cp_seen
    info["page_errors"] = page_errors
    info["console_errors"] = console_errors
    info["ev_stubbed"] = len(ev_urls)
    info["api_calls"] = [r for r in responses if "/api/" in r["url"]]
    info["requests_methods"] = sorted(set(r["method"] for r in requests))
    info["post_requests"] = [r for r in requests if r["method"] != "GET"]

    shot = SHOTS / ("live_v33c_%s.png" % tag)
    page.screenshot(path=str(shot))
    if w == 390:
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(600)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "live_v33c_390_full.png"), full_page=True)

    ctx.close()

    coupon_resp = [c for c in info["api_calls"] if c["url"].split("?")[0].endswith("/api/kakao/coupon")]
    coupons = info.get("text") or ""
    checks = {
        "goto_200": goto_status == 200,
        "cpbar_visible": bool(info.get("has_cpbar") and info.get("visible") and not info.get("hidden_attr")),
        "cpbar_text_phase1": ("카카오톡 5초 가입" in coupons and "로그인하면" in coupons),
        "cpbar_text_phase2": ("모든 주제" in coupons and "20% 쿠폰 지급!!" in coupons),
        "cpbar_go_받기": info.get("go_text") == "받기",
        "cpbar_x_×": (info.get("x_text") or "") == "×",
        "child_overlap_0": info.get("child_overlap") == 0,
        "children_inside_cpbar": bool(info.get("children_inside_cpbar")),
        "children_in_viewport": bool(info.get("children_in_viewport")),
        "fixed_sticky_overlap_0": (info.get("fixed_sticky_overlaps") or []) == [],
        "app_starts_below_cpbar": bool(info.get("app_starts_below_cpbar")),
        "no_horizontal_overflow": info.get("scrollWidth", 9999) <= info.get("innerWidth", 0),
        "old_free_kfree_0": info.get("kfree") is False and info.get("kfree_visible") is False,
        "old_free_pjkfpop_0": info.get("kfpop") is False and info.get("body_txt_free_pop") is False,
        "old_free_kfbar_0": info.get("kfbar") is False and info.get("kfbar_visible") is False,
        "old_free_kfov_hidden": bool(info.get("kfov_hidden")) and info.get("kfov_visible") is False,
        "old_free_text_0": info.get("body_txt_990free") is False,
        "pageerror_0": len(page_errors) == 0,
        "console_error_0": len(console_errors) == 0,
        "no_post_requests": len(info["post_requests"]) == 0,
        "coupon_api_called_200": len(coupon_resp) >= 1 and all(c["status"] == 200 for c in coupon_resp),
    }
    info["checks"] = checks
    info["all_pass"] = all(checks.values())
    info["screenshot"] = str(shot)
    info["checked_at"] = time.strftime("%Y-%m-%d %H:%M:%S KST")
    return info


def main():
    out = {"started_at": time.strftime("%Y-%m-%d %H:%M:%S KST")}
    # DB before (읽기 전용)
    c = stage1.connect()
    db_before = stage1.db_snapshot(c)
    c.close()

    with sync_playwright() as p:
        exe = None
        for pat in sorted(pathlib.Path("/workspace/.cache/ms-playwright").glob(
                "chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")):
            exe = str(pat)
        browser = p.chromium.launch(executable_path=exe, headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        r390 = run_viewport(browser, 390, 844, "390")
        r1536 = run_viewport(browser, 1536, 743, "1536")
        browser.close()

    c = stage1.connect()
    db_after = stage1.db_snapshot(c)
    c.close()
    db_diff = {k: (db_before.get(k), db_after.get(k)) for k in set(db_before) | set(db_after) if db_before.get(k) != db_after.get(k)}

    out["390x844"] = r390
    out["1536x743"] = r1536
    out["db_before"] = db_before
    out["db_after"] = db_after
    out["db_diff"] = db_diff
    out["db_write_zero"] = len(db_diff) == 0
    out["all_pass"] = r390["all_pass"] and r1536["all_pass"] and out["db_write_zero"]
    out["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S KST")
    (EV / "smoke_live_v33c.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    for tag in ("390x844", "1536x743"):
        r = out[tag]
        print("==", tag, "all_pass", r["all_pass"], "| failed:", [k for k, v in r["checks"].items() if not v])
        print("   text:", r.get("text"))
        print("   go:", r.get("go_text"), "x:", r.get("x_text"), "rect:", r.get("rect"), "scrollW:", r.get("scrollWidth"), "/", r.get("innerWidth"))
        print("   app_top:", r.get("app_top"), "app_starts_below:", r.get("app_starts_below_cpbar"), "overlaps:", r.get("fixed_sticky_overlaps"))
        print("   api:", [(a["method"], a["status"], a["url"].split("/api/")[-1]) for a in r["api_calls"]][:8])
        print("   pageerrors:", r["page_errors"][:2], "console:", r["console_errors"][:2], "shot:", r["screenshot"])
    print("DB DIFF:", json.dumps(db_diff, ensure_ascii=False))
    if not out["all_pass"]:
        raise SystemExit(1)
    print("LIVE V33C SMOKE OK")


if __name__ == "__main__":
    main()
