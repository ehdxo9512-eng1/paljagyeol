# bundle_conv_v1 — 신년 결제 자리 · 연애 상품 항목 이름 · 래피드 draft · v25 한 사본 (2026-12-27 11:20 KST)

> **라이브 파일·DB·서버·재시작 무변경** (사본·QA만). 라이브에서 읽기만: `index.html a03f802e` · `topic_maker_v2.html 2d7b0c1e` · `latpeed.py 35052c46` · `pdfgen.py 9b2fa001` · `config.py 3aa16be5` · `app.py 39418ff9` · `db.py b3d9b802` · `screen.html` 템플릿
> 클로드 `10:30` 요청(`1586556920641097992`)의 「남은 순서 ①~④를 한 사본으로」.

## 0. 한눈에 — 사본 파일과 md5

| 파일 | 기준(live) | 사본 md5 | 크기 | 변경 |
|---|---|---|---|---|
| **`index.html`** | `a03f802e…` (1,064,075B) | **`08577b910305c26ab63da610429201c1`** | 1,095,256B | ① 신년 결제 자리 ② 연애 항목 이름 + free_answer_v2 ③ `?draft=` 부착 |
| **`latpeed.py`** | `35052c46…` | **`2cb644359f4c58106505d9d7603610c6`** | 111,739B | ③ `customParams.draft` 안전 로그 + 폴백 |
| **`topic_maker_v2.v25.html`** | `2d7b0c1e…` | **`048fff397aa63f2fabd314b1431ab90e`** | 8,256,739B | ④ v25 (v25-meta-fix 작업과 같은 파일 — 그대로 포함, 내용 변경 0) |
| `pdfgen.py` | `9b2fa001…` | 변경 **없음** (그대로) | — | — |

- diff: `index_bundle_conv_v1.diff` · `latpeed_bundle_conv_v1.diff` · `build_manifest.json`
- 테스트 결과 JSON: `qa_bundle.json`(브라우저 QA T1~T4) · `test_customparams.json`(가짜 웹훅 11건) · `top0_case.json`

---

## ① 신년 결제 자리 (index.html, 잠긴 화면 `!nyPaid` 분기만)

- **첫 달(`2027년 2월`) 공개**: 잠금 화면에 `#nyOpen1` — `nyFull(ch, arr[0], nyL, {}, false, NYD[0])`로 첫 달을 **가리지 않고 그대로** 표시. 잠금 목록(`.ny-locklist`)은 **나머지 11달만**(`arr.slice(1)`), 머리에 `나머지 열한 달`(`.ny-lockhd`).
  - `top=false`로 그려서 **best 달이어도** 「밝게 잡히는 달」 배지와 「앞의 「확실하게 밀고 나갈 것」…」 문구는 쓰지 않음(결제 뒤 전용 문구 누출 방지).
- **버튼 위 4줄**(`ul.ny-4`, 버튼 바로 위 · 왼쪽 점):
  1. 한 해 총평과 열두 달을 모두 볼 수 있어요
  2. 결제하면 1~3분 안에 메일로 보는 링크가 와요
  3. 받은 날부터 30일 동안 다시 볼 수 있어요
  4. 열어 보기 전이면 7일 안에 전액 환불돼요
- **버튼 아래 작게**(`.ny-nopdf`): `화면으로 보는 상품이고 PDF는 없어요`
- 결제 뒤 화면(`nyPaid` 분기)은 한 글자도 안 바꿈.

### QA (Playwright 390px, 번들 vs 라이브 비교)
| 생일 | 라이브 잠금 | 번들 잠금 | 첫 달 공개 vs 결제 뒤 첫 달 |
|---|---|---|---|
| 1995-03-14 14:30 | 열린 달 0 · 잠긴 달 12 · 4줄 0 · PDF문구 없음 | 열린 달 **1(2027년 2월)** · 잠긴 달 **11** · 4줄 **4** · PDF문구 **있음** | **문장·태그·클래스 완전 동일** (best=4번째 달) |
| 1990-11-03 07:40 | — | 같음 | **완전 동일** (best=2번째) |
| 1988-08-08 시각 모름 | — | 같음 | **완전 동일** (best=1번째) |
| 1984-09-09 10:00 (첫 달이 best인 경우) | — | 첫 달 태그 `힘이 크게 붙는 달`, `확실하게 밀고 나갈 것` 문구 **없음** | 결제 뒤: `ny-row full top` · 태그 `밝게 잡히는 달` → **의도한 차이**(top 전용 문구는 결제 뒤에만) |

