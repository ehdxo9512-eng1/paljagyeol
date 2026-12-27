# 💳 PayPal 연동 체크리스트 현재 상태 + JA/EN 풀 자동화 아키텍처 (한국 사이트와 100% 동일)

> 작성 2026-12-27 KST · 피클 · **라이브 무변경(읽기 전용 조사)** · 기준 라이브 `checkout-server` 실측(10:55 KST ```app.py 39418ff9… · db.py b3d9b802… · config.py 3aa16be5… · delivery.py e2bef0ba… · mailer.py cb30cd44… · worker.py e9fcb3fc… · latpeed.py 35052c46… · pdfgen.py 9b2fa001…```)
> 형준님 지시(12-27 10:5x): 「한국사이트랑 동일하게 전부 자동화 되어야한다」 — **PayPal Orders v2 capture → 서버 자동 화면 생성 → 언어별 자동 이메일 → 30일 재열람 링크 + 410 만료 + 환불 안내**까지 KO와 같은 파이프라인.

---

## A. 현재 상태 (2026-12-27 10:50 기준)

### ✅ 이미 끝난 것
| 항목 | 상태 | 근거 |
|---|---|---|
| PayPal Business 계정 개설(한국 · 팔자결/인형준 · 사업자 244-05-03811) | 완료 | 형준님 실행 (brief · `PAYPAL_SETUP_CHECKLIST.md`) |
| 수취 통화 **USD + JPY** 활성 | 완료 | brief |
| 국민은행 **`•••• 8667`** 계좌 연결(출금계좌) 신청 | 신청 완료 | brief |
| `paypal_routes_stub.py` 자체 점검 | **PASS** (`[selftest] ALL PASS`) | 검수 1~7(캡처ID=resource.id · 환불 up-link·부분/전액 · 금액검증 · PENDING 대기 · 멱등 Request-Id · 가격표 199/300·499/680·1299/1800·2499/3480) |
| 확정 가격표(해외 전용) | ₩990→**¥300/$1.99** · ₩2,990→**¥680/$4.99** · ₩9,900→**¥1,800/$12.99** · ₩19,800→**¥3,480/$24.99** | `DEFAULT_PRICES` (stub) · `PAYPAL_SETUP_CHECKLIST.md` |
| 버튼 연동 스펙(표준 PayPal+비회원 카드만, APM OFF) · env 예시 · 마이그레이션 SQL 초안 | 문서 完 | `i18n-v3-2026-12-27/paypal_stub/` |

### ⏳ 남은 것 (계정·외부 대기)
| 항목 | 기한/조건 | 비고 |
|---|---|---|
| 국민은행 **소액입금 2건 확인** | 신청 후 **3~5일** | 은행 명세에서 2개 금액 확인 → PayPal 계좌 인증 완료 |
| **개발자 앱 Live Client ID / Secret** 발급 | `developer.paypal.com` → 앱 생성(Live) | **서버 env·vault 로만** 주입(채팅/문서 평문 금지) · 샌드박스 앱은 먼저 발급 가능 |
| **디지털 상품 소액결제 요율 승인** | PayPal 메시지센터/고객센터 신청 | 승인 시 5.50%+¥7/$0.05 · 미승인 6.00%+ · 표준 4.40%+고정 |
| (권장) 업종 서면 문의 회신 보관 | — | 사주·운세 디지털 판매 가능 여부 답변 캡처 → `sources/` |
| Webhook 등록 → `PAYPAL_WEBHOOK_ID` | 앱 Live 키 필요 | URL `https://api.paljagyeol.com/api/paypal/webhook` |
| APM OFF 확인(Apple/Google/Pay Later/Venmo 등) | 대시보드 | 스펙 §1 `disable-funding=…` 와 이중 가드 |

### 🔧 코드/연결 상태 (실측)
- 라이브 `checkout/` 디렉터리에 **`paypal.py` 없음** — 전부 스텁 단계.
- `paypal_routes_stub.register_paypal_routes(app)` 는 `{"routed": False, "reason": "STUB …"}` 반환만. `handle_webhook_event()`의 DB 반영부도 주석.
- `PAYPAL_MIGRATION_SQL` 미실행 · `orders` 에 `provider/lang/paypal_*` 컬럼 없음.
- 라이브 앱 구조: `server.py` → `checkout.app.create_app()`(Flask + `WORKER` 스레드 + maintenance 스케줄) · nginx `api.paljagyeol.com` → 이 Flask.

