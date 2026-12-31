# -*- coding: utf-8 -*-
"""신년 결 city 경도보정 — 격리 검증 (라이브·DB·index.html 무변경).

1) 단위: _newyear_city 폴백(미전달·None·빈값·모르는 도시→서울 / 별칭·영문→73개 라벨)
2) 경계 시각 P(년·월·일·시 4주) 검증 — test/index.instrumented.html(테스트 전용 계측 사본):
   - 패치된 NEWYEAR_EXTRACT_JS 가 #city 를 골라 계산한 차트(__testLastCh.P)
   - 같은 페이지의 MJ_chart 를 도시 tz·lon 으로 직접 호출한 오라클 P
   - 파이썬 독립 오라클(zoneinfo UTC→LMT +60분 자정 경계·시주 경계)로 일주·시주
   - 무료 미리보기(nyPaid=false, #city 선택 후 nyGo) 차트 P 와 유료 계산 P 가 동일
3) 패치된 pdfgen._screen_newyear(원문 index.live.html) 경계 매트릭스:
   서울 vs 도시 — 일주·시주가 바뀌는 판은 결과 html 이 달라지고, 같은 판은 완전히 같다.
   + 하위호환(미전달/빈값/None/모르는 도시=서울) · unknownTime · 음력
"""
import hashlib
import json
import math
import os
import pathlib
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIVE_INDEX = ROOT / "original" / "index.live.html"
INSTRUMENTED = ROOT / "test" / "index.instrumented.html"
os.environ["SITE_INDEX_PATH"] = str(LIVE_INDEX)
sys.path.insert(0, str(ROOT / "test" / "sandbox_patched"))

from checkout import pdfgen  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

STEM = "甲乙丙丁戊己庚辛壬癸"
BRANCH = "子丑寅卯辰巳午未申酉戌亥"
CHECK_WANT = {"two": 2, "why": 6, "steps": 0, "rows": 12, "flow": 24, "bad": False}

# --- 도시 표: 라이브 index.html 의 b=[["서울","Seoul","Asia/Seoul",126.98],...] 73곳 ---
_html = LIVE_INDEX.read_text(encoding="utf-8")
_i = _html.find('b=[["서울","Seoul"')
_j = _html.find("]]", _i) + 2
_quads = re.findall(r'\["([^"]+)","([^"]+)","([^"]+)",(-?[\d.]+)\]', _html[_i + 2:_j])
CITY = {q[0]: {"en": q[1], "tz": q[2], "lon": float(q[3])} for q in _quads}
assert len(CITY) == 73, len(CITY)


def py_pillars(y, m, d, hh, mm, city):
    """독립 오라클: 도시 tz 로 UTC 변환 → 경도 보정 LMT(utc + lon*4분) →
       일주 di=(floor((loc+1h)/day)+2440588+49)%60 · 시지 hb=floor((hh+1)/2)%12 · 시간 ((di%5)*2+hb)%10.
       (index.html MJ_chart 와 같은 규칙을 파이썬으로 따로 계산)"""
    c = CITY[city]
    utc = datetime(y, m, d, hh, mm, tzinfo=ZoneInfo(c["tz"])).astimezone(ZoneInfo("UTC"))
    loc = utc.timestamp() * 1000 + c["lon"] * 240000
    di = (math.floor((loc + 3600000) / 86400000) + 2440588 + 49) % 60
    hh_l = (math.floor((loc % 86400000) / 3600000)) % 24
    hb = math.floor((hh_l + 1) / 2) % 12
    hs = ((di % 5) * 2 + hb) % 10
    return [di % 10, di % 12], [hs, hb]  # 일주 [천간,지지], 시주 [천간,지지]


def gz(p):
    return "%s%s" % (STEM[p[0]], BRANCH[p[1]])


def fmt_p(p):
    return "%s/%s" % (gz(p[2]), gz(p[3])) if p and len(p) == 4 else str(p)


