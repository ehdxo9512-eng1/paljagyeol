#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""테스트 전용 계측 사본 — 라이브 index.html(원문)에는 손대지 않는다.
   test/index.instrumented.html: nyGo가 계산한 차트(__testLastCh)와 MJ_chart(__testMJ_chart)를
   읽을 수 있도록 두 줄만 심는다. 패치 대상 아님(검증 전용)."""
import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "original" / "index.live.html"
DST = ROOT / "test" / "index.instrumented.html"

src = SRC.read_text(encoding="utf-8")
assert hashlib.md5(SRC.read_bytes()).hexdigest() == "73ffc8eb4e5c5820ff1f065a3db0b5c5"
a = "nyLast={ch:ch};"
assert src.count(a) == 1, src.count(a)
out = src.replace(a, a + "window.__testLastCh=ch;")
b = "function MJ_chart(p){"
assert out.count(b) == 1, out.count(b)
out = out.replace(b, "window.__testMJ_chart=MJ_chart;" + b)
DST.write_text(out, encoding="utf-8")
print("instrumented", len(out), "md5", hashlib.md5(out.encode("utf-8")).hexdigest())
