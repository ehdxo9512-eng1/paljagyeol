# qa/kakao_fix — 카카오 로그인 콜백 핫픽스 + 보안·UX·처리방침 수정 사본 (2026-12-26)

> **라이브 상태(2026-12-26 09:07:33 KST)**: `KAKAO_LOGIN_ENABLED=0` (형준님 `[#25895]` 결재 — 잠시 끄고 한 번에 고쳐 다시 열기).
> **처리방침(`privacy.html`)·프론트·백엔드 ④ 변경은 이 사본에만 있음 — 라이브 미반영.** 클로드·뮤즈 확인 후 라이브 반영 + `KAKAO_LOGIN_ENABLED=1`.

## 0. 콜백 핫픽스 (이미 라이브 배포됨 — 09:07 KST · `backend/checkout/kakao_auth.py`)

- **원인**: 로그인 실패가 아니었음. journal 09:00:06 `[kakao] login ok user_id=1` · users id=1 저장 · 세션 생성 완료. 그런데 콜백 302의 `Location`이 상대 경로 `/?tab=library`였고, 콜백은 `api.paljagyeol.com`에서 끝나므로 브라우저가 `https://api.paljagyeol.com/?tab=library`에 머묾 → 이 호스트 `/`는 `checkout_disabled.html`(“결제 화면을 준비하고 있어요”) 404.
  - nginx access: `09:00:06 GET /api/auth/kakao/callback 302 213` → `09:00:06 GET /?tab=library 404 772` (Host api)
- **수정** (`kakao_auth.py` md5 `08cb8aeb…` → `7237f4bb…`):
  - `SITE_ORIGIN`(env, `https://paljagyeol.com`) 절대 URL로 성공·거절·오류·잘못된 state 모든 콜백 302 (`https://paljagyeol.com/?tab=library&login=error&reason=kakao|state`). 로컬 mock(`KAKAO_MOCK=1`, SITE_ORIGIN 없음)은 기존 상대 경로 유지(테스트 155/155 회귀 0).
  - 세션 쿠키 `KAKAO_COOKIE_DOMAIN=.paljagyeol.com` → 응답 `Set-Cookie: pj_session=…; Domain=paljagyeol.com; Max-Age=2592000; Secure; HttpOnly; Path=/; SameSite=Lax` (로그아웃 삭제 쿠키도 동일 Domain). state 쿠키는 호스트 전용(`api.paljagyeol.com`, Path=/api/auth/kakao) 그대로.
  - `open redirect` 차단 확인: next=`https://evil.com/x` → `https://paljagyeol.com/?tab=library` 302.
- **라이브 검증(현재 로그인 OFF라 404)**: 재오픈 직후 아래 3줄로 302 실측할 것.
  - `curl -sI 'https://api.paljagyeol.com/api/auth/kakao/callback?code=bad&state=bad'` → `location: https://paljagyeol.com/?tab=library&login=error&reason=state`
  - `curl -sI 'https://api.paljagyeol.com/api/auth/kakao/login?next=%2F%3Ftab%3Dlibrary'` → 302 `kauth.kakao.com`
  - 실기기 카카오 로그인 → 복귀 후 `api.paljagyeol.com/api/auth/me` `loggedIn:true`
- 백업: `/var/backups/paljagyeol/pre-kakao-cb-fix-20261226/` (kakao_auth.py.pre · checkout-server.env.pre · checkout-server.env.pre-kakao-off · SHA256SUMS)
- env 추가 키: `SITE_ORIGIN=https://paljagyeol.com` · `KAKAO_COOKIE_DOMAIN=.paljagyeol.com`
- 롤백: `kakao_auth.py.pre` 복원 + restart.

## 1. 수정 사본 5건 (형준님 `[#25895]` · 클로드 09:02 · 뮤즈 09:01 · `[#25865]`)

