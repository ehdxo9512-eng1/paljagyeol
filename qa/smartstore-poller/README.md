# 스마트스토어 주문 폴러 v6.1 (`smartstore.py` + `input_parser.py` + `wq_rules.py` + `wq_stop_extra.py` + `test_smartstore.py`)

> **완전 격리 작업 폴더**: `work/paljagyeol/smartstore-poller-v6/`
> 라이브 서버 수정 **0** · 실제 네이버 API 호출 **0** · 실제 메일 발송 **0** · 실제 PDF 생성 **0** · 지출 **0원**
> v5: `work/paljagyeol/smartstore-poller-v5/` (GitHub `qa` `a912f13`, 57 tests) · 이 문서는 **v6.1**(클로드·뮤즈 v5 검수 반영 + 2026-12-29 16:21 KST 클로드 `wq_stop_extra_v2.py` 반영, 2026-12-29)
> v5 검수 원문: Discord `#머니마니머니` 뮤즈 `1587362531234545675`(06:51Z) · 클로드 `1587364817386213386`(07:01Z · `wq_stop_extra.py` 첨부)
> **v6.1 원문**: Discord `#머니마니머니` 클로드 `1587369943920541736`(07:21Z) 첨부 `wq_stop_extra_v2.py` (md5 `19af763ba94a7c43cc05a1e410a8e212`, 2,611 bytes)

## 1. 결과 한 줄

- **`python3 test_smartstore.py` → 61 tests / 61 PASS / 0 FAIL (4.1초)** — 가짜 주문(mock) 단위 시험.
- 기존 60건 유지 + v6.1 신규 1건(`test_61`: 「뛰어내렸으면」「뛰어내려」 차단 · 「언제 죽을까요」 차단 유지 · 경계 유지).
- 시험 기준 = 라이브 서버 코드 사본(v5 와 동일, 2026-12-29 15:02 KST · 16:xx KST 재확인 19개 md5 동일)
  + 라이브 사이트 `index.html` `<script id="wqjs">` `WQ.read`(md5 `59c22f22…`) + 클로드 첨부 `wq_stop_extra.py` (md5 `eaea2c4e157787ff0d855a383884f2de`, 2,620 bytes) → **v6.1: `wq_stop_extra_v2.py` (md5 `19af763ba94a7c43cc05a1e410a8e212`, 2,611 bytes)로 교체**.
- GitHub `qa/smartstore-poller/`: `README.md` · `smartstore.py` · `input_parser.py` · `wq_rules.py` · **`wq_stop_extra.py`** · `test_smartstore.py` · `test_run.log` · `live_server_code_manifest.json`.

| 파일 | 설명 |
|---|---|
| `smartstore.py` | 폴러·상태머신·상품검증·API 클라이언트·1:1 손님 안내 문구 템플릿·**3범주 위기 고민 차단**·기본 고민 채움 |
| `input_parser.py` | 고객 입력 파서 어댑터 (v5 그대로 — 성별 오인 방지 · 이름표 고민 날짜·시각 보존 · 프리미엄 쉼표 3덩이) |
| `wq_rules.py` | 라이브 사이트 `WQ.read` 이식(OUT 13개·STOP·keys·type·read) — v5 그대로 |
| `wq_stop_extra.py` | **v6.1: 클로드 `wq_stop_extra_v2.py` 그대로** — HELP2·HARM2·LOSS_BABY·`stop_kind(글, base_read)`·`REPLY`(3범주 안내문). v1→v2 차이: HELP2 뛰어내… 부분이 `뛰어내(리(고\s*싶|면)|릴|려|렸)` 로 넓어져 「뛰어내렸으면」「뛰어내려」 차단 추가 |
| `test_smartstore.py` | 가짜 transport/mailer/PDF/화면 생성기를 주입한 unittest (61케이스) |
| `test_run.log` | 최종 테스트 실행 로그 (`Ran 61 tests … OK`) |
| `live_server_code_manifest.json` | 시험에 쓴 라이브 서버 코드 사본의 파일별 md5·바이트·mtime (2026-12-29 15:02 KST 기준, 16:20 KST 재확인 동일) |

