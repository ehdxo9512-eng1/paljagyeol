# 🌏 2027 신년 JA/EN 통합 검증 & 해외결제 풀 자동화 준비 — REPORT

> 2026-12-27 KST · 피클 · **라이브 무변경(사본·QA만)** · 기준 라이브 `index.html` **`a03f802ea66ab59f02abb7bdccf7c2d3`** (10:55:33 KST iwinv 실측, 09:38 이후 동일)
> 입력: Claude 10:26 `newyear_lang.zip`(v1) + **10:46 `newyear_lang_v2.zip`(v2, md5 `d97d6009ba16db5f63bd6884e6ef1dd1` ✓)** — 스티어링대로 **v2 기준**으로 교체 검증
> 작업 폴더: `work/paljagyeol/ny-lang-2026-12-27/` · QA 푸시: **`qa/ny_lang_prep/`**

## 한눈에 (형준님 지시 4건 + 스티어링 2건)

| # | 항목 | 결과 |
|---|---|---|
| 1 | `newyear_lang_v2.zip` 빌드·검증 · 뮤즈 8건 체크표 · 390px 캡처 | ✅ v2 빌드 성공(라이브 `a03f802e` 기준) · **8건 중 7건 v2 반영 ✅ / ① EN 표지 `lantern_end` 교체만 미반영 ⚠️** · 표지 이미지 정상 로드(깨진 아이콘은 Claude PC 차단 때문, 실제 200 OK·810×1440) · 깨진 img 0 · 가로 넘침 0 → `CHECKLIST_8_FIXES.md` · `qa/ny_ja_390.png`·`ny_en_390.png`(+`_paid`·`_cover`·`_end`) |
| 2 | 출생 도시 타임존 실측 (Claude #2) | ⚠️ **우려가 맞음**: 브라우저 TZ 영향은 0(Date.UTC+Intl 명시 tz)인데, **신년 입력에 도시가 없어 기본 `#city=0(서울)`을 빌려 씀** → 뉴욕·도쿄 출생자 시각이 서울 기준으로 계산. 서버 `_newyear_birth_arg`도 `city` 버림 → `TIMEZONE_VERIFICATION.md` (실측: 입춘 경계 뉴욕 결과 다름, 23:30 도쿄 일주 辛→壬) |
| 3 | 남은 한국어 원문 추출 (Claude #4) | ✅ 이메일 제목·본문/HTML 36 · 만료 410 15 · refund.html 31 · 신년 화면 래퍼 6 · 재열람/404/보관중 5 · done.html 1 = **94항목** → `remaining_ko_strings.md` / `.json` |
| 4 | PayPal 체크리스트 현재 상태 | ✅ 완료(계정·USD/JPY·계좌 신청·stub selftest PASS) vs 남음(소액입금 2건 3~5일 · Live Client ID/Secret · 디지털 소액결제 요율 승인) → `PAYPAL_AUTOMATION_CHECKLIST.md` §A |
| S1 | 「한국사이트와 동일하게 전부 자동화」 아키텍처 | ✅ **KO 파이프라인 원본(10단계) → JA/EN 100% 복제 체크리스트 C0~C10** + **`lang: ko\|ja\|en` DB 컬럼 추가(필수)** + `paypal_routes_stub` ↔ `app.py`/`worker`/`delivery`/`pdfgen` 연동 포인트 → `PAYPAL_AUTOMATION_CHECKLIST.md` |
| S2 | JA/EN 전체 문장 화법·직역투 전수 스캔 | ✅ 사전 887×2 + 코드 리터럴 + 렌더 화면 전수 → **후보 48건(P1 10·P2 26·P3 12)** + 현지 화법 대안 → `lang_sweep.md` / `.json` |

---

## 1. `newyear_lang_v2.zip` 다운로드 · 빌드 검증

| 항목 | 값 |
|---|---|
| v1 `newyear_lang.zip` (메시지 `1586555901903642724`, 10:26) | 98,902B · md5 `858dd3f1c9dc49983e54af80d7c521b2` · 내부 `ny_ja.py aaaea26f…` `ny_en.py c63cbf16…` `newyear_ja.json 6012bd54…` `newyear_en.json eb4e2ee8…` |
| **v2 `newyear_lang_v2.zip`** (메시지 `1586560871071490089`, 10:46) | 98,974B · md5 **`d97d6009ba16db5f63bd6884e6ef1dd1`** (Claude 표기와 일치) · `ny_ja.py 278d0354…` `ny_en.py 74b8388f…` `newyear_ja.json 8ac13c4c…` `newyear_en.json c052e909…` · `build_ny_lang.py`·`test.py`는 v1과 동일 |
| v1→v2 diff | `ny_ja.py` 21줄 · `ny_en.py` 23줄 · `newyear_ja.json` 20줄 · `newyear_en.json` 55줄 = 뮤즈 8건 수정분 |
| 빌드 실행 | `python3 build_ny_lang.py index.html ja\|en out.html` (라이브 `a03f802e` 사본 대상) — "남은 한국어 글: 58" |
| 빌드 산출 | `out/index.v2_ja.html` md5 **`f8811e0856ffebc559345b1512ec9307`** · `out/index.v2_en.html` md5 **`ddb32a4bdf804b28480c3aafc2f3291b`** (v1: `3725c2e0…`/`f4c69649…`) |

- **남은 한국어 literal 58건(고유 49)**: 전부 ① 호출 0회인 `BAR.years()` 표(`W/W2/N/가장 강함/강함/보통`) ② `nyFreeLines`가 통째로 교체되어 안 쓰는 구 `NC` 수사 배열 ③ `newYear()`의 미사용 인자 `'2027년 정미(丁未)년'` → **렌더 `#nyRes` 안 한국어 0건 실측**(JA·EN 무료·유료). 목록 `qa/build_remaining_ko_literals.json`.
- **build_ny_lang 범위 밖(공통·Claude #1)**: 오버레이 상단 제목 `2027 신년 결`, 브랜드 `팔자결`, 시계 `오전/오후/시/분`·`1분 빼기/더하기` 는 v2에서도 한국어 — `openOv()`가 패치 구간(`…var ovCloseT=0;`) **뒤**에 있어 치환 대상 밖. 첫 화면 i18n 사전에서 처리(예정대로).

### Playwright 390×844 실측 (v2, 생일 1995-09-05 14:30 · 1995-03-15 14:30)
- **가로 넘침 0** (무료·유료, JA·EN: `scrollWidth 390 = clientWidth 390`, offscreen 요소 0)
- **표지 이미지 정상**: 무료 0장 · 유료 2장(`guide_cover.jpg` 표지, `lantern_end.jpg` 끝) 모두 로드 완료 **810×1440**, **깨진 img 0**. 라이브 `guide_cover.jpg` 200 OK(117,838B)·`lantern_end.jpg` 200 OK(170,774B) — Claude 스크린샷의 깨진 아이콘은 외부 이미지 URL이 막힌 클로드 PC 환경 때문이고 **실제 사이트에서는 정상**(표지 단독 캡처 `qa/ny_ja_390_cover.png`·`ny_en_390_cover.png`).
- **문구 실측**: v1→v2 렌더 카운트 — `分野ごとに一行ずつ` 0→1 · `いちばん明るい月` 0→1 · `A month to be careful` 0→2 · `slow you down` 0→3 · `Good month to keep going` 0→7 · `Your brightest month` 0→3 · `Help/Focus` 라벨 등. 전체 표 `CHECKLIST_8_FIXES.md` · 원본 `qa/qa_phrase_matrix*.json`.
- **pageerror 0**. 콘솔 404 몇 개는 QA 로컬 서버에 사이트 전역 파일(`mongsil_library.css` 등)이 없어서 생긴 것으로 제품 오류 아님.
- **서버 유료화면 추출 시뮬레이션(PASS)**: 라이브 `pdfgen.NEWYEAR_EXTRACT_JS`(+`NEWYEAR_CHECK_EXPECT`)를 **v2 JA/EN 사본에 그대로 실행** — Claude가 넘기는 한국어 시각 표기 `오후 2:30` 그대로, 버튼 클릭 → `two 2 · why 6 · steps 0 · rows 12 · flow 24 · bad false` **v1·v2 4/4 PASS** · 추출 html 한국어 **0자** · `undefined/NaN` 0 · `#nyErr` 없음 · html 30,321(JA)/40,885(EN)자 · css 17,798/18,223자 → **`pdfgen._screen_newyear` 가 번역 사본을 그대로 먹일 수 있음** (단, `SITE_INDEX_PATH`·`city` 는 아래 §5-C5 수정 필요).

### ① EN 표지 교체(미반영) 제안 패치 — 테스트 완료
v2 `ny_en.py`에 `guide_cover`/`lantern_end` 언급 0건. 빌드 사본에서 `o.img+'guide_cover.jpg" alt=""><figcaption><small>2027 · 丁未` → `o.img+'lantern_end.jpg" alt=""><figcaption><small>2027 · 丁未` 1곳 치환 → `out/index.v2_en_coverfix.html` (`e74e88093410b25eac45cd846f4cb0e4`): `lantern_end.jpg` 로드 810×1440·broken 0, 캡처 **`qa/ny_en_390_cover_fixed_proposal.png`**. JA는 `guide_cover.jpg` 유지(요청대로) 정상.

---

## 2. 출생 도시 타임존 실측 (Claude 질문 #2) → `TIMEZONE_VERIFICATION.md`

- 계산: `nyGo()` → `chartOf` → `withBirth`(메인 폼 숨은 `#city`/`#xp` 빌려 `k()`) → `MJ_chart`: `utc=MJ_toUTC(y,m,d,h,mi,tz)`= `Date.UTC − MJ_tz(tz,ms)`(`Intl.DateTimeFormat` **명시 tz**), `loc=utc+lon*24e4`(경도 평균태양시). → **브라우저 타임존 미사용**.
- 실측: 브라우저 TZ `Asia/Seoul`·`Asia/Tokyo`·`America/New_York`·`Europe/London` → 같은 생일 **결과 글자수·머리말 4/4 동일**.
- **문제**: `renderNewYear()` HTML에 도시 입력 0개 · 로드 직후 `#city=0(서울, Asia/Seoul, 126.98)`·`#xp=""` → **뉴욕·도쿄 출생자도 서울 시각으로 계산**. 실측 대조: 입춘 경계 1990-02-04 00:30 → 뉴욕 지정 시 paid 달라짐(JA 9298→9278, EN 20116→20026) · 1990-06-15 23:30 → 도쿄 지정 시 일간 辛→壬 (paid 9219→9359). 서버 `_newyear_birth_arg`도 city 누락 → 같은 구멍.
- 고칠 곳: 신년 입력에 도시(73개 표, 메인 폼과 동일) · `chartOf/withBirth`에 city 인자 · `/api/drafts` city 필수 전송(이미 `parse_draft_input`이 받음) · `_newyear_birth_arg`+`NEWYEAR_EXTRACT_JS`에서 `#xp` 선택(미매칭 시 조용히 서울 금지).

---

## 3. 남은 한국어 원문 (Claude 질문 #4) → `remaining_ko/remaining_ko_strings.md`·`.json`

라이브 실측(10:55 KST)에서 추출 · **94항목** (각 행: ID · 위치(파일·함수·CSS/태그) · 한국어 원문 · `{변수}` · 비고):
- **이메일 36** — `delivery._subject/build_message` 제목 3종(newyear/topic_990/PDF) · 주제 라벨 6 · `[팔자결]`·인사·lead·상품/금액(**`{amount}원` → ¥/$ 분기 필요**) · 화면/PDF 본문 bullet · 링크 라벨 · 면책·문의 · HTML 템플릿(브랜드·버튼 `결과 바로 보기`/`PDF 바로 내려받기`·30일 안내) · `config.PRODUCTS.newyear_990.name`.
- **만료 410 / 「지난 링크」 15** — `report_expired.html`(title·brand·h1·p1 `{retention_days}` 30일·p1b 파기 안내·p2 PDF 소장·문의·새로 주문하기) + `app.py` 인라인 410/`REPORT_EXPIRED`·`ORDER_REFUNDED` 메시지 6.
- **환불 31** — `refund.html` 전체(h1·상단 링크·h2 9개·문단 14·사업자 정보 li 5·적용일·약관/개인정보 링크).
- **주변 화면 12** — `newyear_screen.html` 래퍼 5(제목·`2027 신년 결`·footer 2·`<html lang>`) · `screen.html` NAME `님` 접미 1 · `report_404` 4 · `report.html`·`report_hold.html` 가시문 2 · **`done.html` 전체 가시문 1**(PayPal 캡처 후 착지 페이지 — 현재 래피드 '풀이 번호' 기준 문구라 PayPal 흐름과 맞는지 확인 필요) · 기타 메모 2(terms/privacy 미번역, PRODUCT_NAMES 초안).

---

## 4. PayPal 연동 체크리스트 현재 상태 (+ 풀 자동화 아키텍처) → `PAYPAL_AUTOMATION_CHECKLIST.md`

- **완료**: Business 계정 개설 · USD+JPY 통화 · 국민은행 `•••• 8667` 연결 신청 · `paypal_routes_stub.py` selftest **ALL PASS**(검수 1~7, 가격표 ¥300/$1.99·¥680/$4.99·¥1,800/$12.99·¥3,480/$24.99) · 버튼 스펙/ env 예시 / SQL 초안.
- **남음**: 소액입금 2건 확인(3~5일) · **Live Client ID/Secret** 발급 → env·vault 주입 · **디지털 상품 소액결제 요율 승인**(5.50%+¥7/$0.05) · (권장) 업종 서면 문의 회신 · Webhook 등록(`https://api.paljagyeol.com/api/paypal/webhook`) → Webhook ID · APM OFF 확인.
- **코드 상태**: 라이브 `checkout/`에 `paypal.py` 없음 · `register_paypal_routes` 스텁 · `handle_webhook_event` DB 반영부 주석 · SQL 미실행.
- **스티어링 답(핵심)**: KO 자동화 10단계(`/api/drafts → create_order_from_draft → _enqueue_if_needed → worker._process_screen → _screen_newyear → complete_screen → delivery.deliver → mailer → /report/<token>/screen → is_expired 30일 410 + purge → refund`)를 **그대로 재사용**하고 ① PayPal 입구(`/api/paypal/orders`·`capture`·`webhook`) ② **`orders.lang` / `draft_codes.lang`(+`email`) / `payment_stats_log.lang` 컬럼 추가(필수)** ③ 초안에 `lang`·손님이 적은 `email`·`city` ④ 메일/화면/재열람/410/환불 언어 분기 ⑤ `SITE_INDEX_PATH`→`site_index_path_for(lang)`·`_newyear_birth_arg`에 city ⑥ `db.mark_purged`에 `payer_email=NULL` ⑦ PayPal 환불 API(`/v2/payments/captures/{id}/refund`) 추가 — C0~C10 체크리스트·연동 포인트·환경변수·배포 순서·E2E 항목까지 문서에 명시.

---

## 5. JA/EN 화법·직역투 전수 스캔 (스티어링 2) → `lang_sweep/lang_sweep.md`·`.json`

- 전수 범위: `newyear_ja.json`·`newyear_en.json` 각 887키 + `ny_ja.py`·`ny_en.py` 코드 리터럴 전체 + 390×844 무료·유료 렌더 화면(샘플 2생일: 辛·乙 일간) → **후보 48건(P1 10 · P2 26 · P3 12)**, 항목마다 `한국어 원문 · 현재 JA/EN · 문제 · 현지 화법 대안 · 이유`.
- **P1 예시**: EN 차트 라벨 `rest` 소문자(`쉼→rest`) · EN `The lower character`/JA `下の文字の力`(地支 오역 → `The month branch`/`月支（げっし）の力`) · EN `energy that digs deep`(헤드라인 3회 → `Deep-diving insight`) · `energy that resembles you but competes with you`→`Rival energy` · `stronger words and expression`→`Sharper words and self-expression` · JA 六合 `対（六合）`→`六合（りくごう）` · `三合の二文字で出会い`→`三合（さんごう）の関係` · JA `この時に始めます`×5 / `この日に…ます`×6 → `この時期に…ましょう`·`この日に…ましょう`.
- **전반**: JA です・ます/だ 혼용 0(887 중 오탐 1 제외) · EN `you` 시점 일관 · 무서운 십성 이름(Seven Killings 등) 0 · 렌더 DOM 한국어 잔존 0 — 품질 양호. 뮤즈 8건은 이미 v2 반영분이라 표에서 제외.

---

## 6. 산출물 · 검증

| 파일 (`qa/ny_lang_prep/` 기준) | 내용 |
|---|---|
| `REPORT.md` | 본 문서 |
| `CHECKLIST_8_FIXES.md` | 뮤즈 8건 v1/v2 체크표 + 근거(사전·코드·렌더) + EN 표지 제안 패치 |
| `TIMEZONE_VERIFICATION.md` | 타임존 코드·실측·수정 지점 |
| `remaining_ko/remaining_ko_strings.md` · `.json` | 남은 한국어 원문 94항목 |
| `PAYPAL_AUTOMATION_CHECKLIST.md` | PayPal 현황 + KO 자동화 원본 + JA/EN 풀 자동화 C0~C10 + `lang` SQL |
| `lang_sweep/lang_sweep.md` · `.json` | 화법·직역투 후보 48건 + 대안 |
| `captures/ny_ja_390.png` `ny_en_390.png` | 무료 화면 390×844 |
| `captures/ny_ja_390_paid.png` `ny_en_390_paid.png` | 유료(표지 포함) 390×844 |
| `captures/ny_ja_390_cover.png` `ny_en_390_cover.png` `..._end.png` | 표지·끝(등불) 단독 |
| `captures/ny_en_390_cover_fixed_proposal.png` | EN `lantern_end` 교체 제안 패치 결과 |
| `qa/qa_ny_lang_result.json` · `qa_phrase_matrix*.json` · `qa_ny_paid_shots.json` · `build_remaining_ko_literals.json` · 로그 3 | 모든 실측 원본 |
| `scripts/*.py` | 재현 스크립트(fetch_inputs · qa_ny_lang · qa_ny_paid_shots · qa_phrase_matrix(_b) · qa_coverfix · make_remaining_ko · make_lang_sweep · fetch_live_ro) |
| `inputs_meta.json` | v1/v2 첨부 메타·md5 |

**검증 방법**: 모든 문자열 주장은 ① zip 내부 파일 diff ② 빌드 산출 grep ③ Playwright 렌더 DOM #nyRes 텍스트 카운트 ④ 라이브 파일 실측 md5(10:55 KST)로 교차 확인. 라이브 파일·DB·`.env` 는 아무것도 바꾸지 않았음(서버 접근은 sftp `get`·`md5sum`·`ls` 읽기만).

## 7. 미검증 / 남은 것 (클로드·뮤즈 확인 요청)
- **EN 표지 `lantern_end` 교체**: zip에는 미반영 — Claude가 `ny_en.py`에 1줄 치환 추가 필요(§1 제안 패치 테스트본 있음).
- **도시 타임존 수정**은 클로드/피클 사본 작업(이번엔 실측·설계까지). 신년 입력 UI에 도시 칸 추가가 전제.
- **원어민 감수**: 뮤즈 판정대로 미검증(화법 후보표는 AI 스캔+대안 수준).
- **PayPal**: 계정·승인 대기 항목(소액입금·Live 키·요율 승인) 외, 환불 API·매핑 테이블·`lang` 마이그레이션은 승인 후 구현.
- **terms.html / privacy.html**은 이번 추출 범위 밖(별도 번역 필요).
- 로컬 QA의 콘솔 404(사이트 전역 css/js 미보유)는 제품 오류 아님.
