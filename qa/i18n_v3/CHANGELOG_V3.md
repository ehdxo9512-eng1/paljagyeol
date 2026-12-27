# 🌏 홈 JA/EN 사본 v3 — 확정 해외 가격표 · JA 히어로 간격 · t95 · 임신 주제 제외 (CHANGELOG)

- 작성 2026-12-27 KST · 작업 폴더 `work/paljagyeol/i18n-v3-2026-12-27/`
- 기준 라이브: `pages-repo/index.html` md5 **`a03f802ea66ab59f02abb7bdccf7c2d3`** (2026-12-27 02:10 배포 · pages-repo git HEAD b05e952) — **라이브 무변경**
- 사본 기준: `base/index.a03f802e.html` (md5 동일 · 라이브와 1바이트도 다르지 않음)
- 프로토타입: `prototype/index.html` md5 **`fe81d5b9c68affecf542e4a67c52aa9d`** (`?lang=ko|ja|en`, 상단 언어 선택기)
- 사전: `proto_dict_v3.py` — 텍스트 **276키**(v2 255 + v3 신규 21) · 도시 65 · 속성 45. 전→후 diff는 `proto_dict_v3_diff.json` (변경 45행)

---

## 1. 형준님 확정 해외 전용 가격표 반영 (09:06 · #30405)

**KO 원화(990 / 2,990 / 9,900 / 19,800원)는 그대로.** JA·EN 표시가만 환산한다.

| 상품 | KO (그대로) | JA (¥) | EN ($) |
|---|---|---|---|
| 맛보기 | 990원 | **¥300** | **$1.99** |
| 2027 신년 결 | 2,990원 | **¥680** | **$4.99** |
| 상세 (고민 1개 · PDF) | 9,900원 | **¥1,800** | **$12.99** |
| 풀버전 (고민 3개 · PDF) | 19,800원 | **¥3,480** | **$24.99** |

### 사전 반영
- **기존 키 수정**: `2,990원` → `¥680` / `$4.99` · `9,900원·19,800원 프리미엄 리포트에 수록` → `¥1,800・¥3,480のプレミアムレポートに収録` / `Included in the $12.99 and $24.99 premium reports` · `2027 신년 결 · 2,990원` → `2027 新年の運勢・¥680` / `2027 New Year reading · $4.99` (**T 텍스트 + ATTRS aria-label 2곳 모두**)
- **신규 21키**: `990원`·`9,900원`·`19,800원` · `990원 맛보기` · `9,900원 고민 1개 리포트` · `19,800원 고민 3개 리포트` · `990원에서 더 보기` · `990원으로 이어 보기` · `9,900원에서 더 보기` · `19,800원에서 더 보기` · `9,900원으로 이어서 보기` · `990원 · 맛보기` · `9,900원·19,800원 프리미엄 리포트 예시` · `2027 신년운세 2,990원 보기` · `2,990원으로 열두 달 펼쳐 보기` · `9,900원부터는 PDF로 받아 계속 볼 수 있어요` · `예시로 고른 상상화예요. 9,900원과 19,800원 리포트에…` · `금색 줄은 19,800원에만 있는 내용이에요` · `한 해 총평과 열두 달 전체는 2,990원으로 펼쳐져요.` (+ t95 관련 2키 — §3)

### PayPal 스텁 갱신
- `paypal_stub/paypal_config_example.env` §4 — 확정 가격 8줄로 교체(`PAYPAL_PRICE_topic_990_JPY=300` / `_USD=199` · `newyear_990_JPY=680` / `_USD=499` · `topic_9900_JPY=1800` / `_USD=1299` · `topic_19800_JPY=3480` / `_USD=2499`) · 맛보기 `topic_990` 포함
- `paypal_stub/paypal_routes_stub.py` `DEFAULT_PRICES` 도 같은 값으로 갱신(`topic_990` 포함) · `PAYPAL_BUTTON_INTEGRATION_SPEC.md`·`README.md` 가격표 · `PAYPAL_SETUP_CHECKLIST.md` §3 맨 위에 「확정 가격표」 블록 추가(기존 3.1~3.3 은 결정 전 기록으로 보존)

---

## 2. 뮤즈 지적 수정 — JA 390×844 첫 화면 CTA 버튼 잘림 (09:06 · 뮤즈 `1586532157478932561`)