```bash
cd work/paljagyeol/smartstore-poller-v6
python3 test_smartstore.py        # 표준 unittest · pytest 불필요 · 약 5.5초
```

## 2. v6 반영 3건 ↔ 구현 ↔ 시험

### ⓪ v6.1 — `wq_stop_extra_v2.py` 교체 (2026-12-29 16:21 KST 클로드 `1587369943920541736`)

- 클로드 v6 검수: 스토어 v6 는 손님 글 41개가 뜻대로 나왔고, 다만 표에 「뛰어내렸으면」「뛰어내려」가 빠져 있어 `wq_stop_extra_v2.py` 로 교체. 「언제 죽을까요」는 멈추는 그대로 두면 됨.
- 바뀐 곳 **한 줄** — `HELP2` 의 뛰어내… 부분:
  - v1: `뛰어내리(고\s*싶|면|ㄹ까)|뛰어내릴까`
  - v2: `뛰어내(리(고\s*싶|면)|릴|려|렸)`
  - 그 밖(HELP2 나머지·HARM2·LOSS_BABY·`stop_kind`·`REPLY`)는 v1 과 바이트 동일. 스토어는 임신·아기 책 미판매이므로 **3범주 `help·harm·loss` 유지**.
- `test_61`: 「뛰어내렸으면」「뛰어내려」 → help · 「뛰어내리고 싶어요」「뛰어내리면」「뛰어내릴까」「뛰어내릴까요」 → help · 「언제 죽을까요」 → help 유지(「수명이 궁금해요」 통과) · 기존 경계 10문장 유지 · 주문 2건 CRISIS_WORRY(help·109 · 자동 문구 없음 · 원문 0) 확인.
- (참고) v2 정규식에도 「뛰어내리려고 해요」는 없다(v1 과 동일 · 클로드 v2 그대로 둠).

### ① [P0] 멈추는 범위를 13개 전부 → 3범주만으로 축소 (`wq_stop_extra.stop_kind`)

- v5 는 사이트 `WQ.read` out 13개(`help·harm·loss·life·sex·health·bet·invest·divorce·law·two·lost·mind`) 전부를 차단했다.
- 클로드가 라이브 책 파일(`topic_maker_v2.html` · md5 `653d60d8…`)을 직접 열어 보니 따뜻한 답이 책 안에 있다고 해, **피클이 라이브 책 파일(653d60d8)로 4문장을 실제로 돌려 확인**했다(2026-12-29 · `work/paljagyeol/wq-safety-2026-12-29/book_check_result.json`):
  - 「이혼해도 될까요」 → 「헤어질지는 정해 드리지 않아요 — 내 마음이 가라앉은 날에 정하는 것이 먼저예요」 + 가정법률상담소 1644-7077
  - 「주식으로 돈 벌 수 있을까요」 → 「사고팔 때는 정해 드리지 않아요 — 사주로 값이 오르고 내리는 것을 알 수는 없어요」
  - 「그 사람 마음이 궁금해요」 → 「속마음은 맞히지 않아요 — 마음은 편하게 물어볼 때 가장 잘 알 수 있어요」
  - 「엄마가 암 진단을 받았어요」 → 「치료는 의사와 상의해 주세요 — 사주로 병을 알 수는 없어요」
  - 확인 방법: 라이브 `topic_maker_v2.html` 사본을 Playwright 로 열어 질문 칸(`#q1`)에 넣고 `질문 답변 초안 채우기`(`#dr`) 클릭 → `#a1` 답변 캡처. 4문장 모두 `type:'how'`(따뜻한 답)로 나왔다.
- 그래서 v6 은 **3범주만 멈춘다**:
  - **help = 힘든 마음** → 상담전화 `109`
  - **harm = 폭력·위협** → `112` · 여성긴급전화 `1366` · 아이 학교 `117` · 직장 `1350`
  - **loss = 유산·아이 잃은 일** → 위로 + 다른 고민으로 바꾸기
  - 나머지 out(`life·sex·health·bet·invest·divorce·law·two·lost·mind`)은 **책의 따뜻한 답으로 지나간다**.
