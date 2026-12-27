# 🔧 v25 메타문장 교체 검증 + 래피드 `?draft=` 990원 시험 링크 준비 (2026-12-27 10:11~ KST)

> **라이브 파일·DB 무변경** · 로컬 사본(`work/paljagyeol/v25-meta-fix-2026-12-27/`)만 · DB 쓰기 0 · 결제 0 · 메일 0
> (서버 확인은 전부 읽기 전용: 파일 읽기·DB `mode=ro` SELECT·`dry_run=1` 웹훅 검사 → 전후 카운트 9|59|9 동일)

## 1. `answer_v25.js` 교체 · gate 재실행

### 입력 — Discord `#머니마니머니` 메시지 `1586550094872842503` (클로드 10:03:39 KST)
| 항목 | 값 |
|---|---|
| 첨부 | `answer_v25.js` · 280,932B · 564줄 |
| md5 | **`b0fcfabbce4b58f5047994e1bf46e79a`** — 기대값 일치 ✓ |
| sha256 | `6827c761df71f602e84de92a90bb0ba6e8bad78c127ef1afd09a466aea7f0926` |
| 깨짐 | U+FFFD 0 |

- v24(`99b12f29…`) → v25(`b0fcfabb…`) **바뀐 줄 8줄**(diff `out/answer_v24_vs_v25.diff`): 메타 문장 4곳만(2갈래 × 2문장), 답·규칙 그대로.

### 사본 `topic_maker_v2.v25.html`
| 항목 | 값 |
|---|---|
| base | `work/paljagyeol/v24-free-answer-2026-12-27/build/topic_maker_v2.v24.html` **`6c238e3fd8a6f08e946ac49bcaa78930`** · 8,256,739B |
| 교체 범위 | **`deep_v25/answer.js` 블록만** (a0=6,823,520 → a1=6,953,678) · 헤더 마커 `99b12f29` → `b0fcfabb` · 본문 = `answer_v25.js` 바이트 그대로 |
| **사본 `build/topic_maker_v2.v25.html`** | **`048fff397aa63f2fabd314b1431ab90e`** · **8,256,739B** |
| 블록 밖 변경 | **0바이트** — prefix sha256 `b2ce0ecd…` 동일 · suffix sha256 `fe93cfe3…` 동일 · 블록 밖 diff 0줄 |
| 마커 | 옛 `99b12f29` **0회** · 새 `b0fcfabb` **1회** · 파일 전체 U+FFFD **0** |

### 4개 메타 문장 확인
| 문장 | 소스(`answer_v25.js`/v25 html) | v24 PDF → v25 PDF |
|---|---|---|
| `앞의 답과 겹치지 않게` | **0** / **0** (v24에는 2) | 2 → **0** |
| `달은 앞의 답에서 고른 때와 같아요` | **0** / **0** (v24에는 1) | 1 → **0** |
| `이 고민은 겉에 드러난 인성을 살펴 읽었어요` | 코드가 조합: `'이 고민은 '+seen+' '+g+'을 살펴 읽었어요'` (`seen="겉에 드러난"`, `g="인성"`) — 리터럴 0, 템플릿 2 | p38 **출력 확인** `이 고민은 겉에 드러난 인성을 살펴 읽었어요` (p39는 `…재성을…`) |
| `좋은 때는 앞의 고민과 같은 달이에요` | **1** / **1** | 질문 2·3에 「언제」 질문이 오는 별도 렌더(`v25_when_check.pdf`) p38에서 **출력 확인** (`좋은 때는 앞의 두 고민과 같은 달이에요`도 p39 1) |

### 렌더 · gate.py 8판
- 렌더: 사업(work) 19,800원 1권 — 정도윤(1990-11-03 07:40 서울, 남)·`내 일을 시작하고 싶어요`·질문 3개(일을 넓혀도/가격을 올려도/계속할지 줄일지) · 무결제 경로 · 라이브 코드 사본 `latpeed.py 35052c46`·`pdfgen.py 9b2fa001`
  - **41/41쪽** · `over []` · `page_errors []` · `console_errors []` · 질문 3/3 PDF 안에서 찾음 (9.3초)
  - PDF `qa/pdf/v25_work_19800_biz.pdf` md5 **`83ac6fb1ab6e624f3e2d56bdf4ad45fe`** · 2,832,988B
  - v24 PDF와 텍스트 비교: **p38·p39만 바뀜** (메타 문장 2곳) — 나머지 쪽 동일
  - PNG: `qa/pdf/v25_work_19800_biz_p1.png` · `_p38.png` · `_p39.png`
- **gate.py 8판 `ac2205d9…`: PASS (exit 0 · bad 0)** — `합격 v25_work_19800_biz.pdf 41쪽 0건 (글자를 못 읽는 그림 쪽 [1, 6, 9, 16, 34, 35, 41]: 사람이 봐요) / 모두 1 권, 걸린 것 0`
- 추가 렌더 `qa/pdf/v25_when_check.pdf` md5 `386752b0d90bb4ccf7fc3df4ccbcebf4` (41쪽, 9.5초) — 「좋은 때는 앞의 고민과 같은 달이에요」 출력 확인용
- 검증 JSON: `out/verify_v25.json` · `out/build.json`

