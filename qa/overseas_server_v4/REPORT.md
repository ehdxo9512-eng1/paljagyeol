# 🌏 해외(JA/EN) 서버 v4 — report.html · report_hold.html 언어 분기(`report_hold_ja_en.json`) + KO `report.foot.disclaimer` 「참고용」 제거 사본 패치

> 2026-12-27 15:37~15:5x KST · 피클 · **라이브 무변경(사본 전용)**
> 작업 폴더 `work/paljagyeol/overseas-server-v4-2026-12-27/` · qa 브랜치 `qa/overseas_server_v4/` · qa 푸시 `4515ff8`(산출물) → 이 기록 커밋(게시 기록) · Discord 게시 `1586637350807666719` (캡처 6장 첨부)
> 기준: `overseas-server-v3-2026-12-27/out/checkout` (v3) · 입력: 클로드 Discord `1586629146623352943` 첨부 **`report_hold_ja_en.json`** (12,919B, md5 `58a3a3d708887b0c828d2b902455db71`, sha256 `472662ed9502172f…`) — 받은 파일 그대로 `out/checkout/i18n/` 에 둠
> 라이브는 건드리지 않음(배포 없음). v3 와 바뀐 파일 **5개**, 나머지 27개 0바이트 동일.

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **JA/EN 분기 — `report.html` · `report_hold.html`** | ✅ `report_hold_ja_en.json` **77키 × ja/en**(값 한글 0) 그대로. 재열람·멈춤 화면 모두 `lang` 이 ja/en 이면 이 사전으로 렌더 / JS 사전(`const T`) 내장. **PDF·카카오페이·토스페이·링크 다시 찾기 미노출**, `report.paylabel.paypal` 사용, 금액은 `{amount_text}` 하나 — **ja ¥680 · en $4.99** |
| 2 | **KO `report.foot.disclaimer` 1곳만 변경** | ✅ `팔자결 · 방향을 살피는 참고용 이야기이며, …` → **`팔자결 · 건강·법·돈 결정은 전문가와 상의해 주세요.`** — 사본에만. KO 렌더 11종 중 재열람 7종은 이 1곳만 다르고(되돌리면 0바이트 동일), 멈춤(보류·도시)·만료·화면·404·API·환불은 **v3 와 0바이트 동일** |
| 3 | **가상 주문 JA/EN 렌더 + 390×844 캡처 6장** | ✅ ja/en × (재열람 · 도시 보류 · 한 권씩 확인 중 보류) — **가로 넘침 0 · 한글 0(HTML·innerText) · 콘솔/페이지 에러 0 · 실패 요청 0 · 산세리프 폰트 일치**(body `"Noto Sans KR","Noto Sans JP",sans-serif` · h1/brand `Hahmlet,…sans-serif`, 실제 로드 Hahmlet + Noto Sans JP/KR). report.html JS **10상태** 전부 한글 0 · 문구 키 누락 0 |
| 4 | **단위 테스트** | ✅ **80 PASS / 0 FAIL** (`qa/unit_tests.json`) · 키 커버리지 77/77 · `mail_i18n` 두 사전 합침(겹침 0, 언어당 136키) |
| 5 | **푸시 · Discord 보고** | ✅ `qa/overseas_server_v4/` 푸시 `4515ff8` · Discord `#머니마니머니` 게시 **`1586637350807666719`** (`[🍌피클]` · 클로드·뮤즈 멘션 · 캡처 6장 · 1,246자 · 개인정보 0) |

---

## 1. 바뀐 파일 5개 (v3 → v4)

