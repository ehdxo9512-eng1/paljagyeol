# 🔎 결제 전환 3묶음 사전 조사 — (1) 연애 상태별 얼굴 그림 · (2) 래피드 draft_code 자동 전달 (읽기 전용 · 라이브 무변경)

조사 시각 2026-12-27 09:06~09:20 KST · 대상: 라이브 `topic_maker_v2.html` md5 `2d7b0c1e8376f42cdbbaa7a5efdd6a51` (= `work/paljagyeol/v22-final-2026-12-27/build/topic_maker_v2.v22.html`) · `checkout-server` 코드 · Latpeed 공개 JS/문서.

방법: 실제 라이브 HTML을 Playwright로 열어 6개 상태(sta 0~5, lik=m)로 무료 풀이를 돌려 41쪽 책 DOM을 렌더 → `.pg.ph` 페이지 수·제목·캡션·이미지 경로를 실측(`states/love_m_v2.json` · `states/love_f_v2.json`). 9,900원 트림은 `run_trim9900.py`로 같은 엔진 트림을 실행(`states/love_trim9900.json`). 스크립트: `run_state.py`, `run_state2.py`, `run_trim9900.py`.

---

## 1. 연애 상태별 유료 책에 얼굴 그림이 실제로 들어가는지

### 결론: **4상태(솔로/썸 · 연애 중 · 이별 · 기혼) 모두 41쪽 책에 얼굴 그림 페이지(6쪽 `.pg.ph`)가 들어간다. 9,900원(33쪽) 트림 후에도 남는다. 단 990원에는 없다.**

### 상태 매핑 (`topic_maker_v2.html`의 `d25sit()`)

| `#sta` 선택 | 매핑 상태 | 6쪽 제목 | 6쪽 부제 (캡션) | 그림 파일 |
|---|---|---|---|---|
| sta 0 `지금은 혼자예요` | single | `내 인연의 분위기` | `인연 자리 巳(불(火))에서 그린 얼굴이에요` | `pdf_assets/man_snake.jpg` (lik=m) |
| sta 1 `썸이 있어요` | single | `내 인연의 분위기` | `인연 자리 巳(불(火))에서 그린 얼굴이에요` | `pdf_assets/man_snake.jpg` |
| sta 2 `연애 중이에요` | dating | `내게 편한 사람의 분위기` | `배우자 자리 巳(불(火))에서 그린 얼굴이에요` | `pdf_assets/man_snake.jpg` |
| sta 3 `결혼을 앞두고 있어요` | dating | `내게 편한 사람의 분위기` | `배우자 자리 巳(불(火))에서 그린 얼굴이에요` | `pdf_assets/man_snake.jpg` |
| sta 4 `헤어진 사람이 생각나요` | breakup | `내게 편한 사람의 분위기` | `배우자 자리 巳(불(火))에서 그린 얼굴이에요` | `pdf_assets/man_snake.jpg` |
| sta 5 `기혼이에요` (질문에 부부·남편·아내·시댁·처가·시아버지·장모·결혼생활 있으면 married) | married | `우리 둘의 분위기` | `배우자 자리 巳(불(火))에서 그린 얼굴이에요` | `pdf_assets/man_snake.jpg` |

- 라벨은 전 상태 공통: `그림으로 보는 인연의 얼굴 · 사주 상상화`
- 그림은 상태가 아니라 **사주 일지(巳)** 기준 이미지다: `lik=m → man_snake.jpg` · `lik=f → woman_snake.jpg` (810×1440 일러스트, 남성/여성 얼굴 1인). `#lik` 선택지는 m/f 두 개.
- **주의(과장 금지)**: married 도 제목만 `우리 둘의 분위기` 이고, 부제는 `배우자 자리 …에서 그린 얼굴이에요` 다. 두 사람 합성 그림이 아니라 배우자 자리 기준 얼굴 1장이다.
- 4쪽 제목은 모든 상태 `사랑할 때의 나`(자유 화면도 `사랑할 때 나는`) → v2 광고 4번 말풍선 「사랑할 때 네가 어떤 사람인지」와 정합.
- 8쪽 사진(장소 안내): single/crush `인연이 있는 곳`, dating/before_marriage/married `둘이 가 보면 좋은 곳`, breakup `마음을 쉬게 할 곳` + `place_shop.jpg`/`place_rest.jpg`.