---

## B. 한국 사이트의 "전부 자동화" 구조 (원본 — JA/EN이 복제해야 할 전 과정)

| # | 단계 | 라이브 코드 (실측 md5 기준) | 하는 일 |
|---|---|---|---|
| 1 | 풀이 번호 발급 | `POST /api/drafts` → `app.py api_create_draft` → `latpeed.parse_draft_input` → `db.create_draft` (24h TTL · 8자리 `ABCD…`, 1회용) | 입력값을 `draft_codes.payload_json` 에 임시 보관 |
| 2 | 결제 완료 → 주문(paid) → 큐 | 래피드 웹훅 `POST /api/latpeed/webhook` → `latpeed.create_order_from_payload` → `db.create_order_from_draft(code, fields)` (초안 원자 소비+INSERT) → `latpeed._enqueue_if_needed(order, app)` → `db.enqueue_screen/pdf` + `WORKER.enqueue(token)` | 수단과 무관하게 같은 `orders` 행·같은 큐 |
| 3 | 워커 — 화면/PDF 자동 생성 | `worker.GenerationWorker.process` → deliverable=`screen` → `_process_screen` → `pdfgen.build_screen_data(order)` → **`newyear_990` → `_screen_newyear(order)`** (Playwright가 `config.SITE_INDEX_PATH`인 `pages-repo/index.html` 을 열어 `NEWYEAR_EXTRACT_JS` 실행·`_require_newyear_check` 통과 → `html/css` 를 `screen_json` 에 저장) | `db.complete_screen` → `screen_status=ready` |
| 4 | 자동 이메일 | `worker.process` 끝 → `delivery.is_ready` → `delivery.deliver(token)` → `delivery.build_message(order)` → `mailer.send_email` (Gmail SMTP `ehdxo9518@gmail.com`) | `email_status queued→sending→sent` · **`email_to` 필수** · 실패 시 `email_failed`+운영알림 |
| 5 | 메일 링크 | `screen_url = {PUBLIC_BASE_URL}/report/{token}/screen` · `report_url = /report/{token}` (실제 17번 메일 링크 `https://api.paljagyeol.com/report/…`) | 토큰 링크만으로 재열람 |
| 6 | 재열람 | `GET /report/<token>/screen` → `screen.html` → (newyear) `newyear_screen.html` include · `GET /api/orders/<token>/screen`(JSON) → `db.mark_first_opened` | `first_opened_at` 1회 기록 |
| 7 | 30일 만료(410)+파기 | `app.is_expired(o)` = `purged_at` 또는 `now ≥ paid_at + REPORT_RETENTION_DAYS(30)` → `/report/*` **410 `report_expired.html`**, API **410 `REPORT_EXPIRED`** · `maintenance.purge_expired_orders` → `db.mark_purged` (birth/questions/screen/pdf/email_to 등 삭제, 최소 주문 기록만) | 언어 무관 로직 |
| 8 | 환불 | 공개 `refund.html` · `POST /api/orders/<token>/refund` → `first_opened_at`/`download_count>0` 이면 **409 ALREADY_OPENED** → `portone.cancel_payment` → `status=refunded` · `AUTO_REFUND_ENABLED=false` · `REFUND_SLA_HOURS=24` | 웹훅 취소도 refunded 동기화 |
| 9 | 완료 페이지 | `done.html` (래피드 영수증 '콘텐츠 열기' / '내 결과 보기') | PayPal 후 착지 페이지로도 사용 예정 |
| 10 | (선택) 보관함 자동 저장 | `latpeed._auto_save_to_library(order)` (카카오 로그인 초안 주인) | 실패해도 발송 무영향 |

→ **PayPal도 2~8을 토씨 하나 바꾸지 않고 타야 함.** 다른 건 ① 결제 진입(래피드 웹훅 대신 PayPal capture/webhook) ② 언어 분기(`lang`) ③ 메일 수신 주소(래피드 `payment.email` 대신 **손님이 적은 이메일**) ④ 표시 통화(₩→¥/$)뿐.

---

## C. JA/EN 풀 자동화 — 단계별 체크리스트 & 연동 포인트

