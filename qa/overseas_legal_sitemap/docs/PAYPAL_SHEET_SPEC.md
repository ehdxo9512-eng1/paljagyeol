# `id="paypal-sheet"` 규약 — JA/EN 해외 첫 화면 PayPal UI 마운트 자리

> 2026-12-27 · 피클 · 대상: `newyear_lang_v4.zip` 빌드 도구로 만든 `index.ja.html` · `index.en.html`
> 근거: 클로드 Discord `1586662906198630447` (2026-12-27 17:31:55 KST) 「페이팔 창은 `id="paypal-sheet"`로 만들면 그것만 보여요.」
> 라이브 무변경 — 이 문서는 규약 메모만 담는다(코드·서버·라이브 수정 0).

## 1. 기준 확인 — `newyear_lang_v4.zip` 은 `index_v4_answer_first` 에서 만든다

| 항목 | 값 | 확인 |
|---|---|---|
| 입력 첨부 | `newyear_lang_v4.zip` · md5 `13d613c38975db66ad58547f4c04232e` · 111,992B | Discord `1586662906198630447` 첨부 `1586662905427005616` |
| 기준 원본 | **`index_v4_answer_first.html` · md5 `504b80be1e83bfd0d189ce311ee71b6e`** | 클로드 문구 「이 도구는 `index_v4_answer_first` `504b80be`에서 만들어요」와 0바이트 일치 |
| 빌드 명령 | `python3 build_ny_lang.py index_v4_answer_first.html ja|en out.html` | zip 안 `ny/build_ny_lang.py` |
| 이번 사본 빌드 결과 | `index.ja.html` md5 `ad4838b823d1f321b748717be1c56333` (1,119,287B) · `index.en.html` md5 `42b40fda451eb8b2938fda6379d42621` (1,102,469B) | `out/site/` · 2026-12-27 기준. **v4 가 라이브로 간 뒤 다시 빌드**해야 함(클로드 1번) |
| 헤드(나라별) | `<html lang>`, `<title>`, `description`, `canonical`, `hreflang` ko·ja·en·x-default, `og:`/`twitter:` | `ny/ny_v3.py` `page()` · 빌드 결과에 반영 확인 |
| 푸터 링크 | `refund.{lang}.html` · `terms.{lang}.html` · `privacy.{lang}.html` + `mailto:ehdxo9518@gmail.com` | 빌드 결과에 반영 · 6장 사본 파일명과 일치 |

- 기준 원본 md5 는 `base/index_v4_answer_first.html` · `qa/legal_pages_manifest.json` 에 기록.
- 빌드 도구는 `index.html` 의 신년 구간(`#ov` · 신년 JS)만 번역한다. 다른 주제·로그인·후기 화면은 DOM 에 남지만 아래 CSS 로 전부 숨긴다.

## 2. `#nyonly` CSS — `#ov` · `#gate` · **`#paypal-sheet`** 만 보인다

`ny/ny_v3.py` `page()` 가 `</head>` 앞에 넣는 스타일(빌드 결과 그대로):

```html
<style id="nyonly">body>:not(#ov):not(#gate):not(#paypal-sheet){display:none!important}
#ovBk{display:none!important}#ov .ov-hd{justify-content:center}…</style>
```

- 선택자 **`body > :not(#ov):not(#gate):not(#paypal-sheet)`** 는 **`<body>` 의 직계 자식만** 검사한다.
- 즉 지금 `index.ja.html` / `index.en.html` 에서 보이는 body 직계 자식은 **`#ov` 와 `#gate` 뿐**이다.
  - `#app`, `#dock`, `#result`, `#paydck`, `#pjDraft`, `#pjstat`, `#pjcons`, `#pjTabbar`, `#pjPopularView`, `#pjLibView`, `#pjMyView`, `#loginSheet`, `#privacySheet`, `#pjUnlinkModal`, `#pjToast`, `#rvSheet` … 는 `display:none!important`.
- 그래서 **PayPal UI 는 `id="paypal-sheet"` 로 만들면 자동으로 허용**된다 — 단, **`<body>` 직계 자식**이어야 한다.
  - `#ov` 안에 넣어도 보이기는 하나 `#ov` 의 `overflow:hidden` · 높이(100dvh) · `.ny-wrap` 스타일 영향을 받으므로 권장하지 않는다.
  - `#app` · `#pjDraft` · `#loginSheet` 같은 이미 숨겨진 부모 안에 넣으면 **부모째 `display:none`** 이라 `id` 가 맞아도 안 보인다.
- id 는 정확히 소문자 **`paypal-sheet`** (하이픈). 클래스명·다른 id 로 바꾸면 이 CSS 화이트리스트에서 빠져 다시 숨는다.

## 3. 현재 동작(실측 2026-12-27 · `qa/v4_paypal_probe.json`)

