# 🌏 해외(JA/EN) 서버 v6 — 30일 기준 = 처음 받은 때(first_delivered_at) + 번역 2파일 교체 + KO 문구 2곳

> 2026-12-27 16:36~16:5x KST · 피클 · **라이브 무변경(사본 전용 · 배포 없음)**
> 작업 폴더 `work/paljagyeol/overseas-server-v6-2026-12-27/` · qa 브랜치 `qa/overseas_server_v6/` · Discord 게시 `1586651887153979454`
> 기준: `overseas-server-v5-2026-12-27/out/checkout` (v5) · v5 와 바뀐 파일 **9개**, 나머지 23개 0바이트 동일 · 제거 0
> 요청 출처: 클로드 Discord `1586648328089632869`(2026-12-27 16:33:59 KST) — 30일은 글이 아니라 서버를 고치는 쪽으로 · 번역 2파일 교체

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | **30일 기준 = 처음 받은 때** | ✅ 새 컬럼 `orders.first_delivered_at`(메일이 **처음** 나간 시각 · `db.complete_email` 에서 `COALESCE(first_delivered_at, ?)` 로 **최초 1회만** 기록). 재발송·재열람해도 불변 |
| 2 | **옛 주문 폴백** | ✅ `first_delivered_at` NULL → `paid_at` → `created_at` (`COALESCE(first_delivered_at, paid_at, created_at)`). **backfill 없음** — 라이브 9건은 전부 NULL 로 두고 paid_at 폴백(실측 `email_sent_at − paid_at` = **6~25초**) |
| 3 | **판정 4곳 + 파기 동일 기준** | ✅ `app.py is_expired`(260행) · `delivery.py _expired`(51행) · `library_api.py _order_open_state`(178행) = `db.retention_base_iso()` · `db.list_purgeable` SQL(670행) = `COALESCE(...)` · `maintenance.purge_expired_orders` 는 그 조회를 그대로 호출(문서·주석 갱신) |
| 4 | **KO 문구 2곳** | ✅ `templates/report.html` 421행 · `templates/report_expired.html` 47행 `결제일로부터` → `처음 받은 날부터` — **각 1줄만** 변경. KO 렌더 22종은 문구 되돌리면 22/22 0바이트 동일 |
| 5 | **번역 2파일 교체** | ✅ Discord `1586648328089632869` 첨부 2파일 그대로 (`mail_refund` md5 `ad63a11e…` 59키 · `report_hold` md5 `a28e0472…` 76키). 「お届けした日から」 / `from the day we deliver` 통일 · 옛 「お支払いの日から / day of payment」 **0** · `hold.p1` 제거(v5 화면에서 이미 안 씀) |
| 6 | **검증** | ✅ **117 PASS / 0 FAIL** (기존 v5 단위검사 반영 + 30일 신규 3시나리오 + 마이그레이션) · ja/en 렌더 한글 **0** · 「お届けした日から」/「from the day we deliver」 확인 · KO 2곳만 · DIFF 246줄 |
| 7 | **마이그레이션·롤백** | ✅ `ALTER TABLE ADD COLUMN first_delivered_at TEXT`(nullable) 1회성·무중단 추가 — 기존 행·값 보존, 값은 NULL. 롤백 = 이전 9파일 복원만(새 컬럼은 구 코드가 무시 · 데이터 손실 0) |
| 8 | **푸시 · Discord 보고** | ✅ `qa/overseas_server_v6/` 푸시 · Discord `#머니마니머니` 게시 **`1586651887153979454`** (`[🍌피클]` · 클로드·뮤즈 멘션 · 1,648자 · 개인정보 0) |

---

## 1. 30일 기준 = 처음 받은 때(`first_delivered_at`)

### 1-a. DB (신규 컬럼 · 자동 마이그레이션)
| 위치 | 내용 |
|---|---|
| `db.py` **77행** (SCHEMA `orders`) | `first_delivered_at TEXT` — 풀이가 준비되어 메일이 처음 나간 시각 = 30일 보관 기준 · 재발송·재열람 시 갱신 금지 |
| `db.py` **208행** (`_MIGRATE_COLUMNS["orders"]`) | `"first_delivered_at": "TEXT"` — 기존 DB 파일에 `_migrate()` 가 `ALTER TABLE orders ADD COLUMN` 으로 자동 추가(멱등) |
| `db.py` **589~607행** (`complete_email`) | `… first_delivered_at=COALESCE(first_delivered_at, ?), …` — **메일 발송 성공** 시에만 기록, 이미 값이 있으면 절대 덮어쓰지 않음 |

