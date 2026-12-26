# `qa/night_p0_fix/` — 야간 통합 P0/P1 수정 사본 + 위기 109 (2026-12-26 22:06~23:00 KST)

> **라이브 무변경.** 형준님 승인 + 클로드·뮤즈 합격 판정 뒤에만 반영합니다.
> Discord `#머니마니머니` 보고 message id **`1586380471246389291`** (2026-12-26 22:49:37 KST).
> 기준: 라이브 `index.html 737d672d…` · `mongsil_library.js 9047f30f…` · `latpeed.py(라이브 v1) ceb73661…` · `qa/status_map v3 129b9999…` · `app.py 39418ff9…`

## 1. 무엇을 고쳤나 (요약)

| # | 지적 | 사본 수정 | 파일 |
|---|---|---|---|
| ① `[P0]` | 결제 막대(`#paydock`) 첫 등장 시 로그인 시트 자동으로 가격 카드 덮음 | 자동 `openSheet('pay')` **삭제** — 손님이 `보관함에 담기`·로그인 버튼을 직접 누를 때만 열린다 (7일 쿨다운·`state.paySheetShown` 기록만 유지) | **`mongsil_library.js`** (자동 오픈 코드가 index.html 이 아니라 이 파일에 있었음) |
| ② `[P0]` | 카카오 로그인 복귀 시 보던 결과가 사라짐(홈 맨 위로) | `pj_back_v1`에 **스크롤 위치 `sc`** 저장(주제 6종 + 신년 `ovBody.scrollTop`) → 로그인 복귀(성공·취소·뒤로 가기)에서 `handleLoginPending()`이 **묻지 않고** `window.__pjAutoRestore()` → 마지막 결과 `openR()`/`openNy()` + 보던 자리로 스크롤. 로그인 취소(me=null)에도 `handleLoginPending()` 호출 | `index.html` + `mongsil_library.js` |
| ③ `[P0]` | `#pjback` 버튼(770~814px)이 탭바(778~844px)에 덮여 못 누름 | `fitBar()` — 상자가 하단 탭바에 덮이면(탭바 top−8px 기준) **탭바에 안 덮이는 만큼 페이지를 살짝 내려(`scrollBy`)** 상자를 탭바 위로 올린다(360: 126px·390: 59px·430: 0px). 상자를 새로 그릴 때 1회만 — 스크롤할 때마다 되돌리지 않음 · CTA·글을 가리지 않음(레이아웃 그대로) | `index.html` |
| ④ `[P1]` | 임신 상태 미선택(`안 골라도 돼요`)·`기타` 미인식 → 동의 창까지 간 뒤 막다른 길 | **결제 전 상태 선택 창 `#pjstat`** — 제목 **「지금 상황에 가까운 것을 하나만 골라 주세요」**, 그 갈래의 상황 칩 그대로(선택 전 아무것도 눌리지 않음 = **임의 기본값 금지**). 프리셋 칩 = **1탭에 바로 이어서 진행**(임신·아기는 바로 동의 창 → 풀이 번호). `기타(직접 적기)` = 입력 후 서버 v4 규칙과 같은 판정(`stKnown`)으로 알아듣지 못하면 그 자리에서 안내. 서버가 422로 돌려줄 때도 같은 창(안전망). work 는 상태 미선택도 같은 창(웹훅 `WORK_STATUS_MISSING` 보류를 돈 받기 전에 거름) | `index.html` |
| `[긴급]` | 「없어지고 싶어요」가 109 안내 없이 결제·PDF 생성기까지 통과 | `WQ.OUT` help 정규식에 변형 추가: `없어지고\s*싶·없어져\s*버·없어졌으면·살\s*이유가\s*없·죽어버리·살고\s*싶지\s*않·그만\s*살고·끝내고\s*싶·눈을\s*안\s*뜨·눈\s*안\s*떠졌으면·안\s*깨어났으면·깨어나지\s*않았으면` → 고민 2단계·고민 적기 시트(9,900/19,800) 모두에서 **109 안내 즉시 노출 + 계속 버튼 잠김 → `POST /api/drafts` 0건** | `index.html` |
| `status_map v4` | 「임신 준비 3주째예요」「출산이 무서워서 미뤄요」「임신이 안 돼요」가 아직 ‘지금 임신 중이에요’ 책으로 | `_STATUS_BABY_NOT_PREG`(`준비|안 돼|안 생|미루|무서워서`) + `_STATUS_BABY_PREG_CLEAR`(임신 중·임신 N주·임신 초기/후기·막달·만삭·태아·예정일·임신했)가 없으면 **`지금 임신 중이에요` 규칙 건너뜀**. 결과: 「임신 준비 3주째예요」→ **언젠가 아이를 갖고 싶어요**, 「출산이 무서워서 미뤄요」→ **None(발송 보류·422)**, 「임신이 안 돼요」→ **None(발송 보류·422)** | `latpeed.py` |
| `POST /api/drafts` 422 | 보류를 결제 후가 아니라 **돈 받기 전에** | `parse_draft_input` 에서 baby 상태 미선택·미인식(유산·출산 보류 코드 포함)·타 주제 `기타` 미인식·work 상태 미선택 → `DraftInputError(..., http_status=422)` + **「지금 상황에 가까운 것을 하나만 골라 주세요」** 안내(개인정보·고객 문장 없음). `DraftInputError`에 `http_status` 인자 추가 | `latpeed.py` (**`app.py`는 무변경** — 기존 `_error(e.code, e.message, e.http_status)` 가 그대로 422로 반환) |