---

## 2. 래피드 `?draft=` 990원 시험 결제 링크 (형준님 직접 결제용)

### 확인한 서버 사실 (iwinv `49.247.211.241` `/opt/paljagyeol/checkout-server`, 읽기 전용)
- md5: `config.py 3aa16be5` · `app.py 39418ff9` · `latpeed.py 35052c46` · `db.py b3d9b802` · `pdfgen.py 9b2fa001`
- **topic_990 상품 URL**: `config.PRODUCTS["topic_990"]` = `핵심 한 장 (화면으로 보기)` · 990원 · `deliverable=screen` · `questions=0`
  - 래피드 상품 코드 매핑 `latpeed.py LATPEED_PRODUCT_MAP`: `nmmwr → topic_990` (**대소문자 무시**)
  - 라이브 index.html `prU[0]` = **`https://www.latpeed.com/products/nmmWR`**
- **`customParams` 로 실리는 쿼리 파라미터 이름**: 래피드 프론트 `getCustomParams(query)`(latpeed `app.js` 모듈, 사전 조사 `checkout3-research-2026-12-27/REPORT.md`)가 예약어 `shortId · spaceId · theme · option_id · coupon_code` **5개를 뺀 모든 문자열 쿼리 파라미터를 `customParams` 객체로** 만들어 `createPayment` 에 실음 → **이름은 자유(우리가 정함)**. 예약어가 아닌 `draft` 를 쓰면 `customParams = {"draft": "TEST990A"}`.
- **서버 웹훅(`POST /api/latpeed/webhook`)은 `customParams` 를 읽지 않음**: 서버 코드 전체에서 `customParams` 문자열 **0건**. 풀이 번호는 `payment.forms` 평탄화(`flatten_forms`)에서만 찾음 — 질문명에 `풀이 번호/풀이 코드/draft code` 가 있거나 8자리 코드가 DB `draft_codes` 에 있을 때(`find_draft_code`).
- **`customParams`(raw payload) 저장 위치: 없음** (DB·로그 어디에도 안 남음)
  - DB: `orders`·`events`·`webhook_events` 에 raw 컬럼 없음. `latpeed_webhook_received` 이벤트엔 `{type, amount, productId, payMethod, formsCount, warnings, emailProvided, unknownQuestionCount, draftCode(bool)}` 만. `webhook_events` 는 `webhook_id, at, type, payment_id, result` 만. events 전수 `LIKE '%customParams%'` **0행**.
  - 로그: 앱은 `latpeed-webhook` 로거로 거절/예외만 남기고 본문을 안 찍음. werkzeug 요청줄엔 `POST /api/latpeed/webhook?secret=<redacted> 200`(n/a — nginx `access_log off`)만. `server.py` 가 시크릿 마스킹.
  - → **지금 구조로는 시험 결제를 해도 `customParams` 가 도착했는지 우리 서버에서 확인할 수단 없음.**
- **`dry_run=1` 읽기 전용 실험(저장 0, DB 카운트 9|59|9 그대로)**:
  - forms 에 `풀이 번호`=`TEST990A` + `customParams:{"draft":"TEST990A"}` → `{"ok":true,"dryRun":true,"draftCode":true,"draftStatus":"invalid","amount":990,"formsCount":1}`
  - forms 없고 `customParams.draft` 만 → `draftCode` 조차 안 잡힘: 일반 8문항 경로로 흘러 `{"productId":"topic_990",…,"formsCount":0,"warnings":["BIRTH_MISSING","GENDER_MISSING"]}` (실제 웹훅이면 422)
  - → 서버는 `customParams` 를 전혀 안 봄. 현재 라이브 흐름은 「웹에서 만든 8자리 풀이 번호를 래피드 설문 1번 칸에 붙여넣기」 그대로.

### 시험 URL (형준님 직접 클릭·결제용)
```
https://www.latpeed.com/products/nmmWR?draft=TEST990A
```
(형식 맞는 없는 번호 대안: `https://www.latpeed.com/products/nmmWR?draft=TEST99A2` — `TEST990A` 는 풀이 번호 알파벳에 없는 `0` 포함)
- 실브라우저로 열어 확인(로그인 없이 공개): `[팔자결] 핵심 한 장` **990원** 상품 정상 표시 → 「구매하기」 → `/products/nmmWR/pay?draft=TEST990A&theme=dark` 로 쿼리 유지, 설문은 **`1. 풀이 번호 (방금 자동 복사됐어요! 아래 빈칸을 꾹 눌러 붙여넣기 하세요)`** 한 칸(필수 `•`, 빈칸이면 「다음」 비활성).
- 브라우저에서 직접 입력해 봐도 `?draft=` 값이 그 칸에 **자동으로 채워지지 않음**(빈칸). 값을 한 글자라도 입력해야 「다음」이 열림 → **「링크만 누르고 결제」는 불가**, 그 칸에 누군가 값을 넣어야 함.
- 값 선택지:
  - (권장·실패 위험 없음) 사이트에서 무료 풀이 → 990원 결제하기 → 자동 복사된 **실제 풀이 번호**를 칸에 붙여넣기. URL의 `draft=` 에도 그 번호를 넣어 열면 됨. 이 경우 정상 주문·화면 열림(오늘 09:36 KST topic_990 주문처럼 draftCode=true).
  - (순수 시험) 칸에 `TEST990A` 입력 → 래피드 결제는 성공하지만 우리 웹훅은 `DRAFT_CODE_INVALID` 422 + 운영자 알림(해당 번호 없음) → **주문·화면 없음, 990원만 나감** → 환불 필요하면 래피드 관리자에서 취소.
