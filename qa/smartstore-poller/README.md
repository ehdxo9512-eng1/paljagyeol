# 스마트스토어 주문 폴러 v4 (`smartstore.py` + `input_parser.py` + `test_smartstore.py`)

> **완전 격리 작업 폴더**: `work/paljagyeol/smartstore-poller-v4/`
> 라이브 서버 수정 **0** · 실제 네이버 API 호출 **0** · 실제 메일 발송 **0** · 실제 PDF 생성 **0** · 지출 **0원**
> v3: `work/paljagyeol/smartstore-poller-v3/` (GitHub `qa` `27c699b`, 46 tests) · 이 문서는 **v4**(클로드·뮤즈 v3 검수 8건 반영)
> 근거 문서: `work/paljagyeol/smartstore-launch/AUTO_DISPATCH_PLAN.md` · `CATALOG.md` · `MOCK20_REPORT.md`
> v3 검수 원문: Discord `#머니마니머니` 클로드 `1587342254018666498`(05:31Z) · 뮤즈 `1587344793011232902`(05:41Z) ·
> 클로드 `1587344906421018719`(05:41Z) · 뮤즈 `1587347267294334997`(05:51Z) · 클로드 `1587347650649399484`(05:52Z)

## 1. 결과 한 줄

- **`python3 test_smartstore.py` → 53 tests / 53 PASS / 0 FAIL (4.7초)** — 가짜 주문(mock) 단위 시험.
- **시험 기준 = 라이브 서버와 같은 최신 코드 사본** (iwinv `/opt/paljagyeol/checkout-server/checkout`, 2026-12-29 15:02 KST 읽기 전용 복사 · `.env`/DB/비밀값 제외).
- 기존 46건 유지(test_38(d)만 v4 「채워서 진행」으로 갱신) + v4 신규 7건(`test_47`~`test_53`).
- GitHub `qa/smartstore-poller/`: `README.md` · `smartstore.py` · `input_parser.py` · `test_smartstore.py` · `test_run.log` · `live_server_code_manifest.json`.

| 파일 | 설명 |
|---|---|
| `smartstore.py` | 폴러·상태머신·상품검증·API 클라이언트·**1:1 손님 안내 문구 템플릿**·기본 고민 채움(프로덕션 배치 시 `checkout/smartstore.py` 후보) |
| `input_parser.py` | **고객 입력 파서 어댑터** — `productOption`(선택 옵션) 우선 + `shippingMemo` → `parse_customer_input(raw_order)` |
| `test_smartstore.py` | 가짜 transport/mailer/PDF/화면 생성기를 주입한 unittest (53케이스) |
| `test_run.log` | 최종 테스트 실행 로그 (`Ran 53 tests … OK`) |
| `live_server_code_manifest.json` | 시험에 쓴 라이브 서버 코드 사본의 파일별 md5·바이트·mtime (2026-12-29 15:02 KST 기준) |

```bash
cd work/paljagyeol/smartstore-poller-v4
python3 test_smartstore.py        # 표준 unittest · pytest 불필요 · 약 4.7초
```

## 2. 시험 기준 라이브 서버 코드 사본 (v4 ①)

- **출처**: iwinv 서버(읽기 전용 SFTP) — `/opt/paljagyeol/checkout-server/checkout/*.py`(+`reviews_schema.sql`)만 복사. `.env`·DB·비밀값·템플릿 없음.
- **복사 시각**: **2026-12-29 15:02 KST**. 사본 위치: `work/paljagyeol/smartstore-poller-v4/checkout-server/checkout/` (전체 md5는 `live_server_code_manifest.json`).
- **서버 코드 최신 수정**: `app.py` **2026-12-29 10:44 KST** (사본 중 가장 최근). 옛 12/22–23 로컬 스냅샷(`work/paljagyeol/checkout-server`)이나 12/24·12/27 사본은 **쓰지 않는다**.