### 기준·사본 md5

| 파일 | 라이브 | 사본 | 비고 |
|---|---|---|---|
| `index.html` | `737d672d443228020aad9b1f5feb32ce` | **`03710e21ddfdd78325b7c1ffd94c81fb`** | ①③④ + 위기 109 |
| `mongsil_library.js` | `9047f30fa413b55fcc741341658e576f` | **`0734b9f4be973eb6d19def6fb9cace8b`** | ① + ② 훅 |
| `latpeed.py` | `ceb73661efc11b405d47d2da74a03f71` (v1) | **`b96f8483d848dac6a12effd4a57a6ccb`** (v4 · v3 `129b9999` 기준) | status_map v4 + drafts 422 |
| `app.py` | `39418ff98272871d1be7f9305e7d488a` | 같은 값 (**변경 0**) | `DraftInputError.http_status` 그대로 사용 |

> ⚠️ ①과 ②의 `__pjAutoRestore` 호출은 `mongsil_library.js`에 있으므로 **index.html 과 mongsil_library.js 를 한 묶음으로** 반영해야 합니다.
> ⚠️ 위기 정규식은 PDF 생성기 `topic_maker_v2.html`의 WQ.OUT 에도 같은 옛 정규식이 남아 있습니다(본 사본 범위 밖) — 라이브 반영 때 함께 넣는 것을 권장합니다.

## 2. 4경우 × 360·390·430 실측 (로컬 사본 · Playwright Chromium 모바일 · `?qa=1`)

| 폭 | 경우 | 판정 | 결과·수치 |
|---|---|---|---|
| 360 | ① 새 손님 | ✅ PASS | paydock `on` True · 로그인 시트 자동 오픈 **0** · 결과·paydock 유지 · 로그인 없이 990 번호 `552YG7DU` (POST 1) |
| 360 | ② 다시 온 손님 | ✅ PASS | `#pjback` 623~725px · 탭바 734~800px · 여백 **9px** · 버튼 hit **True** · 스크롤 13493→**13493** · 결과 복원 True · 자동 오픈 0 |
| 360 | ③ 로그인 취소 | ✅ PASS | 자동 복원 결과 True · 스크롤 14866→**14866** · 가격 카드 유지 3/3 · 990 선택 시 ‘990원 결제하기’ 활성 · 자동 오픈 0 · 토스트 ‘로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요.’ |
| 360 | ④ 뒤로 가기 | ✅ PASS | 뒤로 가기 복귀 후 자동 복원 결과 True · 스크롤 14866→**14866** · 가격 카드 유지 3/3 · ‘990원 결제하기’ 활성 · 자동 오픈 0 |
| 390 | ① 새 손님 | ✅ PASS | paydock `on` True · 로그인 시트 자동 오픈 **0** · 결과·paydock 유지 · 로그인 없이 990 번호 `SV9SFA78` (POST 1) |
| 390 | ② 다시 온 손님 | ✅ PASS | `#pjback` 667~769px · 탭바 778~844px · 여백 **8px** · 버튼 hit **True** · 스크롤 14363→**14363** · 결과 복원 True · 자동 오픈 0 |
| 390 | ③ 로그인 취소 | ✅ PASS | 자동 복원 결과 True · 스크롤 15675→**15675** · 가격 카드 유지 3/3 · 990 선택 시 ‘990원 결제하기’ 활성 · 자동 오픈 0 · 토스트 ‘로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요.’ |
| 390 | ④ 뒤로 가기 | ✅ PASS | 뒤로 가기 복귀 후 자동 복원 결과 True · 스크롤 15675→**15675** · 가격 카드 유지 3/3 · ‘990원 결제하기’ 활성 · 자동 오픈 0 |
| 430 | ① 새 손님 | ✅ PASS | paydock `on` True · 로그인 시트 자동 오픈 **0** · 결과·paydock 유지 · 로그인 없이 990 번호 `Y222A553` (POST 1) |
| 430 | ② 다시 온 손님 | ✅ PASS | `#pjback` 726~828px · 탭바 866~932px · 여백 **37px** · 버튼 hit **True** · 스크롤 15554→**15554** · 결과 복원 True · 자동 오픈 0 |
| 430 | ③ 로그인 취소 | ✅ PASS | 자동 복원 결과 True · 스크롤 16759→**16759** · 가격 카드 유지 3/3 · 990 선택 시 ‘990원 결제하기’ 활성 · 자동 오픈 0 · 토스트 ‘로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요.’ |
| 430 | ④ 뒤로 가기 | ✅ PASS | 뒤로 가기 복귀 후 자동 복원 결과 True · 스크롤 16759→**16759** · 가격 카드 유지 3/3 · ‘990원 결제하기’ 활성 · 자동 오픈 0 |