# 경계 매트릭스 — 1995-05-15, 도시마다 '자정(일주) 경계'·'시주 경계'·'변화 없음(대조군)'
MATRIX = [
    {"id": "busan_day",  "city": "부산", "y": 1995, "m": 5, "d": 15, "time": "23:28", "kind": "day"},
    {"id": "busan_hour", "city": "부산", "y": 1995, "m": 5, "d": 15, "time": "01:28", "kind": "hour"},
    {"id": "busan_same", "city": "부산", "y": 1995, "m": 5, "d": 15, "time": "14:30", "kind": "same"},
    {"id": "jeju_day",   "city": "제주", "y": 1995, "m": 5, "d": 15, "time": "23:33", "kind": "day"},
    {"id": "jeju_hour",  "city": "제주", "y": 1995, "m": 5, "d": 15, "time": "01:33", "kind": "hour"},
    {"id": "jeju_same",  "city": "제주", "y": 1995, "m": 5, "d": 15, "time": "14:30", "kind": "same"},
    {"id": "tokyo_day",  "city": "도쿄", "y": 1995, "m": 5, "d": 15, "time": "23:10", "kind": "day"},
    {"id": "tokyo_hour", "city": "도쿄", "y": 1995, "m": 5, "d": 15, "time": "00:55", "kind": "hour"},
    {"id": "tokyo_same", "city": "도쿄", "y": 1995, "m": 5, "d": 15, "time": "14:30", "kind": "same"},
    {"id": "ny_day",     "city": "뉴욕", "y": 1995, "m": 5, "d": 15, "time": "23:45", "kind": "day"},
    {"id": "ny_hour",    "city": "뉴욕", "y": 1995, "m": 5, "d": 15, "time": "01:40", "kind": "hour"},
    {"id": "ny_same",    "city": "뉴욕", "y": 1995, "m": 5, "d": 15, "time": "14:30", "kind": "same"},
]
LUNAR_BIRTH = {"calendar": "lunar", "y": 1995, "m": 4, "d": 16, "time": "23:28", "unknownTime": False,
               "leap": False, "city": "부산", "gender": "female"}


def birth_of(case, **over):
    b = {"calendar": "solar", "y": case["y"], "m": case["m"], "d": case["d"], "time": case["time"],
         "unknownTime": False, "leap": False, "city": case["city"], "gender": "female"}
    b.update(over)
    return b


def order_of(birth, pid="ny-city-test"):
    return {"product_id": "newyear_990", "birth_json": json.dumps(birth, ensure_ascii=False),
            "customer_name": "테스트", "payment_id": pid, "topic": "newyear"}