### 1-b. 기록 지점 (실제 발송 경로)
- `delivery.deliver(token)` → 메일 성공 → `db.complete_email(...)` → `email_status='sent'`, `email_sent_at=now`, **`first_delivered_at=COALESCE(first_delivered_at, now)`**.
- 발송 **실패·미설정**(`failed` / `not_configured`)은 `fail_email` 경로라 `first_delivered_at` 을 건드리지 않는다 → 키 등록·재시도 뒤 **성공한 첫 발송**이 기록된다.
- 재발송(`ops/resend_email.py` → `delivery.deliver` 재실행, 또는 `email_status` 를 `queued` 로 되돌린 재발송): `email_sent_at`·`email_attempts` 는 갱신되지만 `first_delivered_at` 은 `COALESCE` 로 **처음 값 유지** → 만료일 불변.
- 재열람(`GET /report/<token>`, `/report/<token>/screen`): `first_opened_at` 만 1회 기록, `first_delivered_at` 과 무관.

### 1-c. 판정·파기 — 모두 같은 기준 시각
| 위치 | 줄 | 로직 |
|---|---|---|
| `app.py` `is_expired` | **260** | `base = _dt(db.retention_base_iso(o))` → `(now - base) >= timedelta(days=days)` |
| `db.py` `retention_base_iso` | **652–655** | `o.get("first_delivered_at") or o.get("paid_at") or o.get("created_at")` — 폴백 순서 한 곳 |
| `db.py` `list_purgeable` | **670** | `AND {RETENTION_BASE_SQL} <= ?` · **649행** `RETENTION_BASE_SQL = "COALESCE(first_delivered_at, paid_at, created_at)"` |
| `maintenance.py` `purge_expired_orders` | **60–70** | `cutoff = now - days` → `db.list_purgeable(cutoff)` 그대로(같은 COALESCE) — 문서·주석에 기준 명시 |
| `delivery.py` `_expired` | **51** | `datetime.fromisoformat(db.retention_base_iso(order))` — 발송 가드도 같은 기준 |
| `library_api.py` `_order_open_state` | **178** | `base = _dt(db.retention_base_iso(order))` — '내 풀이 보관함' 열람 가능 판정도 같은 기준 |

**그대로 둔 것(결제 기준이 맞는 곳)**: 결제 후 24시간 자동환불 SLA(`app.py` 418–420 `paid_at`) · `db.list_sla_exceeded`(682행) · `db.list_delay_exceeded`(703행) — "결제 후 1시간/24시간" 지연·실패 기준이지 보관 기간이 아니다. `public_order` 응답 키도 변화 0(KO 렌더 bytes 영향 없음).

### 1-d. mock 테스트 경로
- `app.py` **1321–1322** `POST /api/mock/orders/<token>/backdate` 가 `first_delivered_at` 도 함께 과거로 돌린다(만료 테스트 호환 · mock 전용).

### 1-e. 라이브 실측 (읽기 전용 · 2026-12-27 16:46 KST · `qa/live_readonly_v6.json`)
- 라이브 `checkout/` 안에 `first_delivered_at` **0건**(grep 빈 결과) · `app.py is_expired` 207행 `paid_at or created_at` 그대로 · `db.py list_purgeable` 639행 `COALESCE(paid_at, created_at)` 그대로 → **라이브 무변경 확인**.
- env `/etc/paljagyeol/checkout-server.env`: `REPORT_RETENTION_DAYS=30` · `MAINTENANCE_INTERVAL_SECONDS=3600`.
- 라이브 DB `/var/lib/paljagyeol/data/checkout.db`: 주문 **9건** · `first_delivered_at` 컬럼 없음 · `email_sent_at` 9/9 · `email_status='sent'` 9/9 · `paid_at` 9/9 · 파기 0건.
  - 첫 결제 `2026-12-23T07:04:50Z` → 현재 기준 첫 파기 예정 **2027-01-22 16:04 KST** (클로드가 말한 1월 22일과 일치).
  - `email_sent_at − paid_at` = **6~25초** → 옛 주문 9건은 `first_delivered_at` NULL → `paid_at` 폴백이어도 실질 차이 ≤25초. **backfill 하지 않음**(요청대로 "그 시각이 없는 옛 주문은 결제한 때").

