# qa/work_open/v2 — 일·이직(work) 최신 통합 묶음(da9a25a3) 사본 병합 + 60부 검증 (2026-12-26 11:26~12:35 KST)

⚠️ **전부 사본 검증 · 라이브 무변경** (라이브 `topic_maker_v2.html` 00ef4f06 · `.env` · DB · 잠금 해제 없음).

## 0. 한눈에

| 항목 | 결과 |
|---|---|
| 클로드 묶음 | 11:15 msg `1586205727758753953` — **answer.js `da9a25a3`**(102,066B) · **work.js `ed3cdf47`**(45,560B, 11:25 `1586208187344748706` 재업로드) · traits `543d1a5e` · months `482bb6a3` · cap `f2c031f9` · days `1b35c867` (브리프의 11:06 `89b68e14`/`47d2d871` 은 클로드가 "앞 파일은 버리고" → md5 만 확인하고 기록) |
| 사본 html | `build/topic_maker_v2.workfix.html` **`01f7903e70a86a42407ec17181e04d4e`** (8,015,705B) ← babyfix_v2 **`87c3857b`** |
| 60부 렌더 (30명 × 6상태 · 9,900/19,800) | **60/60 ok** · expected==pages 60/60 (19,800 **41** · 9,900 **31** · 사이트 PCNT.work {31, 41} 과 일치) · `over []` · phone_danger 0 · `/S /Luminosity 0` · page/console errors 0 · gate_graph 60/60 `['다섯 해','열두 달']` |
| `gate.py` 7판 (`c30238c9`) 60부 | **합격 60 · 불합격 0 · 발송 멈춤 0** |
| 이전 실패 seek 7명 보충(19,800 · deep-v26 질문 그대로) | **7/7 41쪽 ok · gate 7/7 합격** — 37쪽 옛 카드 4.5px 여백 실패 해소 |
| 37쪽 고민 답 여백 실측(새 WORKQ 답 쪽) | 새 답 쪽은 옛 카드(`.fill>.c`) 구조가 아님(`pg dpwrap` / `dp dpg`) — 쪽 위 18.3px · 아래 16px 빈 곳, 7명 21쪽 전부 동일 (옛 4.5px 카드 여백 문제 구조적으로 소멸) |
| 글자 스캔 | 까닭 0 · 참고용 0 · 연금·퇴직금·며느리·사위 0 · 성별 짐작 0 · 겁주기 0 · 단정 합격 0 · 쓴소리 0 · `면접` 조건 위반 0 |
| 목차 | 60/60 5묶음(타고난 나 / 일의 그림 / 더 깊이 보는 나 / 앞으로의 흐름 / 내 고민에 대한 답) · 60/60 새 날짜 제목 「이날 지원하고 제안하기 좋아요」 · 구 제목 0 · 쪽번호 단조 증가 60/60 |
| 그림(상상화) 쪽 캡션 | CAP 6키(빛·방위·면접·쉼·흔들·장면) **60/60 ok** — p6 「그림으로 보는 내가 빛나는 자리 · 사주 상상화」·p9 「그림으로 보는 면접 자리 · 처음 만나는 자리의 나」 등 이유·성향 3줄 |
| B3 v2 (latpeed 사본) | live `e97e56e4` + B3 v1(`964d9d44`) + **모르는 상태면 발송 멈춤** → `prepared/latpeed.workfix_v2.py` `737cedcad2b1f90fef82cd888ea4132c` |
| 회귀 스모크(workfix html) | 재물 19,800 44쪽 · 연애 19,800 41쪽 · 인연 9,900 32쪽 · 임신(wait) 19,800 41쪽 — **4/4 gate 7판 합격** |
| 통합 시험 빌드 | babyfix_v3(`e55e7999`) + workfix 변경 8종 → `build/topic_maker_v2.merged_test.html` **`b97ef18b`** — work 19,800 41쪽·9,900 31쪽 렌더 OK·gate PASS (baby v3 변경 보존 확인) |

## 1. 사본 조립 — `build/topic_maker_v2.workfix.html` (`workfix.diff`)

기준 `baby-open-2026-12-26/build/topic_maker_v2.babyfix_v2.html`(87c3857b)에 8가지:

