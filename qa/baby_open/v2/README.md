# qa/baby_open/v2 — 임신·아기(baby) answer.js 697c1a0f 병합 + 책 문구 3곳 · 60부 재검증 (2026-12-26 10:36~11:10 KST)

⚠️ **전부 사본 검증 · 라이브 무변경** (topic_maker·pdfgen·latpeed·index·DB·광고 손대지 않음 · 잠금 해제 없음).

## 0. 한눈에

| 항목 | 결과 |
|---|---|
| answer.js | 클로드 Discord 첨부 **`697c1a0f`** (md5 `697c1a0ff1b4b5fe5a40afeb3f97a335`, 32,162B) — `deep_v25/answer.js` 구간 통째 교체 (구 f5547e35 19,767B) |
| 사본 html | `build/topic_maker_v2.babyfix_v2.html` **87c3857b** (7,979,535B) ← babyfix.html **947883cd** 위에 answer.js + 문구 3곳 |
| 60부 렌더 (30명 × 4상태 × 2가격) | **60/60 렌더** · expected==pages 60/60 · `over []` · phone_danger 0 · `/S /Luminosity 0` · page/console errors 0 |
| `gate.py` 7판 (`c30238c9`) `--state` 전수 | **합격 60 · 불합격 0 · 발송 멈춤 0**  (v1: 합격 38 · 불합격 22) |
| 60부 글자 스캔 | **all_ok** — 성별 짐작 0 · early 태몽·성별 0 · **의료 안내 누락 0 (120/120쪽)** · 금지어 0 · over [] · phone 0 · Luminosity 0 |
| 책 문구 3곳 | ① 다섯 해 30/30 · ② 목차 60/60 · ③ 달력 아래 안내 22/28부 (나머지 6부는 같은 달) · 구문 0 |
| `SCREEN_PAGES_9900` timeaware 안 | **60/60 일치** (본안 15/17/32 는 42/60 — 그대로) |
| 캡처 (뮤즈 요청) | `captures/capture_1_child_imagine_p06.png` · `captures/capture_2_samsin_p08.png` (+p07 여분) — baby_19800_09 (장미영, wait 40쪽) |

## 1. answer.js `697c1a0f` 병합 (`answer.js` · `answer_697c1a0f_merge.diff` · `babyfix_v2.diff`)

- `topic_maker_v2.babyfix.html`(947883cd)의 `/* ===== deep_v25/answer.js ===== */` … `/* ===== deep_v25/page.js ===== */` 구간을 클로드 첨부 `answer.js` 697c1a0f 원문 그대로 교체 (md5 `697c1a0ff1b4b5fe5a40afeb3f97a335`, sha256 `f19c029e…51270`).
  - 섹션 md5 == 697c1a0f (원문 동일) · `</script` 0.
- 새 answer.js 내용: 앞머리에 `var BABYQ=(function(){ … })();` (임신·아기 고민 답 데이터 — 갈래 `때·마음·쉼·둘·챙김·돌봄·출산·무서움·잃은뒤·아이결`) + `ANSWER.make` 안에
  `if((o.baby||o.topic==='baby'||o.dom==='아기')&&!/이혼|갈라서|별거|로또|주식|코인/.test(o.ask))return BABYQ.make(q,o,{D:D,r:D.read(q),T:T,jong:jong,uniq:uniq});`
  라우팅 1줄.
- **`baby:1` 전달 확인**: deep2-layer 고민 답 호출부 1곳 `var o={…, baby: topic==='baby'?1:0, topic:topic};` 그대로 (html 내 1회 · 손대지 않음). → 임신 책의 고민 답 3쪽이 전부 `BABYQ.make` 로 감.
  - 답 쪽 라벨: `이 순서로 해 보세요 / 💛 해 보면 좋아요 / 🌿 내려놓아도 돼요` (BABYQ 반환값).
