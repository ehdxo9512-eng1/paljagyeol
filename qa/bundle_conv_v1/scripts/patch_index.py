# -*- coding: utf-8 -*-
"""bundle_conv_v1 — index.html 사본 생성 (라이브 base/index.html a03f802e → build/index.html).
  B1) 신년 결제 자리: 버튼 위 4줄 + 버튼 아래 '화면으로 보는 상품이고 PDF는 없어요' + 첫 달(2027년 2월) 공개
  B2) 연애 상품 항목 이름(상태별) + free_answer_v2.json 화면 연결(선택형 질문 답 · love_row2_by_status)
  B3) 결제 링크 ?draft=<풀이번호> 자동 부착
라이브 무변경."""
import hashlib, json, pathlib, re

B = pathlib.Path('/workspace/work/paljagyeol/bundle-conv-v1-2026-12-27')
s = (B / 'base' / 'index.html').read_text(encoding='utf-8')
orig_md5 = hashlib.md5(s.encode('utf-8')).hexdigest()
assert orig_md5 == 'a03f802ea66ab59f02abb7bdccf7c2d3', orig_md5
changes = []


def rep(old, new, label, count=1):
    global s
    got = s.count(old)
    assert got == count, f'{label}: anchor count {got} != {count}'
    s = s.replace(old, new, count)
    changes.append(label)


# ============ B1) 신년 결제 자리 ============
old = r'''      var lockRows=arr.map(function(m){
        return '<div class="ny-mo blur"><b>'+v(nyLabel(m))+'</b><span class="gz">'+v(m.gzKo)+'월</span></div>';
      }).join('');
      rest='<p class="ny-yr">사주의 새해는 1월 1일이 아니라 <b>입춘(2월 4일)</b>에 시작해요. 그래서 <b>2027년 2월부터 2028년 1월까지</b>가 정미년 열두 달이에요.</p><div class="ny-lock"><div class="ny-locklist" aria-hidden="true">'+lockRows+'</div>'
        +'<div class="ny-lockmsg"><span class="ny-lockic" aria-hidden="true">'+LK_SVG+'</span><b>'+v(yc.lockNote)+'</b><p>열두 달마다 흐름과 근거, 해 볼 것까지 모두 담겨 있어요.</p>'
        +'<button type="button" class="main" id="nyBuy" data-url="https://www.latpeed.com/products/edFxr">2,990원으로 열두 달 펼쳐 보기</button>'
        +'<p class="ny-pn" id="nyPn">결제하기를 누르면 8자리 \'풀이 번호\'가 자동으로 복사돼요. 래피드 결제 화면의 \'풀이 번호\' 한 칸에 붙여넣기만 하면 돼요.</p></div></div>';'''
assert s.count(old) == 1
new = r'''      /* 2026-12-27 bundle_conv_v1 — 첫 달(2027년 2월)은 가리지 않고 그대로 보여 준다. 나머지 11달은 잠금.
         첫 달은 결제 뒤 nyFull(top=false) 표기와 같은 함수로 그린다. best 달이어도 top 표기·「확실하게 밀고 나갈 것」 안내는 쓰지 않는다. */
      var NYD0=NYDEEP(ch.D,arr), firstOpen=nyFull(ch,arr[0],nyL,{},false,NYD0[0]);
      var lockRows=arr.slice(1).map(function(m){
        return '<div class="ny-mo blur"><b>'+v(nyLabel(m))+'</b><span class="gz">'+v(m.gzKo)+'월</span></div>';
      }).join('');
      rest='<p class="ny-yr">사주의 새해는 1월 1일이 아니라 <b>입춘(2월 4일)</b>에 시작해요. 그래서 <b>2027년 2월부터 2028년 1월까지</b>가 정미년 열두 달이에요.</p>'
        +'<div class="ny-open" id="nyOpen1"><p class="ny-openh">첫 달은 가리지 않고 그대로 보여 드려요 · <b>'+v(nyLabel(arr[0]))+'</b></p>'+firstOpen+'</div>'
        +'<div class="ny-lock"><p class="ny-lockhd">나머지 열한 달</p><div class="ny-locklist" aria-hidden="true">'+lockRows+'</div>'
        +'<div class="ny-lockmsg"><span class="ny-lockic" aria-hidden="true">'+LK_SVG+'</span><b>'+v(yc.lockNote)+'</b><p>열두 달마다 흐름과 근거, 해 볼 것까지 모두 담겨 있어요.</p>'
        +'<ul class="ny-4"><li>한 해 총평과 열두 달을 모두 볼 수 있어요</li><li>결제하면 1~3분 안에 메일로 보는 링크가 와요</li><li>받은 날부터 30일 동안 다시 볼 수 있어요</li><li>열어 보기 전이면 7일 안에 전액 환불돼요</li></ul>'
        +'<button type="button" class="main" id="nyBuy" data-url="https://www.latpeed.com/products/edFxr">2,990원으로 열두 달 펼쳐 보기</button>'
        +'<p class="ny-nopdf">화면으로 보는 상품이고 PDF는 없어요</p>'
        +'<p class="ny-pn" id="nyPn">결제하기를 누르면 8자리 \'풀이 번호\'가 자동으로 복사돼요. 래피드 결제 화면의 \'풀이 번호\' 한 칸에 붙여넣기만 하면 돼요.</p></div></div>';'''