| 파일 | md5 | 서버 mtime (KST) |
|---|---|---|
| `latpeed.py` (파서·초안검증) | `2cb644359f4c58106505b9d7603610c6` | 2026-12-27 14:17 |
| `config.py` | `a44cca80a1aebafcfedb622eb9de6d8f` | 2026-12-28 13:03 |
| `app.py` | `34c2fbeeac8b5781f70eca2d4f74196c` | **2026-12-29 10:44** |
| `db.py` | `40b4f8c6fa3b0f4b84985b9c1fe2fccb` | 2026-12-28 07:50 |
| `delivery.py` | `547d52a959815152167dc510a6d5f305` | 2026-12-28 13:03 |
| `maintenance.py` | `76a89c2811fa7113a0b1bb4cb571be59` | 2026-12-28 07:50 |
| `pdfgen.py` | `9b2fa0016e15a0e696c9cd501d424cf9` | 2026-12-27 07:33 |
| `alerts.py` | `d369bf4a5d1e9e42ec7d21c58c1c7499` | 2026-12-24 19:13 |
| `mailer.py` | `cb30cd448d6d95d9e0fb3e611b293f86` | 2026-12-23 13:25 |
| `latpeed.py` 외 19개 전체 | `live_server_code_manifest.json` | — |

- `smartstore.py`·`input_parser.py` 의 `checkout-server` 탐색 순서를 **`여기/checkout-server` 우선**으로 바꿔, 시험이 옛 로컬 스냅샷이 아니라 이 라이브 사본으로 돌게 했다. (`test_53` 이 로드된 `checkout.latpeed` 의 md5를 매니페스트와 대조)
- **`parse_draft_input` 에는 손님 원문이 아니라 이미 매핑한 정규 상태 문구를 넘긴다**: 라이브 `latpeed.parse_draft_input` 은 옛 별칭 `솔로`를 모른다(`LOVE_STATUS_UNRECOGNIZED`). `_step_parse` 에서 `resolve_status_label` 로 `지금은 혼자예요` 로 바꾼 뒤 `build_draft_body(statusLabel=…)`·`parse_draft_input` 에 넘긴다. → `test_28`·`test_37` 이 라이브 사본에서도 PASS, `test_53` 이 스파이로 `seen == ["지금은 혼자예요"]` 확인.

## 3. v4 반영 8건 ↔ 구현 ↔ 시험

### ① 라이브 서버와 동일한 최신 코드 사본으로 시험

- §2 참고. `test_53_poller_runs_on_live_server_copy_and_passes_canonical_status`.
- 정규 상태 문구 전달: `smartstore.py` `_step_parse` — `status_label = resolve_status_label(topic, f["status"])` → `f["status"] = status_label` → `build_draft_body` → `latpeed.parse_draft_input`.
- `test_53` 은 `parse_draft_input` 을 스파이로 감싸 `body["statusLabel"] == "지금은 혼자예요"` 를 확인하고, 원문 `솔로`를 직접 넘기면 라이브 검증이 거부하는 것도 함께 확인한다.

### ② 프리미엄 고민 3개 번호 라벨(`고민1:`/`고민2:`/`고민3:`) 파싱 + 메타 라벨 제외

- `input_parser._expand_numbered_worry_labels`: 한 줄에 이어 적은 `고민1: A 고민2: B 고민3: C` 를 라벨 앞에서 줄로 나눈다. `고민 1:` 처럼 띄어 쓴 라벨도 `고민1:` 로 정규화.
- `input_parser._LABEL_RE`: 라벨 끝에 숫자 꼬리(`고민1`·`질문2`·`고민①`)를 허용하되 `20:30`·`PM 2:30` 같은 시각은 라벨로 오해하지 않는다.
- `_is_meta_key`: `이메일`·`생년월일`·`시각`·`성별`·`태어난 도시`·`이름`·`상황`·`주제` 등 라벨이 붙은 줄은 **고민 후보에서 제외**. 자유 글 fallback(`_extract_worries`)도 메타 라벨 줄은 빼고, 한 줄에 다른 칸과 섞인 경우에만 `?`·질문 꼴 조각만 남긴다.
- 시험: `test_47`(1) · `test_48_premium_numbered_labels_and_meta_label_lines_excluded`.
  - `고민1: 언제 돈이 모일까요 고민2: 이직해도 될까요 고민3: 결혼은 언제쯤일까요` → worries 정확히 3개, `questions_json` 3개, `태어난 도시` 답 없음.
  - `태어난 도시: 대전`·`성별: 남`·`이름: 홍길동`·`이메일: …` 줄이 있어도 고민에 새지 않음(메타 줄만 있는 메모는 worries `[]`).

### ③ 쉼표/한 줄 고민 분리 + 부족·빔 시 기본 고민 채움

