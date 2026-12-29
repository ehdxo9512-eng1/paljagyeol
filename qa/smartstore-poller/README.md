# 스마트스토어 주문 폴러 v3 (`smartstore.py` + `input_parser.py` + `test_smartstore.py`)

> **완전 격리 작업 폴더**: `work/paljagyeol/smartstore-poller-v3/`
> 라이브 서버 수정 **0** · 실제 네이버 API 호출 **0** · 실제 메일 발송 **0** · 실제 PDF 생성 **0** · 지출 **0원**
> v2: `work/paljagyeol/smartstore-poller-v2/` (36 tests · `qa/smartstore-poller/` `aa76e72`) · 이 문서는 v3(클로드·뮤즈 리뷰 6건 반영)
> 근거 문서: `work/paljagyeol/smartstore-launch/AUTO_DISPATCH_PLAN.md` · `CATALOG.md` · `MOCK20_REPORT.md`
> 리뷰 원문: Discord `#머니마니머니` 클로드 `1587331173242245264`(2026-12-29 13:47 KST) · 뮤즈 `1587332206580211923`(13:51) · 클로드 `1587333756690108417`(13:57) · 뮤즈 `1587334645312262327`(14:01)

## 1. 결과 한 줄

- **`python3 test_smartstore.py` → 46 tests / 46 PASS / 0 FAIL (3.0초)** — 가짜 주문(mock) 단위 시험.
- **기존 36건 유지 + 리뷰 6건(①~⑥) 반영 신규 10건(`test_37`~`test_46`)** · 라이브 DB·실 API·실 메일 0.

| 파일 | 설명 |
|---|---|
| `smartstore.py` | 폴러·상태머신·상품검증·API 클라이언트·폴러 상태표 (프로덕션 배치 시 `checkout/smartstore.py` 후보) |
| `input_parser.py` | **고객 입력 파서 어댑터** — `productOption`(선택 옵션) 우선 + `shippingMemo` → `parse_customer_input(raw_order)` |
| `test_smartstore.py` | 가짜 transport/mailer/PDF/화면 생성기를 주입한 unittest (46케이스) |
| `test_run.log` | 최종 테스트 실행 로그 (`Ran 46 tests … OK`) |

```bash
cd work/paljagyeol/smartstore-poller-v3
python3 test_smartstore.py        # 표준 unittest · pytest 불필요 · 약 3초
```

## 2. 리뷰 6건 ↔ 반영 내용 ↔ 시험

### ① 주제·상황은 상품/선택 옵션으로만 — `option_topic` / `option_status` 우선

- `input_parser.parse_customer_input(raw_order)` 가 **`productOption`**(필요하면 `standardPurchaseOptions`)을 먼저 읽는다.
  옵션 이름은 스마트스토어 상품 옵션명 그대로(예: `"주제: 재물·돈길 / 지금 상황: 사업·가게를 해요 / 풀이를 받으실 이메일: a@b.com"`):
  `주제` · `지금 상황`(상황) · `성별` · `태어난 곳`(도시) · `이름(표지)` · `풀이를 받으실 이메일` — 옵션명이 없어도 값의 모양으로 이메일·주제·상태·성별·도시를 알아본다.
- **우선순위**: `option_status`(옵션) → 메모 `지금 상황:` 라벨 → 메모 글에서 찾은 상황 표현(`status_hits`).
  주제는 상품 코드(`ss-love-9900` 등) 또는 **프리미엄(ss-19800)의 `주제` 옵션**으로만 정한다.
- **기존 상품 글 예시 5개 지원(상태 별칭)**: 「솔로」→ `지금은 혼자예요` · 「이별」→ `헤어진 사람이 생각나요` ·
  「월급 받는 직장인」→ `직장에서 월급 받아요` · 「이직 고민 중」→ `이직을 생각하고 있어요` ·
  「직장 사람이 힘들어요」→ `직장·동료 사이가 고민이에요`.
- 옵션 이메일과 메모 이메일이 **서로 다르면** 짐작하지 않고 `EMAIL_MISMATCH` 로 멈추고 알림.
- 시험: `test_37_option_topic_status_priority_and_legacy_status_phrases` (별칭 5개 · 옵션 우선 · 프리미엄 `주제` 옵션 · 코드-옵션 불일치 `TOPIC_MISMATCH` · 옵션 이메일 · `EMAIL_MISMATCH`) · `test_34` 대조군을 `주제` 옵션으로 갱신.

### ② `고민` 칸을 주제로 읽던 버그 제거 — 고민은 글자 그대로, 비면 멈춤+알림

