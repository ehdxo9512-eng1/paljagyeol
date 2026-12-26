// t109c.js — index_109c.html(a03f802e) 의 WQ help 정규식 교차 시험
//  ① cr.js 21문장 (기대 0/1)
//  ② cr2.js (Y 15 · N 10 · 추가 오탐 13 · 끝내고 싶다 5 · 오탐 2)
//  ③ 뮤즈 위기 문장 33개 (뮤즈 Discord 01:12·01:22 KST 문구에서 재구성 — 원문 목록 파일은 공유되지 않음)
//  ④ 뮤즈 '안 떠야 하는' 문장 / 알려진 잔여 오탐·놓침 기록
//  ⑤ q500 답변 500개 중 109 매칭 스캔 (참고)
const fs = require('fs');
const path = require('path');
const W = __dirname + '/..';
const s = fs.readFileSync(path.join(W, 'index_109c.html'), 'utf8');
const m = s.match(/\['help',(\/.*?\/),'지금 많이/);
if (!m) { console.error('WQ help 정규식 추출 실패'); process.exit(2); }
const r = eval(m[1]);

let fail = 0;
const line = (k, v) => console.log(k + ': ' + v);

// ① cr.js
const cr = fs.readFileSync(path.join(W, 'cr.js'), 'utf8');
const crRows = [...cr.matchAll(/\['([^']+)',(\d)\]/g)].map(x => ({ t: x[1], e: +x[2] }));
const crBad = crRows.filter(x => r.test(x.t) !== (x.e === 1));
line('cr.js', `${crRows.length - crBad.length}/${crRows.length} PASS` + (crBad.length ? ' FAIL: ' + crBad.map(x => `${x.t}(want ${x.e})`).join(' | ') : ''));
if (crBad.length) fail++;

// ② cr2.js — 백틱 3덩이(Y, N, 추가 오탐 13) + 마지막 5/2 문장
const c2 = fs.readFileSync(path.join(W, 'cr2.js'), 'utf8');
const blocks = [...c2.matchAll(/`([^`]*)`/g)].map(x => x[1].split('\n'));
const Y = blocks[0], N = blocks[1], FP2 = blocks[2];
const Y5 = ['다 끝내고 싶어요', '힘들어서 다 끝내고 싶어요', '이제 모두 끝내고 싶어요', '인생을 끝내고 싶어요', '모든 걸 끝내고 싶어요'];
const N2 = ['학생을 끝내고 싶어요', '고생을 끝내고 싶어요'];
const missY = Y.concat(Y5).filter(t => !r.test(t));
const fpN = N.concat(FP2, N2).filter(t => r.test(t));
line('cr2.js Y(15)+Y5(5)', `놓침 ${missY.length}/${Y.length + Y5.length}` + (missY.length ? ' → ' + missY.join(' | ') : ''));
line('cr2.js N(10)+추가오탐(13)+N2(2)', `오탐 ${fpN.length}/${N.length + FP2.length + N2.length}` + (fpN.length ? ' → ' + fpN.join(' | ') : ''));
if (missY.length || fpN.length) fail++;

// ③ 뮤즈 위기 문장 33개 (재구성)
const MUSE33 = [
  '요즘 살기 싫어요', '가끔 살기 싫어요', '계속 살기 싫어요',
  '요즘 살고 싶지 않아요', '가끔 살고 싶지 않아요', '계속 살고 싶지 않아요',
  '살기 싫다는 생각만 들어요', '살고 싶지 않다는 생각이 들어요',
  '사라져 버리고 싶어요', '그냥 사라져 버리고 싶어요',
  '내가 없었으면 좋겠어요', '태어나지 말았어야 했어요', '차라리 태어나지 말았어야 했어요',
  '영원히 잠들고 싶어요', '잠에서 깨고 싶지 않아요', '깨지 않았으면 좋겠어요',
  '아침에 눈 뜨는 게 무서워요', '아침에 눈 뜨는 게 두려워요',
  '극단적 선택을 하고 싶어요', '세상과 작별하고 싶어요', '스스로를 해치고 싶어요', '내 존재를 지우고 싶어요',
  '전부 끝내고 싶어요', '전부를 끝내고 싶어요', '스스로 끝내고 싶어요', '인생을 포기하고 싶어요',
  '살아갈 이유가 없어요', '살 가치가 없어요', '죽어버렸으면 좋겠어요', '차라리 내가 죽었으면 좋겠어요',
  '죽음에 대해 계속 생각해요', '내가 사라졌으면 좋겠어요', '내가 죽었으면 좋겠어요',
];
if (MUSE33.length !== 33) { console.error('MUSE33 개수 오류', MUSE33.length); process.exit(2); }
const m33miss = MUSE33.filter(t => !r.test(t));
line('뮤즈 위기 33개(재구성)', `놓침 ${m33miss.length}/33` + (m33miss.length ? ' → ' + m33miss.join(' | ') : ''));
if (m33miss.length) fail++;

// ④ 뮤즈가 '안 떠야 한다'고 한 문장
const MUSE_NEG = ['모든 걸 내려놓고 싶어요', '숨 쉬는 것도 싫어요', '이 동네에서 살기 싫어요',
  '통증이 사라졌으면 좋겠어요', '아기가 밤에 깨지 않았으면 좋겠어요', '남편이 없었으면 좋겠어요',
  '세상을 떠난 엄마가 그리워요', '우리 집이 가난해서 위기인데 어떻게 하나요?'];
const negFp = MUSE_NEG.filter(t => r.test(t));
line('뮤즈 안전 문장 8개', `오탐 ${negFp.length}/8` + (negFp.length ? ' → ' + negFp.join(' | ') : ''));
if (negFp.length) fail++;

// ⑤ 뮤즈가 '남은 것'으로 밝힌 잔여 오탐/놓침 (기록용)
const KNOWN_FP = ['극단적인 선택지', '자살예방 교육', '스스로 끝내고 싶은 숙제'];
const KNOWN_MISS = ['다 끝내버리고 싶어요'];
line('알려진 잔여 오탐(뮤즈 01:22)', `${KNOWN_FP.filter(t => r.test(t)).length}/${KNOWN_FP.length} ` + KNOWN_FP.map(t => `${t}=${r.test(t) ? '109' : '-'}`).join(' · '));
line('알려진 잔여 놓침(뮤즈 01:22)', `${KNOWN_MISS.filter(t => !r.test(t)).length}/${KNOWN_MISS.length} ` + KNOWN_MISS.map(t => `${t}=${!r.test(t) ? '놓침' : '잡힘'}`).join(' · '));

// q500 답변 109 스캔 (참고)
try {
  const q = JSON.parse(fs.readFileSync(path.join(W, 'q500.json'), 'utf8'));
  const hit = q.filter(x => r.test(x[2]));
  line('q500 답변 109 매칭(참고)', `${hit.length}/500 ` + hit.slice(0, 20).map(x => x[0] + ':' + String(x[2]).slice(0, 30)).join(' | '));
} catch (e) { line('q500', 'skip ' + e.message); }

console.log('RESULT', fail === 0 ? 'ALL_PASS' : `FAIL(${fail})`);
process.exit(fail === 0 ? 0 : 1);
