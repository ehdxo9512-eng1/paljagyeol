#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""extra 1건씩 새 Chromium(single-process)으로 실행 — 호스트 스레드 한도가 빡빡할 때 우회."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_e2e as E
from playwright.sync_api import sync_playwright

FNS = {'p1a': E.run_p1_baby_missing, 'p1b': E.run_p1_baby_unrecognized, 'p1c': E.run_p1_love_unrecognized,
       'p1d': E.run_p1_baby_recognized, 'crisis': E.run_crisis_109}
name = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-features=BackForwardCache', '--single-process', '--no-zygote'])
    try:
        r = FNS[name](b)
    except Exception as e:
        r = {'case': name, 'pass': False, 'error': repr(e)[:600]}
    try:
        b.close()
    except Exception:
        pass
(E.W / f'e2e/results_extra_{name}.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
print(name, 'PASS' if r.get('pass') else 'FAIL', r.get('error', ''), flush=True)