| # | 항목 | 파일 | 변경 |
|---|---|---|---|
| ① | 처리방침이 로그인과 반대 | `privacy.html` (`6dc66332…` → `c978f798…`) | 「쿠키를 쓰지 않고」 삭제 → 로그인 쿠키 최대 30일·광고 추적 없음. **카카오 로그인(선택)** 절 신설: 카카오에서 받는 정보(회원번호·닉네임만 / 프로필 사진·카카오 비밀번호·전화번호·결제 정보는 받지 않음)와 **마이에서 직접 저장하는 정보**(이름(선택)·생년월일·태어난 시각(선택)·성별·출생 도시 — 자동 입력용, 언제든 바로 지우기 / 카카오 연동 해제 시 즉시 삭제) 구분. 로그인 기록·보관함 목록·목적·보관 기간·PDF 30일. 무료 풀이 절 끝에 “직접 고른 경우에만 서버 저장” 한 줄. 적용일 2026-12-26 개정. (`privacy_kakao_draft.md` 원문 동봉) |
| ② | 틀린 약속 문구 | `frontend/mongsil_library.js` · `frontend/mongsil_overlay.html` | 「비회원은 30일 보관, 카카오로 로그인하면 기기를 바꿔도 평생 보관돼요.」 → **「풀이는 30일 동안 열 수 있어요. 카카오로 로그인하면 다른 기기에서도 볼 수 있어요.」** (보관함 안내·마이 게스트 카드·결과 하단 3곳) |
| ③ | 출생 정보 저장 기본 켜짐 | `frontend/mongsil_library.js` (`pjSaveProfileCk`) · `frontend/mongsil_overlay.html` (`pjClaimSaveBirth`) | 기본 **꺼짐(false)** — 무료 풀이 폼 체크박스·보관함 이메일 찾기 체크박스 모두 `checked` 제거. 직접 켤 때만 저장. |
| ④ | 번호만으로 남의 풀이 탈취 | `backend/checkout/library_api.py` (`fc1ee654…` → `f844e9aa…`) · `frontend/mongsil_library.js` · `frontend/mongsil_overlay.html` | `POST /api/library/claim` — 풀이 번호(`code`/`codes`)·주문번호(`orderNo`) 모두 **`email` 필수 + 주문의 결제 이메일(`email_to`)과 대소문자 무시 일치**(`hmac.compare_digest`). 없으면 400 `CLAIM_VERIFY_REQUIRED`, 다르면 404 `CLAIM_NOT_FOUND`(번호 존재 여부 노출 없음, 메시지 “번호와 결제할 때 적은 이메일이 일치하는 주문을 찾을 수 없어요”). 기존 IP 분당 60회 제한 유지. 프론트: claim 폼 맨 위 「결제할 때 적은 이메일 (번호로 연결할 때도 필요해요)」 필수 입력, 번호로 연결 시 함께 전송. **자동 연결(`autoClaimGuest`) 삭제** → 로그인 직후 번호만 미리 채우고 이메일 확인 안내. 결과 화면 「보관함에 담기」(로그인)도 바로 담지 않고 보관함 이메일 칸으로 이동. 이메일 찾기(이름+생년월일) 기존 그대로. |
| ⑤ | UX | `frontend/mongsil_overlay.html` · `frontend/mongsil_library.css` (`bf289174…` → `fdc0f31a…`) · `mongsil_library.js` | · 로그인 시트는 코드상 `#loginSheet` 하나(보관함·마이 모두 `openSheet()`) — 버튼 이름 3곳 모두 **「카카오로 시작하기」**로 통일. · 하단 탭바 배경 불투명(`#0c1428f2` → `#0c1428`) + 본문 아래 여백 96/104px. · `HttpOnly · SameSite=Lax · SHA-256` 문구 → 쉬운 말(“암호화된 주소로만 … 다른 프로그램이 읽지 못하게 … 되돌릴 수 없게 바꾼 형태로만 저장”). · 「오늘 하루 내 결 보러 가기」+「보러 가기」 중복 → 왼쪽 제목에서 ‘보러 가기’ 제거(같은 패턴 「내 여덟 글자 · 타고난 결 보기」도). · 보호 안내 시트는 마이 카드와 겹치지 않게 3항목으로 줄이고 「개인정보 처리방침 보기」 링크 추가. · 성별 미저장 시 “**성별 미선택**” 표시 + “성별을 고르고 저장하면 다음부터 성별도 자동으로 채워요.” (재로그인 시 선택된 성별 버튼 `aria-pressed=true` 실측 확인) · 긴 줄표(` — `) 제거. |

### `[#25865]` 문구 구분 점검 결과
- 로그인 시트 안심 문구(4줄): `카카오에서 받는 건 회원번호·닉네임뿐이에요.` / `프로필 사진·비밀번호·전화번호·결제 정보는 받지 않아요.` / `출생 정보는 마이에서 직접 저장을 고른 경우에만 저장해요.` / `광고나 글 게시 권한은 없어요.`
- 마이 「내 정보 보호 안내」 4항목: **카카오에서 받는 정보** / **마이에 직접 저장하는 정보**(이름(선택)·생년월일·태어난 시각(선택)·성별·출생 도시 — 자동 입력용, 언제든 바로 지우기 / 카카오 연동 해제 시 즉시 삭제) / 안전하게 지켜요 / 목적 외 사용·제3자 제공 없음.
- `privacy.html`: 카카오 로그인 절에 같은 구분(위 ①).

## 2. 파일 md5

