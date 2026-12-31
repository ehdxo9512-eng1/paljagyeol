# -*- coding: utf-8 -*-
"""하위호환 비교용 — 무패치(라이브 원문) pdfgen 격리 사본에서 같은 주문들을 돌려 해시만 남긴다.
   실행: python3 test/run_live_compat.py <sandbox_dir> <out_json>"""
import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sandbox = pathlib.Path(sys.argv[1]).resolve()
out_json = pathlib.Path(sys.argv[2]).resolve()
os.environ["SITE_INDEX_PATH"] = str(ROOT / "original" / "index.live.html")
sys.path.insert(0, str(sandbox))
from checkout import pdfgen  # noqa: E402

ORDERS = [
    {"id": "seoul_default", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": "23:28", "unknownTime": False, "leap": False, "city": "서울", "gender": "female"}},
    {"id": "no_city_key", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": "23:28", "unknownTime": False, "leap": False, "gender": "female"}},
    {"id": "city_none", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": "23:28", "unknownTime": False, "leap": False, "city": None, "gender": "female"}},
    {"id": "city_empty", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": "23:28", "unknownTime": False, "leap": False, "city": "", "gender": "female"}},
    {"id": "city_unknown", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": "23:28", "unknownTime": False, "leap": False, "city": "아틀란티스", "gender": "female"}},
    {"id": "seoul_alias", "birth": {"calendar": "solar", "y": 1990, "m": 11, "d": 3, "time": "06:15", "unknownTime": False, "leap": False, "city": "서울특별시", "gender": "female"}},
    {"id": "unknown_time", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": None, "unknownTime": True, "leap": False, "city": "서울", "gender": "female"}},
    {"id": "lunar", "birth": {"calendar": "lunar", "y": 1995, "m": 4, "d": 16, "time": "23:28", "unknownTime": False, "leap": False, "city": "서울", "gender": "female"}},
    {"id": "busan_1430_same_chart", "birth": {"calendar": "solar", "y": 1995, "m": 5, "d": 15, "time": "14:30", "unknownTime": False, "leap": False, "city": "부산", "gender": "female"}},
]


def md5(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def main():
    out = {"module": pdfgen.__file__, "rows": []}
    for o in ORDERS:
        order = {"product_id": "newyear_990", "birth_json": json.dumps(o["birth"], ensure_ascii=False),
                 "customer_name": "테스트", "payment_id": "compat-" + o["id"], "topic": "newyear"}
        d = pdfgen._screen_newyear(order)["data"]
        out["rows"].append({
            "id": o["id"], "html_md5": md5(d["html"]), "html_len": len(d["html"]), "css_md5": md5(d["css"]),
            "fields_md5": md5(json.dumps({k: v for k, v in d.items() if k not in ("html", "css")}, ensure_ascii=False, sort_keys=True)),
            "check": d.get("check"), "sub": d.get("sub"),
        })
        print("ok", o["id"], out["rows"][-1]["html_md5"])
    out_json.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
