# report.html · report_hold.html 사용자 노출 한국어 문구 추출표

> 2026-12-27 14:18:47 KST · overseas_server_v3 사본(`out/checkout/templates/`) · ja/en 번역용

- `report.html`(주문 재열람 페이지) **82건** · md5 `de32cf2820ef693a24ecc43877c3cc1b`
- `report_hold.html`(한 권씩 확인 중 · 도시 보류 멈춤 화면) **12건** · md5 `5f730caef4e4a1fe92ac93515449ec56`
- 보조: `report_hold.html` 의 `{{ notice }}` 서버 상수 2종 + `report.html` `#errBox` 에 찍히는 서버 API 오류 문구

## 자리표시자 표기

| 표기 | 뜻 |
|---|---|
| `{{ ... }}` | Jinja 서버 렌더 값 (HTML 쪽) |
| `{name}` | 문자열 안에 끼워 넣는 값 — 변수명 그대로 유지 |
| `contact_email` | config.CONTACT_EMAIL = ehdxo9518@gmail.com (메일 주소 그대로) |
| `retention_days` | config.report_retention_days() — 현재 30 |
| `regenLeft` | (N회 남음) 또는 (사용 완료) — 아래 report.regen.left / report.regen.used |
| `notice` | report_hold.html 전용 — 아래 server_notice_variants 중 하나 |
| `order.productName / order.orderId / order.amount` | 주문 데이터 값(고유 값, 번역 안 함) |

## report_hold.html — 멈춤 화면 (모든 문구)

| # | key | 한국어 문구 | 자리표시자 | 종류 | 줄 | 메모 |
|---:|---|---|---|---|---:|---|
| 1 | `hold.title` | 팔자결 · 한 권씩 확인 중 | — | html | 8 | <title> |
| 2 | `hold.brand` | 팔자결 | — | html | 25 | 상단 브랜드 글자(.brand) |
| 3 | `hold.h1` | 지금 한 권씩 확인 중입니다 | — | html | 26 | <h1> 제목 |
| 4 | `hold.notice` | {notice} | `notice` | html | 27 | 서버가 넣는 안내문 — 아래 server_notice_variants 중 하나(또는 번역된 값) |
| 5 | `hold.p1` | 확인이 끝나면 적어 주신 이메일로 보내 드려요. 보내기 전에는 전액 환불하실 수 있어요. | — | html | 28 | 안내문 아래 본문 |
| 6 | `hold.contact` | 문의: {contact_email} | `contact_email` | html | 29 | 문의 줄 — 메일 주소는 링크(mailto) |
| 7 | `hold.meta.product` | 주문 상품: {order.productName} | `order.productName` | html | 31 | 하단 메타(주문 상품 — 상품명은 주문 데이터 값) |
| 8 | `hold.meta.amount` | 결제 금액: {order.amount:,}원 | `order.amount` | html | 32 | 하단 메타 · 금액 + 원 단위 |
| 9 | `hold.meta.order_id` | 주문번호: {order.orderId} | `order.orderId` | html | 33 | 하단 메타(주문번호) |
| 10 | `hold.btn.home` | 첫 화면으로 가기 | — | html | 35 | 버튼 → https://paljagyeol.com/ |
| 11 | `hold.foot.biz1` | 팔자결 · 대표 인형준 · 사업자등록번호 244-05-03811 | — | html | 36 | 하단 사업자 정보 1줄(고유명사·번호는 번역 대상 아님) |
| 12 | `hold.foot.biz2` | 통신판매업 신고번호 제2026-용인기흥-02112호 | — | html | 36 | 하단 사업자 정보 2줄(고유명사·번호) |

### report_hold.html `{notice}` 로 들어가는 서버 상수 (`app.py`)

| key | 상수 | 한국어 문구 | 언제 |
|---|---|---|---|
| `hold.notice.pending_review` | `PENDING_REVIEW_NOTICE` (app.py:254) | 지금은 리포트를 한 권씩 직접 확인하고 보내 드려요. 결제 뒤 바로 열리지 않고, 확인이 끝나면 이메일로 보내 드려요. 보내기 전에는 전액 환불돼요. | 9,900·19,800원 pending_review 보류 주문 |
| `hold.notice.city_hold` | `CITY_HOLD_NOTICE` (app.py:269) | 입력하신 도시를 저희 도시 목록에서 찾지 못해 직접 확인하고 있어요. 확인이 끝나면 이메일로 보내 드려요. 보내기 전에는 전액 환불돼요. | 도시 확인 필요 HOLD(hold_reason=CITY_UNRECOGNIZED) 주문 |

## report.html — 재열람 페이지 (모든 문구)