| 파일 | 라이브(전) | 사본(후) |
|---|---|---|
| `checkout/kakao_auth.py` | `08cb8aeb3ea36bdedf549c9cfc3711aa` | **`7237f4bbe066105635b5d9c830aa2118`** (라이브 배포됨) |
| `checkout/library_api.py` | `fc1ee654ce2711f639a61b8f140da817` | **`f844e9aa653c8da81b7bc8d2a424cd9e`** |
| `mongsil_library.js` | `0cd5d21e29ad1dc947c32de9c46c61ae` | **`8057255316ddc633c753cc441edcc254`** |
| `mongsil_library.css` | `bf289174153ab8a4f387413348aa1f7b` | **`fdc0f31a635941825b34b74e480add54`** |
| `mongsil_overlay.html` | `f3b2b2d3e301e8c66ddbea705ed66de2` | **`270f02077bd645bd9bc5fba89b5cec68`** |
| `index.html` (staging 빌드 = live `ad1d8b00…` + 오버레이) | `ad1d8b003e2d91626f30ba8c0b309420` | **`b3e305e962cdb67b1cdfddd7ad301d6d`** (1,032,711B · 원본 index_v15 `37d05207…` 무변경) |
| `privacy.html` | `6dc66332bba48398946d613de2dda75f` | **`c978f798a33c5d9363adacd99b05d600`** |

## 3. 검증 (로컬 사본 서버 `KAKAO_MOCK=1` · 라이브 무변경)

- **E2E 170/170 PASS · FAIL 0** (`e2e/results.json` · `e2e/e2e_170_pass.log`) — 360·390·430. 신규 검사: 이메일 없이 번호 claim 400 · 다른 이메일 404(카드 0) · 일치 이메일 claim 성공 · 로그인 직후 자동 연결 없음(번호 미리 채움+안내) · `pjClaimSaveBirth`/`pjSaveProfileCk` 기본 꺼짐 · 체크 시에만 저장 · 성별 ‘여성’ 선택 표시 · 성별 미선택 표시·긴 줄표 0 · 보호 안내/시트에 HttpOnly·SameSite·SHA-256 없음·4항목/3항목 · 30일 문구 일치 · privacy.html H1·H2.
- **운영 env 모의 단위검증 PASS** (`e2e/unit_prod_redirect.log`): SITE_ORIGIN·KAKAO_COOKIE_DOMAIN 적용 시 콜백 302 절대 URL 4종 · Set-Cookie Domain·Secure·HttpOnly·SameSite=Lax·Max-Age 2592000 · 로그아웃 삭제 쿠키 Domain.
- 캡처 390: `captures/390_login_sheet.png` · `390_privacy_sheet.png` · `390_my_loggedin.png`(전체) · `390_library_claim_ok.png` · `390_library_guest.png` · `390_my_guest.png`.

## 4. 라이브 반영 순서 (승인 후)

1. 백업: `/var/backups/paljagyeol/pre-kakao-fix-20261226/` (`library_api.py` · `mongsil_library.js` · `mongsil_library.css` · `index.html` · `privacy.html` · `checkout.db`)
2. `checkout/library_api.py` ← 사본 → `py_compile` → `systemctl restart paljagyeol-checkout` → healthz 200
3. `/var/www/paljagyeol/` + `/opt/paljagyeol/pages-repo/` ← `mongsil_library.js` · `mongsil_library.css` · `index.html`(=`frontend/index_v15_kakao_staging.html`을 index.html로) · `privacy.html` · `terms.html` 아님(무변경) → md5 4곳 일치
4. env `KAKAO_LOGIN_ENABLED=1` → restart → **콜백 302 절대 URL·쿠키 Domain·실기기 1회 로그인** 재검증
5. 롤백: env `KAKAO_LOGIN_ENABLED=0` + 위 백업 복원 (이미 09:07:33 OFF 상태)

## 5. 알아둘 것

- ④로 **번호만 알면 담기던 자동 연결이 없어짐** — 손님이 보관함에서 결제 이메일을 한 번 입력해야 예전 풀이가 담김(자동 연결 카드 0). 의도된 동작.
- 주문에 결제 이메일이 없는 옛 무료·예외 주문은 번호로 담을 수 없음(운영 paid 주문 8/8 `email_to` 있음 — 확인).
- `mongsil_library.js` / CSS / 오버레이는 라이브 `ad1d8b00` 기준 사본과 동일 출발점. `frontend/index_v15_kakao_staging.html`은 `mongsil_overlay.html`을 `deep-v26-staging-2026-12-26/index_v15.html`(`37d05207…`)에 넣어 빌드한 결과 = 라이브 index + 이번 오버레이 수정.
