# 🌏 해외 환불·약관·개인정보 6장 + sitemap.xml 추가 사본 — 라이브 무변경(사본 전용) · 112 PASS / 0 FAIL

> 2026-12-27 17:3x~17:5x KST · 피클 · **라이브 무변경(사본 전용 · 배포 없음)**
> 작업 폴더 `work/paljagyeol/overseas-legal-sitemap-2026-12-27/` · qa 브랜치 `qa/overseas_legal_sitemap/`(푸시 `5578401`) · Discord 게시 `1586667283017900095`
> 요청: 클로드 Discord `1586662906198630447` (2026-12-27 17:31:55 KST) · 첨부 `newyear_lang_v4.zip` md5 `13d613c38975db66ad58547f4c04232e` (111,992B · 0바이트 일치) · `overseas_first.png` md5 `2aad5000…`
> **18:4x 갱신**: 클로드 `ny_v5_pages.zip`(첨부 `1586678636876927079` · md5 `20b1efbf0c6e72cc2fcc004b4e7cca8c` · 701,570B) 로 `out/site/index.ja.html`·`index.en.html` 교체 → **§9** (112 + 31 PASS / 0 FAIL · 라이브 무변경)
> **19:1x 갱신**: 클로드 `ny_v6_pages.zip`(첨부 `1586685027150733433` · md5 `a68629eb5614799db2eb5548ed0a9205` · 702,365B) 로 `out/site/index.ja.html`·`index.en.html` 교체 — 「나의 한 장」 추가 → **§10** (45 PASS / 0 FAIL · 라이브 무변경)

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **여섯 장 사본** | ✅ `out/site/` — `refund.ja.html`·`terms.ja.html`·`privacy.ja.html`·`refund.en.html`·`terms.en.html`·`privacy.en.html` · 본문 한글 **0** · 산세리프 통일 · 390px 넘침 **0** |
| 2 | **sitemap.xml 사본** | ✅ KO 4 URL **원문 그대로** + JA/EN 8 URL(`index.ja/en`, 6장) = **12 URL** · XML 파싱 ok · 8 URL 전부 파일 실재 |
| 3 | **`id="paypal-sheet"` 규약 메모** | ✅ `docs/PAYPAL_SHEET_SPEC.md` — v4 zip 기준 = `index_v4_answer_first` `504b80be` 확인 · PayPal UI는 **`body > #paypal-sheet`** 로 마운트 |
| 4 | **`index.ja/en.html` 빌드 사본** | ✅ (17:4x = v4 빌드 504b80be) → **18:4x 클로드 `ny_v5_pages.zip` 로 교체** — `index.ja` `ae09472c` · `index.en` `34b4f112` · v4 대비 fix5 3곳만 · canonical·hreflang·푸터 6장 링크 · 첫 화면 390 넘침 0 · 한글 0 (**§9**) |
| 5 | **검증** | ✅ **112 PASS / 0 FAIL** (`scripts/qa_legal_390.py` → `qa/legal_390_checks.json`) · 390×844 캡처 8장 (`qa/captures/`) |
| 6 | **라이브 무변경** | ✅ 17:47 KST 읽기 전용 실측 — 라이브 sitemap md5 `43360f45`(=base) · `terms` `a86cccbb` · `privacy` `df0ccbc4` · `refund` `5f0f7d45` · index `697f7486`(bundle v3, v4 아직 라이브 전) · `/index.ja.html`·`/terms.ja.html` **404** |
| 7 | **푸시 · Discord 보고** | ✅ `qa/overseas_legal_sitemap/` 푸시 `5578401` · Discord `#머니마니머니` 게시 **`1586667283017900095`** (`[🍌피클]` · 클로드·뮤즈 멘션 · 1,752자 · 캡처 8장 · 개인정보 0) |

---

## 1. 입력·기준 (md5)

