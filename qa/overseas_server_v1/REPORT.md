# 🌏 해외(JA/EN) v3.1 서버 호환 사본 패치 — REPORT (overseas_server_v1)

> 2026-12-27 13:0x~13:3x KST · 피클 · **라이브 무변경(사본·단위 테스트·시뮬 전용)**
> 작업 폴더 `work/paljagyeol/overseas-server-v1-2026-12-27/` · qa 브랜치 `qa/overseas_server_v1/`
> 입력: 클로드 `new_cities_69.json`(1586588641210273862 · md5 `6cc80bad…` · 6,540B) · `mail_refund_ja_en.json`(1586585982944149595 · md5 `814d1ab5…` · 9,963B)
> 기준 서버: `bundle-v3-check-2026-12-27/base/live_now/` (12:14 스냅샷 · latpeed `35052c46` · pdfgen `9b2fa001` · app `39418ff9` · db `b3d9b802` · config `3aa16be5` · delivery `e2bef0ba` · worker `e9fcb3fc` · alerts `d369bf4a`) · 화면 `build/v31_ja.html` `b4ef7fe4` · `build/v31_en.html` `09ff44a9`

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | 도시 표 142곳(0~141) | ✅ 기존 한국 73곳 그대로 + 새 69곳(73~141) 추가 · `name`(data-c)/`ja`/`tz`/`lon` **화면 표·#nyC 선택지와 142/111 전수 일치** (`cities.py`) |
| 1-a | `Osaka` 오매칭 | ✅ 별칭 `"osaka":"도쿄"` **제거** → `Osaka` = **86번 도시**(`Asia/Tokyo` · 135.5) · `parse_city_text("Osaka") == ("Osaka", True)` |
| 1-b | `Washington, D.C.` 쉼표 파싱 | ✅ **쪼개지 않고 그대로 매칭** (`("Washington, D.C.", True)` · id 102 · `America/New_York` · −77.04) · `Washington DC`·`washington, d.c.`·`Washington D.C.` 도 같은 키 |
| 1-c | 모르는 도시 처리 | ✅ **결제 전** `/api/drafts` → **422 `INVALID_CITY`**(번호 미발급) · **결제 후** 웹훅(초안·직접 설문 모두) → 자동 계산 없이 **HOLD**(`hold_reason=CITY_UNRECOGNIZED` · `screen_status/pdf_status="hold"` · 큐 0 · 운영 알림) · 화면/재시도/재생성/조회 모두 차단·안내 |
| 1-d | 단위 테스트 | ✅ **62 PASS / 0 FAIL** — 기존 73곳 + 새 69곳(send·ja) + 별칭 회귀 + 모르는 도시(`Atlantis`·`999`…) 전수 + `/api/drafts` 111곳·73곳 실요청 + DB 마이그레이션 + 웹훅 2경로 |
| 2 | `#nyC` 도시 전달 시뮬 | ✅ v31_ja · v31_en **각 9/9 PASS + 한국어 0** (1990-06-15 23:30 서울≠도쿄·오사카 / 1990-02-04 00:30 서울≠뉴욕·LA·Washington, D.C. / 23:05 뉴욕≠Washington, D.C.) · 모르는 도시·도시 없음 → **오류로 중단**(서울 대체 0) · 한국 라이브 index(도시 칸 없음) 서울 회귀 PASS |
| 3 | `lang` 컬럼/전달 | ✅ `orders.lang NOT NULL DEFAULT 'ko'` · `orders.hold_reason` · `draft_codes.lang NOT NULL DEFAULT 'ko'` (+자동 ALTER) · `/api/drafts` `lang`(ko/ja/en·기본 ko·그 외 400) → 초안 → `orders.lang` · `_screen_newyear` 가 `site_index_path_for(lang)` 로 ja/en index 선택 + 해외 한국어 잔존 가드 |
| 3-a | `mail_refund_ja_en.json` | ✅ ja/en 각 59키 완전 일치 · 자리표시자 일치 · 한글 0 · **`ny_screen.footer1` 키 부재 → `.get("footer1","")` 로 빈 문자열**(오류 0·한국어 누출 0) · **`refund.s9/s10` 은 제목(h2)만** → 연락처·사업자 정보 연결 필요(아래 표) |
| 4 | Discord `#머니마니머니` 보고 | ⏳ 이 보고서와 함께 게시(아래 `discord/post_result.json`) |