- `input_parser._split_worry_parts`: `고민:` 한 줄 값에서
  - 물음표(`?`/`？`)가 2회 이상이거나, 쉼표(`,` `，` `、` `;` `；`)로 나뉜 조각 중 질문 꼴(`_QUESTION_RE`)이 2개 이상이면 쉼표에서 분리.
  - 물음표만 여러 개면 `?` 뒤 공백에서 분리. `/`·`|` 나열은 기존처럼 분리.
  - 예: `돈 언제 모여요?, 이직해도 될까요?, 결혼해도 될까요?` → `["돈 언제 모여요?", "이직해도 될까요?", "결혼해도 될까요?"]`
- `smartstore.fill_default_worries(topic, product_id, worries)`: 고민이 모자라거나 비면 **멈추지 않고** 그 주제의 대표 기본 고민 `latpeed.SUGGESTED[topic]` 으로 채운다. 19,800원=3개, 9,900원=1개, 신년=없음. 손님 고민과 글자·핵심어·뜻이 겹치면(`latpeed._q_overlap`) 다음 후보로 넘어가고, 자리가 모자라면 2차로 겹침을 풀고 채운다.
- 시험: `test_49_one_line_comma_worries_split_and_default_fill_without_stop` — 분리(물음표 3개·물음표 없이 쉼표 3개), 프리미엄 1개→3개 채움(첫 고민 유지·나머지 `SUGGESTED[topic]`), 고민 라인 없음→대표 3개, 9,900원 빈 고민→대표 1개, 알림 0건.

### ④ 시각과 도시가 같은 줄(`오후 2시 30분 부산`)일 때 도시 추출

- `input_parser._city_from_text`: 시각·생년월일 토큰이 있는 줄에서 날짜·시각·양력/음력·성별·이메일 조각을 걷어낸 낱말만으로 73개 도시 이름(`latpeed.parse_city_text`)을 찾는다. 라벨(`태어난 곳`/`도시`)·옵션 도시가 없을 때만 사용.
- 도시가 아예 없으면 `validate_customer_input` 이 기존처럼 **서울** 기본.
- 시험: `test_50_city_on_same_line_as_time_and_seoul_default` · `test_47`(2).
  - `1993/12/01 양력 오후 2시 30분 부산` → `city=부산`, `time=14:30`, `birth_json.city=부산`(서울 아님).
  - `태어난 시각: 오후 2시 30분 대구` → `city=대구`.
  - 도시 없음 → `city=None` → 주문 계산 `서울`.

### ⑤ 서로 다른 이메일 2개 → 무조건 `EMAIL_MISMATCH` + 알림

- `input_parser.parse_customer_input`: 옵션 이메일 + 메모의 모든 이메일 + 옵션 글의 모든 이메일을 정규화해 모으고, **서로 다른 이메일이 2개 이상이면 어디에 있든** `EMAIL_MISMATCH` 로 멈춘다(짐작 금지). 같은 이메일을 두 번 적은 것은 통과.
- 시험: `test_51_two_different_emails_always_stop_with_alert`(메모 두 개 · 옵션≠메모 · 같은 메일 반복은 통과 · 주문 전 구간 멈춤+알림+주문행 0) · `test_37`(e,f) · `test_47`(4).

### ⑥ `WORRY_MISSING` → 「채워서 진행」 확정

- `validate_customer_input` 의 `WORRY_MISSING` 차단을 **제거**하고 `fill_default_worries` 로 채워 진행. **고민 확인 문구는 쓰지 않는다**(`customer_reply_for("WORRY_MISSING") is None`).
- 고민 외의 경계 — `EMAIL_*` · `BIRTH_*` · `TIME_APPROX_AT_BOUNDARY` · `TIME_BOUNDARY_AMBIGUOUS` · `TIME_AMBIGUOUS_AMPM` · `CITY_UNKNOWN` · `QUANTITY_NOT_ONE` · `MULTI_PRODUCT_ORDER` — 는 그대로 멈추고 알림.
- 시험: `test_38`(d 갱신) · `test_49`(c,d,e) · `test_52`.

### ⑦ 멈춤 알림에 1:1 손님 안내 문구 템플릿(`customer_reply_template`) 자동 첨부

- `smartstore.py` — 클로드 확정 문구 그대로 상수화:
  - 앞 `안녕하세요, 팔자결이에요. 주문 고맙습니다.` · 뒤 `알려 주시면 10분 안에 만들어 보내 드릴게요.`
  - `CUSTOMER_REPLY_PRIVACY_NOTE`: “손님의 생일·이메일을 답글에 다시 적지 말고, 다른 사람이 볼 수 있는 상품 문의가 아닌 1:1 문의로만 물어보세요. 답이 없으면 책을 만들지 말고 다음 날 한 번 더 물어보세요.”
