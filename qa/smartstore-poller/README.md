# 스마트스토어 주문 폴러 v2 (`smartstore.py` + `input_parser.py` + `test_smartstore.py`)

> **완전 격리 작업 폴더**: `work/paljagyeol/smartstore-poller-v2/`
> 라이브 서버 수정 **0** · 실제 네이버 API 호출 **0** · 실제 메일 발송 **0** · 실제 PDF 생성 **0** · 지출 **0원**
> v1: `work/paljagyeol/smartstore-poller-v1/` (31 tests) · 이 문서는 v2(클로드·뮤즈 리뷰 반영)
> 근거 문서: `work/paljagyeol/smartstore-launch/AUTO_DISPATCH_PLAN.md` · `CATALOG.md` · `MOCK20_REPORT.md`
> 리뷰 원문: Discord `#머니마니머니` 클로드 `1587322689406631943`(2026-12-29 13:13) · 뮤즈 `1587324647052148911`(13:21)

## 1. 결과 한 줄

- **`python3 test_smartstore.py` → 36 tests / 36 PASS / 0 FAIL (2.2초)** — 가짜 주문(mock) 단위 시험.
- **기존 31건 유지 + 리뷰 5건(①~⑤) 추가** · 라이브 DB·실 API·실 메일 0.

| 파일 | 설명 |
|---|---|
| `smartstore.py` | 폴러·상태머신·상품검증·API 클라이언트·폴러 상태표 (프로덕션 배치 시 `checkout/smartstore.py` 후보) |
| `input_parser.py` | **고객 입력 파서 어댑터** — `parse_customer_input(raw_order)` 하나만 교체하면 수집 방식이 바뀌어도 대응 |
| `test_smartstore.py` | 가짜 transport/mailer/PDF/화면 생성기를 주입한 unittest (36케이스) |
| `test_run.log` | 최종 테스트 실행 로그 (`Ran 36 tests … OK`) |

```bash
cd work/paljagyeol/smartstore-poller-v2
python3 test_smartstore.py        # 표준 unittest · pytest 불필요 · 약 2.2초
```

## 2. 리뷰 4가지 ↔ 반영 내용 ↔ 시험

### 2.1 단일 주문 장부 — `orders` 표 하나 (별도 `smartstore.db` 폐지)

- **주문은 checkout.db 의 `orders` 표에** `utm_source='smartstore'` 로 들어간다. PayPal `_fields` / 래피드 `_order_from_draft` 와 **같은 orders 스키마·같은 모양**으로 필드를 만든다(`build_order_fields`).
- **중복 방지 열쇠 = 네이버 `productOrderId`**: `orders.idempotency_key = 'smartstore:<productOrderId>'` (UNIQUE). `payment_id = 'ss-' + sha256('smartstore:<productOrderId>')[:16]` (UNIQUE · 비가역 → 운영 알림·로그에 주문번호 원문이 안 나간다).
- **재사용하는 기존 것들**
  - 다시 보기 링크 `/report/<token>` · `/report/<token>/screen` · `/report/<token>/pdf` — `orders` 를 그대로 읽으므로 **추가 코드 0**. (검증: 만든 주문으로 기존 Flask `report_page` 200 확인)
  - 30일 파기 — `maintenance.purge_expired_orders()` 가 `orders` 의 `utm_source` 무관 전체를 파기(생년월일·질문·이메일·이름·PDF 파일 삭제). 시험 `test_30` 이 실제로 호출해 확인.
  - 메일 — `delivery.deliver(token)` (`build_message`·`mailer`·`email_status` claim·이벤트까지 그대로). 시험은 `checkout.mailer.send_email`만 가짜로 바꿔 전체 경로를 탄다.
  - 운영 알림 — 기본 `alert_fn=None` 이면 `alerts.notify_operator("smartstore_order_stopped", …)` 로 기존 운영 웹훅/디스코드 훅을 쓴다(개인정보 0 · 주문번호 끝4자리만).
  - 무개인정보 결제 통계 — 주문 생성 뒤 `db.record_payment_stat(token, 'paid')`.
