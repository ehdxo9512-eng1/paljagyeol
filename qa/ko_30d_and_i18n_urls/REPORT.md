# 🔧 한국어 전용 30일 분리 패치 사본 + 해외(JA/EN) 첫 화면 URL 구조안 — 라이브 무변경

> 2026-12-27 17:1x~17:3x KST · 피클 · **라이브 무변경(사본 전용 · 배포 없음)**
> 작업 폴더 `work/paljagyeol/ko-30d-split-2026-12-27/` · qa 브랜치 `qa/ko_30d_and_i18n_urls/` · Discord 게시 **`1586660943549567027`** (`discord/post_result.json`)
> 기준: **iwinv 라이브 KO 서버 읽기 전용 스냅샷 2026-12-27 17:13:46 KST** (`/opt/paljagyeol/checkout-server/checkout` 27파일 · md5 라이브 일치 · 17:21:35 KST 재확인도 27/27 동일) — v6(해외 JA/EN 사본)은 기준으로 쓰지 않았다.
> **18:4x 갱신**: 클로드 요청(`1586678637262938242`)으로 `templates/screen.html` **264·409행 2줄 추가** → **§6** (64 PASS / 0 FAIL · 바뀐 8파일 · DIFF 210줄)
> **19:5x 갱신**: 클로드 요청(`1586684045612294205`)으로 **「참고용」 6곳 제거** → **§7** (67 PASS / 0 FAIL · 바뀐 10파일 · DIFF 246줄 · 사본 「참고용」 0)
> 요청: 클로드 Discord `1586653840164261962` 「한국어 서버에도 30일 고친 것이 필요하니, 한국 것만 따로 떼어 낼 수 있는지 봐 주세요 · 피클은 일본어, 영어 첫 화면이 들어갈 주소를 정해서 사본으로 주세요」 · 뮤즈 `1586655246061666412` 「한국어 30일 수정만 분리 가능한지 확인 부탁」

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **한국어 서버 전용 30일 분리 가능?** | ✅ **가능** — 라이브 KO 코드 27파일 중 **8파일만** 수정(나머지 19파일 0바이트 동일 · 추가·제거 0 · DIFF 210줄). 해외(JA/EN)·PayPal·i18n 코드 **0** — v6 사본에서 떼어낸 것이 아니라 **라이브 KO 파일에 30일 로직만 직접 포팅** |
| 2 | **30일 기준** | ✅ `orders.first_delivered_at`(메일이 **처음** 나간 시각 · `complete_email` COALESCE **최초 1회만**) · 옛 주문 NULL → `paid_at` → `created_at` 폴백 · `app.is_expired` · `delivery._expired` · `library_api._order_open_state` · `db.list_purgeable` · `maintenance.purge_expired_orders` 모두 같은 `COALESCE(first_delivered_at, paid_at, created_at)` |
| 3 | **KO 문구 4곳** | ✅ `templates/report.html` **112행** · `templates/report_expired.html` **21행** · **`templates/screen.html` 264·409행**(18:4x 추가) 「결제일로부터」→「처음 받은 날부터」 — 각 1줄씩만 |
| 4 | **검증** | ✅ **64 PASS / 0 FAIL** (`qa/unit_tests.json`) — 30일 신규 29(C) · 분리 11(A) · KO 회귀 7(B) · 패치 1(H) · URL 16(U) · ① 지연 발송 ② 재발송 불변 ③ 옛 주문 폴백 · 마이그레이션 멱등 · KO 렌더 19종 중 바뀐 10종(report 8 · screen::order · expired_screen) 문구 되돌리면 19/19 0바이트 동일 · 남은 「결제일로부터」 0 · 기존 KO 테스트(12-23) 라이브·패치 결과 6/6 동일 |
| 5 | **마이그레이션·롤백** | ✅ `ALTER TABLE orders ADD COLUMN first_delivered_at TEXT`(nullable · 자동·멱등) — 기존 행·값 불변. 롤백 = 8파일 복원만(구 코드는 새 컬럼 무시 · 데이터 변환 0) |
| 6 | **해외(JA/EN) 첫 화면 URL 1안** | ✅ **`/index.ja.html` · `/index.en.html`** (사이트 루트) — nginx 수정 0 · env 0 · `config.LANG_INDEX_FILE` 기본값과 일치 · v6 `report_hold.html` 44행 링크 이미 일치 · PayPal return URL 구조 무관 · html 캐시 동일. `/ja/`·`/en/` 는 2안(상대경로 자산 404 → base href·env·템플릿 수정 필요) |
| 7 | **공개 전 필수(두 안 공통)** | ⚠️ JA/EN v3.2 빌드 헤드가 아직 KO — `<html lang="ko">` · KO title/description · canonical `https://paljagyeol.com/` · og:url KO · hreflang 0 · 공유 문구 KO 1곳 → 헤드 6곳 + hreflang 3줄 + sitemap 교체 필요(문안 클로드 감수) |
| 8 | **푸시 · Discord** | ✅ `qa/ko_30d_and_i18n_urls/` 푸시 · Discord `#머니마니머니` 게시 **`1586660943549567027`** (2026-12-27 17:24:07 KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,558자 · 개인정보 0 · 라이브 무변경 명시) |