- `customer_reply_for(code)` 매핑:

| 사유코드 | 문구(본문) |
|---|---|
| `EMAIL_MISSING` · `EMAIL_DOMAIN_TYPO` · `EMAIL_MISMATCH` | 받으실 이메일이 비어 있거나 주소가 조금 달라 보여요. 이메일 주소를 한 번만 다시 적어 주세요. |
| `TIME_APPROX_AT_BOUNDARY` | 밤 11시를 넘으면 사주의 날짜가 바뀌어요. 태어난 시각이 11시 전인지 뒤인지 알려 주세요. 모르시면 모른다고 적어 주셔도 돼요. |
| `TIME_BOUNDARY_AMBIGUOUS` | 자정 앞뒤로 날짜가 헷갈리기 쉬워요. 적어 주신 날의 밤 12시가 하루가 시작될 때인지 끝날 때인지 알려 주세요. |
| `TIME_AMBIGUOUS_AMPM` | 태어난 시각이 오전인지 오후인지 알려 주세요. |
| `CITY_UNKNOWN` | 태어난 도시를 찾지 못했어요. 가까운 큰 도시 이름을 알려 주세요. |
| `BIRTH_INVALID_DATE` · `BIRTH_LUNAR_DATE_INVALID` · `BIRTH_LUNAR_LEAP_INVALID` · `BIRTH_LUNAR_LEAP_AMBIGUOUS` · `BIRTH_OUT_OF_RANGE` | 적어 주신 생년월일이 달력에 없는 날이에요. 양력인지 음력인지와 함께 다시 알려 주세요. |
| `QUANTITY_NOT_ONE` · `MULTI_PRODUCT_ORDER` | 주문이 두 건이라, 한 권씩 어떤 정보로 만들지 알려 주세요. 같은 상품을 잘못 두 번 주문하셨다면 하나는 취소해 드릴게요. |

- 알림 payload(`alert_fn`)에 `customer_reply_kind` · `customer_reply_template` · `customer_reply_privacy_note` 가 붙고, 웹훅 경로(`alerts.notify_operator`)는 메시지 끝에 `↪ 1:1 손님 안내: <문구>` 를 붙여 extra 에도 같은 값을 싣는다. 개인정보·주문번호 원문 없음(끝 4자리 마스킹 유지).
- 시험: `test_52_customer_reply_templates_mapped_on_stop_alerts` — 10개 코드 문구·앞뒤·주의 메모, 실제 주문 7가지(`EMAIL_DOMAIN_TYPO`·밤 11시쯤·자정쯤·오전오후 없음·`CITY_UNKNOWN`·`BIRTH_INVALID_DATE`·`QUANTITY_NOT_ONE`) 알림 첨부, `GENDER_MISSING`·`WORRY_MISSING` 은 템플릿 없음.

### ⑧ 뮤즈 5개 필수 테스트 원문 그대로

`test_47_muse_five_required_inputs_verbatim` (원문 상수 `MUSE_FIVE`):

| # | 원문 | 기대값 | 결과 |
|---|---|---|---|
| 1 | `고민1: 언제 돈이 모일까요 고민2: 이직해도 될까요 고민3: 결혼은 언제쯤일까요` | 고민 3개 그대로, `태어난 도시` 답 금지 | PASS — worries·questions 3개, `태어난 도시` 없음, city 부산 |
| 2 | `1993/12/01 양력 오후 2시 30분 부산` | 부산 계산(서울 아님) | PASS — city 부산, time 14:30 |
| 3 | `고민: 돈 언제 모여요?, 이직해도 될까요?, 결혼해도 될까요?` | 고민 3개 분리 | PASS — `["돈 언제 모여요?", "이직해도 될까요?", "결혼해도 될까요?"]` |
| 4 | 이메일 두 개 서로 다름 | 멈춤+알림(문구 포함) | PASS — `EMAIL_MISMATCH` · needs_attention · 주문행 0 · 템플릿 첨부 |
| 5 | `솔로` 입력 | 최신 라이브 사본 기준 통과 | PASS — 정규 문구 `지금은 혼자예요` 로 매핑해 `dispatched` |

### 기존 시험 중 갱신한 것

- `test_38(d)`: v3 `고민: 없음 → WORRY_MISSING 멈춤` → **v4 채워서 진행**(9900 연애 대표 고민 1개, `dispatched`, 알림 0건). 함수명 `test_38_..._missing_worry_fills`.

## 4. v4 시험 목록 (53)