| # | 패치 | 내용 |
|---|---|---|
| 1 | deep_v25 6섹션 교체 | traits `7d9d9026→543d1a5e` · work `3b75f813→ed3cdf47` · months `6be42073→482bb6a3` · answer `697c1a0f→da9a25a3` · days `044eefd3→1b35c867` · cap `fbfd7fb2→f2c031f9` (원문 그대로, `section_*_diff` 6개) |
| 2 | **B2** cardgenGuard '면접' 오탐 | work5-layer `cardgenGuard`: `/면접/` 검사에서 목차(`.toc`)·고민 답(`.qq`) 제외 → 재직·내 일·쉬는 중 손님이 질문에 「면접」을 써도 막히지 않음 (24부 면접 질문 렌더 OK) |
| 3 | **work 목차 5묶음** | `TOC_GROUPS.work` 5개 + `TOC_MAP.work` 재배치(무기·걸림돌·조직·드러냄·옮길까 → '더 깊이 보는 나' 3번째 묶음 · 날짜 쪽 키 「이날 지원하고 제안하기 좋아요」 · 용어 풀이 5) → 5→10→14→6 튐 제거, 3·4·5 / 6·7·8·9 / 10~14 / 15,16,17,29,32~36 / 37·38·39·40 |
| 4 | ending T990.work | 날짜 쪽 제목 「이날 지원·면접·제안하기 좋아요」→「이날 지원하고 제안하기 좋아요」(990 pick 검증 일치) |
| 5 | work 그래프 값 기록 | work5-layer(__code) `BAR.months/years` 에 `window.__GATE_GRAPH['열두 달'/'다섯 해']` 기록 추가 — work 은 `__workEval` 스코프라 window.BAR 래핑(GATE_GRAPH_INIT_JS)이 안 닿았음 → 60/60 그래프 기록 |
| 6 | 옛 고민 답 카드 여백 검사 skip | work5-layer `cardgenGuard` 의 `.qq` 카드 위·아래 5px 검사(REPORT9 블록)를 `if(false && …)` 로 — 옛 카드(4.5px)로 deep 적용 전에 막혀 새 WORKQ 답이 아예 안 들어가던 문제(seek 37쪽). 새 답 쪽은 다른 구조(dp dpg) · PAGE.over/deep 가드/gate 로 검사 |
| 7 | WORKQ '때' 근거 중복 1줄 | `why.push('때는 '+mn+'월, … 달에서 골랐어요')` 뒤에 `MEM.d=w.d` 추가 — 비-'언제' '때' 질문 둘에 같은 문장이 두 쪽에 찍혀 gate `같은 문장` 6부(05·12·15·17·21·27) |
| 8 | 다섯 해 동률 이유 기록 | `markFiveTie`/`d25fiveLabels` 가 넣는 한 줄(「다섯 해 모두 고르게 힘이 실려요」/「2027년부터 2031년까지는 움직임이 비슷해요」)을 `__GATE_GRAPH['다섯 해'].why` 로 기록 — gate `그래프` 2부(19800_09·9900_09) |

## 2. 60부 로스터 (30명 × 6상태 5명씩)

| 상태(사이트 설문 칩) | → topic_maker 상태 | 사람 |
|---|---|---|
| 취업 준비 | 취업을 준비하고 있어요 (seek) | 윤도현·문지호·임재현·신하늘·하윤서 |
| 학생 | 취업을 준비하고 있어요 (seek) | 홍시우·백나은·최현우·장미영·권도훈 |
| 재직·이직 | 이직을 생각하고 있어요 (job→질문에 이직 단어면 move) | 정도윤·한예린·남기훈·양재민·표승우 |
| 창작·프리랜서 | 내 일을 시작하고 싶어요 (own) | 김민수·오세훈·조은별·구예린·송채원 |
| 사업 | 내 일을 시작하고 싶어요 (own) | 이지은·서준혁·진세라·탁지윤·강수빈 |
| 쉬는 중 | 쉬면서 방향을 찾고 있어요 (rest) | 박서연·유태양·노준영·방성민·배수아 |

· **seek 7명(이전 deep-v26 실패 7명: 윤도현·문지호·임재현·신하늘·하윤서·홍시우·백나은) 전부 seek** 로 배정.
· 상태 묶음 안 k=0,2,4 → 질문에 「면접」 포함(myun) · k=1,3 → 기본 질문. 9,900 은 고민 1개, 19,800 은 3개.
· `out_seek7/` 보충: 위 7명만 19,800 · **deep-v26 state_sweep '취업' 질문 순서 그대로**(올해 합격→면접→취업은 언제쯤) → 7/7 41쪽 · gate 7/7 PASS.