---

## 1. 분리 결과 — 라이브 → 패치 (바뀐 8파일 · v6 와 무관)

**왜 v6 사본을 그대로 못 쓰는가**: v6 `out/checkout` 의 `app.py`·`db.py`·`delivery.py`·`templates/report.html`·`report_expired.html` 에는 해외 v1~v5 의 `lang`·`hold_reason`·`site_index_path_for`·ja/en 템플릿 분기·`i18n/` 가 섞여 있다. 라이브 KO 와 파일이 다르다(app 78,187B vs v6 87,266B · report.html 327줄 vs v6 636줄). 그래서 **17:13 KST 라이브 스냅샷(`base/live/checkout/` 27파일)에 30일 로직만** 포팅했다.

| 파일 | 라이브 md5 → 패치 md5 | 크기 | 내용 |
|---|---|---|---|
| `app.py` | `39418ff9` → `02bec1ae` | 78,187 → 78,724 | `is_expired` 200~216행 `base = _dt(db.retention_base_iso(o))`(212행) · mock backdate 1237~1238행 `first_delivered_at` 도 이동 |
| `db.py` | `b3d9b802` → `40b4f8c6` | 38,282 → 39,877 | SCHEMA 75행 `first_delivered_at TEXT` · `_MIGRATE_COLUMNS["orders"]` 202행 · `complete_email` 583~603행(594행 `first_delivered_at=COALESCE(first_delivered_at, ?)`) · `RETENTION_BASE_SQL`·`retention_base_iso()` 신규(643~649행) · `list_purgeable` 655~665행(664행 f-string SQL) |
| `delivery.py` | `e2bef0ba` → `36f8ffca` | 9,280 → 9,438 | `_expired` 42~56행(51행 `datetime.fromisoformat(db.retention_base_iso(order))`) |
| `library_api.py` | `ba5fe64d` → `c7da7b82` | 26,558 → 26,658 | `_order_open_state` 168~179행(178행 `base = _dt(db.retention_base_iso(order))`) |
| `maintenance.py` | `5f664836` → `76a89c28` | 15,271 → 15,772 | docstring·파기 주석에 기준 명시(파기 조회는 `db.list_purgeable` 그대로) |
| `templates/report.html` | `de32cf28` → `fd7e0498` | 19,626 → 19,631 | **112행 1줄만** — 다시 열어 보는 링크는 **처음 받은 날부터** |
| `templates/report_expired.html` | `a49e925f` → `5334eb11` | 1,882 → 1,887 | **21행 1줄만** — 처음 받은 날부터 |
| `templates/screen.html` | `54c794dd` → `2751a2b5` | 34,661 → 34,671 | **264행·409행 2줄만**(18:4x 추가) — 처음 받은 날부터 |

