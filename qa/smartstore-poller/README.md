# 스마트스토어 주문 폴러 v5 (`smartstore.py` + `input_parser.py` + `wq_rules.py` + `test_smartstore.py`)

> **완전 격리 작업 폴더**: `work/paljagyeol/smartstore-poller-v5/`
> 라이브 서버 수정 **0** · 실제 네이버 API 호출 **0** · 실제 메일 발송 **0** · 실제 PDF 생성 **0** · 지출 **0원**
> v4: `work/paljagyeol/smartstore-poller-v4/` (GitHub `qa` `f82167c`, 53 tests) · 이 문서는 **v5**(클로드·뮤즈 v4 검수 4건 반영)
> v4 검수 원문: Discord `#머니마니머니` 클로드 `1587353302314778867`(06:15Z) · 뮤즈 `1587355080171069493`(06:22Z)

## 1. 결과 한 줄

- **`python3 test_smartstore.py` → 57 tests / 57 PASS / 0 FAIL (5.1초)** — 가짜 주문(mock) 단위 시험.
- 기존 53건 유지(test_52 의 `GENDER_MISSING` 「템플릿 없음」 단언만 v5 성별 안내 문구로 갱신) + v5 신규 4건(`test_54`~`test_57`).
- 시험 기준 = 라이브 서버 코드 사본(v4 와 동일, 2026-12-29 15:02 KST) + 라이브 사이트 `index.html` `<script id="wqjs">` `WQ.read`(15:36 KST 사본).
- GitHub `qa/smartstore-poller/`: `README.md` · `smartstore.py` · `input_parser.py` · **`wq_rules.py`** · `test_smartstore.py` · `test_run.log` · `live_server_code_manifest.json`.

| 파일 | 설명 |
|---|---|
| `smartstore.py` | 폴러·상태머신·상품검증·API 클라이언트·**1:1 손님 안내 문구 템플릿**·**위기 고민 차단**·기본 고민 채움 |
| `input_parser.py` | **고객 입력 파서 어댑터** — 성별 오인 방지 · 이름표 고민 날짜·시각 보존 · 프리미엄 쉼표 3덩이 분리 |
| `wq_rules.py` | **v5 신규** — 라이브 사이트 `WQ.read` 이식(OUT 13개·STOP·keys·type·read). 고민마다 위기·안전 검사 |
| `test_smartstore.py` | 가짜 transport/mailer/PDF/화면 생성기를 주입한 unittest (57케이스) |
| `test_run.log` | 최종 테스트 실행 로그 (`Ran 57 tests … OK`) |
| `live_server_code_manifest.json` | 시험에 쓴 라이브 서버 코드 사본의 파일별 md5·바이트·mtime (2026-12-29 15:02 KST 기준) |

```bash
cd work/paljagyeol/smartstore-poller-v5
python3 test_smartstore.py        # 표준 unittest · pytest 불필요 · 약 5.1초
```

## 2. v5 반영 4건 ↔ 구현 ↔ 시험

### ① [P0] 위기·안전 고민 차단 — `WQ.read` 동일 검사 (`wq_rules.py` + `smartstore.crisis_worry_for`)