## 3. gate.py 7판 (`c30238c9`) — 60부 + seek7

- `gate_summary.json` · `gate/{name}.json` — **PASS 60 / FAIL 0 / STOP 0** (책마다 `--date 2026-12-26 --sex --age --asks --graph out/graph/{name}.json --expect 41|31`).
- `seek7_gate_summary.json` · `seek7_gate/` — **PASS 7 / FAIL 0**.
- 1차(패치 6까지) 52/60 → FAIL 8: 같은 문장 6(패치 7로 해소) · 그래프 2(패치 8로 해소). 최종 60/60.

## 4. 글자 스캔 (`scan_summary.json`)

까닭 0 · 참고용 0 · 연금/퇴직금/며느리/사위 0 · 성별 짐작 0 · 겁주기 0 · 합격 단정 0 · 쓴소리 0 · AI 0.
**면접 조건**: 취업 준비(seek)가 아니고 질문에 '면접'이 없는 책 **30부 → 면접 0건**. '면접' 질문 책 24부는 2~3회. seek 중 면접 질문이 없는 19,800 4부는 「힘이 붙는 달에 지원과 면접을 몰아요」(WB4 seek 카드) 1회씩 — seek 상태라 정상.

## 5. 목차 (`toc_verify.json` · captures/work_19800_00_toc_p02.png)

60/60: 5묶음 존재 · 새 날짜 제목 · 구 제목 0 · 쪽번호 단조 증가. 예(윤도현 19,800):
타고난 나 3·4·5 / 일의 그림 6·7·8·9 / 더 깊이 보는 나 10·11·12·13·14 / 앞으로의 흐름 15·16·17·29·32·33·34·35·36 / 내 고민에 대한 답 37·38·39·40(용어 풀이).

## 6. 그림(상상화) 쪽 캡션 (`rec.cap` · captures)

CAP 6키(빛·방위·면접·쉼·흔들·장면) 60/60 ok.
- p6 「그림으로 보는 내가 빛나는 자리 · 사주 상상화」: 타고난 일터 자리는 亥(해)예요 / 가장 센 식상 · 만든 것을 보여 주며 말해요 / 일의 별 물 · 유통, 무역… (이유 3줄)
- p9 「그림으로 보는 면접 자리 · 처음 만나는 자리의 나」: 첫인상은 丙(병)이, 분위기는 乙(을)이 만들어요 / 달 위 乙(을) 정인 · 배우려는 모습이 좋아 보여요 … / 옅은 비겁 · 내 편을 드는 힘이 옅어요…
- p34 「일이 흔들리기 쉬운 때」·p16 「쉬어 갈 달」·p15 「열두 달」·p29 「다섯 해」 캡처 동봉.

## 7. B3 v2 — `latpeed.workfix_v2.py` (`latpeed_workfix_v2.diff` · `b3_probe_v2.json`)

- 기준 live `e97e56e4` → B3 v1(`964d9d44`: work 상태 매핑 12줄) → v2 추가 `+36줄`:
  1. work 주문에서 상태(`statusLabel`/`status_raw`)이 없으면 `PermanentError("WORK_STATUS_MISSING")`, 매핑표에 없으면 `PermanentError("WORK_STATUS_UNRECOGNIZED")` → **첫 상태('취업을 준비하고 있어요')로 몰래 넘기지 않고 발송 멈춤**. 풀이 번호 경로 `_order_from_draft` · 웹훅 경로 `normalize` 둘 다.
  2. `inspect_payload` warnings 에 `WORK_STATUS_MISSING/UNRECOGNIZED`.
  3. 옛 설문의 합친 칸 「학생·사업·쉬는 중」은 어느 상태인지 모호 → 매핑하지 않음(None → 발송 멈춤).
- `b3_probe_v2.json`: 설문 6칸 매핑(취업 준비→취업… · 재직·이직→이직… · 창작·프리랜서/사업→내 일… · 학생→취업… · 쉬는 중→쉬면서…) · 기타·자유글(시험·전환·휴직·창업 등) 매핑 · 빈값→MISSING · 기타/이상한라벨/옛 합친칸→UNRECOGNIZED.

## 8. 회귀 스모크 (`regression.json`, workfix html)

