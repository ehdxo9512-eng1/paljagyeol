# -*- coding: utf-8 -*-
"""0) 라이브 pdfgen(무패치) 격리 재현 — 같은 생년월일·시각에 city만 부산/도쿄로 바꿔도
   유료 신년 결 화면이 서울과 100% 같은지 확인한다(버그 확인). 라이브·DB 무변경."""
import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIVE_INDEX = ROOT / "original" / "index.live.html"
SANDBOX = ROOT / "test" / "sandbox_live"
os.environ["SITE_INDEX_PATH"] = str(LIVE_INDEX)
sys.path.insert(0, str(SANDBOX))

from checkout import pdfgen  # noqa: E402


def screen(city, *, y=1995, m=5, d=15, time="23:10"):
    birth = {"calendar": "solar", "y": y, "m": m, "d": d, "time": time, "unknownTime": False,
             "leap": False, "city": city, "gender": "female"}
    order = {"product_id": "newyear_990", "birth_json": json.dumps(birth, ensure_ascii=False),
             "customer_name": "테스트", "payment_id": "ny-city-repro", "topic": "newyear"}
    return pdfgen._screen_newyear(order)


def main():
    out = {}
    base = screen("서울")
    for city in ["서울", "부산", "제주", "도쿄", "뉴욕", ""]:
        r = screen(city)
        dd = r["data"]
        h = hashlib.md5(dd["html"].encode("utf-8")).hexdigest()
        c = hashlib.md5(dd["css"].encode("utf-8")).hexdigest()
        out[city or "(빈값)"] = {
            "html_md5": h, "css_md5": c, "html_len": len(dd["html"]),
            "same_as_seoul": (dd["html"] == base["data"]["html"]),
            "check": dd.get("check"),
            "fields_md5": hashlib.md5(json.dumps({k: v for k, v in dd.items() if k not in ("html", "css")},
                                                 ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest(),
        }
        print(city or "(빈값)", out[city or "(빈값)"]["same_as_seoul"], h)
    # 이번 실행에서 만들어진 _newyear_birth_arg 결과도 그대로 남긴다
    birth = {"y": 1995, "m": 5, "d": 15, "time": "23:10", "city": "부산", "calendar": "solar"}
    out["_birth_arg_with_city_busan"] = pdfgen._newyear_birth_arg(birth)
    (ROOT / "evidence" / "repro_live_bug.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    assert out["부산"]["same_as_seoul"], "라이브는 부산도 서울과 같아야(버그) — 예상과 다름"
    assert out["도쿄"]["same_as_seoul"] and out["뉴욕"]["same_as_seoul"]
    assert "city" not in out["_birth_arg_with_city_busan"], out["_birth_arg_with_city_busan"]
    print("REPRO LIVE BUG CONFIRMED: city(부산/제주/도쿄/뉴욕) 모두 서울과 동일 결과 · _newyear_birth_arg 에 city 없음")


if __name__ == "__main__":
    main()
