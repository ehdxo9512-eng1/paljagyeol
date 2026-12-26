# 🏁 v21 최종통합 — fill.json 상태별 채움 + answer.js d7e18ea2 + LOSS 끝 머리말 「마음 이야기」 + work5 3px

- 실행: 2026-12-27 03:36~ KST · **라이브 무변경(사본만)**
- 기준 라이브(03:39 KST 서버 실측): `index.html` **a03f802e** · `topic_maker_v2.html` **f9339de9** · `pdfgen.py` **f60982ff** · `latpeed.py` **b96f8483** · `config.py` **3aa16be5** · `app.py` **39418ff9**

## 0. 한 줄 요약
- **v21 사본 2개**: `topic_maker_v2.v21.html` **6248aa736327f732f6afa370828951f7** (8,254,836B) · `latpeed.py` **35052c46856c29449c52eac636a6ac49** (107,438B)
- **내려받기**: `answer.js` **d7e18ea2** (279,029B) ✓ · `fill.json` **4eaede64** (4,893B · 23상태 × 4문장 = 92칸) ✓ — 클로드 메시지 `1586450581562720467` 첨부(Discord API 재조회)
- **실PDF 35부 + gate 8판(`ac2205d9`, `--date 2026-12-27`) → PASS 35 / FAIL 0 / ERR 0 · total_bad 0**
  - 23상태 × 고민 1개 19,800원 **23/23 PASS** · 긴 일 문장 nk20~24 × 2가격 **10/10 PASS** · 유산 책 b07 2권 **2/2 PASS** (38/38 · 30/30)
- **500문장 DOM (d7e18ea2)**: **500/500 OK · ERR 0** · 109 17 · CARE 29 · 기본답 후보 18 (v19 와 분류 동일)
- **유산 책 마지막 쪽 머리말**: 두 권 모두 「**팔자결 · 마음 이야기**」 (PDF 글자 + PNG 시각 확인 · 문서 전체 「아이 이야기」 0건)
- **422 고민 글 보존**: 라이브 index(a03f802e)에서 422로 상태 창이 다시 열려도 손님이 쓴 고민 3칸이 **그대로 남음** (코드 확인 + 390×844 실측 13/13 PASS)
- **latpeed 단위 테스트 109/109 PASS** (23상태×1문항 · 글자/핵심어/뜻 겹침(충돌↔부딪힘 포함) · 미지/빈 상태 fallback · 유산 · 9,900원)

## 1. 내려받기 md5 (클로드 03:28 KST 메시지 `1586450581562720467`)
| 파일 | md5 | 크기 |
|---|---|---|
| `answer.js` **d7e18ea2** | `d7e18ea277ae8489762e8306f0c742db` ✓ | 279,029B |
| `fill.json` | `4eaede64f645df1eaaf12653fecd061b` | 4,893B (23상태 × 4 = 92문장) |
| (참고) v20 `answer.js` 5fc6d928 | `5fc6d928258b80f9e1d7d6a718b50042` | 271,088B |
- `fill.json` 상태 키 23개 = `config.TOPICS[*]["statuses"]` 와 정확히 일치(빠짐·추가 0)

## 2. 사본 md5 (라이브 무변경)
| 파일 | md5 |
|---|---|
| base: v20 `topic_maker_v2.v20.html` | `3e671873fade0480cdd81963c49c4a67` |
| **후보 `build/topic_maker_v2.v21.html`** | **`6248aa736327f732f6afa370828951f7`** (8,254,836B) |
| base: 라이브 `latpeed.py` | `b96f8483d848dac6a12effd4a57a6ccb` |
| **후보 `build/latpeed.py`** (= `cs/checkout/latpeed.py`) | **`35052c46856c29449c52eac636a6ac49`** (107,438B) |
| QA `pdfgen.py` (9b2fa001 · v19 그대로) | `9b2fa0016e15a0e696c9cd501d424cf9` |
| `gate.py` 8판 | `ac2205d981023b66c1b43bd8123b16d6` |

