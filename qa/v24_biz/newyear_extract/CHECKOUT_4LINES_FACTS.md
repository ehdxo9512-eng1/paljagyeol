# 🔎 신년 결제 버튼 위 「4줄」 실제 값 확인 (읽기 전용 · 라이브 실측 2026-12-27 09:38~09:55 KST)

클로드 제안(`1586536763638161501`): *버튼 바로 위에 네 줄: 몇 쪽 / 받는 방법과 걸리는 시간 / 다시 볼 수 있는 기간 / 환불. 피클, 실제 값으로 채워 주세요.*

기준: 라이브 `index.html` `a03f802e` · `config.py` `3aa16be5` · `latpeed.py` `35052c46` · `pdfgen.py` `9b2fa001` · `app.py` `39418ff9` · `pages-repo/terms.html`·`refund.html`·`done.html` · 서버 env `REPORT_RETENTION_DAYS=30` `REFUND_SLA_HOURS=24` `AUTO_REFUND_ENABLED=false`

---

## 1) 몇 쪽? — **현재 2027 신년은 "화면으로 보기" 상품, PDF 없음**

| 근거 | 값 |
|---|---|
| `config.py` `PRODUCTS["newyear_990"]` | name **`2027 신년운세 (화면으로 보기)`** · price 2,990 · `deliverable: "screen"` · `pdf: None` · description **`2027 정미년 한 해 총평 + 힘이 붙는 달 + 열두 달 전체 · 화면으로 보기 · PDF 없음`** · `pages_label` 없음(결제 페이지 쪽수 표기 없음) |
| `terms.html` (2026-12-24 개정) | 「**2027 신년운세 (2,990원): 2027년 한 해 흐름과 달별 풀이를 결제 직후 화면으로 보여 드립니다. PDF는 없습니다.**」 |
| `latpeed.py` 주문 생성 | `deliverable_type = product["deliverable"]` → `"screen"` · `pdf_status: "none"` · `screen_status: "queued"` |
| `pdfgen.py` | `build_screen_data` → `_screen_newyear` (웹 결과 HTML/CSS 생성). `render_newyear`(`newyear_report.html`) 템플릿은 남아 있으나 지금 주문 경로(PDF 상품 목록 `PDF_PRODUCT_IDS`)에는 없음 |
| **PDF 템플릿으로 실제 렌더하면** | **3쪽** — 1쪽 표지(총평·조심할 것·밝게 잡히는 달·이 PDF 보는 법), 2쪽 `2027년 열두 달 — 나머지 열한 달`(2~8월), 3쪽 `2027년 열두 달 — 이어서`(9월~2028년 1월)+요약 그리드. `out/rendered/newyear_pdf_check.json` (쪽별 이미지 `[0,0,0]`) |

**→ 버튼 위에 정직하게 쓸 수 있는 실값**: `PDF 없음 · 화면으로 바로 보기 — 한 해 총평 + 열두 달 전체(12개월)` (PDF로 뽑으면 3쪽 분량). "N쪽 PDF"라고 쓰면 사실과 다름.

## 2) 받는 방법과 걸리는 시간

- **경로**: 래피드 결제 완료 → `latpeed` 웹훅 → 주문 생성(`screen_status: queued`) → `worker._process_screen` → `pdfgen._screen_newyear`(서버 Playwright가 라이브 `index.html`의 `#nyRes` 잠금 해제 화면을 그대로 추출) → `screen_status: ready` → `delivery.deliver` 이메일 발송.
- **이메일**: 제목 **`[팔자결] 2027 신년 풀이가 준비됐어요`** (delivery.py `_subject`). 본문: *"결제해 주신 2027 신년 핵심 풀이가 준비됐어요. 아래 링크에서 바로 보실 수 있어요."* / `■ 보기: 화면으로 바로 보기` / 버튼 **`결과 바로 보기`** → `https://paljagyeol.com/report/<token>/screen` / *"위 링크는 오늘부터 30일 동안 열려 있어요."* (delivery.py `build_message`, screen 분기) · 첨부 없음(PDF 없음).
- **시간**:
  - 생성: 결제 완료 화면(`done.html`) 폴링 안내 **"리포트를 만들고 있어요. 보통 10~20초 걸려요."** (done.html L259) — 실제 `_screen_newyear` 빌드는 몇 초(신년 PDF 렌더 실측 build_ms 2.8초).
  - 도착 안내: done.html **"990원·2,990원은 보통 1~3분 안에 도착해요. 10분이 지나도 안 오면 알려 주세요."** (L130)
  - 바로 보기: 같은 화면의 **「내 결과 바로 보기」**(8자리 풀이 번호)로도 열 수 있음.
  - 미수신: done.html **"24시간 안에 못 받으셨다면 전액 환불해 드려요."** (`REFUND_SLA_HOURS=24`)