**증상** (v2): JA 첫 화면에서 CTA 버튼(`무료で自分の四柱を開く`) 하단 `bottom 799.9px` > 하단 탭바 top `777.8px` → 22px 가림.
**수정** (`html[lang="ja"]` 전용 · `build_proto_v3.py` head CSS):
```css
html[lang="ja"] .hcopy{margin-top:calc(min(52vh,430px) - 96px)}   /* v2: -76px → -96px (20px 위로) */
html[lang="ja"] .hcopy h1{font-size:22px;line-height:1.25}        /* v2: 24px/1.31 → 3줄 82.5px */
html[lang="ja"] .hcopy .heyebrow{margin-bottom:4px}
html[lang="ja"] .hcopy .hsub{margin-top:5px}
html[lang="ja"] .hcopy .hval{margin-top:6px}
html[lang="ja"] .hcopy .hval li{line-height:1.4}
html[lang="ja"] .hcopy .hcta{margin-top:8px}
```
**실측 (380→390 기준 · Playwright)**

| 폭 | v2 JA CTA bottom | v3 JA CTA bottom | 탭바 top | 결과 |
|---|---|---|---|---|
| 390×844 | 799.9 (가림) | **728.2** | 777.8 | ✅ 여유 49.6px |
| 360×844 | 816.0 (가림) | **771.8** | 777.8 | ✅ 여유 6.0px |
| 430×844 | 750.4 | **711.2** | 777.8 | ✅ |

- EN 은 그대로 (CTA bottom 773.6 < 777.8 ✅ · md5 `13f32ccc…` 동일) · KO 733.7 ✅
- 재캡처: `preview_390_ja_v3.png` · `preview_390_en_v3.png` (+ `support_390_*_v3_*.png`)

---

## 3. t95 개인정보 문구 — CHANGELOG §3 실제 저장 기준 수정안 (형준님 확정 · KO/JA/EN 동시)

