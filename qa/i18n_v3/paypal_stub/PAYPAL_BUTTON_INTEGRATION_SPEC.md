# 🔘 PayPal 버튼 연동 스펙 (표준 결제 + 비회원 카드만 · APM 전부 OFF)

> 2026-12-27 · 피클 · 대상: JA/EN 홈(`prototype/index.html` 의 결제 버튼 자리) → PayPal Business (KR) 1단계
> **⛔ 절대 규칙: Apple Pay · Google Pay · Pay Later(나중에 결제) · Venmo 등 APM 전부 비활성.**
> PayPal 의 **대체결제수단(APM) 약관**은 "Psychic or fortune-teller services" 를 금지 → APM 을 쓰면 그 조항에 걸린다.
> **허용: 표준 PayPal 결제(PayPal 잔액) + 비회원 카드 결제(Visa/Master/JCB, PayPal 계정 없이 카드 입력).**
> 라이브 서버·DB·`.env` 무변경 (이 문서는 스펙만).

---

## 1. PayPal JS SDK — `<script>` 태그 (언어별 통화)

JA 페이지 = **JPY**, EN 페이지 = **USD**.

```html
<!-- JA (JPY) -->
<script id="paypal-sdk-ja"
  src="https://www.paypal.com/sdk/js?client-id=PAYPAL_CLIENT_ID&currency=JPY&intent=capture&components=buttons&enable-funding=card&disable-funding=paylater,applepay,googlepay,venmo,bancontact,blik,eps,giropay,ideal,mercadopago,p24,sepa,sofort"
  data-page-type="checkout"
  data-sdk-integration-source="button-factory"></script>

<!-- EN (USD) -->
<script id="paypal-sdk-en"
  src="https://www.paypal.com/sdk/js?client-id=PAYPAL_CLIENT_ID&currency=USD&intent=capture&components=buttons&enable-funding=card&disable-funding=paylater,applepay,googlepay,venmo,bancontact,blik,eps,giropay,ideal,mercadopago,p24,sepa,sofort"></script>
```

- `disable-funding=` **필수 목록**: `paylater, applepay, googlepay, venmo` + 기타 유럽 APM(`bancontact,blik,eps,giropay,ideal,mercadopago,p24,sepa,sofort`).
  **`card` 는 disable 목록에 넣지 않는다** — `enable-funding=card` 로 "Debit or Credit Card(비회원 카드)" 버튼을 명시적으로 켠다.
- `intent=capture` (1회성 일시불 — **구독·자동결제·Vault 금지**).
- `client-id` 는 **vault/env 로만 주입** (HTML 소스·문서·채팅에 평문 금지). 샌드박스 테스트는 sandbox 앱 client-id.
- 두 통화를 한 페이지에 둘 필요 없음: `document.documentElement.lang === 'ja'` → JPY SDK, `'en'` → USD SDK.

## 2. 버튼 렌더 (JS)

```js
const cur = document.documentElement.lang === 'ja' ? 'JPY' : 'USD';
const productId = 'newyear_990';           // KO 상품 ID와 동일 (newyear_990 | topic_9900 | topic_19800)
const draftCode = window.__pjDraftCode;    // ① 기존 POST /api/drafts 로 받은 8자리 풀이 번호

paypal.Buttons({
  style: { layout: 'vertical', color: 'gold', shape: 'pill', label: 'pay', height: 48 }, // 시각은 홈 금빛 톤과 맞춤(금색/알약)
  // ② 주문 생성 — 금액은 서버가 PAYPAL_PRICES 로 정한다(클라이언트 금액 전송 금지)
  createOrder: () => fetch('/api/paypal/orders', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ draft_code: draftCode, product_id: productId, currency: cur, lang: lang })
    }).then(r => r.json()).then(j => j.paypal_order_id),
  // ③ 승인 직후 서버 캡처 → orders(paid) → 워커 enqueue
  onApprove: (data) => fetch('/api/paypal/capture', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ paypal_order_id: data.orderID })
    }).then(r => r.json()).then(j => { if (j.ok) location.href = '/done.html?provider=paypal&token=' + j.order_token; }),
  onCancel: () => showToast('お支払いを中止しました / Payment cancelled'),
  onError: (err) => reportToServer('paypal_js_error', err),
  // APM 이 섞여 들어오는 경우까지 방어: fundingSource 가 paypal/card 가 아니면 차단
  onClick: (data, actions) => {
    const fs = (data && data.fundingSource) || '';
    if (fs && !['paypal', 'card'].includes(fs)) return actions.reject();
    return actions.resolve();
  }
}).render('#paypalButton');
```

- `onClick` 가드: `fundingSource` 가 `paypal`·`card` 가 아니면(예: paylater·applepay·googlepay·venmo) **`actions.reject()`**.
- 서버 쪽 `capture_order` 응답의 `payment_source` 도 함께 검사해 `paypal`/`card` 외이면 보류(멱등 소비 전).
- 버튼 라벨은 PayPal 브랜드 규칙(label 'pay' = "PayPal로 결제")을 쓰고, 옆에 한 줄 안내를 둔다:
  - JA: `PayPal またはカードでお支払い（PayPal アカウントなしでも可）`
  - EN: `Pay with PayPal or card — no PayPal account needed`