- `고민:`/`고민은` 값은 **고민 문자열 그대로** 보존한다. (`고민: 결혼해도 될까요` → worry `결혼해도 될까요`;
  `고민: 인연 언제` → worry `인연 언제`, 연애 상품에서 `인연`이라 주제가 바뀌어 멈추던 버그 제거.)
- 주제(`topic_in_memo`)는 **`갈래:`/`주제:` 라벨이 따로 있을 때만** 그 값을 본다. (`갈래·고민:` 옛 한 줄 템플릿은 첫 조각이 **정확히** 주제 선택지 이름일 때만 주제로 인정.)
- **고민이 비면 `WORRY_MISSING`** 으로 멈추고 즉시 알림(빈 고민을 지어내지 않는다). `없음`/빈 값도 비어 있는 것으로 본다.
- 프리미엄(ss-19800)은 주제를 메모에 적어도 **주제로 삼지 않는다** — `주제` 옵션이 없으면 `TOPIC_NOT_SELECTED`.
- 시험: `test_38_worry_field_never_read_as_topic_and_missing_worry_blocks` (결혼해도 될까요 · 인연 언제 보존 · `갈래: 재물` 불일치 대조 · `WORRY_MISSING`+알림) · `test_39`의 5·10번.

### ③ 조용히 멈추던 곳에 알림·견고성 보강

| 항목 | 구현 | 시험 |
|---|---|---|
| 주문 1건 예상 못 한 예외 → **주문별 격리** | `process_queue` 가 주문마다 `try/except` — 그 주문만 `needs_attention` + `UNEXPECTED_ERROR` 알림, 뒤 주문은 계속 정상 처리 | `test_40_per_order_exception_isolation` |
| 네이버 API **3분(180초) 이상 실패** → 운영자 알림 | `_note_api_failure`/`_note_api_success` — 첫 실패부터 180초 경과 시 `NAVER_API_UNAVAILABLE_3MIN` 1회(회복하면 리셋, 도배 없음) | `test_41_api_down_three_minutes_alert` |
| `dispatch` **3분(180초) 이상 미완료** → 운영자 알림 | `_check_dispatch_overdue` — `mailed` 상태에서 `sent_at`+180초 경과 시 `DISPATCH_PENDING_3MIN` (주문당 1회, `dispatch_pending_alert` 이벤트로 기록) | `test_42_dispatch_pending_three_minutes_alert` |
| **1일 이상 다운타임 → 24시간 이하 창으로 분할** | `_poll_windows` — 커서−2분부터 now까지 24h−1초 창으로 분할(+2분 겹침, 중복은 productOrderId 멱등으로 흡수), 창마다 조회·상세 성공 시그 끝까지 커서 전진 | `test_43_downtime_multi_day_split_windows_reads_everything` (72h→창 4개, 전부 처리) |
| 분할 폴링 중간 창 실패 | 성공한 창 끝까지만 커서 저장 → 다음 폴링이 이어 읽어 누락 0 | `test_44_downtime_partial_failure_resumes_without_loss` |

- 3분 기준은 상수 `API_FAILURE_ALERT_S = 180`, `DISPATCH_PENDING_ALERT_S = 180`.
- 알림은 기존 `alerts.notify_operator("smartstore_poller_alert", …)` / `alert_fn` 을 재사용(개인정보 0 · 주문번호 끝 4자리만).

### ④ `ss-baby-9900` / `ss-baby-19800` 제거

- `SELLER_CODES` 에서 두 코드 삭제(스토어 미판매 확정). 등록된 주문이 들어오면 `UNKNOWN_PRODUCT_CODE` 로 멈추고 알림.
- 시험: `test_45_baby_product_codes_removed` (딕셔너리·주문 차단·알림 2건).

### ⑤ 테스트 추가 — 뮤즈 10개 글 그대로 + 클로드 예시 + 경계 기대값

- `MUSE_EXAMPLES` 는 뮤즈 메시지(`1587332206580211923`)의 백틱 10줄을 **바이트 그대로** 옮겼다.
- 시험: `test_39_muse_ten_example_inputs`
  - **통과(책이 나감)**: **3번** `시간 몰라요` → `unknownTime=True` · **7번** `엄마가 모른대요` → `unknownTime=True` ·
    **10번** `시간모름` → `unknownTime=True` · **4번** `1990년 윤5월` → `lunar, leap=True, 1990-05-20, 14:00` → 모두 `dispatched`.
  - **멈추고 알림**: **1번** `밤 11시쯤` → `TIME_APPROX_AT_BOUNDARY` · **8번** `자정쯤` → `TIME_BOUNDARY_AMBIGUOUS`
    (주문 행 자체를 안 만들고 즉시 알림; 날짜/시주 경계는 짐작 금지 → 손님께 11시 전/뒤·자정 전/뒤 확인).
  - **고민 보존**: **5번** `결혼해도 될까요` · **10번** `인연 언제 만나는지예요` — 주제로 읽혀 비지 않는다.
  - 나머지(2·6·9번)도 그대로 넣어 결과를 시험에 고정(옵션 상황·성별을 함께 넣은 주문으로 정상 처리 기록).