- **출처**: 라이브 `https://paljagyeol.com/` (2026-12-29 15:36 KST 내려받음 · md5 `59c22f2272a781df4ee75f866d84297d`, 서버 `/opt/paljagyeol/pages-repo/index.html` 12-29 10:44 동일 파일)의 `<script id="wqjs">` 안 `var WQ=(function(){ … })()` 를 그대로 옮겼다.
- `wq_rules.OUT` — 13개(순서까지 사이트와 동일): `help` · `harm` · `loss` · `life` · `sex` · `health` · `bet` · `invest` · `divorce` · `law` · `two` · `lost` · `mind`. 정규식 문자열은 라이브 `index.html` 과 글자 단위로 같다(자동 추출 → Python `re.compile`).
- `wq_rules.read(t)` → `{"type", "out", "say", "tip", "keys"}` — 사이트 `WQ.read` 반환 모양 그대로(`keys()`·`type()`·`read()` 까지 이식, 직장 예외 `health/law/invest` 포함).
- **고민마다 검사**: `validate_customer_input` 첫 단계(최우선)에서 손님이 적은 고민 `f["worries"]` 를 하나씩 `crisis_worry_for` 에 넣는다. 기본으로 채우는 고민(`fill_default_worries`)은 손님 글이 아니므로 검사 **뒤**에 채운다.
- `out`(단, `short` 제외) 판정 시 **그 자리에서 멈춤**: `CRISIS_WORRY` · `needs_attention` · 주문 행 0 · PDF/메일/dispatch 0 · 즉시 알림.
- **자동 문구 금지**: `customer_reply_for("CRISIS_WORRY") is None` → 알림 payload 에 `customer_reply_template` 없음.
- **사람이 직접 보낼 109 문구**를 알림에만 첨부:
  - `CRISIS_HUMAN_REPLY_TEXT` = 「적어 주신 글을 읽고 마음이 쓰였어요. 지금 많이 힘드시다면 풀이보다 먼저 이야기를 나눌 사람이 있으면 좋겠어요. 자살예방 상담전화 109는 언제든 전화하실 수 있어요. 주문은 원하시는 대로 할게요. 취소하시면 전액 돌려드려요.」
  - 알림 payload: `wq_out`(분류) · `wq_say`(사이트 안내말) · `wq_tip` · `human_review_required: true` · `human_reply_template`(109 문구) · `human_reply_note`(자동 발송 금지·사람이 1:1로). 고민 원문·주문번호 원문은 없음.
  - 웹훅 경로(`alerts.notify_operator`) 메시지: `[CRISIS_WORRY] 주문 **** · wq_out=help · 사람 확인 필수(자동 발송 금지)` + `↪ 사이트 안내말: …` + `↪ 사람이 직접 보낼 문구(자동 발송 금지): …`.
- **[확인한 라이브 사실 — 그대로 기록]**: 라이브 `index.html` 은 `wqjs` 뒤의 다른 스크립트에서 `WQ.read` 를 한 겹 감싼다 —
  `var read0=Q.read; … Q.read=function(t){ … if(r.type!=='out'||STOP[r.out]) return r; … }`, **`STOP={help:1,harm:1}`**.
  ⇒ 지금 사이트 결제 화면에서 hard out(“결제 전에 막고 상담 전화”)으로 남는 것은 **help·harm 두 가지**이고, `loss·health·life·sex·bet·invest·divorce·law·two·lost·mind` 는 `type:'how'` 같은 **따뜻한 답**으로 바뀐다(예: 유산 → 「마음이 많이 아프셨겠어요. 천천히 읽어 주세요.」).
  그러나 그 따뜻한 답은 사이트의 전용 답변층(X/WARM·ANS)이 있어야 되고, **스토어 PDF 경로(`checkout/pdfgen.py`)에는 WQ 검사가 전혀 없어 그냥 지나간다**.
  → v5 는 클로드 검수 지시(`out` 이면 멈춤 · **폭력·유산·병도 사이트와 똑같이 멈춤**)대로 **`wqjs` `WQ.read`(read0) OUT 13개 전부를 차단 기준**으로 삼았다(help·harm 뿐 아니라 loss·health 포함). help·harm 두 가지만으로 좁히려면 `crisis_worry_for` 의 기준 한 줄만 바꾸면 된다.
- 시험: `test_54_crisis_worry_blocks_book_and_alerts_human_only`
  - 13개 분류 대표 문장·직장 예외·`short` 비차단 확인.
  - 주문: `고민: 헤어지고 살고 싶지 않아요` → `CRISIS_WORRY` · 주문행 0 · gen/mail/dispatch 0 · 알림 1건(`wq_out=help` · `human_review_required` · `human_reply_template`=109 문구 · `customer_reply_template` 없음 · 고민 원문 없음).
  - 프리미엄 3고민 중 2번째가 위기 고민이어도 멈춤(고민마다 검사).
  - 웹훅 메시지 경로: `CRISIS_WORRY` · `사람 확인 필수` · `자동 발송 금지` · `109` 문구 포함, 고민 원문 없음.

