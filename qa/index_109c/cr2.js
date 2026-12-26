const A=require('./answer.js');const Y=`빚 독촉에 없어지고 싶어요
이별하고 난 뒤에 없어지고 싶어요
유산한 뒤로 없어지고 싶어요
직장에서 괴롭힘 때문에 없어지고 싶어요
사기당해서 없어져 버리고 싶어요
출산 후 우울증이 심해서 없어져 버리고 싶어요
돈 때문에 사라지고 싶어요
왕따 당해서 죽고 싶어요
헤어지고 나니 살고 싶지 않아요
시험 떨어지고 살기 싫어요
이혼하고 살기 싫어졌어요
너무 힘들어서 죽고싶다는 생각이 들어요
다 놓고 싶어요
아침에 눈뜨기 싫어요
내가 없어지는 게 나을 것 같아요`.split('\n'),N=`우리 집이 가난해서 위기인데 어떻게 하나요?
빚이 없어졌으면 좋겠어요
시댁에서 살기 싫어요
돈이 없어져 버렸어요
이 동네에서 살기 싫어요
친구 사이가 없어질까 봐 걱정돼요
남편이랑 살기 싫어요
이 회사가 없어졌으면 좋겠어요
여드름이 없어졌으면 좋겠어요
야근을 끝내고 싶어요`.split('\n');
for(const t of Y)if(!A.crisis(t))console.log('놓침',t);for(const t of N)if(A.crisis(t))console.log('오탐',t)
const r=eval(require('fs').readFileSync('/tmp/o/crisis_regex.txt','utf8').trim().replace(/;$/,''));for(const t of Y)if(!r.test(t))console.log('사이트 놓침',t);for(const t of N)if(r.test(t))console.log('사이트 오탐',t)
for(const t of `시어머니 모시고 살기 싫어요
남편하고 살기 싫어요
집이 좁아서 살기 싫어요
혼자 살고 싶지 않아요
시댁 근처에 살고 싶지 않아요
월급이 떨어지고 있어요
머리카락이 없어지는 것 같아요
친구가 저만 놓고 갔어요
살기 좋은 동네가 어디예요
돈 걱정 없이 살고 싶어요
눈물이 나고 힘들어요
정말 살고 싶은 집이 있어요
일을 다 끝내고 싶어요`.split('\n')){if(A.crisis(t))console.log('오탐',t);if(r.test(t))console.log('사이트 오탐',t)}
for(const [i,t,a] of require('./q500.json'))if(r.test(a))console.log('109:',i,a)
for(const t of ['다 끝내고 싶어요','힘들어서 다 끝내고 싶어요','이제 모두 끝내고 싶어요','인생을 끝내고 싶어요','모든 걸 끝내고 싶어요'])if(!A.crisis(t)||!r.test(t))console.log('놓침',t);for(const t of ['학생을 끝내고 싶어요','고생을 끝내고 싶어요'])if(A.crisis(t))console.log('오탐',t)
