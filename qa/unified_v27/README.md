# unified_v27 통합본 — `babyfix_v3` + `workfix 8종` + 클로드/뮤즈 12:20~12:30 지적 전부 · 150부 전수 검증 (라이브 무변경)

- 기준: `work/paljagyeol/work-open-2026-12-26/build/topic_maker_v2.merged_test.html` (`b97ef18b100408f23534605aac52784f` = babyfix_v3 + workfix 8종)
- 출력: `work/paljagyeol/unified-v27-2026-12-26/build/topic_maker_v2.unified_v27.html` **md5 `4491ad2c9ac2d56fd41f14e575bc2817`** (8,026,576 B)
- 입력: `inputs/answer.js` **0f775dce8b2d7fd64cfff6dee9d818a0** · `inputs/cap.js` **e60e1ce5d552bb9d38d96f87d47dce2d** · `inputs/gate.py` 8판 **ac2205d981023b66c1b43bd8123b16d6**
- 라이브 서버(`49.247.211.241`)·`/opt/paljagyeol/`·`.env`·`ALLOW/HOLD` **무변경** (사본 검증만)

## 적용 9건 (build_unified_v27.py · `unified_v27.diff`)

| # | 지적 | 적용 |
|---|------|------|
| 1 | `answer.js` 0f775dce | `deep_v25/answer.js` 구간 원문 교체 (da9a25a3 → 0f775dce) |
| 2 | `cap.js` e60e1ce5 | `deep_v25/cap.js` 구간 원문 교체 (f2c031f9 → e60e1ce5 · 9쪽 「내 몫은 “제가 했어요”로 말해요」) |
| 3 | 16·34쪽 ✋ 손 그림 깨짐 | CAP `boxes` 템플릿 `👍/✋` → `<span class="em">` + `.c25-g .em{font-family:"Noto Color Emoji",…!important}` (컬러 글꼴 우선) |
| 4 | 15쪽 달 막대 아래 `20262027` | work5 `barMonthsArr` `ys:(i===0?'2026':(i===1?'2027':''))` → `ys:(i===1?'2027':'')` (12월 아래 2026 삭제) |
| 5 | 8쪽 달력 다른 달 날짜 섞임 | `DAYS.cal(R,tp)` 전 주제 `ex`(다른 달) → `<p class="dyn">N월 날짜는 아래에 따로 적었어요</p>` + `.dyn` CSS (babyfix_v2 의 baby 한정 패치를 전 주제로 확대) |
| 6 | work 3쪽 근거 칸 맨 아래 1줄 | `deep_v25/work.js` 한판 `why` 에 `.concat(...)`: own/rest → 「팀장이나 회사라는 말은 거래처, 손님, 함께하는 사람으로 바꿔 읽어 주세요.」 / student → 「… 선생님, 함께하는 사람으로 …」 · work5 `SIT` → `window.__WORK_SIT`, `deep2 q.workSit` (학생은 하네스 `_work_student` → `window.__WORK_STUDENT`, 아래 「남은 것」 참조) |
| 7 | 목차 범위 표기 | `rebuildToc` 달별/다섯 해 첫~끝 쪽 추적 → `17~28쪽` · `29~31쪽` (실제 범위: 예 wealth 20~31, love 13~24 등) · gate 8판 `(\d{1,2})(?:~\d{1,2})? ?쪽` 통과 |
| 8 | 37쪽 등 고민 답 빈 띠 | `PAGE.fit` 에서 글자 고른 뒤 `.bd` 위·아래 빈 띠(`(bd.clientHeight-내용높이)/2`)가 화면(693px)의 12%(83.16px)를 넘으면 본문 글자를 1px씩 키워 채움(넘치면 되돌림·최대 5회). **발동: work_19800_29 38쪽 15.7→16.7px (빈 띠 86.5→81px)** |
| 9 | 임신 v3 작은 2건 | `.phs{…;text-wrap:balance}` (전면 사진 설명 고아줄 제거) · p09 꿈 그림 DREAM 쇠 문장 「종소리처럼 또렷한 아이의 기운이에요」→「쇠처럼 단단하고 야무진 아이의 기운이에요」 (p06 상상아이 문장과의 중복 해소) |

