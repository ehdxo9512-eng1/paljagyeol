# 💳 PayPal Business (KR) 1단계 오픈 준비 체크리스트 — 팔자결 해외 결제

## 🚀 바로 시작 — 형준님이 직접 하실 4줄 (계정만 열리면 피클 스텁으로 즉시 연결)

1. **`paypal.com/kr` → 비즈니스(Business) 계정 · 국가 South Korea** — 사업자등록번호 `244-05-03811` · 대표 `인형준` · 상호 `팔자결 / Paljagyeol` · 사업자등록증·신분증 업로드 → **사업자 인증** 통과
2. **한국 은행 계좌 연결(원화 출금)** — 예금주 `인형준` 계좌 등록, 받을 통화 **JPY · USD** 켜기
3. **"디지털 상품 소액 결제 요율" 사전 승인 신청 + "사주·운세 디지털 PDF 판매 가능?" 서면 문의** (문안 §5) — 승인 시 **5.50% + ¥7/$0.05**
4. ⛔ **Apple Pay · Google Pay · Pay Later 등 APM 은 절대 켜지 않기** — 표준 PayPal 결제 + 비회원 카드 결제만 (§2)

> 계정이 열리면 🍌 피클이 `paypal_stub/`(환경변수 예시 · PayPal REST v2 스텁 · 버튼 연동 스펙 · SQL 초안)으로 바로 붙입니다 — **라이브 무변경** (아래 §1~§7).

---

> 작성 2026-12-27 KST · 피클 · **문서만 (가입·카드/계좌 등록·결제·라이브 코드 변경 0건)**
> 기준: 형준님 08:03 KST 승인 「PayPal Business 1순위로 진행」
> 사업자: **팔자결 · 대표 인형준 · 사업자등록번호 `244-05-03811` · 일반과세자 · 통신판매업 신고번호 `제2026-용인기흥-02112호`** · 경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호(구갈동, 기흥역 파크푸르지오) · 문의 `ehdxo9518@gmail.com` · 전화 `0508-4804-5681`
> 수수료 원본: `sources/paypal_kr_merchant_fees_2026-05-28_ko.pdf` (PayPal 한국 판매자 수수료, 2026-05-28 갱신) · 비교 근거: `work/paljagyeol/i18n-plan-2026-12-27/OVERSEAS_PAYMENTS.md`
> 담당 표기: 🙋 **형준님 직접** (계정·본인인증·은행·법적 확정) / 🍌 **피클이 준비·연동** (문구·버튼·웹훅 설계·검증)

---

## 0. 이 문서 보는 법 (🚀 바로 시작은 맨 위 4줄)

- **🙋 형준님 직접**: §1 STEP 1~2 (계정 생성 → 사업자 인증 → 은행 계좌 → 소액결제 요율 신청·서면 문의 → APM OFF) + §3.3 가격 결정(¥150/$1 제외 여부)
- **🍌 피클 준비 (계정 열리면 즉시 연결)**: `paypal_stub/` — `paypal_config_example.env` · `paypal_routes_stub.py` · `PAYPAL_BUTTON_INTEGRATION_SPEC.md` · 본 문서 §4(웹훅·orders 설계) · §6
- ⛔ **절대 규칙 (§2)**: 표준 PayPal 결제 + 비회원 카드만 / Apple Pay·Google Pay·Pay Later 등 APM 전부 OFF

---

## 1. 단계별 체크리스트

### STEP 1 — PayPal Business 계정 생성 (🙋 형준님) · 🍌 준비물=M 회원가입용 정보 정리