rep(old, new, 'B1 newyear locked branch (first month + 4 lines + no pdf)')

css = '''
/* ===== 2026-12-27 bundle_conv_v1: 신년 결제 자리(첫 달 공개 · 버튼 위 4줄 · PDF 없음) ===== */
.ny-open{margin:0 0 12px}
.ny-openh{font-size:12.5px;line-height:1.5;color:#f4cd88;font-weight:700;margin:0 0 7px;letter-spacing:.01em;word-break:keep-all}
.ny-openh b{color:#fff8f0}
.ny-lockhd{font-size:11.5px;font-weight:800;letter-spacing:.05em;color:#e5bf87;margin:0 0 6px}
.ny-lockmsg .ny-4{list-style:none;margin:9px 0 0;padding:0;text-align:left;display:grid;gap:4px}
.ny-lockmsg .ny-4 li{position:relative;padding-left:15px;font-size:12.5px;line-height:1.5;color:#eadfd4;word-break:keep-all}
.ny-lockmsg .ny-4 li:before{content:"";position:absolute;left:2px;top:7px;width:6px;height:6px;border-radius:50%;background:#f4cd88}
.ny-lockmsg .ny-4 li+li{margin-top:0}
.ny-nopdf{font-size:11px;line-height:1.45;color:#a99b95;margin:6px 0 0;text-align:center}
.ny-lockmsg .ny-nopdf+.ny-pn{margin-top:5px}
</style>'''
rep('</head>', css + '\n</head>', 'B1 css')

# ============ B2) 연애 상품 항목 이름(상태별) ============
old = 'function pcK(){return PCL[G==="baby"&&[2,3,4,5].includes(+m("sta").value)?"preg":G]||PCL.love}'
assert s.count(old) == 1
new = (
    'function loveStaIdx(){try{var e=document.getElementById("sta");return e&&e.value!==""?+e.value:-1;}catch(e){return -1;}}\n'
    'function loveStGrp(){try{var k=(typeof je!=="undefined"&&je&&je.stk)?String(je.stk):"";'
    'if(k==="married")return "married";if(k==="date"||k==="back"||k==="wed")return "dating";'
    'if(k==="solo"||k==="crush")return "solo";if(k==="etc")return "solo";'
    'var l=(typeof je!=="undefined"&&je&&je.stl)?String(je.stl):"";'
    'if(l==="기혼")return "married";if(l==="연애 중"||l==="이별·재회"||l==="결혼 앞")return "dating";'
    'var i=loveStaIdx();if(i===7)return "married";if(i>=2&&i<=5)return "dating";return "solo";}catch(e){return "solo"}}\n'
    '/* 2026-12-27 bundle_conv_v1 — 연애 상품 항목 이름(확정 3종): 솔로·썸 / 연애 중·이별 / 기혼. 「두 사람 얼굴」 금지. */\n'
    'function loveItemNames(){var g=loveStGrp();return {'
    'face:{solo:"내 인연의 분위기 그림",dating:"내게 편한 사람의 분위기 그림",married:"배우자 자리로 본 분위기 그림"}[g],'
    'place:(g==="solo"?"둘이 만날 장소 그림, 방위 지도":"함께 가면 좋은 곳 그림, 방위 지도"),'
    'day:(g==="solo"?"약속 잡기 좋은 날 5일 달력":"둘이 시간 내기 좋은 날 5일 달력")}}\n'
    'function pclLoveView(){var L=PCL.love,N=loveItemNames();'
    'function f(x){return x==="내 인연의 얼굴 그림과 분위기"?N.face:(x==="둘이 만날 장소 그림, 방위 지도"?N.place:(x==="약속 잡기 좋은 날 5일 달력"?N.day:x))}'
    'return {t:L.t,c:L.c,a:L.a.map(f),b:L.b.map(f)}}\n'
    'function pcK(){if(G==="love")return pclLoveView();return PCL[G==="baby"&&[2,3,4,5].includes(+m("sta").value)?"preg":G]||PCL.love}'
)
rep(old, new, 'B2 pclLoveView + pcK')