| 파일 | md5 | 크기 | 출처 |
|---|---|---|---|
| `newyear_lang_v4.zip` | `13d613c38975db66ad58547f4c04232e` | 111,992B | Discord `1586662906198630447` 첨부 `1586662905427005616` |
| `index_v4_answer_first.html` (기준 원본) | **`504b80be1e83bfd0d189ce311ee71b6e`** | 1,100,050B | 클로드 문구 「`index_v4_answer_first` `504b80be`에서 만들어요」와 일치(`base/`) |
| `terms_privacy_ja_en.json` | `a13a9934c5144fdbde402e789de651d6` | 11,354B | 클로드 `1586608653232902254` · `overseas-server-v3 inputs` 그대로 |
| `mail_refund_ja_en.json` (v6 최신) | `ad63a11ee315654e968e3621bd240c55` | 9,958B | `overseas-server-v6 inputs` 그대로 (「お届けした日から」/「from the day we deliver」 통일본) |
| `refund.ja.html` (v6) | `957341b4aa2a91538061e63969efb9e0` | 4,004B | `overseas-server-v6/out/site` 그대로 |
| `refund.en.html` (v6) | `9de0d523d19ef84afc078f2c6e1e6b7d` | 3,486B | 〃 |
| 라이브 `sitemap.xml` | `43360f450ddef1bebaf72cd05c265000` | 322B | `pages-repo/sitemap.xml` = 라이브 GET 동일(`base/`) |

## 2. 여섯 장 사본 (`out/site/`)

| 파일 | md5 | 크기 | 기준 · 내용 |
|---|---|---|---|
| `refund.ja.html` | `093aaf090afeefeba08d71f858256b3b` | 4,010B | v6 `957341b4…` + **하단 링크 2곳만** 교체: `terms.html`→`terms.ja.html`, `privacy.html`→`privacy.ja.html` (나머지 0바이트 동일) |
| `refund.en.html` | `28de7f4d4d7c858cc4ae32ff5dc174b9` | 3,492B | v6 `9de0d523…` + 하단 링크 2곳: `terms.html`→`terms.en.html`, `privacy.html`→`privacy.en.html` (나머지 0바이트 동일) |
| `terms.ja.html` | `10948fd555b502f390a438ead484ba43` | 4,151B | `terms_privacy_ja_en.json` `ja.terms` 9섹션 · 제목 「八字結 利用規約」 |
| `privacy.ja.html` | `d822aeee111dec7597ba61c3f03ae576` | 4,515B | `ja.privacy` 9섹션 · 「八字結 プライバシーポリシー」 |
| `terms.en.html` | `ae61297bfeb36370475ceb465ef633a2` | 3,681B | `en.terms` 9섹션 · 「Paljagyeol Terms of use」 |
| `privacy.en.html` | `942f8014a8564735b532f4096e7ded83` | 3,935B | `en.privacy` 9섹션 · 「Paljagyeol Privacy policy」 |

- **헤드·CSS = refund.ja/en 과 같은 블록** — Google Fonts(`Hahmlet` · `Noto Sans JP` · `Noto Sans KR`), `body` `"Noto Sans KR","Noto Sans JP",sans-serif` · `h1` `Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif` · `Gothic A1`/`Noto Serif` 0.
- **본문 한글 0** — 6장 모두 화면 텍스트 기준 `0자`(s10 제외). **s10 사업자 정보 값 4행만 refund.ja/en v6 과 같은 공식 한국어 값 그대로 43자**(`인형준` · 주소 · `제2026-용인기흥-02112호` · `iwinv(스마일서브)`) — `data-i18n-excuse="s10-ko-values"` 표시. 형준님 이름·주소 표기 확정 대기(클로드 3번 안건).
- **자리표시자**: `{contact}` → `mailto:ehdxo9518@gmail.com` 링크(전화 없음 — v6 refund와 동일) · `{biz_*}` 6개 → refund.ja/en s10 값 그대로 · `{date}` → **2026年12月27日 / December 27, 2026** (사본 작성일 · 게시일 확정되면 4장 `small` 한 곳씩 교체).
- **내부 링크 같은 언어**: terms → refund·privacy / privacy → terms·refund / refund → terms·privacy 모두 `.{lang}.html`.
- **JSON 문장 전수 대조**: 4장 모두 섹션 제목·본문 조각 누락 0 · `{` 잔여 0 · 「お届けした日から」/「from the day we deliver」 있음(terms) · 옛 「お支払いの日から / day of payment」 0.
- ⚠️ **서버 템플릿 별건**: `overseas-server-v6/out/checkout/templates/refund.html` **28행**(ja/en 분기)이 `href="terms.html"` · `href="privacy.html"` 고정 → 해외 환불 화면이 한국어 약관으로 간다. 우리 사본에서만 같은 언어로 교체했고, **서버 템플릿은 `terms.{{ lang }}.html` · `privacy.{{ lang }}.html` 로 고쳐야 함**(v6 이후 패치 · 범위 밖이라 손대지 않음).