| 번호 | 내용 |
|---|---|
| 01–36 | v1·v2 기존 (OAuth 서명·토큰, 해피패스, 중복/차단, 메일·발송 불변식, API 재시도, 커서, 파서·개인정보, 발주확인 등) |
| 37–46 | v3 신규 (옵션 우선·별칭, 고민/주제 분리, 뮤즈 10예시, 주문별 예외 격리, 3분 알림 2종, 24h 분할 폴링 2종, baby 코드 제거, confirm 미호출) |
| 47 | 뮤즈 5개 필수 원문 그대로 |
| 48 | 프리미엄 고민1/2/3 번호 라벨 + 메타 라벨 줄 제외 |
| 49 | 쉼표 한 줄 고민 분리 + 부족·빔 시 대표 고민 채움(멈춤 없음) |
| 50 | 시각과 같은 줄의 도시 추출·서울 기본 |
| 51 | 서로 다른 이메일 2개 → `EMAIL_MISMATCH` + 알림 |
| 52 | 멈춤 알림 1:1 손님 문구 템플릿 매핑 + 개인정보 주의 메모 |
| 53 | 라이브 서버 사본(md5) 기준 실행 + 정규 상태 문구 전달 |

## 5. v3→v4 바뀐 입력 규칙

| 항목 | v3 | v4 | 이유 |
|---|---|---|---|
| 고민 3개 라벨 | `고민1:` 미지원(한 줄이면 `태어난 도시` 가 고민으로) | `고민1/2/3:` 정확히 3개, 메타 라벨 줄 제외 | 리뷰 ② |
| 고민 부족/빔 | 9900·19800 고민 없으면 `WORRY_MISSING`+알림 | **대표 기본 고민(SUGGESTED)으로 채워 진행** | 리뷰 ③⑥ |
| 쉼표 한 줄 고민 | 한 덩어리 | 물음표 여러 개·질문 꼴 쉼표 나열 분리 | 리뷰 ③ |
| 도시 | `태어난 곳` 라벨·옵션만 | + 시각·생년월일 같은 줄(`… 오후 2시 30분 부산`) | 리뷰 ④ |
| 이메일 2개 | 옵션≠메모만 감지 | 어디에 있든 서로 다른 2개면 `EMAIL_MISMATCH` | 리뷰 |
| 상태 문구 전달 | 손님 원문을 `parse_draft_input` 에 그대로 | 매핑된 정규 문구 전달 | 리뷰 ① |
| 멈춤 알림 | 사유코드·메모만 | + `customer_reply_template`·`customer_reply_privacy_note` | 리뷰 ⑦ |

## 6. 미확인 가정 (v3 그대로 · 실주문 후 확정)

1. **옵션 이름**(`주제` · `지금 상황` · `성별` · `태어난 곳` · `이름(표지)` · `풀이를 받으실 이메일`) — 상품 등록 옵션명과 일치해야 한다.
2. **네이버 수집 방식 최종 답신** — 대기. `input_parser.py` 하나만 교체하면 `smartstore.py` 는 그대로다.
3. **실제 `shippingMemo` 줄바꿈·4,000바이트**, `productOption` 실제 문자열 형식.
4. **`last-changed-statuses` `more` 위치**, 발송처리 중복 코드 문자열.
5. **서버 `bcrypt` 설치** 확인 필요(없으면 `BCRYPT_MISSING`).
6. **프로덕션 배치 시** `maintenance.process_overdue_refunds` 의 자동환불 경로 `ss-` 주문 제외 검토.

## 7. 프로덕션 배치 순서(후속 · 아직 안 함)

1. 스마트스토어 심사 승인 → 커머스API센터 가입·애플리케이션 등록(서버 IP 등록, API 그룹 `주문 판매자`).
2. 상품 옵션에 `지금 상황`(선택형 · 사이트 상태 문구 그대로)·프리미엄 `주제` 추가 — 상세 글 예시도 v4·네이버 답에 맞춰 교체(클로드).
3. `smartstore.py` → `checkout/smartstore.py`, `input_parser.py` → `checkout/smartstore_input_parser.py` 복사 + 상주 프로세스 `smartstore_worker.py`(systemd). `NAVER_COMMERCE_CLIENT_ID/SECRET` 는 env(600)만.
4. 커서·상태표(`smartstore_state`·`smartstore_events`)는 checkout.db 안에 자동 생성(`init_db`).
5. 실주문 1건으로 토큰→폴링→파싱→PDF→메일→dispatch 전 구간 실측 → 문구 확정.
