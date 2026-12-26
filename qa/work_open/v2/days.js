/* 좋은 날 다섯과 피할 날. DAYS.make(topic,q,{from:'2027-11-08',to:'2027-12-06',today:'2026-12-25'}) -> {title,days:[...],avoid:[...],why}
   DAYS.html(topic,q,opt,번호,전체) -> 390×693 한 쪽. 날마다 그날 일진과 내 사주가 만나는 모양으로만 글을 써요. topic: work, love, baby */
var DAYS=(function(){var D=typeof DEEP!=='undefined'?DEEP:require('./core.js'),PG=typeof PAGE!=='undefined'?PAGE:require('./page.js');
 var ST='甲乙丙丁戊己庚辛壬癸',ZH='子丑寅卯辰巳午未申酉戌亥',W='일월화수목금토',GO=['비견','겁재','식신','상관','편재','정재','편관','정관','편인','정인'];
 function T(s){var o={};s.trim().split('\n').forEach(function(l,i){o[GO[i]]=l.trim().split('|')});return o}
 var X={work:T(`
 내 뜻이 또렷해져요|맡고 싶은 자리 바로 말하기
 겨루는 힘이 붙어요|남과 다른 점 하나를 앞세우기
 솜씨가 드러나요|만든 것, 해낸 것을 꺼내 보이기
 말에 힘이 실려요|발표와 제안을 이날로 잡기
 바깥일이 열려요|새 회사, 새 거래처에 연락하기
 셈이 잘 맞아요|연봉과 조건 이야기 꺼내기
 어려운 자리에서 강해져요|까다로운 발표와 시연 하기
 자리와 직함이 가까워져요|지원서 내기, 서류 매듭짓기
 남이 못 본 것을 봐요|깊이 묻는 시험과 상담 하기
 윗사람의 도움이 닿아요|추천과 소개 부탁하기`),
 love:T(`
 친구처럼 편해져요|여럿이 만나는 자리에 함께 가기
 눈길 끄는 사람이 또 있어요|먼저 둘만의 약속 잡기
 말투가 부드러워져요|맛있는 밥 한 끼 먹기
 웃기는 말이 술술 나와요|좋아하는 마음 꺼내 보기
 밖에서 분위기가 살아나요|안 가 본 곳으로 나가기
 꾸준한 마음이 전해져요|다음 약속까지 정해 두기
 끌림이 세지는 날이에요|짧게 만나고 여운 남기기
 반듯한 모습이 좋게 보여요|소개받기, 첫 만남 갖기
 속마음이 궁금해져요|조용한 곳에서 오래 이야기하기
 챙김을 주고받아요|상대가 고른 곳을 따라가기`),
 baby:T(`
 둘의 마음이 같은 쪽을 봐요|집안일 나누고 같이 쉬기
 남의 말이 크게 들려요|둘만 있는 조용한 곳에 가기
 먹고 웃는 힘이 들어와요|먹고 싶던 것을 함께 먹기
 마음이 말로 나와요|미뤄 둔 이야기를 천천히 나누기
 바깥바람이 기운을 줘요|가까운 곳 나들이하기
 살림이 편안해져요|함께 쓸 돈과 살림 적어 보기
 긴장이 쌓이기 쉬워요|할 일을 하나 덜어 내고 쉬기
 둘의 약속이 편해져요|함께 쉴 때를 달력에 적기
 조용히 있고 싶어져요|한방에서 말없이 함께 쉬기
 돌봄을 받는 날이에요|서로 어깨 주물러 주기`)};
 /* 연애 상황별: couple 만나는 중·부부, rest 헤어져 쉬는 중 */
 X.couple=T(`
 친구처럼 편해져요|친구들과 함께 만나기
 남의 이야기가 끼기 쉬워요|둘만의 시간을 먼저 잡기
 말투가 부드러워져요|맛있는 밥 한 끼 먹기
 웃기는 말이 술술 나와요|고마웠던 일을 말로 꺼내기
 밖에서 분위기가 살아나요|안 가 본 곳으로 나가기
 꾸준한 마음이 전해져요|함께 쓸 돈과 계획 이야기하기
 끌림도 긴장도 세져요|짧게 만나고 여운 남기기
 서로를 짝으로 여겨요|앞날 이야기 꺼내기
 속마음이 궁금해져요|조용한 곳에서 오래 이야기하기
 챙김을 주고받아요|상대가 고른 곳을 따라가기`);
 X.rest=T(`
 내 편이 떠오르는 날이에요|오랜 친구에게 털어놓기
 남의 소식에 흔들려요|화면을 덮고 바깥 걷기
 먹고 웃는 힘이 돌아와요|좋아하는 것을 천천히 먹기
 참은 말이 떠올라요|하고 싶던 말을 종이에 적기
 바깥바람이 기운을 줘요|안 가 본 동네 걷기
 생활이 제자리를 찾아요|방을 치우고 일찍 눕기
 그리움이 세지는 날이에요|연락을 참고 몸을 움직이기
 마음의 중심이 서요|오늘 할 일 하나를 끝내기
 혼자 있는 때가 필요해요|조용히 책이나 음악에 기대기
 나를 아끼는 손길이 닿아요|챙겨 주는 사람과 밥 먹기`);
 var ME={비견:'나와 같은 힘',겁재:'겨루는 힘',식신:'만드는 힘',상관:'드러내는 힘',편재:'넓히는 힘',정재:'쌓는 힘',편관:'밀어붙이는 힘',정관:'바로 세우는 힘',편인:'파고드는 힘',정인:'받쳐 주는 힘'};
 var MG={비견:'나란히 서는 힘',겁재:'겨루는 힘',식신:'먹고 만드는 힘',상관:'말하고 드러내는 힘',편재:'밖에서 넓히는 힘',정재:'차곡차곡 쌓는 힘',편관:'밀어붙이는 힘',정관:'바로 세우는 힘',편인:'깊이 파고드는 힘',정인:'받쳐 주는 힘'};
 var K={work:{t:'이날 지원하고 제안하기 좋아요',seat:1,sn:'일터 자리',star:'일의 별',grp:function(){return '관성'},w:{비겁:.3,식상:2,재성:1.4,관성:3,인성:2},av:'큰 답과 약속은 다른 날로 잡아요.'},
  love:{t:'이날 약속 잡아요',seat:2,sn:'배우자 자리',star:'인연의 별',grp:function(q){return q.sex==='m'?'재성':'관성'},w:{비겁:.3,식상:2,재성:1.6,관성:1.6,인성:1.3},av:'서운한 이야기는 다른 날에 꺼내요.'},
  baby:{t:'둘이 쉬기 좋은 날',seat:2,sn:'배우자 자리',star:'편안함의 별',grp:function(){return '식상'},w:{비겁:.8,식상:2.6,재성:1.8,관성:.2,인성:2.6},av:'무리한 약속을 넣지 않고 일찍 쉬어요.'}};
 var GW={甲:'丑未',戊:'丑未',庚:'丑未',乙:'子申',己:'子申',丙:'亥酉',丁:'亥酉',壬:'巳卯',癸:'巳卯',辛:'午寅'};
 function J(c,a,b){var k=D.KO[c].charCodeAt(0)-44032;return D.ko(c)+(k%28?a:b)}
 function U(s){var a=s.split('-');return Date.UTC(+a[0],a[1]-1,+a[2])}
 function pillar(t){var n=((Math.floor(t/864e5)+2440588+49)%60+60)%60;return [ST[n%10],ZH[n%12]]}
 function make(topic,q,o){var k=K[topic],d=q.p[2][0],sb=q.p[k.seat][1],a=U(o.from),z=U(o.to),L=[],AV=[],g0=k.grp(q);if(o.today)a=Math.max(a,U(o.today)+864e5);
  for(var t=a;t<=z;t+=864e5){var p=pillar(t),dt=new Date(t),wd=dt.getUTCDay(),g=D.god(d,p[0]),h=D.god(d,D.main(p[1])),r=D.rel(sb,p[1]),x={t:t,s:p[0],b:p[1],g:g,h:h,y:dt.getUTCFullYear(),m:dt.getUTCMonth()+1,d:dt.getUTCDate(),w:W[wd],r:r};
   if(r.indexOf('충')>=0){AV.push(x);continue}
   var v=(k.w[D.GRP[g]]||0)+(D.GRP[g]===g0?1.2:0)+(k.w[D.GRP[h]]||0)*.6+(r.indexOf('육합')>=0?2.6:r.indexOf('삼합')>=0?2:0)+(GW[d].indexOf(p[1])>=0?1.6:0)-((r.indexOf('형')>=0||r.indexOf('해')>=0)?2.4:0);
   if(topic==='work'&&(wd===0||wd===6))continue;if(topic!=='work'&&(wd===0||wd===6))v+=1;
   if(x.m!==new Date((a+z)/2).getUTCMonth()+1)v-=2;/* 달력에 그리는 달을 먼저 */
   if(D.GRP[g]==='비겁'||(topic==='baby'&&D.GRP[g]==='관성'))v-=1.5;x.v=v;L.push(x)}
  var P=[];while(P.length<5&&L.length){L.forEach(function(x){x.u=x.v;P.forEach(function(y){if(y.g===x.g)x.u-=50;if(y.b===x.b)x.u-=3;if(Math.abs(y.t-x.t)<2*864e5)x.u-=4})});L.sort(function(a,b){return b.u-a.u||a.t-b.t});P.push(L.shift())}
  P.sort(function(a,b){return a.t-b.t});
  P.forEach(function(x){var rr=x.r.indexOf('육합')>=0?J(x.b,'이','가')+' '+k.sn+'와 짝을 이뤄요':x.r.indexOf('삼합')>=0?J(x.b,'이','가')+' '+k.sn+'와 힘을 모아요':GW[d].indexOf(x.b)>=0?J(x.b,'은','는')+' 나를 돕는 귀인 글자예요':x.b===sb?J(x.b,'이','가')+' '+k.sn+'와 같은 글자예요':'아래 '+D.ko(x.b)+'에는 '+ME[x.h]+'('+x.h+')이 있어요';
   var XX=X[topic==='love'&&(o.st==='couple'||o.st==='rest')?o.st:topic];x.head=XX[x.g][0];x.go=XX[x.g][1];x.why=rr});
  var el=null;ST.split('').some(function(c){if(D.GRP[D.god(d,c)]===g0){el=D.EK[D.el(c)];return true}});
  return {title:k.t,days:P,avoid:AV.slice(0,3),seat:sb,why:['내 '+k.star+'은 '+el+' 기운('+g0+'), '+k.sn+'는 '+D.ko(sb)+(D.KO[sb].charCodeAt(0)%28===16?'예요':'이에요'),'그날 글자가 이 둘과 어떻게 만나는지 보고 골랐어요'],av:k.av,sn:k.sn}}
 function cal(R){var o='',M={},all=R.days.concat(R.avoid);R.days.forEach(function(x){M[x.y+'-'+x.m+'-'+x.d]='o'});R.avoid.forEach(function(x){M[x.y+'-'+x.m+'-'+x.d]='x'});
  var c={},f=R.days[0];all.forEach(function(x){var k=x.y*100+x.m;c[k]=(c[k]||0)+1});var f0=Object.keys(c).sort(function(a,b){return c[b]-c[a]||a-b})[0],y=Math.floor(f0/100),m=f0%100;
  var s=new Date(Date.UTC(y,m-1,1)).getUTCDay(),n=new Date(Date.UTC(y,m,0)).getUTCDate();
  for(var i=0;i<7;i++)o+='<i>'+W[i]+'</i>';for(i=0;i<s;i++)o+='<b></b>';for(i=1;i<=n;i++)o+='<b class="'+(M[y+'-'+m+'-'+i]||'')+'">'+i+'</b>';
  return '<div class="dy-c'+((o.match(/<b/g)||[]).length>35?' dy6':'')+'"><p>'+y+'년 '+m+'월<u><s class="o"></s>좋은 날<s class="x"></s>피할 날</u></p><div>'+o+'</div></div>'}
 function md(x){return x.m+'월 '+x.d+'일('+x.w+')'}
 function html(topic,q,o,i,n){var R=make(topic,q,o),k=K[topic],nw=function(t){return t.replace(/([甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥]\([가-힣]\)[가-힣]{0,2}[,.]?)/g,'<span class="nw">$1</span>')};
  return '<section class="dp dpg dy">'+(i?'<span class="pn">'+i+' / '+n+'</span>':'')+'<h2>'+k.t+'</h2><div class="wy"><b>사주에서 본 근거</b>'+R.why.map(function(w){return '<p>'+nw(w)+'.</p>'}).join('')+'</div>'+cal(R)
   +'<div class="bd">'+R.days.map(function(x){return '<div class="dy-r"><div class="dy-g"><b>'+x.s+x.b+'</b><i>'+D.KO[x.s]+D.KO[x.b]+'일</i></div><div><b>'+md(x)+' <em>'+MG[x.g]+'</em><u>'+x.s+' '+x.g+'</u></b><p>'+nw(x.why)+'</p><p class="dy-go">'+x.head+'. '+x.go+'</p></div></div>'}).join('')+'</div>'
   +(R.avoid.length?'<div class="hd"><b>피할 날</b> '+nw(R.avoid.map(md).join(', ')+'. '+J(R.avoid[0].b,'이','가')+' 내 '+k.sn+' '+J(R.seat,'과','와')+' 부딪쳐요(충). '+k.av)+'</div>':'')+'</section>'}
 var css='.dp.dy{gap:6px;padding-top:15px;padding-bottom:12px}.dy-c.dy6 b{height:15px!important;line-height:15px!important;font-size:11.4px}.dy-c.dy6 b.o,.dy-c.dy6 b.x{width:22px;height:14px!important;line-height:14px!important;border-radius:7px}.dp.dy h2{font-size:21px;color:#fff;letter-spacing:-.4px}.dp.dy .wy{font-size:12.2px;line-height:1.45;padding-top:5px;padding-bottom:5px}.dy-c{padding:4px 12px 3px;border:1px solid #ffffff1f;border-radius:12px;background:#0a0f2a}.dy-c p{display:flex;justify-content:space-between;align-items:center;font:700 13px/1.3 "Gowun Batang","Noto Serif CJK KR",serif;color:#f4cd88;padding:0 4px}.dy-c div{display:grid;grid-template-columns:repeat(7,1fr);text-align:center}.dy-c i{font-style:normal;font-size:10px;line-height:14px;color:#98a0c8}.dy-c b{font-weight:400;font-size:12px;line-height:18px;height:18px;color:#d7dbf0}.dy-c b.o,.dy-c b.x{width:18px;margin:0 auto!important;border-radius:50%;font-weight:700}.dy-c b.o{background:#f4cd88;color:#1a1408}.dy-c b.x{background:#8f3a48;color:#fff}.dy-c u{display:flex;justify-content:center;align-items:center;text-decoration:none;font-size:10.5px;color:#c3c8e2;font-family:"NanumSquareRound","Noto Sans CJK KR",sans-serif;font-weight:400}.dy-c s{width:9px;height:9px;border-radius:50%;background:#f4cd88;margin:0 5px 0 12px}.dy-c s.x{background:#8f3a48}.dp.dy .bd{gap:0;justify-content:space-between;display:flex;flex-direction:column}.dy-r{display:grid;grid-template-columns:44px 1fr;gap:11px;align-items:center;padding:3px 0;border-top:1px solid #ffffff17}.dy-r:first-child{border-top:0}.dy-g{height:42px;border:1px solid #f4cd8877;border-radius:10px;background:#2a2036;text-align:center}.dy-g b{display:block;font:700 16px/24px "Noto Serif CJK KR",serif;color:#ffe3a6}.dy-g i{display:block;font-style:normal;font-size:10px;line-height:13px;color:#d9cfe0}.dy-r>div>b{font-size:13.4px;line-height:1.4;color:#f4cd88}.dy-r em{font-style:normal;color:#fff}.dy-r u{display:inline-block;margin-left:6px;padding:0 6px;border-radius:6px;background:#f4cd8826;text-decoration:none;font-size:10.5px;line-height:14px;color:#ffe3a6;font-weight:400}.dy-r p{font-size:12.2px;line-height:1.42;color:#c9d0f0}.dy-r .dy-go{color:#fff;font-weight:700;font-size:12.8px}.dp.dy .hd{background:#4a2230;border-color:#e58f8666;color:#fff;font-size:12.4px;line-height:1.5}.dp.dy .hd b{display:inline;margin-right:5px;color:#ffc3bb}';
 return {make:make,html:html,css:css}})();
if(typeof module!=='undefined')module.exports=DAYS;
