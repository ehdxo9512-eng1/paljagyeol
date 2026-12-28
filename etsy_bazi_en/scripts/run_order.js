const fs = require('fs');
const path = require('path');
const HERE = __dirname;
eval(fs.readFileSync(path.join(HERE, '_engine_calc.js'), 'utf8'));
eval(fs.readFileSync(path.join(HERE, '_nyday.js'), 'utf8'));

const mod = (a,n)=>((a%n)+n)%n;
const BE=[4,2,0,0,2,1,1,2,3,3,2,4];
function rel(a,b){return 6===mod(a-b,12)?"clash":(a+b)%12==1?"pair":a!==b&&a%4===b%4?"trine":a!==b&&[[2,5,8],[1,10,7],[0,3]].some(x=>x.includes(a)&&x.includes(b))?"rub":"";}
function months2027(ch){
  const l=mod(2027-4,10);
  return [...Array(12).keys()].map(n=>{
    const s=mod(l%5*2+2+n,10), b=(n+2)%12;
    const t=MJ_term(mod(315+30*n,360), Date.UTC(2027,1,4)+30.44*n*864e5);
    const r=rel(b, ch.DB);
    let h=3; const help=ch.help;
    if((s>>1)===help) h++;
    if(BE[b]===help) h++;
    if(2===mod(help-(s>>1),5)) h--;
    if(2===mod(help-BE[b],5)) h--;
    if(r==='clash'||r==='rub') h--; else if(r) h++;
    return {n, s, b, from:t, r, v:Math.max(1,Math.min(5,h)), g:MJ_wolI(ch.D,s)};
  });
}
const A = {};
for (let i=2;i<process.argv.length;i++){ const m=process.argv[i].match(/^--([a-z]+)=(.*)$/); if(m) A[m[1]]=m[2]; }
const y=+A.y, mo=+A.m, d=+A.d, h=A.h!==undefined?+A.h:12, mi=A.mi!==undefined?+A.mi:0;
const unknown = A.unknown==='1' || A.time==='unknown';
const ch = MJ_chart({y,m:mo,d,h,mi,tz:A.tz||'Asia/Seoul',lon:A.lon!==undefined?+A.lon:126.978, male:A.male!=='0', unknown});
ch.i60 = (()=>{for(let k=0;k<60;k++) if(k%10===ch.D && k%12===ch.DB) return k;})();
const ms = months2027(ch);
const G=['비견','겁재','식신','상관','편재','정재','편관','정관','편인','정인'];
const out = ms.map(m=>{
  const d1=new Date(m.from+324e5), d2=new Date((m.n<11?ms[m.n+1].from:MJ_term(315,Date.UTC(2028,1,4)))+324e5-864e5);
  return {i:m.n, gz: MJ_S[m.s]+MJ_B[m.b], stem:MJ_S[m.s], branch:MJ_B[m.b], ss:G[MJ_god(ch.D,m.s)],
    v:m.v, r:m.r,
    from: d1.toISOString().slice(0,10), to: d2.toISOString().slice(0,10),
    fromMs: m.from, toMs: (m.n<11?ms[m.n+1].from:MJ_term(315,Date.UTC(2028,1,4)))
  };
});
// best / care
let best=-1, care=-1, goodDays=[], badDays=[];
if(out.length){
  function bonus(x){return x.r==='pair'?2:(x.r==='trine'?1:((x.r==='clash'||x.r==='rub')?-1:0));}
  const order=out.map((_,i)=>i).sort((a,b)=> (out[b].v-out[a].v)||(bonus(out[b])-bonus(out[a]))||(a-b));
  best=order[0];
  const w={clash:0,rub:1,trine:3,pair:4};
  const careOrder=out.map((_,i)=>i).filter(i=>i!==best).sort((a,b)=>(out[a].v-out[b].v)||(((w[out[a].r]??2))-((w[out[b].r]??2)))||(a-b));
  care=careOrder[0];
  goodDays = NYDAY(ch.D, ch.DB, {from: out[best].fromMs, to: out[best].toMs}, true).map(x=>({d:x.d,z:x.z,k:x.k,h:x.h,go:x.go,p:x.p}));
  badDays = NYDAY(ch.D, ch.DB, {from: out[care].fromMs, to: out[care].toMs}, false).map(x=>({d:x.d,z:x.z,k:x.k,go:x.go,p:x.p}));
}
const name = (A.name||'Sample').slice(0,24);
console.log(JSON.stringify({name, y, m:mo, d, h, mi, unknown, tz:A.tz||'Asia/Seoul', lon:A.lon!==undefined?+A.lon:126.978, male:A.male!=='0', chart:{P:ch.P,D:ch.D,DB:ch.DB,n:ch.n,nh:ch.nh,g:ch.g,ratio:ch.ratio,str:ch.str,help:ch.help,hui:ch.hui,gi:ch.gi,yongWhy:ch.yongWhy,johuLine:ch.johuLine,gyeok:ch.gyeok,wols:ch.wols,sinsal:ch.sinsal,rels:ch.rels,luck:ch.luck,st:ch.st}, months:out, best, care, goodDays, badDays}, null, 1));