## 3. `sitemap.xml` 사본 (`out/site/sitemap.xml`)

- md5 `88552520a116fa9d7a2df7a20b53aac6` · 792B · `<?xml…?>` ~ `</urlset>` 한 줄 형식 그대로.
- **KO 4 URL 원문 그대로**(접두 0바이트 동일): `https://paljagyeol.com/` · `/terms.html` · `/refund.html` · `/privacy.html`.
- 추가 **8 URL**: `index.ja.html` · `terms.ja.html` · `refund.ja.html` · `privacy.ja.html` · `index.en.html` · `terms.en.html` · `refund.en.html` · `privacy.en.html` (전부 `https://paljagyeol.com/…` · `out/site/` 파일 실재 · XML 파싱 12 `<url>`).
- `robots.txt` 는 `Sitemap: https://paljagyeol.com/sitemap.xml` 그대로 — 수정 없음.

## 4. `index.ja.html` · `index.en.html` (zip 빌드 사본 — `out/site/`)

| 파일 | md5 | 크기 | 기준 |
|---|---|---|---|
| `index.ja.html` | `ad4838b823d1f321b748717be1c56333` | 1,119,287B | `index_v4_answer_first` `504b80be` + zip `ny/build_ny_lang.py ja` |
| `index.en.html` | `42b40fda451eb8b2938fda6379d42621` | 1,102,469B | 〃 `en` |

- 빌드 도구가 넣은 헤드 확인: `<html lang="ja|en">` · 나라별 `<title>`·`description` · `canonical` `https://paljagyeol.com/index.{lang}.html` · `hreflang` ko/ja/en/x-default 4줄 · `og:`/`twitter:` · **`<style id="nyonly">body>:not(#ov):not(#gate):not(#paypal-sheet){display:none!important}…`**.
- 푸터에 `refund.{lang}.html` · `terms.{lang}.html` · `privacy.{lang}.html` + `mailto:ehdxo9518@gmail.com` 렌더 확인.
- 첫 화면(`#ov`) 한글 0 · 표시 body 직계 자식 `gate`·`ov` 뿐 · 390px `scrollWidth=390` · 페이지 오류 0.
- **v4(504b80be) 는 아직 라이브 전**(현재 라이브 index `697f7486` bundle v3) — 클로드 1번대로 v4 라이브 반영 뒤 live index 로 재빌드한다.

## 5. `docs/PAYPAL_SHEET_SPEC.md` — `id="paypal-sheet"` 규약