재물 19,800 44쪽 PASS · 연애 19,800 41쪽 PASS · 인연 9,900 32쪽 PASS · 임신(wait) 19,800 41쪽 PASS — gate 7판 각 0건.

## 9. 통합 병합 포인트 (⚠️ 최종 통합 시)

1. **baby v3 변경은 workfix.html 에 없다** — `babyfix_v3`(e55e7999): 전면 사진 쪽 5종 캡션 「왜 이 그림 + 아이 성향」(`BABYPH_IMG1/2`·`BABYPH_DREAM`·삼신·꿈·가족) + 삼신 8쪽 「전통 삼신 설화를 빌린 따뜻한 한마디예요.」. 최종 통합본은 **babyfix_v3 위에 workfix 변경 8종**을 얹거나 babyfix_v2 위에 둘 다 적용.
   - 시험 빌드 `build/topic_maker_v2.merged_test.html`(b97ef18b) = babyfix_v3 위에 workfix 8종 적용 → baby v3 캡션·삼신 보존 + work 19,800(41쪽)·9,900(31쪽) 렌더·gate PASS.
2. **answer.js 섹션은 `da9a25a3` 하나로** — 11:15 묶음의 BABYQ 가 baby v3 의 `34da6424`(+뮤즈 1줄 패치)를 대체(아이 소식 날짜 제거·몸 쉬어 갈 때는·열 글자 문장 포함). baby v3 의 `answer_34da6424_merge.diff` 1줄 패치는 최종 통합에서 폐기.
3. traits·months·cap·days 새 버전은 **모든 주제**에 영향 → baby v3 60부도 최종 통합본에서 한 번 더 재확인 필요 (이 라운드 회귀 4주제 각 1부는 PASS).

## 10. 남은 것 (클로드 판단)

- `ANSWER`(generic) 안 「식상이 센 사주는 **면접과 실기에서** 빛나요…」 문장 1곳(da9a25a3 32647 부근) — WORKQ 라우팅 밖(질문에 시댁·남편·연애·결혼·임신·로또가 있거나 `nd(질문)` 이 참일 때)으로 떨어지면 상태 무관하게 면접 문구가 나갈 수 있음. 이번 60부 질문 세트에서는 0건.
- work5-layer 옛 CALT 의 구 제목 「이날 지원·면접·제안하기 좋아요」 5곳(주석 포함) 잔존 — deep DAYS.html 이 통째로 교체하므로 출력 0건(60부 old_title 0). 손대지 않음.
- 라이브 반영·잠금 해제는 별도 — 이 라운드는 사본 검증만.

## 11. 파일

| 파일 | 내용 |
|---|---|
| `README.md` | 이 문서 |
| `answer.js` `work.js` `traits.js` `months.js` `cap.js` `days.js` | 클로드 11:15 묶음 원문 (md5 da9a25a3·ed3cdf47·543d1a5e·482bb6a3·f2c031f9·1b35c867) |
| `inputs_89b68e14/answer.js` `work.js` | 브리프 구판(89b68e14·47d2d871) — md5 확인만, 미사용 |
| `workfix.diff` · `section_*.diff` ×6 | babyfix_v2 → workfix 패치 전체 · 섹션별 |
| `latpeed.workfix_v2.py` · `latpeed_workfix_v2.diff` | B3 v1+v2 사본 |
| `gate_summary.json` · `gate/` (60) | gate 7판 60부 결과 |
| `seek7_gate_summary.json` · `seek7_gate/` (7) | seek7 보충 gate |
| `scan_summary.json` · `toc_verify.json` · `md5_60.json` · `roster_30.json` · `qq_margin_measure.json` · `b3_probe_v2.json` · `regression.json` | 스캔·목차·지문·로스터·여백 실측·B3·회귀 |
| `work_19800_00_취업준비_윤도현.pdf` `work_19800_02_창작프리랜서_김민수.pdf` `work_19800_05_쉬는중_박서연.pdf` `work_19800_18_취업준비seek7_하윤서.pdf` `work_9900_00_취업준비_윤도현.pdf` | 대표 5부 (전부 gate 합격) |
| `captures/` | 목차 p2(19,800·9,900) · 37쪽 답(윤도현·박서연 fix) · 15쪽 열두 달 · 29쪽 다섯 해(윤도현·장미영 동률) · 상상화 p6·p9 · 흔들 p34 · seek7 37쪽 DOM 캡처 7장 |