---

## 1. 도시 표 · 별칭 · 모르는 도시

### 바뀐 코드 (`out/checkout/` · `patch/checkout/`)
| 파일 | live → 패치 md5 | 내용 |
|---|---|---|
| `cities.py` (신규) | — → `f033b927` | 142행 `CITY_TABLE` = `(id, name, en_label, ja_label, tz, lon)` · `CITY_NAMES/CITY_TZ/CITY_LON` · `city_key()`(NFKC·소문자·공백/구두점 제거) · `CITY_ALIASES_BY_KEY`(en/ja 표시 이름 + 한국어 통용 71개) |
| `latpeed.py` | `35052c46` → `bfb1095d` | `CITY_NAMES` 142곳(= cities) · `"osaka":"도쿄"` 삭제 · `parse_city_text` 재작성(미매칭 `(None, False)`) · `/api/drafts` `INVALID_CITY`·`lang` · 웹훅 도시 HOLD |
| `app.py` | `39418ff9` → `46c10203` | 도시 HOLD 안내(재열람 hold 페이지·화면 API 409 `CITY_HOLD`·retry/regenerate 409·조회 `pending_review`) · `public_order.lang/cityHold` · 초안 `lang` 전달 |
| `db.py` | `b3d9b802` → `5e61b638` | `orders.lang`·`orders.hold_reason`·`draft_codes.lang` + `_MIGRATE_COLUMNS` · `create_draft(lang=)` |
| `config.py` | `3aa16be5` → `401fc99f` | `site_index_path_for(lang)` — ko=`SITE_INDEX_PATH` · ja=`SITE_INDEX_PATH_JA` env 또는 같은 폴더 `index.ja.html` · en=`SITE_INDEX_PATH_EN`/`index.en.html` |
| `pdfgen.py` | `9b2fa001` → `515f4011` | `NEWYEAR_EXTRACT_JS` `#nyC` 선택(data-c 정확 일치 · 미매칭 예외) · `_newyear_birth_arg` `city` 포함 · `_screen_newyear` `order.lang` index + ja/en 한글 0 가드 |
| `alerts.py` | `d369bf4a` → `dcfe087f` | 이벤트 라벨 `city_unrecognized_hold` |
| `mail_i18n.py` (신규) | — → `a9695361` | `mail_refund_ja_en.json` 로더 · `t/fmt/has` · `ny_screen_footer1()` `.get("footer1","")` · `korean_leaks`/`title_only_keys` |
| `i18n/mail_refund_ja_en.json` | — → `814d1ab5` | 입력 그대로(수정 0) |
| `delivery.py`·`worker.py` | 변경 0 | — |

- 기준은 **live_now `35052c46`**(라이브 12:14 스냅샷). `bundle_conv_v1` 의 `latpeed 2cb64435` 는 live + `customParams.draft` 패치라 **합칠 때 수동 머지 필요**(같은 `_normalize_draft`/`normalize`/`inspect_payload`/`create_order_from_payload` 부근을 건드림 — `patch/DIFF_vs_live.patch` 597줄로 확인 가능).
- 화면 표와 대조: `v31_ja`·`v31_en` 의 `CITY` 표 `b`(142행, 두 빌드 동일) ↔ `cities.CITY_TABLE` 142/142 일치 · `#nyC` 111곳 `data-c`·ja/en 라벨 ↔ 표 111/111 일치 · `new_cities_69.json` 69/69 (`send`·`ja`·`tz`·`lon`) 일치. → `qa/city_table_142.json`

### `parse_city_text` (2026-12-27)
1. 비교 키 = `city_key(text)` — NFKC·소문자·공백/구두점(`. , ' · - _ / ( )`) 제거. `Washington, D.C.` → `washingtondc` (쉼표를 **쪼개는 코드 없음** — `flatten_forms`·`_s` 도 문자열 그대로 보존).
2. 이름 정확/접두(긴 이름부터) → 이름 포함 → 별칭(긴 것부터) → 없으면 **`(None, False)`**(서울 fallback 없음).
3. `Osaka` 는 이제 별칭이 아니라 **이름**으로 잡힌다(id 86 · `Asia/Tokyo` · 135.5). `도쿄`·`Tokyo` 는 8번 그대로.
4. 기존 한국 73곳 이름 + 기존 별칭 **전수 회귀 0**(osaka 제외) — `A6`/`A7`.