- 콘솔/페이지 오류 0. 캡처: `captures/t1_newyear_locked_0.png` · `captures/t1_newyear_base_locked.png`
- ⚠️ 참고: 「첫 달 공개」는 **화면 안에 실제 글(흐름·근거·할 일)을 보여 주는 것**이라, 첫 달이 best일 때는 결제 뒤와 문구가 조금 다릅니다(위 마지막 줄). 클로드 확인 포인트.

---

## ② 연애 상품 항목 이름 + free_answer_v2.json 연결

### (a) 상태별 항목 이름 (확정 3종 그대로)
`PCL.love`(9,900·19,800 상품 카드 체크리스트)를 상태별 뷰 `pclLoveView()`로 바꿈(`pcK()`가 love일 때 사용). 상태는 `je.stk`(hero 선택) 우선, 없으면 `#sta` 인덱스로 판정.

| 상태 | 얼굴 줄 | 장소 줄 | 날 줄 |
|---|---|---|---|
| 솔로·썸 (`solo`, 썸) | **내 인연의 분위기 그림** | 둘이 만날 장소 그림, 방위 지도 (그대로) | 약속 잡기 좋은 날 5일 달력 (그대로) |
| 연애 중 (`date`) · 이별 (`back`) · 결혼 앞 | **내게 편한 사람의 분위기 그림** | **함께 가면 좋은 곳 그림, 방위 지도** | **둘이 시간 내기 좋은 날 5일 달력** |
| 기혼 (`married`) | **배우자 자리로 본 분위기 그림** | **함께 가면 좋은 곳 그림, 방위 지도** | **둘이 시간 내기 좋은 날 5일 달력** |

- QA 실측(번들): solo → `[내 인연의 분위기 그림, 둘이 만날 장소 그림, 방위 지도, 약속 잡기 좋은 날 5일 달력]`, date/back → `[내게 편한 사람의 분위기 그림, 함께 가면 좋은 곳 그림, 방위 지도, 둘이 시간 내기 좋은 날 5일 달력]`, married → `[배우자 자리로 본 분위기 그림, 함께 가면 좋은 곳 그림, 방위 지도, 둘이 시간 내기 좋은 날 5일 달력]` (9,900·19,800 카드 둘 다). **「두 사람 얼굴」 0건.**
- 회귀: 비연애 주제(wealth) 카드 항목 = 라이브와 **완전 동일**(True). 990원 문구·상품 제목(`PCL.t`)·그림 캡션(`PCL.c`)·`pc990List`는 안 바꿈.
- 캡처: `captures/t2_love_cards_solo.png` · `t2_love_cards_married.png`
- ⚠️ **확인 필요(책 제목 불일치)**: v25 책(topic_maker)의 실제 쪽 제목은 상태별로
  - 얼굴: 솔로 `내 인연의 분위기` / 연애 중·이별 `내게 편한 사람의 분위기` / 기혼 **`우리 둘의 분위기`**
  - 장소: `인연이 있는 곳`(솔로) / `둘이 가 보면 좋은 곳`(연애 중·기혼) / `마음을 쉬게 할 곳`(이별) · 날: `이날 약속 잡아요`
  → 확정 이름(`…그림`, `배우자 자리로 본 분위기 그림`, `함께 가면 좋은 곳`, `둘이 시간 내기 좋은 날`)과 **다릅니다**. 이 사본은 **브리프의 확정 이름을 상품 항목에 그대로** 넣었고 책(topic_maker)은 안 건드렸습니다. 「책 안 제목과 다르면 책 제목 우선」으로 갈지 정해 주세요.

### (b) `free_answer_v2.json`(`3c05dc19…`) 화면 연결 — 라이브는 연결 0이었음
- 라이브 `index.html`·`latpeed.py`·`pdfgen.py`·`app.py`에 `free_answer` 문자열 **0건** → 화면 연결 안 돼 있었음. 사본에서 새로 연결.
- 데이터: `PJ_FREE_ANS`(115답) · `PJ_LOVE_ROW2`(연애 중/이별·재회/기혼 15문장) — `free_answer_v2.json` md5 `3c05dc199ce3a52cf683f68612d28881` 그대로 박음(파일 하단 `<script id="pjfreeans">`).
- **선택형 질문 답**: `mzWorryLine(cat,w)` 맨 앞에서 `pjFreeAnsLookup(cat,w)` — `PJ_FREE_ANS[주제][상태라벨][질문]`이 **정확히** 있을 때만 v2 답을 반환. 상태라벨은 `je.stl`(화면에서 고른 상태), 「기타」는 제외. 질문은 끝 `?`·공백 정리 후 비교.
  - `{n}` = **화면에 이미 나오는 「힘이 붙는 달 N개」와 같은 수** (첫·tone up인 달 수: 실측 화면 `힘이 붙는 달 3개` → `{n}=3`). `n=0`이면 `{n}`가 든 문장만 뺌.
  - 없으면(직접 적은 고민·기타) 기존 경로 그대로 (회귀 0).
