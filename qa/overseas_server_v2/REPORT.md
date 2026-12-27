# 🌏 해외(JA/EN) 서버 v2 — C6/C7 메일·재열람·만료·404·환불 템플릿 언어 분기 + 가상 주문 렌더

> 2026-12-27 13:3x~14:0x KST · 피클 · **라이브 무변경(사본·단위 테스트·시뮬 전용)**
> 작업 폴더 `work/paljagyeol/overseas-server-v2-2026-12-27/` · qa 브랜치 `qa/overseas_server_v2/`
> 기준: `overseas-server-v1-2026-12-27/out/checkout/` (app `46c10203` · delivery `e2bef0ba` · mail_i18n `a9695361`) · `i18n/mail_refund_ja_en.json` 입력 그대로 `814d1ab5` (59키 × ja/en)
> Discord 지시: 클로드 `1586602479179796582` · 뮤즈 `1586602346635333637` (`discord/inputs_meta.json`)
> Discord 게시 `1586607644376826020` (캡처 10장 첨부) · qa 푸시 `cea3d0d`(산출물) → 이 기록 커밋(게시 기록)

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **신년 메일 ja/en** (`delivery.build_message`) | ✅ 제목 `email.subject.newyear_990` · HTML 본문 · 텍스트 본문 모두 `mail_refund_ja_en.json` 의 `email.*` 키 그대로 조합. 금액 `¥680`(JPY)·`$4.99`(USD 499센트) · 이름 없으면 `email.text.greet.noname` · **한글 0** |
| 1-a | **신년 결과 화면** (`newyear_screen.html`) | ✅ ja/en: `ny_screen.title`·`ny_screen.h`·`ny_screen.name_suffix`(テスト様/Test)·`ny_screen.footer2` 만. **`ny_screen.footer1` 은 빈 문자열 → `<br>`·빈 줄 자리 자체를 렌더하지 않음**(`.scr-f` 안 `<br>` 0 · 줄바꿈 0 · 높이 20px) |
| 1-b | **만료** (`report_expired.html`) | ✅ ja/en: `expired.title/h1/p1/p1b/contact/btn.order` · 410 · 문의 mailto 링크 · **한글 0** |
| 1-c | **미발견** (`report_404.html`) | ✅ ja/en: `report_404.title/1/2` · `?lang=ja|en`(모르는 주문은 `?lang=` 으로 언어 결정) · **한글 0** |
| 1-d | **환불 안내** (`refund.html`) | ✅ `templates/refund.html` 신규 + 라우트 `GET /refund?lang=ko|ja|en` + 정적 사본 `out/site/refund.ja.html` · `refund.en.html`(페이지 저장소 배치용). **s9 = 이메일 주소만**(한국 전화번호 0 — 형준님 확인 대기) · **s10 = 이름표만 ja/en**(값은 한국어 페이지 기존 값 그대로 · 상호만 임시 `八字結`/`Paljagyeol`) · **s10 밖 한글 0** |
| 1-e | **API 만료·환불 문구** (app.py) | ✅ `expired.api.REPORT_EXPIRED`·`REPORT_EXPIRED_alt`·`ORDER_REFUNDED`·`ORDER_REFUNDED_2` · `expired.html.refunded.screen` 을 주문 lang 에 따라 사용(ko 는 기존 한국어 그대로) |
| 2 | **가상 주문 1건 JA/EN 렌더** | ✅ ja: `VRTJA…0001` (테스트 · 1990-06-15 23:30 Osaka · ¥680) · en: `VRTEN…0001` (Test · 1990-02-04 00:30 Washington, D.C. · $4.99) — 메일 HTML/텍스트 · 신년 결과 화면 · 지난 링크(만료) · 404 · 환불 전부 렌더 + **390×844 PNG 캡처 10장**(+화면 top/foot/`.scr-f` 6장) |
| 2-a | **자동 검사** | ✅ **76 PASS / 0 FAIL** (`qa/unit_tests.json`). JA/EN 렌더 HTML·텍스트 한글 **0자**(메일·화면·만료·404) · 환불은 **s10 블록(`data-i18n-excuse="s10-ko-values"`) 안에만** 한글 43자(임시 사업자 값) |
| 2-b | **KO 회귀 0바이트** | ✅ 같은 ko 가상 주문을 **v1 사본과 v2 사본에서 각각 렌더해 16산출물 전부 바이트 동일**(화면 62,203B · 재열람 20,837B · 만료 1,715B · 환불 화면 94B · 404 993B · API 5종 · 메일 3종 등) · `/refund`(ko) = 라이브 `refund.html` **4,048B 0바이트 차이** |
| 2-c | **390px 넘침 0** | ✅ 10장 전부 `scrollWidth ≤ 390`. 캡처 중 **ja 결과 화면이 558px 로 넘치는 것 발견** → 추출 HTML 에 `.ny-wrap` 이 빠져 `word-break:keep-all` 이 ja 문장을 못 끊음 → ja/en 한정 `word-break:auto-phrase; overflow-wrap:anywhere` 보정(ko 무변경) |
| 3 | **푸시 & Discord 보고** | ⏳ 이 보고서와 함께 (아래 `---`) |