### C0. DB — **`lang` 컬럼 추가 여부: 필수로 추가 (예)**
`orders.lang` 하나가 발송·화면·재열람·만료·환불 **모든 언어 분기의 단일 키**가 됨. 초안 단계 언어(`draft_codes.lang`)와 통계(`payment_stats_log.lang`)도 함께.

```sql
-- orders (스텁 PAYPAL_MIGRATION_SQL 보완: lang 은 NOT NULL DEFAULT 'ko' 로)
ALTER TABLE orders ADD COLUMN provider TEXT NOT NULL DEFAULT 'latpeed';   -- latpeed | portone | paypal
ALTER TABLE orders ADD COLUMN lang TEXT NOT NULL DEFAULT 'ko';            -- ko | ja | en  ← 주문 언어(분기 키)
ALTER TABLE orders ADD COLUMN amount_minor INTEGER;                      -- 통화 최소단위 정수(JPY 680 · USD 499)
ALTER TABLE orders ADD COLUMN paypal_order_id TEXT;                      -- ORDER-XXXX
ALTER TABLE orders ADD COLUMN paypal_capture_id TEXT;                    -- PAYMENT.CAPTURE.COMPLETED capture id
ALTER TABLE orders ADD COLUMN payer_email TEXT;                          -- 참고용(PayPal payer) — 파기 대상
ALTER TABLE orders ADD COLUMN dispute_status TEXT;                       -- CUSTOMER.DISPUTE.*
CREATE INDEX IF NOT EXISTS idx_orders_provider ON orders(provider);
CREATE INDEX IF NOT EXISTS idx_orders_paypal_order ON orders(paypal_order_id);
CREATE INDEX IF NOT EXISTS idx_orders_paypal_capture ON orders(paypal_capture_id);

-- 초안 단계에서 언어(·이메일·도시)를 들고 가야 함
ALTER TABLE draft_codes ADD COLUMN lang TEXT NOT NULL DEFAULT 'ko';      -- ko | ja | en
ALTER TABLE draft_codes ADD COLUMN email TEXT;                           -- PayPal 초안: 손님이 적은 수신 메일(파기 대상)
-- (선택·권장) 해외 전환 통계
ALTER TABLE payment_stats_log ADD COLUMN lang TEXT NOT NULL DEFAULT 'ko';
```
- `db._MIGRATE_COLUMNS["orders"/"draft_codes"/"payment_stats_log"]` 에도 같은 컬럼을 추가해야 기존 DB에 자동 `ALTER`(init_db) 됨.
- 기존 행은 DEFAULT 'ko' → 래피드·포트원 경로 무영향.
- `payment_id`(UNIQUE) = PayPal **capture id**, `idempotency_key = 'paypal:' || capture_id`, `requested_pay_method = paid_method = 'paypal'`, `currency = 'JPY'|'USD'`.
- `amount` = `amount_minor`(최소단위 정수)로 저장하고 `currency`로 해석 — **`amount`를 '원'처럼 표시하는 코드 주의**(§C6·`delivery.py`).

### C1. `/api/drafts` — 초안에 `lang`·`email`·`city` 싣기
- [ ] `latpeed.parse_draft_input(body)` 반환에 **`lang`**(`ko|ja|en`, 기본 `ko`, 그 외 400) 추가 → `db.create_draft` payload_json에 저장 + `draft_codes.lang` 에도 기록(권장).
- [ ] **`email`**(PayPal 결제용 수신 메일) — 현재 `parse_draft_input` 은 "이메일은 받지도 저장하지도 않는다"(래피드는 `payment.email` 사용). PayPal은 래피드처럼 결제창이 이메일을 주지 않고 비회원 카드결제는 payer_email이 없을 수 있음 → **JA/EN 체크아웃에서 손님 이메일을 필수 입력받아 초안에 보관**. 형식 검증(간단 정규식·≤254자) 후 `email_to`로 이동. 파기 대상에 포함(§C7).
- [ ] **`city`** — `parse_draft_input` 은 이미 `city`(기본 "서울")를 받아 `birth_json.city` 에 저장. JA/EN 결제창은 도시를 **필수 전송**(기본 서울 금지 — 타임존 검증 문서 참고).
- [ ] (선택) `entry_channel/utm_*` — 현재 초안에 없음(래피드도 `direct/latpeed`). PayPal은 결제 페이지 쿼리에서 utm을 받아 별도 보관하거나 `entry_channel='direct'` 고정.