- 이전 수령본 `cb27835f`(10:07 · 미적용) 대비 697c1a0f 변경 3줄 (`diff cb27835f→697c1a0f`):
  1. `kind(t)` — 「소식·생길·올까·임신(중 제외)·시험관·시술·이식」+「언제·몇 월·시기」 → `때` / 「챙」+「언제·때는」 → `쉼` (앞 조건 `!잃은뒤`)
  2. 같은 고민 겹침 문구 `앞의 답과 겹치지 않게 이번에는 …` + 성별 질문(`SX`)이면 첫 문단에 「아들인지 딸인지는 여덟 글자에 적혀 있지 않아요…」
  3. `잃은뒤`·`무서움` 답에 의료진 안내 첫 줄 추가 (`다시 시작할 때와 몸에 관한 일은 의료진과 정해 주세요.` / `아픈 정도와 날짜, 몸에 관한 일은 의료진에게 물어 주세요.`)

## 2. 책 문구 3곳 (`babyfix_v2.diff` · `wording_verify.json`)

| # | 자리 | 전 | 후 | 60부 실측 |
|---|---|---|---|---|
| ①-a | 다섯 해 그래프 제목 아래 (baby 한정 · deep2-layer `d25fiveLabels`) | 막대가 높을수록 아이가 크게 움직이는 해예요 | **막대가 높을수록 집안에 변화가 많은 해예요** | 30/30 (19,800원 30부 · 9,900 은 다섯 해 쪽 없음) · 구문 0 |
| ①-b | 다섯 해 그래프 맨 아래 (`BABY2.yearNote`) | 마음이 편한 정도를 그렸어요. 아이가 오는 해를 뜻하지 않아요. | **집안의 변화를 그렸어요. 아이가 오는 해를 뜻하지 않아요.** | 30/30 · 구문 0 |
| ② | 목차 위 (`BABY2.tocLead`) | 아이의 때와 마음을 봤어요 | **부모가 되는 마음을 봤어요** | 60/60 (목차 60부) · 구문 0 |
| ③ | 「둘이 쉬기 좋은 날」 달력 아래 (`DAYS.cal` · baby 한정) | (없음) | **「N월 날짜는 아래에 따로 적었어요」** (달력에 그린 달과 목록의 날짜 달이 다를 때 동적 1줄) | 달력 쪽 28부 중 **22부에 표시** · 나머지 6부는 같은 달이라 없음 (불일치 0) |

- ③ 구현: `cal(R)` → `cal(R,tp)` 로 주제를 넘겨 `tp==='baby'` 이고 `R.days`(좋은 날 5) 또는 `R.avoid`(피할 날) 중 달력 달(`m`)과 다른 달이 있으면 달력 상자 안 맨 아래 `<p class="dyn">N월 날짜는 아래에 따로 적었어요</p>` (CSS `.dy-c p.dyn` · 11px).
  - 예: baby_19800_09 — 달력 2027년 1월, 날짜에 12월 27·29일 → 「12월 날짜는 아래에 따로 적었어요」 / baby_19800_21 — 달력 2026년 12월, 1월 3일 → 「1월 날짜는 아래에 따로 적었어요」 / baby_19800_23 — 좋은 날은 전부 1월, 피할 날에 2월 1일 → 「2월 날짜는 아래에 따로 적었어요」.
  - 다른 주제(일·연애)의 같은 달력에는 이 줄을 넣지 않음 (baby 한정 · 무회귀).
  - 22부 모두 달력·목록·쪽번호 정상, `over []` 유지.

## 3. 60부 렌더 · `gate.py` 7판 (`gate_v7_60_summary.json` · `gate_v7_60_all.txt` · `gate/{name}.json`)

- 30명 4상태 × 2가격 로스터·질문·주수 **그대로** (v1 과 동일 · `roster_30.json`): early 8 · mid 8 · wait 7 · care 7.
- 쪽수 v1 과 동일: early 23/15 · mid 25/17 · wait 40/32 (시각 모름 5) · 41/33 (시각 있음 2) · care 41/33.
- **gate.py 7판 `c30238c9` 60부: 합격 60 · 불합격 0 · 발송 멈춤 0** — v1 불합격 22부(같은 문장 40줄: 의료 고지 첫 문장 16부 · 같은 기운 답 반복 12부) 전부 해소.
- 렌더: 60/60 ok · expected==pages 60/60 · `over []` · trimmed_over 없음 · phone_danger 0 · `/S /Luminosity` 0 · page_errors 0 · console_errors 0.

## 4. 60부 글자 스캔 (`scan_summary.json` · `scan_books.json`) — **all_ok**