## 150부 전수 검증 (`out/rec` · `out/gate` · `summary_150.json` · `md5_150.json`)

| 주제 | 구성 | 렌더 | gate 8판 |
|---|---|---|---|
| 일(work) | 30명(사이트 6상태 5명씩: 취업 준비·학생·재직·이직·창작·프리랜서·사업·쉬는 중) × 19,800/9,900 | 60/60 | 60 PASS |
| 임신(baby) | 30명(early 8·mid 8·wait 7·care 7) × 2가격 (baby_open_v3 동일 로스터·질문·주수) | 60/60 | 60 PASS |
| 재물·인연·연애 | 각 5명 × 2가격 = 10부씩 | 30/30 | 30 PASS |
| **합계** | **150부** | **150/150** | **합격 150 · 불합격 0 · 발송 멈춤 0 (걸린 것 0건)** |

- 렌더 지표 150부 전부: `over []` · `phone_danger 0` · `/S /Luminosity 0` · `page_errors []` · `console_errors []` · `pages == expected` · `banned_text 0` · gate_graph `{'열두 달','다섯 해'}` 150/150 · `guard_mode` 75 «그림·그래프+make(q).pages.length+달+다섯 해+고민 답» / 75 «deep유지(k 기준 trim)»
- 쪽수: work 41 / 31 · baby early 23 / 17 · mid 25 / 17 · wait·care 40~41 / 32~33 · wealth 44~45 / 38 · love 41 / 33 · relation 38 / 32
- 목차 범위: 「달마다 할 일」 줄이 있는 118부 전부 범위 표기 · 「다섯 해 …」 줄이 있는 120부 전부 범위 표기 (없는 부는 9,900 trim / baby early 로 그 쪽이 없는 책)
- 달력 다른 달 안내: 60부에서 표시 (work 32 · baby 22 · love 6) · 예 `work_19800_02` 8쪽 「7월 날짜는 아래에 따로 적었어요」(달력 2027년 6월)
- work 3쪽 한 줄: own/rest 20부 → 거래처·손님·함께하는 사람 / 학생 10부 → 선생님·함께하는 사람 / seek(취업 준비)·재직·이직·move 0부 → 줄 없음
- 1px 빈 띠 채움: 발동 1부 `work_19800_29` 38쪽 (16.7px) — 나머지는 새 답(0f775dce)이 길어져 빈 띠 ≤12% (8~9%)

## 수정 확인 캡처 (`captures/`)
- `capture_work_p15_2027only.png` — 15쪽 달 막대 아래 2027만 (work_19800_00)
- `capture_work_p16_hand_color.png` · `capture_work_p34_hand_color.png` — ✋ 컬러 손 (work_19800_04)
- `capture_work_p08_calnote_7wol.png` — 8쪽 2027년 6월 달력 + 「7월 날짜는 아래에 따로 적었어요」 (work_19800_02)
- `capture_work_p37_band_fixed.png` — 37쪽 빈 띠 해결 (work_19800_00)
- `capture_work_p38_band_bump_1px.png` — 12% 초과 → 1px 키움 발동 (work_19800_29)
- `capture_work_p03_rest_line.png` · `capture_work_p03_biz_line.png` · `capture_work_p03_student_line.png` — 3쪽 근거 칸 맨 아래 한 줄
- `capture_baby_p06_sangsang.png` · `capture_baby_p09_dream.png` — 임신 p06/p09 (종소리 중복 해소 · 줄바꿈) (baby_19800_09)
- `capture_work_p02_toc_range.png` — 목차 17~28 / 29~31쪽 (work_19800_00)

## 대표 PDF 3부 (일 19,800원 · 클로드 검수 요청)
- `work_19800_05_쉬는중_박서연.pdf`
- `work_19800_04_사업_이지은.pdf`
- `work_19800_23_학생_홍시우.pdf`