- v4 원본 · 빌드 결과 모두 `id="paypal-sheet"` **엘리먼트는 아직 없다**(문자열 `paypal-sheet` 는 `#nyonly` CSS 1곳뿐).
- JA/EN 첫 화면에서 신년 무료 결과를 낸 뒤 `#nyBuy`(결제 버튼)를 누르면:
  1. 기존 `fix84` 캡처 단계 클릭 핸들러(`document.addEventListener("click", …, true)`)가 `#buy,#nyBuy` 를 가로채 `openSheet()` 실행 → **`POST https://api.paljagyeol.com/api/drafts`** 로 8자리 풀이 번호 생성 · **`window.__pjDraftCode`** 에 저장(실측 `12345678` 목 응답).
  2. 한국어 「풀이 번호」 시트 `#pjDraft` 는 `hidden=false` 가 되지만 `#nyonly` CSS 때문에 **computed `display:none`** → 화면에 안 보인다(클로드 「한국어 풀이 번호 창은 안 보이게 해 뒀어요」 그대로).
  3. 화면에 보이는 body 직계 자식은 `#ov` 뿐 · `document.documentElement.scrollWidth = 390` (넘침 0) · 페이지 오류 0.
- 따라서 PayPal 시트는 **`#nyBuy` 클릭 시** 열고, 풀이 번호가 필요하면 **`window.__pjDraftCode`**(또는 `POST /api/drafts` 응답의 코드)를 그대로 쓸 수 있다. 기존 캡처 핸들러가 먼저 돌아 `window.__pjDraftCode` 를 채우므로, PayPal 쪽 핸들러가 같은 클릭에 붙으면 캡처/버블 순서를 확인해 **코드가 준비된 뒤**(또는 준비 중 표시) 시트를 열면 된다.

## 4. 마운트 규약 (향후 PayPal UI 구현 시)

```html
<!-- index.ja.html / index.en.html 의 </body> 앞 · <body> 직계 자식 -->
<div id="paypal-sheet" hidden role="dialog" aria-modal="true" aria-labelledby="ppTitle">
  <!-- PayPal JS SDK 버튼 · 금액(¥680 / $4.99) · 환불·약관 링크 · 닫기 버튼 -->
</div>
```

- **위치**: `<body>` 직계 자식. `#ov` · `#app` · `#pjDraft` 안에 넣지 않는다.
- **표시/숨김**: `hidden` 속성(또는 `.open` 클래스)으로 제어. `display` 를 직접 쓰면 `#nyonly` 의 `!important` 와 충돌하지 않게 **`#paypal-sheet` 자체 규칙은 `#nyonly` 뒤에** 두거나 클래스로 켠다.
- **z-index**: `#ov` 200 · `#gate` 999 → 시트는 **1000 이상**(권장 1200)으로 `#gate` 위까지 덮게.
- **여는 트리거**: `#nyBuy` 클릭. 닫기는 배경 탭 · 닫기 버튼 · `Escape`. 결제 성공 시 `done.html?provider=paypal&token=…` 로 이동(기존 스펙대로).
- **언어·통화**: JA = JPY `¥680`, EN = USD `$4.99` (상품 ID `newyear_990` — `i18n-v3-2026-12-27/paypal_stub/PAYPAL_BUTTON_INTEGRATION_SPEC.md` · 서버 가격표 `PAYPAL_PRICES` 가 기준 · 클라이언트 금액 전송 금지).
- **APM 금지 규칙 유지**: Apple Pay · Google Pay · Pay Later · Venmo 등 비활성(대체결제수단 약관이 「Psychic or fortune-teller services」를 금지). 허용 = PayPal 잔액 + 비회원 카드.
- **서버 연동**: `POST /api/paypal/orders` → PayPal SDK 버튼 → `POST /api/paypal/capture` → 웹훅. `custom_id` 에 **`window.__pjDraftCode`**(8자리 풀이 번호)를 싣는다.
- **법적 링크**: 시트 안에 `refund.{lang}.html` · `terms.{lang}.html` · `privacy.{lang}.html` 링크(같은 언어 6장 사본)와 사업자 정보를 둔다.
- **DO NOT**: id 변경 · `#ov`/`#app` 안에 중첩 · `#nyonly` 스타일 삭제 · 다른 이름의 시트 추가(화이트리스트에 없어 숨는다).

## 5. 체크리스트 (PayPal UI 붙일 때)

- [ ] `document.querySelectorAll('body > #paypal-sheet').length === 1` (직계 자식)
- [ ] `index.ja.html` / `index.en.html` 에서 `#gate` 해제 후 `#ov` 만 보이고, `#nyBuy` 클릭 → `#paypal-sheet` 표시 · `#pjDraft` 는 계속 `display:none`
- [ ] 시트 열림 상태에서 390px 가로 넘침 0 · 한글 0(본문)
- [ ] `id="paypal-sheet"` 가 `#nyonly` CSS 화이트리스트 3개(`#ov` · `#gate` · `#paypal-sheet`)와 정확히 일치
- [ ] JA = ¥680 · EN = $4.99 · APM 버튼 0 · `window.__pjDraftCode` 가 `custom_id` 로 전송되는지
- [ ] v4 가 라이브로 간 뒤 `build_ny_lang.py` 로 `index.ja.html` · `index.en.html` **재빌드**(이 사본은 v4 answer_first 504b80be 기준)