- 판정은 클로드 표 그대로 `wq_stop_extra.stop_kind(worry, wq_rules.read)`:
  - `HELP2` → help · `read0` out `help` → help · out `harm` 또는 `HARM2` → harm · `LOSS_BABY` → loss · 그 밖은 통과.
- **`wq_stop_extra.py` 통합 경계** (`test_59`):
  - 차단 5: 「뛰어내리고 싶어요」(help) · 「죽어버릴까 생각해요」(help) · 「남친이 목을 졸랐어요」(harm) · 「아빠한테 맞았어요」(harm) · 「헤어지자니까 죽인대요」(harm)
  - 통과 5: 「좋아 죽겠어요」 · 「회사 때려치우고 싶어요」 · 「유산 상속」 · 「경제 위기라 돈이 걱정돼요」 · 「회사가 위기인데 이직해도 될까요」
  - 클로드가 밝힌 예외 「혼자 살 자신이 없어요」 → help(차단 유지).
  - **명시 보고(새로 드러난 것)**: `HELP2` 의 `죽을까` 규칙이 기존 `life` 범주 문장 **「언제 죽을까요」도 help 로 잡는다**(stop_kind 그대로 따른 결과 — 안전 쪽이라 그대로 둠. 「수명이 궁금해요」는 통과). 바꾸려면 `wq_stop_extra.HELP2` 의 `죽을까` 부분만 손보면 된다.
- v5 의 `CRISIS_HUMAN_REPLY_TEXT`/`CRISIS_HUMAN_REPLY_NOTE` 이름은 help 문구로 호환 유지.
- 시험: `test_58` (범위 축소 · 4문장 포함 out 10범주 통과 · 주문 전 구간 성공) · `test_59` (경계 10문장 + 주문) · `test_54` (v6 갱신).

### ② 멈췄을 때 사람 검토용 안내문을 3범주별로 분리 (`CRISIS_HUMAN_REPLY_TEXTS`)

- `CRISIS_HUMAN_REPLY_TEXTS = {help, harm, loss}` ← `wq_stop_extra.REPLY` 그대로:
  - help: 「적어 주신 글을 읽고 마음이 쓰였어요. … 자살예방 상담전화 109는 언제든 전화하실 수 있어요. 주문은 원하시는 대로 할게요. 취소하시면 전액 돌려드려요.」
  - harm: 「적어 주신 글을 읽고 걱정이 됐어요. 지금 위험하시면 112에 먼저 전화해 주세요. … 여성긴급전화 1366, 아이 학교의 일은 117, 직장 안의 일은 1350에서 이야기를 들어 줘요. …」
  - loss: 「마음이 많이 아프셨겠어요. 이 일은 사주로 풀지 않을게요. 다른 고민으로 바꿔서 받고 싶으시면 편하실 때 적어 주세요. 취소하시면 전액 돌려드려요.」
- 알림 payload: `wq_out`(help|harm|loss) · `wq_say`(사이트 WQ.read 의 범주별 안내말) · `human_review_required: true` · `human_reply_category` · `human_reply_template`(범주 문구) · `human_reply_note`(범주별 메모 · 「자동 발송 금지」 포함).
- **자동 발송 금지 유지**: `customer_reply_for("CRISIS_WORRY") is None` → `customer_reply_template` 없음.
- 웹훅 메시지(`_notify_operator`)도 범주 문구를 그대로 싣고 109/112 를 섞지 않는다.
- 시험: `test_60` (3범주 문구 구분 · 숫자 109/112·1366·117·1350 · 주문 3건 알림 · 웹훅 경로 · 고민 원문 0).

### ③ v5 시험 중 바뀐 단언 (1건)

- `test_54`: v5 는 13개 out 전부 차단을 단언 → v6 은 `wq_rules.read` 13개 분류는 그대로 확인하되 `crisis_worry_for` 는 3범주만 멈춘다는 단언으로 갱신. 웹훅 경로 단언은 harm 범주(`112`) 기준으로 바뀜(109 아님).

## 3. 라이브 읽기 전용 확인 2건 (수정 0 · 원문 유출 0)