- 스토어가 선택 옵션(지금 상황·성별, 프리미엄은 주제)을 받는 흐름을 시험에 반영 — 손님 글은 자유 형식 그대로.

### ⑥ 공식 문서 확인 — 발주 확인(`product-orders/confirm`)은 발송 처리(`dispatch`)의 필수 선행이 아니다

**결론: 생략 가능 · 폴러는 `confirm` 을 호출하지 않고 `dispatch` 만 호출한다(현행 유지).**

| 근거(공식) | 내용 |
|---|---|
| 커머스API 공식 문서 · [주문] 주문 상태 변경 흐름도 (`apicenter.commerce.naver.com/llms/wiki/wiki-주문-주문-상태-변경-흐름도.md`) | PAYED 상태에서 `confirmProductOrder` 를 호출해도 상태는 **PAYED 그대로**(발주확인만 표시). 정상 흐름은 `PAYED → dispatchProductOrder → DELIVERING`. `dispatch` 가 PAYED 에서 바로 이어진다. |
| 커머스API 공식 문서 · 발송 처리 (`.../post-v1-pay-order-seller-product-orders-dispatch.md`) | `dispatchProductOrders[].productOrderId · deliveryMethod · dispatchDate`(ISO 8601 ms+09:00). 배송없음 상품은 `deliveryMethod="NOTHING"` 이고 `deliveryCompanyCode`·`trackingNumber` 는 제외. 최대 30건/호출. |
| 커머스API 공식 문서 · 발주 확인 처리 (`.../post-v1-pay-order-seller-product-orders-confirm.md`) | `productOrderIds` 최대 30건/호출. 상태를 바꾸는 전이가 아니라는 점은 흐름도와 같다. |
| 공식 maintainer 답변 · GitHub `commerce-api-naver/commerce-api` Discussion #243 (2022-11-24) | 「**'발주확인'은 주문 확인에 필수적인 절차가 아닙니다. 발주확인을 진행하지 않더라도 발송처리 시 자동으로 발주확인이 함께 처리됩니다.**」 |
| 공식 maintainer 답변 · Discussion #2932 (2025-10-17) | 「**배송없음 상품은 구매자의 결제 시 자동으로 '발주 확인' 처리**되며 '발송 처리API' 호출 시 `deliveryMethod="NOTHING"` 이면 택배사 코드·송장 번호는 제외」 |
| 공식 maintainer 답변 · Discussion #1613 (2024-04-15) | 발주 확인 처리는 **결제완료(PAYED)·배송준비중 이전 상태** 라면 시간에 상관없이 가능(참고). |
| 공식 maintainer 답변 · Discussion #3210 (2026-02-04) | 이미 발주확인된 주문에 `confirm` 재호출 시 HTTP 200 + `failProductOrderInfos` code **104443** 「이미 발주확인 된 주문입니다.」 · 취소 완료 주문은 code **9999** 「주문상태 확인 필요」. |
| 상태 코드 조건 | `productOrderStatus == PAYED`(결제완료)일 때 `dispatch` 가능 → `DELIVERING`/`DELIVERED`. 이미 발송된 주문은 재호출 불가. `placeOrderStatus`(NOT_YET/OK/CANCEL)는 발주확인 표시일 뿐. |

- 그래서 코드에는 `confirm` 경로 상수가 없고, 시험 `test_46_dispatch_only_no_confirm_call` 이 **`/confirm` 호출 0 · `/dispatch` 호출 1** 을 확인한다.

## 3. v2→v3으로 바뀐 입력 규칙 (검토 필요)