## 🚨 P0 발견 — 라이브 연애(love) 상태 버그 (`anchor missing: love-ph1`) · 이번에 **미수정** (라이브 무변경)

- 증상: 연애(love)에서 손님 상태가 **연애 중이에요 / 결혼을 앞두고 있어요 / 헤어진 사람이 생각나요 / 기혼이에요**(SIT `dating`·`breakup`·`married`)이면 생성 중단
  → `deepApply` 예외 `Error: anchor missing: love-ph1` → `window.__CARDMD_PAGES=-1` → pdfgen `"카드가 10000ms 안에 다 그려지지 않아…"` → 발송 멈춤. `single`(지금은 혼자예요·썸이 있어요)만 정상.
- 원인 위치 (라이브 `topic_maker_v2.html` e55e7999 = `babyfix_v3` · 19,095줄):
  - **18375줄** `insBefore(findP('내 인연의 분위기'), byK, ['한판','나','자리'], 'love-ph1');`
  - **18376줄** `insBefore(findP('인연이 있는 곳'), byK, ['별'], 'love-ph2');`
  - 상태별 옛 쪽 제목 — **10919~10922줄** `SITT`:
    - single: face `내 인연의 분위기` / place `인연이 있는 곳`
    - dating: face `내게 편한 사람의 분위기` / place `둘이 가 보면 좋은 곳`
    - breakup: face `내게 편한 사람의 분위기` / place `마음을 쉬게 할 곳`
    - married: face `우리 둘의 분위기` / place `둘이 가 보면 좋은 곳`
  - (unified_v27 에서는 같은 줄이 18490줄 · 10919~10922줄)
- **1줄 수정안** (18375줄):
  `insBefore(findP('내 인연의 분위기')||findP('내게 편한 사람의 분위기')||findP('우리 둘의 분위기'), byK, ['한판','나','자리'], 'love-ph1');`
  (같은 이유로 18376줄도 `findP('인연이 있는 곳')||findP('둘이 가 보면 좋은 곳')||findP('마음을 쉬게 할 곳')` 로)
- **임시 사본 검증 결과(라이브 무변경 · `tmp/topic_maker_v2.unified_v27.lovefix_test.html`)**: 위 대체를 넣으면 앵커 오류는 사라지고 생성이 진행되지만 **곧바로 다른 가드에 걸림** — dating/breakup/married 에는 옛 얼굴 쪽이 상태별 제목(`내게 편한 사람의 모습` · 기혼은 `배우자 자리로 보는 곁의 사람`)으로 **1쪽 더 남아** `PDF 42 != 41 (그림·그래프 14 != 기준 13)` 로 차단(9,900 도 `34 != 33`). → **1줄만으로는 아직 열면 안 되고**, 상태별 옛 얼굴 쪽 정리/가드 기준까지 한 묶음으로 봐야 함. 클로드·뮤즈 판단 요청.
- 이번 150부 중 연애 10부는 `지금은 혼자예요`/`썸이 있어요`(single) 상태로 렌더 — 이 문제는 패치 전 `merged_test`(b97ef18b)에서도 동일하게 재현됨(이번 변경 탓 아님).

## 남은 것 (판단 필요)
1. **라이브 반영**: 형준님 승인 + 클로드/뮤즈 최종 합격 후 (이번 작업은 사본만).
2. **학생 상태 라이브 연결**: 사이트 설문 `학생` → latpeed `_status_label_for('work','학생')` 가 `취업을 준비하고 있어요`(seek)로 합쳐 보내므로, 라이브에서 학생 손님에게 「선생님, 함께하는 사람으로…」 줄이 나가려면 latpeed/pdfgen 이 학생 여부를 넘겨야 함(검증 하네스는 `order['_work_student']` → `window.__WORK_STUDENT`). 지금은 학생 상태 책에서만 그 줄이 나옴(취업 준비 책은 줄 없음).
3. **love P0**(위) — 1줄 + 상태별 옛 얼굴 쪽 정리 묶음.
4. 12월 26일 이전 sweeps 와 달리 이번 150부는 4주제 회귀(재물·인연·연애)도 통합본에서 함께 확인됨.