# ============ B2) free_answer_v2.json 화면 연결 ============
fa = json.loads((B / 'inputs' / 'free_answer_v2.json').read_text(encoding='utf-8'))
assert hashlib.md5((B / 'inputs' / 'free_answer_v2.json').read_bytes()).hexdigest() == '3c05dc199ce3a52cf683f68612d28881'
row2_key = [k for k in fa if k.startswith('love_row2_by_status')][0]
ans_json = json.dumps(fa['free_answer'], ensure_ascii=False, separators=(',', ':'))
row2_json = json.dumps(fa[row2_key], ensure_ascii=False, separators=(',', ':'))
assert '</' not in ans_json and '</' not in row2_json
data_script = ('\n<script id="pjfreeans">/* 2026-12-27 bundle_conv_v1 — free_answer_v2.json (md5 3c05dc19) 화면 연결용 데이터 */\n'
               'var PJ_FREE_ANS=' + ans_json + ';\nvar PJ_LOVE_ROW2=' + row2_json + ';\n</script>\n')
assert s.count('\n<main id="app">') == 1
s = s.replace('\n<main id="app">', data_script + '<main id="app">', 1)
changes.append('B2 embed free_answer_v2 data script')

# mzWorryLine — 선택형 질문이면 free_answer_v2 답을 먼저 쓴다(없으면 기존 그대로)
old = 'function mzWorryLine(cat,w){try{\n var map={love:"love",work:"work",baby:"baby",wealth:"wealth",relation:"relation"},oldmap={love:"love",work:"work",baby:"baby",wealth:"money",relation:"people"},tp=map[cat];\n if(!tp||!w||typeof worryLine!=="function")return "";'
assert s.count(old) == 1
new = ('function pjFreeAnsN(){try{if(typeof pjY==="undefined"||!pjY||pjY.length!==12)return 0;var c=0;for(var i=0;i<pjY.length;i++){var V=pjVerdict(pjY[i]);if(V.rank===1||V.tone==="up")c++;}return c;}catch(e){return 0;}}\n'
       '/* 2026-12-27 bundle_conv_v1 — free_answer_v2: 선택형 질문 + 상태 라벨이 정확히 맞을 때만 v2 답. 나머지는 기존 경로 그대로. */\n'
       'function pjFreeAnsLookup(cat,w){try{\n'
       ' if(!w)return "";\n'
       ' var F=(typeof PJ_FREE_ANS!=="undefined")?PJ_FREE_ANS:null;if(!F||!F[cat])return "";\n'
       ' var st="";try{st=(typeof je!=="undefined"&&je&&je.stl)?String(je.stl):"";}catch(e){}\n'
       ' if(st.indexOf("기타")===0)return "";\n'
       ' var T=(st&&F[cat][st])?F[cat][st]:null;if(!T)return "";\n'
       ' var key=String(w).replace(/\\s+/g," ").trim().replace(/[?？.。!！~]+$/,"");\n'
       ' var ans=T[key];if(!ans)return "";\n'
       ' if(ans.indexOf("{n}")>=0){var n=pjFreeAnsN();if(n>0){ans=ans.replace(/\\{n\\}/g,String(n));}else{var parts=ans.match(/[^.?!]+[.?!]?/g)||[];ans=parts.filter(function(x){return x.indexOf("{n}")<0;}).join("").trim();}}\n'
       ' return ans;\n'
       '}catch(e){return "";}}\n'
       'function mzWorryLine(cat,w){try{\n var map={love:"love",work:"work",baby:"baby",wealth:"wealth",relation:"relation"},oldmap={love:"love",work:"work",baby:"baby",wealth:"money",relation:"people"},tp=map[cat];\n if(!tp||!w||typeof worryLine!=="function")return "";\n var fa=pjFreeAnsLookup(tp,w);if(fa)return fa;')
rep(old, new, 'B2 mzWorryLine free_answer hook')