- **KO (사본만 · 라이브 KO 무변경)**: `무료 풀이는 이 기기에서 계산하고, 적어 주신 내용은 풀이 번호를 만들 때만 써요. 창을 닫으면 화면은 사라지지만, 보관함에 담은 풀이는 이 기기에 남아요.`
  — 베이스 HTML의 옛 문장(`무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요.`) **3곳**(홈 입력 안내 #gnote2 · 오늘의 운세 오버레이 · 2027 신년 오버레이) 전부 치환 (`build_proto_v3.py` · base 파일은 원본 유지)
- **JA**: `無料の鑑定はこの端末の中で計算し、ご入力の内容は鑑定番号を作るときだけ使います。画面を閉じると表示は消えますが、保管庫に入れた鑑定はこの端末に残ります。`
- **EN**: `The free reading is calculated on this device, and what you enter is used only to create your reading number. Closing the window clears the screen, but readings you kept in your library stay on this device.`
- 오버레이의 「적어 주신 정보는 사주를 읽는 데만 써요. + 위 문장」 합친 문장도 JA/EN 사전에 추가(새 KO 문장 기준).
- 검수: KO 프로토타입 vs 라이브 텍스트 diff = **정확히 이 1줄만** (999/999 · 속성 125/125 동일 · title 동일). JA/EN `v3_t95 = true`.

---

## 4. 임신·아기 주제 해외 첫 판 완전 제외 (형준님 추가 승인 · #30405)

- (v2 그대로) JA/EN 에서 `#xtp button[data-t="baby"]` · `#picks button[data-t="baby"]` · `button.pj-poptile[data-pjtopic="baby"]` `display:none!important` → 보이는 테마 `love·work·wealth·relation` 4개
- **v3 추가 정리 — 잔여 임신 문구**
  | 위치 | KO(라이브) | v3 JA | v3 EN |
  |---|---|---|---|
  | t110 샘플 캡션 | 인연과 아이 상상화 | ご縁の想像画 | The person from your reading |
  | t111 샘플 설명 | 연애 풀이의 인연 그림 · **임신·아기 풀이의 아이 그림** · 사주 기운으로 그린 상상화 | 恋愛鑑定のご縁の絵・四柱の気から描いた想像画 | The person from your love reading · illustrations drawn from your chart's energy |
  | t136 푸터 면책 (3조각) | **임신·태몽 풀이는** 의학적 진단이나 **성별 확인이 아니며** 병원 검사·진료를 대신하지 않아요. | この鑑定は医学的診断ではなく、専門家の診断の代わりにはなりません。 | This reading is not a medical diagnosis and is not a substitute for a hospital test or care. |
  | t188 출생정보 안내 | 한 번 저장하면 재물·인연·연애·일·**임신**·신년 풀이에서… | 一度保存すると、財運・ご縁・恋愛・仕事・新年の鑑定で… | Save once and we'll fill in … wealth, connections, love, work and New Year readings. |
  | t122 근거 목록 3항 `span.nw` | … 인연·귀인, **임신·아기** 각 주제에 맞춰 … | 해외에서 `html[data-pj-overseas] .basis3 .nw{display:none!important}` 로 숨김 + t122 끝 쉼표 제거(뒤 「。テーマごとに」와 자연 연결) | 같음 + t122 끝 쉼표 제거(뒤 「 — for each theme」와 연결) |
- 검수(JA/EN 첫 화면 body): `妊娠`·`胎夢`·`Pregnancy` **0건** · baby 카드/타일 `display:none` · 테마 4개만 노출.

---

## 5. 검수 결과 (390×844 · Playwright 로컬 HTTP 서버 · `qa/proto_qa_v3.json`)

| 항목 | KO | JA | EN |
|---|---|---|---|
| `html lang` / `title` | ko / 라이브 동일 | ja / `Paljagyeol（팔자결）｜八つの文字で読む四柱推命` | en / `Paljagyeol — Four Pillars (BaZi) readings in your own words` |
| 가로 넘침 (`scrollWidth` vs `clientWidth`) | 390/390 · 신규 0 | 390/390 · 신규 0 | 390/390 · 신규 0 |
| CTA 하단 vs 탭바 top | 733.7 < 777.8 ✅ | **728.2 < 777.8 ✅** | 773.6 < 777.8 ✅ |
| 콘솔 error / pageerror / requestfailed | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| KO = 라이브 텍스트 (t95 1줄 제외) | ✅ 999/999 · 속성 125/125 · title 동일 | — | — |
| 해외 가격 (첫 화면) | (원화 그대로) | `¥680` ✅ · 옛 가격(¥450 등) 0 | `$4.99` ✅ · 옛 가격($2.99 등) 0 |
| t95 수정안 | 새 문장 3곳 반영 (옛 문장 0) | ✅ | ✅ |
| 임신 문구 (보이는 텍스트) | (KO 그대로) | 0건 | 0건 |
| 임신 주제 숨김 | 보임 | `none` · 테마 `love·work·wealth·relation` | 동일 |
| 特定商取引法 초안 | 숨김 | 표시 | 숨김 |
| 탭(인기·보관함·마이·로그인 시트) 한글 잔여 (`proto_qa_v3_tabs.json`) | — | 0건 | 0건 |
| 360 / 430 폭 JA CTA vs 탭바 | — | 771.8 / 711.2 모두 통과 ✅ | 773.6 / 773.6 ✅ |

캡처: `preview_390_ko_v3.png` · `preview_390_ja_v3.png` · `preview_390_en_v3.png` · 보조 `support_390_{ko,ja,en}_v3_{step,sample,basis,foot}.png`

---

## 6. 파일

| 파일 | 내용 |
|---|---|
| `proto_dict_v3.py` | 번역 사전 v3 (T 276 · CITIES 65 · ATTRS 45 · CHANGES_V3) |
| `proto_dict_v3_diff.json` | v2 → v3 변경 45행 |
| `scripts/make_dict_v3.py` · `scripts/build_proto_v3.py` | 사전 생성 · 프로토타입 빌드(v3 CSS·t95 KO 치환·임신 span 숨김) |
| `prototype/index.html` | v3 프로토타입 (`?lang=ko|ja|en`) — md5 `fe81d5b9c68affecf542e4a67c52aa9d` |
| `scripts/qa_v3.py` · `scripts/qa_tabs_v3.py` | 검수 스크립트 (CTA vs 탭바 · 가격 · t95 · 임신 문구 검사 추가) |
| `qa/proto_qa_v3.json` · `qa/proto_qa_v3_tabs.json` | 검수 결과 |
| `preview_390_{ko,ja,en}_v3.png` · `support_390_*_v3_*.png` | 캡처 |
| `paypal_stub/*` | 가격 매핑 갱신 (env · stub · spec · README) |
| `PAYPAL_SETUP_CHECKLIST.md` | §3 맨 위 「확정 해외 가격표」 블록 추가 |
| `BUILD_MANIFEST.md` | md5 목록 |

---

## 7. 09:36 클로드 추가 검수 (`1586536968723107953`) 반영

### 7.1 글 (사전 v3 diff 59행으로 증가)
| 위치 | 전 | 후 |
|---|---|---|
| EN 연애 주제 카드 (t35+t36) | `When and who ` + `you'll meet?` | `Who will you meet, ` + `and when?` |
| EN (t13) | `favourable days` | `favorable days` (미국식 통일) |
| JA (t242) | `Paljagyeol 保護のご案内` | `個人情報保護のご案内` |
| JA (t252) | `決済メールで引き続き開けます。` | `ご注文時のメールアドレスで引き続き開けます。` |
| JA (t224·t234·t243) | `メールアドレスのみをお預かりします。` / `お預かりするのはメールアドレスだけです。` | `メールアドレスと、鑑定のためにご入力いただいた内容をお預かりします。` |
| EN (t224·t234·t243) | `We keep only the email address you enter` / `We only keep the email address you enter.` | `We keep your email and the details you enter for your reading` |
| EN (t211) 직장 상담 | `1-800-321-6742 (OSHA, U.S.)` | `1-800-669-4000 (EEOC, U.S.)` — eeoc.gov 공식 확인(2026-12-27, `eeoc.gov/4-ways-contact-eeoc`: "Call 1-800-669-4000") |
| JA/EN (t225) | `この端末に保存する情報` / `Saved on this device` | `マイに保存する情報` / `Saved in My` — 마이 출생정보는 서버 계정(`/api/auth/profile/birth`, `mongsil_library.js`)에 저장됨을 확인. t174 보관함 태그 `이 기기에 저장됨`(비로그인 localStorage)은 정확하므로 그대로 유지 |
| 임신 잔여 문구 | 3단계 근거 목록 `妊娠・子ども` / `Pregnancy & Baby` 는 §4 에서 이미 정리 (QA 0건) | — |

검수(렌더 DOM · 390×844): EN `Who will you meet,`·`and when?`·`favorable`·`We keep your email and the details…` 표시 ✅ / `When and who`·`you'll meet?`·`favourable`·`OSHA`·`only the email` 0건. JA `個人情報保護のご案内`·`ご注文時のメールアドレスで`·`メールアドレスと、鑑定のために…`·`マイに保存する情報` 표시 ✅ / `Paljagyeol 保護`·`決済メールで`·`メールアドレスのみ`·`この端末に保存する情報` 0건.

**남은 것(형준님 지시 범위 밖 · 다음 작업 후보)**: 클로드가 언급한 「맛보기 그림 세 장이 한국어예요 → JA/EN 그림으로」 는 이미지 제작이 필요해 이번 범위에서 하지 않음.

### 7.2 PayPal 스텁 7건 (`paypal_stub/paypal_routes_stub.py`)
| # | 클로드 지적 | 수정 |
|---|---|---|
| 1 | `capture_id = rid or res["id"]` → 알림 번호가 들어감 | `classify_webhook_event()`: capture id = `resource["id"]`, `event_id`(rid)와 분리 |
| 2 | 환불은 `resource.id` 가 환불 번호 → 주문 못 찾음, 부분환불도 전액으로 기록 | `capture_id_from_up_link()` — `links[rel=up]` URL(`/v2/payments/captures/{id}`)에서 원래 capture id 추출 · `refund_effect()` — capture.status(`REFUNDED`/`PARTIALLY_REFUNDED`) 또는 금액 비교로 `refunded` vs `partially_refunded` |
| 3 | 받은 금액·통화가 가격표와 같은지 확인 없음 | `amount_matches_price(product_id, currency, value)` · `can_create_reading()` · `get_order()`/`order_product_id()`(reference_id=product_id) |
| 4 | `PENDING` 에도 책 생성 | `PAYMENT.CAPTURE.PENDING → pending`, `should_fulfill = (event == COMPLETED and status == COMPLETED)` — PENDING 은 대기 |
| 5 | `PayPal-Request-Id` 가 호출마다 새 난수 | `create_request_id(draft_code, product_id)` = `create-{draft_code}-{sku}` · `capture_request_id(order_id)` = `capture-{order_id}` (결정적 · `_api(..., request_id=)`) |
| 6 | 책 발송 메일이 PayPal payer 메일 | `payer_email` 은 참고·30일 파기용만 · 발송은 손님이 입력한 메일(orders.email / draft fields) — docstring·SQL 주석에 명시 |
| 7 | 가격표 | DEFAULT_PRICES 199/300 · 499/680 · 1299/1800 · 2499/3480 (env 동일) ✅ |

**자체 점검** (`python3 paypal_stub/paypal_routes_stub.py`, 네트워크 없음 → `[selftest] ALL PASS`): idempotent Request-Id · capture_id=resource.id · COMPLETED→생성 가능 / PENDING·금액 불일치→불가 · 환불 up-link→원래 capture+부분/전액 구분 · 8개 가격(¥300/$1.99·¥680/$4.99·¥1,800/$12.99·¥3,480/$24.99) 일치, $19.99 불일치.
