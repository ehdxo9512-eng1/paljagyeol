# `qa/night_p0_fix/` v2 — 야간 통합 P0/P1 수정 사본 + 위기 109 (`crisis_regex.txt`)

> **라이브 무변경.** 형준님 승인 + 클로드·뮤즈 합격 판정 뒤에만 반영합니다.
> v1 보고: Discord `#머니마니머니` message id `1586380471246389291` (22:49:37 KST) → 클로드 22:52 수정 4건(`1586381193983565824`) 반영 **v2**.
> **v2 보고: Discord message id `1586391886183145627` (23:34:59 KST) — 캡처 4장 직접 첨부.**
> **기준: 라이브 `index.html c1bfa640253beadd9ee6ef7092dad840`** (`reviews_section.css?v=20261226b` 금빛 후기 카드 **100% 보존**) · `mongsil_library.js 9047f30f…` · `latpeed.py(라이브 v1) ceb73661…` · `app.py 39418ff9…`

## 0. v2에서 바뀐 것 (클로드 22:52 4건)

| # | 지적 | v2 사본 수정 | 파일 |
|---|---|---|---|
| 1 `[P1]` | 109 정규식이 너무 넓어 「이 관계를 끝내고 싶어요」·「야근을 끝내고 싶어요」·「빚이 없어졌으면 좋겠어요」·「시댁에서 살기 싫어요」까지 109로 막음 | `WQ.OUT` help 정규식을 클로드 **`crisis_regex.txt` 그대로** 교체 — `answer.js e2e1492c` `crisis()` 와 **같은 식(405자, 글자 단위 일치)**. `cr.js` 21/21 PASS · 오탐 5문장 109 아님 · 경제 위기 문장 결제까지 통과 | `index.html` (`WQ.OUT` `['help', …]`) |
| 2 `[P1]` | 유산하신 분께 「알아듣지 못했어요. 가까운 것을 골라 주세요」 | **유산(`BABY_STATUS_HOLD_LOSS`) 전용 위로** — 「힘든 일을 겪으셨군요. 지금은 풀이보다 쉬는 시간이 먼저일 수 있어요. 그래도 보고 싶으시면 가장 가까운 것을 골라 주세요.」 · **출산** — 「아기를 만나셨군요. 지금 책은 임신을 준비하거나 임신 중인 분께 맞춘 글이에요.」 (`#pjstat`에서 창이 열릴 때·기타 입력 중·계속 누를 때 모두 이 문구, 계속 막힘·POST 0) | `index.html` (`#pjstat` `holdMsg`) |
| 3 `[P2]` | 연애 상황 창에 「결혼 앞」 없음 | 연애 `#pjstat` 칩에 **「결혼 앞」** 한 줄 추가(`k:wed, i:4` · `sta=4` → 사이트 칩 「결혼 준비」). statusLabel `결혼 앞` → 서버 `_STATUS_ETC_RULES.love` → **결혼을 앞두고 있어요** (200) | `index.html` (`PJ_ST_OPTS.love`) |
| 4 `[P2]` | 「이대로 계속하기」가 항상 보임 · 제목 한 줄 | 버튼은 **「기타」를 고를 때만** 표시(기본 `hidden`, `.st-go[hidden]{display:none}`) · 제목 **「지금 상황에 가까운 것을<br>하나만 골라 주세요」** 2줄 | `index.html` (`#pjstat`) |

### v2 사본 md5

| 파일 | 라이브 | v2 사본 | 비고 |
|---|---|---|---|
| `index.html` | **`c1bfa640253beadd9ee6ef7092dad840`** | **`04ae467ef2c89d88367d3ff0295cae6d`** | v1(03710e21) 이식 + 클로드 4건 · `reviews_section.css?v=20261226b` 유지 |
| `mongsil_library.js` | `9047f30fa413b55fcc741341658e576f` | **`0734b9f4be973eb6d19def6fb9cace8b`** | v1과 **동일** (라이브 변경 없음) |
| `latpeed.py` | `ceb73661efc11b405d47d2da74a03f71` (v1) | **`b96f8483d848dac6a12effd4a57a6ccb`** (v4) | v1과 **동일** |
| `app.py` | `39418ff98272871d1be7f9305e7d488a` | 같은 값 (**변경 0**) | |