### topic_maker_v2.v21.html 변경 3곳 (전문 `v21_topic.diff`)
1. **answer.js 블록** → 클로드 **d7e18ea2** (5fc6d928 대비 TIP 갈래 5개 추가: `시험관 ?편한 달` lookahead · 큰 지출 · 마음을 여는 · 누구와 함께 일 · 가족 서운)
2. **LOSS 끝 쪽 머리말** — `cardgenApply` 의 `if(end)` 블록에서 `LOSSV` 면 `.endlab` → **`팔자결 · 마음 이야기`** (19,800·9,900 공통, 다른 상태 책은 코드 조건 자체가 안 탐)
3. **work5 `__code`(14947줄) 가드** `tg<5||bg<5` → **`tg<3||bg<3`** (+ 안내문 `< 3px`). 넘침·겹침 검사 유지. 런타임 실측: `window.__workCardgenGuard` 3px True / 5px False · baby 4.5px(`__BABY4_GUARD`) 유지 · love 3px(11428줄) 유지

### latpeed.py 변경 (전문 `v21_latpeed.diff`)
- **`FILL`** 상수 = fill.json 그대로(23상태 × 4문장, 92칸)
- **`_questions_for(topic, product_id, worries, status=None)`** — 시그니처에 `status` 추가(기본 None = 옛 호출 호환)
  - 호출부 2곳에 `status_label` 전달: **1452줄** `_order_from_draft` · **1728줄** `_order_from_webhook`
  - 상태 후보: `FILL[topic][status]` (상태가 별칭이면 `_status_label_for` 로 재해석). 상태 없음/예상 밖(모르는 라벨·빈 값)이면 **`SUGGESTED[topic]` 기본값으로 안전하게 fallback**
  - **겹침 판정 `_q_overlap(a,b)`**: ① 공백·문장부호 제거 후 같거나 부분 문자열(4자 이상) ② 조사·어미를 뗀 낱말(불용어 제외)의 일치/앞부분 일치 ③ **34개 주제어 묶음**(예: 이직=이직·옮기·퇴사·관두 / 시험관=시험관·인공수정·시술 / 부부=부부·남편·아내 / 다툼=다투·싸우·갈등·충돌…) 같은 묶음이 양쪽에 있으면 뜻이 겹친다고 봄
  - 1차: 손님 고민과 겹치면 **다음 문장으로**. 2차: 겹침을 다 피해 자리가 모자라면 앞에서부터 겹침을 풀고 채워 **문항 수(19,800=3 · 9,900=1) 보장**
  - **유산 책(LOSS)**: baby + 고민에 유산 표현(topic_maker LOSS 정규식과 같은 `아쉬운 소식|유산|잃었|떠나보|보내고 나|하늘나라|소중한 아이/아기…보내`) → **v20 기존 두 문장 그대로** `마음 편히 지내려면 어떻게 하면 좋을까요?` · `두 사람이 함께할 일은 무엇일까요?` (겹침 건너뜀 없음)
- **단위 테스트**: `scripts/test_latpeed_v21.py` → **109/109 PASS** (23상태×고민1 → 3문항·채움 2문장 일치 / 글자·핵심어·뜻 겹침 건너뜀 / 중복 고민 제거 / 미지·None·빈 상태 fallback / 상태 별칭 / 유산 19,800·9,900 / 9,900원 1문항)

## 3. 실PDF + gate 8판 (`--date 2026-12-27` · `pdfgen 9b2fa001` · `gate ac2205d9`)
- **`out/gate_summary.json`: {"verdict": {"PASS": 35}, "kinds": {}, "total_bad": 0, "by_set": {"nk": {"PASS": 10}, "b07": {"PASS": 2}, "23": {"PASS": 23}}}**
- 렌더 35/35 OK (`over []` · `page_errors []` · `console_errors []`) · gate PASS 35 · FAIL 0 · ERR 0 · kinds {} · total_bad 0