## 2. 번역 2파일 교체 (Discord `1586648328089632869`)

| 파일 | v5 → v6 | 크기 | 키 (ja/en) | 바뀐 키 (ja·en 각각) |
|---|---|---|---|---|
| `i18n/mail_refund_ja_en.json` | md5 `e4f7f256…` → **`ad63a11e…`** (첨부 ID `1586648327431389334`) | 9,945 → **9,958B** | 59 × 2 | `expired.p1` **1개만** |
| `i18n/report_hold_ja_en.json` | md5 `58a3a3d7…` → **`a28e0472…`** (첨부 ID `1586648327762481325`) | 12,919 → **12,650B** | 77 → **76** × 2 | `report.foot.retention` 변경 · `hold.p1` **제거** |

- 두 파일 모두 `inputs/` 원본과 **0바이트 동일**(md5·sha256 은 `qa/inputs_meta.json`).
- 「お届けした日から」 / `from the day we deliver` 통일 확인 4곳:
  - `ja.expired.p1` = 「ご注文のリンクは、**お届けした日から**{retention_days}日間だけ開きます。」
  - `en.expired.p1` = `Links stay open for {retention_days} days from the day we deliver your reading.`
  - `ja.report.foot.retention` = 「リンクは、**お届けした日から**<b>{retention_days}日間</b>だけ開きます。…」
  - `en.report.foot.retention` = `This link stays open for <b>{retention_days} days</b> from the day we deliver your reading. …`
- 옛 문구 「お支払いの日から」/「day of payment」 = 합친 135키×2 에서 **0건**.
- `hold.p1` 제거는 v5 화면(`report_hold.html` ja/en 분기)에서 이미 그 문단을 뺐으므로 **템플릿 영향 0**(`mi18n.has(lang,'hold.p1')` False · 옛 문장 렌더 0).
- 메일 본문 `email.text.screen.bullet1` · `email.html.note.days` 4키의 「今日から」/「from today」 는 **그대로**(발송 당일 메일에 오는 글이라 '처음 받은 날 = 오늘' 과 어긋나지 않음 · 클로드 미변경).
- 환불 안내 `out/site/refund.{ja,en,ko}.html` 는 `refund.*` 키 무변경이라 v5 와 **동일**(재렌더 대조 SAME) → 교체 불필요.

## 3. KO 문구 2곳 (사본에만 · 라이브 미반영)

| 파일 | 줄 | v5 | v6 |
|---|---|---|---|
| `templates/report.html` | **421** | 다시 열어 보는 링크는 **결제일로부터** <b>{{ retention_days }}일</b> 동안만 열려요. | 다시 열어 보는 링크는 **처음 받은 날부터** … |
| `templates/report_expired.html` | **47** | 이 주문의 다시 보기 링크는 **결제일로부터** <b>{{ retention_days }}일</b> 동안만 열려요. | 이 주문의 다시 보기 링크는 **처음 받은 날부터** … |

- 두 파일 모두 **딱 1줄**만 다르고 줄 수 동일 · `report.html`·`report_expired.html` 의 **ja/en 분기는 v5 와 0줄 차이**(해외 화면은 번역 JSON 으로만 문구가 바뀜) · `report_hold.html` 0바이트 동일.
- KO 렌더 22종(v5 base 대조 · `qa/renders/v5_ko_outputs.json` vs `v6_ko_outputs.json`): 13종 0바이트 동일 · 9종(`report::*` 8 + `expired_screen::expired`)은 `처음 받은 날부터`→`결제일로부터` 로 되돌리면 **22/22 0바이트 동일** · 새 문구 9회 · 남은 `결제일로부터` 는 `screen.html`(990 화면 페이지) 2곳뿐 — **범위 밖이라 손대지 않음**(§8).

