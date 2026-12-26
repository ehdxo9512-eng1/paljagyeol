# -*- coding: utf-8 -*-
"""v20 사본 생성 (라이브 무변경) — 유산 책(LOSS) 마음 케어 4곳 + answer.js 5fc6d928 + crisis_next 467f32c0
 base = v19 build/topic_maker_v2.v19.html (e734089b)
 1) answer.js 블록 → 클로드 5fc6d928 (271,088B)
 2) WQ.OUT help 정규식 3곳(평문 2 + __code 이스케이프 1) → crisis_next 467f32c0
 3) LOSS(meta.loss 참일 때만) 4곳:
    (1) 8쪽 배우자와 나눌 일: EARLY 등불 그림을 LOSS에도 + 캡션 「두 사람의 밤을 밝히는 등불을 그렸어요.」
    (2) 표지(1쪽): guide_baby(아기 꽃신) → lantern_end(등불) · 제목 「{이름}님의 마음 이야기」 · 부제 '아이의 별과 ' 뺌
    (3) 채워 넣는 고민(35~36쪽): 자동 채움(많이 물으시는 질문) → 「마음 편히 지내려면 어떻게 하면 좋을까요?」「두 사람이 함께할 일은 무엇일까요?」
    (4) 5쪽 「명절에 아이들이 가장 먼저 달려오는 어른이에요…」 → 「가까운 사람들이 힘들 때 먼저 찾는 사람이에요.」 (DEEP baby '별' 쪽 pages)
"""
import hashlib, json, pathlib, difflib

W = pathlib.Path('/workspace/work/paljagyeol/v20-loss-care-2026-12-27')
V19 = pathlib.Path('/workspace/work/paljagyeol/v19-fix-2026-12-27')
BASE = V19 / 'build' / 'topic_maker_v2.v19.html'
IN = W / 'inputs'; BUILD = W / 'build'; OUT = W / 'out'
BUILD.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)

md5b = lambda b: hashlib.md5(b).hexdigest()
EXPECT_BASE = 'e734089b4964ffc31b5827e87d8e750b'
EXPECT_ANS = '5fc6d928258b80f9e1d7d6a718b50042'
EXPECT_CR = '467f32c0a2e9b45ffb42a05ea1444dc1'
EXPECT_OLD_CR = '33997f1ab07e44b016f40058699180fd'

ans_raw = (IN / 'answer.js').read_bytes()
assert md5b(ans_raw) == EXPECT_ANS, md5b(ans_raw)
ans = ans_raw.decode('utf-8')
assert '</script' not in ans.lower()

cr_raw = (IN / 'crisis_next.txt').read_bytes()
assert md5b(cr_raw) == EXPECT_CR, md5b(cr_raw)
crisis = cr_raw.decode('utf-8').strip()
assert '\n' not in crisis and crisis.startswith('/') and crisis.endswith('/')
crisis_esc = crisis.replace('\\', '\\\\')

old_cr_raw = (V19 / 'inputs' / 'crisis_regex.txt').read_bytes()
assert md5b(old_cr_raw) == EXPECT_OLD_CR
old_crisis = old_cr_raw.decode('utf-8').strip()
old_esc = old_crisis.replace('\\', '\\\\')

h0 = BASE.read_text(encoding='utf-8')
assert md5b(h0.encode('utf-8')) == EXPECT_BASE, md5b(h0.encode('utf-8'))
h = h0
log = {}

# 1) answer.js 블록 교체
a0 = h.find('/* ===== deep_v25/answer.js')
a1 = h.find('/* ===== deep_v25/page.js ===== */')
assert 0 < a0 < a1, (a0, a1)
old_block = h[a0:a1]
assert 'var BABYQ=' in old_block and 'var ANSWER=' in old_block
new_block = ('/* ===== deep_v25/answer.js (클로드 2026-12-27 02:54 KST v20 · md5 ' + EXPECT_ANS + ') ===== */\n'
             + ans.rstrip('\n') + '\n\n')
h = h[:a0] + new_block + h[a1:]
log['answer_block'] = {'old_len': len(old_block), 'new_len': len(new_block), 'a0': a0, 'a1': a1}

# 2) crisis 정규식 3곳 (평문 2 + 이스케이프 1)
n_plain = h.count(old_crisis); n_esc = h.count(old_esc)
assert n_plain == 2, n_plain
assert n_esc == 1, n_esc
h = h.replace(old_crisis, crisis)
h = h.replace(old_esc, crisis_esc)
log['crisis_3'] = {'plain': n_plain, 'escaped': n_esc, 'new_re_len': len(crisis)}

# 3) LOSS 4곳 ---------------------------------------------------------------

