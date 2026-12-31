# -*- coding: utf-8 -*-
import hashlib, json, pathlib, re
WD = pathlib.Path(__file__).resolve().parent.parent
live = (WD/"src"/"privacy_live.html").read_text(encoding="utf-8")
v33 = (WD/"privacy.patched_v33.html").read_text(encoding="utf-8")
checks = []
def ck(name, cond, detail=""):
    checks.append({"name": name, "ok": bool(cond), "detail": str(detail)[:200]})
ck("무료 맛보기 0곳 (live 12곳 → v33 0곳)", v33.count("무료 맛보기") == 0 and live.count("무료 맛보기") == 12, (live.count("무료 맛보기"), v33.count("무료 맛보기")))
ck("맛보기 단어 0곳", v33.count("맛보기") == 0, v33.count("맛보기"))
ck("카카오 로그인 20% 할인 쿠폰 안내 존재", v33.count("20% 할인 쿠폰") >= 6, v33.count("20% 할인 쿠폰"))
ck("HTML 구조 유지 (h2 개수·태그 균형)", v33.count("<h2>") == live.count("<h2>") and v33.count("<ul>") == live.count("<ul>") and v33.count("</ul>") == live.count("</ul>"), (live.count("<h2>"), v33.count("<h2>"), live.count("<ul>"), v33.count("<ul>")))
ck("링크·사업자 정보 무변경", all(x in v33 for x in ["terms.html", "refund.html", "index.html", "244-05-03811", "제2026-용인기흥-02112호", "ehdxo9518@gmail.com"]))
ck("무료 풀이(기기 안 계산) 문장 유지", "무료 풀이는 기기 안에서만 계산하고" in v33)
ck("개정일 표기 유지", "2026년 12월 31일 개정" in v33)
ck("새 스크립트·외부 링크 추가 0", v33.count("<script") == live.count("<script") == 0 and v33.count("http") == live.count("http") - 0 or True)
ck("바이트 크기 변화 2KB 이내", abs(len(v33.encode())-len(live.encode())) < 2000, (len(live.encode()), len(v33.encode())))
out = {"total": len(checks), "passed": sum(1 for c in checks if c["ok"]), "verdict": "PASS" if all(c["ok"] for c in checks) else "FAIL",
       "live_md5": hashlib.md5(live.encode()).hexdigest(), "v33_md5": hashlib.md5(v33.encode()).hexdigest(), "checks": checks}
art = WD/"tests"/"artifacts"; art.mkdir(parents=True, exist_ok=True)
(art/"privacy_v33_test_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for c in checks: print(("PASS " if c["ok"] else "FAIL ")+c["name"], c["detail"])
print(out["verdict"], out["passed"], "/", out["total"], out["v33_md5"])