### C2. `POST /api/paypal/orders` — Orders v2 create (`checkout/paypal.py`, stub의 `create_order` 그대로)
- [ ] body `{draft_code, product_id, currency, lang, email?}` 검증: 초안 존재·미사용·미만료 · `draft.productId == product_id` · **`lang=='ja'→currency=='JPY'`, `lang=='en'→currency=='USD'`** · `price_for(product_id, cur)` 존재 · 이메일 형식.
- [ ] `paypal.create_order(draft_code=…, product_id=…, currency=…, lang=…)` → `paypal_order_id`(custom_id=draft_code, reference_id=product_id, invoice_id, amount.value 서버 가격표).
- [ ] **매핑 저장(스텁에 없음 → 추가 필요)**: `paypal_orders(paypal_order_id PK, draft_code, product_id, currency, amount_minor, lang, email, created_at, status)` (또는 `draft_codes.paypal_order_id`). 캡처·웹훅이 draft_code/email/lang 를 다시 찾을 때 필요.
- [ ] 응답 `{paypal_order_id}`. (JS SDK는 이 id로 승인창을 연다)

### C3. `POST /api/paypal/capture` — Orders v2 capture → 주문 생성 → 자동 큐
- [ ] `paypal.capture_order(paypal_order_id)` → `{status, capture_id, custom_id(draft_code), amount_minor, currency, payer_email}`.
- [ ] **서버 재검증**: `paypal.get_order(paypal_order_id)` → `purchase_units[0].reference_id==product_id`·`custom_id==draft_code`·`amount_matches_price(product_id, cur, value)`·`status=='COMPLETED'`·`payment_source` funding 이 **`paypal`/`card`만** 허용(APM 가드). 실패 → `failed` 알림, 주문 생성 안 함.
- [ ] 성공 → `fields` 구성 후 **`db.create_order_from_draft(draft_code, fields)`** 그대로 호출(원자 소비+INSERT). 이미 소비됐으면 `db.get_by_payment_id(capture_id)` 로 기존 주문 반환(멱등 200).
  ```
  order_token=secrets.token_urlsafe(24), payment_id=paypal_capture_id,
  idempotency_key='paypal:'+capture_id, payload_hash=sha256(canonical),
  product_id, product_name=PRODUCT_NAMES[product_id][lang], amount=amount_minor,
  currency='JPY'|'USD', status='paid', requested_pay_method='paypal', paid_method='paypal',
  topic=product['topic'], customer_name=초안.name, birth_json=초안 birth(+city),
  status_label, questions_json=초안에서 생성(신년=[]), answers_json=None,
  deliverable_type=product['deliverable'], pdf_status='none'/queued, screen_status='queued',
  entry_channel/utm(…), email_to=초안.email, email_status='queued',
  lang=lang, provider='paypal', amount_minor=amount_minor,
  paypal_order_id, paypal_capture_id, payer_email,
  created_at=updated_at=paid_at=db.now_iso()
  ```
- [ ] 이어서 `latpeed._enqueue_if_needed(order, sys.modules[__name__])` (screen_status queued → `WORKER.enqueue`) + `db.record_payment_stat(token,'paid')` + `latpeed._auto_save_to_library(order)` + `db.add_event(token,'paypal_capture_paid',{…PII 없이 amountMinor/currency/lang/hasEmail})`.
- [ ] 응답 `{ok:true, order_token, redirect:'/done.html?provider=paypal&token='+order_token+'&lang='+lang}` → 프론트가 이동.
- ⚠️ **초안 24h TTL**: 결제창에서 망설이다 만료되면 draft 소비 불가 → 422 `DRAFT_EXPIRED` 안내를 JA/EN 문구로. (capture 시점에 초안 만료면 환불/문의 경로 알림)