| # | 검사 | 결과 |
|---|---|---|
| ① | 성별 짐작 말 | **0건** (60/60) · 고지문 「성별, 건강을…」 60회(1권 1회) |
| ② | early 16부 태몽·성별 내용 | **0건** |
| ③ | 의료 안내 누락 | **0쪽** — 책 60/60 의학 고지 + **고민 답 120/120쪽에 의료 줄** (v1: 84/120 · 누락 3쪽) |
| ④ | 연금·퇴직금·며느리·사위·까닭 | **0건** (텍스트·PDF 원문 바이트) |
| ⑤ | over [] · phone_danger 0 · `/S /Luminosity` 0 | **0건** 60/60 |

## 5. `SCREEN_PAGES_9900` (변동 없음) — `screen_pages_verify.json` · `SCREEN_PAGES_9900_patch_timeaware.diff`

- timeaware 안(시각 있음 15/17/33, 시각 모름 −1 → 14/16/32) **60/60 일치** · gate 7판 BABY 상태범위 60/60.
- 본안(15/17/32) 42/60 (시각 있는 wait·care 9명 18부에서 1쪽 작음) — 그대로 둠.

## 6. 회귀 스모크 (다른 주제 · `regression_other_topics.json`)

- v2 사본 html 로: 재물 19,800 **44쪽** · 연애 19,800 **41쪽** · 인연 9,900 **32쪽** (v1·r5 와 동일) · 일 19,800 은 기존 간헐 `make(q).pages.length 0` (참조본과 동일 · 범위 밖).

## 7. 캡처 (`captures/`) — 뮤즈 요청

- `capture_1_child_imagine_p06.png` — 「상상으로 그린 아이 1」 (baby_19800_09 p6, 704×1249)
- `capture_2_samsin_p08.png` — 「삼신할머니의 한마디」 (p8)
- `extra_child_imagine2_p07.png` — 「상상으로 그린 아이 2」 (p7, 여분)
- 확인: 얼굴·잘림·여백 — 3쪽 모두 그림이 쪽 상단~중단을 채우고 아래 제목·문구·「팔자결」 정상, 잘림 없음.

## 8. 파일

| 파일 | 내용 |
|---|---|
| `README.md` | 이 문서 |
| `answer.js` | 클로드 첨부 answer.js 697c1a0f 원문 (md5 697c1a0ff1b4b5fe5a40afeb3f97a335) |
| `answer_697c1a0f_merge.diff` | deep_v25/answer.js f5547e35 → 697c1a0f diff |
| `babyfix_v2.diff` | topic_maker_v2.babyfix.html(947883cd) → babyfix_v2.html(87c3857b) diff (answer 병합 + 문구 3곳) |
| `wording_verify.json` | 문구 3곳 60부 실측 · html 병합 체크 · 달력 안내 28부 대조 |
| `gate_v7_60_summary.json` / `gate_v7_60_all.json` / `gate_v7_60_all.txt` / `gate/*.json` (60) | gate.py 7판 60부 결과 |
| `scan_summary.json` / `scan_books.json` | 60부 글자 스캔 |
| `screen_pages_verify.json` · `SCREEN_PAGES_9900_patch_timeaware.diff` · `pdfgen.babyfix_timeaware.py` | SCREEN_PAGES timeaware 안 60/60 |
| `gate_v7_c30238c9.py` | gate.py 7판 그대로 |
| `baby_19800_00_early_yundohyun.pdf` · `baby_19800_08_mid_osehun.pdf` · `baby_19800_09_wait_jangmiyoung.pdf` · `baby_19800_21_care_nojunyoung.pdf` | 대표 19,800 4부 (전부 gate 합격) |
| `representatives_4.json` · `roster_30.json` · `md5_60.json` | 대표 정보 · 30명 배정 · 60부 md5 |
| `captures/` | 뮤즈 요청 캡처 (상상 아이·삼신·여분) + captures.json |
| `regression_other_topics.json` | 다른 주제 스모크 |

## 9. 남은 것 (클로드 판단)

1. 실주문 `week` 미전달(임신 초기 15 분기 미도달) — 기존부터의 한계, 범위 밖.
2. 9,900 books 에는 다섯 해 쪽이 없음 (v1 그대로 · DROP_9900).
3. 라이브 반영은 별도 — 이 라운드도 사본 검증만.
