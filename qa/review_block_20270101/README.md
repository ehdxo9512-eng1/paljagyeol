# 내부 시험 주문 후기 차단 + 별명 안내 문구 (2027-01-01)

형준님 `#50826` 승인(새벽 Queue #1) · 클로드 `1588236199145775307`·`1588238004454170777` 합의 반영.

## 변경 파일 (4)
- `checkout/reviews_api.py` — `is_internal_review_blocked()` 추가 · `POST /api/reviews` 에서 저장 전에 403 `REVIEW_INTERNAL_BLOCKED` · `ORDER_COLS` 에 `id, email_to` 추가
- `checkout/app.py` — `_review_ctx()` 가 같은 함수로 내부 시험 주문이면 `None`(팝업·상시버튼 미렌더)
- `checkout/config.py` — `internal_review_block_order_ids()` · `internal_test_emails()` 환경변수 읽기 함수
- `checkout/templates/_rv_popup.html` — 별명 안내 `가운데 글자를 가려서 보여요 (홍길동은 홍*동 님으로 보여요) · 비우면 익명 님`

## 차단 규칙 (checkout-server.env)
- `INTERNAL_REVIEW_BLOCK_ORDER_IDS` — 쉼표/공백 구분. DB 주문 id · `payment_id` · `order_token` · `draft_code` ·
  `order_token_hash`(sha256 앞 16자) 중 하나와 **정확히 일치**하면 차단(부분 일치 없음).
- `INTERNAL_TEST_EMAILS` — 쉼표 구분. `orders.email_to`(또는 로그인 사용자 이메일)와 소문자 **정확 일치**하면 차단.
- 두 목록이 비어 있으면 아무것도 막지 않는다(기존 동작).
- **기존 후기 `#10`(주문 `#23`)은 형준님 `#50610` 지시대로 `is_visible=1` 공개 유지 — 차단 목록에 넣지 않음**
  (`GET /api/reviews` 는 차단 목록과 무관하게 기존 후기를 그대로 노출).

## 검증 (라이브 배포 2027-01-01 02:30:36 KST)
- 임시 DB·임시 서버 사본 단위/통합 시험 **42/42 PASS**
  (id·payment_id·order_token·draft_code·order_token_hash·email·user_email 각각 차단, 부분 일치 오탐 0,
   `_review_ctx` None, `POST /api/reviews` 403 5건 후 reviews 행 +0, 일반 주문 201, 기존 후기 409)
- 라이브: 주문 9(내부 시험 이메일) 팝업 `.rvf` 사라짐 · 주문 10 일반 주문 팝업 새 문구 표시 · 390/320 가로넘침 0 ·
  POST(이미 후기 있는 주문) 12·16 → `403 REVIEW_INTERNAL_BLOCKED`, 13·23 → `409 REVIEW_ALREADY_SUBMITTED`
- `GET /api/reviews` 200 · `total 8 · average 5.0` · `#10` 공개 유지 · DB diff `{}` (orders 15 · reviews 8)
- 서비스 `paljagyeol-checkout` 재시작(PID 653128 → 658180 · NRestarts 0) · 백업
  `/var/backups/paljagyeol/review-block-20270101-20270101-023025/`
- main 브랜치는 정적 사이트 전용이라 이 파일 경로가 없어 무변경(동기화 시점 main index.html `73ffc8eb…` 그대로).

## 되돌림
백업 폴더의 원본 4파일 복사 + `/etc/paljagyeol/checkout-server.env` 에서 `INTERNAL_*` 3줄 삭제 → `systemctl restart paljagyeol-checkout`