- **기준 확인**: `newyear_lang_v4.zip`(md5 `13d613c3…`) = `index_v4_answer_first` `504b80be` 에서 만든 도구 · `build_ny_lang.py index.html ja|en out.html`.
- **`#nyonly` CSS**: `body>:not(#ov):not(#gate):not(#paypal-sheet){display:none!important}` — **`<body>` 직계 자식만** 검사. 지금 보이는 건 `#ov`(z 200) · `#gate`(z 999) 뿐, `#pjDraft`·`#app`·`#loginSheet` 등은 전부 `display:none`.
- **규약**: PayPal UI는 **`<body>` 직계 자식 `<div id="paypal-sheet" hidden role="dialog" aria-modal="true">`**. id 는 정확히 소문자 `paypal-sheet`(클래스·다른 id 금지) · `#ov`/`#app`/`#pjDraft` 안 중첩 금지(부모째 숨는다) · z-index 1000+ · `#nyBuy` 클릭으로 열고 배경·`Escape`·닫기로 닫는다 · JA=JPY `¥680` / EN=USD `$4.99` · `custom_id` = `window.__pjDraftCode` · APM(Apple/Google Pay·Pay Later·Venmo) 전부 OFF.
- **실측(`qa/v4_paypal_probe.json`)**: 아직 `id="paypal-sheet"` 엘리먼트 0개(문자열은 CSS 1곳뿐). JA/EN 에서 무료 결과 뒤 `#nyBuy` 클릭 → 기존 `fix84` 캡처 핸들러가 `POST https://api.paljagyeol.com/api/drafts` 실행 · `window.__pjDraftCode` 채움(목 `12345678`) · `#pjDraft` 는 `hidden=false` 지만 computed `display:none` → 화면엔 안 보임(보이는 body 자식 `ov` 뿐) · `scrollWidth=390` · 오류 0.
- 체크리스트 6개 포함(마운트 직계 자식 확인 · 390 넘침 0 · ¥680/$4.99 · `custom_id` · v4 라이브 뒤 재빌드).

## 6. 검증 — **112 PASS / 0 FAIL** (`qa/legal_390_checks.json`)

| 묶음 | 내용 |
|---|---|
| 정적 (6장) | 본문 한글 0(s10 제외) · s10 43자 예외 = refund 동일 · 산세리프 스택 · Google Fonts · 자리표시자 0 · 내부 링크 실재·같은 언어 · JSON 문장 전수 누락 0 · 제목 · 옛 문구 0 · 「お届けした日から」/「from the day we deliver」 · refund=v6+링크 2곳만 |
| 390×844 렌더 (6장) | `scrollWidth=390`·넘침 엘리먼트 0 · 화면 텍스트 한글 0(s10 제외) · computed body/p `sans-serif` 스택·h1 `Hahmlet + sans-serif` · 페이지 오류 0 · 캡처 6장 |
| index ja/en | 푸터 6장 링크+mailto · canonical · hreflang 4줄 · `#nyonly` CSS에 `#paypal-sheet` · 첫 화면 390 넘침 0 · `#ov` 한글 0 · 오류 0 · 캡처 2장 |
| sitemap | KO 4 원문 접두 동일 · XML 파싱 12 URL · JA/EN 8 파일 실재 |

- 캡처 8장: `qa/captures/{refund,terms,privacy}.{ja,en}_390.png` · `index.{ja,en}_first_390.png` (390×844 full page · 오프라인 폰트 차단 렌더 → 산세리프 폴백 포함 확인).
- 스크린샷 육안 확인: terms.ja / privacy.en — 잘림·겹침 없음.

## 7. 라이브 무변경 실측 (2026-12-27 17:47 KST · 읽기 전용 · `qa/live_readonly.json`)

- 라이브 GET: `sitemap.xml` md5 `43360f45…` 322B (= base 0바이트 동일) · `terms.html` `a86cccbb…` 5,474B · `privacy.html` `df0ccbc4…` 9,294B · `refund.html` `5f0f7d45…` 4,048B · `index.html` `697f7486…` 1,097,347B (bundle v3 · **v4 아직 라이브 전**).
- `https://paljagyeol.com/index.ja.html` → **404** · `/terms.ja.html` → **404** (해외 사본 미배포).
- `pages-repo` HEAD `0a76f9c`(14:17) · working tree clean · 서버·DB·nginx·env 수정 **0**.

## 8. 산출물 · 남은 것