- [ ] 🙋 `https://www.paypal.com/kr` → **비즈니스 계정(Business)** 선택 · 국가 **대한민국(South Korea)** · 통화 **JPY / USD 받기(기본 KRW)**
- [ ] 🙋 이메일(계정용 — `ehdxo9518@gmail.com` 또는 별도 운영 메일) · 비밀번호 · 휴대폰 인증
- [ ] 🙋 사업자 정보 입력
  - 상호(영문 표기 포함): `팔자결` / **Paljagyeol** · 대표자: **인형준**
  - 사업자등록번호: `244-05-03811` · 사업자 유형: **개인사업자(일반과세자)**
  - 사업장 주소: `경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호 (구갈동, 기흥역 파크푸르지오)` (영문: `56, Giheungyeok-ro 58beon-gil, Giheung-gu, Yongin-si, Gyeonggi-do, Republic of Korea`)
  - 업종/판매 품목: **디지털 콘텐츠 — 사주·운세 리포트(PDF) / 온라인 열람**
  - 고객 문의처: `ehdxo9518@gmail.com` · `0508-4804-5681` (+82-508-4804-5681)
  - 통신판매업 신고번호: `제2026-용인기흥-02112호` (선택 입력란 있으면)
- [ ] 🙋 **2단계 인증(2FA)** 켜기 · 백업 코드 보관
- [ ] 🍌 계정에 넣을 **영문/일문 사업자 정보·상품 설명·환불 정책 링크**를 미리 문장으로 정리해 전달 (아래 §6)
- [ ] 🙋 계정 로그인 후 **"비즈니스(사업자) 인증"** 메뉴에서 서류 제출: 사업자등록증(사업자등록증명원) · 대표자 신분증 · (요청 시) 통신판매업 신고증
- [ ] 🙋 PayPal 이메일 확인 메일의 **업종 확인(사업 성격) 응답** — "디지털 PDF 리포트 / 성인용 아님 / 도박·투자 권유 아님"으로 정직하게 기재

### STEP 2 — 사업자 인증 통과 확인 + 한국 은행 계좌 연결 (🙋 형준님)

- [ ] 🙋 PayPal 계정 홈 "인증 완료/Verified" 확인 (서류 보완 요청 오면 응답)
- [ ] 🙋 **출금 계좌 등록**: 한국 은행 계좌 (예금주 `인형준` 또는 `팔자결` 사업자 계좌) → PayPal "Wallet/뱅크" → 계좌 추가 → 소액 입금 확인 절차
- [ ] 🙋 출금 통화 설정: **KRW 출금** (PayPal 잔액 USD/JPY → 환전 3.00% 적용)
  - 참고: 한국 은행 출금 **₩150,000 초과 무료 / 미만 ₩1,500**
- [ ] 🙋 결제 **수취 통화** 2개 열기: **JPY** · **USD** (PayPal "통화 관리/Currency management")
- [ ] 🙋 「**디지털 상품 소액 결제 요율(Micro-payment pricing)**」 사전 승인 신청
  - 신청 방법: PayPal 계정 메시지 센터(또는 고객센터 1670-1144 / PayPal Business 지원)로 "디지털 상품(digital goods) 소액 결제 요율 가입 요청" 문의
  - 승인 시: **5.50% + ¥7 / $0.05** (디지털 상품) · 미승인 일반 소액: 6.00% + ¥7/$0.05 · 승인 못 받으면 표준 **4.40% + ¥40/$0.30**
  - ⚠️ 공식 PDF: 요율표 대상은 "5.00 SGD 미만 결제"지만, **업그레이드하면 계정의 모든 상용 거래에 일괄 적용** — 즉 ¥450/¥1,500/¥2,900·$2.99/$9.99/$19.99 전 구간에도 이 요율이 붙는다. 그래서 승인이 고가 구간에도 손해가 아니다(§3 표).
- [ ] 🙋 **업종 서면 문의** (클로드 00:53 권고): "한국 사업자의 사주·운세(四柱推命) 디지털 PDF 리포트 판매가 PayPal AUP 상 허용되는지" 메시지로 답을 받아 캡처 보관
  - 근거: PayPal AUP(2026-11-04) 금지 목록에 점술·운세가 **명시되어 있지 않음** = 침묵일 뿐 승인 아님. 답을 받아 두면 계정 정지 리스크를 줄일 수 있다.
- [ ] 🙋 PayPal 계정 **결제 수단 설정에서 APM 전부 OFF** 확인 (§2)

