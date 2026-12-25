# ☁️ 팔자결 · 카카오 로그인 · 내 풀이 보관함 · 하단 탭바(몽실) — 사본 (2026-12-26)

> **상태: 로컬 사본만 · 라이브 무변경 · 형준님 최종 확인 대기**
> 실운영 서버(`49.247.211.241`) · `/opt/paljagyeol/` · `/var/www/paljagyeol/` · 실운영 `checkout.db` · `main` 브랜치 · ALLOW/HOLD 는 **하나도 건드리지 않았다.**
> 키 4종(`KAKAO_REST_API_KEY` · `KAKAO_JS_KEY` · `KAKAO_CLIENT_SECRET` · `KAKAO_ADMIN_KEY`)의 값은 어디에도 없다(코드는 `os.environ.get(...)` 이름만 사용 — 평문 0건).

- 사본 루트: `/workspace/work/paljagyeol/kakao-login-2026-12-26-staging/`
- 설계 기준: `/workspace/work/paljagyeol/kakao-login-2026-12-25/INTEGRATION_PLAN.md` · `bottomsheet_login_390_v4.png` · `tabbar_library_390.png`
- 원본 `index_v15.html`(deep-v26-staging, md5 `37d05207…`) **무변경** — 복사본 `frontend/index_v15_kakao_staging.html` 에만 오버레이를 끼워 넣었다.
- E2E 결과: **143 / 143 PASS · FAIL 0** (`e2e/results.json`)

---

## 1. 산출물 지도

```
kakao-login-2026-12-26-staging/
├── README.md                         ← 이 문서 (배포 전 체크리스트 · 롤백 · 한계)
├── backend/
│   ├── checkout/                     ← 기존 checkout-server 사본 + 새 모듈
│   │   ├── kakao_auth.py             ← NEW: /api/auth/kakao/* · /api/auth/me · logout · unlink · profile/birth
│   │   ├── library_api.py            ← NEW: /api/library · claim · free · <id> · hide
│   │   ├── kakao_schema.py           ← NEW: users · sessions · order_owners · user_birth_profiles (IF NOT EXISTS)
│   │   ├── app.py                    ← CORS 1곳만 수정(PUT/DELETE + Allow-Credentials) — 나머지 원본 그대로
│   │   ├── config.py · latpeed.py · pdfgen.py  ← 라이브 참조본(2026-12-26 07:48 스냅샷)과 동일하게 맞춤
│   │   └── db.py · worker.py · …     ← 기존 사본 그대로(무수정)
│   ├── migrate_kakao_schema.py       ← 별도 마이그레이션 스크립트(멱등 · 기존 테이블 지문 비교)
│   ├── migrations/2026-12-26_kakao_login.sql   ← 같은 SQL(DBA 검토용)
│   ├── staging_server.py             ← 로컬 전용 실행기 (기존 create_app() + 새 블루프린트 + /staging 정적)
│   ├── .env.example                  ← 새 환경변수 이름만 추가(값 없음)
│   └── requirements.txt · server.py  ← 기존 사본
├── frontend/
│   ├── index_v15_kakao_staging.html  ← index_v15.html 사본 + 몽실 오버레이 + defer 스크립트 (md5 fdf0f8c3…)
│   ├── mongsil_overlay.html          ← 탭바 · 인기 · 보관함 · 마이 · 로그인 시트 · 보호 안내 시트 마크업
│   ├── mongsil_library.css           ← pj- 접두사만 (기존 스타일 무충돌)
│   ├── mongsil_library.js            ← 로그인 시트 · 탭 라우팅 · 보관함 · claim · 출생정보 저장/자동입력
│   ├── assets/mongsil/cloud_dosa_transparent.png  ← 마스코트 '몽실' (투명 누끼)
│   ├── fonts/ (고운바탕 · 나눔스퀘어라운드) · img/ (v14 기준 94장 + pic_relation2.webp)
│   └── privacy.html · terms.html · refund.html   ← pages-repo 사본(수정 안 함)
├── scripts/build_staging_html.py     ← index_v15.html → staging html 재생성(멱등)
└── e2e/
    ├── run_e2e.py                    ← API 검증 + Playwright 360·390·430 + 캡처
    ├── results.json                  ← 143/143 PASS 상세
    └── captures/{360,390,430}/*.png  ← 폭별 캡처
```