- 결제 버튼 **위**에 고지(기존 `PAYPAL_SETUP_CHECKLIST.md`·`CHANGELOG_CLAUDE_FIXES.md` #13):
  사업자 정보(Paljagyeol·대표 인형준·사업자등록번호 244-05-03811·통신판매업 제2026-용인기흥-02112호·주소·연락처) · **[返金ポリシー / Refund policy]** 링크(`refund.html`) · `デジタルコンテンツ（PDF・メール送付）` 고지.

## 3. 대안: PayPal 대시보드 "결제 버튼/링크" (코드 없이 바로)

PayPal Business 계정이 열리면 대시보드 → **PayPal 버튼** → "Buy Now(1회성)" 로 상품·통화별 링크 생성도 가능:

| 상품 | JPY 링크 | USD 링크 | 비고 |
|---|---|---|---|
| 2027 신년운세 (2,990원) | ¥680 | $4.99 | 확정 (2026-12-27) |
| 한 주제 상세 (9,900원) | ¥1,800 | $12.99 | 확정 (2026-12-27) |
| 고민 3개 깊이 (19,800원) | ¥3,480 | $24.99 | 확정 (2026-12-27) |
| 맛보기 (990원) | ¥300 | $1.99 | 확정 (2026-12-27) |

- 버튼 설정에서 **"소비자에게 결제 수단 선택 표시" 중 Apple Pay / Google Pay / Pay Later 등 체크 해제**(전부 OFF), **카드 결제 허용**은 ON.
- 단, 대시보드 버튼 링크는 `custom_id`(풀이 번호) 연동이 약해 웹훅 매칭이 번거로움 → **권장: §1·§2 JS SDK + Orders v2**(풀이 번호 `draft_code` 를 `custom_id` 로 실어 보냄).
- 버튼 링크를 쓸 경우: `invoice_id`·메모 필드에 풀이 번호를 넣는 옵션을 쓰고, 웹훅 `custom`/`invoice_id` 로 매칭.

## 4. 서버 연동 요약 (자세한 건 `paypal_routes_stub.py`)

| 단계 | 엔드포인트 | PayPal API | 비고 |
|---|---|---|---|
| ① 주문 생성 | `POST /api/paypal/orders` | `POST /v2/checkout/orders` | `custom_id=draft_code`, `amount={currency_code, value}` (서버 가격표) |
| ② 승인 | PayPal 버튼 | — | `onApprove` → ③ |
| ③ 캡처 | `POST /api/paypal/capture` | `POST /v2/checkout/orders/{id}/capture` | 금액 재검증 → `orders` 행(paid, provider='paypal', currency, amount_minor) → 워커 enqueue |
| ④ 웹훅 | `POST /api/paypal/webhook` | `POST /v1/notifications/verify-webhook-signature` | `PAYMENT.CAPTURE.COMPLETED/DENIED/REFUNDED`, `CUSTOMER.DISPUTE.CREATED` |

- `orders` 스키마 마이그레이션: `paypal_routes_stub.PAYPAL_MIGRATION_SQL` (provider·amount_minor·lang·paypal_order_id·paypal_capture_id·payer_email·dispute_status + 인덱스 2개)
- 웹훅 이벤트 등록(PayPal 대시보드 → Webhooks): URL `https://api.paljagyeol.com/api/paypal/webhook`, 이벤트 위 목록. 등록 후 받은 **Webhook ID** → `PAYPAL_WEBHOOK_ID`.
- 환경변수: `paypal_stub/paypal_config_example.env` 그대로.

## 5. 연동 후 체크리스트 (계정 열리면)

- [ ] 샌드박스: 주문 생성 → 버튼에 **PayPal / Debit or Credit Card** 두 가지 외 다른 버튼 없음(Apple Pay·Google Pay·Pay Later 없음) 확인
- [ ] 샌드박스 결제 1건 → capture COMPLETED → `orders.provider='paypal'`·`currency='JPY'`·`amount_minor=680` 행 + 워커/Pdf/메일 정상
- [ ] 웹훅 서명 검증 SUCCESS + 재전송 멱등(같은 event.id 두 번 와도 1건)
- [ ] 금액 위변조 시도(클라이언트가 다른 금액) → 서버 가격표 금액으로만 생성되는지
- [ ] 환불 1건 → `PAYMENT.CAPTURE.REFUNDED` → status refunded
- [ ] `capture` 응답 funding source 가 `card`/`paypal` 인지(그 외 reject) 확인
- [ ] `PAYPAL_ENABLED=1` 로 JA/EN 홈 버튼 노출 · KO 화면 무변경
- [ ] 백업 `/var/backups/paljagyeol/pre-paypal-YYYYMMDD/` + md5 + rollback.sh