### 가격 구간별 얼굴 페이지 유무

| 구간 | 쪽수 | `.pg.ph` 페이지 | 비고 |
|---|---|---|---|
| 41쪽 (9,900원·19,800원 상위 구조) | 41 | **3장** — 6쪽 얼굴 · 8쪽 장소 · 35쪽 `그때 조심할 장면` | 상태 무관하게 6쪽 얼굴 존재 |
| 9,900원 트림 후 | 33 | **2장 유지** — 6쪽 얼굴 · 8쪽 장소 (35쪽 `그때 조심할 장면`만 제거) | `DROP_9900.love` = `흔들리기 쉬운 때`·`그때 조심할 장면` 제거. `KEEP_K_9900.love = ['한판','나','자리','별','인연','되풀이','올해','days']` → `자리` 유지라 얼굴 페이지 남음 |
| 990원 | — | **없음** | `BAN990` 에 `내 인연의 분위기`·`우리 둘의 분위기`·`내게 편한 사람의 분위기` 포함 |

### 사업/카피 시사점 (제안)
- 「연애 중·기혼·이별에도 나온다」는 문구는 사실이다. 다만 이별은 「내게 편한 사람(배우자 자리) 분위기」로, 기혼은 「우리 둘의 분위기」 이름만 다르고 같은 배우자 자리 얼굴 그림이다 — 「두 사람 얼굴」처럼 쓰면 과장이 된다.
- 990원 맛보기에는 얼굴 그림이 없으므로 「990원에 얼굴 그림이 들어 있다」는 문구는 쓸 수 없다. 9,900원 안내에만 표기 가능.

### 재현 파일
- `run_state.py` · `run_state2.py`(dating 질문3을 비날짜 질문으로 교체한 판) · `run_trim9900.py`
- `states/love_m_v2.json`, `states/love_f_v2.json`, `states/love_trim9900.json`, `states/love_m.json`

---

## 2. 래피드(Latpeed) 결제 링크에 8자리 `draft_code`를 자동 실어 보낼 수 있는지

### 결론: **① 쿼리 파라미터 → 결제 생성 `customParams` 로 싣는 것은 Latpeed 프론트 코드에서 확인됨. ② 하지만 그 값이 판매자 웹훅/관리 화면으로 돌아온다는 것은 문서·코드로 확인하지 못했다 → 실제 테스트 결제 또는 Latpeed 문의가 필요. ③ 설문 답변(풀이 번호 칸) 자동 프리필·메모 경로는 없다.**

### 확인된 것 (근거)
- 공식 `https://www.latpeed.com/llms.txt` — "쿼리·preview URL은 canonical로 보지 않는다" 수준 안내만 있고 customParams 언급 없음.
- 상품 페이지 JS `latpeed_src/pay.js` · `product_shortId.js` · Latpeed `_app-f563957caf6e7f50.js` 모듈 68353:
  ```js
  tn = ["shortId","spaceId","theme","option_id","coupon_code"];
  getCustomParams(query) // 위 5개를 뺀 모든 문자열 쿼리 파라미터를 묶음
  // pay.js: createPaymentInput.customParams = customParams
  ```
  → 예: `https://www.latpeed.com/products/3yJN5?draft=ABCD2345` 로 열면 `customParams = {draft: "ABCD2345"}` 가 결제 생성에 실려 간다.
