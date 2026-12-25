#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index_v15.html(원본 무변경) + 몽실 오버레이 → index_v15_kakao_staging.html

    python3 scripts/build_staging_html.py
    [--src /workspace/work/paljagyeol/deep-v26-staging-2026-12-26/index_v15.html]

- 원본 index_v15.html 은 읽기만 한다(수정 0).
- 끼워 넣는 곳 2군데: </head> 앞 <link>, </body></html> 앞 오버레이 HTML + defer 스크립트.
- 다시 실행해도 같은 결과(멱등): 이미 들어가 있으면 지운 뒤 새로 넣는다.
"""
import argparse
import hashlib
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
STAGING = HERE.parent
FRONTEND = STAGING / "frontend"
DEFAULT_SRC = STAGING.parent / "deep-v26-staging-2026-12-26" / "index_v15.html"
OUT = FRONTEND / "index_v15_kakao_staging.html"
OVERLAY = FRONTEND / "mongsil_overlay.html"

LINK_TAG = '<link rel="stylesheet" href="mongsil_library.css">'
MARK_START = "<!-- PjMongsil overlay start -->"
MARK_END = "<!-- PjMongsil overlay end -->"


def md5(p: pathlib.Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(DEFAULT_SRC))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    src = pathlib.Path(args.src)
    out = pathlib.Path(args.out)
    if not src.is_file():
        print("원본 index_v15.html 을 찾지 못했습니다:", src)
        return 2
    html = src.read_text(encoding="utf-8")
    overlay = OVERLAY.read_text(encoding="utf-8")

    # (재실행 대비) 기존 오버레이·링크 제거
    html = re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END) + r"\n?", "", html, flags=re.S)
    html = html.replace(LINK_TAG, "")

    if "</head>" not in html or "</body></html>" not in html:
        print("index_v15.html 구조가 예상과 다릅니다(</head> 또는 </body></html> 없음)")
        return 3

    html = html.replace("</head>", LINK_TAG + "</head>", 1)
    block = MARK_START + "\n" + overlay.rstrip() + "\n" + MARK_END + "\n"
    html = html.replace("</body></html>", block + "</body></html>", 1)

    out.write_text(html, encoding="utf-8")
    print("src :", src, md5(src), src.stat().st_size, "bytes")
    print("out :", out, md5(out), out.stat().st_size, "bytes")
    print("원본 무변경 md5 일치:", md5(src))
    return 0


if __name__ == "__main__":
    sys.exit(main())