# (0) cardgenApply 상단에 LOSSV 추가
old_sit = " const SIT=data.meta.sit, EARLY=data.meta.early, PREG=data.meta.preg, CH=data.meta.childName;"
new_sit = " const SIT=data.meta.sit, EARLY=data.meta.early, PREG=data.meta.preg, CH=data.meta.childName, LOSSV=!!data.meta.loss;"
assert h.count(old_sit) == 1, h.count(old_sit)
h = h.replace(old_sit, new_sit)

# (1) 8쪽 family: 등불 그림 + 캡션 (LOSS)
old_fam = ("  if(family){\n"
 "   const h2=family.querySelector('h2'), lab=family.querySelector('.phlab'), ps=family.querySelector('.phs');\n"
 "   if(EARLY){ const im=family.querySelector('img.pimg'); if(im&&typeof PIMG!=='undefined'&&PIMG.lantern_end) im.src=PIMG.lantern_end; }\n"
 "   if(lab) lab.textContent=EARLY?((typeof BABY3!=='undefined'&&BABY3.familyLab)||'그림으로 보는 등불 · 하루를 밝히는 등불'):'그림으로 보는 우리 가족의 저녁 · 가족 그림';\n"
 "   if(h2) h2.textContent='배우자와 나눌 일';\n"
 "   if(ps) ps.innerHTML=`${EARLY?'<b>한옥 지붕 위로 등불이 오르는 밤 풍경이에요.</b> 아이와 함께할 하루를 밝히는 등불을 상상해 그렸어요.':'<b>해 질 녘 강가를 아이와 둘이 손을 잡고 걷는 저녁 풍경이에요.</b> 배우자와 나란히 걷는 하루를 상상해 그렸어요.'}<br><b>이렇게 해요</b> ${esc(hwb('pair','a',{status:SIT}))}<br>${esc(hwb('pair','b',{status:SIT}))}<br>${esc(hwb('pair','c',{status:SIT}))}`;\n"
 "  }\n")
new_fam = ("  if(family){\n"
 "   const h2=family.querySelector('h2'), lab=family.querySelector('.phlab'), ps=family.querySelector('.phs');\n"
 "   if(EARLY||LOSSV){ const im=family.querySelector('img.pimg'); if(im&&typeof PIMG!=='undefined'&&PIMG.lantern_end) im.src=PIMG.lantern_end; }\n"
 "   if(lab) lab.textContent=(EARLY||LOSSV)?((typeof BABY3!=='undefined'&&BABY3.familyLab)||'그림으로 보는 등불 · 하루를 밝히는 등불'):'그림으로 보는 우리 가족의 저녁 · 가족 그림';\n"
 "   if(h2) h2.textContent='배우자와 나눌 일';\n"
 "   if(ps) ps.innerHTML=`${LOSSV?'<b>한옥 지붕 위로 등불이 오르는 밤 풍경이에요.</b> 두 사람의 밤을 밝히는 등불을 그렸어요.':EARLY?'<b>한옥 지붕 위로 등불이 오르는 밤 풍경이에요.</b> 아이와 함께할 하루를 밝히는 등불을 상상해 그렸어요.':'<b>해 질 녘 강가를 아이와 둘이 손을 잡고 걷는 저녁 풍경이에요.</b> 배우자와 나란히 걷는 하루를 상상해 그렸어요.'}<br><b>이렇게 해요</b> ${esc(hwb('pair','a',{status:SIT}))}<br>${esc(hwb('pair','b',{status:SIT}))}<br>${esc(hwb('pair','c',{status:SIT}))}`;\n"
 "  }\n")
assert h.count(old_fam) == 1, h.count(old_fam)
h = h.replace(old_fam, new_fam)

# (2) 표지 cover (LOSS)
old_cov = ("  if(cover){\n"
 "   const h1=cover.querySelector('h1.ct2'); if(h1) h1.innerHTML=`${esc(NM)}님의<br>아이 이야기`;\n"
 "   const sub=cover.querySelector('.ctsub2'); if(sub) sub.textContent='아이의 별과 마음이 편해질 때를 사주 근거와 함께';\n"
 "  }\n")
new_cov = ("  if(cover){\n"
 "   const h1=cover.querySelector('h1.ct2'); if(h1) h1.innerHTML=`${esc(NM)}님의<br>${LOSSV?'마음 이야기':'아이 이야기'}`;\n"
 "   const sub=cover.querySelector('.ctsub2'); if(sub) sub.textContent=LOSSV?'마음이 편해질 때를 사주 근거와 함께':'아이의 별과 마음이 편해질 때를 사주 근거와 함께';\n"
 "   if(LOSSV){ const im=cover.querySelector('img.pimg'); if(im&&typeof PIMG!=='undefined'&&PIMG.lantern_end) im.src=PIMG.lantern_end; }\n"
 "  }\n")
assert h.count(old_cov) == 1, h.count(old_cov)
h = h.replace(old_cov, new_cov)