---

## 1. 바뀐 코드 (`out/checkout/` · `patch/checkout/`)

| 파일 | v1 → v2 md5 | 내용 |
|---|---|---|
| `delivery.py` | `e2bef0ba` → `09fa0cd1` | `_order_lang` · `_is_newyear` · `_money_value`/`_money_display` · `_build_newyear_intl` — `build_message` 가 **ja/en + newyear_990 + 화면 메일**이면 `email.*` 키로 제목·텍스트·HTML 조합. ko·기타 상품·PDF 는 기존 코드 그대로 |
| `app.py` | `46c10203` → `1cc91984` | `mail_i18n` import · `_order_lang`/`_request_lang` · Jinja 전역(`mi18n`, `mi18n_fmt`, `mi18n_ny_footer1`, `mi18n_contact_html`, `mi18n_brand`, `mi18n_business_rows`) · `report_page`/`report_screen`/`report_pdf`/`not_found` 에 lang 전달 · API 만료·환불 메시지(`expired.api.*`) · **`GET /refund`** 라우트 신규 |
| `mail_i18n.py` | `a9695361` → `7743bccb` | `brand()` (ja 八字結 / en Paljagyeol — 임시) · `refund_business_rows()` (s10 라벨 ja/en + 한국어 값 그대로) · `contact_html()` (문의 mailto 링크 HTML) · `REFUND_BUSINESS_LABELS/VALUES` |
| `templates/newyear_screen.html` | `6f8e8414` → `8a557439` | `LANG`·`INTL` 분기(제목·헤딩·footer) · footer1 빈 값이면 `<br>` 자리 없이 footer2만 · ja/en 한정 auto-phrase 줄바꿈 보정 |
| `templates/screen.html` | `54c794dd` → `e5898ff2` | 1행 include 앞에 `LANG=order.lang`·`INTL`·`NAME`(ja/en 은 `ny_screen.name_suffix`, ko 는 `~님`) 설정만 추가 |
| `templates/report_expired.html` | `a49e925f` → `44444e8a` | ja/en 전체 분기(ko 원문은 else 에 그대로) · 문의 mailto · 새로 주문 버튼 `?lang=` |
| `templates/report_404.html` | `9f0e6bae` → `5a297578` | ja/en 분기 · 문의 mailto · ko 원문 그대로 |
| `templates/refund.html` **(신규)** | — → `b59b5f92` | ko = 라이브 `refund.html` 원문 그대로(else) · ja/en = `refund.s1~s8` + s9(이메일만) + s10(이름표 6개) + terms/privacy 링크 라벨 |
| `out/site/refund.ja.html` · `refund.en.html` **(신규)** | — → `088d9ee5` / `dc827400` | `/refund?lang=ja|en` 렌더 결과 그대로(페이지 저장소 배치용). `out/site/refund.html` = 라이브 원본 `5f0f7d45` 무변경 |