- **`love_row2_by_status`**: `tsGet`(「○○의 인연, 먼저 한 줄」 박스 · 잠긴 미리보기 `tsHalf`)과 `p6deep`(「실제로는 이렇게 보여요」)이 상태별 문장으로 바뀜. 솔로·썸은 기존 문장 그대로.
- QA 실측:
  - 솔로 + 칩 「새 인연은 언제쯤」 → 화면에 **`앞으로 열두 달 가운데 사람 쪽으로 힘이 붙는 달이 3달 있어요. 그때는…`**(v2 · `{n}=3` · `{n}` 잔여 0). 라이브에선 같은 질문이 `9월~10월 사이가 비교적 밝게 잡혀요…`(기존 답) → v2 미포함.
  - 연애 중 + 「이 사람과 오래 갈까」 → v2 답 표시 ✓ · 「실제로는 이렇게 보여요」에 **연애 중 문장** ✓ · 옛 `처음엔 친구처럼` **0건** ✓
  - 직접 적은 고민(칩 아님) → 기존 템플릿 그대로(오류 0, 결과 길이 정상).
- 캡처: `captures/t3_free_answer_solo_chip.png` · `t3_free_answer_date_chip.png`
- ⚠️ **확인 필요**: 「솔로·썸은 지금 문장 그대로, **한 번만**」 — 라이브에서 그 문장(`처음엔 친구처럼…`)이 무료 결과에 **두 번**(①「○○의 인연, 먼저 한 줄」 ts-box ②「실제로는 이렇게 보여요」 p6deep) 나옵니다. 사본은 기존 그대로 두었습니다. 둘 중 어느 쪽을 빼면 좋을지 알려 주세요(연애 중·이별·기혼 문장도 같은 두 자리에 나옴).

---

## ③ 래피드 `customParams.draft` — 안전 로그 + 폴백 + `?draft=` 부착

### `latpeed.py` (사본 `2cb64435…`)
- `_find_custom_params(payload)` — 페이로드의 `customParams`(또는 `custom_params`, `payment`/`data`/`payload` 하위 포함)만 찾음(JSON 문자열 허용).
- `custom_draft_info(payload)` → **`hasCustomParams: bool`, `hasDraftKey: bool`**, 정규화된 draft 코드. 원문 반환 없음.
- `resolve_draft_info(pairs, payload)` — **손님이 적은 번호 우선**.
  - 손님 번호가 형식 맞고 아직 쓸 수 있는 번호(`_draft_status == ok`)면 → 그 번호(둘이 다르면 손님 입력).
  - 비었거나(형식 오류) 틀렸을(없음·사용됨·만료) 때만 `customParams.draft`로 주문 조회.
  - 둘 다 없으면 기존 오류 그대로(`DRAFT_CODE_INVALID` 등).
  - 상품·금액 검증은 `_order_from_draft` 그대로 (금액 틀리면 `PRODUCT_OR_AMOUNT_MISMATCH` · 풀이 번호 미소비 확인).
- 요약 로그: `latpeed_webhook_received` 이벤트 detail에 **`hasCustomParams`, `hasDraftKey` 불리언 2개만** 추가 + `latpeed-webhook` 로거 한 줄 `[latpeed] webhook received: hasCustomParams=True hasDraftKey=True`. (원문·이름·메일·번호 기록 0 — 테스트에서 detail_json에 코드·이름·메일 미포함 확인.)
- `inspect_payload`(dry_run)도 같은 해석 + 두 불리언 반환. `notify_unprocessable` 알림 extra에도 같은 불리언.

