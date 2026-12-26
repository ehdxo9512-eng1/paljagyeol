# -*- coding: utf-8 -*-
"""unified_v29r2 — 연애 love_pair.js v2 + 새 answer.js (클로드 2026-12-26 15:50) 적용 (라이브 무변경).

기준 : inputs/unified_v28.html  = love-p0 build (md5 61e81d00a67a2f3d8746dfd9175b39c7)
입력 : inputs/love_pair.js v2   (md5 bf6afa36a94a6020e2e66f9d125fba1e · 42,699 B · 클로드 첨부 그대로)
       inputs/answer.js    v2   (md5 782f0a73379785e8b4c119e1c6127609 · 107,601 B · 「둘만의 시간=둘시간」 전용 답 추가)
출력 : build/topic_maker_v2.unified_v29r2.html

적용 (v29 위에):
 1. deep_v25/years.js 다음(deep_v25/answer.js 앞)에 love_pair.js v2 블록 삽입
 2. deep_v25/answer.js 블록을 새 answer.js 로 교체
 3. 짝이 있는 상태(연애 중 dating · 결혼 앞 dating(sta=3) · 기혼 married)에서 LOVEPAIR.fix 적용
    - __deepApply: LOVE.make(q).pages → LOVEPAIR.fix(pages)            (deep 쪽)
    - replaceMonths: MONTHS.make 결과 mps → LOVEPAIR.fix(mps)         (열두 달 13~24쪽)
    - replaceYears : YEARS.make 결과 yps → LOVEPAIR.fix(yps)          (다섯 해 글 26~27쪽)
    - replaceAnswers: ANSWER.make 결과 pg → LOVEPAIR.fix(pg)          (고민 답 37~39쪽)
    - [v29r2 신규] lpFixStrip(strip) — deep25Apply(DAYS·CAP) 뒤 남은 모든 쪽의 텍스트 노드에
      LOVEPAIR.str 적용: 표지 작은 글(1쪽) · 목차(2쪽) · 10쪽 달력(DAYS) · 11~12쪽 · 25쪽 다섯 해
      그림(막대 이름 「만남」→「나들이」 포함) · 34~35쪽(CAP) · 기존 그림/그래프 쪽
 4. 목차: TOC_MAP.love 에 「둘 사이에 되풀이되는 일」:3 · 「2027년의 우리 둘」:3 추가
    (v29 의 「둘이 편할 때와 부딪칠 때」:3 · 기존 제목 유지)
"""
import hashlib, pathlib, sys