| 파일 | 내용 |
|---|---|
| `out/checkout/i18n/report_hold_ja_en.json` | **신규** — 클로드 첨부 그대로(12,919B · md5 `58a3a3d7…`). ja/en 각 77키 · 키 집합 완전 일치 · 값 한글 0 · 참고용/参考用 0 · 자리표시자 ja/en 동일 |
| `out/checkout/mail_i18n.py` | `_load()` 가 `mail_refund_ja_en.json` + `report_hold_ja_en.json` 두 파일을 **합쳐** 읽는다(키 겹침 0 → 언어당 59+77=136키). `t/fmt/string_map/brand` 기존 API 그대로. mail_refund 파일은 v3 그대로(md5 `e4f7f256…`) |
| `out/checkout/app.py` | `report_page()` 에서 `ln = _order_lang(o)` 한 번 계산 → `report_hold.html`·`report.html` 모두 `lang=ln` 전달 · 보류 안내문 `mail_i18n.t(ln, "hold.notice.pending_review"/"hold.notice.city_hold", 기존 상수)` (ko 는 default 로 기존 상수 그대로) · `amount_text=_amount_text(o, ln)` (`delivery._money_display` 재사용: ja ¥680 · en $4.99) · `report_i18n=_report_i18n(ln)` (ja/en 136키 사전, ko 는 `{}`) |
| `out/checkout/templates/report_hold.html` | `{% if lang in ('ja','en') %}` 분기 추가(**ko 분기는 v3 원문 그대로 0줄 차이**). ja/en: `hold.*` 키 그대로 · `{{ notice }}` 는 주문 언어 값 · contact_html(mailto) · `{order.productName}`·`{amount_text}`·`{order.orderId}` 치환 · 홈 버튼 `https://paljagyeol.com/index.<lang>.html` · 산세리프 스택 + Google Fonts link(Hahmlet·Noto Sans JP·Noto Sans KR) |
| `out/checkout/templates/report.html` | `{% if lang in ('ja','en') %}` 분기 추가 + **ko 분기 1줄(disclaimer)만 변경**. ja/en: 정적 문구 `mi18n` · JS 문구 `const T = report_i18n` · `PAYLABEL = {card, paypal}` · 상태 7종 + pendingReview + refundClosed + regen · 로케일 `ja-JP`/`en-US` · PDF 버튼·카카오페이·토스페이·다시 찾기 없음 |

`patch/DIFF_vs_v3.patch` 660줄(md5 `92f37a7a…`) · `patch/checkout/` 바뀐 5파일 사본 · `qa/patch_manifest_v4.json`(바뀐 5 · 제거 0 · 동일 27).

### 1-a. 클로드 지시 3건 확인
- **`report.paylabel.paypal` 포함** — `PayPal` ja/en 모두 있음. 결제수단 라벨은 `report.paylabel.card` + `report.paylabel.paypal` 두 개만(`kakaopay`·`tosspay` 키·문구 0). PDF·카카오페이·토스페이·링크 다시 찾기 관련 키 17개는 JSON 에 없고, 해외 분기 화면에도 미노출(`downloadBtn` 0 · `report.status.pdf_*` 0 · `/checkout#find` 0).
- **금액 `{amount_text}` 하나** — `report.row.amount_value` = `{amount_text}`, `hold.meta.amount` = `…：{amount_text}` / `Amount: {amount_text}`. 서버가 `delivery._money_display(o, lang)` 값(ja `¥680` · en `$4.99`)을 넣는다(메일과 같은 함수·같은 표기).
- **하단 안내 「참고용」 없음** — ja `八字結・健康、法律、お金に関する決めごとは、必ず専門家にご相談ください。` · en `Paljagyeol. For decisions about health, law or money, please consult a qualified professional.` (参考用/reference 0). **KO `report.foot.disclaimer` 도 사본에서 `팔자결 · 건강·법·돈 결정은 전문가와 상의해 주세요.` 로 교체**(「방향을 살피는 참고용 이야기이며,」 제거 — 라이브 아님).