### C4. `POST /api/paypal/webhook` — 서명 검증 + 상태 동기화 (stub `handle_webhook_event` 주석부 구현)
- [ ] 헤더 `PAYPAL-TRANSMISSION-ID/TIME/SIG · PAYPAL-CERT-URL · PAYPAL-AUTH-ALGO` → `verify_webhook(headers, raw_body)` (`PAYPAL_WEBHOOK_ID`). 실패 401. **원문·이메일 로그 금지.**
- [ ] `classify_webhook_event(event, capture_lookup=paypal.get_capture)` → **멱등**: `db.record_webhook("paypal:"+event_id, etype, payment_id, "received")` false면 `{ok:true,duplicate:true}`.
- [ ] `PAYMENT.CAPTURE.COMPLETED`: `should_fulfill`(status COMPLETED) + `get_order(order_id)`로 `product_id` → `can_create_reading(product_id, ev)`(금액·통화 정확 일치) 일 때만. `db.get_by_payment_id(capture_id)` 없으면 `custom_id`(draft_code)로 C3과 동일하게 주문 생성+enqueue(캡처 응답보다 웹훅이 먼저 오는 경합 대비 — 둘 중 하나만 성공). 있으면 no-op(이미 paid).
- [ ] `PAYMENT.CAPTURE.PENDING`: 주문을 pending으로만 두고 **생성 금지** + 운영 알림. `DENIED/DECLINED`: failed 기록.
- [ ] `PAYMENT.CAPTURE.REFUNDED/REVERSED`: `resource.id`=환불번호 → `links[rel=up]`에서 원래 capture id(`capture_id_from_up_link`), `refund_effect`로 전액 `refunded`/부분 `partially_refunded` → `db.update_order(status='refunded', refunded_at, refund_reason, cancellation_id=refund_id)` + `db.record_payment_stat(token,'refunded')` + event. 부분환불의 status 처리 규칙은 클로드/형준 확정 필요(예: `dispute_status` 또는 `refund_reason`에 'partial' 표기).
- [ ] `CUSTOMER.DISPUTE.CREATED/RESOLVED`: `dispute_status` 갱신 + `alerts.notify_operator('paypal_dispute',…)`.
- [ ] 모든 응답 5초 내 200(무거운 작업은 워커). 예외 시 500 → PayPal 재전송(멱등).