### 390px 대표 캡처 (사용자에게 보여 줄 2~3장)
| 용도 | 파일 |
|---|---|
| 몽실 카카오 로그인 바텀시트 | `e2e/captures/390/390_login_sheet.png` |
| 로그인 후 보관함(샘플 리포트 3장 · 기간 만료 카드 포함) | `e2e/captures/390/390_library_loggedin.png` |
| 마이 — 출생 정보(자동 입력용) · 내 정보 보호 안내 | `e2e/captures/390/390_my_loggedin.png` |
| (참고) 저장된 출생 정보로 첫 무료 풀이 폼 자동 채우기 | `e2e/captures/390/390_home_autofill.png` |
| (참고) 비로그인 보관함 · 개인정보 보호 방식 시트 | `e2e/captures/390/390_library_guest.png` · `390_privacy_sheet.png` |

전체 캡처(360·390·430 각 8~9장): `e2e/captures/<폭>/<폭>_{tabbar_home, library_guest, login_sheet, library_loggedin, library_claim_ok, my_loggedin, my_guest, home_autofill}.png` + `390_privacy_sheet.png`

---

## 2. 무엇이 들어갔나 (형준님 승인 + 추가 요청 반영)

### 2.1 백엔드 — `checkout/kakao_auth.py`
| Method · Path | 설명 |
|---|---|
| `GET /api/auth/kakao/login?next=` | state(무작위+HMAC 서명·10분 만료) 쿠키(`pj_oauth_state`, HttpOnly·SameSite=Lax·Path=/api/auth/kakao·Max-Age=600) → 카카오 인가 화면 302. `KAKAO_MOCK=1`이면 로컬 모의 동의 화면으로. `next`는 같은 사이트 경로만(`//`·`http`·`\` 차단 → `/?tab=library`) |
| `GET /api/auth/kakao/callback` | state 쿠키·쿼리 대조·만료 확인(불일치 400 `INVALID_STATE`) → 토큰 교환(`client_secret` 포함·8초 타임아웃) → `/v2/user/me` → 회원 upsert → 세션 생성 → `pj_session` 쿠키(HttpOnly·SameSite=Lax·Path=/·Max-Age=2592000·운영 Secure) → `next`로 302. **토큰은 저장하지 않는다** |
| `GET /api/auth/me` | `{loggedIn, user:{id, nickname, profileImage, createdAt}}` · `Cache-Control: no-store` · 로그인 안 했으면 `{loggedIn:false}` |
| `POST /api/auth/logout` | 세션 행 삭제 + 쿠키 만료 (Origin 확인) |
| `POST /api/auth/unlink` | 카카오 unlink(어드민 키) → `sessions`·`order_owners`·`user_birth_profiles`·`users` 즉시 삭제 |
| `GET/PUT/DELETE /api/auth/profile/birth` | **출생 정보 계정 저장 + 자동 입력** (로그인 본인만) — `birthName`(선택)·`birthDate`·`isLunar`·`isLeap`·`birthTime`(모름 허용)·`timeUnknown`·`gender`·`birthCity`. DELETE는 즉시 파기 |
| `GET /api/auth/kakao/mock-authorize` | 로컬 테스트 전용(`KAKAO_MOCK=1`만, 운영 404) — 동의/사진 거부 선택 |

- 동의항목: 닉네임(필수) + 프로필 사진(선택 → 없으면 NULL). **이메일은 비즈앱 전이라 받지 않는다**(컬럼만 준비). `account_email` 미수집.
- 세션 토큰은 원문 저장 0 — `sessions.token_hash = SHA-256(쿠키 원문)`. UA도 해시 앞 16자만.
- `KAKAO_LOGIN_ENABLED` 기본 0 → 라우트 404(배포 스위치). `KAKAO_MOCK=1`은 로컬 전용.
- 키 읽기: `os.environ.get("KAKAO_REST_API_KEY")` 등 **이름만**. 로그에는 사유 코드·user_id만(닉네임·사진·이메일·토큰 0).

### 2.2 백엔드 — `checkout/library_api.py`
| Method · Path | 설명 |
|---|---|
| `GET /api/library` | 내 풀이 목록(로그인 필요 → 401 `LOGIN_REQUIRED`). 카드: `id·kind·title·topic·topicLabel·productId·amount·deliverable·pagesLabel·savedAt·lastOpenedAt·openable·reason·claimMethod·openPath·pdfPath`. 만료·파기·환불·생성 중은 `openable:false` + `reason` |
| `POST /api/library/claim` | 비회원 주문을 현재 로그인 계정에 귀속. ① `{codes:[8자리…≤20]}` / `{code}` ② `{orderNo}`(=주문번호 `orderId`=payment_id 또는 order_token) ③ `{email, name, birth}` — **이메일은 이름+생년월일 일치(본인 확인 최소 가드, 없으면 400 `CLAIM_VERIFY_REQUIRED`)**. 없는 번호 404 `CLAIM_NOT_FOUND`, 다른 계정 소유 409 `CLAIMED_BY_OTHER`, 같은 계정 재호출 `alreadyOwned:true`. IP당 분당 60회 제한 |
| `POST /api/library/free` | 무료 풀이 요약 스냅샷 저장(최소) |
| `POST /api/library/<id>/hide` | 보관함에서 지우기(숨김 — 주문·PDF 링크는 그대로) |
| `GET /api/library/<id>` | 항목 하나 + 열기 경로 (만료 410 `REPORT_EXPIRED`) |
- 기존 `orders`·`draft_codes` **읽기만** — 스키마·데이터 변경 0. 기존 비로그인 조회(`/api/latpeed/lookup`·`/api/orders/lookup`)·결제·PDF 경로는 그대로.
- 응답에 개인정보 없음(제목·가격·날짜만).

### 2.3 DB — 새 테이블 4개만 (기존 테이블 무변경)
`users` · `sessions` · `order_owners` · `user_birth_profiles` — 전부 `CREATE TABLE IF NOT EXISTS`.
`migrate_kakao_schema.py --db <checkout.db> [--dry-run]` → 실행 전후 기존 7개 테이블(orders 등) 컬럼 지문 비교 `keepTablesUnchanged:true` 확인. 멱등(재실행 `created:[]`).
→ 라이브 `orders` 컬럼 수 62개 그대로(신규 컬럼 0). **ALTER/DROP/UPDATE 없음.**

### 2.4 프론트엔드 (사본 `index_v15_kakao_staging.html` + `mongsil_library.{css,js}`)
- **하단 탭바 4칸**: `홈 · 인기 · 보관함 · 마이` — 64px+안전영역, 금빛 활성 인디케이터, `aria-current="page"`. 결제 막대(`#paydock.on`)·오버레이(`#ov.open`)·첫 초롱(`#gate`)·랜딩 CTA(`#dock.on`)가 뜨면 자동으로 내려감(`:has`). 360·390·430 한 줄 정렬·가로 넘침 0.
- **몽실 로그인 바텀시트 `#loginSheet`** — `팔자결 서재` v4 레이아웃 계승, 마스코트 `구름 도사 꼬마 몽실`(`cloud_dosa_transparent.png`, alt="몽실").
  - 안심 문구: `닉네임·프로필 사진만 써요. 비밀번호·전화번호·결제 정보는 받지 않아요.` + `광고나 글 게시 권한은 없어요.`
  - `개인정보 보호 방식 보기` → 4항목 보호 안내 시트(`#privacySheet`) 오픈
  - `카카오로 시작하기` → `/api/auth/kakao/login?next=현재경로` · `지금은 괜찮아요`/×/배경/ESC → 닫힘(+7일 쿨다운)
- **보관함 `#pjLibView`** — 비로그인: 로그인 유도 바 + 필수 한 줄 `비회원은 30일 보관, 카카오로 로그인하면 기기를 바꿔도 평생 보관돼요.` + 이 기기 목록(localStorage `pj_guest_library`) + `이 기기에 저장됨`. 로그인: `GET /api/library` 카드(제목·태그·가격·PDF 쪽수·날짜·`기간 만료` 표시) + 필터 칩(전체·화면·PDF·무료) + **예전 주문 연결(claim) 폼**(풀이번호/주문번호 · 이메일+이름+생년월일). 로그인 직후 `pj_guest_library`의 8자리 번호는 자동 claim.
- **마이 `#pjMyView`** — 프로필·로그아웃·카카오 연결 끊기 · **내 출생 정보(자동 입력용)** 카드(저장/수정/지우기) · **내 정보 보호 안내** 카드(4항목) · 약관/개인정보/환불/문의.
- **출생 정보 자동 입력(Auto-Prefill)** — 로그인 + 저장된 출생 정보가 있으면:
  - 첫 무료 풀이 폼(`#xy/#xm/#xd/#xc/#xk/#xu/#xs/#xp/#xpq/#xti/#xn`)을 비어 있을 때 자동으로 채움(이미 적은 값은 덮지 않음)
  - 주제 버튼(재물·인연·연애·일·임신)을 눌러 폼이 비워져도 다시 채움(페이지 `Rst()`가 지우는 이름·성별까지)
  - 2027 신년 결 오버레이(`#nyY/#nyM/#nyD/#nyTi/#nyCal/#nyLeap/#nyU`)·오늘의 운세(`#tdY/#tdM/#tdD`)도 채움
  - 로그인 + 출생 정보 없음 → 첫 무료 풀이 제출 버튼 위에 **`내 계정에 저장해 두고 다음엔 자동 입력하기`** 체크박스(기본 ON · 비로그인 미노출) / 보관함 이메일 claim 폼에도 같은 체크박스(성공 시 이름·생년월일 저장)
- **결과 하단** — `보관함에 담기` CTA(비로그인 → 시트, 로그인 → 풀이 번호 claim). 결제 막대 첫 등장 시 비로그인 한정 로그인 시트 1회(7일 쿨다운).
- **인기 `#pjPopularView`** — 2027 신년 결(`data-ovl="newyear"` 재사용) + 5갈래 타일(`#xtp` 해시 진입 재사용) + 무료 보기.
- 로그인은 **선택** — 비로그인 결제·무료 풀이·기존 조회 경로 변경 0. 로그인 시트는 결과 하단 CTA·결제 전·보관함 저장 시에만.

---

## 3. E2E 검증 결과 — 143 / 143 PASS

실행(로컬 전용 · `KAKAO_MOCK=1` 모의 OAuth · 외부 카카오 서버 호출 0):

```bash
cd /workspace/work/paljagyeol/kakao-login-2026-12-26-staging
LD_LIBRARY_PATH=/workspace/.localroot/usr/lib/x86_64-linux-gnu python3 e2e/run_e2e.py
# → e2e/results.json · e2e/captures/{360,390,430}/*.png
```

| 구분 | 내용 (전부 PASS) |
|---|---|
| A 인증 없음 | me 200 loggedIn=false(no-store) · library 401 · profile/birth 401 · claim 401 |
| B state·next | state 쿠키 플래그 · state 불일치/만료 400 · `next=https://evil.com`·`//evil.com` → 기본값만 302 |
| C 로그인 | 모의 동의 200 → 콜백 302 · `pj_session` HttpOnly·SameSite=Lax·Path=/·Max-Age=2592000 · DB엔 SHA-256 해시만 · 닉네임·사진 저장·이메일 NULL · 사진 거부(noimg) 로그인 OK |
| D 보관함·claim | 빈 목록 · 풀이 번호 claim(카드 제목·금액·PDF·openPath) · 재claim alreadyOwned · 없는 번호 404 · 형식 오류 400 · 주문번호 claim(신년 2,990 화면) · 이메일 가드(이름·생년월일 없음 400) · 틀린 생년월일 404 · 이메일 일치 claim(만료 카드 expired) · 3건 카운트 · 다른 계정 409 · hide · free 스냅샷 · Origin 위조 403 · CORS(PUT·Allow-Credentials) |
| E 출생 정보 | 조회 null → PUT 저장 → GET → `오후 2:30`→14:30 음력·윤달 수정 → 잘못된 날짜 400 → 성별 오류 400 → 계정 격리 → DELETE 즉시 삭제 |
| F 로그아웃·만료·unlink | 로그아웃 쿠키 만료·me false·library 401 · 만료 세션 401+정리 · unlink 시 회원·세션·출생정보 즉시 삭제 |
| G 보안·스키마 | 운영 기본 `Secure=1`(mock만 0) · 새 테이블 4개 · orders 신규 컬럼 0 · 로그에 닉네임·이메일·세션 토큰 0 |
| H Playwright 360·390·430 | ① 탭바 4칸·홈 활성·가로 넘침 0 → 보관함 비로그인 안내·기기 목록 2장 → ② 몽실 시트(이미지 로딩·안심 문구·보호 안내 링크, 390은 시트 4항목까지) → ③ 모의 카카오 로그인 → 보관함 자동 claim 2장(재물 19,800 PDF·신년 2,990 화면) → ④ 없는 번호 거절(카드 수 유지) → 이메일 claim 성공(기간 만료 카드) + 체크박스로 출생정보 저장 → ⑤ 마이 프로필·보호 안내 4항목·출생정보 저장 → ⑥ 새로고침 후 마이 복원 → 홈 자동 채우기(생년월일·시각·성별·도시·이름) → 주제(연애) 전환 후 재채우기 → 신년 오버레이 자동 채우기 → 출생정보 삭제 → 체크박스 재노출·자동채우기 중단 → 첫 무료 풀이 제출로 계정 저장 → ⑦ 로그아웃 → me false·library 401·비로그인 보관함 복귀 → 콘솔 JS 에러 0·pageerror 0·실패 요청 0 |

- 가로 넘침: 모든 화면·3폭에서 `scrollWidth == clientWidth`.
- 콘솔: JS 에러 0. 브라우저가 남기는 `Failed to load resource` 는 **의도된 검증 2건**(오입력 claim 404 · 로그아웃 후 401)뿐.
- 캡처는 2x DPR(360→720px, 390→780px, 430→860px) PNG.

---

## 4. 배포 전 체크리스트 (⚠️ 형준님 최종 승인 전에는 하나도 실행하지 않는다)

1. **백업**: `/opt/paljagyeol/checkout-server/data/checkout.db` → `sqlite3 … ".backup"` 또는 파일 복사, `/var/www/paljagyeol/index.html` · `/opt/paljagyeol/checkout-server/checkout/` 백업.
2. **DB 마이그레이션**: `python3 migrate_kakao_schema.py --db <checkout.db> --dry-run` → 확인 후 실행 → `keepTablesUnchanged: true` 확인. (새 테이블 4개만 생성 · orders 무변경 · 멱등)
3. **환경변수**(`/etc/paljagyeol/checkout-server.env`, root 600) — 값은 **금고(vault)에서만** 주입, 문서·로그·깃에 값 0:
   - `KAKAO_REST_API_KEY` · `KAKAO_CLIENT_SECRET` · `KAKAO_ADMIN_KEY` (금고 named secret)
   - `KAKAO_REDIRECT_URI=https://api.paljagyeol.com/api/auth/kakao/callback`
   - `SESSION_SECRET` (서버에서 만든 32바이트 이상 랜덤 — 금고에 `PALJAGYEOL_SESSION_SECRET` 등으로 보관)
   - `SESSION_TTL_DAYS=30` · `KAKAO_COOKIE_SECURE=1` · `KAKAO_LOGIN_ENABLED=0` (먼저 0으로 둔 채 배포)
   - `KAKAO_MOCK` 은 **운영에 넣지 않는다**.
4. **코드 반영** (`/opt/paljagyeol/checkout-server/`):
   - 새 파일: `checkout/kakao_auth.py` · `checkout/library_api.py` · `checkout/kakao_schema.py` · `migrate_kakao_schema.py`
   - `checkout/app.py`: CORS `after_request` 2줄 — `Access-Control-Allow-Methods` 에 `PUT, DELETE` 추가 + `Access-Control-Allow-Credentials: true` (이번 사본의 수정 그대로)
   - `checkout/config.py`·`latpeed.py`·`pdfgen.py` 는 라이브 최신본 기준으로 맞춘 상태(이번 사본은 2026-12-26 07:48 라이브 참조본과 동일)
   - `staging_server.py` 는 **라이브에 넣지 않는다**: 기존 `checkout/app.py` 의 `create_app()` 에서 `kakao_schema.ensure_kakao_schema_at(db.db_path())` 후 `app.register_blueprint(kakao_auth.bp)` · `app.register_blueprint(library_api.bp)` 두 줄을 추가하는 방식으로 연결.
5. **재시작**: `systemctl restart paljagyeol-checkout` → `/healthz` 200 · `/api/auth/me` 200 `{loggedIn:false}` 확인 (아직 `KAKAO_LOGIN_ENABLED=0` → `/api/auth/kakao/login` 404).
6. **정적**(`/var/www/paljagyeol/`): `mongsil_library.css` · `mongsil_library.js` · `assets/mongsil/cloud_dosa_transparent.png` · `fonts/`(고운바탕·나눔스퀘어라운드) 올리고, `index.html`(또는 v15 계열) `</head>` 앞 `<link rel="stylesheet" href="mongsil_library.css">`, `</body>` 앞 오버레이 + `<script src="mongsil_library.js" defer></script>` (오버레이는 `frontend/mongsil_overlay.html` 그대로). JS의 API 주소는 `paljagyeol.com` 도메인이면 자동으로 `https://api.paljagyeol.com` — `staging_server.py`·`/staging/` 경로는 운영에 불필요.
7. **스위치 ON**: `KAKAO_LOGIN_ENABLED=1` → 재시작 → 실기기 카카오 로그인(닉네임 필수·프로필 사진 선택) → `https://api.paljagyeol.com/api/auth/kakao/callback` → 복귀 → 보관함 → 로그아웃 → 연결 끊기까지 확인. (실카카오·실키로는 아직 미검증 — 모의 OAuth만 검증)
8. **문서**: 개인정보처리방침·약관 추가 문구(설계서 5절 초안 + 이번 보호 안내 문구) 반영은 배포일 확정 후.

## 5. 롤백 절차

1. **즉시 차단(1분)**: `/etc/paljagyeol/checkout-server.env` 에서 `KAKAO_LOGIN_ENABLED=0` → 재시작 → 카카오·보관함 라우트 404. 프론트는 로그인 시트가 뜨지만 실패 토스트만 뜨고, 비로그인 풀이·결제는 그대로 동작.
2. **정적 되돌리기**: 배포 전 백업한 `index.html` 복원(+ 추가한 css/js 는 남아도 무해).
3. **코드 되돌리기**: 새 파일 4개 삭제 · `app.py` CORS 2줄 원복 → 재시작.
4. **DB**: 새 테이블 4개는 기존 동작에 관여하지 않으므로 그대로 둬도 무해. 완전 제거는 백업 복원 권장(수동 DROP 시 `order_owners` → `sessions` → `user_birth_profiles` → `users` 순).
5. **보관·안내**: 세션 30일(만료 시 조회 시 자동 정리) · `sessions`/`order_owners` 만료 정리는 `kakao_auth.purge_expired_sessions()`(선택).

## 6. 알려진 한계 · 후속

- 실제 카카오 서버(실키·실 Redirect URI·실 동의 화면)는 미검증 — `KAKAO_MOCK=1` 모의 어댑터로 전 흐름만 검증.
- 이메일 찾기(claim)는 `orders.email_to` 가 채워진 주문(래피드 결제 주문)만 대상. 웹에서 만든 주문(email 없음)은 풀이 번호·주문번호로 찾는다.
- 무료 풀이 스냅샷(`/api/library/free`)의 **다시 보기 화면**은 요약 토스트까지만 — 전체 렌더는 후속.
- 결과 하단 로그인 시트는 스크롤 자동 트리거 대신 `보관함에 담기` CTA 로 연다. 결제 전 시트는 `#paydock.on` 첫 등장 시 1회(7일 쿨다운).
- `인기` 탭은 기존 오버레이(`data-ovl="newyear"`)·주제 해시 진입을 재사용 — 별도 문안 신설 없음.
- 카카오계정 이메일은 비즈앱 전환이 필요해 미수집(DB 컬럼만).
- 무료 풀이 `kind='free'` 보관 기간은 계정 유지 중(연결 끊기 시 삭제).
- HTTPS·Secure 쿠키는 운영 기본값(비-mock 기본 Secure=1 — E2E G1로 확인). 로컬 E2E는 HTTP라 `KAKAO_COOKIE_SECURE=0`만 사용.
- 카드 길게 눌러 지우기 UI(API `hide`는 있음)는 이번 사본에서 화면 미연결 — 후속.