### 테스트 결과 (`scripts/test_overseas_server_v1.py` → `qa/unit_tests.json` · **62 PASS / 0 FAIL**)
| 묶음 | 내용 |
|---|---|
| A (15) | 표 142·화면 142/111 일치 · 기존 73 이름·별칭 전수 · `Osaka` 86 · `Washington, D.C.` 102·변형 3종 · 새 69 send/ja 전수 · 모르는 도시 7종 → `(None, False)` · `Atlanta`≠`Atlantis` |
| B (14) | `/api/drafts` 실요청: `#nyC` 111곳 → 200 & 저장 도시 일치 · 한국 73곳 → 200 · `Osaka`→`"Osaka"` · `Washington, D.C.`→그대로 · `Atlantis`/`999` → **422 `INVALID_CITY`**·번호 미발급 · `lang` ko/ja/en 저장·`fr` 400 `LANG_INVALID`·없음 ko · city 없음 → 기존 호환 서울 |
| C (4) | `orders.lang NOT NULL DEFAULT 'ko'` · `hold_reason` · `draft_codes.lang` · **기존(패치 전) DB 파일에 자동 ALTER + 기존 행 ko** |
| D (16) | 웹훅: 초안 `Osaka`+ja → paid·lang ja·city Osaka·queued·큐 1 · 초안 미매칭 → `screen_status=hold`·`hold_reason=CITY_UNRECOGNIZED`·큐 0·이벤트 `order_held_manual_review` · 화면 API 409 `CITY_HOLD` · retry/regenerate 409 · `/report` 200 보류 안내 · `/report/…/screen` 409 · 조회 `pending_review` · PDF 상품 `pdf_status=hold` · 직접 설문 `Washington, D.C.` → queued · 직접 설문 `Atlantis` → HOLD · 도시 질문 없는 기존 설문 → 서울 queued · 중복 결제 재전송 → 중복 주문 0 |
| E (9) | `mail_refund_ja_en.json` 59/59·자리표시자·한글 0 · `footer1` 부재 → `.get("","")` 0 · `footer2/name_suffix/h/title` 존재 · `s9/s10` 제목만 · `fmt` |
| F (5) | `site_index_path_for` ko/ja/en/모름 · env `SITE_INDEX_PATH_JA` · `_newyear_birth_arg.city`·시각 변환 · JS `#nyC` 사용 · `_screen_newyear` lang index |

### HOLD 동작(결제 후 모르는 도시) — 상세
- 판정 지점: `latpeed._order_from_draft`(초안 경로) · `latpeed.normalize`(직접 설문 경로). **값 자체가 없는** 기존 한국 설문(`city_raw` 없음)·기존 초안만 서울 유지(회귀 0). 값이 있는데 표에 없으면 HOLD.
- 주문: `status='paid'` 유지(돈은 받음·결제 통계 paid 유지) · `hold_reason='CITY_UNRECOGNIZED'` · 산출물 sub-status `'hold'`(`queued` 아님) → `_enqueue_if_needed`·`worker`·`_recover` 모두 건너뜀(자동 계산 0) · `birth_json.city` 엔 손님이 보낸 원문(≤30자) 보존(운영자 확인용).
- 알림: 이벤트 `order_held_manual_review` + `alerts.notify_operator("city_unrecognized_hold", …)`(개인정보 0 — 사유·상품·금액·주문 해시만).
- 손님 화면: `/report/<token>` → `report_hold.html` 「직접 확인하고 있어요」 · `/api/orders/<token>/screen`·`/report/<token>/screen`·`/report/<token>/pdf` → 409 `CITY_HOLD` · `/api/orders/<token>/retry`·`/regenerate` → 409 `CITY_HOLD`(우회 불가) · `/api/latpeed/result?code=` → `state: pending_review` · `public_order.pendingReview=true`·`cityHold=true`·`canRetry=false`·`canRegenerate=false`·`canRefund=true`.
- 운영 처리: 주문의 `birth_json.city` 를 보고 올바른 도시 표 이름으로 정정·`hold_reason=NULL`·`screen_status/pdf_status='queued'` 로 바꾸고 워커 재투입(또는 수동 발급) — 이 「해제 도구」는 아직 안 만듦(필요하면 다음 조각).

