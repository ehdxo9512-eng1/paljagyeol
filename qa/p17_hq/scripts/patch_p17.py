#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""p17(마지막 잠금 미리보기) 234px veil_love_neutral.jpg → 810px img/lantern_end.jpg 교체 사본.

- 입력: inputs/index_live_7e520cc7.html (라이브 스냅샷 · md5 7e520cc7b53bd5eccb6e3b1108475cfc)
- 변경: se 맵 1곳 `veil_love_neutral:"img/veil_love_neutral.jpg"` → `veil_love_neutral:"img/lantern_end.jpg"`
- 산출: index_p17_hq.html (사본 전용 · 라이브 무변경)
"""
import hashlib
import json
import pathlib
import sys

WD = pathlib.Path('/workspace/work/paljagyeol/p17-hq-2026-12-27')
LIVE = WD / 'inputs' / 'index_live_7e520cc7.html'
OUT = WD / 'index_p17_hq.html'

LIVE_MD5 = '7e520cc7b53bd5eccb6e3b1108475cfc'
OLD = 'veil_love_neutral:"img/veil_love_neutral.jpg"'
NEW = 'veil_love_neutral:"img/lantern_end.jpg"'


def main():
    src = LIVE.read_bytes()
    got = hashlib.md5(src).hexdigest()
    assert got == LIVE_MD5, (got, LIVE_MD5)
    s = src.decode('utf-8')
    n = s.count(OLD)
    print('old count', n)
    assert n == 1, n
    s2 = s.replace(OLD, NEW)
    assert 'veil_love_neutral.jpg' not in s2
    out = s2.encode('utf-8')
    OUT.write_bytes(out)
    m = hashlib.md5(out).hexdigest()
    # diff 줄 수
    a = s.split('\n'); b = s2.split('\n')
    assert len(a) == len(b)
    diffs = [(i + 1, a[i], b[i]) for i in range(len(a)) if a[i] != b[i]]
    res = {
        'live_md5': got, 'live_bytes': len(src),
        'copy': str(OUT), 'copy_md5': m, 'copy_bytes': len(out),
        'byte_delta': len(out) - len(src),
        'diff_lines': len(diffs), 'diff_line_numbers': [d[0] for d in diffs],
        'old': OLD, 'new': NEW,
        'old_occurrences_before': n, 'veil_love_neutral_jpg_after': s2.count('veil_love_neutral.jpg'),
        'lantern_end_in_se_map': 'lantern_end:"img/lantern_end.jpg"' in s,
    }
    (WD / 'qa' / 'patch_result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False, indent=1))
    print('line', diffs[0][0], 'len', len(diffs[0][1]), '->', len(diffs[0][2]))


if __name__ == '__main__':
    main()
