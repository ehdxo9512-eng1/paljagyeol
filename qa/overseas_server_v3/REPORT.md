# 🌏 해외(JA/EN) 서버 v3 — v3.2 반영 · 환불/메일 산세리프 폰트 · report/hold 문구표 · 개인정보 사실 4건 · 14:27 퍼널 실측

> 2026-12-27 14:06~14:4x KST · 피클 · **라이브 무변경(사본·읽기 전용만)**
> 작업 폴더 `work/paljagyeol/overseas-server-v3-2026-12-27/` · qa 브랜치 `qa/overseas_server_v3/` · qa 푸시 `485a73b`(산출물) → 이 기록 커밋(게시 기록) · Discord 게시 `1586617693480419348` (캡처 7장 첨부)
> 기준: `overseas-server-v2-2026-12-27/out/checkout` (v2) · 입력: 클로드 `1586608515164676257` → `newyear_lang_v3_2.zip` md5 `a3f91442455b997f6cb2639d78b078f8` ✓ · `mail_refund_ja_en.json` md5 `e4f7f2569a706372316d318a127f0ed2` · `1586608653232902254` → `terms_privacy_ja_en.json` md5 `a13a9934c5144fdbde402e789de651d6`
> 라이브 스냅샷 14:17~14:29: index `697f7486`(bundle v3, 14:17 배포) · checkout app `39418ff9` · delivery `e2bef0ba` · DB orders 9 · draft_codes 6

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **해외 v3.2 + 4건 반영** | ✅ v3.2 ja/en 빌드(`3810854e` / `c7d550a9`) — v3.1 대비 **각 1줄만** 변경: EN 표지 `ilgan_<일간>.jpg`(10종 전부 로드 1170×780) · JA 어색한 한 줄 「友人に相手の話を何でも打ち明ける」. 새 `mail_refund_ja_en.json` 교체 → JA 지난 링크 제목 「保管期間が終了しました」 **390px 1줄** 확인. 환불 ja/en + 메일 HTML 글씨체를 결과 화면과 같은 산세리프 스택으로 교체(기본 명조 0). **96 PASS / 0 FAIL** · KO 회귀 16/16 0바이트 |
| 2 | **`report.html`·`report_hold.html` 문구 추출표** | ✅ `qa/report_and_hold_strings.json` / `.md` — hold **12건** + 서버 notice 2종 · report **82건** + errBox 서버 오류 메시지 보조. 템플릿 한글 조각 11/11 · 88/88 **빠짐 0** |
| 3 | **개인정보 사실 4건 검증** | ① 24h 초안 삭제 **참**(1시간 주기 → 최대 ~1h 지연; 라이브 purge 로그 확인) ② 30일 파기 **부분참** — 코드는 지우나 실집행 0건(30일 미경과)·이메일은 Gmail·백업(≤14일)에 잔존·이름은 events 에 잔존 ③ 쿠키 **참**(실측 0, Set-Cookie 0) ④ 무료 화면 생일 서버 전송 **참**(0건, 실측+코드 전수) → `qa/privacy_facts_verification.md` |
| 4 | **14:06 실측(14:27 스냅샷)** | ✅ 오늘 클린 **170명 · 186 PV**. **`love_talk_1227` 도착 56명 → hq 17 → hqr 13 → 가격(price) 0 → 결제클릭 0 → 결제 0**. 오늘 전체 퍼널: arrive 167 → hq 69 → hqr 62 → price 24 → pay_click 2 → 결제 1(#17) |
| 5 | 푸시 · Discord 보고 | ✅ `qa/overseas_server_v3/` 푸시 `485a73b` · Discord `#머니마니머니` 게시 `1586617693480419348` (클로드·뮤즈 멘션 · 캡처 7장) |

---

## 1. v3.2 · 폰트 4건

### 1-a. 바뀐 파일 (v2 → v3)
| 파일 | v2 → v3 md5 | 내용 |
|---|---|---|
| `out/checkout/i18n/mail_refund_ja_en.json` | `814d1ab5` → **`e4f7f256`** (9,945B) | 입력 그대로. 118키(ja/en 각 59) 중 **1키만 변경** `ja.expired.h1`: 「保管期間が過ぎたため、削除しました」→ **「保管期間が終了しました」** |
| `out/checkout/templates/refund.html` | `b59b5f92` → **`79adb026`** (6,713B) | ja/en 분기에만 Google Fonts link(Hahmlet·Noto Sans JP·Noto Sans KR) 추가 · body `"Noto Sans KR","Noto Sans JP",sans-serif` · h1 `Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif` (기본 serif fallback 제거). **ko 분기는 0바이트 그대로** |
| `out/checkout/delivery.py` | `09fa0cd1` → **`84c445f3`** (15,630B) | `_build_newyear_intl` 메일 HTML: `<head>` 에 Google Fonts link · body/card `'Noto Sans KR','Noto Sans JP','Apple SD Gothic Neo',Arial,sans-serif`. ko 메일·기존 경로 0바이트 그대로 |
| `out/site/refund.ja.html` · `refund.en.html` | `957341b4` / `9de0d523` | 템플릿 재렌더 (4,004B / 3,486B) · `refund.html`(ko) = 라이브 `5f0f7d45` 그대로 |
| `build/v32_ja.html` · `v32_en.html` | **`3810854e`** / **`c7d550a9`** | `index_bundle_v3.html`(697f7486 — 14:17 부로 라이브 index 와 동일 원본) + `newyear_lang_v3_2.zip` |

### 1-b. v3.1 → v3.2 차이 (전수 비교)
- **JA**: 8,080줄 중 **1줄**(L2,863)만 — `"友人に自分の相手の話を全部打ち明ける"` → **`"友人に相手の話を何でも打ち明ける"`**.
- **EN**: 8,071줄 중 **1줄**(L2,853)만 — 표지 `lantern_end.jpg` → **`'ilgan_'+o.D+'.jpg`**.
- EN 표지 10종 실측(`qa/v3_checks.json` · `qa/captures/en_cover_ilgan_0..9_390.png` · 한 장 grid `en_covers_10_grid_390.png`): `ilgan_0..9.jpg` **10/10 로드(1170×780)** · 서로 다른 파일 10개 · 390px 넘침 0.
- JA 지난 링크 제목: `保管期間が終了しました` — h1 높이 32px = line-height 32px · **줄 상자 1개(1줄)** · 390px 넘침 0 (`ja_expired_390.png` · `ja_expired_h1_390.png`).

### 1-c. 글씨체 실측 (390×844)
| 페이지 | body/p | h1 | 로드된 폰트 |
|---|---|---|---|
| 환불 ja | `"Noto Sans KR","Noto Sans JP",sans-serif` | `Hahmlet,"Noto Sans JP","Noto Sans KR",sans-serif` | Hahmlet · Noto Sans JP ✓ |
| 환불 en | 위와 같음 | 위와 같음 | Hahmlet · Noto Sans KR ✓ |
| 메일 ja/en | `"Noto Sans KR","Noto Sans JP","Apple SD Gothic Neo",Arial,sans-serif` | — | link 로드 ✓ |
- 캡처 재생성: `ja_refund_390.png`·`en_refund_390.png`·`ja_email_390.png`·`en_email_390.png`(명조 → 산세리프 확인) · `ja_expired_390.png` · `en_newyear_screen_top390.png`(새 표지).
- 한글 잔존: JA/EN 렌더(메일·화면·만료·404) **0자** · 환불은 **s10 블록 안 43자만**(예외). 메일도 한글 0 유지.

### 1-d. 자동 검사 — `scripts/test_overseas_server_v3.py` → **96 PASS / 0 FAIL** (`qa/unit_tests.json`)
- v2 의 A~G 78개 유지 + H 18개 추가: H1 JSON md5 · H2 JA 만료 h1 · H3 JA 사전 한 줄 · H4 v3.2 빌드 md5 · H5 v3.1 대비 변경 줄 1/1 · H6/H7 문장·표지 · H8/H9 환불 폰트 스택·link(ko 원본 유지 포함) · H10/H11 메일 폰트·한글 0 · H12 표지 10종 · H13 JA 제목 1줄 · H14 실측 글씨체 · H15 캡처 10장 넘침 0.
- **KO 회귀 0바이트**: 같은 ko 가상 주문 v2(base/v2) vs v3(out) 16산출물 전부 동일 (`qa/render_checks.json` → `ko.all_same: true`) · `/refund`(ko) = 라이브 `refund.html` 4,048B 동일.

---

## 2. `report.html` · `report_hold.html` 문구 추출표
- `qa/report_and_hold_strings.json` (구조화) · `qa/report_and_hold_strings.md` (번역용 표) · 스크립트 `scripts/extract_report_strings.py`.
- **`report_hold.html` 12건**: `hold.title` 「팔자결 · 한 권씩 확인 중」 · `hold.h1` 「지금 한 권씩 확인 중입니다」 · `hold.notice` `{notice}` · `hold.p1` · `hold.contact` · `hold.meta.product/amount/order_id` · `hold.btn.home` · `hold.foot.biz1/biz2` 등. `{notice}` 에 들어가는 서버 상수 2종(`PENDING_REVIEW_NOTICE` app.py:254 · `CITY_HOLD_NOTICE` app.py:269)도 수록.
- **`report.html` 82건**: 정적 38(제목·주문 카드·버튼·환불 카드·무료 재생성·하단 고지) + JS 동적 44(상태별 제목/본문/버튼 · 결제수단 라벨 · confirm · errBox 문구). 각 항목에 key · 한국어 · **자리표시자** · 위치(파일:줄) · 맥락.
- 보조: `#errBox` 에 찍히는 서버 API 오류 문구(retry/refund/regenerate) 표.
- **빠짐 검사**: 템플릿 한글 조각 hold 11/11 · report 88/88 → 표에 안 걸린 조각 **0**.
- 번역 전 메모: 두 템플릿 모두 언어 분기 없음(`lang="ko"` 고정) · 금액 「원」·날짜 ko-KR 서식 · 사업자 정보 표기는 형준님 확인 대기.

---

## 3. 개인정보 사실 4건 — 코드·iwinv 읽기 전용 실측 (`qa/privacy_facts_verification.md`)
| # | 문구(클로드 초안) | 판정 | 핵심 근거 |
|---|---|---|---|
| 1 | 결제 전 입력은 24시간 뒤 자동 삭제 | **참** (삭제 1시간 주기 → 최대 ~1h 지연) | `db.py:805/817` TTL 24h · `db.py:889-898` DELETE · `maintenance.py:251-268/290-300` 1시간 worker · 라이브 journald `purged N expired draft codes` 반복(12-26 20:41 20건·12-27 08:33·12:33) · 14:27 draft_codes 6행(만료 2건은 14:23 만료→다음 tick) · 결제 전 orders 행 없음(웹훅에서만 생성) |
| 2 | 30일 뒤 링크 닫힐 때 풀이·생일 삭제 / **이메일도?** | **부분참** | 코드: `maintenance.py:58-79`·`db.py:639-674` mark_purged(birth_json·customer_name·screen_json·pdf·**email_to=NULL**)·`app.py:232-243` 410. **라이브 실집행 0건**(orders 9 전부 purged_at NULL, 최초 주문 12-23 → 첫 파기 2027-01-22). **이메일 잔존**: ① Gmail 보낸편지함 ② 일일 백업 `checkout-YYYYMMDD.db`(최근 14개, 12-27 스냅샷 8/8 에 email_to) → 파기 후 최대 ~14일 더 ③ `events.detail_json`(pdf_ready 머리글에 고객 이름 1건, 이메일은 0) ④ nginx access.log 14일(토큰·IP) ⑤ payment_stats_log(비가역 해시, 이메일 없음) ⑥ `refund_reason` 등 자유문 컬럼 미삭제 |
| 3 | 로그인 안 하면 쿠키 안 씀 | **참** | 라이브 Playwright: 3단계 모두 cookies [] · document.cookie '' · Set-Cookie 0/80요청 · 7엔드포인트 Set-Cookie 0 (`qa/live_cookie_headers.json`) · `kakao_auth.py:519/545` 로그인 시에만 · Flask session 미사용 · evjs 는 `credentials:"omit"` + sessionStorage 단계 플래그 · `/ev` nginx 204(쿠키 0). ※ 대신 nginx IP 로그(14일)·sessionStorage 단계 측정은 있음(광고 추적 쿠키·픽셀 0) |
| 4 | 무료 화면 생일은 서버로 안 감 | **참** | 라이브 실측: 신년 무료 1990-06-15 → #nyGo → 결과 1,751자, 요청은 `/ev?s=hq·hqr` 뿐 · 생일 포함 요청 **0/80** (`qa/live_privacy_probe.json`) · 코드: fetch 5곳뿐(i18n 정적·`/api/drafts` 결제버튼 클릭 시만·`/continue` from990·`/ev`) · XHR·sendBeacon 0. ※ 결제 버튼 누르면 `/api/drafts` 로 전송(=사실 1) |

- 클로드가 문구를 다듬을 때 참고할 제안(정확히 하려면): ①「24시간이 지나면 자동으로 지웁니다(최대 1시간 이내)」 ②「주문 기록에서 지웁니다. 메일 발송 사본은 Gmail에, 백업 사본은 최대 14일 남습니다」 — 또는 백업 스냅샷 제외/events 파기 작업을 별도로. ③「쿠키는 쓰지 않습니다(접속 기록·브라우저 저장으로 방문 수를 셉니다)」.

---

## 4. 14:06 약속 — 12/27 14:27 KST 실측 (`qa/funnel_1227_1427.json`)
> 원천: iwinv `/var/log/nginx/access.log`(00:00~**14:25:53**) + `checkout.db` 스냅샷(14:27) — 대시보드 10:53 과 같은 클린 필터(봇 UA · 팀/QA IP · SYN 4 · 09:47 QA 클러스터 6 · UTM 없는 데스크톱 제외).

- **오늘 클린 유입**: **170명 · 186 PV** (랜딩 200 662 = 봇 337 · 팀/QA 63 · SYN 4 · QA947 6 · 기타 데스크톱 66 제외).
  - 버킷: A 형준님 Meta(120253*) 52명/58PV · B 클로드 Meta(ny_2027*) 40/43 · **L `love_talk_1227` 56/58** · O 오가닉 23/27.
  - 시간대: 09시 16명 · 11시 39명 · 12시 23명 · 13시 19명 · 14시(14:25까지) 2명.
- **`love_talk_1227` 퍼널 (도착 11:24:28 ~ 14:19:31)**:
  | 단계 | 도달(UV) | 비고 |
  |---|---:|---|
  | 도착(arrive/랜딩) | **56명** (58 PV) | 11:24 첫 유입 |
  | 입력 시작(hq) | 17 | |
  | 무료 결과(hqr) | 13 | |
  | **가격 화면(price)** | **0** | #nyBuy/#buy 가 화면 50% 노출된 사람 **0명** |
  | 결제 클릭(pay_click) | 0 | |
  | 결제 | 0 | |
  → **가격 화면 도달 수 0명** — 도착 56명 중 13명이 무료 결과까지 봤지만 가격 섹션까지 내려간 사람이 없다.
- **오늘 전체 퍼널(ev 클린 168 IP·335 이벤트)**: arrive 167명/175 → hq 69/71 → hqr 62/63 → price 24 → **pay_click 2**(09:31:26 A_형준Meta → 09:36:33 결제 **#17** 990원 연애 · 11:08:39 B_클로드Meta → 결제 0) → **결제 1**.
- 참고: 11:08:39 B(클로드 Meta) pay_click 1건은 결제로 이어지지 않음. 오늘 결제 #17 은 09:36:33 `topic_990` 990원(네이버페이) — 유입은 120253044291820190(형준님 Meta) 유력 추정(앞 보고와 동일 기준).
- 14:17 라이브에 bundle v3(index 697f7486)·latpeed 2cb64435 가 반영됨(다른 작업 — 우리 작업은 라이브 무변경). 우리 v3.2 빌드 원본도 같은 `index_bundle_v3.html` 697f7486.

---

## 5. 산출물 (`work/paljagyeol/overseas-server-v3-2026-12-27/` · qa `qa/overseas_server_v3/`)
| 경로 | 내용 |
|---|---|
| `out/checkout/` · `patch/` | v3 서버 사본 · 바뀐 3파일(`delivery.py`·`templates/refund.html`·`i18n/mail_refund_ja_en.json`) · `DIFF_vs_v2.patch`(71줄) · `DIFF_vs_v1.patch`(578줄) · `out/site/refund.ja/en.html` |
| `build/` | `v32_ja.html`·`v32_en.html` · `v31_*`(비교) · `index.live_697f7486_bundle_v3.html`(라이브 원본) · `index.live_a03f802e.html` |
| `scripts/` | `test_overseas_server_v3.py` · `render_virtual_order.py` · `ko_regression_v2.py` · `capture_390.py` · `qa_v3_assets.py` · `build_site_refund.py` · `extract_report_strings.py` · `probe_live_privacy.py` · `measure_funnel_1427.py` |
| `qa/` | `unit_tests.json`(96/0) · `render_checks.json` · `v3_checks.json` · `captures_manifest.json` · `v3_captures_manifest.json` · `patch_manifest_v3.json` · `site_refund_manifest.json` · `report_and_hold_strings.json/.md` · `privacy_facts_verification.json/.md` · `funnel_1227_1427.json` · `live_privacy_probe.json` · `live_cookie_headers.json` · `renders/` · `captures/`(28장) |

## 6. 남은 것·범위 밖
- 클로드 회신 대기: 문구 4건 중 ② 문장(백업·Gmail 잔존 관련)을 어떻게 적을지 · 백업/events 파기 정책 변경 여부(코드 변경 필요).
- 해외 서버 패치는 여전히 사본(v1+v2+v3) — 라이브 checkout(app 39418ff9)은 아직 v0. 배포는 별도.
- `report.html`·`report_hold.html` 은 아직 lang 분기 없음 — 클로드 번역이 오면 붙일 자리(문구표의 key 그대로).
- 14:06 실측의 `love_talk_1227` 가격 도달 0은 14:25:53 기준 — 이후 유입은 다음 측정 때.