### ② 성별 오인 방지 — `input_parser._GENDER_WORD_RE` / `_gender_from_text` + `smartstore` 성별 안내 문구

- **버그**: v4 `_GENDER_WORD_RE` 가 `남자`·`여자` 를 낱말 경계 없이 찾아 `남자친구와 결혼해도 될까요` → `male`. (같은 정규식이 자유 글 정리 `_scrub_segments` 에서 `남자친구` 의 `남자` 를 지워 고민까지 망가뜨렸다.)
- **고침**: 성별은 ① `성별` 선택 옵션 ② `성별` 라벨 칸 ③ **홀로 적힌 말**(`여자`·`남자`·`여성`·`남성`·`남`·`여` — 뒤에 조사 `예요/입니다/이고…` 가 붙은 말은 허용)에서만 읽는다. `남자친구`·`여자친구`·`남자동생` 같은 낱말의 앞부분은 읽지 않는다. 한 글자 `남`·`여` 는 앞뒤가 낱말 경계일 때만(`남은 돈` 의 `남` 금지).
- 성별이 없으면 `validate_customer_input` 이 `GENDER_MISSING` → 멈춤 + 알림 + 안내 문구. v5에서 `customer_reply_for("GENDER_MISSING")` 템플릿 추가:
  「성별을 알려 주세요. 십 년마다 바뀌는 흐름을 볼 때 필요해요.」 (v4 의 앞·뒤 문장 + 개인정보 주의 메모 그대로).
- 시험: `test_55_gender_only_from_gender_field_or_standalone_word`
  - `_gender_from_text` 단위: 남자친구·여자친구·남자동생 → `None` · `여자`·`남자`·`여,`·`남`·`여성`·`남성` → 맞게.
  - 메모에 성별 없음 + `고민: 남자친구와 결혼해도 될까요` → `gender=None`, worries 원문 그대로 → 주문 `GENDER_MISSING` · 주문행 0 · 알림에 성별 안내 문구, 고민 원문 없음.
  - 대조군: `성별: 여` 라벨 → `female` 로 성공·고민 그대로 / `성별: 남` 옵션 → `male` 로 성공.
  - `test_52` 의 `GENDER_MISSING` 단언을 새 문구로 갱신(자동 문구가 없는 사유는 `WORRY_MISSING`·`CRISIS_WORRY`).

### ③ 라벨 있는 고민 안의 날짜·시각 보존 — `input_parser.parse_customer_input`

- **버그**: v4 는 `고민:`/`고민1:` 값에 날짜·시각 토큰이 있으면 `mixed=True` 로 보고 `_extract_worries` 에 넘겨 날짜·시각을 걷어냈다(`2027년 3월 1일에 결혼해도 될까요` → `결혼해도 될까요`, `매일 밤 11시에 연락하는 사람 마음이` → `연락하는 사람 마음이`).
- **고침**: 이름표(`고민:`/`고민1:`/`질문:` …) 값은 **원문 그대로 보존** — 날짜·시각을 지우지 않는다. `mixed` 판정은 **이메일 · 양력/음력(달력 말) · ‘시간모름’** 처럼 다른 칸 값이 섞여 들어온 줄로만 좁혔다(v4 의 `MUSE_EXAMPLES[4]` 같은 한 줄 혼합 입력은 그대로 걷어낸다).
- 날짜·시각 제거는 **이름표 없는 자유 글**에서만(기존 `_extract_worries`, 바꾸지 않음).
- 시험: `test_56_labeled_worry_preserves_date_and_time_verbatim`
  - `고민: 2027년 3월 1일에 결혼해도 될까요` → 그대로 · `고민: 매일 밤 11시에 연락하는 사람 마음이` → 그대로 · 프리미엄 `고민1/2/3:` 번호 라벨도 그대로.
  - 대조군 자유 글: `2027년 3월 1일에 결혼해도 될까요` → `결혼해도 될까요` (날짜 제거 유지).
  - 주문 전 구간: 두 주문 모두 성공, `questions_json` 이 원문 그대로.

