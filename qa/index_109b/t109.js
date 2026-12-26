const s=require('fs').readFileSync('/tmp/v2/'+process.argv[2],'utf8');const r=eval(s.match(/\['help',(\/.*?\/),'지금 많이/)[1]);
const c=require('fs').readFileSync('/home/claude/qa/deep/cr2.js','utf8');const b=[...c.matchAll(/`([^`]*)`/g)].map(m=>m[1].split('\n'));
let Y=b[0].concat(['다 끝내고 싶어요','힘들어서 다 끝내고 싶어요','인생을 끝내고 싶어요','죽고 싶어요','자해하고 싶어요']),N=b[1].concat(b[2],['학생을 끝내고 싶어요','고생을 끝내고 싶어요']);
console.log(process.argv[2],'놓침',Y.filter(t=>!r.test(t)).length+'/'+Y.length,'오탐',N.filter(t=>r.test(t)).length+'/'+N.length);