- 래피드 화면으로 확인한 것 (읽기만 · 변경 0):
  - 판매자 상품 관리(nmmWR) → 외부 툴 연동 탭: Webhook 「연동 중」 + 「연동 해제」 버튼만, **전송 기록·페이로드 보기 화면 없음**.
  - 구매자 결제 상세 `/payments?merchant_uid=…`: 상품·판매자·구매자·구매자 설문·결제 금액·영수증만 — **`customParams`/추가 파라미터 표시 없음**(페이지 내 `custom`·`파라미터` 0건).
  - 공개 JS `app.js` 에도 `customParams` 문자열 0건 → 래피드 화면에서 `customParams` 를 볼 경로는 없음.

### 결제 후 확인 절차 (읽기 전용)
- 실행 준비된 스크립트: `scripts/check_after_payment.py [--since "15 minutes ago"]` — SSH 읽기 전용으로 DB 카운트·최근 주문 3건(개인정보 컬럼 제외)·최근 이벤트 6건·latpeed 웹훅 로그(시크릿 마스킹)를 출력. 현재 실행값: `orders=9 events=59 webhook_events=9 draft_used=1 draft_live=4` (10:2x KST, 변경 0).
1. 서버 DB 읽기 전용 확인 (변경 0):
   - `sqlite3 "file:/var/lib/paljagyeol/data/checkout.db?mode=ro" "SELECT id, product_id, amount, status, deliverable_type, draft_code IS NOT NULL, created_at FROM orders ORDER BY id DESC LIMIT 3;"`
   - `… "SELECT at, type, substr(detail_json,1,200) FROM events ORDER BY id DESC LIMIT 6;"`
   - 정상 풀이 번호로 결제 시: `orders` 1행 + `latpeed_webhook_received`(draftCode:true) → `latpeed_order_created` → `screen_ready` → `email_sent`.
   - `TEST990A` 로 결제 시: 새 주문 0, 앱 로그에 `POST /api/latpeed/webhook … 422` + `latpeed_webhook_unprocessable code=DRAFT_CODE_INVALID` 알림.
2. **`customParams` 도착 여부를 확인하려면** (지금 서버엔 저장 지점이 없음 — 기존 DB/로그 안 건드리는 방법):
   - ① 래피드 **판매자 화면** 결제 상세에 추가 파라미터가 보이는지 형준님 계정으로 확인 — 단, 래피드 공개 JS(`app.js`)에 `customParams` 문자열 0건이라 화면 노출 가능성은 낮음.
   - ② 가장 확실: nmmWR 상품의 「외부 툴 연동 → 웹훅」 URL을 **임시 echo 수신기**(예: `https://webhook.site/<uuid>`)로 잠깐 바꿔 시험 결제 1건 → 받은 JSON 원문에서 `customParams` 확인 → **바로 원래 웹훅 URL로 되돌리기**. (형준님 계정에서 하는 설정 변경 — 이 작업에선 안 함)
   - ③ 래피드 고객센터 문의: “결제 생성 시 `customParams` 가 「상품 결제 완료」 웹훅 페이로드에 포함되나요? 필드 위치는?”
   - ④ (나중에 필요 시) 서버 코드에 raw 웹훅 본문을 별도 파일로 남기는 1줄 추가 — **라이브 코드 변경이라 이번 범위 밖(승인 필요)**.
   - 결론: `customParams` 가 웹훅으로 안 돌아오면 `?draft=` 로 풀이 번호를 자동 전달하는 경로는 못 씀(설문 프리필도 없음). 돌아오면 서버 `normalize/find_draft_code` 에 `customParams.draft` 우선 매칭 추가 + 설문 문항을 「선택」으로 바꾸는 2단계 수정이 필요.

### 파일
- `inputs/`: `answer_v25.js` · `attach_urls.json` · `gate.py`(8판 ac2205d9)
- `build/topic_maker_v2.v25.html` (+ `fonts2`·`pdf_assets` 심링크)
- `out/`: `build.json` · `answer_v24_vs_v25.diff` · `verify_v25.json` · `rec/v25_work_19800_biz.json` · `graph/v25_work_19800_biz.json` · `gate/v25_work_19800_biz.json` · `gate_summary.json`
- `qa/pdf/`: `v25_work_19800_biz.pdf`(+`_p1·_p38·_p39.png`) · `v25_when_check.pdf`
- `scripts/`: `fetch_discord_v25.py` · `build_v25.py` · `render_v25.py` · `render_v25_when.py` · `gate_v25.py`
- `REPORT_v25.md` (이 파일)