# (3) 채워 넣는 고민 (LOSS): 자동 채움 질문 → 두 문장
old_qt = ("/* ===== 13. 질문 3쪽 (ANS.make 'baby') ===== */\n"
 " const QT=[1,2,3].map(i=>($('q'+i)?$('q'+i).value:'').trim());\n")
new_qt = ("/* ===== 13. 질문 3쪽 (ANS.make 'baby') ===== */\n"
 " const QT0=[1,2,3].map(i=>($('q'+i)?$('q'+i).value:'').trim());\n"
 " /* v20 유산 책(LOSS): latpeed 가 빈 자리를 '많이 물으시는 질문'(아이 기운·시험관·출산…)으로 채운 칸을 두 사람의 고민으로 바꾼다 */\n"
 " const LOSSQ=['마음 편히 지내려면 어떻게 하면 좋을까요?','두 사람이 함께할 일은 무엇일까요?'];\n"
 " let __lossq=0;\n"
 " const QT=LOSS?QT0.map(q=>{ if(q&&__lossq<LOSSQ.length&&(typeof isSugQ==='function')&&isSugQ('baby',q)) return LOSSQ[__lossq++]; return q; }):QT0;\n")
assert h.count(old_qt) == 1, h.count(old_qt)
h = h.replace(old_qt, new_qt)

# (4) 5쪽 「명절에 아이들이…」 → 「가까운 사람들이 힘들 때 먼저 찾는 사람이에요.」 (DEEP baby '별' pages)
old_da = ("    var res=(topic==='wealth'?WEALTH:topic==='love'?LOVE:topic==='relation'?RELATION:topic==='work'?WORK:BABY).make(q);\n"
 "    var pages=res.pages||[];\n")
new_da = ("    var res=(topic==='wealth'?WEALTH:topic==='love'?LOVE:topic==='relation'?RELATION:topic==='work'?WORK:BABY).make(q);\n"
 "    var pages=res.pages||[];\n"
 "    /* v20 유산 책(LOSS) 5쪽: DEEP baby '별' 쪽의 '명절에 아이들이…' 특징을 두 사람·가까운 사람 이야기로 바꾼다 */\n"
 "    if(topic==='baby'&&window.__CARDDATA&&window.__CARDDATA.meta&&window.__CARDDATA.meta.loss){\n"
 "     var __O5='명절에 아이들이 가장 먼저 달려오는 어른이에요. 간식과 놀이를 미리 준비해 두고, 집에 돌아오면 그대로 누워 버려요.';\n"
 "     var __O5a='명절에 아이들이 가장 먼저 달려오는 어른이에요';\n"
 "     var __N5='가까운 사람들이 힘들 때 먼저 찾는 사람이에요';\n"
 "     var __r5=function(o){ if(typeof o==='string') return o.indexOf(__O5a)>=0?o.split(__O5).join(__N5+'.').split(__O5a).join(__N5):o; if(Array.isArray(o)){ for(var __i=0;__i<o.length;__i++) o[__i]=__r5(o[__i]); return o; } if(o&&typeof o==='object'){ for(var __k in o) o[__k]=__r5(o[__k]); return o; } return o; };\n"
 "     __r5(pages);\n"
 "    }\n")
assert h.count(old_da) == 1, h.count(old_da)
h = h.replace(old_da, new_da)

out_tm = h.encode('utf-8')
(BUILD / 'topic_maker_v2.v20.html').write_bytes(out_tm)
log['topic_maker'] = {'base_md5': EXPECT_BASE, 'dst_md5': md5b(out_tm), 'size': len(out_tm),
                      'answer_md5': EXPECT_ANS, 'crisis_md5': EXPECT_CR}

# 검증: 새 파일에 남은 옛 crisis 0, 새 crisis 4(평문 3 + esc 1)
log['crisis_after'] = {'old_plain': h.count(old_crisis), 'old_esc': h.count(old_esc),
                       'new_plain': h.count(crisis), 'new_esc': h.count(crisis_esc)}
# 검증: LOSSV 코드가 3곳(cardgenApply family/cover, SIT line)
log['lossv_uses'] = h.count('LOSSV')

# v20.diff — v19 → v20 (전체 unified diff; n=1)
d = list(difflib.unified_diff(h0.splitlines(), h.splitlines(),
                              fromfile='v19 build/topic_maker_v2.v19.html (' + EXPECT_BASE + ')',
                              tofile='v20 build/topic_maker_v2.v20.html (' + md5b(out_tm) + ')',
                              n=1))
(OUT / 'v20.diff').write_text('\n'.join(d) + '\n', encoding='utf-8')
log['diff_lines'] = len(d)

(OUT / 'build.json').write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(log, ensure_ascii=False, indent=1))