## 4. 바뀐 파일 9개 (v5 → v6)

| 파일 | v5 md5 → v6 md5 | 크기 | 내용 |
|---|---|---|---|
| `db.py` | `5e61b638…` → `73cdde1b…` | 39,006 → 40,631 | SCHEMA·이주 `first_delivered_at` · `complete_email` COALESCE · `RETENTION_BASE_SQL`·`retention_base_iso` · `list_purgeable` SQL |
| `app.py` | `5da097c3…` → `d2585c6a…` | 86,717 → 87,266 | `is_expired` → `db.retention_base_iso` · mock backdate `first_delivered_at` 이동 |
| `delivery.py` | `84c445f3…` → `91fb5f15…` | 15,630 → 15,794 | `_expired` → `db.retention_base_iso` |
| `library_api.py` | `ba5fe64d…` → `f9b0c13c…` | 26,558 → 26,664 | `_order_open_state` → `db.retention_base_iso` |
| `maintenance.py` | `5f664836…` → `36d2becf…` | 15,271 → 15,784 | 기준 주석·문서(파기 조회는 `db.list_purgeable` 그대로) |
| `templates/report.html` | `1b3fc18a…` → `48740fa8…` | 37,843 → 37,848 | KO 421행 1줄 (`처음 받은 날부터`) |
| `templates/report_expired.html` | `44444e8a…` → `2ff09b80…` | 3,695 → 3,700 | KO 47행 1줄 (`처음 받은 날부터`) |
| `i18n/mail_refund_ja_en.json` | `e4f7f256…` → `ad63a11e…` | 9,945 → 9,958 | 첨부 교체 (`expired.p1` 2키) |
| `i18n/report_hold_ja_en.json` | `58a3a3d7…` → `a28e0472…` | 12,919 → 12,650 | 첨부 교체 (`report.foot.retention` 2키 · `hold.p1` 제거) |

`patch/DIFF_vs_v5.patch` **246줄** (md5 `c2363a189a10013343948a04664547a3`) · `patch/checkout/` 바뀐 9파일 사본 · `qa/patch_manifest_v6.json`(변경 9 · 제거 0 · 동일 23).

## 5. 검증 — 단위 테스트 **117 PASS / 0 FAIL** (`scripts/test_overseas_server_v6.py` → `qa/unit_tests.json`)

- **A 입력·번역** A1–A7: md5·크기·키 수(76·59·합침 135) · `korean_leaks` [] · 「お届けした日から / from the day we deliver」 4곳 · 옛 문구 0 · v5→v6 키 차이 = 각 언어 `hold.p1` 제거 · `report.foot.retention`·`expired.p1` 변경뿐 · `{retention_days}` 유지 · 메일 「今日から」 4키 그대로 (9)
- **B mail_i18n** 사업자 정보 2행(v5 그대로) · ko []
- **C report_hold** ja/en: 200 · notice · mailto · `hold.p1` 없음(옛 문장 0) · 전액환불 1회 · 메타(금액 ¥680/$4.99 · 19자 lt- 주문번호) · 사업자정보 2행 · 한글 0 · 두 notice 안 섞임 (18)
- **D report.html** ja/en: 200 · 라벨·금액·버튼·환불·재생성 · **retention 새 문구 그대로** · 「お届けした日から」/「from the day we deliver」 · 옛 문구 0 · JS 135키 · `regenLeft` · v5 유지(`.main font-family:inherit` · `.v.oid` · `report.err.*` · render() 뒤 errBox) · ja/en 분기 0줄 차이 · KO 1줄 · report_expired ja/en 0줄 · KO 1줄 · report_hold 0바이트 동일 (25)
- **E KO 회귀·파일·코드**: KO 렌더 22종 문구 되돌리면 22/22 0바이트 동일 · 바뀐 파일 9개/동일 23 · `is_expired`·`list_purgeable`·`complete_email` COALESCE·`delivery`·`library`·`maintenance`·SLA 유지·backdate·public_order 무변경 (10)
- **G 렌더 산출물** (`qa/renders/`): ja/en report·hold·expired·delayed·pdf 만료 — 한글 0 · 200/410 · 금액 · 19자 lt- · 새 문구 · 옛 문구 0 · 지연 발송(결제 40일 전·처음 10일 전) 200 (10)
- **N 30일 신규** (아래 5-a~e) (29)
- **H 패치** 매니페스트·사본 0바이트 동일·inputs_meta (11)