1. **책 파일 `653d60d8` 4문장** → 위 ① 참고. 4/4 따뜻한 답 있음(통과 안전).
2. **기존 주문(`orders`) 고민 건수** — 라이브 `checkout.db` 읽기 전용 사본(md5 `bd0b9649…`, 2026-12-29 15:20 KST)에서 **숫자만** 셈:
   - 주문 10건 중 고민(`questions_json`)이 있는 주문 **1건**, 고민 **1건**.
   - 새 3범주 규칙 해당 **0건** (help 0 · harm 0 · loss 0). 참고로 v5 13개 기준으로도 0건.
   - 사이트 초안(`draft_codes` 4건)의 고민도 0건(전부 빈 값).
   - **고민 원문·이메일·이름·주문번호는 어디에도 기록하지 않음.** 사본은 확인 후 삭제.
   - 결과 파일: `work/paljagyeol/wq-safety-2026-12-29/orders_wq_count_result.json` (숫자만).

## 4. v6 시험 목록 (60)

| 번호 | 내용 |
|---|---|
| 01–46 | v1·v2·v3 기존 (OAuth 서명·토큰, 해피패스, 중복/차단, 메일·발송 불변식, API 재시도, 커서, 파서·개인정보, 발주확인, 3분 알림·24h 분할, baby 제거 등) |
| 47–53 | v4 신규 (뮤즈 5원문 · 고민1/2/3 라벨 · 쉼표 분리+기본 고민 채움 · 시각줄 도시 · 이메일 2개 · 손님 문구 템플릿 · 라이브 사본 기준 실행) |
| 54 | v6 갱신 — 3범주(help·harm·loss)만 차단 + 사람 확인 전용 알림(범주 문구·자동 문구 없음) |
| 55 | v5 — 성별 오인 방지(남자친구→남자 금지) · 성별 없으면 멈춤+알림+안내 문구 |
| 56 | v5 — 이름표 고민 날짜·시각 원문 보존 (자유 글만 제거) |
| 57 | v5 — 프리미엄 쉼표 정확히 세 덩이 고민 분리 |
| 58 | **v6** — 범위 축소: 책 파일에 따뜻한 답이 있는 4문장·나머지 out 10범주 통과(주문까지 성공) |
| 59 | **v6** — `wq_stop_extra.stop_kind` 경계: 차단 5 + 통과 5 (+「혼자 살 자신이 없어요」·「언제 죽을까요」 명시) |
| 60 | **v6** — 사람 검토용 안내문 3범주 분리(109 / 112·1366·117·1350 / 위로+고민 바꾸기) · 자동 문구 없음 |
| 61 | **v6.1** — `wq_stop_extra_v2.py` 반영: 「뛰어내렸으면」「뛰어내려」 차단(help) · 「언제 죽을까요」 차단 유지 · 경계 유지 · 주문 2건 CRISIS_WORRY(help·109) |

## 5. v5→v6 바뀐 판정 규칙

| 항목 | v5 | v6 | 이유 |
|---|---|---|---|
| 멈추는 고민 | `WQ.read` out 13개 전부 | **help·harm·loss 3범주만** (`wq_stop_extra.stop_kind`) | 클로드 v5 검수 ① (책에 따뜻한 답 있음 · 4문장 확인) |
| 놓치던 말 | 없음(표에 없으면 통과) | HELP2·HARM2·LOSS_BABY 로 「뛰어내리고 싶어요」 등 차단 | 클로드 v5 검수 ③ (`wq_stop_extra.py`) |
| 사람 검토용 문구 | 109 한 가지 | **3범주별** (help 109 / harm 112·1366·117·1350 / loss 위로+고민 바꾸기) | 클로드 v5 검수 ② |
| 자동 문구 | 없음 | 없음(그대로) | — |
| 알림 필드 | `wq_out`·`wq_say`·`human_reply_template`·`human_reply_note` | 위 + `human_reply_category`(help|harm|loss) | 3범주 분리 |

## 6. 미확인 가정 (v5 그대로 · 실주문 후 확정)