### STEP 3 — 상품·결제 버튼 만들기 (🍌 피클 준비 → 🙋 승인 클릭)

- [ ] 🍌 상품 3종(권장)·4종(원안) 문안: 상품 ID ↔ JPY ↔ USD ↔ 설명 ↔ 환불 문구
- [ ] 🍌 PayPal "결제 버튼/링크(PayPal Buttons · Buy Now)" 또는 Orders API 용 **상품값(price) 정의 파일** 작성 (`PAYPAL_PRICES`)
- [ ] 🙋 PayPal 대시보드에서 버튼/링크 4~8개 생성하거나, 🍌이 만든 Orders API 호출용 **Live Client ID/Secret** 을 서버 env에만 넣게 전달 (채팅에 평문 노출 금지 → vault 사용)
- [ ] 🍌 JA/EN 상품 설명에 **사업자 정보 블록·환불 정책 링크·"디지털 콘텐츠 즉시/메일 발송"** 고지 넣기 (PayPal·PG 심사 공통 요건)
- [ ] 🍌 일본 特定商取引法 표시(초안 §`CHANGELOG_CLAUDE_FIXES.md` #13) 최종본 확정 → 🙋 법무·세무 확인

---

## 2. ⛔ 필수 안전 규칙 (반드시 지킬 것)

| 규칙 | 내용 | 이유 |
|---|---|---|
| **표준 PayPal 결제만** | PayPal 잔액 + **비회원 카드 결제(Visa/Master/JCB, PayPal 계정 없이 카드 입력)** 만 사용 | PayPal **APM(대체결제수단) 약관**은 "Psychic or fortune-teller services" 를 금지 — APM 을 쓰면 그 조항에 걸린다 |
| **Apple Pay · Google Pay 등 APM 전부 비활성** | PayPal 결제 버튼 설정에서 Apple Pay / Google Pay / Venmo / Pay Later / PayPay(연동 안 됨) 등 **모두 OFF**. "모든 결제수단 자동 표시" 옵션도 끄기 | 위 APM 약관 위반 회피. PayPal AUP(표준 결제)에는 점술 조항이 없음(침묵) |
| **구독·자동결제 없음** | 참조(Vault) 승인·정기결제·자동갱신 금지. 모두 **1회성 일시불** | 구독은 별도 약관·심사, 클레임 소지 |
| **가격은 표시가 = 결제가** | 추가 수수료·환율 마크업 없음. JPY `¥450（税込）` / USD `$2.99` 表示 | 소비자 분쟁·환불 계산 단순화 |
| **환불 규정 링크를 결제 전에 노출** | `refund.html` (JA/EN 번역은 Phase 2) 링크를 결제 버튼 옆에 | PayPal 분쟁·PG 요건 |
| **가짜 미리보기·환불 불가 문구 금지** | 형준님 원칙 그대로: 실제 발송 전에는 전액 환불 | 기존 원칙 |
| **점술 판매 가능 여부 답변 보관** | PayPal 메시지 답변 캡처를 `work/…/sources/` 에 저장 | 계정 심사·정지 대비 |
| **비밀키는 서버 env / vault만** | `PAYPAL_CLIENT_SECRET`·`PAYPAL_WEBHOOK_ID` 를 문서·캡처·깃허브에 절대 평문으로 남기지 않는다 | 유출 시 계정 탈취 |

---

## 3. 가격·수수료·실수령 요약 표 (2026-12-27 기준 · 환율 100엔=930원 · $1=1,380원 가정)

> ✅ **형준님 확정 해외 전용 가격표 (2026-12-27 09:06)** — 아래 3.1 표를 이것으로 대체한다. KO 원화(990/2,990/9,900/19,800원)는 그대로.
>
> | 국내(원) | 일본어(JPY) | 영어(USD) |
> |---|---|---|
> | 990원 (맛보기) | **¥300** | **$1.99** |
> | 2,990원 (2027 신년 결) | **¥680** | **$4.99** |
> | 9,900원 (상세 · 고민 1개) | **¥1,800** | **$12.99** |
> | 19,800원 (풀버전 · 고민 3개) | **¥3,480** | **$24.99** |
>
> → `paypal_stub/paypal_config_example.env` §4 · `paypal_stub/paypal_routes_stub.py` `DEFAULT_PRICES` 갱신 완료. 아래 3.1~3.3 은 결정 전 기록(원안)으로 남겨 둔다.

### 3.1 가격표 (원안 vs 권고 · 09:06 확정 전 기록)

| 국내(원) | 일본어(JPY) | 영어(USD) | 권고 |
|---|---|---|---|
| 990원 (오늘의 운세·맛보기) | ¥150 | $1 | ⚠️ **제외 권고** (아래 3.3) — 클로드 00:53·뮤즈 00:51 둘 다 "빼자" → **확정 ¥300 / $1.99** |
| 2,990원 (2027 신년 결) | **¥450** | **$2.99** | 유지 → **확정 ¥680 / $4.99** |
| 9,900원 (고민 1개) | **¥1,500** | **$9.99** | 유지 → **확정 ¥1,800 / $12.99** |
| 19,800원 (고민 3개) | **¥2,900** | **$19.99** | 유지 → **확정 ¥3,480 / $24.99** |

### 3.2 실수령 (PayPal 수수료 차감 후 · % = 청구가 대비)

| 가격 | 표준 4.40% + 고정 (¥40/$0.30) + 환전 3% | **디지털 소액 5.50% + 고정 (¥7/$0.05) + 환전 3%** |
|---|---|---|
| ¥150 | ¥100.3 (66.9%) | **¥130.7 (87.1%)** |
| ¥450 | ¥378.5 (84.1%) | **¥405.7 (90.2%)** |
| ¥1,500 | ¥1,352 (90.1%) | **¥1,368 (91.2%)** |
| ¥2,900 | ¥2,650 (91.4%) | **¥2,651 (91.4%)** |
| $1.00 | $0.64 (64.0%) | **$0.86 (86.0%)** |
| $2.99 | $2.48 (82.9%) | **$2.70 (90.3%)** |
| $9.99 | $8.97 (89.8%) | **$9.11 (91.2%)** |
| $19.99 | $18.25 (91.3%) | **$18.27 (91.4%)** |

- 계산식: `(가격 − 가격×요율 − 고정수수료) × 0.97`
- **디지털 소액 요율 사전 승인이 사실상 필수** — 표준 요율이면 ¥150/$1 은 64~67%만 남고, ¥450/$2.99 도 83~84% 로 떨어진다.
- 기타: 분쟁 수수료 ¥870/$10 · 지불거절 ¥1,300/$10 · 한국 은행 출금 ₩150,000 초과 무료(미만 ₩1,500) · 환전 3.00%(환불 시 1.00%)
- 세금: 국내 부가가치세 신고 + 일본 소비세(JCT)·미국 sales tax 는 별도 검토(세무 전문가 확인 항목). PayPal 직접 판매면 MoR 대행이 아니다.

### 3.3 ¥150 / $1 제외 권고 — 클로드·뮤즈 의견 대조

| 누가 | 원문 요지 | 피클 정리 |
|---|---|---|
| 클로드 00:53 | "150엔과 1달러는 뮤즈 말처럼 빼고, 무료 맛보기 다음에 바로 책으로 가는 편이 나아 보여요. 값은 형준님이 정하세요" | **제외 찬성** |
| 뮤즈 00:51 | "맛보기 ¥150/$1은 경쟁 최저가보다 훨씬 싸서 수수료·신뢰 양쪽에서 손해일 수 있어요. 무료 차트 공개 + 입문 $4.99/¥500 안도 검토" | **제외 찬성** (대안 입문가 제시) |
| 피클 제안 | ① 990원·¥150·$1 해외 판매 **하지 않음**(국내 990원만 유지) ② 대안으로 해외 입문가 **¥250 / $1.99** (실수령 89.0% / 89.2%) 또는 무료 명식 → 바로 ¥450/$2.99 ③ 가격 결정은 **형준님** | ⚠️ 결정 대기 |

- 990원(¥150/$1)을 유지하려면: 디지털 소액 요율 승인 후에만, 그리고 분쟁·환불 1건이면 수익이 사라진다는 점을 감안.
- **결정 필요**: 해외에서 ¥150/$1 을 (a) 빼고 ¥450/$2.99 로 바로 가는지 (b) ¥250/$1.99 로 올리는지 (c) 원안 유지. — 형준님 선택.

---

## 4. 웹훅·주문 연동 설계 메모 (설계만 · **라이브 코드 무변경**)

### 4.1 기존 구조 (읽기만 확인 — `checkout-server/checkout/db.py` · `app.py`)

- `orders` 테이블: `order_token` · `payment_id (UNIQUE)` · `idempotency_key (UNIQUE)` · `product_id` · `amount INTEGER` · `currency TEXT DEFAULT 'KRW'` · `status`(pending|paid|failed|cancelled|refunded) · `requested_pay_method`(card|kakaopay|tosspay) · `draft_code` · `payload_hash` · `email_to/email_status` … + `draft_codes`(8자리 풀이 번호 · payload_json) · `webhook_events(webhook_id PK, type, payment_id, result)` · `payment_stats_log`
- 지금 흐름: 래피드 웹훅 `POST /api/latpeed/webhook` → `latpeed.create_order_from_payload()` → `orders` 에 paid 행 생성 → 워커(queued) → PDF/메일 / 포트원은 `/api/webhooks/portone`
- 무료 풀이 번호: `POST https://api.paljagyeol.com/api/drafts` → `{code: "ABCD2345"}` + `draft_codes` 저장 (사용 시 payload 즉시 비움)

### 4.2 제안 스키마 (마이그레이션 초안 · 배포 안 함)

```sql
-- (초안) PayPal 결제 구분용 컬럼 — 전부 ADD COLUMN, NOT NULL DEFAULT 로 기존 행 영향 0
ALTER TABLE orders ADD COLUMN provider TEXT NOT NULL DEFAULT 'latpeed';   -- latpeed | portone | paypal
ALTER TABLE orders ADD COLUMN amount_minor INTEGER;   -- 통화 최소단위 정수: KRW 990 · JPY 450 · USD 299($2.99)
ALTER TABLE orders ADD COLUMN lang TEXT;               -- ja | en | ko (해외 유입·전환 통계용)
ALTER TABLE orders ADD COLUMN paypal_order_id TEXT;    -- PayPal Orders v2 id (ORDER-XXXX)
ALTER TABLE orders ADD COLUMN paypal_capture_id TEXT;  -- PAYMENT.CAPTURE.COMPLETED capture id
ALTER TABLE orders ADD COLUMN payer_email TEXT;        -- PayPal payer.email — email_to 와 별도 보관(30일 파기 대상)
ALTER TABLE orders ADD COLUMN dispute_status TEXT;     -- PayPal dispute 상태(최신)
CREATE INDEX IF NOT EXISTS idx_orders_provider ON orders(provider);
CREATE INDEX IF NOT EXISTS idx_orders_paypal_order ON orders(paypal_order_id);
```

- `currency` 기존 컬럼 그대로 사용: `'JPY'` | `'USD'` (기존 KRW 행과 공존)
- `payment_id`(UNIQUE) = **PayPal capture id** (`paypal_capture_id` 와 동일값) — 기존 UNIQUE·멱등 키 재사용
- `idempotency_key` = `'paypal:' || capture_id` (웹훅 재전송 멱등)
- `requested_pay_method` 기존 제약(주석 card|kakaopay|tosspay)에 `paypal` 추가 (DB CHECK 없음 → 코드 주석만 갱신)
- `webhook_events` 기존 테이블 재사용: `webhook_id` = PayPal `event.id`, `type` = `PAYMENT.CAPTURE.COMPLETED` 등
- `draft_codes` 는 그대로: 결제 전 8자리 풀이 번호(`draft_code`) → PayPal 주문 `custom_id` 로 실어 보내고, capture 완료 시 소비

### 4.3 API 흐름 (신규 엔드포인트 3개 + 웹훅 1개 · 초안)

```
① (기존) POST /api/drafts            {birth…, topic, worries} → { code: "ABCD2345" }   # 그대로
② (신규) POST /api/paypal/orders     { draft_code, product_id, lang }
      → 서버: PayPal Orders v2  POST /v2/checkout/orders
         intent=CAPTURE
         purchase_units[0].amount = { currency_code: 'JPY'|'USD', value: '450' | '2.99' }
         purchase_units[0].custom_id = draft_code
         purchase_units[0].invoice_id = draft_code + '-' + date
         application_context.return_url = https://paljagyeol.com/done.html?paypal=1
         application_context.cancel_url = https://paljagyeol.com/?paypal=cancel
      → { paypal_order_id, approve_url }   # 브라우저는 PayPal SDK 버튼 또는 approve_url 로 이동
③ (신규) POST /api/paypal/capture     { paypal_order_id }
      → 서버: POST /v2/checkout/orders/{id}/capture  → capture.status == COMPLETED
      → orders 행 생성(status=paid, provider='paypal', currency, amount_minor) → 워커 enqueue → PDF/메일
④ (신규) POST /api/paypal/webhook     PayPal → 서버
      헤더 PAYPAL-TRANSMISSION-* + body 로  POST /v1/notifications/verify-webhook-signature
      (auth = PAYPAL_CLIENT_ID:SECRET, webhook_id = PAYPAL_WEBHOOK_ID) → verification_status == SUCCESS 만 처리
      이벤트: PAYMENT.CAPTURE.COMPLETED → paid(멱등) / PAYMENT.CAPTURE.DENIED → failed
              PAYMENT.CAPTURE.REFUNDED → refunded / CUSTOMER.DISPUTE.CREATED → dispute_status
      항상 200 빠르게(5초 내) → 처리 실패는 500 → PayPal 재전송
```

- **금액 검증**: capture 금액이 `PAYPAL_PRICES[product_id][currency]` 와 다르면 저장 전 보류 + 운영 알림(기존 `alerts.py`)
- **가격 매핑(초안)** — `PAYPAL_PRICES = { 'topic_2990': {'JPY': 450, 'USD': 299}, 'topic_9900': {'JPY': 1500, 'USD': 999}, 'topic_19800': {'JPY': 2900, 'USD': 1999} }` (USD 는 센트 정수 = `amount_minor`; ¥150/$1 은 제외 권고)
- **PDF·메일 파이프라인 재사용**: `pdfgen.py` · `worker.py` · `mailer.py` 변경 0 — `orders` 행 형태가 같으므로 그대로 큐에 넣는다. 결과 메일 발송 언어는 `lang` 기준 (PDF JA/EN 은 Phase 3)
- **환불**: PayPal Refunds API `POST /v2/payments/captures/{capture_id}/refund` (기존 `/api/orders/<token>/refund` 에 provider 분기)
- **환경변수 (초안)**: `PAYPAL_ENV=sandbox|live` · `PAYPAL_CLIENT_ID` · `PAYPAL_CLIENT_SECRET` · `PAYPAL_WEBHOOK_ID` · `PAYPAL_CURRENCY_ENABLED=JPY,USD`  (값은 서버 env / vault 에만)
- **통계**: `payment_stats_log` 는 기존 대로 `order_token_hash` 만 저장. 해외 구분은 `orders.provider='paypal'`·`lang` 으로 조회
- **개인정보 30일 파기**: PayPal `payer_email` 도 기존 `email_to` 파기 로직(30일)에 포함

### 4.4 배포 순서 (초안 · 형준님 승인 전 실행 금지)

1. PayPal 샌드박스(개발자 앱)에서 4.3 흐름 E2E — 소액 테스트 1건 + 취소 1건 + 환불 1건
2. 실계정 전환: `PAYPAL_ENV=live` · Live Client ID/Secret · 웹훅 등록(`https://api.paljagyeol.com/api/paypal/webhook`)
3. `/var/backups/paljagyeol/pre-paypal-YYYYMMDD/` 백업 + md5 + `rollback.sh`
4. `orders` 마이그레이션(ADD COLUMN) → 서버 재시작 → `/healthz` 200
5. JA/EN 페이지에 결제 버튼 노출 (KO 기존 래피드/KICC 그대로)
6. 무결제 테스트 3건 → 실결제 최소 1건($1대 또는 ¥450) → 환불 1건 확인

---

## 5. PayPal 에 보내는 사전 문의 문안 (🍌 초안 → 🙋 전송)

> **제목**: Business account — digital goods micro-payment pricing & category confirmation
>
> Hello, I'm the owner of a small Korean sole proprietorship (Paljagyeol, business registration no. 244-05-03811, mail-order business no. 2026-Yongin-Giheung-02112) selling **digital PDF readings (Four Pillars / Saju, self-reflection content)** in Japanese and English.
> 1. I would like to apply for the **Digital Goods micro-payment pricing (5.50% + fixed fee)** for JPY and USD transactions.
> 2. Please confirm that selling **digital PDF readings derived from the Four Pillars (Saju)** is permitted under PayPal's Acceptable Use Policy for my account.
> 3. I will use only standard PayPal checkout (balance and guest card). I will not enable Apple Pay, Google Pay or other alternative payment methods.
> Thank you.

- 답변·캡처는 `work/paljagyeol/i18n-v2-2026-12-27/sources/` 에 저장 (문서 내 개인정보 0건 확인).

---

## 6. 🍌 피클이 미리 준비해 둔 것 (지금 — 라이브 무변경)

| 준비물 | 상태 | 위치 |
|---|---|---|
| 홈 JA/EN 사본 v2 (결제 버튼 넣을 자리 확인용) | ✅ `prototype/index.html` |
| 환경변수 예시 (MODE·CLIENT_ID·SECRET·WEBHOOK_ID·가격 매핑 JPY/USD) | ✅ `paypal_stub/paypal_config_example.env` |
| PayPal REST v2 스텁 (create → capture → webhook 서명 검증) + orders 마이그레이션 SQL | ✅ `paypal_stub/paypal_routes_stub.py` |
| PayPal 버튼 연동 스펙 (disable-funding=paylater,applepay,googlepay… · enable-funding=card) | ✅ `paypal_stub/PAYPAL_BUTTON_INTEGRATION_SPEC.md` |
| 가격 매핑·Orders API 요청 JSON·웹훅 이벤트 목록 | ✅ 본 문서 §3–§4 · 스텁 코드 |
| 웹훅 검증(v1/notifications/verify-webhook-signature) 흐름 | ✅ 본 문서 §4.3 · 스텁 `verify_webhook` |
| PayPal 샌드박스 E2E 스크립트(주문→승인→캡처→웹훅 시뮬) | ⏳ 계정/앱 생성 후 작성 (Client ID 필요) |
| 실제 계정 가입·인증·은행계좌·APM 설정 | 🙋 형준님 (§1) |

---

## 7. 출처 (확인일 2026-12-27 KST)

- PayPal 한국 판매자 수수료 (2026-05-28) — https://www.paypalobjects.com/marketing/ua/pdf/KR/ko/kr-ko-merchant-fees-28-may-2026.pdf (로컬 `sources/paypal_kr_merchant_fees_2026-05-28_ko.pdf`)
- PayPal AUP (2026-11-04) — https://www.paypal.com/us/legalhub/paypal/acceptableuse-full
- PayPal Apple Pay / APM — https://developer.paypal.com/platforms/checkout/apm/apple-pay
- PayPal Orders v2 (create/capture) — https://developer.paypal.com/docs/api/orders/v2/
- PayPal Webhooks 검증 — https://developer.paypal.com/api/rest/webhooks/rest/
- PayPal Refunds — https://developer.paypal.com/docs/api/payments/v2/#captures_refund
- 해외 결제 비교·타사 수수료 출처 전체 — `work/paljagyeol/i18n-plan-2026-12-27/OVERSEAS_PAYMENTS.md` §6