| 항목 | v2 | v3 | 이유 |
|---|---|---|---|
| 이름 | 필수(`NAME_MISSING`) | **선택**(None 허용) | 웹 초안(`parse_draft_input`)과 같음 · 뮤즈 예시에 이름이 없음 |
| 도시 | 필수(`CITY_MISSING`) | 없으면 **서울** 기본 | 웹 초안과 같은 기본값(태어난 곳 미입력) |
| 성별 | 필수(`GENDER_MISSING`) | 필수(옵션 `성별` → 메모 → 없으면 `GENDER_MISSING`+알림) | 사주 대운 방향에 필요 — 지어내지 않음 |
| 상황 | 메모 자유 입력만 | **옵션 `지금 상황` 우선** → 라벨 → 별칭 | 리뷰 ① |
| 주제(프리미엄) | 메모 `갈래` 라벨 | **`주제` 옵션으로만** | 리뷰 ② "주제는 상품/옵션으로만" |
| 고민 | 없어도 `_questions_for` 가 추천 질문으로 채움 | **비면 `WORRY_MISSING`+알림** | 리뷰 ② "고민이 비면 멈추고 알려요" |
| 시각 | `parse_draft_input` 통과만 | 경계 어림(`밤 11시쯤`)·`자정`/`정오`·오전오후 없는 `N시` 는 멈춤+알림 | 리뷰 ⑤ 날짜/시주 경계 짐작 금지 |
| `ss-baby-9900/19800` | 등록 | **삭제** → `UNKNOWN_PRODUCT_CODE` | 리뷰 ④ |

## 4. 구현 요약 (v3)

### 4.1 상태머신

```
detected ──상세조회·입력파싱·검증──▶ parsed ──생성──▶ generated ──재확인·메일──▶ mailed ──dispatch──▶ dispatched
   │                                   │                 │                        │
   └──────────── 어느 단계든 실패·차단 → needs_attention + reason + 즉시 알림 ────┘
        + 예상 못 한 예외(주문별 try/except) → UNEXPECTED_ERROR + 알림, 뒤 주문 계속
```

- `mailed` 에서 3분 넘게 남으면 `DISPATCH_PENDING_3MIN` 운영 알림(주문당 1회) · API 3분 연속 실패면 `NAVER_API_UNAVAILABLE_3MIN`.
- 폴링은 `_poll_windows(커서−2분, now)` — 24h 이하 창 여러 개(2분 겹침), 창마다 상세 조회까지 성공했을 때만 그 창 끝으로 커서 전진.

### 4.2 멈춤 사유코드 (needs_attention → 즉시 알림)

`EMAIL_MISSING` · `EMAIL_DOMAIN_TYPO` · **`EMAIL_MISMATCH`** · `BIRTH_*` · `TIME_MISSING` · `TIME_UNPARSEABLE` ·
**`TIME_APPROX_AT_BOUNDARY`** · **`TIME_AMBIGUOUS_AMPM`** · **`TIME_BOUNDARY_AMBIGUOUS`** · `NAME_MISSING`(v3 미사용) ·
`GENDER_MISSING` · `CITY_UNKNOWN` · `STATUS_MISSING` · `STATUS_UNRECOGNIZED` · `TOPIC_MISMATCH` · `TOPIC_NOT_SELECTED` ·
`PRICE_MISMATCH` · `UNKNOWN_PRODUCT_CODE` · `QUANTITY_NOT_ONE` · `MULTI_PRODUCT_ORDER` · `ORDER_NOT_PAYED_OR_CLAIMED` ·
`NOT_PAYED_EVENT` · `DETAIL_INVALID` · `DUPLICATE_ORDER_ROW` · **`WORRY_MISSING`** · `GENERATION_FAILED` · `MAIL_FAILED` ·
`ORDER_CANCELED_BEFORE_MAIL` · `DISPATCH_FAILED` · **`UNEXPECTED_ERROR`**

운영(비주문) 알림: `NAVER_API_UNAVAILABLE_3MIN` · `DISPATCH_PENDING_3MIN` (`system: true`, `alert_fn`/`alerts.notify_operator("smartstore_poller_alert", …)`).

### 4.3 상품 코드 ↔ 갈래

`ss-newyear-2990` → 신년(화면) / `ss-{love,wealth,work,relation}-9900` → 9,900 PDF / `ss-…-19800` → 19,800 PDF.
`ss-19800` → 19,800 **주제 선택형(단일 상품)** — 주제는 `주제` 옵션에서만 읽는다(없으면 `TOPIC_NOT_SELECTED`).
**`ss-baby-9900` / `ss-baby-19800` 없음(미판매).**
가격은 `SMARTSTORE_PRICES = {newyear_990: 2990, topic_9900: 9900, topic_19800: 19800}` 로 `unitPrice` 와 교차검증.

### 4.4 개인정보

