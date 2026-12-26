# paypal_stub/ — PayPal 계정 열리면 바로 붙일 구현 준비물 (2026-12-27)

> **라이브 서버 · DB · `.env` 무변경.** 전부 "스텁/스펙"이며 PayPal 계정(Client ID·Secret·Webhook ID)이 열리면 붙인다.
> 본 문서는 `work/paljagyeol/i18n-v2-2026-12-27/paypal_stub/` + `qa/i18n_v2/paypal_stub/`

| 파일 | 내용 |
|---|---|
| `paypal_config_example.env` | 환경변수 목록 — `PAYPAL_MODE` · `PAYPAL_CLIENT_ID` · `PAYPAL_CLIENT_SECRET` · `PAYPAL_WEBHOOK_ID` · 가격 매핑(JPY/USD) · SDK `disable-funding` |
| `paypal_routes_stub.py` | PayPal REST API v2 스텁 — `create_order` → `capture_order` → `verify_webhook` → `handle_webhook_event` + `PAYPAL_MIGRATION_SQL`(orders: provider·amount_minor·lang·paypal_order_id·paypal_capture_id·payer_email·dispute_status) |
| `PAYPAL_BUTTON_INTEGRATION_SPEC.md` | 버튼 연동 스펙 — 표준 PayPal + 비회원 카드만, **`disable-funding=paylater,applepay,googlepay,venmo,…` + `enable-funding=card`**, onClick fundingSource 가드, 통화(JA=JPY / EN=USD), 체크리스트 |

## 스텁 자체 점검

```
$ python3 paypal_stub/paypal_routes_stub.py
mode: sandbox | api_base: https://api-m.sandbox.paypal.com | enabled: False | currencies: ['JPY', 'USD']
  newyear_990 JPY: 450 → 450
  newyear_990 USD: 299 → 2.99
  topic_9900 JPY: 1500 → 1500
  topic_9900 USD: 999 → 9.99
  topic_19800 JPY: 2900 → 2900
  topic_19800 USD: 1999 → 19.99
  topic_990 JPY: None → — (비활성/미설정)        # ¥150/$1 제외 권고 → 기본 비활성
  topic_990 USD: None → — (비활성/미설정)
```

## 붙이는 순서 (요약)

1. `checkout/paypal.py` ← `paypal_routes_stub.py` 복사
2. `checkout/app.py` `create_app()` 끝에 `register_paypal_routes(app)` (스텁 안 주석 참조)
3. `checkout/db.py` `_MIGRATE_COLUMNS["orders"]` 에 새 7컬럼 + 인덱스 2개 (`PAYPAL_MIGRATION_SQL` 와 동일)
4. 서버 env에 `paypal_config_example.env` 값 주입(vault) — `PAYPAL_ENABLED=0` 으로 먼저 배포 → 샌드박스 E2E → `1`
5. JA/EN 홈(사본 v2) 결제 버튼 영역에 SDK·버튼 (스펙 §1·§2) — KO 화면 무변경
6. 웹훅 등록: `https://api.paljagyeol.com/api/paypal/webhook` → 받은 ID 를 `PAYPAL_WEBHOOK_ID` 에
