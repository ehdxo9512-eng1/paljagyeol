# 개인정보 사실 4건 — 코드·서버 실측 검증 (`terms_privacy_ja_en.json`)

> 2026-12-27 14:30 KST · 피클 · 라이브 무변경(읽기 전용) · 검증 대상: `terms_privacy_ja_en.json` md5 `a13a9934c5144fdbde402e789de651d6` (클로드 1586608653232902254)
> 라이브 스냅샷: 2026-12-27 14:17~14:29 · index `697f748651d82f5e81fd44026f973b67 (bundle v3, 14:17 배포)` · checkout app `39418ff9 (라이브 v0 — v1/v2 해외 패치는 아직 미배포)`

## 판정 요약

| # | 문구 | 판정 |
|---|---|---|
| 1 | 결제 전에 적은 정보는 서버에 24시간만 보관하고, 결제하지 않으면 자동 삭제한다 | **참 (단, 삭제 실행은 1시간 주기 → 최대 약 1시간 지연)** |
| 2 | 풀이와 생년월일은 링크가 닫힐 때(30일 뒤) 삭제한다 · 이메일 주소도 같이 지워지는가? | **부분참 — 주문 DB 에서는 풀이·생년월일·이름·화면·PDF·email_to 를 지운다(코드 참). 그러나 (a) 라이브 실집행 사례 아직 0건(가장 오래된 주문 12-23 → 30일 되는 2027-01-22 첫 파기), (b) 이메일 주소는 지워지지만 Gmail 보낸편지함·일일 백업 스냅샷에는 남고, 고객 이름은 events.detail_json(pdf_ready)에 남는다.** |
| 3 | 로그인하지 않으면 쿠키를 쓰지 않는다 (방문자 수 집계 evjs·nginx·세션 포함) | **참 — 쿠키 0. 단, 쿠키가 아닌 수단(sessionStorage·localStorage, nginx 접속 로그의 IP)으로 방문 수 집계·단계 측정은 이뤄진다(광고 추적 쿠키·제3자 광고 픽셀 0).** |
| 4 | 무료 화면에 적은 생년월일은 서버로 가지 않는다 | **참 — 무료 화면 계산·결과 표시 중 서버로 생년월일이 가는 요청 0건(라이브 실측 + 코드 전수). 단, 결제 버튼(#buy·#nyBuy)을 누르면 그때 /api/drafts 로 생년월일이 전송된다(그건 '결제 전' 단계 — 사실 1).** |

## 1. 결제 전에 적은 정보는 서버에 24시간만 보관하고, 결제하지 않으면 자동 삭제한다

- **판정: 참 (단, 삭제 실행은 1시간 주기 → 최대 약 1시간 지연)**
- JA 원문: お支払いの前に入力された情報は、サーバーに24時間だけ保管し、お支払いがなければ自動で削除します。
- EN 원문: Details you enter before paying stay on our server for 24 hours and are deleted automatically if you do not pay.

**근거**
- out/checkout/db.py:805 create_draft(ttl_hours=24) · :817 expires = now + 24h — POST /api/drafts 가 입력값(payload_json)을 24시간 만료로 저장
- out/checkout/db.py:889-898 purge_expired_drafts(): DELETE FROM draft_codes WHERE expires_at <= now OR (used_at IS NOT NULL AND used_at <= now-24h)
- out/checkout/db.py:847-866 create_order_from_draft(): 결제 웹훅으로 주문이 생길 때 payload_json='{}' 로 즉시 비움(주문으로 옮겨짐)
- out/checkout/maintenance.py:251-257 purge_expired_drafts() · :260-268 run_maintenance() · :290-300 MaintenanceWorker(interval=config.maintenance_interval_seconds())
- out/checkout/config.py:308-311 MAINTENANCE_INTERVAL_SECONDS 기본 3600 (라이브 env 3600)
- iwinv journalctl: 'purged N expired draft codes' 반복 실적 — 12-26 19:38 7건 · 20:41 20건 · 21:54 2건 · 22:54 3건 · 12-27 08:33 1건 · 12:33 1건
- iwinv DB 14:27 UTC+9: draft_codes 6행 — 12-26 14:23 KST 발급 2건은 expires_at 12-27 14:23 KST(막 만료, 다음 1시간 tick 에서 삭제 예정) · 사용된 NPMPV3LB 은 payload_len=2('{}') 로 비어 있음 · 사용 후 24시간 뒤 행 삭제
- 결제 전 데이터는 draft_codes 뿐 — orders 행은 래피드 결제 웹훅(latpeed.py:2059 create_order_from_payload)에서만 생성됨(미결제 주문 행 없음)

**주의·문구 제안**
- 정확히 24시간에 지우는 게 아니라 1시간 주기 점검이라 24~25시간 사이에 지워진다. 문구를 '24시간이 지나면 곧/자동으로' 수준으로 두면 안전.
- 로그인 상태에서 발급하면 draft_owners(draft_code→user_id) 행은 남는다(생년월일 등 입력값 아님, 번호-계정 연결만). draft_codes 가 지워져도 이 행은 자동 삭제되지 않음 — 해외(비로그인)와 무관하나 내부적으로 알고 있어야 함.

## 2. 풀이와 생년월일은 링크가 닫힐 때(30일 뒤) 삭제한다 · 이메일 주소도 같이 지워지는가?

- **판정: 부분참 — 주문 DB 에서는 풀이·생년월일·이름·화면·PDF·email_to 를 지운다(코드 참). 그러나 (a) 라이브 실집행 사례 아직 0건(가장 오래된 주문 12-23 → 30일 되는 2027-01-22 첫 파기), (b) 이메일 주소는 지워지지만 Gmail 보낸편지함·일일 백업 스냅샷에는 남고, 고객 이름은 events.detail_json(pdf_ready)에 남는다.**
- JA 원문: 結果と入力内容は、お届けから30日後にリンクが閉じるとき、すみやかに削除します。返金などの手続き中の場合は、終わるまで保管します。
- EN 원문: Your reading and birth details are promptly deleted when your link closes, 30 days after delivery. If a refund or dispute is open, we keep them until it is settled.

**근거**
- out/checkout/maintenance.py:58-79 purge_expired_orders(): cutoff = now - REPORT_RETENTION_DAYS(30) → db.list_purgeable → _delete_pdf_files → db.mark_purged
- out/checkout/db.py:639-648 list_purgeable: orders WHERE purged_at IS NULL AND COALESCE(paid_at, created_at) <= cutoff (상태 무관 — 입력값이 남은 주문 모두)
- out/checkout/db.py:652-674 mark_purged: birth_json='{}' · questions_json='[]' · answers_json=NULL · dream_json=NULL · customer_name=NULL · status_label=NULL · screen_json=NULL · pdf_path/pdf_bytes/pdf_pages/pdf_error=NULL · screen_error=NULL · email_to=NULL · email_error=NULL · pdf_status/screen_status='purged' · purged_at/purge_reason 기록
- out/checkout/app.py:232-243 is_expired: purged_at 또는 now-paid_at >= 30일 이면 410 (링크 닫힘)
- out/checkout/config.py:214-220 REPORT_RETENTION_DAYS 기본 30 (라이브 env 30)
- iwinv 라이브 DB 14:27: orders 9건 전부 purged_at IS NULL (created 2026-12-23T07:04Z ~ 2026-12-27T00:36Z) — 아직 30일이 지난 주문이 없다 → 실집행 0건. 첫 파기 예정 2027-01-22 (주문#9 paid_at 12-23 16:04 KST 기준).
- email_to: mark_purged 가 orders.email_to 를 NULL 로 지운다 ✓. events 테이블에는 이메일 0건(detail_json 에 '@' 0행)
- 남는 곳 ① 일일 백업 스냅샷: /var/backups/paljagyeol/checkout-YYYYMMDD.db (maintenance.py:213-244 run_backup, 최근 14개만 보관 — :241 files[:-14] 삭제). 14:27 현재 7개(12-21~12-27) · checkout-20261227.db 에 email_to 있는 주문 8/8 — 파기 후에도 최대 14일가량 이전 스냅샷에 생년월일·이름·이메일이 남는다(결제일 기준 최대 약 44일)
- 남는 곳 ② Gmail 보낸편지함(Google SMTP ehdxo9518@gmail.com 발송, 라이브 EMAIL_PROVIDER=smtp·SMTP_HOST=smtp.gmail.com) — 수신 이메일 주소·이름·본문·링크가 Google 메일에 남는다(자동 삭제 없음)
- 남는 곳 ③ events.detail_json — 파기 대상에 없음. pdf_ready 이벤트 1건의 detail 에 페이지 머리글(고객 이름 포함)이 들어 있음(1건 확인)
- 남는 곳 ④ nginx access.log(14일 회전, /etc/logrotate.d/nginx rotate 14) — /report/<token> URL 의 주문 토큰 + IP/UA. 토큰 자체는 만료 후 410
- 남는 곳 ⑤ payment_stats_log — 비가역 토큰 해시(order_token_hash)만, 이메일·생년월일 없음(보존 유지)
- 남는 곳 ⑥ orders 잔여 컬럼 중 refund_reason(고객이 적은 환불 사유 자유문) · status_note · fail_reason 은 mark_purged 가 지우지 않음(현재 값 있는 행 0)
- 남는 곳 ⑦ 로그인 사용자 한정 user_birth_profiles 1행·sessions 2·users 2 — 해외 비로그인 주문과 무관

**주의·문구 제안**
- 이메일 주소는 '완전 삭제'가 아니다: orders.email_to 는 지워지지만 Gmail 발송 사본과 14일치 백업 스냅샷에 남는다. 클로드 문구를 바꾸려면 '주문 기록에서 지우며, 메일 발송 사본은 메일 서비스(Gmail)에, 백업 사본은 최대 14일 남는다' 또는 백업 제외/스냅샷 정책 변경 중 선택.
- 백업 스냅샷에 남는 것은 코드 구조상 피할 수 없는 부분(스냅샷이 전체 DB 복사). 스냅샷 보관 기간을 줄이거나, 파기 시 스냅샷에서도 마스킹하는 작업이 별도로 필요.
- 고객 이름이 events.detail_json(pdf_ready 머리글)에 남는 것도 파기 대상에 events 를 넣으면 해결.

## 3. 로그인하지 않으면 쿠키를 쓰지 않는다 (방문자 수 집계 evjs·nginx·세션 포함)

- **판정: 참 — 쿠키 0. 단, 쿠키가 아닌 수단(sessionStorage·localStorage, nginx 접속 로그의 IP)으로 방문 수 집계·단계 측정은 이뤄진다(광고 추적 쿠키·제3자 광고 픽셀 0).**
- JA 원문: ログインしない場合、クッキーは使いません。広告のために追跡するクッキーも使いません。
- EN 원문: If you do not log in, we do not use cookies. We do not use advertising cookies that track you.

**근거**
- 라이브 Playwright 실측(390×844, paljagyeol.com 14:2x): 첫 로드·신년 무료 계산·첫 화면 무료 클릭 후 모두 context.cookies() = [] · document.cookie = '' · 응답 Set-Cookie 0건 (요청 80건 중)
- curl/requests 7개 엔드포인트(/· /healthz · /api/auth/me · /api/reviews · /report/NOPE · /api/orders/NOPE · /ev): Set-Cookie 헤더 0건 (qa/live_cookie_headers.json)
- 코드: out/checkout/kakao_auth.py:519 pj_session 세션 쿠키는 카카오 로그인 콜백에서만, :545 state 쿠키는 로그인 시작에서만 set_cookie. app.py 에 set_cookie·session[...] 사용 0건. Flask session 미사용.
- 방문자 집계 evjs: index.html:7958 send() — GET /ev?s=단계&e=유입구분&v=live1 · fetch credentials:'omit' · sessionStorage(pj_evq_20261226_<단계>)에 1회 표시만 저장 (index.html:7903~7940). 쿠키 0, 값은 단계·유입구분·버전뿐(이름·생일·시각·주제·주소·기기번호 없음).
- nginx /etc/nginx/sites-available/paljagyeol: location = /ev { access_log /var/log/nginx/access.log; add_header Cache-Control 'no-store'; return 204; } — 쿠키 없음. 다만 access.log 에 IP·UA·Referer 가 남고 14일 회전(logrotate rotate 14).
- 라이브 실측 중 로컬 저장소: sessionStorage [pj_evq_20261226_arrive/hq/hqr, pjg_gate, pj_entry_v1, pj_back_v1] · localStorage [] — 서버로 자동 전송되지 않는 브라우저 저장.
- 제3자 요청은 정적 자원뿐: cdn.jsdelivr.net(Pretendard CSS) · fonts.googleapis.com / fonts.gstatic.com — 광고·추적 스크립트 0.

**주의·문구 제안**
- 문구 '쿠키는 쓰지 않는다'는 사실. '추적을 전혀 안 한다'로 읽히지 않게 주의 — nginx 접속 로그(IP·UA)와 sessionStorage 단계 측정이 있다.
- 로그인하면 pj_session 쿠키(30일)가 생긴다 — 문구가 '로그인하지 않으면'으로 한정된 것은 정확.
- /api/auth/me 는 페이지 로드 때마다 호출(로그인 여부 확인) — 비로그인이면 쿠키 없이 {loggedIn:false} 응답.

## 4. 무료 화면에 적은 생년월일은 서버로 가지 않는다

- **판정: 참 — 무료 화면 계산·결과 표시 중 서버로 생년월일이 가는 요청 0건(라이브 실측 + 코드 전수). 단, 결제 버튼(#buy·#nyBuy)을 누르면 그때 /api/drafts 로 생년월일이 전송된다(그건 '결제 전' 단계 — 사실 1).**
- JA 원문: 無料の画面に入力された情報は、お使いの端末の中だけで計算し、サーバーには送りません。
- EN 원문: What you type into the free reading is calculated only on your own device. We do not send it to our server.

**근거**
- 라이브 Playwright 실측: 신년 무료 화면 1990-06-15 입력 → #nyGo → 결과 1,751자 표시. 이 구간 네트워크 요청은 /ev?s=hq·hqr 뿐(값은 단계명만). 생년월일 문자열(1990 등)이 URL·본문에 들어간 요청 0건. 첫 화면 무료(1990-06-15·남성·서울·인연) 클릭 → 새 요청 0건(다음 설문 단계 hq1 로 넘어감). 전체 80요청 중 생일 포함 0 (qa/live_privacy_probe.json)
- 코드 전수(라이브 index 697f7486 = build/index.live_697f7486_bundle_v3.html): fetch 호출은 총 5곳 — ① i18n/manifest.json·i18n/<lang>.json (해외 언어일 때만, 정적 사전) ② POST https://api.paljagyeol.com/api/drafts (:6729, 결제 버튼 #buy/#nyBuy 클릭 시트 fix84 스크립트에서만) ③ /api/orders/<token>/continue (?from990= 링크로 들어올 때만) ④ /ev (:7958). XMLHttpRequest 0 · sendBeacon 0 · document.cookie 0. 나머지 요청은 img/css/js/font 정적 자원.
- 무료 계산은 전부 브라우저 안 함수(chartOf 등) — #nyGo 클릭 핸들러가 로컬 계산 후 #nyRes 에 그림. 서버 호출 없음.
- /ev 는 hq(입력 시작)·hqr(무료 결과 봄) 단계만 보내고 입력값은 보내지 않는다 (index.html:7958 주석·코드).
- 로컬 저장: 무료 계산 뒤 sessionStorage.pj_back_v1 (이전 정보로 채우기용, 기기 안에만) — 서버 아님.

**주의·문구 제안**
- 무료 화면에서 '결제하기'를 누르면 생일이 /api/drafts 로 간다(24시간 보관 — 사실 1과 연결). 문구는 '무료 화면'이라 정확하나, 독자가 '모든 입력이 절대 서버로 안 간다'로 오해하지 않게 결제 전 단계 설명과 붙여 두는 게 좋다.
- '무료 화면'이 해외 신년 무료 화면 + 첫 화면 무료 사주 둘 다 실측 확인. 설문 답변(고민 등)도 무료 구간에서는 서버로 안 간다(설문은 클릭 시에만 draft 로).