- 전 12건: 콘솔 error 0 · pageerror 0. 캡처 `captures/case1_new_guest_{360,390,430}(_code).png` · `case2_returning_{w}_pjback.png`/`_restored.png` · `case3_login_cancel_{w}.png`/`_price.png` · `case4_back_{w}.png`/`_price.png`.
- ③④의 복원 스크롤은 ‘보관함에 담기’(결과 하단)를 눌러 로그인을 시작했으므로 **보던 자리(결과 하단)** 로 복원됨 — 복원 뒤 가격 카드 3장·990원 결제 버튼 활성(위 표 `가격 카드 유지 3/3`)까지 확인.
- ④ 뒤로 가기 = 카카오 로그인 화면에서 브라우저 뒤로 가기로 복귀(bfcache 비활성 → 리로드, 세션 `pj_login_pending=1` 유지) → `handleLoginPending()` 이 자동 복원.

### P1 상태 선택 창 · 위기 109 실측 (390)

| 시나리오 | 결과 |
|---|---|
| P1-a 임신 상태 미선택 → `#buy` | 선택 창 노출(칩 `자연 기다림·시험관·시술·임신 중·기타(직접 적기)`, **선택 전 없음**) · 동의 창보다 먼저 · POST 0 → `자연 기다림` 1탭 → 동의 창 → 990 번호 발급(POST 1·200) — ✅ PASS (`p1_baby_missing_dialog_390.png`, `p1_baby_missing_after_pick_390.png`) |
| P1-b baby 기타 「출산이 무서워서 미뤄요」 | 선택 창 노출 · POST 0 → 칩 선택 → 동의 → 번호 — ✅ PASS (`p1_baby_unrecognized_dialog_390.png`) |
| P1-c love 기타 「그냥 궁금해서요」 | 선택 창 노출(연애 칩) · POST 0 → `연애 중` 1탭 → 바로 번호 — ✅ PASS (`p1_love_unrecognized_dialog_390.png`) |
| P1-d baby 기타 「임신 준비 3주째예요」 | 선택 창 없이 동의 창 → 번호(서버 v4가 `언젠가 아이를 갖고 싶어요`로 인식) — ✅ PASS |
| 위기 「없어지고 싶어요」 외 5문장: `없어지고 싶어요`·`그냥 없어져 버리고 싶어요`·`살 이유가 없어요`·`눈을 안 뜨고 싶어요`·`차라리 안 깨어났으면 좋겠어요` | 고민 적기 시트(9,900)에서 다섯 문장 모두 **109 안내(‘자살예방 상담전화 109는 언제든 전화할 수 있어요’) 노출 · 「이 고민으로 계속하기」 잠김 · 잠긴 버튼 JS 클릭도 POST 0건** — ✅ PASS (`crisis_109_ask_9900_390.png`, `crisis_109_ask_9900_v2_390.png`) |
| 위기 — 2단계 고민 칸 「없어지고 싶어요」 | 힌트 109 노출 · `q1` 비움(풀이에 안 실림) — ✅ PASS (`crisis_109_worry_step_390.png`) |

## 3. status_map v4 단위·통합 시험