- 원문(이메일·이름·생년월일·질문)은 **orders 표에만**(DB 파일 600 · `os.chmod`). `input_parser` 는 읽고 바로 넘기며, 메모 원문은 DB에 남기지 않는다(상태표엔 마스킹 이메일만).
- `smartstore_events`·상태표 `meta_json`·알림·로그: 이메일 `p***@g***.com`, 주문번호 `…0080`, `scrub_text` 로 이메일/전화 제거.
- `orders.payment_id` 는 `ss-<sha256[:16]>` 라 운영 알림에도 네이버 주문번호 원문이 안 나간다.
- 30일 뒤 파기는 기존 `maintenance.purge_expired_orders` 가 orders 를 비운다(시험 `test_30`).

### 4.5 OAuth·API (v2 그대로)

`build_token_form`(bcrypt 서명 → base64, form-urlencoded, `grant_type=client_credentials`, `type=SELF`) → 3시간 캐시,
만료 30분 전 재발급, 401 `GW.AUTHN` 재발급 1회 재시도.
`last-changed-statuses`(창별 `lastChangedFrom/To`, `limitCount=300`, `more` 페이지) → 로컬 필터(`PAYED`·`claimStatus` 없음·`lastChangedType∈{PAYED,None}`) → `product-orders/query` 30건 배치.
429 → 1초 대기 후 재시도(최대 3회) / 5xx·네트워크 → 0.5·1.0·2.0초 백오프 / 400·403 즉시 실패.
dispatch: `deliveryMethod="NOTHING"`, `dispatchDate = 호출시각−3초` ISO ms+09:00 · **confirm 호출 없음**.

## 5. 미확인 가정 (실제 스토어 오픈·네이버 답신 후 확정 필요)

1. **옵션 이름**(`주제` · `지금 상황` · `성별` · `태어난 곳` · `이름(표지)` · `풀이를 받으실 이메일`) — 상품 등록 시 쓸 옵션명과 일치해야 한다.
   라벨이 없어도 값의 모양으로 분류하지만, 상품 옵션명을 위와 같이 등록하는 것이 가장 안전하다.
   - 지금 스토어 상품 옵션은 `풀이를 받으실 이메일`(직접입력)만 있다 · 리뷰 ①의 "지금 상황" 선택 옵션(+프리미엄 `주제`)은 아직 상품에 반영 전.
   - 성별·태어난 곳까지 옵션으로 받을지, 메모 템플릿으로 받을지는 미정(둘 다 읽는다 — 옵션이 있으면 우선).
2. **네이버 수집 방식 최종 답신** — 아직 대기. `input_parser.py` 하나만 교체하면 `smartstore.py` 는 그대로다.
3. **실제 `shippingMemo` 줄바꿈·4,000바이트** — 실주문 1건으로 확정.
4. **`productOption` 실제 문자열 형식** — 공식 예시(`"옵션명: 값 / 옵션명2: 값2"`) 기준으로 파싱, `standardPurchaseOptions` 도 방어적으로 읽는다. 실응답으로 확정 필요.
5. **`last-changed-statuses` `more` 위치**(`data.more`/최상위 둘 다 읽게 방어), **발송처리 중복 코드 문자열**(`ALREADY`/`DUPLICATE`/`이미…발송` 추정).
6. **서버 `bcrypt` 설치** 확인 필요(없으면 토큰 발급 시 `BCRYPT_MISSING`).
7. **프로덕션 배치 시 확인** — `maintenance.process_overdue_refunds` 의 자동환불(포트원) 경로는 `lt-`·`ss-` 구분 가드가 없다. 이번 코드는 생성 실패 시 `pdf_status='failed'` 를 쓰지 않아 그 경로를 타지 않지만, 라이브 배치 때 `ss-` 주문 제외 한 줄을 함께 검토해야 한다.

## 6. 프로덕션 배치 순서(후속 · 아직 안 함)

1. 스마트스토어 심사 승인 → 커머스API센터 가입·애플리케이션 등록(서버 IP 등록, API 그룹 `주문 판매자`).
2. 상품 옵션에 `지금 상황`(선택형 · 사이트 상태 문구 그대로) 추가, 프리미엄(ss-19800)은 `주제` 옵션 추가 — 상세 글 예시도 이에 맞춰 교체(클로드).
3. `smartstore.py` → `checkout/smartstore.py`, `input_parser.py` → `checkout/smartstore_input_parser.py` 복사 + 상주 프로세스 `smartstore_worker.py`(systemd). `NAVER_COMMERCE_CLIENT_ID/SECRET` 는 env(600)만.
4. 커서·상태표(`smartstore_state`·`smartstore_events`)는 checkout.db 안에 자동 생성(마이그레이션은 `init_db`).
5. 실주문 1건으로 토큰→폴링→파싱→PDF→메일→dispatch 전 구간 실측 → 문구 확정.