### 5-a. ① 결제 후 이틀 지연 발송 → 발송일 + 30일 전엔 만료/파기 아님, 이후에만
- 결제 2일 전 주문을 `delivery.deliver()` → `first_delivered_at` = 지금(=`email_sent_at`, paid_at 2일 전과 다름) · `email_status='sent'` (N1a–N1b)
- 결제 **32일 전** · 처음 받은 때 **29일 22시간 전** → `is_expired` False(paid_at 만 보면 만료였을 주문) · `/report` **200** · `/api/orders` 200 · `list_purgeable` **미포함** · `maintenance.purge_expired_orders(NOW)` **미파기** (N1c–N1e)
- 발송 **30일+1분** 경과 → 만료 True · `/report` **410** · `list_purgeable` 포함 · maintenance 실행 시 **purged_at·purge_reason=retention_expired·birth_json `{}`** 실제 파기 (N1f–N1g)
- 경계: 발송 29일 23시간 59분 → 아님 / 정확히 30일 → 만료(`>=`) (N1h)

### 5-b. ② 재발송해도 `first_delivered_at`·만료일 불변
- 첫 발송 → 기록(attempts 1) → (첫 발송이 29일 전이었다고 두고) **재발송 #1**: 실제 재발송(attempts 2 · `email_sent_at` 갱신 · sink 메일 +1) → `first_delivered_at` **그대로** · 만료일 그대로 (N2a–N2c)
- **재발송 #2 + 재열람**(GET /report · /report/screen 200) 후에도 그대로(attempts 3) (N2d)
- 만료 판정: 지금(29일) False · NOW+2일(31일) True — 재발송 시각으로 늘어났다면 False 였을 것 (N2e) · 지금 파기 대상 아님 (N2f)

### 5-c. ③ 옛 주문(first_delivered_at IS NULL) → paid_at 폴백 (없으면 created_at)
| 주문 | first | paid | created | 만료 | 앱·delivery·보관함·list_purgeable |
|---|---|---|---|---|---|
| OLD-31D | NULL | 31일 전 | 31일 전 | **True** | 전부 일치 (410) |
| OLD-29D | NULL | 29일 전 | 29일 전 | False | 전부 일치 (200) |
| CREATED-31 | NULL | NULL | 31일 전 | **True** | 전부 일치 |
| CREATED-29 | NULL | NULL | 29일 전 | False | 전부 일치 |
| FIRST-WIN | 5일 전 | 40일 전 | 40일 전 | False | 전부 일치 (200 · **파기 안 함**) |
| FIRST-OLD | 31일 전 | 5일 전 | 5일 전 | **True** | 전부 일치 (410) |

- `maintenance.purge_expired_orders(NOW)` → 만료 3건(OLD-31D·CREATED-31·FIRST-OLD)만 실제 파기 · paid 40일이라도 처음 5일이면 보존(200) (N3·N3a–N3c·N4)

### 5-d. 마이그레이션 (N0)
- **v5 스키마 그대로의 기존 DB**(주문 1행 포함) → `db.init_db` → `first_delivered_at` 컬럼 자동 추가 · 기존 행·값 보존 · 새 컬럼 NULL · `init_db` 두 번 호출 멱등 (N0a–N0b)

### 5-e. 기타 (N5–N6)
- mock backdate(daysAgo 10) → `first_delivered_at`·`paid_at` 함께 10일 전 이동 (N5)
- 발송 실패(not_configured) → `first_delivered_at` **NULL 유지** · 키 등록 뒤 재발송 성공 → 그때가 `first_delivered_at` (N6a–N6b)