# love_row2_by_status — tsGet (실제로는 이렇게 보여요 문장) + p6deep
old = 'function tsGet(n){try{\n var i=MR_GRP.indexOf(mzGrp()),D=(P6DEEP[n]||[])[i];if(i<0||!D)return null;\n'
assert s.count(old) == 1
new = ('function loveRowKey(){try{var k=(typeof je!=="undefined"&&je&&je.stk)?String(je.stk):"";if(k==="married")return "기혼";if(k==="date"||k==="wed")return "연애 중";if(k==="back")return "이별·재회";if(!k){var i=(typeof loveStaIdx==="function")?loveStaIdx():-1;if(i===7)return "기혼";if(i===2||i===4||i===5)return "연애 중";if(i===3)return "이별·재회";}}catch(e){}return "";}\n'
       'function pjLoveRow2(n,i){try{if(n!=="love")return null;var lk=loveRowKey();if(!lk)return null;if(typeof PJ_LOVE_ROW2==="undefined")return null;var a=PJ_LOVE_ROW2[lk];return (a&&a[i])?a[i]:null;}catch(e){return null;}}\n'
       'function tsGet(n){try{\n var i=MR_GRP.indexOf(mzGrp()),D=(P6DEEP[n]||[])[i];if(i<0||!D)return null;\n var _r2=pjLoveRow2(n,i);if(_r2){D=D.slice();D[1]=_r2;}\n')
rep(old, new, 'B2 tsGet love_row2_by_status')

old = 'function p6deep(n,k){const D=(P6DEEP[n]||P6DEEP.love)[k]||P6DEEP[n][0];return D.map((t,i)=>`<div class="p6s"><h4>${P6H[n][i]}</h4><p>${t}</p></div>`).join("")}'
assert s.count(old) == 1
new = 'function p6deep(n,k){let D=(P6DEEP[n]||P6DEEP.love)[k]||P6DEEP[n][0];if(typeof pjLoveRow2==="function"){var _r2=pjLoveRow2(n,k);if(_r2){D=D.slice();D[1]=_r2;}}return D.map((t,i)=>`<div class="p6s"><h4>${P6H[n][i]}</h4><p>${t}</p></div>`).join("")}'
rep(old, new, 'B2 p6deep love_row2_by_status')

# ============ B3) 결제 링크 ?draft=<풀이번호> 자동 부착 ============
old = 'function payGo(u){var w=null;try{w=window.open(u,"_blank")}catch(e){}if(w){try{w.opener=null}catch(e){}}else location.href=u}'
assert s.count(old) == 1
new = ('/* 2026-12-27 bundle_conv_v1 — 이번 풀이 번호를 결제 링크에 ?draft=<번호> 로 자동 부착(이미 있으면 그대로) */\n'
       'function pjDraftJoin(u){try{if(!u||/[?&]draft=/.test(u))return u;var c=(window.__pjDraftCode&&/^[A-Z0-9]{8}$/.test(window.__pjDraftCode))?window.__pjDraftCode:"";if(!c)return u;return u+(u.indexOf("?")>=0?"&":"?")+"draft="+encodeURIComponent(c);}catch(e){return u}}\n'
       'function payGo(u){u=pjDraftJoin(u);var w=null;try{w=window.open(u,"_blank")}catch(e){}if(w){try{w.opener=null}catch(e){}}else location.href=u}')
rep(old, new, 'B3 pjDraftJoin + payGo')

old = '''if(/^[A-Z0-9]{8}$/.test(code)){
    ST.code=code; CODE.textContent=code; setView("ok");'''
assert s.count(old) == 1
new = '''if(/^[A-Z0-9]{8}$/.test(code)){
    ST.code=code; window.__pjDraftCode=code; CODE.textContent=code; setView("ok");'''
rep(old, new, 'B3 set window.__pjDraftCode')

old = 'ST.url=url; ST.payload=payload; ST.code=""; ST.busy=false;'
assert s.count(old) == 1
new = 'ST.url=url; ST.payload=payload; ST.code=""; window.__pjDraftCode=""; ST.busy=false;'
rep(old, new, 'B3 reset __pjDraftCode on openSheet')

old = '''function goUrl(){
  var u=ST.url; if(!u)return;'''
assert s.count(old) == 1
new = '''function goUrl(){
  var u=ST.url; if(!u)return;
  if(ST.code)u=u+(u.indexOf("?")>=0?"&":"?")+"draft="+encodeURIComponent(ST.code);'''
rep(old, new, 'B3 goUrl ?draft append')

out = B / 'build' / 'index.html'
out.write_text(s, encoding='utf-8')
print('base md5', orig_md5)
print('new  md5', hashlib.md5(s.encode('utf-8')).hexdigest(), 'bytes', len(s.encode('utf-8')))
print('changes:', len(changes))
for c in changes:
    print(' -', c)
print('U+FFFD', s.count('\ufffd'))
