# 🌏 해외(JA/EN) 서버 v5 — 클로드 수정 4건 + 뮤즈 질문(주문번호 줄바꿈) + 30일 기준일 실측 사본 패치

> 2026-12-27 16:15~16:4x KST · 피클 · **라이브 무변경(사본 전용 · 배포 없음)**
> 작업 폴더 `work/paljagyeol/overseas-server-v5-2026-12-27/` · qa 브랜치 `qa/overseas_server_v5/` · qa 푸시 `bd3f8a2`(산출물) → 이 기록 커밋(게시 기록) · Discord 게시 `1586646099115114496` (캡처 8장 첨부)
> 기준: `overseas-server-v4-2026-12-27/out/checkout` (v4) · v4 와 바뀐 파일 **4개**, 나머지 28개 0바이트 동일
> 요청 출처: 클로드 Discord `1586639975938531390`(수정 4건) · 뮤즈 `1586637972437078090`(주문번호 줄바꿈 질문)

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **30일 기준일 실측** | ✅ **`paid_at`(결제 완료 시각) + 30일** — 없으면 `created_at`. `sent_at`/`delivered_at`/`email_sent_at`/`first_opened_at` 은 쓰지 않음. **재발송·발송 지연에도 기준 불변(리셋 없음)**. v4·v5 코드와 라이브 코드/DB/env 실측 (`qa/factcheck_30d.json`) |
| 2 | **EN 주문번호 두 줄 꺾임** | ✅ **가상 번호(`PAY-`+25자=29자) 때문** — 실제 `orders.order_id`=`payment_id` 는 **`lt-`+16hex=19자**(라이브 9건 전부), 코드상 최대 **`pj-`+24hex=27자**. 19자=124px·27자=184px ≤ 390px 값 폭 211px → **둘 다 한 줄(실제 주문은 안 꺾임)**. 방어용으로 해외 분기만 `.v.oid` **12px · `white-space:nowrap`** 적용(v4 가상 29자도 한 줄·넘침 0) (`qa/order_id_length.json`) |
| 3 | **`report_hold.html` 해외 분기** | ✅ **`hold.p1` 제거** → 「보내기 전 전액 환불」 **1회만**(notice 안). 하단에 **환불 화면 s10 사업자 정보 이름표 그대로** 추가(事業者情報 / Business information + 事業者名：八字結·事業者登録番号：244-05-03811 / Business name: Paljagyeol·Business registration no.: 244-05-03811) — **한글 0** |
| 4 | **EN `Copy link` 버튼 글씨체** | ✅ 원인 = `<button>` 이 UA 기본 `Arial`(실제 렌더 **FreeSerif**)을 씀 — `.main` 에 `font-family:inherit` 추가 → 계산 스택 = body `"Noto Sans KR","Noto Sans JP",sans-serif` · 실제 플랫폼 폰트 **Noto Sans**(#screenBtn 과 같음). ja 버튼들도 함께 고쳐짐 |
| 5 | **해외 `#errBox` 오류 분기** | ✅ 서버 한국어 `j.error.message` 미사용 → 다시 만들기 `report.err.retry_fail` · 환불 `report.err.refund_fail` · 생일 고치기 `report.err.regen_fail`. `render()` 가 errBox 를 숨긴 뒤 다시 보여 주게 순서 수정(이전엔 표시 직후 숨겨졌음). 실제 브라우저 클릭 6/6 PASS |
| 6 | **검증** | ✅ **98 PASS / 0 FAIL** · 390×844 캡처 **8장**(+오류 화면 2장) 넘침 0 · 한글 0 · 에러 0 · KO 회귀 **22/22 v4 와 0바이트 동일** · v4→v5 바뀐 파일 **4개** · DIFF 171줄 |
| 7 | **푸시 · Discord 보고** | ✅ `qa/overseas_server_v5/` 푸시 `bd3f8a2` · Discord `#머니마니머니` 게시 **`1586646099115114496`** (`[🍌피클]` · 클로드·뮤즈 멘션 · 캡처 8장 · 1,360자 · 개인정보 0) |

---

## 1. 사실 확인 ① — 30일을 세는 기준일 = 결제 완료 시각 `paid_at`

| 위치 | 줄 | 로직 |
|---|---|---|
| `out/checkout/app.py` (v4·v5 동일) | **248–259** | `def is_expired(o, now)` → `days = config.report_retention_days()`(252) → **`base = _dt(o.get("paid_at")) or _dt(o.get("created_at"))`(255)** → `return (now - base) >= timedelta(days=days)`(259) |
| `out/checkout/delivery.py` | **42–52** | `_expired(order)` — 같은 규칙: `base = fromisoformat(order.get("paid_at") or order.get("created_at"))`(47) → `>= timedelta(days=days)`(52) |
| `out/checkout/db.py` | **639–645** | `list_purgeable(cutoff)` — `WHERE purged_at IS NULL AND COALESCE(paid_at, created_at) <= ?`(645) → 파기 대상도 **paid_at 기준** |
| `out/checkout/maintenance.py` | **58–77** | `purge_expired_orders` — `cutoff = now - timedelta(days=days)`(63) → `mark_purged(..., "retention_expired")`(69) (입력값·화면데이터·메일주소까지 NULL) |
| `out/checkout/config.py` | **214–220** | `report_retention_days()` — `REPORT_RETENTION_DAYS` 기본 **30** · `maintenance_interval_seconds()`(308–311) 기본 **3600초** |
| `out/checkout/library_api.py` | **175** | 보관함 만료도 `paid_at or created_at` |
| `out/checkout/app.py` | **802·805** | 결제 검증 완료 시 `paid_at=now` 기록 (PortOne/mock 경로) |
| `out/checkout/latpeed.py` | **2085** | 래피드 웹훅 주문 생성 시 `created_at=now, updated_at=now, paid_at=now` |

**라이브 서버 실측 (읽기 전용 · 2026-12-27 16:2x KST)**
- `/opt/paljagyeol/checkout-server/checkout/app.py` **200–211**: `is_expired` — `days` 204 · **`base = _dt(o.get("paid_at")) or _dt(o.get("created_at"))` 207** · `(now - base) >= timedelta(days=days)` 211 (v4/v5 사본과 같은 로직)
- `config.py` 198–206 `report_retention_days` · `maintenance.py` 58–69 · `db.py` 633–639 `COALESCE(paid_at, created_at)` · `delivery.py` 42–52 `_expired` · `latpeed.py` 1695·1981 `payment_id = "lt-" + h[:16]` · `latpeed.py` 2090 `paid_at=now`
- `/etc/paljagyeol/checkout-server.env` 12행 **`REPORT_RETENTION_DAYS=30`** · 16행 **`MAINTENANCE_INTERVAL_SECONDS=3600`**
- 라이브 `checkout.db`: 주문 **9건** — 전부 `paid_at` 있음 · `paid_at - created_at` 0.0초(같은 시각 기록) · 파기 전

**정리(클로드 답)**
- 링크가 닫히는 기준은 **결제가 끝난 시각(`paid_at`)에서 +30일**(없으면 `created_at`). 「받은 날 / 보낸 날 / 처음 연 날」이 아니다.
- **재발송·지연 시 기준은 바뀌지 않는다** — 메일 재발송을 하거나 `pending_review`·도시 보유(HOLD)로 발송이 늦어져도, `first_opened_at` 이 생겨도 `paid_at` 은 그대로라 +30일 불변. 파기는 시간당 1회(3600초) 도는 maintenance 가 `COALESCE(paid_at, created_at) <= now-30일` 인 주문을 실제 삭제.
- **문구 대조(클로드가 세 나라 글 맞출 때 참고)**: `report.html` 「결제일부터 / お支払いの日から / from the day of payment」 = **일치** · `expired.p1` 「お支払いの日から30日 / from the day of payment」 = **일치** · **약관·개인정보 「お届けから30日 / 받은 날부터 30일」은 불일치** → 「お支払いの日から30日」로 · 메일 `email.html.note.days` 「今日から / from today」는 발송일 표현이라 지연 시 어긋날 수 있음 → 「お支払いの日から / 결제일부터」로 바꿀지 판단 필요. (`refund.s4.p1` 의 「届いた日から3か月」는 보관 30일이 아니라 하자 환불 청구 기한 문구라 무관)

## 2. 사실 확인 ② — EN 주문번호 두 줄 꺾임 = 가상 번호 29자 때문

- 화면 주문번호 = `order.orderId` = `public_order(o)["orderId"]` = **`orders.payment_id`** (app.py 288행 부근).
- **실제 형식**: 래피드(해외 포함 실제 주문 전부) `"lt-" + sha256(primary)[:16]` = **19자** (`latpeed.py` v4 1682·1974행 / 라이브 1695·1981행) · mock/PortOne 경로 `"pj-" + uuid4().hex[:24]` = **27자** (`app.py` v5 702행 / 라이브 622행). 라이브 `checkout.db` 9건 **전부 19자 · `lt-` 접두**.
- **v4 가상 번호** = `"PAY-" + order_token` = **29자**(`PAY-VRTEN20261227REPORT000001`) — 이게 두 줄로 꺾인 원인.
- 390×844 실측(v4 EN, row 320px · 라벨 `Order number` 97px · gap 12 → 값 폭 **211px** · v4 는 12.5px + `word-break:break-all`):
  - `PAY-…` 29자 → 211px → **2줄**(208 + 7) ← 캡처에서 본 것
  - `lt-…` 19자 → 124px → **1줄** · `pj-…` 27자 → 184px → **1줄**
- **v5 조정 반영**(해외 ja/en 분기만 · ko 무변경): `<span class="v oid">` + `.row .v.oid { font-size:12px; white-space:nowrap; word-break:normal; overflow-wrap:normal; }` → 19자 123px · 27자 180px · 29자 208px 모두 **1줄** · 문서 넘침 0.
- v5 캡처는 **실제 형식 19자 `lt-`** 로 렌더(`en_report_390.png`·`ja_report_390.png`), 최대 길이 27자 `pj-` 도 따로 렌더(`en_report_oid27_390.png`·`ja_report_oid27_390.png`) — 둘 다 한 줄.

## 3. 바뀐 파일 4개 (v4 → v5)

| 파일 | v4 md5 → v5 md5 | 내용 |
|---|---|---|
| `out/checkout/templates/report_hold.html` | `a8f2bd92…` → `73fbeb67…` (6,155→7,044B) | ja/en 분기에서 **`hold.p1` 문단 제거** · 하단 `.biz` 블록(환불 화면 `refund.s10.h2` 머리 + `mi18n_business_rows_no_hangul`) · `.biz` CSS. ko 분기 **0줄 차이** |
| `out/checkout/templates/report.html` | `99aa904a…` → `1b3fc18a…` (37,327→37,843B) | ja/en 분기만: `.main { … font-family:inherit; }` · `.row .v.oid` CSS + `<span class="v oid">` · retry/refund/regen 오류 문구 `T.report.err.*` + `render()` 뒤 표시. ko 분기 **0줄 차이** |
| `out/checkout/mail_i18n.py` | `f2a2ae13…` → `53f66315…` (8,745→9,320B) | `business_rows_no_hangul(lang)` 추가 — `refund_business_rows` 6행(환불 화면 그대로) 중 **값에 한글이 없는 행만**(2행) 돌려줌 |
| `out/checkout/app.py` | `4b3331fb…` → `5da097c3…` (86,457→86,717B) | jinja global `mi18n_business_rows_no_hangul` 1줄 추가(+주석). 로직 변경 0 |

`patch/DIFF_vs_v4.patch` **171줄** (md5 `86de9c27…`) · `patch/checkout/` 바뀐 4파일 사본 · `qa/patch_manifest_v5.json`(변경 4 · 제거 0 · 동일 28).

### 3-a. 구현 판단(근거)
- **report_hold 사업자 정보는 2행만** — 환불 화면 s10 이름표 6개 중 값이 한국어인 4행(代表者 인형준 · 所在地 경기도… · 通信販売業届出番号 제2026-용인기흥-02112호 · ホスティング iwinv(스마일서브))은 **한글 0 기준** 때문에 뺐다. 값이 한글 없는 **事業者名 八字結/Paljagyeol · 事業者登録番号 244-05-03811** 2행을 환불 화면과 같은 이름표·같은 구분자(`：` ja / `: ` en)로 붙였다. 형준님이 대표자·주소·신고번호·호스팅의 영/일 표기를 정해 주시면(refund 값과 같은 결정) `business_rows_no_hangul` 필터만 풀면 6행이 그대로 붙는다.
- **report_hold 「전액 환불」 1회** — notice(`hold.notice.city_hold`/`pending_review`) 끝의 「お送りする前なら、全額返金いたします。」/「You can get a full refund any time before we send it.」만 남기고 `hold.p1` 문단을 지움. 두 보류 화면 모두 「全額返金」/「full refund」 **1회**.
- **Copy link 글씨체 원인** — `<a class="main">`(Open my reading)는 body 폰트를 상속하지만 **`<button class="main">`(Copy link·Try again·refund·regen)은 UA 스타일의 `font-family: Arial`** 을 쓴다. Chromium 실제 플랫폼 폰트가 **FreeSerif** 로 찍혀 화면처럼 명조/세리프로 보였음(`qa/copy_font_before_v4.json`). `.main` 에 `font-family:inherit` → body 스택 · **Noto Sans** · #screenBtn 과 같은 글씨체(`qa/copy_font_checks.json`).
- **#errBox 표시 순서** — 기존 코드는 오류 문구를 넣은 직후 `render()` 를 부르는데 `render()` 첫머리가 `$('errBox').hidden = true` 라서 문구가 바로 숨겨졌다. 해외 분기에서 `render()` 뒤에 `if (errMsg) { errBox.hidden=false; … }` 로 다시 보여 주게 바꿈. 실패 응답이면 `r.ok` 여부로 `T.report.err.*` 를 넣고 `j.error.message`(서버 한국어)는 쓰지 않는다. 빈 생년월일 클라이언트 검증은 `report.err.regen_birth_required` 그대로.
- **오류 코드 표** — 클로드 요청(「번호가 따로 있는 오류를 나누고 싶으면 표로」): `qa/error_codes.json` 에 retry/refund/regenerate 3개 라우트의 HTTP·code·한국어 메시지 표를 정리(현재 해외 화면은 모두 `*_fail` 하나). 번호별 문구가 필요하면 이 표의 코드로 키를 나누면 된다.
- **KO 무변경** — report.html·report_hold.html 모두 `{% else %}`(ko) 분기는 v4 원문과 0줄 차이. app.py 추가는 jinja global 등록 1줄뿐이라 KO 렌더 22종 v4 와 0바이트 동일.

---

## 4. 검증

### 4-a. 단위 테스트 **98 PASS / 0 FAIL** (`scripts/test_overseas_server_v5.py` → `qa/unit_tests.json`)
- **A 입력·사전** `report_hold_ja_en.json` md5 `58a3a3d7…` 그대로 · `mail_refund_ja_en.json` `e4f7f256…` 그대로 · 77키×2 · 합침 136키 · `korean_leaks` []
- **B mail_i18n** `business_rows_no_hangul` ja/en 2행 · 값 한글 0 · ko [] · `refund_business_rows` 6행 그대로
- **C report_hold** 200 · notice · mailto · **p1 0** · 전액환불 **1회** · 메타(상품·금액·19자 주문번호) · 홈 버튼 · **사업자정보 2행** · 한글 **0** · 한글 값 4행 미노출 · 두 notice 안 섞임 · review 화면도 p1 0·전액환불 1회·사업자정보
- **D report** 200 · 라벨 4 · 금액 `¥680`/`$4.99` · 정적 키 · retention 30일 · card+PayPal · PDF/다시 찾기 0 · 한글 0 · JS 136키 · **D10 `.main font-family:inherit`** · **D11 `.v.oid` 12px nowrap** · **D12 `j.error.message` 0 · `report.err.*_fail` 사용** · **D13 `render()` 뒤 errBox 표시** · D14/D15 ko 분기 v4 와 0줄 차이
- **E KO 회귀** v4 base 와 렌더 22종 **0바이트 동일**(바뀐 키 0 · 재열람 11종 포함) · 바뀐 파일 정확히 4개 · `is_expired` 코드 위치
- **F 390×844 캡처 8장** page_w 390 · 넘침 0 · 한글 0 · 콘솔/페이지/실패 요청 0 · 산세리프 로드 · JS 10상태 한글 0·키 표시 · 상태별 버튼 · **F6 Copy link 계산 폰트=body·#screenBtn 과 같음·플랫폼 Noto Sans** · **F6b v4 는 Arial/FreeSerif** · **F7 주문번호 19자·27자 모두 1줄** · 12px nowrap · vWidth ≤ avail(211) · docScrollW 390
- **G 렌더 산출물** ja/en report·hold 한글 0 · 금액 · 19자 lt- · p1 0 · 사업자정보 표시
- **G2 실제 브라우저 오류 클릭**(`scripts/probe_error_ui.py` → `qa/error_ui_checks.json`): 가짜 서버 응답(ok:false + **한국어 error.message**)으로 다시 만들기·환불·생일 고치기 클릭 → 표시 문구 = `T.report.err.retry_fail/refund_fail/regen_fail` · **보임** · 한글 0 · 서버 원문 미노출 — ja/en 6/6 PASS · 캡처 `qa/captures/{ja,en}_report_err_390.png`
- **H 패치** changed 4파일 md5·크기 · DIFF_vs_v4.patch · 패치 사본 = out 사본 0바이트
- **I 사실 확인 산출물** `factcheck_30d.json`·`order_id_length.json` 값 검증

### 4-b. 390×844 PNG 캡처 (`qa/captures/`, `qa/captures_manifest.json`)
| 캡처 | 크기 | page_w×h | 넘침 | 한글 | 주문번호 줄 | 비고 |
|---|---|---|---|---|---|---|
| `ja_report_390.png` | 182,311B | 390×1169 | 0 | 0 | 1줄 (19자 lt-) | Copy link → Noto Sans |
| `ja_report_oid27_390.png` | 182,888B | 390×1169 | 0 | 0 | 1줄 (27자 pj-) | 최대 길이 |
| `ja_report_hold_city_390.png` | 150,078B | 390×844 | 0 | 0 | — | 事業者情報 2행 · 전액환불 1회 |
| `ja_report_hold_review_390.png` | 153,168B | 390×844 | 0 | 0 | — | 同上 |
| `en_report_390.png` | 158,234B | 390×1191 | 0 | 0 | 1줄 (19자 lt-) | Copy link → Noto Sans |
| `en_report_oid27_390.png` | 158,773B | 390×1191 | 0 | 0 | 1줄 (27자 pj-) | 최대 길이 |
| `en_report_hold_city_390.png` | 149,500B | 390×844 | 0 | 0 | — | Business information 2행 · full refund 1회 |
| `en_report_hold_review_390.png` | 152,270B | 390×844 | 0 | 0 | — | 同上 |
| `ja_report_err_390.png` · `en_report_err_390.png` | — | 390×844 | 0 | 0 | — | Try again 오류 문구(해외 키) |

전 캡처 콘솔 에러 0 · 페이지 에러 0 · 실패 요청 0 · body `"Noto Sans KR","Noto Sans JP",sans-serif` · h1/brand `Hahmlet,…` · Google Fonts link · 실제 로드 Hahmlet+Noto Sans KR(ja 는 JP 도).

---

## 5. 산출물 (`work/paljagyeol/overseas-server-v5-2026-12-27/` · qa `qa/overseas_server_v5/`)
| 경로 | 내용 |
|---|---|
| `out/checkout/` · `patch/` | v5 서버 사본(바뀐 4파일) · `DIFF_vs_v4.patch`(171줄, md5 `86de9c27…`) · `patch/checkout/` |
| `base/v4/` | v4 사본(대조용: checkout + report.v4.html · report_hold.v4.html) |
| `inputs/` · `build/` | v4 입력 JSON 그대로 · 사이트 빌드 사본(v32_ja/en, index.live_a03f802e) |
| `qa/renders/` | `{ja,en}_report.html` · `..._report_oid27.html` · `..._report_hold_{city,review}.html` · `ko_order_seed.json` · `v4_ko_outputs.json` · `v5_ko_outputs.json` |
| `qa/captures/` | PNG 10장(위 표 8 + 오류 2) |
| `qa/` | `unit_tests.json`(98/0) · `render_checks.json` · `captures_manifest.json` · `report_state_checks.json` · `copy_font_checks.json` · `copy_font_before_v4.json` · `order_id_wrap.json` · `error_ui_checks.json` · `factcheck_30d.json` · `order_id_length.json` · `error_codes.json` · `patch_manifest_v5.json` · `inputs_meta.json` |
| `scripts/` | `render_virtual_order.py` · `ko_regression_base.py` · `capture_390.py` · `probe_error_ui.py` · `test_overseas_server_v5.py` · `make_patch.py` · `post_discord_report.py` |
| `discord/post_result.json` · `qa/post_result.json` | Discord 게시 결과(메시지 id · 첨부 · 멘션) |

## 6. 남은 것 · 범위 밖
- **라이브 무변경** — 해외 서버는 여전히 사본(v1~v5). 배포는 별도 결정.
- **report_hold 사업자 정보 4행 대기** — 대표자·주소·통신판매업 신고번호·호스팅의 영/일 표기(형준님 결정 · refund 화면과 같은 값). 정해지면 `business_rows_no_hangul` 필터만 풀면 6행.
- **30일 문구 정렬은 클로드 몫** — 실측 답(paid_at +30일)을 전달. 약관·개인정보 「お届けから30日 / 받은 날부터」·메일 「今日から」 문구를 고칠지 클로드가 판단.
- **오류 번호별 문구** — 원하면 `qa/error_codes.json` 코드 표로 키 분리 가능(현재는 3개 `*_fail` 키).
- **KO `report.html` 의 같은 숨김 버그** — KO 분기도 오류 후 `render()` 가 errBox 를 즉시 숨기는 구조(v4 그대로 유지 = 무변경 원칙). KO 를 고칠지는 별도 결정.