**키 사용 원칙** — 키 문자열은 `mail_refund_ja_en.json` 그대로만(`email.*`·`expired.*`·`refund.*`·`ny_screen.*`·`report_404.*`). 없는 키(`ny_screen.footer1`)는 메우지 않는다. JSON 은 수정 0(`814d1ab5`).

## 2. 화면별 동작 (ja/en)

### 2-1. 신년 메일 (`delivery.build_message`) — 실측 예시
- **ja** 제목 `2027年 新年の運勢ができあがりました｜八字結` · 본문: `テスト様、八字結です。` / `■ 商品：2027年 新年の運勢` / `■ 金額：¥680` / `■ ご覧になる方法：画面で読む` / `・リンクは今日から30日間開いています。` / `・今すぐ読む：https://api.paljagyeol.com/report/VRTJA…/screen` / `お問い合わせ：ehdxo9518@gmail.com・八字結`
- **en** 제목 `Your 2027 New Year reading is ready | Paljagyeol` · 본문: `Hi Test, this is Paljagyeol.` / `Item: 2027 New Year reading` / `Amount: $4.99` / `How to read: on screen` / `Read it now: …` / `Questions? ehdxo9518@gmail.com | Paljagyeol`
- 금액: `email.text.amount` 템플릿에 통화 기호가 들어 있어 **ja=JPY 정수 그대로(¥680, ¥1,800)**, **en=USD 최소단위(센트) 정수 → 소수 2자리(499→$4.99)**. `currency` 가 비면 ja→JPY · en→USD 로 가정. (확정 해외 가격표 `newyear_990` JPY 680 / USD 499 — i18n_v3)
- HTML: ko 메일과 같은 카드 디자인에 `email.html.label.product/amount` · `email.html.btn.screen` · `email.html.note.days` · `email.text.footer.disclaimer/contact` 적용, `<html lang="ja|en">`.

### 2-2. 신년 결과 화면 (`/report/<token>/screen` → `screen.html` → `newyear_screen.html`)
- `<html lang="ja|en">` · `<title>` = `ny_screen.title` · `.scr-h b` = `ny_screen.h` · 이름 = `ny_screen.name_suffix`(`{name}様` / `{name}`).
- `.scr-f` = **`ny_screen.footer2` 한 줄만**(`30日間` / `30 days`). `ny_screen.footer1` 은 JSON 에 키가 없어 `""` → `{% if f1 %}` 이 거짓이라 **`<br>`·빈 줄·여백 0** (실측: `.scr-f` innerHTML = footer2 문자열 그대로, `<br>` 0, 높이 20px).
- **ja 390px 넘침 수정**: 결과 HTML 발췌본에 `.ny-wrap` 이 없어 `word-break:keep-all` 이 일본어 문장을 한 줄로 밀어 `scrollWidth 558` 이었다 → ja/en 한정 `<style>.scr,.scr *{word-break:auto-phrase !important;overflow-wrap:anywhere}</style>` 추가 → `390` (ko 출력은 0바이트 동일).
- ko: 기존 문구(`사주를 바탕으로 한 참고용 풀이예요…` + `~님`) 0바이트 동일.

### 2-3. 지난 링크(만료) · 404
- 만료 `/report/<token>`·`/report/<token>/screen` → 410 · `report_expired.html` lang = 주문 `lang`. 문의는 `expired.contact` + mailto(이메일만).
- 404 `/report/<없는토큰>?lang=ja|en` → 404 · `report_404.html`. 주문을 모르니 `?lang=` 로 언어 결정(없으면 ko). 전역 404 핸들러도 같음.
- ko 만료·404 페이지는 v1 과 **바이트 동일**(1,715B / 993B).