- 같은 checkout.db 안에 **폴러 진행 상태표 2개**만 더 둔다(주문 장부 아님 · 원문 개인정보 없음):
  - `smartstore_state` — `product_order_id`(PK) · `stage` · `reason` · `order_token` · `email_masked` · `meta_json`
  - `smartstore_events` — 폴러 감사 로그(마스킹만)
  - 커서는 기존 `meta` 표의 `smartstore_cursor` 키를 재사용(`db.meta_get/meta_set`).

주문 필드(orders) 주요 값 — 래피드·PayPal 주문과 나란히:

| 컬럼 | 값 |
|---|---|
| `order_token` | `secrets.token_urlsafe(24)` 주문마다 고유 |
| `payment_id` | `ss-<sha256[:16]>` |
| `idempotency_key` | `smartstore:<productOrderId>` ← **중복 방지 열쇠** |
| `product_id` / `topic` | `newyear_990`·`topic_9900`·`topic_19800` / `newyear`·`love`·… |
| `amount` | 스마트스토어 판매가(2,990 / 9,900 / 19,800) — `unitPrice`와 교차검증 |
| `status` | `paid` (취소 시 `cancelled`) |
| `requested_pay_method` / `paid_method` | `smartstore` |
| `entry_channel` / `utm_source` / `utm_campaign` | `direct` / **`smartstore`** / `product_id` |
| `deliverable_type` | `screen`(신년 2,990) / `pdf`(9,900·19,800) |
| `pdf_status` · `screen_status` · `email_status` | `none` 에서 시작 → 이 폴러가 `ready`/`sent` 로 올린다 |
| `paid_at` · `created_at` · `updated_at` | UTC ISO 초(기존 `db.now_iso()` 와 같은 형식 — 30일 파기 비교가 문자열로 맞는다) |

> 왜 `queued` 가 아니라 `none` 에서 시작하나 — 라이브 체크아웃 `GenerationWorker._recover()` 가
> `pdf_status IN ('queued','processing')` 주문을 자기 큐로 집어 가므로, 스마트스토어 주문을
> 같은 `orders` 표에 넣어도 기존 워커와 이중 처리되지 않게 하려는 것이다(생성·메일은 이 폴러가 한다).

### 2.2 고객 입력 파서 분리 — `input_parser.py`

- `input_parser.parse_customer_input(raw_order) -> dict` **하나**가 계약이다. 네이버가 어떤 칸으로 받든(배송 메모 `shippingMemo` / 옵션 `productOption` / 별도 폼 / 다른 필드명) **이 파일 몸통만** 바꾸면 `smartstore.py` 는 그대로다.
- 반환: `email, name, birth{calendar,y,m,d,leap}, time, unknownTime, gender, city, status, worries[], topic_in_memo, warnings[], source`.
- **읽기만 한다**: 값이 없으면 `None` 으로 돌려주고(성별·도시·상황·이름), 상품별 필수 여부(신년은 이름·성별·도시 없어도 됨 / 19,800원 갈래 필수 / 갈래 불일치)는 `smartstore.validate_customer_input` 이 판단한다.
- 해석 불가·누락은 `InputParseError(code)` → `needs_attention`: `EMAIL_MISSING` · `EMAIL_DOMAIN_TYPO` · `BIRTH_*` · `TIME_MISSING` · `TIME_UNPARSEABLE` · `CITY_UNKNOWN` (v1 의 `MemoError` 이름은 `MemoError = input_parser.InputParseError` 별칭으로 유지).
- 지금 구현은 v1 의 배송메모 파서를 그대로 옮긴 것(번호/불릿/라벨 두 줄/날짜 5종/`오전 7시 30분`/`모름`/73개 도시).

### 2.3 시험 5가지 추가 (기존 31건 유지)