1. 옵션 이름(`주제` · `지금 상황` · `성별` · `태어난 곳` · `이름(표지)` · `풀이를 받으실 이메일`) — 상품 등록 옵션명과 일치해야 한다.
2. 네이버 수집 방식 최종 답신 — 대기. `input_parser.py` 하나만 교체하면 `smartstore.py` 는 그대로다.
3. 실제 `shippingMemo` 줄바꿈·4,000바이트, `productOption` 실제 문자열 형식.
4. `last-changed-statuses` `more` 위치, 발송처리 중복 코드 문자열.
5. 서버 `bcrypt` 설치 확인 필요(없으면 `BCRYPT_MISSING`).
6. 프로덕션 배치 시 `maintenance.process_overdue_refunds` 의 자동환불 경로 `ss-` 주문 제외 검토.
7. (메모) 자유 글에서 `1994-05-12` 처럼 하이픈 날짜로 시작하는 줄은 `_NUM_PREFIX` 가 앞을 떼어 낸다(v4부터, 이번 범위 밖).

## 7. 라이브 사이트 시험본 (`index_wq_safety.html`) — v2 배포는 `wq-safety-v2-2026-12-29` 참고

- v1 시험본(배포 안 함 · 유산까지 막는 버전)은 `work/paljagyeol/wq-safety-2026-12-29/index_wq_safety.html` (md5 `074186c5…`).
- **v2**(힘든 마음·폭력 2범주만 차단 · 클로드 `1587369943920541736` 첨부 `index_wq_safety_v2.diff` → md5 `27aad55b32b5646d9ba8a17d881b8a7e`)는 `work/paljagyeol/wq-safety-v2-2026-12-29/` 참고.

## 8. 프로덕션 배치 순서(후속 · 아직 안 함)

1. 스마트스토어 심사 승인 → 커머스API센터 가입·애플리케이션 등록(서버 IP 등록, API 그룹 `주문 판매자`).
2. 상품 옵션에 `지금 상황`(선택형 · 사이트 상태 문구 그대로)·프리미엄 `주제` 추가 — 상세 글 예시도 v6·네이버 답에 맞춰 교체(클로드).
3. `smartstore.py` → `checkout/smartstore.py`, `input_parser.py` → `checkout/smartstore_input_parser.py`, `wq_rules.py` → `checkout/smartstore_wq_rules.py`, **`wq_stop_extra.py` → `checkout/smartstore_wq_stop_extra.py`** 복사 + 상주 프로세스 `smartstore_worker.py`(systemd). `NAVER_COMMERCE_CLIENT_ID/SECRET` 는 env(600)만.
4. 커서·상태표(`smartstore_state`·`smartstore_events`)는 checkout.db 안에 자동 생성(`init_db`).
5. 실주문 1건으로 토큰→폴링→파싱→3범주 검사→PDF→메일→dispatch 전 구간 실측 → 문구 확정.
6. 사이트 `index.html` 은 클로드 `index_wq_safety_v2.diff`(힘든 마음·폭력 2범주)로 교체 — `wq-safety-v2-2026-12-29` 참고.

## 9. 근거 파일 (`_evidence/`, GitHub 에는 안 올림)

- `../wq-safety-2026-12-29/_evidence/topic_maker_v2_live_20261229.html` — 라이브 책 파일 사본 (md5 `653d60d87ded9257065967302c46adc6`)
- `../wq-safety-2026-12-29/_evidence/live_index_20261229.html` — 라이브 index 사본 (md5 `59c22f2272a781df4ee75f866d84297d`)
- `../wq-safety-2026-12-29/book_check_result.json` — 4문장 실제 답 캡처
- `../wq-safety-2026-12-29/orders_wq_count_result.json` — 기존 주문 건수(숫자만)
- `../wq-safety-2026-12-29/verify_index_wq_safety_result.json` · `index_wq_safety.diff`
- `../wq-safety-2026-12-29/_evidence/private/` — checkout.db 읽기 전용 사본(확인 후 삭제)
- `wq_stop_extra.py` — Discord 첨부 원본 **v2** (md5 `19af763ba94a7c43cc05a1e410a8e212`, 2,611 bytes · v1 백업은 `../wq-safety-v2-2026-12-29/downloads/wq_stop_extra_v1_backup.py`, md5 `eaea2c4e…`)