def md5(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def unit_tests():
    res = {}
    ok = True
    cases = [
        ("부산", "부산"), ("부산광역시", "부산"), ("Busan", "부산"), ("  부산  ", "부산"),
        ("제주", "제주"), ("제주도", "제주"), ("서귀포", "제주"),
        ("도쿄", "도쿄"), ("Tokyo", "도쿄"), ("osaka", "도쿄"),
        ("뉴욕", "뉴욕"), ("New York", "뉴욕"), ("newyork", "뉴욕"),
        ("서울", "서울"), ("서울특별시", "서울"),
        ("", "서울"), ("   ", "서울"), (None, "서울"), ("아틀란티스", "서울"), ("없는도시", "서울"),
        (12345, "서울"), ("x" * 100, "서울"),
    ]
    for raw, want in cases:
        got = pdfgen._newyear_city({"city": raw})
        res[repr(raw)[:40]] = {"got": got, "want": want, "pass": got == want}
        ok = ok and got == want
    for raw in [None, [], "부산", 123]:
        got = pdfgen._newyear_city(raw)
        res["birth=%r" % (raw,)] = {"got": got, "want": "서울", "pass": got == "서울"}
        ok = ok and got == "서울"
    for raw, want in [("부산", "부산"), (None, "서울"), ("아틀란티스", "서울"), ("부산광역시", "부산")]:
        a = pdfgen._newyear_birth_arg({"y": 1995, "m": 5, "d": 15, "time": "23:28", "city": raw, "calendar": "solar"})
        exp = {"y": 1995, "m": 5, "d": 15, "time": "오후 11:28", "unknownTime": False, "lunar": False, "leap": False, "city": want}
        res["arg:%r" % (raw,)] = {"got": a, "want": exp, "pass": a == exp}
        ok = ok and a == exp
    a = pdfgen._newyear_birth_arg({"y": 1995, "m": 5, "d": 15, "time": None, "unknownTime": True, "calendar": "solar"})
    res["arg:no_city_key"] = {"got": a, "pass": a.get("city") == "서울" and a["time"] is None and a["unknownTime"] is True}
    ok = ok and res["arg:no_city_key"]["pass"]
    return ok, res


def _open_ny(page):
    page.goto(INSTRUMENTED.as_uri(), wait_until="domcontentloaded")
    page.click('button.gqnew[data-ovl="newyear"]')
    page.wait_for_selector("#nyY", timeout=10000)


def run_instrumented(cases):
    out = []
    with sync_playwright() as pw:
        browser = pdfgen._launch(pw)
        ctx = browser.new_context(viewport={"width": 1200, "height": 1600})
        for c in cases:
            rec = {"id": c["id"], "city": c["city"], "time": c["time"]}
            birth = c["birth"]
            arg = pdfgen._newyear_birth_arg(birth)
            unknown = bool(birth.get("unknownTime") or not birth.get("time"))
            lunar = birth.get("calendar") == "lunar"
            hh, mm = (0, 0) if not c.get("time") else map(int, c["time"].split(":"))
            # ① 유료 추출 경로(패치된 NEWYEAR_EXTRACT_JS)
            page = ctx.new_page()
            pdfgen._block_external(page)
            _open_ny(page)
            data = page.evaluate(pdfgen.NEWYEAR_EXTRACT_JS, arg)
            rec["pipeline_P"] = page.evaluate("()=>window.__testLastCh?window.__testLastCh.P:null")
            rec["pipeline_ch"] = page.evaluate("()=>{var c=window.__testLastCh;return c?{D:c.D,DB:c.DB,help:c.help,gi:c.gi}:null}")
            rec["selected_label"] = page.evaluate("()=>{var s=document.getElementById('city');return s.options[s.selectedIndex].textContent.trim()}")
            rec["check"] = data.get("check") if isinstance(data, dict) else None
            rec["html_len"] = len(data["html"]) if data and data.get("html") else 0
            # ② 직접 오라클 (MJ_chart 에 도시 tz·lon) — 양력만
            if not lunar:
                ci = CITY[arg["city"]]
                se = CITY["서울"]
                q = {"y": birth["y"], "m": birth["m"], "d": birth["d"], "h": (12 if unknown else hh),
                     "mi": (0 if unknown else mm), "u": unknown}
                oc = page.evaluate(
                    "(a)=>{var c=window.__testMJ_chart({y:a.y,m:a.m,d:a.d,h:a.h,mi:a.mi,unknown:a.u,tz:a.tz,lon:a.lon,male:false});return {P:c.P,D:c.D,DB:c.DB,help:c.help,gi:c.gi}}",
                    dict(q, tz=ci["tz"], lon=ci["lon"]))
                os_ = page.evaluate(
                    "(a)=>{var c=window.__testMJ_chart({y:a.y,m:a.m,d:a.d,h:a.h,mi:a.mi,unknown:a.u,tz:a.tz,lon:a.lon,male:false});return {P:c.P,D:c.D,DB:c.DB,help:c.help,gi:c.gi}}",
                    dict(q, tz=se["tz"], lon=se["lon"]))
                rec["oracle_city_P"] = oc["P"]; rec["oracle_city_ch"] = {k: oc[k] for k in ("D", "DB", "help", "gi")}
                rec["oracle_seoul_P"] = os_["P"]; rec["oracle_seoul_ch"] = {k: os_[k] for k in ("D", "DB", "help", "gi")}
            page.close()
            # ①-b 음력·경계 도시 vs 서울 — 같은 달력 조건에서 city 만 서울로 바꾼 P
            if lunar:
                arg_s = dict(arg, city="서울")
                pgs = ctx.new_page()
                pdfgen._block_external(pgs)
                _open_ny(pgs)
                pgs.evaluate(pdfgen.NEWYEAR_EXTRACT_JS, arg_s)
                rec["pipeline_P_seoul"] = pgs.evaluate("()=>window.__testLastCh?window.__testLastCh.P:null")
                pgs.close()
            # ③ 무료 미리보기(잠금 전) — 사용자가 #city 를 고르고 nyGo 를 누른 것과 같은 계산
            page2 = ctx.new_page()
            pdfgen._block_external(page2)
            _open_ny(page2)
            page2.evaluate("""(lab)=>{const s=document.getElementById('city');for(const o of s.options){if(o.textContent.trim()===lab){s.value=o.value;break;}}}""", arg["city"])
            if lunar:
                page2.click('#nyCal button[data-v="lun"]')
            page2.fill("#nyY", str(birth["y"]))
            page2.fill("#nyM", str(birth["m"]))
            page2.fill("#nyD", str(birth["d"]))
            if unknown:
                page2.evaluate("()=>{document.getElementById('nyU').checked=true;}")
            elif arg.get("time"):
                page2.fill("#nyTi", arg["time"])
            page2.click("#nyGo")
            page2.wait_for_selector("#nyRes", timeout=15000)
            rec["free_P"] = page2.evaluate("()=>window.__testLastCh?window.__testLastCh.P:null")
            rec["free_is_preview"] = page2.evaluate("()=>!!document.querySelector('#nyRes .ny-two.pre')")
            page2.close()
            out.append(rec)
        browser.close()
    return out


def run_patched_screen(cases):
    """원문 index.live.html 에 패치된 _screen_newyear 를 그대로 실행(유료 화면 데이터)."""
    out = []
    for c in cases:
        r = pdfgen._screen_newyear(order_of(c["birth"], pid="ny-" + c["id"]))
        d = r["data"]
        out.append({
            "id": c["id"], "city": c["city"], "time": c["time"],
            "html_md5": md5(d["html"]), "html_len": len(d["html"]), "css_md5": md5(d["css"]),
            "check": d.get("check"), "sub": d.get("sub"), "forline": d.get("forline"),
            "rows_md5": md5(json.dumps(d.get("rows"), ensure_ascii=False, sort_keys=True)),
            "two_md5": md5(json.dumps(d.get("two"), ensure_ascii=False, sort_keys=True)),
            "fields_md5": md5(json.dumps({k: v for k, v in d.items() if k not in ("html", "css")}, ensure_ascii=False, sort_keys=True)),
            "pass": d.get("check") == CHECK_WANT,
        })
    return out


def main():
    report = {"ok": True, "sections": {}}
    # 1) 단위
    ok_u, res_u = unit_tests()
    report["sections"]["unit"] = {"pass": ok_u, "n": len(res_u), "cases": res_u}
    print("[1] unit fallback:", "PASS" if ok_u else "FAIL", len(res_u), "cases")
    report["ok"] = report["ok"] and ok_u

    # 2) 계측 사본 경계 매트릭스 + 폴백/unknown/음력
    cases = [dict(c, birth=birth_of(c)) for c in MATRIX]
    cases += [
        {"id": "fallback_missing", "city": "서울", "time": "23:28", "birth": birth_of(MATRIX[0], city=None), "expect_seoul": True, "kind": "fallback"},
        {"id": "fallback_empty", "city": "서울", "time": "23:28", "birth": birth_of(MATRIX[0], city=""), "expect_seoul": True, "kind": "fallback"},
        {"id": "fallback_unknown", "city": "서울", "time": "23:28", "birth": birth_of(MATRIX[0], city="아틀란티스"), "expect_seoul": True, "kind": "fallback"},
        {"id": "unknown_time_busan", "city": "부산", "time": None, "birth": birth_of(MATRIX[0], time=None, unknownTime=True), "kind": "unknown"},
        {"id": "lunar_busan_day", "city": "부산", "time": "23:28", "birth": dict(LUNAR_BIRTH), "kind": "lunar"},
    ]
    instr = run_instrumented(cases)
    by_id = {c["id"]: c for c in cases}
    sec2 = []
    for rec in instr:
        c = by_id[rec["id"]]
        birth = c["birth"]
        p = rec["pipeline_P"]
        kind = c.get("kind")
        checks = {}
        checks["check_guard"] = rec["check"] == CHECK_WANT
        checks["selected_label"] = rec["selected_label"] == pdfgen._newyear_city(birth)
        checks["free_P_eq_pipeline_P"] = rec["free_P"] == p
        checks["free_is_preview"] = rec["free_is_preview"] is True
        if kind == "lunar":
            checks["lunar_city_differs_from_seoul"] = p != rec["pipeline_P_seoul"]
            checks["lunar_4_pillars"] = (p is not None and len(p) == 4)
            rec["note"] = "음력 1995-04-16 23:28 부산 — 부산 경도 선택 시 서울과 다른 4주"
        elif kind == "unknown":
            checks["unknown_P_eq_seoul"] = p == rec["oracle_seoul_P"]
            checks["no_hour_pillar"] = (p is not None and len(p) == 3)
        else:
            checks["pipeline_P_eq_oracle_city"] = p == rec["oracle_city_P"]
            y, mo, d = birth["y"], birth["m"], birth["d"]
            hh, mm = map(int, c["time"].split(":"))
            pday, phour = py_pillars(y, mo, d, hh, mm, c["city"])
            checks["py_day_pillar"] = p[2] == pday
            checks["py_hour_pillar"] = p[3] == phour
            sday, shour = py_pillars(y, mo, d, hh, mm, "서울")
            changed = (pday != sday) or (phour != shour)
            rec["py"] = {"day": gz(pday), "hour": gz(phour), "seoul_day": gz(sday), "seoul_hour": gz(shour)}
            if kind in ("same", "fallback"):
                checks["same_as_seoul"] = (p == rec["oracle_seoul_P"]) and not changed
            else:
                checks["differs_from_seoul"] = (p != rec["oracle_seoul_P"]) and changed
                if kind == "day":
                    checks["day_pillar_changed"] = p[2] != rec["oracle_seoul_P"][2]
                if kind == "hour":
                    checks["hour_pillar_changed"] = p[3] != rec["oracle_seoul_P"][3]
                    checks["day_pillar_same"] = p[2] == rec["oracle_seoul_P"][2]
        rec["checks"] = checks
        rec["pass"] = all(checks.values())
        report["ok"] = report["ok"] and rec["pass"]
        sec2.append(rec)
        print("[2] %-18s #city=%-3s P=%s  %s" % (rec["id"], rec["selected_label"], fmt_p(p),
                                                 "PASS" if rec["pass"] else "FAIL " + str([k for k, v in checks.items() if not v])))
    report["sections"]["instrumented"] = sec2

    # 3) 패치된 _screen_newyear — 원문 index.live.html (경계 매트릭스 + 폴백·unknown·음력)
    scr_cases = [dict(c, birth=birth_of(c)) for c in MATRIX]
    scr_cases += [
        {"id": "fallback_missing", "city": "서울", "time": "23:28", "birth": birth_of(MATRIX[0], city=None)},
        {"id": "fallback_empty", "city": "서울", "time": "23:28", "birth": birth_of(MATRIX[0], city="")},
        {"id": "fallback_unknown", "city": "서울", "time": "23:28", "birth": birth_of(MATRIX[0], city="아틀란티스")},
        {"id": "unknown_time_busan", "city": "부산", "time": None, "birth": birth_of(MATRIX[0], time=None, unknownTime=True)},
        {"id": "lunar_busan_day", "city": "부산", "time": "23:28", "birth": dict(LUNAR_BIRTH)},
    ]
    scr = run_patched_screen(scr_cases)
    sby = {r["id"]: r for r in scr}
    print("[3] _screen_newyear check guard:", sum(1 for r in scr if r["pass"]), "/", len(scr), "PASS")
    report["ok"] = report["ok"] and all(r["pass"] for r in scr)
    report["sections"]["screen"] = scr

    # 4) 화면 비교 — 도시 vs 같은 시각 서울
    times = sorted({c["time"] for c in MATRIX})
    seoul_cases = []
    for t in times:
        bb = {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": t, "unknownTime": False,
              "leap": False, "city": "서울", "gender": "female"}
        seoul_cases.append({"id": "seoul_" + t.replace(":", ""), "city": "서울", "time": t, "birth": bb})
    seoul_scr = {r["time"]: r for r in run_patched_screen(seoul_cases)}
    cmp_sec = []
    for c in MATRIX:
        rec = sby[c["id"]]
        s = seoul_scr[c["time"]]
        hh, mm = map(int, c["time"].split(":"))
        pday, phour = py_pillars(c["y"], c["m"], c["d"], hh, mm, c["city"])
        ir = next(x for x in sec2 if x["id"] == c["id"])
        # 신년 결 화면은 일간·일지(D·DB)와 도움/지나침 기운(help·gi)으로 쓰인다 → 이 값이 바뀔 때만 html 이 바뀐다.
        # (시주만 바뀐 판은 P[3] 는 달라지지만 화면은 같을 수 있음 — 시주 반영은 [2]의 P[3] 검증으로 확인)
        result_inputs_differ = ir["pipeline_ch"] != ir["oracle_seoul_ch"]
        want_diff = result_inputs_differ
        chk = {
            "html_change_matches_result_inputs": (rec["html_md5"] != s["html_md5"]) == want_diff,
            "fields_change_matches_result_inputs": (rec["fields_md5"] != s["fields_md5"]) == want_diff,
            "rows_change_matches_result_inputs": (rec["rows_md5"] != s["rows_md5"]) == want_diff,
            "sub_day_stem_matches": ("일간 " + STEM[pday[0]]) in (rec["sub"] or ""),
            "seoul_sub_day_stem_matches": ("일간 " + STEM[py_pillars(c["y"], c["m"], c["d"], hh, mm, "서울")[0][0]]) in (s["sub"] or ""),
        }
        if c["kind"] == "day":
            chk["day_kind_html_must_differ"] = rec["html_md5"] != s["html_md5"]
        if c["kind"] == "same":
            chk["same_kind_html_must_match"] = rec["html_md5"] == s["html_md5"] and not result_inputs_differ
        v = {"id": c["id"], "kind": c["kind"], "city": c["city"], "time": c["time"],
             "html_md5": rec["html_md5"], "seoul_html_md5": s["html_md5"],
             "html_differs_from_seoul": rec["html_md5"] != s["html_md5"],
             "fields_differs_from_seoul": rec["fields_md5"] != s["fields_md5"],
             "sub": rec["sub"], "seoul_sub": s["sub"], "forline": rec["forline"],
             "checks": chk, "pass": all(chk.values())}
        report["ok"] = report["ok"] and v["pass"]
        cmp_sec.append(v)
        print("[4] %-12s kind=%-4s html_diff=%-5s %-26s %s" % (c["id"], c["kind"], v["html_differs_from_seoul"], rec["sub"],
                                                             "PASS" if v["pass"] else "FAIL " + str([k for k, x in chk.items() if not x])))
    report["sections"]["compare_seoul"] = cmp_sec

    # 5) 폴백 결과 = 같은 시각(23:28) 서울 결과와 완전 동일
    fb = []
    for fid in ("fallback_missing", "fallback_empty", "fallback_unknown"):
        r = sby[fid]
        s = seoul_scr["23:28"]
        ok = r["html_md5"] == s["html_md5"] and r["fields_md5"] == s["fields_md5"] and r["css_md5"] == s["css_md5"]
        fb.append({"id": fid, "same_as_seoul_2328": ok})
        report["ok"] = report["ok"] and ok
        print("[5] %-16s == 서울 23:28 결과(html/css/fields): %s" % (fid, ok))
    report["sections"]["fallback"] = fb

    # 6) unknownTime 부산 = unknownTime 서울 완전 동일 (시각 모름 → 시주·경도 보정 무관)
    ut_seoul = run_patched_screen([{"id": "ut_seoul", "city": "서울", "time": None,
                                    "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": None, "unknownTime": True,
                                              "leap": False, "city": "서울", "gender": "female"}}])[0]
    ut_same = (sby["unknown_time_busan"]["html_md5"] == ut_seoul["html_md5"] and sby["unknown_time_busan"]["fields_md5"] == ut_seoul["fields_md5"])
    report["sections"]["unknown_time_same_as_seoul"] = ut_same
    report["ok"] = report["ok"] and ut_same
    print("[6] unknownTime 부산 == unknownTime 서울:", ut_same)

    (ROOT / "evidence" / "boundary_results.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nALL PASS" if report["ok"] else "\nFAIL")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