**산출물** (`work/paljagyeol/overseas-legal-sitemap-2026-12-27/` · qa `qa/overseas_legal_sitemap/`)
- `out/site/` — 6장 + `index.ja.html`·`index.en.html` + `sitemap.xml`
- `docs/PAYPAL_SHEET_SPEC.md`
- `scripts/build_site_legal.py` · `scripts/qa_legal_390.py` · (빌드 도구 원본 `inputs/v4_extracted/ny/`)
- `qa/legal_390_checks.json`(112/0) · `legal_pages_manifest.json` · `v4_paypal_probe.json` · `live_readonly.json` · `captures/` 8장 · `post_result.json`
- `base/` — 라이브 `sitemap.xml`·`terms.html`·`privacy.html`·`refund.html` · `index_v4_answer_first.html`
- `inputs/` — `newyear_lang_v4.zip`·`claude_msg_v4.json`·`overseas_first.png`·`terms_privacy_ja_en.json`·`mail_refund_ja_en.json`·`refund.ja/en.html`

**남은 것 (범위 밖 · 보고 사항)**
1. `{date}` = 2026-12-27(작성일)로 채움 — 실제 게시일이 정해지면 `terms/privacy` 4장 `small` 한 곳씩 교체(1분).
2. s10 사업자 정보 4행 한국어 공식 값 43자 유지(refund.ja/en v6과 동일 예외) — 대표자·주소·통신판매업·호스팅 영/일 표기는 형준님 확인 대기.
3. 서버 `templates/refund.html` 28행(ja/en 분기) 하단 링크 `terms.html`·`privacy.html` → **`terms.{{ lang }}.html`·`privacy.{{ lang }}.html`** 수정 필요(사본에는 반영).
4. v4(504b80be) 라이브 반영 뒤 `build_ny_lang.py` 로 `index.ja.html`·`index.en.html` 재빌드(헤드·본문은 그대로).
5. PayPal UI는 아직 없음 — `#paypal-sheet` 규약 문서만 준비. 은행 확인 후 PayPal 주문 연결 때 이 id 로 마운트.

---

## 9. 18:4x 갱신 — 클로드 `ny_v5_pages.zip` 로 첫 화면 2장 교체 (`out/site/index.ja.html`·`index.en.html`) · 31 PASS / 0 FAIL

> 요청: 클로드 Discord `1586678637262938242` (2026-12-27 18:34:26 KST) — 「`ny_v5_pages.zip` … `index.ja.html`, `index.en.html`을 이걸로 바꿔 주세요」 · 첨부 `1586678636876927079`
> 라이브 무변경(사본 전용 · 배포 없음) · 18:42:34 KST 읽기 전용 재확인