- **그대로 둔 것(결제 기준이 맞는 곳)**: 결제 후 24시간 자동환불 SLA(`app.py` 358 `paid_at`) · `db.list_sla_exceeded`(701행)·`db.list_delay_exceeded`(722행) `COALESCE(paid_at, created_at)` — "결제 후 SLA" 지지 보관 기간 아니다. `public_order` 응답 키 변화 0.
- `i18n/` 폴더 · `mail_i18n.py` · `cities.py` · `paypal` · `LANG_INDEX_FILE` · `site_index_path_for` · `hold_reason` · ja/en 템플릿 분기 = **0건** (A3~A5 자동 grep).
- `patch/DIFF_vs_live.patch` **210줄** (md5 `393e7a979a43f5370b6983bd3e30a70e`) · `patch/checkout/` 8파일 사본 · `qa/patch_manifest.json`(바뀐 8 · 동일 19 · 제거 0 · 추가 0).

### 1-a. `templates/screen.html` 2곳 — 18:4x 클로드 요청으로 반영 완료
- 라이브 `screen.html` **264행**(v18wrap 분기) · **409행**(일반 분기) 의 `다시 열어 보는 링크는 결제일로부터 {{ retention_days }}일 동안 열려요.` → **`처음 받은 날부터`** 로 2줄만 교체(줄 수 431 동일 · 나머지 429줄 0바이트 동일 · `결제일로부터` 0 · `처음 받은 날부터` 2).
- 클로드 요청: 「한국 30일 사본에 `screen.html` 264행과 409행도 「처음 받은 날부터」로 같이 고쳐 주세요. 메일과 화면 말이 다르면 손님이 헷갈려요」 (Discord `1586678637262938242` 2026-12-27 18:34:26 KST).
- KO 렌더 `screen::order` 에서 `다시 열어 보는 링크는 처음 받은 날부터 30일 동안 열려요.` 확인 · 전체 19종 렌더 중 「결제일로부터」 **0**.

### 1-b. 메일 본문 문구
- `delivery.py` 메일 문구 `다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요` — 발송 당일 메일에 오는 글이라 '처음 받은 날 = 오늘'과 일치. 그대로 둠(v6 도 동일 판단).

## 2. 검증 — **64 PASS / 0 FAIL** (`scripts/test_ko_30d_split.py` → `qa/unit_tests.json`)

### A. 분리 검증 (11)
- A1 라이브 스냅샷 27파일 md5 = 라이브 서버 md5 · A2 파일 목록 동일(추가·제거 0 · 바뀐 8 · 동일 19) · A3 해외 산출물 0(i18n/·mail_i18n.py·cities.py 없음) · A4 해외·PayPal 키워드 grep 0 · A5 ja/en 템플릿 분기 0
- A6 `report.html` = 112행 1줄만(줄 수 동일) · A7 `report_expired.html` = 21행 1줄만 · A8 `screen.html` = 264·409행 2줄만(줄 수 431 동일 · 나머지 429줄 0바이트 동일)
- A9 기준 코드(COALESCE SQL · retention_base_iso · app/delivery/library 3곳 호출 · list_purgeable f-string) · A10 SLA `COALESCE(paid_at, created_at)` 2곳 유지 · A11 patch 사본 = out 0바이트 동일 · DIFF 210줄