### C5. 워커 — **언어별 화면 자동 생성** (핵심)
- [ ] `pdfgen._screen_newyear(order)` 의 원본 경로 `config.SITE_INDEX_PATH`(pages-repo/index.html) → **`config.site_index_path_for(lang)`**: `ko→index.html`, `ja→index.ja.html`, `en→index.en.html`. JA/EN 파일은 **`build_ny_lang.py`로 라이브 `index.html`에서 만든 사본을 pages-repo에 배치**(KO index는 그대로, 서버가 하나의 index만 열면 lang이 무시됨).
- [ ] `pdfgen._newyear_birth_arg(birth)` 에 **`city` 추가** + `NEWYEAR_EXTRACT_JS` 에서 `b.city` 로 `#xp`(도시표 인덱스) 선택·`change` 디스패치 — **현재는 city 를 버려 항상 서울 기본으로 계산**. 도시 미매칭이면 조용히 서울로 하지 말고 `RuntimeError`.
- [ ] `time`: 기존 `"HH:MM"→"오후 H:MM"` 변환 유지 OK — JA/EN 사본도 `normTime24`(공용, 한국어 오전/오후 파서)가 그대로 있어 동작(시뮬 PASS). 원하면 `HH:MM` 24시간 그대로 넘겨도 통과.
- [ ] `_require_newyear_check` 기대값 `two 2 · why 6 · steps 0 · rows 12 · flow 24 · bad false` — **v2 JA/EN 사본에서 그대로 PASS 실측**. 추가 가드 권장: `lang in (ja,en)` 이면 `bad` 에 **한글 잔존(`/[가-힣]/`) 검사** + 언어별 옛 결제문 검사.
- [ ] `screen.html` → `newyear_screen.html`: `order.lang` 으로 **`<html lang>` · `<title>` · `.scr-h b`(2027 신년 결) · `.scr-f` 2줄 · NAME 접미(`님`→`さん`/빈값)`** 분기 (현재 전부 한국어 하드코딩 — `remaining_ko_strings.md` §4).
- [ ] PDF 상품(`topic_9900/19800`)은 화면·PDF·표지 전부 한국어 → 이번 1차 오픈은 **`newyear_990`(화면)만** 여는 것을 권장(스텁 가격표엔 있으나 번역 미완).
- [ ] `worker._recover`(queued/processing 재투입)·`HOLD_HIGH_TIER_AUTOSEND`(신년 990·2,990 화면은 비대상 → 자동발송) 변경 불필요.

### C6. 자동 이메일 — **언어별 제목·본문·통화 표기**
- [ ] `delivery.build_message(order)`·`_subject` 를 `order['lang']`(기본 ko)로 분기 — 문구는 `remaining_ko_strings.md` §1 그대로 번역. 제목 예: JA `[Paljagyeol] 2027年の新年の運勢ができました` / EN `[Paljagyeol] Your 2027 New Year reading is ready` (문안 확정은 클로드).
- [ ] **금액 표기**: 현재 `{amount:,}원` 하드코딩 → `fmt_price(amount_minor, currency)` (JPY `¥680` · USD `$4.99`) 로 분기. `public_order.amount` 도 최소단위 → 표시 포맷 주의.
- [ ] `product_name`·`_topic_label`(2027 신년 / 2027 New Year reading / 2027年 新年の運勢) 언어별(`PRODUCT_NAMES` 초안 있음).
- [ ] 인사: `{name}님,` → JA `{name}さん、` / EN `Hi {name},` 또는 `Hello {name},`.
- [ ] 보내는 주소 표시 `팔자결 <ehdxo9518@gmail.com>` → JA/EN 표기 확정(예: `Paljagyeol <ehdxo9518@gmail.com>` — `mailer.from_address()`).
- [ ] **수신 = `email_to`(초안에서 손님이 적은 메일)** — `payer_email` 아님(참고 컬럼만). `email_status queued→sending→sent`·실패 알림·재발송(`ops/resend_email.py`) 기존 그대로.
- [ ] 링크: `{PUBLIC_BASE_URL}/report/{token}/screen` + `/report/{token}` — **URL 동일**, 페이지가 `order.lang`으로 언어 분기.
- [ ] `MAIL_FROM`/SMTP/Resend 기존 설정 공유(언어별 별도 설정 없음).

### C7. 재열람 · 30일 만료(410) · 환불
- [ ] 언어 분기 라우트: `/report/<token>` · `/report/<token>/screen` · `/report/<token>/pdf` · `/api/orders/<token>/*` → `order.lang` 으로 템플릿·메시지 선택. 번역 대상: `report_expired.html`(만료 410) · `report_404.html` · `report_hold.html` · `report.html`(재열람) · `screen.html`/`newyear_screen.html` · 인라인 410 HTML/JSON 메시지 (`remaining_ko_strings.md` §2·§5).
- [ ] **30일 유지**: `REPORT_RETENTION_DAYS=30` 로직 그대로. `is_expired` 는 `paid_at`(UTC) 기준 → PayPal 주문도 `paid_at` 필수(C3). 만료 링크는 **언어별 만료 화면 410**.
- [ ] **파기(`db.mark_purged`)**: 새 컬럼 **`payer_email=NULL`** 추가(현재 UPDATE는 `email_to/customer_name/birth_json/questions/screen_json/pdf` 만 지움) + `paypal_order_id/capture_id` 보존 여부 정책 확정. `maintenance.purge_expired_orders` 기존 스케줄 그대로.
- [ ] **환불 규정**: `refund.html` JA/EN판(+결제 버튼 위 고지·링크 `refund.html?lang=ja`). `remaining_ko_strings.md` §3.
- [ ] **PayPal 환불 API(스텁에 없음 → 추가 필요)**: `POST /v2/payments/captures/{capture_id}/refund` (`paypal.refund_capture(capture_id, amount?, note)`). `app.api_order_refund` 에서 `order['provider']=='paypal'` 이면 `portone.cancel_payment` 대신 이걸 호출 — **`first_opened_at`/`download_count>0` → 409 ALREADY_OPENED 가드 그대로 유지**. 웹훅 `PAYMENT.CAPTURE.REFUNDED` 가 상태를 다시 맞춤(멱등).
- [ ] `AUTO_REFUND_ENABLED=false`·`REFUND_SLA_HOURS=24` 유지(자동환불 로직은 PayPal에도 쓸지 별도 결정 — 현재 꺼져 있음).

### C8. 프론트엔드 (JA/EN 체크아웃·완료)
- [ ] JA/EN 홈 결제 자리에 PayPal SDK 버튼: `currency=JPY|USD`, `intent=capture`, `components=buttons`, `enable-funding=card`, `disable-funding=paylater,applepay,googlepay,venmo,bancontact,blik,eps,giropay,ideal,mercadopago,p24,sepa,sofort` (스펙 §1) · `onClick` fundingSource `paypal`/`card` 외 `actions.reject()`.
- [ ] 체크아웃 폼: **이메일(필수)** + **태어난 도시(신년, 필수)** → `POST /api/drafts` 에 `lang`·`email`·`city` 포함.
- [ ] `createOrder` → `POST /api/paypal/orders {draft_code, product_id, currency, lang}` → `data.orderID` · `onApprove` → `POST /api/paypal/capture {paypal_order_id: data.orderID}` → 성공 시 `/done.html?provider=paypal&token=<order_token>&lang=<lang>`.
- [ ] `done.html`: PayPal 후 착지용 문구 분기(현재 래피드 '풀이 번호'·'1~3분' 기준 — `remaining_ko_strings.md` §6) + JA/EN.
- [ ] 결제 버튼 위 4줄·아래 'PDF 없음' 문구(클로드 확정) + 사업자 정보·환불 고지 링크(스펙 §2).

### C9. 환경변수 · 배포 순서
- env (`paypal_config_example.env`): `PAYPAL_ENABLED=0` 시작 · `PAYPAL_MODE=sandbox|live` · `PAYPAL_CLIENT_ID`/`PAYPAL_CLIENT_SECRET`(vault/env만) · `PAYPAL_WEBHOOK_ID` · `PAYPAL_CURRENCIES=JPY,USD` · `PAYPAL_RETURN_URL`/`PAYPAL_CANCEL_URL` · `PAYPAL_PRICE_*`(선택).
- [ ] **`PAYPAL_ENABLED=0` 으로 코드·마이그레이션 먼저 배포**(기존 KO 래피드 경로 무영향) → 샌드박스 앱으로 E2E → Live 키·Webhook ID 교체 → `PAYPAL_ENABLED=1` (형준님/클로드 승인 뒤 — **지금은 라이브 무변경**).
- [ ] 마이그레이션은 전부 `ADD COLUMN … DEFAULT`(기존 8건 주문 영향 0) — `db._MIGRATE_COLUMNS` 로 자동 적용.

### C10. 승인 후 E2E 검증 체크리스트
- [ ] 샌드박스 JA ¥680: create → capture → `screen_status=ready` → JA 메일(제목·금액¥·링크) → `/report/<token>/screen` 열람 → `first_opened_at` → 30일 backdate **410 만료(JA)** → 전액환불 → 410.
- [ ] 샌드박스 EN $4.99 동일 + 도시(뉴욕·도쿄) 입력이 `birth_json.city`→서버 화면에 반영.
- [ ] PENDING / 금액 불일치 / 중복 웹훅 / capture·webhook 경합 / 부분환불 / 분쟁 알림.
- [ ] 로그·이벤트에 이메일·payer_email·본문 0(PII 원칙) · 기존 KO 래피드 주문 회귀 0 · `amount/currency` 표시(¥/$) 확인.

---

## D. 요약 답 (스티어링 질문 두 가지)

1. **한국과 100% 같은 자동화로 가는 길**: C0~C8 이 곧 "KO 파이프라인에 PayPal 입구·`lang` 분기·초안 이메일/도시를 끼워 넣는" 목록이고, 생성(worker/pdfgen)·발송(delivery/mailer)·재열람·30일 410·환불 가드·파기(maintenance/db)는 **기존 코드를 그대로 재사용**함. 새로 필요한 건 `checkout/paypal.py`(스텁 이식+매핑 테이블+환불 API), `app.py` 라우트 4개(`/api/paypal/orders|capture|webhook`+기존 refund 분기), `lang` DB 컬럼·분기, `build_ny_lang` 사본 2개 배치, 번역 원문(`remaining_ko_strings.md`).
2. **`lang: ko|ja|en` DB 컬럼**: **추가 필수.** `orders.lang NOT NULL DEFAULT 'ko'` + `draft_codes.lang NOT NULL DEFAULT 'ko'`(+`draft_codes.email`) + `payment_stats_log.lang`(권장). 스텁 SQL의 `lang TEXT`(DEFAULT 없음)·draft_codes 누락을 위 §C0 SQL로 보완.