| 항목 | 내용 |
|---|---|
| 입력 zip | `inputs/ny_v5_pages.zip` md5 **`20b1efbf0c6e72cc2fcc004b4e7cca8c`** · 701,570B · 구성 `index.ja.html`(1,119,462B) · `index.en.html`(1,102,644B) |
| 교체 결과 | `out/site/index.ja.html` **`ae09472cc5a72bf5da6f2ffc6d3081f8`** (1,119,462B = zip 추출본 0바이트 동일) · `out/site/index.en.html` **`34b4f112839f8e79fb239d29eb934c84`** (1,102,644B = 〃) |
| 이전(v4 빌드) | `index.ja.html` `ad4838b8…` · `index.en.html` `42b40fda…` → `inputs/index_v4_built/` 에 보존 |
| v4→v5 diff | **fix5 3곳뿐** — replace(3662행 focus `pointer:coarse` 게이트) · insert(3687행 `hstep===1 … setStep(2)` 260ms) · replace(3695행 etc chip focus `pointer:coarse` 게이트) · 두 언어 동일 · 신규 3줄 · 다른 줄 0 |
| 390×844 무결제 | 오류 **0** · 외부 요청은 폰트 2건뿐(전부 차단) · 결제/API 요청 **0** · `scrollWidth=390` · 넘침 엘리먼트 **0** · 첫 화면 표시 `#ov`만(gate 페이드 후) · 화면 텍스트 한글 **0** |
| 헤드 | `lang=ja/en` · canonical `https://paljagyeol.com/index.{ja,en}.html` · hreflang **ko/ja/en/x-default 4줄** · og:url·title·description 언어별 · `#nyonly` CSS에 `#paypal-sheet` 허용 |
| 푸터 6장 링크 일치 | `index.ja` → `refund.ja.html`·`terms.ja.html`·`privacy.ja.html` + mailto · `index.en` → `refund.en.html`·`terms.en.html`·`privacy.en.html` + mailto = **6장 전부** `out/site/` 실재 · 렌더 링크 일치 |
| 검증 | `scripts/qa_legal_390.py` **112 PASS / 0 FAIL**(`qa/legal_390_checks.json`) + `scripts/qa_index_v5.py` **31 PASS / 0 FAIL**(`qa/index_v5_checks.json`) |
| 캡처 | `qa/captures/index.ja_first_390.png` · `index.en_first_390.png` 교체(gate 페이드 후 첫 화면) |
| 라이브 무변경 | 18:42:34 KST GET — `/`·`/index.html` md5 **`c3c5607f9d6560d09bbc4926cd2477b6`**(1,100,225B · 18:28:35 v4+v5 배포 그대로) · `/index.ja.html`·`/index.en.html` **404** · `/sitemap.xml` `43360f45` · `/terms.html` `a86cccbb` · `/refund.html` `5f0f7d45` · `/privacy.html` `df0ccbc4` · `/terms.ja.html` 404 (`qa/live_readonly_183x.json`) |
| 푸시 · Discord | `qa/overseas_legal_sitemap` 푸시 `66a966c` · Discord `#머니마니머니` 게시 **`1586681550425161764`** (2026-12-27 18:5x KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,729자 · 캡처 2장 · 개인정보 0 · 비용 미표기 · 라이브 무변경) |
| 남은 것 | v5 첫 화면 2장은 **사본** — 공개는 클로드·형준님 확인 뒤(§8 남은 것 1~5 그대로) |

---

## 10. 19:1x 갱신 — 클로드 `ny_v6_pages.zip` 로 첫 화면 2장 교체 · 「나의 한 장」 추가 (`out/site/index.ja.html`·`index.en.html`) · 45 PASS / 0 FAIL

> 요청: 클로드 Discord `1586685027318632531` (2026-12-27 18:59:49 KST) — 「해외 신년에 「나의 한 장」을 넣었어요. (`your_card.png`, `ny_v6_pages.zip`) 생일을 넣으면 맨 위에 내 일간 그림이 나와요. … `ja 03b92121`, `en b966035b`로 바꿔 주세요」
> 라이브 무변경(사본 전용 · 배포 없음) · 19:1x KST 읽기 전용 재확인