### 2-4. 환불 안내 (`/refund?lang=ko|ja|en` · `out/site/refund.ja.html`·`refund.en.html`)
- ko: 라이브 `refund.html` 4,048B 와 **0바이트 차이** (그대로 else 분기).
- ja/en: `refund.title/h1/back` · `refund.s1~s8.h2/p1` (`s3.p1` 의 `{contact}` = `ehdxo9518@gmail.com`) · `refund.link.terms/privacy`.
- **s9** (`お問い合わせ` / `Contact`): 본문은 **이메일 주소만** `mailto:ehdxo9518@gmail.com`. **한국 전화번호(0508-4804-5681)·`전화`·`電話`·`phone` 0** — 형준님 확인 대기 주석 있음.
- **s10** (`事業者情報` / `Business information`): 이름표는 지시 그대로 —
  - ja: `事業者名 / 代表者 / 事業者登録番号 / 所在地 / 通信販売業届出番号 / ホスティング`
  - en: `Business name / Representative / Business registration no. / Address / Mail-order business report no. / Hosting`
  - 값: 상호 = 임시 `八字結` / `Paljagyeol`(형준님 확정 대기 주석), 대표자 `인형준`, 사업자등록번호 `244-05-03811`, 주소(한국어 그대로), 통신판매업 신고번호 `제2026-용인기흥-02112호`, 호스팅 `iwinv(스마일서브)` — **s10 블록에만 한글 43자**(`<ul class="biz" data-i18n-excuse="s10-ko-values">`), 그 밖 한글 0.
- 링크: 뒤로가기 → `index.ja.html`/`index.en.html`(v1 `site_index_path_for` 파일명과 동일 가정) · `terms.html`/`privacy.html`(해외 번역 없음 — 한국어 페이지로 연결, 키 라벨만 현지어).
- 정적 사이트(pages-repo) 배치용: `out/site/refund.ja.html`·`refund.en.html` 를 루트에 두면 `/refund.ja.html`·`/refund.en.html` 로 열린다. `refund.html`(ko)은 건드리지 않음.

### 2-5. API 만료·환불 문구 (주문 `lang` 을 아는 응답)
| 자리 | ja/en 키 | ko(기존 그대로) |
|---|---|---|
| `GET /api/orders/<token>`·`/screen`·retry·regenerate·lookup·continue 만료 | `expired.api.REPORT_EXPIRED` (번호조회 만료는 `_alt`) | `보관 기간이 지나 삭제된 주문입니다.` / `보관 기간이 지난 주문입니다.` |
| 화면 API 환불 | `expired.api.ORDER_REFUNDED` | `환불된 주문입니다. 화면 열람이 닫혔어요.` |
| continue·`_lookup_order_result` 환불 | `expired.api.ORDER_REFUNDED_2` | `환불된 주문입니다.` / `환불된 주문이에요.` |
| `/report/<token>/screen`·`/pdf` 환불 | `expired.html.refunded.screen` (HTML 그대로) | 기존 HTML |
| `/report/<token>/pdf` 만료 | `expired.h1` + `expired.p1` + `expired.contact` | 기존 HTML |
| `/report/<토큰없음>/pdf`·API 주문 없음 | `report_404.1`/`report_404.2` | 기존 문구 |

## 3. 가상 주문 (개인정보 0 — 전부 지어낸 값)

| | JA | EN | KO(회귀 대조) |
|---|---|---|---|
| 주문 토큰 | `VRTJA202612270000000000000001` | `VRTEN202612270000000000000001` | `VRTKO202612270000000000000001` |
| 만료 주문 토큰 | `VRTJA20261227EXPIRED00000001` | `VRTEN20261227EXPIRED00000001` | `VRTKO20261227EXPIRED00000001` |
| 이름 | `テスト` | `Test` | `홍길동` |
| 생년월일·도시 | 1990-06-15 23:30 · Osaka | 1990-02-04 00:30 · Washington, D.C. | 1990-06-15 23:30 · 서울 |
| 금액·통화 | `680` JPY | `499` USD(→$4.99) | `2,990` KRW |
| 메일 | `test@example.invalid` | `test@example.invalid` | `test@example.invalid` |
| 결과 화면 발췌 | `_screen_newyear()` 실제 실행(index `v31_ja.html` · 한글 0 · check two2/why6/rows12/flow24) | `v31_en.html` 동일 | 라이브 index `a03f802e` |