---

## 2. `#nyC` 도시 전달 시뮬 (`scripts/sim_nyc_extract.py` → `qa/nyc_sim.json`)

- 패치한 `pdfgen.NEWYEAR_EXTRACT_JS` + `pdfgen._newyear_birth_arg` 를 **그대로** Playwright(file:// · 외부 요청 차단 · 1200×1600)로 실행. 신년 오버레이 열고 `#nyC` 를 `data-c` 로 고른 뒤 `#nyGo` → 추출 → `NEWYEAR_CHECK_EXPECT` 검사.
- `_newyear_birth_arg` 가 `city` 를 넘기고, JS 는 `#nyC option[data-c]` 정확 일치로 선택(`sel=` 값 확인). JS 는 **#nyC 가 있으면** 도시 필수·미매칭 예외, **#nyC 가 없으면**(한국 라이브 index) city 가 비었거나 `서울` 일 때만 통과.

### 결과 (ja/en 동일 패턴) — 9/9 PASS · 한글 0
| 생일·시각 | 도시(선택 `value`/`data-c`) | check | html sha10 (ja / en) | html len | 한글 |
|---|---|---|---|---|---|
| 1990-06-15 23:30 | 서울(0/서울) | PASS | `a9202721a8` / `6ef41e43a5` | 30,354 / 40,857 | 0 / 0 |
| 1990-06-15 23:30 | 도쿄(8/도쿄) | PASS | `11fe325cb7` / `07c707e136` | 31,257 / 42,089 | 0 / 0 |
| 1990-06-15 23:30 | 오사카(86/Osaka) | PASS | `11fe325cb7` / `07c707e136` | 31,257 / 42,089 | 0 / 0 |
| 1990-02-04 00:30 | 서울(0/서울) | PASS | `2c83a16177` / `119f492f00` | 31,030 / 41,958 | 0 / 0 |
| 1990-02-04 00:30 | 뉴욕(32/뉴욕) | PASS | `d3683edb5d` / `8381e5a5ca` | 31,321 / 42,177 | 0 / 0 |
| 1990-02-04 00:30 | LA(37/로스앤젤레스) | PASS | `d3683edb5d` / `8381e5a5ca` | 31,321 / 42,177 | 0 / 0 |
| 1990-02-04 00:30 | Washington, D.C.(102/Washington, D.C.) | PASS | `d3683edb5d` / `8381e5a5ca` | 31,321 / 42,177 | 0 / 0 |
| 1990-02-04 23:05 | 뉴욕(32/뉴욕) | PASS | `777731eec8` / `d87f16dfaf` | 31,101 / 41,585 | 0 / 0 |
| 1990-02-04 23:05 | Washington, D.C.(102/Washington, D.C.) | PASS | `d3683edb5d` / `8381e5a5ca` | 31,321 / 42,177 | 0 / 0 |

- **갈림 확인**: 서울 ≠ 도쿄 · 서울 ≠ 오사카 · 서울 ≠ 뉴욕 · 서울 ≠ LA · 서울 ≠ Washington, D.C. **모두 True** (ja/en).
- 경계 샘플 23:05 에서 **뉴욕 ≠ Washington, D.C.** (같은 `America/New_York` 지만 경도 −74 vs −77.04 → 12분 차로 일주 경계가 갈림) — 워싱턴이 실제로 계산에 들어감.
- 그 샘플들에서 도쿄=오사카(23:30), 뉴욕=LA=Washington(00:30) 은 글자가 같음(시간대 같고 경도차가 경계를 안 넘음) — 이전 보고와 동일한 사실.
- **negative**: `Atlantis` → `Error: 고른 도시를 화면에서 찾지 못했어요: Atlantis` · 도시 없음 → `Error: 도시 정보가 없어 신년 결과를 만들지 못했어요` (조용한 서울 계산 0).
- **한국 라이브 index `a03f802e` 회귀**(#nyC 없음): 1990-06-15 23:30 서울 PASS · 1990-02-04 00:30 서울 PASS · `Osaka` → `Error: 이 화면에서는 도시를 고를 수 없어…`(서울 대체 0).
- `_screen_newyear` 통째 E2E(`qa/screen_newyear_e2e.json`): ja Osaka 23:30 → check PASS·html 31,257자·한글 0 / en Washington, D.C. 00:30 → PASS·42,177자·한글 0 / ja Atlantis → `RuntimeError` / ko(무 lang) 서울 → PASS·30,732자.

---

## 3. `lang` 컬럼·전달 설계 + `mail_refund_ja_en.json` 키 점검

### 3-1. `lang` — 구현한 것(사본)
| 단계 | 구현 | 검증 |
|---|---|---|
| DB `orders` | `lang TEXT NOT NULL DEFAULT 'ko'` · `hold_reason TEXT` (SCHEMA + `_MIGRATE_COLUMNS` 자동 ALTER) | C1·C2·C4 |
| DB `draft_codes` | `lang TEXT NOT NULL DEFAULT 'ko'` (SCHEMA + 마이그레이션) | C3·C4 |
| `POST /api/drafts` | 본문 `lang` (ko·ja·en·기본 ko, 그 외 **400 `LANG_INVALID`**) → payload_json + `draft_codes.lang` | B7·B8·B9 |
| 래피드 웹훅 | `_order_from_draft` → `normalize_lang(d.get("lang"))` → `orders.lang` (직접 설문 경로는 `ko`) | D1 (`lang='ja'`) |
| 화면 생성 | `_screen_newyear`: `config.site_index_path_for(order.lang)` — ko=`SITE_INDEX_PATH` / ja=`SITE_INDEX_PATH_JA` env 또는 `index.ja.html` / en=`SITE_INDEX_PATH_EN`/`index.en.html` · ja/en 이면 결과 html 한글 `[가-힣]` 0 가드 | F1·F2·F5 · E2E |
| 공개 응답 | `public_order.lang`(기본 ko) · `cityHold` 추가 | D5~D11 |

**아직 안 한 것(설계만 · 라이브 전 필요)** — `PAYPAL_AUTOMATION_CHECKLIST.md` C6/C7:
- `delivery.build_message`(메일 제목·본문·금액·인사·보내는 주소) 언어 분기 → 지금은 한국어 고정.
- `screen.html`·`newyear_screen.html`(head·제목 `.scr-h`·footer `.scr-f`·NAME 접미)·`report_expired.html`·`report_404.html`·`refund.html` ja/en 판 → 지금은 한국어 템플릿뿐. `mail_refund_ja_en.json` 의 `email.*`·`expired.*`·`report_404.*`·`ny_screen.*`·`refund.*` 키가 그 자리에 들어간다.
- `payment_stats_log.lang`(선택·통계), PayPal 입구·환불 API 는 이 패치 범위 밖.
- ⇒ **이 사본만으로는 ja/en 주문의 메일·재열람 템플릿이 아직 한국어다. 해외 라이브는 C6/C7 까지 붙여야 한다.**

**메모(카드 화면/언어 index 배치)**: 라이브 `pages-repo` 에 `index.ja.html`(=v31_ja) · `index.en.html`(=v31_en) 을 두고 env `SITE_INDEX_PATH_JA/EN` 로 가리키면 된다. KO `index.html` 은 그대로. KO v3(`index_bundle_v3.html`)는 `#nyC` 가 없어 현 패치에서 서울만 통과 — KO 쪽에 도시 칸이 생기면 `#nyC` 111곳에 없는 한국 42~72(수원 등) 주문은 오류로 멈춘다(다음 결정 필요).

### 3-2. `mail_refund_ja_en.json` 키 점검 (`mail_i18n.py` → `qa/unit_tests.json` E)
- ja/en 각 **59키 · 키 집합 완전 일치** · 자리표시자(`{amount} {contact_email} {contact} {days} {label} {name} {product_name} {retention_days} {screen_url}`) ja/en 일치 · **값에 한글 0건**.
- **`ny_screen.footer1` 은 ja/en 모두 키 자체가 없음**(클로드: 「일부러 비웠어요 · AI 한 줄은 이용약관에만」). 코드: `mail_i18n.ny_screen_footer1(lang)` = `_load()[lang].get("ny_screen.footer1", "")` → **`""`** · `t(lang, key, default)` 도 KeyError 없음 → **한국어 문구로 메우지 않음(누출 0)**.
- 있는 `ny_screen` 키: `title` · `h` · `footer2`(`{retention_days}`) · `name_suffix`(`{name}` — ja `{name}様` / en `{name}`).
- `{contact}` 를 쓰는 키 3개(`email.text.footer.contact`·`refund.s3.p1`·`report_404.2`), `{contact_email}` 는 `expired.contact` — 렌더 시 문의처 값을 넣어야 한다.

#### `refund.s9` / `refund.s10` — 연락처·사업자 정보 연결 필요 여부
| 키 | 번역 JSON(ja/en) | 한국어 `refund.html` 에 있는 것 | 연결 필요? |
|---|---|---|---|
| `refund.s9.h2` | 제목만 — ja 「お問い合わせ」 / en 「Contact」 (**본문 키 없음**) | 「문의 연락처」: 문의 메일 1 + 전화번호 1 | **필요** — 번역 본문이 없으니 ja/en 환불 페이지가 연락처(문의 메일 `config.CONTACT_EMAIL`·전화번호)를 코드/템플릿에서 직접 붙여야 함(또는 클로드에게 s9.p1 키 요청) |
| `refund.s10.h2` | 제목만 — ja 「事業者情報」 / en 「Business information」 (**본문 키 없음**) | 「사업자 정보」: 상호·대표자 · 사업자등록번호 · 주소 · 통신판매업 신고번호 · 호스팅 | **필요** — 값은 번역 JSON 에 없음. 한국어 값을 그대로 붙일지 로마자/현지 표기로 번역할지 **형준님 확인 필요**(법정 표시사항) |

- 그 밖에: 환불 규정 문구(`s1` 7일·`s7` 19세 미만·`s8` 법정 지연이자·`s2` 무료 미리보기)는 한국 규정을 그대로 옮긴 것 → **현지 법 확인 미검증**(클로드 메시지) · 사이트명은 ja 「八字結」/ en `Paljagyeol` 임시 · 올리기 전 **형준님 승인 필요**.

---

## 산출물 (`work/paljagyeol/overseas-server-v1-2026-12-27/` · qa `qa/overseas_server_v1/`)
| 경로 | 내용 |
|---|---|
| `REPORT.md` | 이 문서 |
| `out/checkout/` | 패치한 서버 사본 전체(라이브 + 패치) · `patch/checkout/` 는 바뀐 파일+신규만 · `patch/DIFF_vs_live.patch`(597줄) |
| `scripts/fetch_inputs.py` · `discord/inputs_meta.json` | 입력 첨부 2건 md5·Discord 원문 기록 |
| `scripts/build_cities_py.py` | 화면 표+`new_cities_69.json` → `cities.py` 생성·검증 |
| `scripts/test_overseas_server_v1.py` · `qa/unit_tests.json` | 단위·통합 62 PASS |
| `scripts/sim_nyc_extract.py` · `qa/nyc_sim.json` | `#nyC` 추출 시뮬(ja/en 9/9·한글 0·KO 회귀) |
| `qa/screen_newyear_e2e.json` | `_screen_newyear` 통째 E2E 4건 |
| `qa/city_table_142.json` · `qa/patch_manifest.json` | 142곳 표 · 파일별 live→패치 md5 |
| `build/v31_ja.html` · `build/v31_en.html` · `base/index.live_a03f802e.html` | 시뮬 대상 화면(원본 md5 그대로) |

**라이브 무변경** — iwinv 서버·`pages-repo`·GitHub `qa` 브랜치 외에는 아무것도 바꾸지 않음. 배포 순서: ① 이 서버 사본 배포(env `SITE_INDEX_PATH_JA/EN` 설정·`index.ja.html`/`index.en.html` 배치) → ② C6/C7 템플릿·메일 언어 분기 → ③ 형준님 승인 → 해외 화면 공개(클로드 「해외 화면은 서버를 고친 사본이 통과한 다음에만 올려요」).