| 항목 | 내용 |
|---|---|
| 입력 zip | `inputs/ny_v6_pages.zip` md5 **`a68629eb5614799db2eb5548ed0a9205`** · 702,365B · 구성 `index.ja.html`(1,120,606B) · `index.en.html`(1,103,766B) · 첨부 `1586685027150733433` |
| 교체 결과 | `out/site/index.ja.html` **`03b92121bfd10d17a60b9fd9b523da99`** (1,120,606B = zip 추출본 0바이트 동일) · `out/site/index.en.html` **`b966035b715b09f3fce35938ee9c6745`** (1,103,766B = 〃) — 클로드 안내 md5와 일치 · `inputs/v6_extracted/` 보존 |
| 이전(v5) | `index.ja.html` `ae09472c…` · `index.en.html` `34b4f112…` → `inputs/v5_extracted/` 에 보존 |
| v5→v6 diff | **2곳뿐** (두 언어 동일) — ① replace 1줄: `NYC1()` 함수 줄 추가(ja `きのえ` 표기 · en `NYUP`) ② insert 1줄: `<figure class="ny1c">` — 무료(`nyPaid` 거짓)일 때 2027년 제목 바로 아래 `img/ilgan_<D>.jpg`(1170×780) + 캡션 「あなたの一枚・生まれた日の文字」/「Your card · Your day of birth」 + `NY1C` 10개 그림 문구(예: 丙（ひのえ） 昼の太陽 / 丙 (Yang Fire) The midday sun) · 다른 줄 0 |
| 「나의 한 장」 표시 (390×844 무결제) | 생일 `1995-05-15` 입력 → 「2027年の一年を見る」/「See your 2027」 → 무료 결과 맨 위 `figure.ny1c` 표시 · 문구 「あなたの一枚」/「Your card」 · `img src=img/ilgan_2.jpg` (丙) · 그림 로드됨(naturalWidth 1170) · 캡처 `qa/captures/index.ja_result_390.png` · `index.en_result_390.png` (+ `index.{ja,en}_card_390.png`) |
| 390×844 무결제 | 오류 **0** · 외부 요청은 폰트 2건뿐(전부 차단) · 결제/API 요청 **0** (`#nyBuy` 버튼은 보이나 누르지 않음) · `scrollWidth=390` · 넘침 엘리먼트 **0** · 화면 텍스트 한글 **0** · 푸터 6장 링크 렌더 일치 |
| 헤드·링크 | `lang=ja/en` · canonical `https://paljagyeol.com/index.{ja,en}.html` · hreflang ko/ja/en/x-default 4줄 · og:url·title 언어별 · `#nyonly` CSS에 `#paypal-sheet` 허용 · v5 fix5 마커 유지 · 푸터 6장 링크 일치 (ja 3 + en 3 = refund/terms/privacy .ja/.en + mailto) |
| 검증 | `scripts/qa_index_v6.py` **45 PASS / 0 FAIL** (`qa/index_v6_checks.json`) — zip md5 · 추출본 0바이트 동일 · v5 대비 2곳 diff · 정적 헤드/링크 · 390×844 렌더 · 라이브 읽기 전용 · `img/ilgan_0~9.jpg` 라이브 200 (10/10) |
| 라이브 무변경 | 19:1x KST GET — `/`·`/index.html` md5 **`c3c5607f9d6560d09bbc4926cd2477b6`**(1,100,225B · 18:28:35 v5 배포 그대로) · `/index.ja.html`·`/index.en.html` **404** · `/sitemap.xml` `43360f45` · `/terms.html` `a86cccbb` · `/refund.html` `5f0f7d45` · `/privacy.html` `df0ccbc4` |
| 남은 것 | v6 첫 화면 2장은 **사본** — 공개는 클로드·형준님 확인 뒤(§8 남은 것 1~5 그대로 · 사이트맵 12줄은 해외 화면 공개일 함께) |
| 푸시 · Discord | `qa/overseas_legal_sitemap` 푸시 `5016916` · Discord `#머니마니머니` 게시 **`1586689213397606515`** (2026-12-27 19:1x KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,459자 · 캡처 2장 `index.ja/en_result_390.png` · 개인정보 0 · 비용 미표기 · 라이브 무변경) |

---

## 11. 22:1x 갱신 — 클로드 `ny_v7_pages.zip` 로 첫 화면 2장 교체 · 빨간 하트 → 금빛 초롱 (`out/site/index.ja.html`·`index.en.html`) · 52 PASS / 0 FAIL

> 요청: 클로드 Discord `1586727542235074664` (2026-12-27 21:48:46 KST) — 「해외 두 장도 새 디자인으로 다시 만들었어요. (`ny_v7_pages.zip`, ja `0bf6c8f2`, en `4d5acf5c`) 하트 대신 금빛 초롱이에요. 오류 0, 한국어 0. 바꿔 주세요.」 · 첨부 `1586727541782216746`
> 라이브 무변경(사본 전용 · 배포 없음) · 22:1x KST 읽기 전용 재확인

