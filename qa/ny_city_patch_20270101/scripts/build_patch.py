#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""신년 결(2990) city 경도보정 — pdfgen.py 최소 diff 패치 생성.

입력(읽기 전용): original/pdfgen.live.py  (라이브 /opt/paljagyeol/checkout-server/checkout/pdfgen.py 사본)
출력:            patch/pdfgen.patched.py   · patch/pdfgen.city.patch.diff
라이브·DB·index.html 무변경. 이 스크립트는 격리 사본만 만든다.
"""
import difflib
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "original" / "pdfgen.live.py"
DST = ROOT / "patch" / "pdfgen.patched.py"
DIFF = ROOT / "patch" / "pdfgen.city.patch.diff"

LIVE_SHA256 = "4575d44d0ffed1328e2f425f6a40f80b55d70217cf3788db9ab9bf6c902e17da"

OLD_JS = """  if(q('nyT'))q('nyT').value=q('nyU').checked?'':b.time;
  window.pjNewYearUnlock();q('nyGo').click();
"""

NEW_JS = """  if(q('nyT'))q('nyT').value=q('nyU').checked?'':b.time;
  /* 2027-01-01 ny-city — 출생 도시(#city) 선택: 무료 미리보기(chartOf→withBirth→k)와 같은 경로를 탄다.
     b.city 라벨(서울·부산·제주·도쿄·뉴욕 …)로 옵션을 고르고, 없으면 라벨→값→'서울'→첫 옵션 순으로 폴백. */
  (function(){var sel=q('city');if(!sel||!sel.options||!sel.options.length)return;var want=String(b.city==null?'':b.city).trim()||'서울',hit=null,i,o;for(i=0;i<sel.options.length;i++){o=sel.options[i];if(o.textContent.trim()===want){hit=o;break}}if(!hit){for(i=0;i<sel.options.length;i++){o=sel.options[i];if(o.value===want){hit=o;break}}}if(!hit){for(i=0;i<sel.options.length;i++){o=sel.options[i];if(o.textContent.trim()==='서울'){hit=o;break}}}if(!hit)hit=sel.options[0];sel.value=hit.value;var lab=hit.textContent.trim(),xp=q('xp');if(xp&&xp.options&&xp.options.length&&xp.value!=='')xp.value=sel.value;var nc=q('nyCity');if(nc){if(nc.options&&nc.options.length){for(i=0;i<nc.options.length;i++){if(nc.options[i].textContent.trim()===lab){nc.value=nc.options[i].value;break}}}else{nc.value=lab}}})();
  window.pjNewYearUnlock();q('nyGo').click();
"""

OLD_COMMENT = """   b = {y,m,d,time:"14:30"|null,unknownTime,lunar,leap}  →  {html, css, check}"""
NEW_COMMENT = """   b = {y,m,d,time:"14:30"|null,unknownTime,lunar,leap,city:"부산"|null}  →  {html, css, check}"""

OLD_ARG = """def _newyear_birth_arg(birth: dict) -> dict:
    \"\"\"fin4 newyear_extract.js 로 넘길 생년월일 인자.\"\"\""""

NEW_ARG = """# 2027-01-01 ny-city — 신년 결 계산 출생 도시. 주문 birth_json.city 는 latpeed.parse_city_text 가
#   73개 도시 라벨로 정규화한 값(서울·부산·제주·도쿄·뉴욕 …). 미전달·빈값·None·모르는 도시는 '서울'(기존 주문 100% 하위호환).
_NEWYEAR_DEFAULT_CITY = "서울"


def _newyear_city(birth):
    \"\"\"신년 결 계산에 쓸 출생 도시 라벨(73개 중 하나). 못 알아보면 '서울'.\"\"\"
    raw = str((birth.get("city") if isinstance(birth, dict) else "") or "").strip()[:30]
    if not raw:
        return _NEWYEAR_DEFAULT_CITY
    try:
        from . import latpeed
        name, matched = latpeed.parse_city_text(raw)
        if matched and name:
            return name
    except Exception:
        pass
    return _NEWYEAR_DEFAULT_CITY


def _newyear_birth_arg(birth: dict) -> dict:
    \"\"\"fin4 newyear_extract.js 로 넘길 생년월일 인자(2027-01-01 ny-city: city 포함).\"\"\""""

OLD_RET = """        "lunar": birth.get("calendar") == "lunar",
        "leap": bool(birth.get("leap")),
    }
"""
NEW_RET = """        "lunar": birth.get("calendar") == "lunar",
        "leap": bool(birth.get("leap")),
        "city": _newyear_city(birth),
    }
"""


def main():
    src = SRC.read_text(encoding="utf-8")
    sha = hashlib.sha256(SRC.read_bytes()).hexdigest()
    assert sha == LIVE_SHA256, "original/pdfgen.live.py 가 라이브 해시와 다름: %s" % sha
    out = src
    for i, (old, new) in enumerate([(OLD_COMMENT, NEW_COMMENT), (OLD_JS, NEW_JS), (OLD_ARG, NEW_ARG), (OLD_RET, NEW_RET)], 1):
        n = out.count(old)
        assert n == 1, "hunk %d 매치 %d회" % (i, n)
        out = out.replace(old, new, 1)
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_text(out, encoding="utf-8")
    # 줄 수·크기 확인용 unified diff (원문 그대로 · 업로드 전 스캔 대상)
    diff = "".join(difflib.unified_diff(
        src.splitlines(keepends=True), out.splitlines(keepends=True),
        fromfile="a/checkout/pdfgen.py", tofile="b/checkout/pdfgen.py", n=3))
    DIFF.write_text(diff, encoding="utf-8")
    print("patched sha256", hashlib.sha256(DST.read_bytes()).hexdigest(), "bytes", DST.stat().st_size)
    print("diff lines", len(diff.splitlines()), "bytes", len(diff.encode("utf-8")))
    # 패치 diff 검산: changed hunks 수
    added = sum(1 for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
    removed = sum(1 for l in diff.splitlines() if l.startswith("-") and not l.startswith("---"))
    print("added lines", added, "removed lines", removed)


if __name__ == "__main__":
    main()