- **그러나**
  - Latpeed 상품/결제 화면 JS가 쿼리에서 실제로 읽는 값: `coupon_code`, `option_id`, `theme`, `from`, `first_create`, `open_review`, `product_reward`, `waitlist` 뿐 → 설문 문항 자동 채움 없음.
  - 판매자 GraphQL `GetPayment`/결제 목록 셀렉션에 `customParams` 없음 (`app.js` 내 `customParams` 문자열 0건).
  - 공식 웹훅 가이드(`https://mavrks.notion.site/webhook-guide` · `notion_webhook.txt`)는 이벤트 표·연결 방법만 있고 페이로드 필드 미기재. 제3자 가이드의 페이로드 예시 폼은 `payment.{name,email,phoneNumber,forms,agreements,amount,status,date,method}` — customParams 없음.
  - `checkout-server/checkout/latpeed.py` 는 웹훅에서 `payment.forms` 만 읽는다. `find_draft_code` 는 질문명에 `풀이 번호/풀이 코드/draft code` 가 있거나 8자리 코드가 DB draft 에 존재할 때 인정. 메모 필드 처리 없음.

### 현재 라이브 흐름 (참고)
- `#buy` 클릭 → `POST https://api.paljagyeol.com/api/drafts` → 8자리 코드 클립보드 자동 복사 + 표시 → `payGo(url)` 로 `https://www.latpeed.com/products/{nmmWR|gm68X|3yJN5|edFxr}` 새 창 (쿼리 없음).
- 래피드 결제 페이지 `/products/{shortId}/pay` 설문 1번 문항이 `풀이 번호 (방금 자동 복사됐어요! 아래 빈칸을 꾹 눌러 붙여넣기 하세요)`.

### 가능한 다음 수 (권장 순)
1. **실제 테스트 결제 1건**: `.../products/{shortId}?draft=TEST2345` 로 들어가 결제 → 판매자 대시보드/웹훅 수신(웹훅 로그)에서 `customParams` 또는 `custom_id` 가 보이는지 확인. 보이면 → `payGo` URL 에 `?draft=` 붙이는 1줄 수정으로 「풀이 번호 붙여넣기」 단계를 없앨 수 있다(설문 자동 채움은 여전히 안 되므로 문항을 「선택」으로 바꾸고 서버에서 `customParams.draft` 우선 매칭).
2. 안 보이면 → Latpeed 문의: "결제 생성 시 customParams가 웹훅 페이로드/API로 돌아오나? 설문 문항을 쿼리로 프리필할 수 있나?"

### 대안 (직접 연동 최소 비용 · 심사 기간) — 2026-12-27 공개 자료 기준
| 수단 | 비용 | 기간 | 비고 |
|---|---|---|---|
| 토스페이먼츠 | 가입비 22만원(1회) + 연관리비 11만원/년(VAT 별도) · 카드 일반 3.4% | 입점 심사 1~3영업일 + 카드사 심사 최대 10~14영업일 → 오픈까지 통상 3~4주. 개인사업자 자체개발 '퀵오픈'은 즉시 결제 가능하나 90일 뒤 정산 | 사이트 심사 필요 |
| 카카오페이 (독립형) | 가입비 22만원 → 2026-12-01 기준 무료 이벤트 · 연회비 면제 · 수수료 영세 0.9%~최대 3.2%(VAT 별도) | 신청~결제 시작 평균 2~4주 | 단독 PG 불가(다른 PG/포트원 경유) · 사업자등록증·사이트 상품 3개 이상·사업자정보·약관 필요 |
| PortOne V2 | **코드 이미 있음** — `checkout-server/checkout/portone.py` · `config.py` 에 카드/카카오페이/토스페이 채널 env(`PORTONE_CHANNEL_KEY_CARD/KAKAOPAY/TOSSPAY`, `PORTONE_STORE_ID`, `PORTONE_MODE=mock|test|live`) | live 전환엔 PG 계약·채널키 필요(mock/test 는 지금 가능) | 가장 적은 개발로 환불·웹훅·draft 매칭 통제 |
| 해외 | PayPal 스텁 별도 (`i18n-v3` `paypal_stub/`) | — | 이번 조사 범위 아님 |

**요지**: 해외는 PayPal, 국내는 래피드 유지가 현실적. 래피드에 `?draft=` 를 붙여 시험 결제 1건으로 회수 여부만 확인하면 3묶음(990/9,900/19,800 + 신년 2,990) 전환 측정을 바로 시작할 수 있다. 직접 PG 연동은 심사 3~4주·비용이 들어가므로 래피드로 안 되면 PortOne V2 경로(이미 코드 있음)를 우선 검토.