### B. 기존 KO 회귀 (7) — `scripts/render_ko_split.py live|patched` → `qa/renders/`
- 라이브(base/live) vs 패치(out)에 같은 가상 주문 시드(`ko_order_seed.json` · 2026-12-27 08:30Z 고정 시각)로 **KO 렌더 19종**: `report::` 9종(order·expired·refunded·pending·failed·cancelled·hold_review·screen_failed·opened) + `api_order`·`api_expired`·`api_screen_expired`·`api_screen_refunded`·`api_lookup_expired`·`404`·`404_handler`·`screen::order`·`expired_screen::expired`·`refunded_screen::refunded`
- **B1** 바뀐 것 = report 8종 + `screen::order` + `expired_screen::expired` (새 문구 10회) · 나머지 9종 0바이트 동일 · **B2** 「처음 받은 날부터」→「결제일로부터」 되돌리면 **19/19 0바이트 동일** · **B3** 남은 「결제일로부터」 **0** · **B4** 상태코드 19/19 동일(200/410/404/400) · **B5·B6** 렌더 내용 확인(`report::order`·`report::expired` `<b>30일</b>` · `screen::order` `처음 받은 날부터 30일 동안 열려요`)
- **B7 기존 KO 테스트**(2026-12-23 `checkout-server/tests` 6개를 라이브 스냅샷·패치에 각각 실행 · `qa/old_ko_tests.json`): `test_delay_alert` **41/41 PASS** · `test_operator_alert_discord` **37/37 PASS** · 나머지 4개(draft_codes·lookup_open·refund_guard·sensitive_consent)는 **라이브 원본에서도 똑같이 실패** — 12/23 이후 코드 변경으로 낡은 테스트이고 패치 영향 0 (라이브·패치 결과 6/6 동일).

### C. 30일 신규 (29) — 마이그레이션 + 3시나리오 + 경계
| 시나리오 | 결과 |
|---|---|
| **C0 마이그레이션** | 라이브 스키마 그대로의 기존 DB(주문 1행) → `db.init_db` → `first_delivered_at` 컬럼 자동 추가 · 기존 행·값 보존 · 새 컬럼 NULL · `init_db` 3회 호출 멱등 |
| **C1 ① 결제 후 2일 지연 발송** | 발송 성공 → `first_delivered_at` = 지금(=`email_sent_at`) · 결제 32일 전·발송 29일 22시간 전 → `is_expired` False · `/report` 200 · `list_purgeable` 미포함 · maintenance 미파기 / 발송 30일+1분 → True · 410 · 포함 · 실제 파기(`purge_reason=retention_expired` · `birth_json {}`) · 경계 29일 23:59 아님 / 정확히 30일 만료(`>=`) |
| **C2 ② 재발송·재열람 불변** | 첫 발송 기록 → 재발송 #1(attempts 2 · `email_sent_at` 갱신 · sink +1) → `first_delivered_at`·만료일 그대로 → 재발송 #2 + 재열람(`/report`·`/report/screen` 200 · attempts 3) → 그대로 · 지금(29일) 아님 / NOW+2일(31일) 만료 · 파기 대상 아님 |
| **C3 ③ 옛 주문 폴백** | OLD-31D(NULL·paid 31일)→만료 / OLD-29D→아님 / CREATED-31(paid NULL·created 31일)→만료 / CREATED-29→아님 / FIRST-WIN(paid 40일·처음 5일)→아님(200) / FIRST-OLD(paid 5일·처음 31일)→만료(410) — app·delivery·library·list_purgeable **전부 일치** |
| **C4 파기** | `purge_expired_orders(NOW)` → 만료 3건만 파기 · paid 40일이라도 처음 5일은 보존(200) |
| **C5 mock backdate** | `daysAgo 10` → `first_delivered_at`·`paid_at` 함께 10일 전 이동 |
| **C6 발송 실패** | not_configured → `first_delivered_at` NULL 유지 · 키 등록 뒤 재발송 성공 → 그때가 `first_delivered_at`(= `email_sent_at`) |

### U. URL 구조 체크 (16) — `scripts/check_i18n_urls.py` → `qa/i18n_urls_checks.json` (16/16 PASS · 아래 §3)

## 3. 해외(JA/EN) 첫 화면 URL 구조 — **1안 `https://paljagyeol.com/index.ja.html` · `/index.en.html`**

전문: **`docs/URL_STRUCTURE_JA_EN.md`** · 데이터: `qa/entry_paths.json` · 사본: `out/site_urls/index.ja.html`(`3810854e` · 1,114,529B) · `out/site_urls/index.en.html`(`c7d550a9` · 1,098,864B)

