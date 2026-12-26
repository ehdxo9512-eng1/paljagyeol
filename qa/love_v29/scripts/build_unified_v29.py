# -*- coding: utf-8 -*-
"""unified_v29 — 연애 love_pair.js (클로드 2026-12-26 14:57 · md5 87e72a52) 적용 (라이브 무변경).

기준 : inputs/unified_v28.html  = love-p0 build (md5 61e81d00a67a2f3d8746dfd9175b39c7)
입력 : inputs/love_pair.js      (md5 87e72a52335229aa3d0a0ff49b25688f · 클로드 첨부 그대로)
출력 : build/topic_maker_v2.unified_v29.html

적용:
 1. deep_v25/years.js 다음(deep_v25/answer.js 앞)에 love_pair.js 블록 삽입
 2. 짝이 있는 상태(연애 중 dating · 결혼 앞 dating(sta=3) · 기혼 married)에서 LOVEPAIR.fix 적용
    - __deepApply: LOVE.make(q).pages  → pages = LOVEPAIR.fix(pages)  (deepItems 전 · 19,800/9,900/990 화면 공통 경로)
    - replaceMonths: MONTHS.make(topic,q,L) 결과 mps → LOVEPAIR.fix(mps) (열두 달)
    - replaceYears : YEARS.make(topic,q,L) 결과 yps → LOVEPAIR.fix(yps) (다섯 해)
    - replaceAnswers: ANSWER.make(...) 결과 pg → LOVEPAIR.fix(pg) (고민 답 · answer.js FX 옛 문장 1개)
 3. 목차: TOC_MAP.love 에 「둘이 편할 때와 부딪칠 때」:3 추가 (20번 쪽 제목 변경 따라가기 · 기존 제목도 유지)
"""
import hashlib, pathlib, sys

W = pathlib.Path('/workspace/work/paljagyeol/love-v29-2026-12-26')
SRC = W / 'inputs/unified_v28.html'
LP = W / 'inputs/love_pair.js'
DST = W / 'build/topic_maker_v2.unified_v29.html'
EXPECT_SRC = '61e81d00a67a2f3d8746dfd9175b39c7'
EXPECT_LP = '87e72a52335229aa3d0a0ff49b25688f'


def md5(b):
    return hashlib.md5(b).hexdigest()


def rep(h, old, new, label, count=1):
    c = h.count(old)
    assert c == count, (label, 'count', c, 'expected', count, repr(old[:120]))
    return h.replace(old, new)


def main():
    sb = SRC.read_bytes()
    assert md5(sb) == EXPECT_SRC, md5(sb)
    lb = LP.read_bytes()
    assert md5(lb) == EXPECT_LP, md5(lb)
    h = sb.decode('utf-8')
    lp = lb.decode('utf-8')
    assert '</script' not in lp

    # ---------- 1) love_pair.js 삽입 (years.js 다음 · answer.js 앞) ----------
    anchor = '/* ===== deep_v25/answer.js ===== */'
    block = ('/* ===== deep_v25/love_pair.js (v29 · 클로드 2026-12-26 14:57 · md5 87e72a52335229aa3d0a0ff49b25688f) ===== */\n'
             + lp.rstrip('\n') + '\n\n')
    h = rep(h, anchor, block + anchor, 'love_pair.js insert')
    print('1) love_pair.js inserted before answer.js')

    # ---------- 2a) 상태 판별·치환 helper (d25sit 옆) ----------
    old = ("  function d25sit(){\n"
           "    try{\n"
           "      var sSta=+(document.getElementById('sta')?document.getElementById('sta').value:0);\n"
           "      var qa=[1,2,3].map(function(k){var e=document.getElementById('q'+k);return e?e.value:'';}).join(' ');\n"
           "      if(sSta>=5||/부부|남편|아내|시댁|처가|시아버지|장모|결혼생활/.test(qa)) return 'married';\n"
           "      if(sSta===4) return 'breakup';\n"
           "      if(sSta===2||sSta===3) return 'dating';\n"
           "      return 'single';\n"
           "    }catch(e){ return 'single'; }\n"
           "  }\n")
    new = old + (
        "  /* v29(클로드 14:57 love_pair.js 87e72a52): 짝이 있는 상태 = 연애 중·결혼 앞(dating) · 기혼(married) */\n"
        "  function lpPairOn(topic){\n"
        "    if(topic!=='love' || typeof LOVEPAIR==='undefined' || !LOVEPAIR.fix) return false;\n"
        "    var s=d25sit(); return s==='dating'||s==='married';\n"
        "  }\n")
    h = rep(h, old, new, 'lpPairOn helper')
    print('2a) lpPairOn helper after d25sit')

    # ---------- 2b) __deepApply — deep pages ----------
    old = ("    var pages=res.pages||[], byK=deepItems(q, pages);")
    new = ("    var pages=res.pages||[];\n"
           "    /* v29: 짝이 있는 연애(연애 중·결혼 앞·기혼) → 상태에 맞는 글(LOVEPAIR.fix)으로 바꾼 뒤 쪽 HTML 만든다 */\n"
           "    if(lpPairOn(topic)) pages=LOVEPAIR.fix(pages);\n"
           "    var byK=deepItems(q, pages);")
    h = rep(h, old, new, '__deepApply pages fix')
    print('2b) __deepApply pages fix')

    # ---------- 2c) replaceMonths ----------
    old = "    var mps=MONTHS.make(topic, q, L);\n"
    new = "    var mps=MONTHS.make(topic, q, L);\n    if(lpPairOn(topic)) mps=LOVEPAIR.fix(mps);\n"
    h = rep(h, old, new, 'replaceMonths fix')
    print('2c) replaceMonths fix')

    # ---------- 2d) replaceYears ----------
    old = "    var yps=YEARS.make(topic, q, L);\n"
    new = "    var yps=YEARS.make(topic, q, L);\n    if(lpPairOn(topic)) yps=LOVEPAIR.fix(yps);\n"
    h = rep(h, old, new, 'replaceYears fix')
    print('2d) replaceYears fix')

    # ---------- 2e) replaceAnswers — 고민 답 쪽 (answer.js FX 에 옛 문장 1개: 「자존심 때문에 답장 미루기」) ----------
    old = ("      if(!pg) continue;   /* 위기 질문(crisis) → 옛 쪽 그대로 둔다 */\n"
           "      var html=PAGE.html(q, pg, i+1, n);")
    new = ("      if(!pg) continue;   /* 위기 질문(crisis) → 옛 쪽 그대로 둔다 */\n"
           "      if(lpPairOn(topic)) pg=LOVEPAIR.fix(pg);   /* v29: 고민 답 문장도 짝 있는 상태 글로 */\n"
           "      var html=PAGE.html(q, pg, i+1, n);")
    h = rep(h, old, new, 'replaceAnswers fix')
    print('2e) replaceAnswers fix')

    # ---------- 3) TOC_MAP love — 20쪽 제목 변화 따라가기 ----------
    old = ("      '되는 인연과 안 되는 인연':3,\n"
           "      '용어 풀이':4\n"
           "    },\n"
           "    relation:{")
    new = ("      '되는 인연과 안 되는 인연':3,'둘이 편할 때와 부딪칠 때':3,\n"
           "      '용어 풀이':4\n"
           "    },\n"
           "    relation:{")
    h = rep(h, old, new, 'TOC_MAP love title')
    print('3) TOC_MAP love 둘이 편할 때와 부딪칠 때:3')

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(h.encode('utf-8'))
    print('OUT', DST, md5(DST.read_bytes()), DST.stat().st_size)


if __name__ == '__main__':
    main()