| # | key | 한국어 문구 | 자리표시자 | 종류 | 줄 | 메모 |
|---:|---|---|---|---|---:|---|
| 1 | `report.title` | 팔자결 · 주문 재열람 | — | html | 7 | <title> |
| 2 | `report.brand` | 팔자결 | — | html | 52 | 상단 브랜드 글자(.brand) |
| 3 | `report.sub` | 주문 확인 · 유료 리포트 재열람 | — | html | 53 | 브랜드 아래 부제(.sub) |
| 4 | `report.row.amount_label` | 결제 금액 | — | html | 57 | 주문 카드 행 이름 |
| 5 | `report.row.amount_value` | {order.amount:,}원 | `order.amount` | html | 57 | 금액 + 원 단위 |
| 6 | `report.row.order_id_label` | 주문번호 | — | html | 58 | 주문 카드 행 이름 |
| 7 | `report.row.paymethod_label` | 결제수단 | — | html | 59 | 주문 카드 행 이름(value 는 paylabel 3종 중 하나) |
| 8 | `report.row.createdat_label` | 주문 시각 | — | html | 60 | 주문 카드 행 이름(value 는 날짜 서식) |
| 9 | `report.status.loading` | 상태를 확인하고 있어요 | — | html | 64 | 상태 카드 첫 기본 문구(#stTitle) |
| 10 | `report.btn.download` | PDF 저장 | — | html | 67 | 버튼(#downloadBtn, PDF 상품 ready) |
| 11 | `report.btn.screen` | 화면 열람하기 | — | html | 68 | 버튼(#screenBtn, 화면 상품 ready) |
| 12 | `report.btn.copy` | 링크 복사 | — | html | 69 | 버튼(#copyBtn) |
| 13 | `report.btn.retry` | 다시 만들기 | — | html | 72 | 버튼(#retryBtn, 생성 실패 시) |
| 14 | `report.refund.label` | 환불 | — | html | 78 | 환불 카드 행 이름 |
| 15 | `report.refund.ready_hint` | 결과물이 준비되지 않으면 문의 주세요. 바로 전액 환불해 드려요. | — | html | 78 | 환불 카드 설명 |
| 16 | `report.refund.summary` | 환불 요청하기 | — | html | 80 | <summary> 접기/펼치기 |
| 17 | `report.refund.reason_placeholder` | 환불 사유 (예: 단순 변심) | — | html | 82 | 입력칸 placeholder(#refundReason) |
| 18 | `report.refund.reason_default` | 단순 변심 | — | html | 82 | 입력칸 기본값 |
| 19 | `report.refund.btn` | 환불 요청 | — | html | 83 | 버튼(#refundBtn) |
| 20 | `report.refund.hint` | 결제를 취소하면 이 재열람 링크의 열람도 함께 닫혀요. | — | html | 85 | 환불 안내 힌트 |
| 21 | `report.refund_closed.label` | 환불 | — | html | 78 | 환불 닫힘 카드 행 이름(같은 글자) |
| 22 | `report.refund_closed.msg` | 열람·다운로드가 시작된 맞춤 리포트는 단순 변심 환불이 어려워요. (오류·누락 시 {contact_email}) | `contact_email` | html | 90 | 열람·다운로드 뒤 환불 닫힘 안내 — 괄호 안 메일 주소는 mailto 링크 |
| 23 | `report.refund_closed.hint` | 결과물이 준비되지 않았거나 오류·누락이 있다면 위 메일로 알려 주세요. 확인 후 전액 환불해 드려요. | — | html | 91 | 환불 닫힘 힌트 |
| 24 | `report.regen.summary` | 생년월일을 잘못 넣었나요? · 무료 재생성 {regenLeft} | `regenLeft` | html | 96 | <summary> — 뒤에 (N회 남음)/(사용 완료) |
| 25 | `report.regen.hint` | 받기 전이거나 이름·생년월일·시각을 단순 오타 수준으로 잘못 넣었을 때 1회 무료로 다시 만들어 드려요. 다른 분의 사주로 바꾸려면 새로 구매해 주세요. | — | html | 97 | 앞 문장의 「단순 오타 수준」「1회 무료」는 굵게(<b>) |
| 26 | `report.regen.label.year` | 년 | — | html | 99 | 무료 재생성 입력칸 라벨 |
| 27 | `report.regen.label.month` | 월 | — | html | 100 | 무료 재생성 입력칸 라벨 |
| 28 | `report.regen.label.day` | 일 | — | html | 101 | 무료 재생성 입력칸 라벨 |
| 29 | `report.regen.label.time` | 태어난 시각 | — | html | 103 | 무료 재생성 시간 입력칸 라벨 |
| 30 | `report.regen.unknown_time` | 태어난 시각을 몰라요 | — | html | 104 | 체크박스(#fixUnknown) 라벨 |
| 31 | `report.regen.btn` | 고친 정보로 무료 재생성 | — | html | 105 | 버튼(#regenBtn) |
| 32 | `report.foot.lead_bold` | 잠깐! | — | html | 111 | 하단 안내 첫 굵은 말 |
| 33 | `report.foot.lead` | 결제 완료 화면에서 링크 복사로 이 주소를 꼭 저장해 두세요. 이메일로도 같은 링크를 보내 드려요. | — | html | 111 | 「링크 복사」는 굵게(<b>) |
| 34 | `report.foot.retention` | 다시 열어 보는 링크는 결제일로부터 {retention_days}일 동안만 열려요. 기간이 지나면 입력값과 PDF가 삭제돼요. | `retention_days` | html | 112 | retention_days > 0 일 때 — 일수는 굵게(<b>) |
| 35 | `report.foot.retention_unlimited` | 재열람 보관: 주문이 유지되는 동안 무기한. | — | html | 112 | retention_days == 0 일 때(둘 중 하나만 표시) |
| 36 | `report.foot.pdf_lifetime` | PDF로 내려받아 저장하면 기간 제한 없이 소장할 수 있어요. (990원·2,990원 화면 상품은 화면으로만 보여 드리고 PDF는 없어요.) | — | html | 113 | 하단 안내 |
| 37 | `report.foot.find_link` | 링크를 잃어버렸다면 주문번호·생년월일·결제수단 3가지로 다시 찾기를 이용해 주세요. | — | html | 114 | checkout_ui=true 일 때만 — 「다시 찾기」는 /checkout#find 링크 |
| 38 | `report.foot.disclaimer` | 팔자결 · 방향을 살피는 참고용 이야기이며, 건강·법·돈 결정은 전문가와 상의해 주세요. | — | html | 115 | 하단 고지 |
| 39 | `report.paylabel.card` | 카드 | — | js | 126 | PAYLABEL — 결제수단 표시 |
| 40 | `report.paylabel.kakaopay` | 카카오페이 | — | js | 126 | PAYLABEL |
| 41 | `report.paylabel.tosspay` | 토스페이 | — | js | 126 | PAYLABEL |
| 42 | `report.copy.ok` | 링크를 복사했어요. 메신저나 메모에 붙여 두세요. | — | js | 153 | 링크 복사 성공(#copyOk, 4초 표시) |
| 43 | `report.copy.fail` | 자동 복사가 안 됐어요. 주소창의 주소를 직접 복사해 주세요. | — | js | 153 | 링크 복사 실패 |
| 44 | `report.regen.left` | ({n}회 남음) | `n` | js | 172 | 무료 재생성 남은 횟수 — '(' + o.regenRemaining + '회 남음)' |
| 45 | `report.regen.used` | (사용 완료) | — | js | 172 | 무료 재생성 소진 |
| 46 | `report.status.pending.title` | 결제를 기다리고 있어요 | — | js | 175 | 상태 제목 — status=pending |
| 47 | `report.status.pending.msg` | 결제가 끝나면 이 화면에 결과물이 자동으로 나타나요. | — | js | 176 | status=pending 본문 |
| 48 | `report.status.pending.btn` | 결제 화면으로 돌아가기 | — | js | 179 | 버튼 → /checkout (checkout_ui=true) |
| 49 | `report.status.failed.title` | 결제에 실패했어요 | — | js | 188 | status=failed |
| 50 | `report.status.failed.msg` | 결제가 완료되지 않아 결과물이 만들어지지 않았어요. 다시 결제해 주세요. | — | js | 189 | status=failed 본문 |
| 51 | `report.status.failed.btn` | 다시 결제하기 | — | js | 191 | 버튼 → /checkout (checkout_ui=true) |
| 52 | `report.status.cancelled.title` | 취소된 주문이에요 | — | js | 197 | status=cancelled |
| 53 | `report.status.cancelled.msg` | 이 주문은 취소되었습니다. 새로 주문해 주세요. | — | js | 198 | status=cancelled 본문 |
| 54 | `report.status.refunded.title` | 환불이 완료됐어요 | — | js | 202 | status=refunded |
| 55 | `report.status.refunded.msg` | 환불을 접수했어요. 결제 수단에 따라 실제 반영까지 며칠 걸릴 수 있어요. 환불된 주문의 다시 보기 링크는 더 이상 열 수 없어요. | — | js | 203 | status=refunded 본문 |
| 56 | `report.status.refunded.meta` | 환불 시각 {refundedAt} | `refundedAt` | js | 204 | status=refunded 메타 — 시각은 ko-KR 날짜 서식 |
| 57 | `report.status.pending_review.title` | 지금 한 권씩 확인 중입니다 | — | js | 210 | pendingReview=true(보류 주문) |
| 58 | `report.status.pending_review.msg` | 지금은 리포트를 한 권씩 직접 확인하고 보내 드려요. 결제 뒤 바로 열리지 않고, 확인이 끝나면 이메일로 보내 드려요. 보내기 전에는 전액 환불돼요. | — | js | 211 | pendingReview 본문 |
| 59 | `report.meta.contact` | 문의: {contact_email} | `contact_email` | js | 212 | 여러 상태에서 쓰는 메타 줄 — CONTACT 값 |
| 60 | `report.status.screen_ready.title` | 화면이 준비됐어요 | — | js | 219 | screen 상품 · screenStatus=ready |
| 61 | `report.status.screen_ready.msg` | 아래 버튼으로 화면을 여세요. 이 상품은 PDF를 만들지 않아요. 링크를 복사해 두면 기간 안에 다시 볼 수 있어요. | — | js | 220 | screenStatus=ready 본문 |
| 62 | `report.status.screen_ready.meta` | 화면 제공 · PDF 없음 | — | js | 223 | screenStatus=ready 메타 |
| 63 | `report.status.screen_failed.title` | 화면을 만들지 못했어요 | — | js | 227 | screenStatus=failed |
| 64 | `report.status.retry_msg_fail` | 다시 해도 안 되면 문의 주세요. 바로 전액 환불해 드려요. | — | js | 228 | screen/pdf 실패 공통 본문 |
| 65 | `report.status.screen_processing.title` | 화면을 준비하고 있어요 | — | js | 233 | screenStatus 준비 중 |
| 66 | `report.status.screen_processing.msg` | 보통 15초 안쪽 걸려요. 이 화면은 자동으로 새로 고쳐져요. | — | js | 234 | screenStatus 준비 중 본문 |
| 67 | `report.status.pdf_ready.title` | PDF가 준비됐어요 | — | js | 242 | PDF 상품 · pdfStatus=ready |
| 68 | `report.status.pdf_ready.msg` | 아래 큰 버튼으로 PDF를 저장하거나 링크를 복사해 두세요. PDF는 기간 제한 없이 보관하세요. 다시 보기 링크는 오늘부터 {retention_days}일 열려요. | `retention_days` | js | 243 | 뒤에 '일 열려요.' 이어 붙음 — RETENTION_DAYS 숫자 |
| 69 | `report.status.pdf_ready.suffix` | 일 열려요. | — | js | 243 | pdf_ready.msg 뒤에 붙는 조각 |
| 70 | `report.status.pdf_ready.pages` | {pdfPages}쪽 | `pdfPages` | js | 247 | PDF 메타 — 쪽수 |
| 71 | `report.status.pdf_ready.mb` | {pdfBytes}MB | `pdfBytes` | js | 248 | PDF 메타 — 용량(MB, 소수 2자리) |
| 72 | `report.status.pdf_failed.title` | PDF를 만들지 못했어요 | — | js | 253 | pdfStatus=failed |
| 73 | `report.status.pdf_creating.title_none` | PDF 생성을 준비하고 있어요 | — | js | 259 | pdfStatus=none |
| 74 | `report.status.pdf_creating.title` | PDF를 만들고 있어요 | — | js | 259 | pdfStatus=queued/processing |
| 75 | `report.status.pdf_creating.msg` | 보통 30초 안쪽 걸려요. 이 화면은 자동으로 새로 고쳐져요. | — | js | 260 | PDF 생성 중 본문 |
| 76 | `report.err.retry_fail` | 요청에 실패했어요. 잠시 후 다시 시도해 주세요. | — | js | 287 | 다시 만들기 네트워크 실패(#errBox) |
| 77 | `report.confirm.refund` | 환불을 요청할까요? 환불이 완료되면 결과물을 더는 볼 수 없어요. | — | js | 293 | confirm() 창 |
| 78 | `report.refund.request_default_reason` | 고객 환불 요청 | — | js | 296 | 사유를 비웠을 때 보내는 기본 사유(서버 기록용) |
| 79 | `report.err.refund_fail` | 환불 요청에 실패했어요. | — | js | 301 | 환불 요청 네트워크 실패(#errBox) |
| 80 | `report.err.regen_birth_required` | 고친 생년월일을 넣어 주세요. | — | js | 310 | 무료 재생성 — 년/월/일 빈칸(#regenErr) |
| 81 | `report.regen.request_reason` | 생년월일 입력 오류 정정 | — | js | 313 | 무료 재생성 요청 body.reason(서버 기록용) |
| 82 | `report.err.regen_fail` | 재생성 요청에 실패했어요. | — | js | 317 | 무료 재생성 네트워크 실패(#regenErr) |

## report.html `#errBox` 에 표시되는 서버 API 오류 문구 (`app.py`, 보조)

### `POST /api/orders/<token>/retry`

| 코드 | 문구 |
|---|---|
| `ORDER_NOT_FOUND` | 주문을 찾을 수 없습니다. |
| `ORDER_NOT_PAID` | 결제 완료된 주문만 다시 만들 수 있습니다. |
| `REPORT_EXPIRED` | (키) expired.api.REPORT_EXPIRED — ja/en 이면 주문 언어 문구 |
| `CITY_HOLD` | CITY_HOLD_MSG — 서버 상수(도시 정보를 확인하고 있어요. 확인이 끝나면 이메일로 보내 드려요. 보내기 전에는 전액 환불돼요.) |
| `ALREADY_READY` | 화면이 이미 준비되어 있습니다. / PDF가 이미 준비되어 있습니다. |

### `POST /api/orders/<token>/refund`

| 코드 | 문구 |
|---|---|
| `ORDER_NOT_FOUND` | 주문을 찾을 수 없습니다. |
| `NOT_PAID` | 결제 완료된 주문만 환불할 수 있습니다. |
| `ALREADY_OPENED` | 이미 열람하거나 내려받은 맞춤 리포트는 단순 변심으로 취소할 수 없어요. 오류·미발송 시 ehdxo9518@gmail.com 으로 알려 주세요. |
| `(PG 오류)` | portone.cancel_payment 오류 메시지(포트원 응답 그대로) |

### `POST /api/orders/<token>/regenerate`

| 코드 | 문구 |
|---|---|
| `ORDER_NOT_FOUND` | 주문을 찾을 수 없습니다. |
| `ORDER_NOT_PAID` | 결제 완료된 주문만 재생성할 수 있습니다. |
| `REPORT_EXPIRED` | (키) expired.api.REPORT_EXPIRED |
| `CITY_HOLD` | CITY_HOLD_MSG |
| `FREE_REGENERATION_EXHAUSTED` | 무료 재생성은 {n}회까지 가능합니다. 추가 문의는 환불/고객센터로 부탁드려요. |
| `INVALID_INPUT` | corrected 값이 올바르지 않습니다. |
| `REGENERATION_NOT_ALLOWED` | 무료 재생성은 토픽을 바꿀 수 없어요. 다른 주제는 새로 구매해 주세요. |
| `REGENERATION_NOT_ALLOWED` | 무료 재생성은 받기 전이거나 이름·생년월일·시각의 단순 오타 수준 정정만 가능해요. 다른 분의 사주로 바꾸려면 새로 구매해 주세요. |
| `INVALID_INPUT(parse_birth/parse_questions)` | birth(생년월일) 값이 필요합니다. · 생년월일의 년·월·일을 숫자로 넣어 주세요. · 출생 연도는 1921~2026년 사이여야 합니다. · 존재하지 않는 생년월일입니다. · calendar는 solar 또는 lunar만 가능합니다. · 태어난 시각(time)을 넣거나 시각을 모른다는 표시(unknownTime)가 필요합니다. · time은 HH:MM 형식이어야 합니다. · gender는 male 또는 female여야 합니다. |

## 번역 전 확인 메모

- report_hold.html 은 지금까지 언어 분기 없음 — lang 은 HTML lang="ko" 고정, report_page 가 lang 을 넘기지 않는다. ja/en 주문이 /report/<token> 로 바로 오면 이 화면이 한국어다.
- report.html 도 lang 분기 없음(재열람 페이지). 메일은 ja/en 모두 /report/<token>/screen 로 연결한다.
- 금액 단위 「원」·날짜 ko-KR 서식(kst)은 report.html 안에 있다 — ja 는 ¥, en 은 $ 표기가 필요할 수 있음(범위 밖 확인).
- 사업자 정보(상호·대표자·등록번호·주소·통신판매업·호스팅)는 환불 페이지 s10 과 같은 문제 — 표기 확정은 형준님 확인 대기.

## 빠짐 검사 (템플릿 한글 조각 ↔ 표)

| 파일 | 한글 조각 수 | 표에 안 걸린 조각 |
|---|---:|---|
| report_hold.html | 11 | 0 |
| report.html | 88 | 0 |

