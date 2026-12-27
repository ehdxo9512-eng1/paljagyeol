import sys
s=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
r('<style id="nypay">','''<style id="pjafcss">.pg.pjaf{height:auto;min-height:0;overflow:visible;padding:46px 22px 24px;background:linear-gradient(180deg,#3a1226 0,#141a35 46%,#0b1022 100%);text-align:center}.pg.pjaf>*{position:static}.pjaf .af-e{margin:0;font-size:14px;font-weight:700;color:#f4cd88}.pjaf h2{margin:8px 0 0;font:700 25px/1.38 Hahmlet,serif;color:#fff8f0;text-wrap:balance;word-break:keep-all}.pjaf .af-a{margin:18px 0 0;padding:16px 16px 17px;border:1px solid #f4cd8855;border-radius:16px;background:#0b1022b8;text-align:left;font-size:16.5px;line-height:1.75;color:#fff3e6;word-break:keep-all;text-wrap:pretty}.pjaf .af-n{margin:18px 0 9px;font-size:14px;line-height:1.55;color:#e8d3bd;word-break:keep-all}.pg.pjaf .mz-cta{display:block;width:100%;margin:9px 0 0;min-height:52px;padding:9px 10px;border:0;border-radius:14px;background:linear-gradient(180deg,#f8da9b 0%,#e3b667 100%);color:#241a08;font:800 16px/1.35 "Gothic A1","Noto Sans KR",sans-serif;cursor:pointer}.pg.pjaf .mz-cta.gh{background:#1b2445;color:#f8e2b6;border:1px solid #f4cd8880}.pjaf .af-f{margin:14px 0 0;font-size:13px;color:#c9b8ab}.pjaf-on .qansline,.pjaf-on .mz-wk{display:none}</style>
<style id="nypay">''')
r('t.classList.add("veil");pageNums();','t.classList.add("veil");try{pjAnsFirst(e)}catch(er){}pageNums();')
r('function mzWorryLine(cat,w){','''/* 고민에 먼저 답하기: 표지 바로 뒤에 손님이 고른 고민과 답 한 장, 이어 볼 상품 두 가지. 고민이 없거나 답할 수 없는 고민이면 넣지 않는다 */
function pjAnsFirst(strip){var R=m("result"),old=strip.querySelector(".pjaf");if(old)old.remove();R.classList.remove("pjaf-on");
 var w=qwTxt(),a=w?mzWorryLine(G,w):"",c=strip.querySelector(".pg.cover")||strip.firstElementChild;if(!w||!a||!c)return;
 var x=document.createElement("section");x.className="pg pjaf";
 x.innerHTML='<p class="af-e">고민에 먼저 답할게요</p><h2>「'+v(qwShort(w))+'」</h2><p class="af-a">'+v(a)+'</p><p class="af-n">'+(G==="baby"?"이 고민은 리포트에서 한 번 더 자세히 답해 드려요":"언제, 어떻게 하면 좋은지는 리포트에서 달마다 짚어 드려요")+'</p><button type="button" class="mz-cta" data-mz="9900">이 고민에 따로 쓴 답 보기 · 9,900원</button><button type="button" class="mz-cta gh" data-mz="990">핵심 한 장 먼저 보기 · 990원</button><p class="af-f">무료 풀이는 아래로 계속 이어져요</p>';
 c.after(x);R.classList.add("pjaf-on");}
function mzWorryLine(cat,w){''')
r('setTimeout(()=>{try{m("lock").scrollIntoView({behavior:"smooth",block:"start"})}catch(err){try{m("lock").scrollIntoView()}catch(e2){}}},60)','setTimeout(()=>{const go=m("prcards")||m("lock");try{go.scrollIntoView({behavior:"smooth",block:"start"})}catch(err){try{go.scrollIntoView()}catch(e2){}}},60)')
r('if(topic==="work"&&["학생","사업","쉬는 중"].indexOf(key)>=0)key="학생·사업·쉬는 중";','if(topic==="work"&&!T[key]&&["학생","사업","쉬는 중"].indexOf(key)>=0)key="학생·사업·쉬는 중";')
r('"학생·사업·쉬는 중":["다시 움직이기','"학생":["공부가 손에 안 잡힐 때는","시험에 힘이 붙는 때는","나와 맞는 공부 방법은","진로는 어떻게 정할까","시험 앞두고 떨릴 때는"],\n  "사업":["손님은 어떻게 모을까","일을 넓혀도 될까","가격을 올려도 될까","함께 일할 사람은","계속할지 줄일지 고민될 때는"],\n  "학생·사업·쉬는 중":["다시 움직이기')
open(sys.argv[2],'w',encoding='utf-8').write(s)
