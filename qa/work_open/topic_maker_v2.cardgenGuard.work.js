function cardgenGuard(strip){
 const errs=[]; const warns=[]; const cl4=s=>String(s||'').replace(/[\s.,·"'“”‘’?!()~]/g,''); const dice4=(a,b)=>{ if(a.length<2||b.length<2) return 0; const m=new Map(); for(let i=0;i<a.length-1;i++){ const g=a.slice(i,i+2); m.set(g,(m.get(g)||0)+1); } let hit=0; for(let i=0;i<b.length-1;i++){ const g=b.slice(i,i+2); const c=m.get(g)||0; if(c>0){ hit++; m.set(g,c-1); } } return 2*hit/(a.length+b.length-2); };
 const zoom=(strip.getBoundingClientRect().width/(strip.offsetWidth||1))||1;
 const norm=s=>String(s||'').replace(/\s+/g,' ').trim();
 const pgs=[...strip.children].filter(p=>p.classList&&p.classList.contains('pg'));
 if(!pgs.length) errs.push('쪽 없음');
 const badTxt=(who,txt)=>{
  const mB=txt.match(/[{}]/); if(mB) errs.push(`${who}: 중괄호 "${txt.slice(Math.max(0,mB.index-10),mB.index+12)}"`);
  if(/(^|[^A-Za-z])undefined([^A-Za-z]|$)/.test(txt)) errs.push(`${who}: undefined`);
  if(/(^|[^A-Za-z])NaN([^A-Za-z]|$)/.test(txt)) errs.push(`${who}: NaN`);
  if(/(^|[^A-Za-z])null([^A-Za-z]|$)/.test(txt)) errs.push(`${who}: null`);
 };
 pgs.forEach((p,pi)=>{
  const root=p.classList.contains('card')?(p.classList.contains('qq')?p.querySelector(':scope>.qcard'):p):p;
  if(!root){ errs.push(`${pi+1}쪽: 내용 없음`); return; }
  const all=norm(root.textContent||'');
  if(!all) errs.push(`${pi+1}쪽: 빈 쪽`);
  badTxt(`${pi+1}쪽`, all);
  if(p.classList.contains('fivechart')&&p.scrollHeight>p.clientHeight+1) errs.push(`${pi+1}쪽: 내용 넘침 ${p.scrollHeight}>${p.clientHeight}`);
  if(!p.classList.contains('card')) return;
  const cs=[...root.querySelectorAll('.fill > .c')];
  if(!cs.length) errs.push(`${pi+1}쪽: 빈 카드(카드 0장)`);
  cs.forEach((c,ci)=>{
   const em=norm((c.querySelector('em')||{}).textContent||''), b=norm((c.querySelector('b')||{}).textContent||''), pp=norm((c.querySelector('p')||{}).textContent||'');
   if(!em) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 라벨 빈칸`);
   if(!b) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 굵은 줄 빈칸`);
   if(!b&&!pp) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 빈 카드`);
   if(b&&/^[{}·\s.-]+$/.test(b)) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 내용 없는 카드`);
   /* v4(뮤즈 5·클로드 확정): 카드 제목(결론)과 '이렇게 해요'(오늘 할 행동)가 같은 글이면 빌드 중단 */
   const hw4=norm((c.querySelector('.howx span')||{}).textContent||'');
   if(b&&hw4){ const cb4=cl4(b), ch4=cl4(hw4); if((cb4.length>=6&&cb4===ch4)||dice4(cb4,ch4)>=0.8) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 제목과 이렇게 해요가 같은 글`); }
   /* REPORT8 1: 카드마다 scrollHeight > clientHeight 이거나 아래 안쪽 여백이 8px보다 작으면 중단 */
   if(c.scrollHeight>c.clientHeight+1) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 내용 넘침 (${c.scrollHeight}>${c.clientHeight})`);
   const innerEl=c.children[1]; if(innerEl){ const padGap=(c.getBoundingClientRect().bottom-innerEl.getBoundingClientRect().bottom)/zoom; if(padGap<1.5) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 아래 안쪽 여백 ${padGap.toFixed(1)}px < 1.5px`); }
  });
  for(let ci3=0; ci3+1<cs.length; ci3++){ if(cs[ci3].getBoundingClientRect().bottom > cs[ci3+1].getBoundingClientRect().top+0.6) errs.push(`${pi+1}쪽: 카드 겹침`); }
  const isSad=p.classList.contains('sad');
  const qb=norm((root.querySelector('.q b')||root.querySelector('.sadim b')||{}).textContent||'');
  if(p.classList.contains('topchart')){ if(root.scrollHeight>root.clientHeight+1) errs.push(`${pi+1}쪽: 내용 넘침 ${root.scrollHeight}>${root.clientHeight}`); } else if(!qb) errs.push(`${pi+1}쪽: 한마디 빈칸`);
  /* v4(클로드 5): 한마디(큰 글)와 첫 카드 굵은 글이 같으면 빌드 중단 */
  if(qb&&cs.length){ const fb4=norm((cs[0].querySelector('b.bd')||cs[0].querySelector('b')||{}).textContent||''); if(fb4&&dice4(cl4(qb),cl4(fb4))>=0.8) errs.push(`${pi+1}쪽: 한마디와 첫 카드 굵은 글이 같은 글`); }
  if(isSad){ const im=root.querySelector('.sadim'); if(!im||im.getBoundingClientRect().height/zoom<168) errs.push(`${pi+1}쪽: 그림 높이 ${im?Math.round(im.getBoundingClientRect().height/zoom):0}px < 172px`); }
  if(p.classList.contains('qq')){
   /* REPORT9: 답 한마디 상자 위·아래 14px 이상 균등, 카드·해 보기/피하기 위·아래 11px 이상 */
   const qEl=root.querySelector('.q');
   if(qEl){ const qr=qEl.getBoundingClientRect(), qem=qEl.querySelector('em'), qbb=qEl.querySelector('b');
    if(qem&&qbb){ const tg=(qem.getBoundingClientRect().top-qr.top)/zoom, bg=(qr.bottom-qbb.getBoundingClientRect().bottom)/zoom;
     if(tg<6||bg<6) errs.push(`${pi+1}쪽: 답 한마디 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 6px`); } }
   cs.forEach((c,ci)=>{ const inner=c.children[1]; if(!inner) return;
    const tg=(inner.getBoundingClientRect().top-c.getBoundingClientRect().top)/zoom, bg=(c.getBoundingClientRect().bottom-inner.getBoundingClientRect().bottom)/zoom;
    if(tg<5||bg<5) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 5px`); else if(tg<11||bg<11) warns.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 11px`); });
   [...root.querySelectorAll('.do > div')].forEach((d,di)=>{ const rg=document.createRange(); rg.selectNodeContents(d);
    const rr=[...rg.getClientRects()].filter(x=>x.width>1&&x.height>1); if(!rr.length) return;
    const tg=(Math.min(...rr.map(x=>x.top))-d.getBoundingClientRect().top)/zoom, bg=(d.getBoundingClientRect().bottom-Math.max(...rr.map(x=>x.bottom)))/zoom;
    if(tg<3.5||bg<3.5) errs.push(`${pi+1}쪽 ${di?'피하기':'해 보기'}: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 3.5px`); else if(tg<11||bg<11) warns.push(`${pi+1}쪽 ${di?'피하기':'해 보기'}: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 11px`); });
  }
  if(!p.classList.contains('qq')&&!isSad){ const qEl=root.querySelector('.q');
   if(qEl){ const qr=qEl.getBoundingClientRect(), qem=qEl.querySelector('em'), qbb=qEl.querySelector('b');
    if(qem&&qbb){ const tg=(qem.getBoundingClientRect().top-qr.top)/zoom, bg=(qr.bottom-qbb.getBoundingClientRect().bottom)/zoom;
     if(tg<6||bg<6) errs.push(`${pi+1}쪽: 한마디 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 6px`); } } }
  const dy=norm((root.querySelector('.do .y')||{}).textContent||''), dn=norm((root.querySelector('.do .n')||{}).textContent||'');
  if(!dy) errs.push(`${pi+1}쪽: 해 보기 빈칸`);
  if(!dn) errs.push(`${pi+1}쪽: 피하기 빈칸`);
  /* v4(클로드 1): 이름표만 있고 내용이 빈 해 보기·피하기·이렇게 해요 칸이면 빌드 중단 */
  const dyT=norm((root.querySelector('.do .y .t')||{}).textContent||''), dnT=norm((root.querySelector('.do .n .t')||{}).textContent||'');
  if(!dyT) errs.push(`${pi+1}쪽: 해 보기 내용 빈칸`);
  if(!dnT) errs.push(`${pi+1}쪽: 피하기 내용 빈칸`);
  root.querySelectorAll('.c .howx').forEach((h,hi)=>{ if(!norm((h.querySelector('span')||{}).textContent||'')) errs.push(`${pi+1}쪽 ${hi+1}번째 이렇게 해요 내용 빈칸`); });
 });
 /* WORK2.md 상황별 금지어 */
 const sitK=(window.__CARDDATA&&window.__CARDDATA.meta&&window.__CARDDATA.meta.sit)||'seek';
 const FORB={seek:[/지금 회사/,/연봉 협상/,/사직/],move:[/첫 출근/,/신입/],job:[/첫 출근/,/신입/],own:[/상사/,/승진/,/사직서/],rest:[/게으름/,/왜 쉬/]};
 pgs.forEach((p,pi)=>{ const t=norm(p.textContent||''); if(/내 질문/.test(t)) return; if(/목차/.test(t)) return; if(/용어 풀이/.test(t)) return; (FORB[sitK]||[]).forEach(re=>{ const m=t.match(re); if(m) errs.push(`${pi+1}쪽: 상황(${sitK}) 금지어 \"${m[0]}\"`); }); });
 if(/참고용/.test(norm(strip.textContent||''))) errs.push('참고용 문구 있음');
 if(/참고/.test(norm(strip.textContent||''))) errs.push('참고 문구 있음');
 if((sitK==='own'||sitK==='rest'||sitK==='job') && /면접/.test(norm(strip.textContent||''))) errs.push('상태('+sitK+')에 안 맞는 면접 문구');
 if(/합격해요|승진해요|이직 성공|승진이 확실|합격할 수/.test(norm(strip.textContent||''))) errs.push('결과를 단정하는 말 있음');
 return {ok:errs.length===0, n:errs.length, errors:errs.slice(0,40), warnings:warns.slice(0,40), nw:warns.length, pages:pgs.length, cardPages:pgs.filter(p=>p.classList&&p.classList.contains('card')).length};
}