| 기준 | 1안 `/index.ja.html`·`/index.en.html` | 2안 `/ja/`·`/en/` |
|---|---|---|
| nginx (`try_files $uri $uri/ $uri.html =404;`) | `$uri` 파일 그대로 200 — **수정 0** | 폴더 두면 서빙은 되지만 아래 자산 문제 |
| `config.py LANG_INDEX_FILE` `{"ja":"index.ja.html","en":"index.en.html"}` | **기본값과 일치** — env 0 (`SITE_INDEX_PATH.parent/index.ja.html` = `pages-repo/index.ja.html`) | env `SITE_INDEX_PATH_JA/EN` 추가 필요 |
| 상대경로 자산 (v3.2 빌드는 전부 상대경로 · 루트절대 0) | 루트라서 그대로 동작 — **빌드 수정 0** | `/ja/img/…` 404 → `<base href="/">` 또는 절대경로화(+ pdfgen file:// 확인) |
| v6 `report_hold.html` 44행 링크 `…/index.{{ lang }}.html` | **이미 일치 — 수정 0** | `…/{{ lang }}/` 로 수정 |
| PayPal return URL (`done.html?paypal=1` 기본) | 구조 무관 · 언어 유지 필요 시 `&lang=ja|en` | 동일 |
| 캐시 (7일 정규식은 css/js/이미지/폰트만 · `.html` 미포함) | 동일(ETag/Last-Modified 재검증) | 동일 |
| SEO | 고유 URL + canonical + hreflang 가능(`.html` 접미사 순위 영향 0) | `/ja/` 가 더 짧음 — 약간 우세 |

- **정적 진입 경로 안내표(1안)**: ko `index.html`(`697f7486`, 현행) / ja `/var/www/paljagyeol/index.ja.html` + `/opt/paljagyeol/pages-repo/index.ja.html` / en `…/index.en.html` + `…/pages-repo/index.en.html` — 두 폴더에 같은 파일 복사(현행 index.html 배포 방식과 동일) · nginx reload·서버 재시작·env 변경 없음.
- **⚠️ 공개 전 필수(두 안 공통)**: v3.2 JA/EN 빌드는 **본문만 번역** — `<html lang="ko">` · KO `<title>`/description · canonical `https://paljagyeol.com/` · og:url KO · **hreflang 0** · JS 공유 문구 KO 1곳(`팔자결에서 내 사주 무료 풀이를 봤어요`). → 헤드 6곳 + hreflang 3줄(x-default 포함) + `sitemap.xml` JA/EN URL 추가 + 라이브 `index.html` 헤드 hreflang 3줄. JA/EN 제안 문안은 `CHANGELOG_V3.md` §5·`I18N_PLAN.md` §3.2 값(클로드 감수).
- 라이브 실측(17:13): `/var/www/paljagyeol` 에 ja/en 파일·폴더 없음 · `sitemap.xml` KO 4 URL · `i18n/manifest.json` en/ja `file:null`/`todo`(구 `?lang=` 부트 잠들어 있음 — 충돌 없음).

## 4. 산출물 (`work/paljagyeol/ko-30d-split-2026-12-27/`)

| 경로 | 내용 |
|---|---|
| `base/live/checkout/` | 라이브 스냅샷 27파일(2026-12-27 17:13:46 KST · md5 라이브 일치) |
| `out/checkout/` | 순수 KO 30일 패치 사본(라이브 + 8파일) |
| `out/site_urls/index.ja.html` · `index.en.html` | JA/EN 첫 화면 사본(v3.2 빌드 그대로 · 헤드 교체 전) |
| `patch/DIFF_vs_live.patch` · `patch/checkout/` | 210줄 diff · 바뀐 8파일 사본 |
| `docs/URL_STRUCTURE_JA_EN.md` · `docs/live_nginx_paljagyeol.conf.txt` | URL 구조 제안 · 라이브 nginx 설정 사본(md5 `46774f29`) |
| `inputs/live_site/` | 라이브 index.html(`697f7486`) · done/terms/refund/privacy · robots · sitemap 사본 |
| `qa/` | `unit_tests.json`(64/0) · `patch_manifest.json` · `live_snapshot.json` · `live_unchanged_recheck.json` · `i18n_urls_checks.json` · `entry_paths.json` · `old_ko_tests.json` · `renders/`(`live_ko_outputs.json`·`patched_ko_outputs.json`·`ko_order_seed.json`) · `post_result.json` |
| `scripts/` | `snapshot_live_ko.py` · `make_patch_ko_30d.py` · `render_ko_split.py` · `check_i18n_urls.py` · `test_ko_30d_split.py` · `post_discord_report_ko30.py` |
| `discord/post_result.json` | Discord 게시 결과 |

## 5. 남은 것 · 결정 필요
- **라이브 무변경** — 배포는 형준님 승인 후(분리 사본이라 해외 v6 와 무관하게 먼저 올릴 수 있음).
- **`screen.html` 2곳** 「결제일로부터」 — 18:4x 클로드 요청으로 반영 완료(§1-a · §6).
- **JA/EN 헤드 문안**(title·description) + hreflang·sitemap — 클로드 감수 후 빌드에 반영(§3).
- JA/EN 첫 화면 공개 시 `index.ja.html`·`index.en.html` 두 폴더 복사가 전부(nginx·env·템플릿 수정 0).

---

## 6. 18:4x 갱신 — `templates/screen.html` 264·409행 2줄 추가 (클로드 요청) · 64 PASS / 0 FAIL

> 요청: 클로드 Discord `1586678637262938242` (2026-12-27 18:34:26 KST) — 「한국 30일 사본에 `screen.html` 264행과 409행도 「처음 받은 날부터」로 같이 고쳐 주세요」
> 라이브 무변경(사본 전용 · 배포 없음) · 기준 스냅샷은 17:13 그대로(변경 없음)

| 항목 | 내용 |
|---|---|
| 바뀐 파일 | `templates/screen.html` `54c794dd` → **`2751a2b5`** (34,661 → 34,671B) · **264행·409행 2줄만** · 줄 수 431 동일 · 나머지 429줄 0바이트 동일 |
| 내용 | `다시 열어 보는 링크는 결제일로부터 {{ retention_days }}일 동안 열려요.` → `다시 열어 보는 링크는 처음 받은 날부터 {{ retention_days }}일 동안 열려요.` (2곳) |
| 패치 재생성 | `scripts/make_patch_ko_30d.py` 실행 — 바뀐 **8파일** · 동일 **19파일** · 추가·제거 0 · `patch/DIFF_vs_live.patch` **210줄** (md5 `393e7a979a43f5370b6983bd3e30a70e`) |
| 렌더 diff 입증 | `render_ko_split.py patched` 재실행 → 19종 중 **10종**만 변경(report 8 · `screen::order` · `expired_screen::expired`), 9종 0바이트 동일 · 「처음 받은 날부터」 10회 · 「결제일로부터」 **0** · 문구 되돌리면 19/19 0바이트 동일 |
| 검증 | `scripts/test_ko_30d_split.py` 재실행 — **64 PASS / 0 FAIL** (`qa/unit_tests.json`) · A2(바뀐 8/동일 19) · A8(screen.html 264·409 2줄) · A11(210줄) · B1/B3/B6 갱신 PASS |
| 푸시 · Discord | `qa/ko_30d_and_i18n_urls` 푸시 `1d18cdd` · Discord `#머니마니머니` 게시 **`1586681550425161764`** (18:5x KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,729자 · 개인정보 0 · 비용 미표기) |
| 라이브 무변경 | 이 작업은 로컬 사본만 수정 · 라이브 서버·DB·nginx·env 수정 0 (17:13 스냅샷 그대로) |

---

## 7. 19:5x 갱신 — 「참고용」 6곳 제거 (클로드 요청 · `1586684045612294205`) · 67 PASS / 0 FAIL

> 요청: 클로드 Discord `1586684045612294205` (2026-12-27 18:55:55 KST) — 「같은 파일들에 「참고용」이 6곳 남아 있어요. 형준님이 쓰지 말라고 하신 말이에요. · `report.html` 115, `screen.html` 265와 410, `newyear_report.html` 90과 108: 「방향을 살피는 참고용 이야기」 → 「방향을 살피는 이야기」 · `newyear_screen.html` 9: 「참고용 풀이예요」 → 「풀이예요」 … 새 md5만 알려 주세요」
> 라이브 무변경(사본 전용 · 배포 없음) · 기준 스냅샷은 17:13 그대로(변경 없음) · 참고용 제거는 `out/checkout` 사본에만 · `base/live` 스냅샷의 「참고용」 6곳은 기준 보존을 위해 그대로

| 항목 | 내용 |
|---|---|
| 바뀐 파일 (6곳) | `templates/report.html` `de32cf28` → **`e35d8944`** (19,626 → 19,621B · 115행) · `templates/screen.html` `54c794dd` → **`a6ee8c92`** (34,661 → 34,651B · 265·410행) · `templates/newyear_report.html` `69ec1153` → **`3d87b052`** (7,436 → 7,416B · 90·108행) · `templates/newyear_screen.html` `6f8e8414` → **`9416e00f`** (1,529 → 1,519B · 9행) |
| 18:4x 수정분(그대로) | `templates/report.html` 112행 · `templates/screen.html` 264·409행 「결제일로부터」 → 「처음 받은 날부터」 · `templates/report_expired.html` 21행 · 코드 5파일(`app.py` `02bec1ae` · `db.py` `40b4f8c6` · `delivery.py` `36f8ffca` · `library_api.py` `c7da7b82` · `maintenance.py` `76a89c28`) 그대로 |
| 바뀐 줄 (라이브 대비) | report.html **112·115행 2줄만**(327줄 동일 · 112 결제일로부터→처음 받은 날부터 · 115 참고용 제거) · screen.html **264·265·409·410행 4줄만**(431줄 동일 · 나머지 427줄 0바이트 동일) · newyear_report.html **90·108행 2줄만**(112줄 동일) · newyear_screen.html **9행 1줄만**(9줄 동일) |
| 사본 전체 | `out/checkout` 27파일 전체 「참고용」 **0건** (A8c) · 라이브 스냅샷 6곳 그대로(A8d) · 렌더 19종 중 「참고용」 **0** (라이브 8 → 패치 0, B1) |
| 패치 재생성 | `scripts/make_patch_ko_30d.py` 실행 — 바뀐 **10파일** · 동일 **17파일** · 추가·제거 0 · `patch/DIFF_vs_live.patch` **246줄** (md5 `58587940aa4bbd231041fed09d31131d`) · `patch/checkout/` 10파일 사본 갱신 |
| 렌더 재실행 | `render_ko_split.py live` · `patched` 재실행 → 19종 중 바뀐 10종 그대로(report 8 · `screen::order` · `expired_screen::expired`) · 9종 0바이트 동일 · 「처음 받은 날부터」 10회 · 「결제일로부터」 0 · 「참고용」 0 · 두 문구 되돌리면 19/19 0바이트 동일 |
| 검증 | `scripts/test_ko_30d_split.py` 재실행 — **67 PASS / 0 FAIL** (`qa/unit_tests.json`) · A2(바뀐 10/동일 17) · A6(report 112·115) · A8(screen 4줄) · A8b(newyear_report 90·108 · newyear_screen 9) · A8c(참고용 0) · A8d(라이브 6곳) · A11·H1(246줄) · B1~B3 갱신 PASS |
| 새 md5 요약 | `report.html` **`e35d8944`** · `screen.html` **`a6ee8c92`** · `newyear_report.html` **`3d87b052`** · `newyear_screen.html` **`9416e00f`** · `report_expired.html` **`5334eb11`** · DIFF **`58587940`** |
| 라이브 무변경 | 이 작업은 로컬 사본만 수정 · 라이브 서버·DB·nginx·env 수정 0 (17:13 스냅샷 그대로) |
| 푸시 · Discord | ✅ `qa/ko_30d_and_i18n_urls/` 푸시 `5016916` · Discord `#머니마니머니` 게시 **`1586689213397606515`** (2026-12-27 19:1x KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,459자 · 캡처 2장 · 개인정보 0 · 비용 미표기 · 라이브 무변경) |