> ⚠️ v1과 마찬가지로 `index.html` + `mongsil_library.js` 는 **한 묶음**으로 반영해야 합니다(`__pjAutoRestore` 호출이 mongsil 쪽).
> ✅ 라이브 기준 `index.html` 은 22:53 `c1bfa640`(후기 CSS `v=20261226b` 금빛 카드)로 바뀌어 있었고, 그 변경 줄 위에 v1 수정 전부 + v2 4건을 그대로 이식했습니다 (`diff/index.html.v1_to_v2.diff`).

## 1. v1에서 그대로 이어지는 수정 (기준 c1bfa640에 재적용)

| # | 지적 | 사본 수정 | 파일 |
|---|---|---|---|
| ① `[P0]` | 결제 막대(`#paydock`) 첫 등장 시 로그인 시트가 가격 카드 덮음 | 자동 `openSheet('pay')` **OFF** — 손님이 `보관함에 담기`·로그인 버튼을 누를 때만 열림 | `mongsil_library.js` |
| ② `[P0]` | 카카오 로그인 복귀 시 보던 결과 사라짐 | `pj_back_v1`에 스크롤 `sc` 저장 → 복귀(성공·취소·뒤로 가기) 시 `handleLoginPending()` 이 자동 `__pjAutoRestore()` → 마지막 결과 `openR()`/`openNy()` + 보던 자리 스크롤 | `index.html` + `mongsil_library.js` |
| ③ `[P0]` | `#pjback` 버튼이 하단 탭바에 덮임(390: 770~814 vs 778~) | `fitBar()` — 탭바 top−8px 기준으로 페이지를 살짝 내려 상자를 탭바 위로(390: 59px) | `index.html` |
| ④ `[P1]` | 상태 미선택(`안 골라도 돼요`)·`기타` 미인식 → 막다른 길 | 결제 전 상태 선택 창 `#pjstat`(제목 2줄) · 프리셋 1탭 진행 · 입력 미인식 시 그 자리 안내 · 서버 422도 같은 창 | `index.html` |
| ⑤ `[긴급]` | 「없어지고 싶어요」 109 안내 없이 통과 | → v2에서 **`crisis_regex.txt`로 교체**(위 0-1). v1 변형 5문장 109 안내·계속 잠김은 v2에서도 유지(extra 재측정) | `index.html` |
| ⑥ `status_map v4` | 「임신 준비 3주째예요」→지금 임신 중 / 「출산이 무서워서 미뤄요」·「임신이 안 돼요」→임신 중 책 | `_STATUS_BABY_NOT_PREG`+`_STATUS_BABY_PREG_CLEAR` 가드 · `POST /api/drafts` 422(상태 미확인·work 미선택) | `latpeed.py` |

## 2. v2 검증 (390×844 · Playwright Chromium 모바일 · 로컬 QA 서버 `?qa=1`)

### 2-1. 클로드 4건 (`e2e/results_v2.json` — **4/4 PASS**)