W = pathlib.Path('/workspace/work/paljagyeol/love-v29r2-2026-12-26')
SRC = W / 'inputs/unified_v28.html'
LP = W / 'inputs/love_pair.js'
ANS = W / 'inputs/answer.js'
DST = W / 'build/topic_maker_v2.unified_v29r2.html'
EXPECT_SRC = '61e81d00a67a2f3d8746dfd9175b39c7'
EXPECT_LP = 'bf6afa36a94a6020e2e66f9d125fba1e'
EXPECT_ANS = '782f0a73379785e8b4c119e1c6127609'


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
    ab = ANS.read_bytes()
    assert md5(ab) == EXPECT_ANS, md5(ab)
    h = sb.decode('utf-8')
    lp = lb.decode('utf-8')
    ans = ab.decode('utf-8')
    assert '</script' not in lp and '</script' not in ans

    # ---------- 1) answer.js 블록 교체 (v29r2: 새 answer.js · 「둘만의 시간」 전용 답) ----------
    a0 = h.find('/* ===== deep_v25/answer.js ===== */\n')
    a1 = h.find('/* ===== deep_v25/page.js ===== */')
    assert a0 > 0 and a1 > a0, (a0, a1)
    old_block = h[a0:a1]
    assert old_block.startswith('/* ===== deep_v25/answer.js ===== */\n') and old_block.rstrip().endswith("module.exports=ANSWER;"), old_block[-120:]
    new_block = ('/* ===== deep_v25/answer.js (v29r2 · 클로드 2026-12-26 15:50 · md5 782f0a73379785e8b4c119e1c6127609) ===== */\n'
                 + ans.rstrip('\n') + '\n\n')
    h = h[:a0] + new_block + h[a1:]
    print('1) answer.js block replaced (v2)')

    # ---------- 2) love_pair.js v2 삽입 (answer.js 앞) ----------
    anchor = '/* ===== deep_v25/answer.js (v29r2'
    assert h.count(anchor) == 1
    block = ('/* ===== deep_v25/love_pair.js (v29r2 · 클로드 2026-12-26 15:50 · md5 bf6afa36a94a6020e2e66f9d125fba1e) ===== */\n'
             + lp.rstrip('\n') + '\n\n')
    h = rep(h, anchor, block + anchor, 'love_pair.js insert')
    print('2) love_pair.js v2 inserted before answer.js')

    # ---------- 3a) 상태 판별·치환 helper (d25sit 옆) ----------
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
        "  /* v29r2(클로드 15:50 love_pair.js v2): 짝이 있는 상태 = 연애 중·결혼 앞(dating) · 기혼(married) */\n"
        "  function lpPairOn(topic){\n"
        "    if(topic!=='love' || typeof LOVEPAIR==='undefined' || !LOVEPAIR.fix) return false;\n"
        "    var s=d25sit(); return s==='dating'||s==='married';\n"
        "  }\n"
        "  /* v29r2: 남은 쪽(표지 작은 글·목차·10쪽 달력·11~12쪽·25쪽 다섯 해 그림·34~35쪽·기존 그림/그래프 쪽)의\n"
        "     텍스트 노드에도 LOVEPAIR.str 적용. 쪽 구조·쪽 수는 그대로, 글자만 바꾼다. */\n"
        "  function lpFixStrip(strip){\n"
        "    if(!strip || typeof LOVEPAIR==='undefined' || typeof LOVEPAIR.str!=='function') return 0;\n"
        "    var pgs=pgList(strip), ch=0;\n"
        "    for(var i=0;i<pgs.length;i++){\n"
        "      var w=document.createTreeWalker(pgs[i], NodeFilter.SHOW_TEXT, null, false), n, list=[];\n"
        "      while((n=w.nextNode())) list.push(n);\n"
        "      for(var j=0;j<list.length;j++){\n"
        "        var v=list[j].nodeValue; if(!v) continue;\n"
        "        var nv=LOVEPAIR.str(v);\n"
        "        if(nv===v){ var m=v.match(/^(\\s*)([\\s\\S]*?)(\\s*)$/); if(m && m[2]){ var c=LOVEPAIR.str(m[2]); if(c!==m[2]) nv=m[1]+c+m[3]; } }\n"
        "        if(nv!==v){ list[j].nodeValue=nv; ch++; }\n"
        "      }\n"
        "    }\n"
        "    window.__LOVEPAIR_BASE_FIX=ch;\n"
        "    return ch;\n"
        "  }\n")
    h = rep(h, old, new, 'lpPairOn helper')
    print('3a) lpPairOn + lpFixStrip helper after d25sit')

    # ---------- 3b) __deepApply — deep pages ----------
    old = ("    var pages=res.pages||[], byK=deepItems(q, pages);")
    new = ("    var pages=res.pages||[];\n"
           "    /* v29: 짝이 있는 연애(연애 중·결혼 앞·기혼) → 상태에 맞는 글(LOVEPAIR.fix)으로 바꾼 뒤 쪽 HTML 만든다 */\n"
           "    if(lpPairOn(topic)) pages=LOVEPAIR.fix(pages);\n"
           "    var byK=deepItems(q, pages);")
    h = rep(h, old, new, '__deepApply pages fix')
    print('3b) __deepApply pages fix')

    # ---------- 3c) replaceMonths ----------
    old = "    var mps=MONTHS.make(topic, q, L);\n"
    new = "    var mps=MONTHS.make(topic, q, L);\n    if(lpPairOn(topic)) mps=LOVEPAIR.fix(mps);\n"
    h = rep(h, old, new, 'replaceMonths fix')
    print('3c) replaceMonths fix')

    # ---------- 3d) replaceYears ----------
    old = "    var yps=YEARS.make(topic, q, L);\n"
    new = "    var yps=YEARS.make(topic, q, L);\n    if(lpPairOn(topic)) yps=LOVEPAIR.fix(yps);\n"
    h = rep(h, old, new, 'replaceYears fix')
    print('3d) replaceYears fix')

    # ---------- 3e) replaceAnswers — 고민 답 쪽 ----------
    old = ("      if(!pg) continue;   /* 위기 질문(crisis) → 옛 쪽 그대로 둔다 */\n"
           "      var html=PAGE.html(q, pg, i+1, n);")
    new = ("      if(!pg) continue;   /* 위기 질문(crisis) → 옛 쪽 그대로 둔다 */\n"
           "      if(lpPairOn(topic)) pg=LOVEPAIR.fix(pg);   /* v29: 고민 답 문장도 짝 있는 상태 글로 */\n"
           "      var html=PAGE.html(q, pg, i+1, n);")
    h = rep(h, old, new, 'replaceAnswers fix')
    print('3e) replaceAnswers fix')

    # ---------- 3f) deep25Apply(DAYS·CAP) 뒤 — 남은 모든 쪽 텍스트 노드 fix ----------
    old = ("    try{ deep25Apply(strip, topic, q); }catch(e){ window.__DEEP25_ERR=String(e&&e.stack||e); throw e; }\n"
           "    try{ markFiveTie(strip); }catch(e){ window.__FIVE_TIE_ERR=String(e&&e.stack||e); }\n")
    new = ("    try{ deep25Apply(strip, topic, q); }catch(e){ window.__DEEP25_ERR=String(e&&e.stack||e); throw e; }\n"
           "    /* v29r2: 표지 작은 글·목차·10쪽 달력(DAYS)·11~12쪽·25쪽 다섯 해 그림·34~35쪽(CAP) 등 남은 쪽 글자도 LOVEPAIR.str */\n"
           "    try{ if(lpPairOn(topic)) lpFixStrip(strip); }catch(e){ window.__LOVEPAIR_BASE_ERR=String(e&&e.stack||e); }\n"
           "    try{ markFiveTie(strip); }catch(e){ window.__FIVE_TIE_ERR=String(e&&e.stack||e); }\n")
    h = rep(h, old, new, 'lpFixStrip call')
    print('3f) lpFixStrip call after deep25Apply')

    # ---------- 4) TOC_MAP love — 새 제목 2개 추가 ----------
    old = ("      '되는 인연과 안 되는 인연':3,\n"
           "      '용어 풀이':4\n"
           "    },\n"
           "    relation:{")
    new = ("      '되는 인연과 안 되는 인연':3,'둘이 편할 때와 부딪칠 때':3,'둘 사이에 되풀이되는 일':3,\n"
           "      '2027년의 우리 둘':3,\n"
           "      '용어 풀이':4\n"
           "    },\n"
           "    relation:{")
    h = rep(h, old, new, 'TOC_MAP love titles')
    print('4) TOC_MAP love + 둘 사이에 되풀이되는 일 · 2027년의 우리 둘')

    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(h.encode('utf-8'))
    print('OUT', DST, md5(DST.read_bytes()), DST.stat().st_size)


if __name__ == '__main__':
    main()