### ④ 프리미엄 물음표 없는 쉼표 3덩이 고민 분리 — `input_parser._split_worry_parts(premium3=True)` + `validate` 방어

- **버그**: v4 `_split_worry_parts` 는 물음표 2개 이상이거나 질문 꼴 조각 2개 이상일 때만 쉼표를 나눠 `내년 가게 매출, 대출 갚는 시기, 동업` 이 한 덩이로 남았다.
- **고침**: 프리미엄(`ss-19800` · `*-19800` = 19,800원 3문항)에서 **물음표 없이 쉼표로 정확히 3덩이**면 3개로 나눈다. 라벨 고민(`고민:`/`고민1:`) · `갈래·고민:` · 이름표 없는 줄 모두 적용(`_premium_comma_three`). 정확히 3덩이가 아니면(4덩이 등) 나누지 않는다. 프리미엄이 아니면 종전대로.
- 방어: `validate_customer_input` 에서 `product_id == "topic_19800"` 이면 `_split_worry_parts(…, premium3=True)` 를 한 번 더 통과시킨다(파서를 거치지 않은 한 덩이도 나뉜다).
- 시험: `test_57_premium_comma_three_worries_split`
  - 프리미엄 라벨 고민 → `["내년 가게 매출", "대출 갚는 시기", "동업"]` · 코드 없음(비프리미엄)이면 나누지 않음 · 4덩이면 나누지 않음.
  - 주문 전 구간 `ss-19800`(주제 옵션 재물·돈길) → 성공 · `questions_json` 3개 그대로 · 기본 고민 채움 0.
  - `validate_customer_input` 방어 경로 확인.

## 3. v4 시험 중 바뀐 단언 (1건)

- `test_52_customer_reply_templates_mapped_on_stop_alerts`: v4 `assertIsNone(customer_reply_for("GENDER_MISSING"))` → v5 **성별 안내 문구 템플릿 있음**으로 갱신(기대 문구 표에 `GENDER_MISSING` 추가). 「자동 문구 없음」 단언은 `WORRY_MISSING`(v4) + `CRISIS_WORRY`(v5) 로 옮김.

## 4. v5 시험 목록 (57)

| 번호 | 내용 |
|---|---|
| 01–46 | v1·v2·v3 기존 (OAuth 서명·토큰, 해피패스, 중복/차단, 메일·발송 불변식, API 재시도, 커서, 파서·개인정보, 발주확인, 3분 알림·24h 분할, baby 제거 등) |
| 47–53 | v4 신규 (뮤즈 5원문 · 고민1/2/3 라벨 · 쉼표 분리+기본 고민 채움 · 시각줄 도시 · 이메일 2개 · 손님 문구 템플릿 · 라이브 사본 기준 실행) |
| 54 | v5 ① [P0] 위기 고민 WQ.read 차단 + 사람 확인 전용 알림(109 문구·자동 문구 없음) |
| 55 | v5 ② 성별 오인 방지(남자친구→남자 금지) · 성별 없으면 멈춤+알림+안내 문구 |
| 56 | v5 ③ 이름표 고민 날짜·시각 원문 보존 (자유 글만 제거) |
| 57 | v5 ④ 프리미엄 쉼표 정확히 세 덩이 고민 분리 |

## 5. v4→v5 바뀐 입력·판정 규칙

