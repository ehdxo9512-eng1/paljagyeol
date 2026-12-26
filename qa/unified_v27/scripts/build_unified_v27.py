# -*- coding: utf-8 -*-
"""unified_v27 통합본 조립 (2026-12-26 · 라이브 무변경).

기준 : work-open-2026-12-26/build/topic_maker_v2.merged_test.html (b97ef18b = babyfix_v3 + workfix 8종)
입력 : inputs/answer.js (0f775dce) · inputs/cap.js (e60e1ce5) · inputs/gate.py (ac2205d9)

적용 (클로드/뮤즈 12:20~12:30 지적 + 브리프 1~9):
 1. deep_v25/answer.js  → 0f775dce 원문 교체
 2. deep_v25/cap.js     → e60e1ce5 원문 교체
 3. ✋ 손 그림 깨짐 (16·34쪽 cap boxes) : em span + Noto Color Emoji 글꼴 우선
 4. 15쪽 달 막대 아래 「20262027」 : 12월 아래 2026 빼고 1월 아래 2027만
 5. 8쪽 달력 다른 달 날짜 섞임 안내 : 전 주제 「N월 날짜는 아래에 따로 적었어요」
 6. work 3쪽(한판) 근거 칸 맨 아래 1줄 : own/rest → 거래처·손님·함께하는 사람 / student → 선생님·함께하는 사람
 7. 목차 범위 : 「달마다 할 일」 17~28쪽 · 「다섯 해 …」 29~31쪽
 8. 고민 답 빈 띠(화면 12% 초과) → 본문 글자 1px씩 키워 채움 (PAGE.fit)
 9. 임신 v3: 전면 사진 설명 text-wrap:balance · p09 DREAM 쇠 「종소리처럼 또렷한 아이」 중복 교체

출력 : build/topic_maker_v2.unified_v27.html
"""
import hashlib, pathlib, sys

W = pathlib.Path('/workspace/work/paljagyeol/unified-v27-2026-12-26')
SRC = pathlib.Path('/workspace/work/paljagyeol/work-open-2026-12-26/build/topic_maker_v2.merged_test.html')
DST = W / 'build/topic_maker_v2.unified_v27.html'
INP = W / 'inputs'
EXPECT_SRC = 'b97ef18b100408f23534605aac52784f'
EXPECT_ANS = '0f775dce8b2d7fd64cfff6dee9d818a0'
EXPECT_CAP = 'e60e1ce5d552bb9d38d96f87d47dce2d'


def md5(b):
    return hashlib.md5(b).hexdigest()


def rep(h, old, new, label, count=1):
    c = h.count(old)
    assert c == count, (label, 'count', c, 'expected', count, repr(old[:80]))
    return h.replace(old, new)