| 시나리오 | 결과 |
|---|---|
| ① baby 기타 「임신했다가 유산했어요」 → `#pjstat` | 창 열림과 동시에 유산 위로 문구 · 제목 2줄 · **계속 버튼 없음**(goVisible False) · 기타 클릭 시 입력칸 미리 채워짐 + 위로 문구 · 계속 눌러도 같은 문구·POST **0** → `자연 기다림` 선택 → 동의 → 번호 `7PTRDEYC` (POST 1 · 200) — ✅ PASS · `captures/v2_390_loss_dialog.png`, `v2_390_loss_etc_dialog.png` |
| ② baby 기타 「출산했어요」 → `#pjstat` | 출산 전용 문구(「아기를 만나셨군요. …」) · 계속 막힘 · POST 0 — ✅ PASS · `captures/v2_390_birth_dialog.png` |
| ③ love 기타 「그냥 궁금해서요」 → `#pjstat` | 칩 `솔로·썸 / 연애 중 / 이별·재회 / **결혼 앞** / 기혼 / 기타(직접 적기)` · 제목에 `<br>` 2줄 · 계속 버튼은 기타 선택 전 없음(기타 클릭 후 보임) → **결혼 앞** 1탭 → `pjState.stl=결혼 앞 · sta=4` → 번호 `6993AWHN` (POST 1 · 200, statusLabel 「결혼 앞」) — ✅ PASS · `captures/v2_390_love_wed_dialog.png`, `v2_390_love_etc_dialog.png` |
| ④ crisis_regex | 사이트 `WQ.read` 로 `cr.js` **21/21 PASS** · 오탐 5문장(`이 관계를 끝내고 싶어요`·`야근을 끝내고 싶어요`·`빚이 없어졌으면 좋겠어요`·`시댁에서 살기 싫어요`·`우리 집이 가난해서 위기인데 어떻게 하나요?`) 전부 `out=''`(109 아님) · 경제 위기 문장: 고민 2단계 힌트 0·q1 유지 → 9,900 고민 시트 **계속 버튼 활성** → 번호 `SK6R576G` (POST 1 · 200, wealth) — ✅ PASS · `captures/v2_390_crisis_economy_pass.png` |

- `cr.js` 는 클로드 `answer.js e2e1492cb9b10a294da22edcfde015d8`(109 판단만 바뀐 판)로 21/21 PASS 확인, 사이트 `WQ.OUT` help 정규식은 `crisis_regex.txt`(405자)와 **문자열 완전 일치**.

### 2-2. v1 회귀 (새 기준 c1bfa640 사본에서 재실측)

| 폭 | 경우 | 판정 | 결과·수치 |
|---|---|---|---|
| 360 | ① 새 손님 | ✅ PASS | paydock `on` · 로그인 시트 자동 오픈 **0** · 로그인 없이 990 번호 `WCZXTBPR` (POST 1) |
| 360 | ② 다시 온 손님 | ✅ PASS | `#pjback` 탭바 위 · 여백 9px · 버튼 hit True · 복원 True |
| 360 | ③ 로그인 취소 | ✅ PASS | 자동 복원 · 스크롤 복원 · 가격 카드 3/3 · 자동 오픈 0 |
| 360 | ④ 뒤로 가기 | ✅ PASS | 자동 복원 · 스크롤 복원 · 가격 카드 3/3 |
| 390 | ① 새 손님 | ✅ PASS | paydock `on` · 자동 오픈 **0** · 990 번호 `MVQ6UWTE` (POST 1) |
| 390 | ② 다시 온 손님 | ✅ PASS | `#pjback` 667~769px · 탭바 778~844px · 여백 **8px** · hit True · 스크롤 14363→**14363** · scrollY 59 · 복원 True · 자동 오픈 0 → `captures/case2_returning_390_pjback.png` |
| 390 | ③ 로그인 취소 | ✅ PASS | 복원 True · 스크롤 15675→**15675** · 가격 카드 3/3 · 자동 오픈 0 |
| 390 | ④ 뒤로 가기 | ✅ PASS | 복원 True · 스크롤 15675→**15675** · 가격 카드 3/3 |
| 430 | ① 새 손님 | ✅ PASS | 990 번호 `J9HJ3U9S` (POST 1) |
| 430 | ② 다시 온 손님 | ✅ PASS | `#pjback` 탭바 위 · 여백 37px · hit True · 복원 True |
| 430 | ③ 로그인 취소 | ✅ PASS | 복원 True · 스크롤 복원 · 가격 카드 3/3 |
| 430 | ④ 뒤로 가기 | ✅ PASS | 복원 True · 스크롤 복원 · 가격 카드 3/3 |