| 세트 | 부수 | 렌더 OK | gate PASS | FAIL | ERR |
|---|---|---|---|---|---|
| 23상태 × 고민1 (19,800) — `results_23.md` | 23 | 23 | 23 | 0 | 0 |
| 긴 일 nk20~24 × 2가격 — `results_nk10.md` | 10 | 10 | 10 | 0 | 0 |
| 유산 책 b07 × 2가격 | 2 | 2 | 2 | 0 | 0 |
| **합계** | **35** | **35** | **35** | **0** | **0** |

### 유산 책 b07 2권
| 파일 | 쪽수 | gate | 질문 | 마지막 쪽 머리말 |
|---|---|---|---|---|
| `b07_19800_v21.pdf` | 38/38 | **PASS** (bad 0) · `그림·그래프 + make(q).pages.length + 달 + 다섯 해 + 고민 답 · loss base-3` | 유산한 뒤 다시 해도 될까요 / 마음 편히 지내려면 어떻게 하면 좋을까요? / 두 사람이 함께할 일은 무엇일까요? | 「**팔자결 · 마음 이야기**」 (PNG 시각 확인) |
| `b07_9900_v21.pdf` | 30/30 | **PASS** (bad 0) · `그림·그래프 + deep유지(k 기준 trim) · loss base-3` | 유산한 뒤 다시 해도 될까요 | 「**팔자결 · 마음 이야기**」 (PNG 시각 확인) |
- PNG: `b07_19800_v21_lastpage.png` · `b07_9900_v21_lastpage.png` — 둘 다 끝 쪽 머리말 「팔자결 · 마음 이야기」. 두 PDF 문서 전체에서 「아이 이야기」 **0건**(v20 은 각각 마지막 쪽 1건)
- 19,800: 그림 11 · 38쪽(loss base-3) / 9,900: 그림 9 · 30쪽(loss base-3) — v20 과 같은 쪽수

## 4. 500문장 DOM (`d7e18ea2` + fill.json 상태 채움) — 전문 `results_500.md`
- **200: 200/200 화면 OK (190 OK · 109 1 · CARE 8 · DEF 1) · 300: 300/300 (246 · 16 · 21 · 17) → 합계 500/500 OK · ERR 0**
- v19(dec1de9d) 대비 **분류 변화 0건** · 첫 답(제목) 변화 1건: `b07` 유산한 뒤 다시 해도 될까요 → 「서두르지 않아도 돼요, 몸은 병원이 알려 줘요」
- 질문 배열이 v19 와 달라진 문장 410/500 — 2·3번째 질문이 옛 SUGGESTED 대신 **상태별 fill.json 문장**으로 채워진 결과(의도된 변경)
- 실제 채움 예: `w01`(직장에서 월급) → 모으기 좋은 때가 궁금해요 / 부업을 시작해도 될까요 · `l06`(연애 중) → 지금 만나는 사람과 결혼까지 갈 수 있을까요? / 이 사람과 오래 갈까요? · `r05`(가족) → 가족과 자꾸 부딪혀요 / 도와줄 사람은 언제 나타날까요 · `b01`(언젠가 아이를) → 아이와 나는 어떤 결일까요? / 지금 무엇을 챙기면 좋을까요? · `k12`(취업 준비) → 올해 안에 합격 소식이 있을까요? / 저에게 맞는 일은 뭔가요?

## 5. 뮤즈 질문 — 422로 상태 창이 다시 열릴 때 손님이 쓴 고민 글 보존 여부
- **답: 그대로 남는다.** 코드 경로(라이브 index.html **a03f802e**):
  1. 고민 시트 `#pjaGo.onclick`(6899~6905줄)이 **요청을 보내기 전에** 시트의 고민 3칸을 페이지 입력 `#q1..#q3` 로 되돌려 쓴다(`v.forEach((t,i)=>{ q=E("q"+(i+1)); if(q) q.value=t })`).
  2. `request()` 의 422 처리(6806~6808줄): `BABY_STATUS_HOLD_LOSS` 등 상태 코드면 `close()`(시트만 닫음 — `#q1..#q3` 는 건드리지 않음) 후 `window.__pjStatusPick(...)` 로 상태 선택 창을 연다.
  3. 상태 선택 `applyPick`(7336~7350줄)은 `#pjState`·`#sta`·`#xa .hopt` 만 바꾸고 `#q1..#q3` 는 건드리지 않는다. 옵션 클릭 → `cont()` → 콜백이 `#buy` 를 다시 클릭 → `openSheet` → `buildPayload` 가 `#q1..#q3` 를 다시 읽고 → `askOpen()`(6701~6722줄)이 시트 textarea 를 `q.value` 로 **미리 채운다**.
  4. 따라서 손님은 상태만 고르면 되고, 쓴 고민 글은 시트에 그대로 남아 있다.