### 1-b. 구현 판단(근거 남김)
- **보류 notice 는 서버에서 번역** — `report_hold.html` 의 `{{ notice }}` 는 `app.py` 상수(`PENDING_REVIEW_NOTICE`·`CITY_HOLD_NOTICE`)를 주던 자리. ja/en 이면 `hold.notice.pending_review` / `hold.notice.city_hold` 키 값으로 바꿔 넣고, ko 는 `mail_i18n.t('ko', …)` 가 default 를 돌려줘 **기존 상수 그대로**(KO 렌더 0바이트 동일로 확인).
- **홈 버튼 링크** — ja/en 멈춤 화면의 「トップページへ / Go to the home page」 → `https://paljagyeol.com/index.<lang>.html` (config `LANG_INDEX_FILE` 규칙과 같은 파일명). ko 는 `https://paljagyeol.com/` 그대로.
- **날짜 서식** — ja/en 재열람은 `toLocaleString('ja-JP' | 'en-US', {timeZone:'Asia/Seoul', …})`. ko 는 `ko-KR` 그대로.
- **`report_hold.html` 하단 사업자 정보(hold.foot.biz1/biz2)는 ja/en 에서 그리지 않음** — JSON 에 키가 없고, 한국어 값을 그대로 두면 해외 화면에 한글이 남는다(한글 0 기준). **클로드 회신 필요**: 사업자 정보 줄 ja/en 문구(환불 페이지 s10 처럼 이름표만 번역 / 값은 한국어 유지할지) 키를 받으면 붙인다.
- **JS 내부 기록용 reason 2개** — `report.refund.request_default_reason`·`report.regen.request_reason` 키가 JSON 에 없어(화면엔 안 보이는 서버 기록용) 환불 기본 사유는 `report.refund.reason_default`(気が変わった / Change of mind), 재생성 사유는 `report.regen.btn` 문구를 보낸다. 화면 노출 아님.
- **`#errBox` 에 찍히는 서버 API 오류 메시지**(retry/refund/regenerate 의 `j.error.message`)는 아직 한국어 — v3 문구표의 「보조」 항목으로 클로드 JSON 범위 밖. 해외 분기에서도 서버 메시지를 그대로 보여 준다(다음 사본에서 다룰 후보).
- **해외 주문은 화면 제공 상품만** — report.html ja/en JS 에서는 PDF 상태 분기를 두지 않는다(화면 ready/failed/processing + pending·failed·cancelled·refunded·pendingReview). `deliverable_type=pdf` 인 ja/en 주문(현재 없음)은 화면 처리중 문구로 흐른다.
- **폰트** — v3.2 환불·메일과 같은 산세리프 스택: Google Fonts link(Hahmlet 500·700 / Noto Sans JP / Noto Sans KR) · body `"Noto Sans KR","Noto Sans JP",sans-serif` · h1·brand `Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif`. 390px 실측: ja 페이지는 Hahmlet·Noto Sans JP·Noto Sans KR 로드, en 페이지는 Hahmlet·Noto Sans KR 로드.

---

## 2. 검증 — 가상 주문 1건(JA/EN) 렌더 + 390×844 캡처

- 가상 주문(개인정보 0 — `test@example.invalid`, 이름 テスト/Test, 생일 1990 샘플, 토큰 `VRTJA…`/`VRTEN…`) · 로컬 사본 · 임시 SQLite · Flask test client · 라이브 호출 0.
- **재열람 `report.html`**: ja 200(24,270자/30,730B) · en 200(28,232자/28,242B) — `lang` · `<title>` · brand · sub · 라벨 4 · 금액 `¥680`/`$4.99` · JSON 문구 그대로 · PayPal 라벨 · 한글 0.
- **멈춤 `report_hold.html`**: 도시 보류(city hold) ja 2,862B · en 2,724B / 한 권씩 확인 중(pending_review) ja 2,904B · en 2,742B — notice 각각 `hold.notice.city_hold`·`hold.notice.pending_review`, 서로 안 섞임 · 한글 0.
- **PNG 6장(390×844, full_page)**: `qa/captures/{ja,en}_report_390.png` · `…_report_hold_city_390.png` · `…_report_hold_review_390.png` — 전부 `page_w 390` · 가로 넘침 0 · innerText 한글 0 · 콘솔 에러 0 · 페이지 에러 0 · 실패 요청 0. (`ja_report` 1163px · `en_report` 1203px · hold 844px)
- **report.html JS 상태 10종**(Playwright 로 `state` 바꿔 `render()`): pending · failed · cancelled · refunded · pending_review · screen_ready · screen_failed · screen_processing · refund_closed · regen_used — **전부 한글 0 · 해당 키 문구 표시 확인**(`qa/report_state_checks.json`). 버튼 표시도 확인: ready→열람+복사, failed→다시 만들기, 그 외→없음.

### 2-a. KO 무변경 확인 (v3 base 와 같은 시드 11종 렌더 비교 — `qa/render_checks.json`)
| 렌더 | 결과 |
|---|---|
| `report::order/refunded/pending/failed/cancelled/screen_failed/opened` (재열람 7종) | **disclaimer 1곳만 다름** — v4 의 새 문장을 옛 문장으로 되돌리면 v3 와 **0바이트 동일** (20,781B → 20,734B) |
| `report::hold_review` · `hold_city` · `review_flag` · `expired` (4종) | **v3 와 0바이트 동일** |
| 화면 · 만료 화면 · 환불 화면 · 404 · 404 핸들러 · `/api/orders` · `/refund` (ko) | **v3 와 0바이트 동일** |
| 템플릿 소스 | report.html ko 분기 v3 와 다른 줄 **정확히 1줄**(disclaimer) · report_hold.html ko 분기 **0줄 차이** |