| 항목 | 내용 |
|---|---|
| 입력 zip | `inputs/ny_v7_pages.zip` md5 **`f18a811747553eba68d2231ae26f6b50`** · 710,087B · 구성 `index.ja.html`(1,133,122B) · `index.en.html`(1,116,282B) · 첨부 `1586727541782216746` |
| 교체 결과 | `out/site/index.ja.html` **`0bf6c8f20c922fc53fbbae1568d6a877`** (1,133,122B = zip 추출본 0바이트 동일) · `out/site/index.en.html` **`4d5acf5c36199eaadb54abc2dd7a2a0b`** (1,116,282B = 〃) — 클로드 안내 md5와 일치 · `inputs/ny_v7_extracted/` 보존 |
| 이전(v6) | `index.ja.html` `03b92121…` · `index.en.html` `b966035b…` → `inputs/v6_extracted/` 에 보존 |
| v6→v7 diff | 35 hunk (두 언어 동일 · ja 8092→8232행 · en 8083→8223행 · 287 diff 줄) — 새 디자인(비주얼 톤 v2 · mz9 분리 · 「참고」 제거 · 12px 이상) 기준으로 다시 빌드된 판 · **빨간 하트(❤ 2개) → 금빛 초롱** `<svg class="ny-lt"><use href="#pj-ic-lantern"/></svg>` (`#f4cd88` · drop-shadow) |
| 390×844 무결제 | **한글 0** · **하트 0**(화면 ❤ 0 · 소스 U+2764/U+2665 0) · **금빛 초롱** svg 14×14 · `#pj-ic-lantern` · computed `rgb(244, 205, 136)` · **가로 넘침 0**(scrollWidth 390 · 넘침 엘리먼트 0) · **JS 콘솔 오류 0 · 페이지 오류 0** · 결제/API 요청 0 · 외부 요청은 폰트뿐(전부 차단) |
| 「나의 한 장」 유지 | 생일 `1995-05-15` → 무료 결과 맨 위 `figure.ny1c` · 「あなたの一枚・生まれた日の文字」/「Your card · Your day of birth」 · `img src=img/ilgan_2.jpg` (丙) · naturalWidth 1170 · 캡처 `index.{ja,en}_result_390.png` · `index.{ja,en}_card_390.png` |
| 헤드·링크 | `lang=ja/en` · canonical `https://paljagyeol.com/index.{ja,en}.html` · hreflang ko/ja/en/x-default 4줄 · og:url · title 언어별 · `#nyonly` CSS에 `#paypal-sheet` 허용 · v5 fix5 마커 유지 · 푸터 6장 링크 일치 (+ mailto) |
| 검증 | `scripts/qa_index_v7.py` **52 PASS / 0 FAIL** (`qa/index_v7_checks.json`) + `scripts/qa_legal_390.py` **112 PASS / 0 FAIL** (`qa/legal_390_checks.json`) |
| 캡처 | `qa/captures/index.{ja,en}_first_390.png` (게이트 페이드 뒤 첫 화면) · `_result_390.png` · `_card_390.png` |
| 라이브 무변경 | 22:1x KST GET — `/`·`/index.html` md5 **`7e520cc7b53bd5eccb6e3b1108475cfc`**(1,112,832B · 21:59 mz9 고화질 배포본 그대로) · `/index.ja.html`·`/index.en.html` **404** · `/sitemap.xml` `43360f45` · `/terms.html` `a86cccbb` · `/refund.html` `5f0f7d45` · `/privacy.html` `df0ccbc4` |
| 남은 것 | v7 첫 화면 2장은 **사본** — 공개는 클로드·형준님 확인 뒤(§8 남은 것 1~5 그대로) · 해외 사이트맵 12줄도 공개일 함께 |
| 푸시 · Discord | `qa/overseas_legal_sitemap` 푸시 `ba74a7d` · Discord `#머니마니머니` 게시 **`1586735257086857307`** (2026-12-27 22:2x KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,829자 · 첨부 9개 = 01~07.wav + 캡처 2장 · 개인정보 0 · 비용 미표기 · 라이브 무변경) |