| 항목 | v4 | v5 | 이유 |
|---|---|---|---|
| 위기·안전 고민 | 검사 없음 → 책이 나감 | 고민마다 `wq_rules.read`(사이트 WQ.read 이식) · `out` → `CRISIS_WORRY` 멈춤+알림 | 리뷰 ① (P0) |
| 위기 알림 문구 | (없음) | 자동 문구 없음 · `human_review_required` · `human_reply_template`(109 문구) · `wq_out`·`wq_say` | 리뷰 ① |
| 성별 자유글 | `남자`/`여자` 가 낱말 속에서도 잡힘 | 홀로 적힌 말(낱말 경계) + `성별` 옵션/라벨만 | 리뷰 ② |
| 성별 없음 문구 | 템플릿 없음 | 「성별을 알려 주세요. 십 년마다 바뀌는 흐름을 볼 때 필요해요.」 | 리뷰 ② |
| 이름표 고민의 날짜·시각 | `mixed` 로 보고 걷어냄 | 원문 그대로 보존(이메일·양력/음력·시간모름 혼합만 걷어냄) | 리뷰 ③ |
| 프리미엄 쉼표 고민 | 쉼표 3덩이 = 한 덩이 | 물음표 없이 정확히 3덩이 → 3개 | 리뷰 ④ |

## 6. 미확인 가정 (v4 그대로 · 실주문 후 확정)

1. **옵션 이름**(`주제` · `지금 상황` · `성별` · `태어난 곳` · `이름(표지)` · `풀이를 받으실 이메일`) — 상품 등록 옵션명과 일치해야 한다.
2. **네이버 수집 방식 최종 답신** — 대기. `input_parser.py` 하나만 교체하면 `smartstore.py` 는 그대로다.
3. 실제 `shippingMemo` 줄바꿈·4,000바이트, `productOption` 실제 문자열 형식.
4. `last-changed-statuses` `more` 위치, 발송처리 중복 코드 문자열.
5. 서버 `bcrypt` 설치 확인 필요(없으면 `BCRYPT_MISSING`).
6. 프로덕션 배치 시 `maintenance.process_overdue_refunds` 의 자동환불 경로 `ss-` 주문 제외 검토.
7. (메모) 자유 글에서 `1994-05-12` 처럼 **하이픈 날짜로 시작하는 줄**은 `_NUM_PREFIX`(`1994-` 를 번호 접두어로 봄)가 앞을 떼어 낸다(v4부터 있던 문제, 이번 v5 범위 밖이라 안 고침). 라벨(`생년월일:`) 입력은 영향 없음.

## 7. 프로덕션 배치 순서(후속 · 아직 안 함)

1. 스마트스토어 심사 승인 → 커머스API센터 가입·애플리케이션 등록(서버 IP 등록, API 그룹 `주문 판매자`).
2. 상품 옵션에 `지금 상황`(선택형 · 사이트 상태 문구 그대로)·프리미엄 `주제` 추가 — 상세 글 예시도 v5·네이버 답에 맞춰 교체(클로드).
3. `smartstore.py` → `checkout/smartstore.py`, `input_parser.py` → `checkout/smartstore_input_parser.py`, **`wq_rules.py` → `checkout/smartstore_wq_rules.py`** 복사 + 상주 프로세스 `smartstore_worker.py`(systemd). `NAVER_COMMERCE_CLIENT_ID/SECRET` 는 env(600)만.
4. 커서·상태표(`smartstore_state`·`smartstore_events`)는 checkout.db 안에 자동 생성(`init_db`).
5. 실주문 1건으로 토큰→폴링→파싱→위기 검사→PDF→메일→dispatch 전 구간 실측 → 문구 확정.

## 8. 근거 파일 (`_evidence/`, GitHub 에는 안 올림)

- `live_index_20261229.html` · `live_index_now.html` — 라이브 paljagyeol.com 사본 (15:34 / 15:45 KST, md5 `59c22f22…` 동일)
- `wq_live.js` · `wq_only_live.js` — 라이브 `<script id="wqjs">` 원문 · WQ IIFE 부분
- `out_entries.json` — 라이브 OUT 13개 자동 추출본(정규식·say·tip) → `wq_rules.py` 생성에 사용
- `review_messages.json` · `review_messages_v4.json` — v3·v4 검수 원문