### 2-b. 단위 테스트 80 PASS / 0 FAIL (`scripts/test_overseas_server_v4.py` → `qa/unit_tests.json`)
- **A(입력 JSON)** md5 `58a3a3d7…` · 77키×2 · 한글 0 · 参考用 0 · 자리표시자 일치 · paypal/card · 빠진 17키 · disclaimer · notice 2종 · **키 커버리지 77/77**(템플릿 `mi18n` 43 + JS `T`/`fmt` 34 + app.py notice 2 — 안 쓰는 키 0 · 없는 키 0)
- **B(mail_i18n)** mail_refund md5 유지 · 두 사전 키 겹침 0 · 136키/언어 · `t()` 로 두 사전 다 읽힘 · `korean_leaks` ja/en [] · ko 는 default/`{}`
- **C(hold ja/en)** 200 · lang · title/brand/h1 · notice · p1 · mailto · 메타(상품·금액·주문번호) · 홈 버튼 · 한글 0 · 원 단위 0 · 산세리프 link · 두 notice 안 섞임
- **D(report ja/en)** 200 · lang · title/brand/sub · 라벨 4 · 금액 · 정적 문구 · `<b>` 문구 · retention 30일 · card+PayPal(카카오·토스 0) · PDF/다시 찾기 미노출 · 한글 0 · JS 사전 136키 · 로케일 · regenLeft 자리표시자 제거
- **E(KO)** disclaimer 1곳 · 재열람 7종/나머지 4종 비교 · 소스 1줄/0줄 · **바뀐 파일 = 5개뿐**(27개 동일)
- **F(390px 캡처)** 6장 존재 · page_w 390 · 넘침 0 · 한글 0 · 에러 0 · 산세리프 스택/실제 로드 · JS 10상태 한글 0/키 누락 0 · 상태별 버튼
- **G(렌더)** ja/en report·hold 한글 0 · 금액 · notice = JSON 값
- **H(패치)** 변경 5파일 md5·크기 · 패치 사본 = out 사본 0바이트

---

## 3. 산출물 (`work/paljagyeol/overseas-server-v4-2026-12-27/` · qa `qa/overseas_server_v4/`)
| 경로 | 내용 |
|---|---|
| `out/checkout/` · `patch/` | v4 서버 사본(바뀐 5파일) · `DIFF_vs_v3.patch`(660줄) · `patch/checkout/` |
| `base/v3/` | v3 사본(대조용) |
| `inputs/` | `report_hold_ja_en.json`(첨부 그대로 · `qa/inputs_meta.json`) · `mail_refund_ja_en.json` |
| `qa/renders/` | `{ja,en}_report.html` · `{ja,en}_report_hold_city.html` · `{ja,en}_report_hold_review.html` · `ko_order_seed.json` · `v3_ko_outputs.json` · `v4_ko_outputs.json` |
| `qa/captures/` | PNG 6장(390×844) |
| `qa/` | `unit_tests.json`(80/0) · `render_checks.json` · `captures_manifest.json` · `report_state_checks.json` · `patch_manifest_v4.json` · `inputs_meta.json` |
| `scripts/` | `render_virtual_order.py` · `ko_regression_base.py` · `capture_390.py` · `test_overseas_server_v4.py` · `make_patch.py` · `post_discord_report.py` |
| `discord/post_result.json` · `qa/post_result.json` | Discord 게시 결과(메시지 id · 첨부 6장 · 멘션 2) |
| `build/` | `report_ja_en_branch.html`(report.html ja/en 분기 원문) · `v32_ja.html`/`v32_en.html` · `index.live_a03f802e.html` |

## 4. 남은 것 · 범위 밖
- **라이브 무변경** — 해외 서버는 여전히 사본(v1+v2+v3+v4). 배포는 별도 결정.
- **클로드 회신 후보**: ① `report_hold.html` 하단 사업자 정보(hold.foot.biz1/biz2) ja/en 키 ② `#errBox` 서버 API 오류 메시지(ko 그대로) ja/en 키 ③ JS 기록용 reason 2키(`report.refund.request_default_reason`·`report.regen.request_reason`).
- 해외 주문의 `order.payMethod` 가 `paypal` 일 때 `report.paylabel.paypal` 라벨이 붙는다(`card` → カード/Card). 그 외 결제수단이 오면 코드값 그대로 표시(ko 와 같은 동작).
- `report.html` ja/en 은 화면 제공 상품 기준(해외 주문에 PDF 없음) — PDF 상품 ja/en 주문이 생기면 그때 PDF 문구 키가 필요하다.