def main():
    sb = SRC.read_bytes()
    assert md5(sb) == EXPECT_SRC, md5(sb)
    h = sb.decode('utf-8')

    # ---------- 1) answer.js 교체 (deep_v25/answer.js 구간) ----------
    HEAD_A = '/* ===== deep_v25/answer.js ===== */\n'
    NEXT_A = '/* ===== deep_v25/page.js ===== */'
    ab = (INP / 'answer.js').read_bytes()
    assert md5(ab) == EXPECT_ANS, md5(ab)
    ans = ab.decode('utf-8')
    assert '</script' not in ans
    i = h.find(HEAD_A); assert i >= 0 and h.count(HEAD_A) == 1
    s0 = i + len(HEAD_A); j = h.find(NEXT_A, s0); assert j > s0 and h.count(NEXT_A) == 1
    assert h[s0:j].endswith('\n')
    new_ans = ans if ans.endswith('\n') else ans + '\n'
    h = h[:s0] + new_ans + h[j:]
    print('1) answer.js 교체', md5(new_ans.encode()), len(new_ans))

    # ---------- 2) cap.js 교체 (deep_v25/cap.js 구간 → </script>) ----------
    HEAD_C = '/* ===== deep_v25/cap.js ===== */\n'
    cb = (INP / 'cap.js').read_bytes()
    assert md5(cb) == EXPECT_CAP, md5(cb)
    cap = cb.decode('utf-8')
    assert '</script' not in cap
    i = h.find(HEAD_C); assert i >= 0 and h.count(HEAD_C) == 1
    s0 = i + len(HEAD_C); j = h.find('</script>', s0); assert j > s0
    old_cap = h[s0:j]
    tail = '\n' if old_cap.endswith('\n\n') else ('\n' if old_cap.endswith('\n') else '')
    new_cap = cap if cap.endswith('\n') else cap + '\n'
    if tail == '\n\n':
        new_cap = new_cap + '\n'
    h = h[:s0] + new_cap + h[j:]
    print('2) cap.js 교체', md5(new_cap.encode()), len(new_cap), 'tail', repr(cap[-20:]))

    # ---------- 3) ✋ 손 그림: cap boxes 의 👍/✋ → em span + 컬러 이모지 글꼴 ----------
    old = "(o.go?'<div class=\"cp-g\"><div><b>👍 꼭 해 보세요</b>'+o.go+'</div><div><b>✋ 이건 멈추세요</b>'+o.no+'</div></div>':'')"
    new = "(o.go?'<div class=\"cp-g\"><div><b><span class=\"em\">👍</span> 꼭 해 보세요</b>'+o.go+'</div><div><b><span class=\"em\">✋</span> 이건 멈추세요</b>'+o.no+'</div></div>':'')"
    h = rep(h, old, new, 'cap boxes emoji')
    old_css = '.cp-g b{display:block;font-size:12px}'
    new_css = '.cp-g b{display:block;font-size:12px}.cp-g .em{font-family:"Noto Color Emoji","Apple Color Emoji","Segoe UI Emoji"!important;font-style:normal;font-weight:400}'
    h = rep(h, old_css, new_css, 'cap boxes emoji css')
    print('3) ✋ em span + CSS')

    # ---------- 4) 15쪽 달 막대 아래 2026/2027 ----------
    h = rep(h, "ys:(i===0?'2026':(i===1?'2027':''))", "ys:(i===1?'2027':'')", 'work ys')

    # ---------- 5) 달력 다른 달 날짜 안내 (전 주제) ----------
    h = rep(h, " function cal(R){var o='',M={},all=R.days.concat(R.avoid);",
            " function cal(R,tp){var o='',M={},all=R.days.concat(R.avoid);", 'cal sig')
    old = "for(var i=0;i<7;i++)o+='<i>'+W[i]+'</i>';for(i=0;i<s;i++)o+='<b></b>';for(i=1;i<=n;i++)o+='<b class=\"'+(M[y+'-'+m+'-'+i]||'')+'\">'+i+'</b>';\n  return '<div class=\"dy-c'+((o.match(/<b/g)||[]).length>35?' dy6':'')+'\"><p>'+y+'년 '+m+'월<u><s class=\"o\"></s>좋은 날<s class=\"x\"></s>피할 날</u></p><div>'+o+'</div></div>'}"
    new = "for(var i=0;i<7;i++)o+='<i>'+W[i]+'</i>';for(i=0;i<s;i++)o+='<b></b>';for(i=1;i<=n;i++)o+='<b class=\"'+(M[y+'-'+m+'-'+i]||'')+'\">'+i+'</b>';\n  var ex=[];all.forEach(function(x){if(x.m!==m&&ex.indexOf(x.m)<0)ex.push(x.m)});\n  var dn=ex.length?'<p class=\"dyn\">'+ex.join('월 · ')+'월 날짜는 아래에 따로 적었어요</p>':'';\n  return '<div class=\"dy-c'+((o.match(/<b/g)||[]).length>35?' dy6':'')+'\"><p>'+y+'년 '+m+'월<u><s class=\"o\"></s>좋은 날<s class=\"x\"></s>피할 날</u></p><div>'+o+'</div>'+dn+'</div>'}"
    h = rep(h, old, new, 'cal note')
    h = rep(h, "'+cal(R)\n", "'+cal(R,topic)\n", 'cal call')
    h = rep(h, ".dy-c s.x{background:#8f3a48}",
            ".dy-c s.x{background:#8f3a48}.dy-c p.dyn{display:block;justify-content:center;text-align:center;font:400 11px/1.35 \"NanumSquareRound\",\"Noto Sans CJK KR\",sans-serif;color:#c3c8e2;padding:1px 0 2px}",
            'cal note css')
    print('5) 달력 다른 달 날짜 안내')

    # ---------- 6) work 3쪽 근거 칸 맨 아래 1줄 ----------
    old = "why:['위 줄은 남이 보는 모습, 아래 줄은 실제로 일하는 힘이에요','금빛 테두리가 나와, 일터를 뜻하는 자리예요'],body:['일은 태어난 달의 아래 글자"
    new = ("why:['위 줄은 남이 보는 모습, 아래 줄은 실제로 일하는 힘이에요','금빛 테두리가 나와, 일터를 뜻하는 자리예요']"
           ".concat((q.workSit==='own'||q.workSit==='rest')?['팀장이나 회사라는 말은 거래처, 손님, 함께하는 사람으로 바꿔 읽어 주세요.']:q.workSit==='student'?['팀장이나 회사라는 말은 선생님, 함께하는 사람으로 바꿔 읽어 주세요.']:[]),"
           "body:['일은 태어난 달의 아래 글자")
    h = rep(h, old, new, 'work 한판 why line')
    # work5-layer(SIT) → window.__WORK_SIT · deep2-layer q.workSit
    old = "SIT='move';\\n const SITT={"
    new = "SIT='move';\\n window.__WORK_SIT=SIT;\\n const SITT={"
    h = rep(h, old, new, 'work SIT expose')
    old = "var q=window.__DEEP_Q; if(!q) throw new Error('DEEP_Q null');"
    new = ("var q=window.__DEEP_Q; if(!q) throw new Error('DEEP_Q null');\n"
           "    if(topic==='work'){ q.workSit=(window.__WORK_STUDENT?'student':(window.__WORK_SIT||'')); }")
    h = rep(h, old, new, 'deep2 q.workSit')
    print('6) work 3쪽 근거 한 줄 + SIT 노출')

    # ---------- 7) 목차 범위 표기 ----------
    old = "var pgs=pgList(strip), MAP=TOC_MAP[topic]||{}, rows=[], seen={}, monthDone=false;"
    new = "var pgs=pgList(strip), MAP=TOC_MAP[topic]||{}, rows=[], seen={}, monthDone=false, monthFirst=0, monthLast=0, fiveFirst=0, fiveLast=0;"
    h = rep(h, old, new, 'toc var')
    old = ("        if(/^\\d{4}년 \\d+월/.test(title)){\n"
           "          if(monthDone) continue;\n"
           "          monthDone=true; title='달마다 할 일'; g=FLOWG;\n"
           "        } else {\n"
           "          if(/^다섯 해 /.test(title)){\n"
           "            var fc=FIVE_CANON[topic]||title.split(' · ')[0];\n"
           "            title=fc; g=FLOWG;\n"
           "          } else { g=MAP[title]||0; }\n"
           "        }")
    new = ("        if(/^\\d{4}년 \\d+월/.test(title)){\n"
           "          if(monthDone){ monthLast=pno; continue; }\n"
           "          monthDone=true; monthFirst=pno; monthLast=pno; title='달마다 할 일'; g=FLOWG;\n"
           "        } else {\n"
           "          if(/^다섯 해 /.test(title)){\n"
           "            var fc=FIVE_CANON[topic]||title.split(' · ')[0];\n"
           "            title=fc; g=FLOWG;\n"
           "            if(!fiveFirst) fiveFirst=pno; fiveLast=pno;\n"
           "          } else { g=MAP[title]||0; }\n"
           "        }")
    h = rep(h, old, new, 'toc month/five track')
    old = "      rows.push({g:g, title:title, pno:pno});\n    }\n"
    new = ("      rows.push({g:g, title:title, pno:pno});\n    }\n"
           "    rows.forEach(function(r){\n"
           "      if(r.title==='달마다 할 일' && monthLast>r.pno) r.pnoEnd=monthLast;\n"
           "      if(FIVE_CANON[topic] && r.title===FIVE_CANON[topic] && fiveLast>r.pno) r.pnoEnd=fiveLast;\n"
           "    });\n")
    h = rep(h, old, new, 'toc range assign')
    old = "n++; out.push({g:g, title:r.title, pno:r.pno});"
    new = "n++; out.push({g:g, title:r.title, pno:r.pno, pnoEnd:r.pnoEnd||r.pno});"
    h = rep(h, old, new, 'toc out push')
    old = "<span class=\"tp unit\">'+r.pno+'<span class=\"tpu\">"
    new = "<span class=\"tp unit\">'+r.pno+(r.pnoEnd?'~'+r.pnoEnd:'')+'<span class=\"tpu\">"
    h = rep(h, old, new, 'toc render range')
    print('7) 목차 범위(17~28 · 29~31)')

    # ---------- 8) 고민 답 빈 띠 → 글자 1px 키움 ----------
    old = "function fit(root){var C=['x','l','m','','s','t','u'];[].forEach.call((root||document).querySelectorAll('.dp:not(.dy)'),function(e){var b=e.querySelector('.bd');if(!b)return;for(var i=0;i<C.length;i++){C.forEach(function(c){if(c)e.classList.remove(c)});if(C[i])e.classList.add(C[i]);if(e.scrollHeight<=e.clientHeight&&b.scrollHeight<=b.clientHeight)break}})}"
    assert h.count(old) == 1, ('fit', h.count(old))
    new = ("function fit(root){var C=['x','l','m','','s','t','u'];[].forEach.call((root||document).querySelectorAll('.dp:not(.dy)'),function(e){var b=e.querySelector('.bd');if(!b)return;e.style.fontSize='';for(var i=0;i<C.length;i++){C.forEach(function(c){if(c)e.classList.remove(c)});if(C[i])e.classList.add(C[i]);if(e.scrollHeight<=e.clientHeight&&b.scrollHeight<=b.clientHeight)break}\n"
           "  /* 2026-12-26 unified_v27 (클로드 12:30): 본문 위·아래 빈 띠가 화면(693px)의 12%를 넘으면 본문 글자를 1px씩 키워 채운다 */\n"
           "  try{var gap=function(){var ks=[].filter.call(b.children,function(k){return k.offsetHeight>0});if(!ks.length)return 0;var ch=0;ks.forEach(function(k){ch+=k.offsetHeight});ch+=(ks.length-1)*(parseFloat(getComputedStyle(b).rowGap)||0);return (b.clientHeight-ch)/2};for(var q=0;q<5;q++){if(gap()<=e.clientHeight*0.12)break;var cur=parseFloat(getComputedStyle(e).fontSize)||13.6;e.style.fontSize=(cur+1)+'px';if(e.scrollHeight>e.clientHeight+1||b.scrollHeight>b.clientHeight+1){e.style.fontSize=cur+'px';break}}}catch(_){}\n"
           "})}")
    h = h.replace(old, new)
    print('8) PAGE.fit 빈 띠 1px 채움')

    # ---------- 9) 임신 v3 작은 2건 ----------
    # 9-a 전면 사진 설명 text-wrap:balance
    old = ".phs{color:#F1E4CC;font-size:13px;font-weight:600;line-height:1.5;margin:0;text-shadow:0 1px 8px rgba(0,0,0,.95)}"
    new = ".phs{color:#F1E4CC;font-size:13px;font-weight:600;line-height:1.5;margin:0;text-shadow:0 1px 8px rgba(0,0,0,.95);text-wrap:balance}"
    h = rep(h, old, new, 'phs balance')
    # 9-b p06·p09 종소리 중복 → p09(꿈 그림) 쪽 교체
    old = "흰 여우가 반짝이는 보석 곁에서 달빛 아래 잠든 꿈 그림으로 상상했어요. 종소리처럼 또렷한 아이의 기운이에요.'"
    new = "흰 여우가 반짝이는 보석 곁에서 달빛 아래 잠든 꿈 그림으로 상상했어요. 쇠처럼 단단하고 야무진 아이의 기운이에요.'"
    h = rep(h, old, new, 'dream sentence')
    print('9) 임신 v3: text-wrap:balance · 종소리 중복 교체')

    DST.write_text(h, encoding='utf-8')
    hb = DST.read_bytes()
    print('DST', md5(hb), len(hb), 'chars', len(h))
    for s in ['✋</span> 이건 멈추세요', 'ys:(i===1?\'2027\':\'\')', '월 날짜는 아래에 따로 적었어요', '팀장이나 회사라는 말은',
              'r.pnoEnd', 'text-wrap:balance}', '쇠처럼 단단하고 야무진', 'q.workSit']:
        print('  ', repr(s), h.count(s))


if __name__ == '__main__':
    main()