| 리뷰 요구 | 시험 | 확인 내용 |
|---|---|---|
| ① 메일 성공(`mailed`) + `dispatch`만 실패 → 재생성·재메일 0, `dispatch`만 재시도 | `test_32_mail_ok_dispatch_only_fail_no_regen_no_remail` | 1차: 메일 `email_status='sent'`, dispatch 500×3 → stage `mailed`. 2차: `gen_calls` 1 그대로 · `mail_calls` 1 그대로 · `mail_sent` 1 · `dispatch_calls` 2 → `dispatched`. 주문 1건 그대로(`pdf_status=ready`, `email_status=sent`), 이벤트 `dispatch_retry_later`→`dispatched` |
| ② PDF/화면 생성 중 손님 취소 → **메일 발송 직전** 재확인 후 발송 중단 + 알림 | `test_35_canceled_during_generation_stops_before_mail` | PDF 생성 직후 `productOrderStatus=CANCEL_REQUESTED`(A) · `claimStatus=CANCEL_REQUEST`(B) 로 바뀐 2건 → 둘 다 `ORDER_CANCELED_BEFORE_MAIL` · 메일 0통 · dispatch 0 · 주문 `status='cancelled'` + `cancelled_at` · 알림 2건. `seq` 로 "PDF 뒤 재확인 query, mail 없음" 순서 확인 |
| ③ 수량 2개 이상 / 한 주문에 상품 2개 → 짐작 않고 즉시 멈춤 + 알림 | `test_33_quantity_two_or_two_products_in_one_order_blocked` | `quantity=2` → `QUANTITY_NOT_ONE`. 같은 `orderId` 에 서로 다른 `productOrderId` 2개 → 둘 다 `MULTI_PRODUCT_ORDER`. 주문 0건 · 생성/메일/dispatch 0 · 알림 3건 |
| ④ 상품-메모 주제 불일치 / 프리미엄(19,800) 주제 미선택 → 즉시 멈춤 + 알림 | `test_34_topic_mismatch_and_premium_topic_missing_blocked` | `ss-love-9900` + 메모 갈래 `재물` → `TOPIC_MISMATCH`. 주제 선택형 `ss-19800` + 갈래 없음 → `TOPIC_NOT_SELECTED`. 알림 2건 · 주문 0건. 대조군: 같은 `ss-19800` 이라도 메모에 `재물` 이 있으면 정상 `dispatched`(topic=wealth) |
| ⑤ 멈춘 주문 알림이 **즉시(늦어도 2~3분 이내, 10분 SLA 안)** | `test_36_stopped_order_alert_within_three_minutes` | 결제 08:59:00 → 08:59:30 폴링(아직 이벤트 없음, 알림 0) → 09:00:00 폴링에서 감지·차단·알림이 **같은 사이클 안에서**(sleep 0회) 발동. 3건 각각 알림 `at`−`결제시각` ≤ 180초(< 600초 SLA). 다음 폴링에서 재알림 0(1건당 1회). 기본 `alert_fn=None` 이 `alerts.notify_operator("smartstore_order_stopped", None, …)` 를 부르는지도 확인 |

### 2.4 GitHub `qa/smartstore-poller/` 푸시

`smartstore.py` · `input_parser.py` · `test_smartstore.py` · `README.md` · `test_run.log` (비밀값·가게정보·토큰 0건 확인 후).

## 3. 요구 12케이스 ↔ 테스트 매핑 (기존 31건, 전부 PASS)

| 요구 케이스 | 테스트 |
|---|---|
| 정상 **신년 2,990원**(고유 토큰 웹 화면 링크, PDF 0) | `test_03`, `test_09` |
| 정상 **연애 9,900원**(PDF 첨부) | `test_04` |
| 정상 **재물 9,900원**(불릿 메모·`오전 7시 30분`) | `test_05` |
| 정상 **프리미엄 19,800원**(고민 3개) | `test_06` |
| **음력/윤달** (1990 음력 윤5월 12일 · 뉴욕) | `test_07` |
| **시각 모름** | `test_08` |
| **중복 productOrderId** 차단 | `test_10` |
| **`@gmai.com` 오타** 차단 | `test_11` |
| **이메일 누락** 차단 | `test_12` |
| **메일 실패 시 dispatch 0회** | `test_15` |
| **API 429 / 500 / 401 재시도 안전성** | `test_19`, `test_20`, `test_21`, `test_22`, `test_02` |

추가 검증(같은 파일): `test_01` OAuth 공식 벡터 · `test_13` 가격/코드 차단 · `test_14` 비결제·취소 이벤트 필터 ·
`test_16` 메일 일시 실패 후 성공 · `test_17`/`test_18` 생성 재시도·실패 차단 · `test_23` 커서 계산 ·
`test_24` 페이지네이션·30건 배치 · `test_25` dispatch 재시도(메일 0) · `test_26` dispatch 중복/거절 코드 ·
`test_27` dispatch 가드(`stage=='mailed'` 만) · `test_28` 메모 형식 변형·오류 차단 · `test_29` 개인정보 마스킹·DB 600 ·
`test_30` 30일 파기(기존 maintenance 재사용) · `test_31` 재시작 복구(mailed 에서 dispatch 만).