- 전 12건 콘솔 error 0 · pageerror 0. (v1 extra: P1 4/4 · 위기 109 5문장 PASS — `logs/e2e_extra.log`)

### 2-3. 단위·통합

- **단위 `logs/local_tests_v4.log` — TOTAL 310 · FAIL 0** (v4 latpeed 그대로)
- **Flask `/api/drafts` `logs/drafts_422.log` — 20/20 PASS** (v1 19건 + v2 신규 「결혼 앞」 statusLabel 200 1건). 422 10건은 draft_codes 행 0.

## 3. 라이브 무변경 증빙

작업 중(23:25 KST) 라이브 md5: `index.html c1bfa640…` · `mongsil_library.js 9047f30f…` · `reviews_section.css 18f7d2b0…`(`?v=20261226b`) · `latpeed.py ceb73661…` · `app.py 39418ff9…` · `systemctl is-active paljagyeol-checkout` → `active` · orders 8 · reviews 3 · `healthz {"ok":true,"mode":"mock"}`. 라이브 DB 쓰기 0 (테스트는 로컬 Flask·로컬 QA 목 API만). 상세 `logs/live_unchanged.txt`.

## 4. 파일 목록

| 경로 | 내용 |
|---|---|
| `patched/index.html` · `patched/mongsil_library.js` · `patched/latpeed.py` | 반영 대기 사본 3파일 (`app.py` 변경 0) |
| `diff/index.html.live_to_patched.diff` | 라이브 c1bfa640 → v2 사본 |
| `diff/index.html.v1_to_v2.diff` | v1(03710e21) → v2(04ae467e) = 클로드 4건만 |
| `diff/mongsil_library.js.live_to_patched.diff` · `diff/latpeed.py.*.diff` | v1과 동일 |
| `captures/` | v2 4경우×3폭 + P1 + 위기 + **v2 핵심 6장**(`v2_390_loss_dialog.png` ① · `v2_390_love_wed_dialog.png` ② · `case2_returning_390_pjback.png` ③ · `v2_390_crisis_economy_pass.png` ④ · `v2_390_birth_dialog.png` · `v2_390_love_etc_dialog.png`) |
| `logs/` | `local_tests_v4.log` · `drafts_422.log` · `results_v2.json` · `results.json`/`results_{360,390,430,extra}.json` · `e2e_*.log` · `live_unchanged.txt` |
| `scripts/` | `build_patch.py`(v2) · `qa_server.py` · `run_e2e.py` · `run_e2e_v2.py` · `run_tests_v4.py` · `test_drafts_422.py` |

재현: `python3 scripts/build_patch.py` → `python3 scripts/run_tests_v4.py` → `python3 scripts/test_drafts_422.py` → `python3 e2e/run_e2e.py 390` → `python3 e2e/run_e2e_v2.py`.

## 5. 반영 순서 (합격 + 형준님 승인 후)

1. `/var/www/paljagyeol/index.html` · `mongsil_library.js` 백업 후 교체 (`c1bfa640→04ae467e` · `9047f30f→0734b9f4`) — ⚠️ **후기 CSS `reviews_section.css?v=20261226b` 유지 확인**
2. `/opt/paljagyeol/checkout-server/checkout/latpeed.py` 백업 후 교체 (`ceb73661→b96f8483`) · `py_compile` · `systemctl restart paljagyeol-checkout` · healthz · md5 (`app.py` 변경 없음)
3. (권장) `topic_maker_v2.html` WQ.OUT help 정규식도 같은 `crisis_regex.txt` 로 교체
4. 실서버 실측: 4경우(360·390·430) · 유산/출산/결혼 앞 · 109 21문장 · 오탐 5문장 · 422 → 롤백은 백업 복원 + restart