- **390×844 실측**(로컬 `live_index.html` a03f802e · `/api/drafts` fetch 가로채기 — 첫 요청 422 `BABY_STATUS_HOLD_LOSS` · 둘째 요청 200, 실서버 POST 0): **13/13 PASS**
  - 422 → 상태 선택 창 열림(#pjstat)·시트 닫힘 · 그 순간 `#q1..#q3` = 고민 3개 그대로
  - 「자연 기다림」 선택 → 셋이 다시 클릭 → 고민 시트 재오픈, **textarea 3칸에 고민 3개 그대로** → `#pjaGo` → 풀이 번호 수신
  - 두 POST 본문의 `worries` 완전 동일: ["임신 준비 중인데 뭐부터 해야 할까요", "기다리는 게 너무 힘들어요", "아이 기운이 가장 강한 때는 언제인가요?"]
  - 캡처: `422_status_reopen_390.png` · `422_worry_kept_390.png` · `422_after_second_pjaGo_390.png` · 원시 `check_422_index.json`

## 6. 파일 (`qa/v21_final/`)
- 문서: `REPORT.md` · `v21_topic.diff` · `v21_latpeed.diff` · `results_23.md` · `results_500.md` · `results_nk10.md`
- PDF: `rep_wealth_19800_v21.pdf` · `rep_relation_19800_v21.pdf` · `rep_love_19800_v21.pdf` · `rep_baby_19800_v21.pdf` · `rep_work_19800_v21.pdf` (주제별 대표 19,800원 5권) · `b07_19800_v21.pdf` · `b07_9900_v21.pdf`
- 확인 자료: `b07_19800_v21_lastpage.png` · `b07_9900_v21_lastpage.png` · `422_status_reopen_390.png` · `422_worry_kept_390.png` · `422_after_second_pjaGo_390.png` · `unit_latpeed_v21.json` · `check_422_index.json` · `guard_check.json` · `gate_summary.json` · `unit_test_latpeed_v21.py`
- 스크립트: `build_v21.py` · `patch_latpeed.py` · `test_latpeed_v21.py` · `render_v21.py` · `gate_v21.py` · `dom_run_v21.py` · `check_422_index.py` · `check_guards_v21.py` · `make_png_v21.py` · `make_qa_v21.py`

## 7. qa 커밋 · Discord · 라이브 상태
- **qa 브랜치**: `ffeb575` (본체) — `qa/v21_final/` 푸시 (`ehdxo9512-eng1/paljagyeol` `qa`)
- **Discord `#머니마니머니` (`1583846102665404506`)** 메시지 3개:
  1. `1586465551503597721` (04:27:42 KST) — `[🍌피클]` + 클로드(`<@1583938120553074852>`)·뮤즈(`<@1583851004976308346>`) 멘션 요약 + 문서 6개(REPORT.md · results_23.md · results_500.md · results_nk10.md · v21_topic.diff · v21_latpeed.diff)
  2. `1586465605383618661` (04:27:55 KST) — 주제별 대표 19,800원 PDF 5권(`rep_*.pdf`)
  3. `1586465647427330148` (04:28:05 KST) — 유산 책 2권(`b07_19800_v21.pdf` · `b07_9900_v21.pdf`) + 끝 쪽 머리말 PNG 2장 + 422 고민 보존 캡처 2장
- **라이브 무변경**: 03:39:09 · 04:28:16 KST 재확인 모두 index `a03f802e` · topic_maker `f9339de9` · pdfgen `f60982ff` · latpeed `b96f8483` · config `3aa16be5` · app `39418ff9`