**→ 실값**: `결제 후 10~20초면 만들어져요. 이메일로 받은 링크(또는 결과 화면의 「결과 바로 보기」)로 보통 1~3분 안에 열람 — 10분 넘게 안 오면 알려 주세요.`

## 3) 다시 볼 수 있는 기간 — **30일**

| 근거 | 값 |
|---|---|
| 서버 env `/etc/paljagyeol/checkout-server.env` (09:52 실측) | **`REPORT_RETENTION_DAYS=30`** |
| `config.report_retention_days()` | 기본 30일 (`REPORT_RETENTION_DAYS`, 0=무기한) — 주석: *"기간이 지나면 링크 410 + 저장된 입력값·PDF 실제 삭제"* |
| `newyear_screen.html` | **"이 화면은 받은 링크로 {{ retention_days }}일 동안 다시 볼 수 있어요."** → 30일 |
| `terms.html` 「구매한 파일」 | *"웹에서 다시 열어 보는 링크는 풀이를 처음 받은 때부터 30일 동안 열리고, 그 뒤에는 만료됩니다."* (PDF 상품은 "내려받아 저장하면 기간 제한 없이 소장") |
| `done.html` | *"다시 보기 링크는 30일 동안 열려요."* |
| `app.py` | 만료 시 `/report/<token>`, `/report/<token>/screen` 모두 **410** `report_expired.html` |

**→ 실값**: `받은 날부터 30일 동안 같은 링크로 다시 볼 수 있어요. 기간이 지나면 링크가 닫혀요.`

## 4) 환불 기준

| 상황 | 기준 | 출처 |
|---|---|---|
| **받아 보기 전** | 결제한 뒤 **풀이를 열거나 PDF를 받기 전**이라면 **7일 안에 전액 환불** | `refund.html` 「받아 보기 전」 |
| **제공이 시작된 뒤** | 풀이를 열거나 PDF를 내려받은 뒤에는 **단순한 마음의 변화로는 환불되지 않음** (상품 화면에서 안내, 무료 미리보기 제공) | `refund.html` 「제공이 시작된 뒤」 · `terms.html` 「구매 취소」 |
| 만들기 실패 | 풀이·PDF가 만들어지지 않으면 **다시 만들어 드리거나 전액 환불** | `refund.html` 「만들기에 실패했다면」 |
| 내용 오류·입력과 다른 결과 | 받은 날부터 3개월 안, 알게 된 날부터 30일 안에 말씀 → 재제작 또는 환불 | `refund.html` 「환불해 드리는 경우」 |
| 오류·중복 결제 / 만 19세 미만 | **전액 환불** | `refund.html` |
| 미수신 | **24시간 안에 못 받으시면 전액 환불** | `done.html` L134 · `REFUND_SLA_HOURS=24` |
| 환불 시기 | 요청일부터 **3영업일 안** 결제 수단으로 환불 | `refund.html` 「환불 시기와 방법」 |

**→ 실값**: `열기 전 7일 내 전액 환불 · 열람 후 단순변심 환불 불가(오류·미발송 시 전액 환불) · 못 받으면 24시간 내 전액 환불`

---

## 제안: 버튼 바로 위 4줄 (실값 그대로, 짧게)

> · **화면으로 바로 보기** — PDF 없음 · 한 해 총평 + 열두 달 전체
> · **받는 방법** — 결제 후 이메일로 받은 링크 · 보통 1~3분
> · **다시 보기** — 받은 날부터 30일
> · **환불** — 열기 전 7일 내 전액 · 열람 후 단순변심 불가 · 못 받으면 24시간 내 전액

*(위 문구는 실값만 옮긴 초안입니다 — 문장 다듬기는 클로드·형준님 재량. 만약 "몇 쪽"을 꼭 넣으려면 신년 상품을 PDF 상품으로 바꾸거나(`newyear_report.html` 렌더 = 3쪽), "총평 1장 + 열두 달 12개월"처럼 쪽 대신 분량으로 쓰는 편이 사실에 맞습니다.)*