**산출물 (qa/)** — `renders/ja|en_{email.html,email.txt,email_subject.txt,newyear_screen.html,expired.html,404.html,refund.html}` · `captures/{ja,en}_{email,newyear_screen,expired,404,refund}_390.png` + `{ja,en}_newyear_screen_{top390,foot390,scr_f}.png` · `render_checks.json` · `captures_manifest.json` · `ko_regression`(render_checks.ko · renders/v1_ko_outputs.json) · `unit_tests.json` · `patch_manifest_v2.json` · `site_refund_manifest.json`

## 4. 자동 검사 — `scripts/test_overseas_server_v2.py` → **76 PASS / 0 FAIL**
| 묶음 | 수 | 내용 |
|---|---|---|
| A | 4 | JSON 59키 ja/en 일치·한글 0 · 코드·템플릿이 쓰는 키 전부 존재(오타 0) · footer1 부재 → `""` · 브랜드 임시 표기 |
| B | 13 | `delivery.build_message` ja/en 제목·텍스트·HTML(키 그대로·한글 0·금액·링크·문의·noname 인사·첨부 0) · ko 신년 메일 기존 그대로 · 금액 표기 |
| C | 8 | 신년 결과 화면 ja/en(`lang`, title, h, 이름접미, footer2만·`<br>` 0·빈줄 0) · 한글 0 · ko 그대로 · auto-phrase CSS |
| D | 9 | 만료 410 ja/en(키·문의·한글 0) · ko 그대로 · 404 `?lang=` ja/en/ko/미지원(fr→ko) · 전역 404 |
| E | 16 | `/refund` ko = 라이브 0바이트 차이 · 정적 ko 원본 그대로 · ja/en: title/h1/back/s1~s8 키 그대로 · **s9 이메일만(전화 0)** · **s10 이름표 6개**·값·예외표기 · s10 밖 한글 0 · terms/privacy |
| F | 18 | API 만료·환불 ja/en = `expired.api.*` · 환불 HTML = `expired.html.refunded.screen` · `_lookup_order_result` 메시지 · ko 메시지 그대로 |
| G | 8 | 가상 주문 렌더 산출물: 메일·화면·만료·404 한글 0 · footer1 빈 줄 없음 · 환불 s10 밖 0 · **ko 회귀 16산출물 0바이트 동일** |

- **KO 회귀 0바이트**(v1 vs v2, 같은 ko 가상 주문): `screen` 62,203 · `report` 20,837 · `expired` 1,715 · `expired_screen` 1,715 · `refunded_screen` 94 · `refunded_report` 20,789 · `404` 993 · `404_handler` 993 · `api_order` 1,505 · `api_expired` 174 · `api_screen_expired` 99 · `api_screen_refunded` 106 · `api_lookup_expired` 143 · `delivery_subject` 49 · `delivery_text` 707 · `delivery_html` 1,787 — **16/16 same** · `/refund` ko = 라이브 `refund.html` 4,048B same.
- **390px 캡처**(`scripts/capture_390.py` · 390×844 · full_page): 10장 전부 `page_w = 390` · 넘침 0 · 실패 요청 0. 결과 화면은 길어서(ja 24,334px · en 24,746px) 전체 PNG(`*_390.png`)와 함께 `_top390.png`(첫 화면)·`_foot390.png`(마지막 화면)·`_scr_f.png`(footer 문단) 별도 — footer1 빈 줄 없음 확인용.
- 캡처 HTML 의 이미지 2장(`guide_cover.jpg`·`lantern_end.jpg`)은 `https://paljagyeol.com/img/…` 공개 URL 로 정상 로드됨(추가 외부 호출 없음).