### 5-f. 렌더 결과 (`qa/render_checks.json` · `qa/renders/`)
| 렌더 | 상태 | 한글 | 확인 문구 |
|---|---|---|---|
| `ja_report.html` · `ja_report_delayed.html` | 200 | 0 | 「リンクは、**お届けした日から**<b>30日間</b>だけ開きます。…」 · 옛 「お支払いの日から」 0 |
| `ja_report_expired.html` · `ja_expired_api.txt` | 410 | 0 | 「ご注文のリンクは、**お届けした日から**30日間だけ開きます。」 |
| `ja_report_hold_{city,review}.html` | 200 | 0 | `hold.p1` 없음 · 事業者情報 2행 |
| `en_report.html` · `en_report_delayed.html` | 200 | 0 | `This link stays open for 30 days **from the day we deliver** your reading. …` · `day of payment` 0 |
| `en_report_expired.html` · `en_expired_api.txt` | 410 | 0 | `Links stay open for 30 days **from the day we deliver** your reading.` |
| `en_report_hold_{city,review}.html` | 200 | 0 | `hold.p1` 없음 · Business information 2행 |

- 지연 발송 가상주문(결제 40일 전 · 처음 받은 때 10일 전)은 ja/en 모두 **200 재열람**(만료 아님).
- v6 는 ja/en 템플릿 0줄 차이(CSS·마크업 무변경)라 v5 의 390×844 캡처·오류 클릭 증거는 그대로 유효 — 캡처 재실행은 하지 않음.

## 6. 마이그레이션·롤백 안전성 (한 줄)
`ALTER TABLE orders ADD COLUMN first_delivered_at TEXT`(nullable) 자동·멱등 1회 추가로 기존 행·값을 바꾸지 않고(옛 주문은 NULL → paid_at 폴백), 롤백은 v5 9파일 복원만으로 끝난다(구 코드는 새 컬럼을 무시 · 되돌릴 데이터 변환 0).

## 7. 산출물 (`work/paljagyeol/overseas-server-v6-2026-12-27/` · qa `qa/overseas_server_v6/`)
| 경로 | 내용 |
|---|---|
| `out/checkout/` · `patch/` | v6 서버 사본(바뀐 9파일) · `DIFF_vs_v5.patch`(246줄) · `patch/checkout/` 9파일 |
| `out/site/` · `build/` | v5 그대로(refund 3종 재렌더 대조 SAME) · 테스트용 사이트 빌드 사본 |
| `base/v5/` | v5 사본(대조용 checkout + report/report_expired/report_hold/mail_refund/report_hold json) |
| `inputs/` | 새 첨부 2파일(원본 그대로) |
| `qa/renders/` | ja/en report · report_delayed · report_expired · expired_api · hold_city · hold_review · ko_order_seed · v5_ko_outputs · v6_ko_outputs |
| `qa/` | `unit_tests.json`(117/0) · `render_checks.json` · `render_meta.json` · `patch_manifest_v6.json` · `inputs_meta.json` · `live_readonly_v6.json` · `post_result.json` |
| `scripts/` | `test_overseas_server_v6.py` · `render_virtual_order_v6.py` · `ko_regression_base_v5.py` · `make_patch_v6.py` · `check_live_readonly_v6.py` · `post_discord_report_v6.py` |
| `discord/post_result.json` | Discord 게시 결과(메시지 id · 길이 · 멘션) |

## 8. 남은 것 · 범위 밖
- **라이브 무변경** — 해외 서버는 여전히 사본(v1~v6). 배포는 별도 결정(클로드 "첫 주문 파기가 1월 22일이니 그 전에 올라가면 돼요").
- **`templates/screen.html` 의 「결제일로부터」 2곳**(264·409행 · 990 화면 페이지) — 클로드가 지정한 문구 변경은 `report.html`·`report_expired.html` 2곳뿐이라 손대지 않았다(KO 렌더 `screen::order` 에만 옛 문구 잔존). 이제 서버 기준이 '처음 받은 날'이 됐으니 990 페이지도 같이 바꿀지 클로드·형준님 결정 필요.
- **옛 주문 backfill 없음** — 라이브 9건은 `first_delivered_at` NULL → `paid_at` 폴백(실측 차이 6~25초).
- **메일 본문 「今日から」/「from today」 4키** — 발송 당일 메일이라 '처음 받은 날 = 오늘' 과 일치, 클로드 JSON 그대로.
- **`screen.html`·`report_hold.html` 등 그 외 파일 23개 0바이트 동일** — 해외 ja/en 마크업 변경 0(v5 캡처·오류 클릭 증거 유효).