### `index.html` — 결제 링크에 `?draft=<풀이번호>` 자동 부착
- `pjDraftJoin(u)`: `window.__pjDraftCode`(8자리)가 있으면 `u + (?|&)draft=CODE` (이미 `draft=` 있으면 그대로) · `payGo(u)`가 이걸 거쳐 엶.
- 풀이 번호 시트: `POST /api/drafts` 성공 시 `window.__pjDraftCode=code`; `openSheet` 때 초기화; `goUrl()`에서도 `ST.code`를 `draft=`로 붙임.
- QA(로컬 Playwright · `/api/drafts`는 가짜 응답 `ABCD2345`로 가로챔 — **라이브 호출 0**):
  - 연애 990 → 시트 코드 `ABCD2345` → 열린 결제 URL **`https://www.latpeed.com/products/nmmWR?draft=ABCD2345`**
  - 2027 신년 2,990 → **`https://www.latpeed.com/products/edFxr?draft=ABCD2345`**
  - 캡처: `captures/t4_draft_sheet_990.png`

### 가짜 웹훅 단위 테스트 — `test_customparams.py` → **11/11 PASS · 핵심 4경우 4/4**
임시 sqlite DB(`out/test_cp/`, `db.init_db`)에서 `latpeed.create_order_from_payload` 실제 호출(라이브 DB 무변경).

| # | 경우 | 결과 |
|---|---|---|
| ① | **번호만 있음** (손님 입력 A · customParams 없음) | PASS — 주문 생성 · draft_code=A · `hasCustomParams:false, hasDraftKey:false` |
| ② | **draft만 있음** (번호 칸 빔 · `customParams.draft=B`) | PASS — 주문 생성 · draft_code=B · `hasCustomParams:true, hasDraftKey:true` (+ 최상위 customParams 변형도 PASS) |
| ③ | **둘이 다름** (손님 입력=C · `customParams.draft=D`) | PASS — **손님 입력 C 사용** · D는 미사용(`used_at None`) · C 소비됨 |
| ④ | **둘 다 없음** (번호 칸 빔 · customParams 없음) | PASS — `DRAFT_CODE_INVALID` 422 (폼 자체 없으면 `TOPIC_MISSING` 422) |
| + | ③-보충: 번호 `'   '`/`'ZZZZZZZZ'`/이미 사용된 번호 + customParams.draft 있음 | PASS — customParams.draft로 폴백 |
| + | ⑤ customParams.draft 형식 오류(`!!`) | PASS — `DRAFT_CODE_INVALID` |
| + | ⑥ customParams.draft 유효 · 금액 9,900 → | PASS — `PRODUCT_OR_AMOUNT_MISMATCH`, 풀이 번호 미소비 |

`test_customparams.json`에 경우별 결과·이벤트 detail·로그 줄 전부 있음. 로그 줄은 전부 `[latpeed] webhook received: hasCustomParams=… hasDraftKey=…` 형태(개인정보 0).

---

## ④ `v25`
- `topic_maker_v2.v25.html` — md5 **`048fff397aa63f2fabd314b1431ab90e`** (8,256,739B) = v25-meta-fix 작업에서 클로드 「합격」한 그 파일. **그대로 포함**(내용 변경 0).

---

## 파일 목록 (이 폴더)
| 파일 | 내용 |
|---|---|
| `index.html` · `latpeed.py` · `topic_maker_v2.v25.html` | 사본 3파일 |
| `index_bundle_conv_v1.diff` · `latpeed_bundle_conv_v1.diff` | 라이브 → 사본 unified diff |
| `build_manifest.json` | 기준/사본 md5·크기 |
| `qa_bundle.json` | 브라우저 QA T1~T4 실측 전체 |
| `test_customparams.json` · `test_customparams.py` | 가짜 웹훅 11경우 결과·스크립트 |
| `top0_case.json` | 첫 달이 best인 생일(1984-09-09)에서 잠금 미리보기 vs 결제 뒤 비교 |
| `captures/` | 신년 잠금(번들/라이브) · 연애 카드(solo/married) · free_answer 칩 · draft 시트 |
| `scripts/` | `patch_index.py` · `patch_latpeed.py` · `test_customparams.py` · `qa_bundle.py` |

## 라이브 무변경 확인
- 서버(49.247.211.241) 파일 읽기만(sftp get · md5 · sqlite `mode=ro` SELECT) · 서비스 재시작 0 · DB 쓰기 0 · 결제 0 · 메일 0 · Discord 게시는 보고용 1건뿐.
- 로컬 테스트는 전부 사본(`sim/web`, `sim/webbase`, 임시 sqlite `out/test_cp`)에서.