## 4. 구현 요약

### 4.1 상태머신 (v2)

```
detected ──상세조회·입력파싱·검증──▶ parsed ──생성──▶ generated ──재확인·메일──▶ mailed ──dispatch──▶ dispatched
   │                                   │                 │                        │
   └──────────── 어느 단계든 실패·차단 → needs_attention + reason + 즉시 알림 ────┘
```

- `detected` — last-changed-statuses 에서 새 `PAYED` 이벤트를 받아 **상태표에만** 등록(원문 메모 저장 안 함). 상세 조회가 실패하면 커서를 전진시키지 않아 다음 폴링이 같은 구간을 다시 본다.
- `parsed` — 상세 → 필터 → 수량/2상품 → 상품코드·가격 → `input_parser.parse_customer_input` → 갈래 확정 → 상품별 검증 → `latpeed.parse_draft_input` 재검증 → **orders 표에 주문 1건 생성**.
- `generated` — 신년 2,990=화면 데이터(`pdfgen.build_screen_data`) / 9,900·19,800=PDF(`pdfgen.render_for_order`) → orders 에 `ready` 반영.
- `mailed` — **메일 직전 `product-orders/query` 로 주문 상태를 한 번 더 확인** → 취소/클레임이면 `ORDER_CANCELED_BEFORE_MAIL`(주문 `status='cancelled'`) → 아니면 `delivery.deliver`(초기+3회 재시도 1·5·15초, `email_status='sent'` 확인 뒤에만 다음).
- `dispatched` — `deliveryMethod="NOTHING"`, `dispatchDate = 호출시각−3초` ISO ms+09:00. 성공 `successProductOrderIds` 또는 이미-발송처리 코드만 종결. 일시 오류는 `mailed` 유지 → 다음 폴링에서 **dispatch 만** 재시도.
- 구조적 불변식: `_step_dispatch` 는 `stage == 'mailed'` 가 아니면 `RuntimeError`(호출 카운터 증가 전).
- `process_queue` 는 사이클 시작 시 대상 id 를 고정(같은 폴링에서 같은 주문을 두 번 집지 않음).

### 4.2 멈춤 사유코드 (needs_attention → 즉시 알림)

`EMAIL_MISSING` · `EMAIL_DOMAIN_TYPO` · `BIRTH_*` · `TIME_MISSING` · `TIME_UNPARSEABLE` · `NAME_MISSING` · `GENDER_MISSING` ·
`CITY_MISSING` · `CITY_UNKNOWN` · `STATUS_MISSING` · `STATUS_UNRECOGNIZED` · `TOPIC_MISMATCH` · **`TOPIC_NOT_SELECTED`** ·
`PRICE_MISMATCH` · `UNKNOWN_PRODUCT_CODE` · **`QUANTITY_NOT_ONE`** · **`MULTI_PRODUCT_ORDER`** · `ORDER_NOT_PAYED_OR_CLAIMED` ·
`NOT_PAYED_EVENT` · `DETAIL_INVALID` · `DUPLICATE_ORDER_ROW` · `GENERATION_FAILED` · `MAIL_FAILED` · **`ORDER_CANCELED_BEFORE_MAIL`** ·
`DISPATCH_FAILED`

### 4.3 상품 코드 ↔ 갈래

`ss-newyear-2990` → 신년(화면) / `ss-{love,wealth,work,relation,baby}-9900` → 9,900 PDF / `ss-…-19800` → 19,800 PDF.
`ss-19800` → 19,800 **주제 선택형(단일 상품)** — 갈래를 메모의 `갈래`에서 읽는다. 없으면 `TOPIC_NOT_SELECTED` 로 멈춘다(④).
가격은 `SMARTSTORE_PRICES = {newyear_990: 2990, topic_9900: 9900, topic_19800: 19800}` 로 `unitPrice` 와 교차검증(로컬 참고본 config 는 12-24 스냅샷이라 990원).

### 4.4 개인정보