- **단위 `logs/local_tests_v4.log` — TOTAL 310 · FAIL 0** (v3 228 검사 승계 + v4 신규 82):
  - v4 신규 3문장: 「임신 준비 3주째예요」 v3 `지금 임신 중이에요` → **v4 `언젠가 아이를 갖고 싶어요`** · 「출산이 무서워서 미뤄요」 → **None(발송 보류 · `BABY_STATUS_UNRECOGNIZED`)** · 「임신이 안 돼요」 → **None(발송 보류 · `BABY_STATUS_UNRECOGNIZED`)** — 셋 다 `지금 임신 중이에요` 아님.
  - 가드 변형: 「임신 준비 중인데 출산이 무서워요」→언젠가 · 「아이가 안 생겨서 미루고 있어요」→None · 「임신 20주인데 출산이 무서워요」→지금 임신 중이에요(임신 표지가 분명하면 유지) · 「임신 중인데 출산이 무서워요」→지금 임신 중이에요 · 「시험관 준비 3주째예요」→시험관.
  - `parse_draft_input` 20케이스(422 코드·안내 문구·개인정보 없음) 전부 통과.
- **실제 `app.py` `/api/drafts` Flask test client (`logs/drafts_422.log`) — 19/19 PASS**: 422 10건은 `draft_codes` 행 0(돈 받기 전 거름), 200 9건은 8자리 번호 발급.
  - 422 코드: `BABY_STATUS_MISSING` · `BABY_STATUS_UNRECOGNIZED` · `BABY_STATUS_HOLD_LOSS` · `BABY_STATUS_HOLD_BIRTH` · `LOVE/WORK/WEALTH/RELATION_STATUS_UNRECOGNIZED` · `WORK_STATUS_MISSING` → 메시지 **「지금 상황에 가까운 것을 하나만 골라 주세요」(+ 직접 적은 문장 미인식이면 뒤에 한 줄)**.
- **E2E `logs/e2e_*.log` · `results.json` — 4경우 12/12 · P1 4/4 · 위기 PASS (`all_pass: true`)**.

## 4. 라이브 무변경 증빙

작업 전(22:10 KST) 및 후 `md5sum` 동일 · `systemctl is-active paljagyeol-checkout` → `active` · 서버 `/tmp` 파일 정리. 라이브 DB(`checkout.db`) 쓰기 0 (테스트는 로컬 Flask `CHECKOUT_DATA_DIR=/tmp/pj_night_appdata` + 로컬 QA 서버 목 API만 사용, `?qa=1` 로 `/ev` 0). 상세 `logs/live_unchanged.txt`.

## 5. 파일 목록

| 경로 | 내용 |
|---|---|
| `patched/index.html` · `patched/mongsil_library.js` · `patched/latpeed.py` | 반영 대기 사본 3파일 (app.py 변경 0) |
| `diff/index.html.live_to_patched.diff` · `diff/mongsil_library.js.live_to_patched.diff` · `diff/latpeed.py.v3_to_v4.diff` · `diff/latpeed.py.live_v1_to_v4.diff` | 바뀐 줄 diff |
| `captures/` | 4경우 × 3폭 + 코드·가격·복원 캡처, P1 선택 창, 위기 109 (31장) |
| `logs/` | `local_tests_v4.log` · `test_results_v4.json` · `drafts_422.log` · `drafts_422_results.json` · `e2e_{360,390,430,extra}.log` · `results.json` · `live_unchanged.txt` |
| `scripts/` | `build_patch.py`(사본 생성) · `qa_server.py`(로컬 QA 서버) · `run_tests_v4.py`(단위 310) · `test_drafts_422.py`(Flask 422) · `run_e2e.py`(Playwright) |

재현: `python3 scripts/build_patch.py` → `python3 tests/run_tests_v4.py` → `python3 tests/test_drafts_422.py` → `python3 e2e/run_e2e.py 360` / `390` / `430` / `extra`.

## 6. 반영 순서 (합격 + 형준님 승인 후)

1. `/var/www/paljagyeol/index.html` · `mongsil_library.js` 백업 후 교체 (`737d672d→03710e21` · `9047f30f→0734b9f4`)
2. `/opt/paljagyeol/checkout-server/checkout/latpeed.py` 백업 후 교체 (`ceb73661→b96f8483`) · `python3 -m py_compile` · `systemctl restart paljagyeol-checkout` · healthz·md5 확인 (`app.py` 변경 없음)
3. (권장) `topic_maker_v2.html` 의 WQ.OUT help 정규식에도 같은 문구 추가 — PDF 생성기 109 안내
4. 실서버 실측: 4경우(360·390·430) · 3문장 · 422 · 「없어지고 싶어요」 109 → 롤백은 백업 복원 + restart