## 5. 산출물 (`work/paljagyeol/overseas-server-v2-2026-12-27/` · qa `qa/overseas_server_v2/`)
| 경로 | 내용 |
|---|---|
| `REPORT.md` | 이 문서 |
| `out/checkout/` | 패치한 서버 사본 전체(v1 + v2). `patch/checkout/` = 바뀐 8파일(신규 `templates/refund.html` 포함) · `patch/site/refund.ja/en.html` · `patch/DIFF_vs_v1.patch`(631줄) |
| `out/site/` | `refund.html`(ko 라이브 원본) · `refund.ja.html` · `refund.en.html` |
| `base/v1/checkout/` · `base/refund.live.html` | 비교 기준(v1 사본 · 라이브 refund.html `5f0f7d45`) |
| `build/` | `v31_ja.html`·`v31_en.html`·`index.live_a03f802e.html` (v1 에서 그대로, 해시 동일) |
| `scripts/` | `test_overseas_server_v2.py` · `render_virtual_order.py` · `ko_regression_v1.py` · `capture_390.py` · `build_site_refund.py` · `post_discord_report.py` |
| `qa/` | 위 §4 산출물 전부 (`unit_tests.json` · `render_checks.json` · `captures_manifest.json` · `renders/` · `captures/` · `patch_manifest_v2.json` · `site_refund_manifest.json`) |
| `discord/` | `inputs_meta.json`(지시 2건) · `post_result.json` |

## 6. 남은 확인·범위 밖(다음 조각)
- **형준님 확인 대기(클로드가 모아서 질문 예정)**: ① 상호·대표자 영/일 표기(지금은 상호만 임시 `八字結`/`Paljagyeol`, 대표자·주소·등록번호·통신판매업·호스팅은 한국어 값 그대로) ② 환불 s9 전화번호 넣을지(지금 이메일만) ③ 환불 규정 문구의 현지 법(클로드 원문 그대로 — 법률 검증 아님).
- **해외 키가 없어 한국어로 남는 화면·문구(이번 브리프 범위 밖)**: `report.html`(주문 재열람 페이지 · `/report/<token>`), `report_hold.html`(보류 안내), `screen.html` 의 비신년(구버전·PDF 상품) 화면, API 의 만료·환불 외 메시지(준비 중·실패·보류 등), `checkout_disabled.html`, PDF 상품 메일. → ja/en 주문이 `/report/<token>` (재열람 페이지) 를 직접 열면 아직 한국어다. 메일은 ja/en 모두 `/report/<token>/screen` 로 바로 연결한다.
- **결제·금액**: PayPal 입구(해외 통화 주문 생성)는 이 패치 밖. 현재 래피드 주문은 `currency='KRW'` 고정이라 실제 ja/en 주문이 KRW 로 들어오면 메일 금액은 `¥2,990` 처럼 보인다 → PayPal 이 `currency=JPY|USD` 와 `amount`(JPY 정수 · USD 센트)를 넣어야 맞다. `_money_value` 가 그 규칙.
- **정적 페이지 파일명 가정**: `index.ja.html`·`index.en.html`(v1 `config.site_index_path_for` 와 동일 이름) · `terms.html`/`privacy.html` 은 번역본이 없어 한국어 페이지로 연결. 환불 페이지 링크(`refund.ja.html` 등)를 인덱스·이용약관에서 걸어 주는 것은 pages-repo 작업.
- **`/refund` 라우트**는 이 사본의 체크아웃 서버에 새로 생긴 경로다(라이브 서버엔 없음 — 라이브 환불은 pages-repo 정적 파일). 배포 시 정적 사본(`out/site/refund.ja.html`·`refund.en.html`)을 pages-repo 루트에 두는 것으로 충분하다.
- 그 밖 부수 관찰: 없음.