- 원문(이메일·이름·생년월일·질문)은 **orders 표에만**(DB 파일 600 · `os.chmod`). `input_parser` 는 읽고 바로 넘기며, 메모 원문은 DB에도 남기지 않는다(상태표엔 마스킹 이메일만).
- `smartstore_events`·상태표 `meta_json`·알림·로그: 이메일 `p***@g***.com`, 주문번호 `…0080`, `scrub_text` 로 이메일/전화 제거.
- `orders.payment_id` 는 `ss-<sha256[:16]>` 라 운영 알림(`alerts.notify_operator` 는 `payment_id` 를 주문코드로 싣는다)에도 네이버 주문번호 원문이 안 나간다.
- 30일 뒤 파기는 기존 `maintenance.purge_expired_orders` 가 orders 를 비운다(시험 `test_30`).

### 4.5 OAuth·API (v1 그대로)

`build_token_form`(bcrypt 서명 → standard base64, form-urlencoded, `grant_type=client_credentials`, `type=SELF`, `account_id` 없음 · 네이버 공식 예시 벡터와 바이트 일치) → 3시간 캐시, 만료 30분 전 재발급, 401 `GW.AUTHN` 재발급 1회 재시도.
`last-changed-statuses`(`lastChangedFrom=cursor−2분`, `limitCount=300`, `more.moreFrom/moreSequence` 페이지) → 로컬 필터(`PAYED`·`claimStatus` 없음·`lastChangedType∈{PAYED,None}`) → `product-orders/query` 30건 배치.
429 → 1초 대기 후 재시도(최대 3회) / 5xx·네트워크 → 0.5·1.0·2.0초 백오프 / 400·403 즉시 실패.

## 5. 미확인 가정 (실제 스토어 오픈·네이버 답신 후 확정 필요)

1. **네이버 수집 방식(배송 메모 vs 옵션 등)** — 아직 답신 전. 지금 파서는 배송 메모(`shippingMemo`) 8줄 템플릿+변형을 가정한다. 답신이 오면 `input_parser.py` 만 교체.
2. **실제 `shippingMemo` 필드 포맷** — 줄바꿈 보존 여부·4,000바이트·배송없음 주문서 입력 경로는 실주문 1건으로 확정.
3. **`ss-19800` 주제 선택형 코드** — 프리미엄을 단일 상품으로 등록해 갈래를 메모에서 받는 경우를 가정한 코드(④ 시험용). 상품을 갈래별 코드(`ss-love-19800` …)로 등록하면 쓰지 않는다.
4. **`last-changed-statuses` 의 `more` 위치**(`data.more`/최상위 둘 다 읽게 방어), **발송처리 중복 코드 문자열**(`ALREADY`/`DUPLICATE`/`이미…발송` 추정).
5. **서버 `bcrypt` 설치** 확인 필요(없으면 토큰 발급 시 `BCRYPT_MISSING`).
6. **1시간 지연 알림 중복** — 메일 실패 등으로 멈춘 주문은 즉시 알림 + 1시간 뒤 기존 `delivery_delay_1h` 가 한 번 더 알린다(운영자 알림 전용).
7. **프로덕션 배치 시 확인** — `maintenance.process_overdue_refunds` 의 자동환불(포트원) 경로는 `lt-`·`ss-` 구분 가드가 없다. 이번 코드는 생성 실패 시 `pdf_status='failed'` 를 쓰지 않아 그 경로를 타지 않지만, 라이브 배치 때 `ss-` 주문 제외 한 줄을 함께 검토해야 한다.

## 6. 프로덕션 배치 순서(후속 · 아직 안 함)

1. 스마트스토어 심사 승인 → 커머스API센터 가입·애플리케이션 등록(서버 IP 등록, API 그룹 `주문 판매자`).
2. `smartstore.py` → `checkout/smartstore.py`, `input_parser.py` → `checkout/smartstore_input_parser.py`(또는 `checkout/input_parser.py`) 복사 + 상주 프로세스 `smartstore_worker.py`(systemd). `NAVER_COMMERCE_CLIENT_ID/SECRET` 는 env(600)만.
3. 커서·상태표(`smartstore_state`·`smartstore_events`)는 checkout.db 안에 자동 생성(마이그레이션은 `init_db`).
4. 실주문 1건으로 토큰→폴링→파싱→PDF→메일→dispatch 전 구간 실측 → 문구 확정.
