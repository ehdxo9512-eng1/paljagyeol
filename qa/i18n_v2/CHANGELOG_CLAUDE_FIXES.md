# 🌏 홈 JA/EN 사본 v2 — 클로드·뮤즈 번역 지적 반영표 (CHANGELOG)

- 작성 2026-12-27 KST · 작업 폴더 `work/paljagyeol/i18n-v2-2026-12-27/`
- 기준 라이브: `pages-repo/index.html` md5 **`a03f802ea66ab59f02abb7bdccf7c2d3`** (2026-12-27 02:10 배포 `index_109c` · `night_p0_fix v2` · 금빛 후기 카드 포함) — **라이브 무변경**
- 사본 기준: `base/index.a03f802e.html` (md5 동일 · 라이브와 1바이트도 다르지 않음)
- 프로토타입: `prototype/index.html` md5 **`f74e1fd3717a25538b2c4e4e739b8a88`** (`?lang=ko|ja|en`, 상단 언어 선택기)
- 사전: `proto_dict_v2.py` — 텍스트 **255키**(v1 210 + 클로드 지적 3 + 잔여 42) · 도시 65 · 속성 **45키**(43 + 2). 전→후 diff 는 `proto_dict_v2_diff.json`

## 0. 원문 수집 범위 (Discord `#머니마니머니` `1583846102665404506`)

| 메시지 | 시각(KST) | 보낸이 | 반영 지적 |
|---|---|---|---|
| `1586411149535223924` | 00:51 | 뮤즈 | JA 「時」→ 時期·タイミング 병기 / EN "timing" 용어 통일 ("Your timing, read in eight characters." · H1 "…your timing is written.") / 용어 표준어 확인 요청 |
| `1586411640419778675` | 00:53 | 클로드 | 책 번역·태어난 도시·**서머타임** / 109·112·1366 은 한국 번호 → **나라별 번호** 전엔 해외 판매 금지 / 特定商取引法·개인정보 안내 / 150엔·1달러 제외 권고 |
| `1586419921225785475` | 01:26 | 클로드 | **318개 번역 전수 검수** — 아래 표 전부 (t48·t46·t122~123·t131·頁/ページ·私/わたし·生まれた情報/出生情報·t123 "in texture" / t41·t42·t159 임신 주제 제외 / t165~186 카카오 로그인 → 메일 / 特定商取引法 자리·나라별 상담 번호 / t103 「(참고)」 / t95 개인정보 문구) |
| `1586421172835192853` | 01:31 | 뮤즈 | t95 는 실제 저장 범위 확인 후 **형준님께 먼저** / 임신 주제·카카오 로그인·특상법은 **해외 첫 판 범위 결정** 필요 / 위기 문구 아래 안내를 더 따뜻하게 (다음 수정) |
| `1586441683824934993` · `1586466540067356835` | 02:52 · 04:31 | 뮤즈 | 라이브 해시·422·v21 등 (i18n 무관) |

## 1. 한눈에 — 지적별 반영/보류

| # | 지적 (원문) | 판정 | 반영 위치 · 근거 |
|---|---|---|---|
| 1 | **t48** 「거리 둘 사람」 EN "or far away" 뜻이 달라요 → "Who to keep close, / who to keep at a distance" | ✅ 반영(각색) | t47 `Who to keep close,` → `Keep close,` · t48 `or keep away` — **이유**: `#xtp` 주제 카드는 한 줄 `white-space:nowrap`·폭 192px(390)/184px(360) 이고 `<br>`가 숨겨져(`#xtp.gtp .gtsub br{display:none!important}`) 두 줄이 한 줄로 붙는다. 클로드 원안("Who to keep close, who to keep at a distance")은 284px 로 넘침(실측) → 같은 뜻의 162px 문구로 줄임. **클로드 확인 요청** |
| 2 | **t46** 「인연·귀인」 JA 恩人 → 貴人 (t158도) | ✅ 반영 | t46 `ご縁・貴人` · t122 `ご縁・貴人、` · t158 `貴人が来る道` |
| 3 | **t122·t123** 이으면 JA 쉼표 두 번 (`、テーマ`) | ✅ 반영 | t123 JA 시작 `、テーマ` → `。テーマ` |
| 4 | **t131** EN "order number" → "reading number" | ✅ 반영 | t131 `If you have your reading number, you can leave a review.` |
| 5 | **t123** EN "in texture" → "in plain words, not scores or verdicts" | ✅ 반영 | t123 EN 끝 `…in plain words, not scores or verdicts.` |
| 6 | JA **頁/ページ · 私/わたし · 生まれた情報/出生情報** 혼용 → 통일 | ✅ 반영 | 頁→**ページ**(t101·t106) · 私→**わたし**(t106) · 生まれた情報→**出生情報**(t187, t191과 통일). 부수: JA 캡션 `3ページ・生まれ持ったわたし` 가 390 카드(97px)에서 5px 넘쳐 JA 캡션 b 만 11px 로 조정 |
| 7 | **t41·t42·t159** 「아이…언제 올까」·「아이 기운이 가장 강한 때」 → **임신 주제 해외 첫 판 제외** | ✅ 반영(프로토타입) / ⚠️ 형준님 최종 확정 | JA/EN 에서 `#xtp button[data-t="baby"]`(임신·아기 카드) · `button.pj-poptile[data-pjtopic="baby"]`(인기 타일) 숨김 → 보이는 테마 `love·work·wealth·relation` 4개. `html[data-pj-overseas]` CSS 1줄(되돌리기 쉬움). **남은 임신 문구**: 샘플 캡션 t110·t111, 푸터 면책 t136, 자동입력 안내 t188 → 범위 확정 시 함께 정리 |
| 8 | **t165~t186** 카카오 로그인은 해외에서 못 씀 → **로그인 없이 메일로 받기** | ✅ 반영(문구) / ⚠️ 기능은 개발 필요 | JA/EN 문구 12키 수정(t164·165·166·167·179·181·182·186 등) + 보관함·마이·로그인 시트·해제 모달 잔여 42키 신규 번역(메일 기준). 실제 메일 발송·카카오 제거 코드는 미구현 |
| 9 | **t103** KO 원문에 「(참고)」 잔여 | ✅ JA/EN 번역에서 제거 / ⚠️ KO 원문은 보류 | t103 JA `…そばに置くとよい気` · EN `…helpful energies to keep close` (（参考）·(reference) 삭제). **KO 원문**("…곁에 두면 좋은 기운(참고)")은 라이브 그대로 — 고치려면 라이브 수정 필요(형준님 승인). 제안: `(참고)` 삭제 |
| 10 | **t95** 「창을 닫으면 지워져요」가 보관함·이어 보기와 어긋남 → 사실대로 + **개인정보 문구라 형준님께 먼저** | ⏸ 보류 (형준님 확인) | 실제 저장 범위 확인 완료(§3). 프로토타입은 기존 문구·번역 유지, **수정안은 §3** — 승인 후 교체 |
| 11 | 출생 도시·**서머타임**까지 받아야 (클로드 00:53) | ✅ 반영(안내) + 코드 확인 | 코드: `MJ_tz` 가 도시 IANA 시간대(`Asia/Tokyo`·`America/New_York`…)를 `Intl.DateTimeFormat({timeZone})` 로 해당 날짜 오프셋 변환 → **그 날의 서머타임이 자동 반영**(별도 DST 입력 불필요). 안내 문구가 없어 t93 JA `…その土地の時刻（当時の夏時間を含む）…` · EN `…including the daylight saving in effect then` 로 병기 |
| 12 | **109·112·1366·1350 은 한국 번호** → 나라별 상담 번호 전엔 해외 판매 금지 | ✅ 반영(JA/EN 번역 3문장) | 동적 문구 3개(help/harm/loss) JA/EN 번역 신규 — JA: いのちの電話 0120-783-556 · #いのちSOS 0120-061-338 · 110/119 · DV相談ナビ #8008 · 労働条件相談ほっとライン 0120-811-610 / EN: 988 · 911 · 110 · 1-800-799-7233 · #8008 · 1-800-321-6742 (US) · 0120-811-610 (JP). 숫자 출처: 후생노동성·내각부·노동조건상담 핫라인 공식 페이지 확인(2026-12-27). QA 시뮬레이션 통과(`proto_qa_v2.json → fixes.*.crisis_sim`) |
| 13 | **일본 特定商取引法 표시** 자리 없음 | ✅ 반영(초안) | JA 푸터에 `#pjTokushoho`「特定商取引法に基づく表記（草案）」— 판매사업자·소재지·연락처·판매가격·지불방법(PayPal)·인도시기·반품·사업자등록. **초안·법무/세무 확인 필요** (lang=ja 에서만 표시) |
| 14 | 뮤즈 JA 「時」는 시각으로 읽힘 → 본문에 時期·タイミング 병기 | ✅ 반영 | t114 `Paljagyeolが「時（時期・タイミング）」を読む三つのステップ` · t133 `八つの文字で、あなたの「時（時期・タイミング）」を読み解きます` (H1 「時」は 뮤즈 합격대로 유지) |
| 15 | 뮤즈 EN 문장 조각 느낌 → "Your timing, read in eight characters." · H1 timing 통일 | ✅ 반영 | t133 EN `Your timing, read in eight characters.` · t6 EN `moment` → `timing` (H1 "…in them your timing is written.") |
| 16 | 위기 문구 아래 「빨간 글을 먼저…」 톤이 차갑다 → 「오늘은 여기서 멈춰도 괜찮아요…」 | ⏸ 보류 (라이브 KO 다음 수정) | 클로드 "다음에 다듬을 것" · i18n v2 범위 밖(라이브 `index.html` 문구 수정 건) |
| 17 | ¥150/$1 은 빼고 무료 맛보기 다음 바로 책 (클로드·뮤즈) | ✅ 문서 반영 | `PAYPAL_SETUP_CHECKLIST.md` §3 가격표 — ¥150/$1 제외 권고 표시 + 대안(¥250/$1.99) · 결정은 형준님 |
| 18 | PayPal 에 점술 판매 가능한지 글로 답 받아두기 (클로드 00:53) | ✅ 문서 반영 | `PAYPAL_SETUP_CHECKLIST.md` §5 사전 문의 문안 (PayPal Business 계정 생성 후 "디지털 상품 소액 결제 요율"과 함께 서면 문의) |

## 2. 사전 diff (v1 → v2, `proto_dict_v2.py` / `proto_dict_v2_diff.json`)

- 수정(기존 키 값 변경) **35행 (23개 키)** · 신규(동적 위기 문구 3 + 보관함·마이·시트 잔여 42 + placeholder 2) **47건** — 합계 **82행** (`CHANGES_V2`)
- 주요 전→후 (전체는 `proto_dict_v2_diff.json`)

| t | 필드 | 전 (v1) | 후 (v2) |
|---|---|---|---|
| t6 | en | moment | **timing** |
| t46 | ja | ご縁・恩人 | **ご縁・貴人** |
| t47 | en | Near you, | **Keep close,** |
| t48 | en | or far away | **or keep away** |
| t93 | ja | …その土地の時刻に合わせます | …**（当時の夏時間を含む）**に合わせます |
| t93 | en | …adjust the time to that place | …**including the daylight saving in effect then** |
| t101 | ja | 2頁・灯籠カード | **2ページ**・灯籠カード |
| t103 | ja | …そばに置くとよい気（参考） | …そばに置くとよい気 |
| t103 | en | …keep close (reference) | …keep close |
| t106 | ja | 3頁・生まれ持った私 | **3ページ**・生まれ持った**わたし** |
| t114 | ja | Paljagyeolが「時」を読む三つのステップ | Paljagyeolが**「時（時期・タイミング）」**を読む三つのステップ |
| t122 | ja | …ご縁・恩人、 | …ご縁・**貴人**、 |
| t123 | ja | 、テーマごとに… | **。**テーマごとに… |
| t123 | en | …in texture rather than scores or absolutes. | …**in plain words, not scores or verdicts.** |
| t131 | en | If you have an order number for a reading… | If you have **your reading number**… |
| t133 | ja | …あなたの「時」を読み解きます | …あなたの**「時（時期・タイミング）」**を読み解きます |
| t133 | en | Eight characters, and the timing of your life | **Your timing, read in eight characters.** |
| t158 | ja | …恩人が来る道 | …**貴人**が来る道 |
| t187 | ja | 生まれた情報（自動入力用） | **出生情報**（自動入力用） |
| t164·165·166·167·179·181·182·186 | ja/en | Kakao ログイン / ログイン | **メールで受け取る** / "Get it by email" 계열 (로그인 없이 메일 안내) |
| NEW×3 | ja/en | (없음) | 위기 3문장 — 109·112·1366·1350 → 現地番号 |
| NEW×42 | ja/en | (없음) | 보관함·마이·로그인 시트·해제 모달·프라이버시 시트 한국어 잔여 (예: `로그인 전`, `번호로 연결하기`, `카카오에서 받는 정보` → `メールでお預かりする情報`, `닫기`, `취소` …) |
| ATTR×2 | ja/en | (없음) | placeholder `예: ABCD2345 또는 주문번호` → `例：ABCD2345 またはご注文番号` · `홍길동` → `例：山田太郎` |

## 3. t95 개인정보 문구 — 실제 저장 범위 확인 결과 (형준님 확인 필요 · 보류)

**라이브 KO 원문** (index.html `410724`): `무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요.`
(같은 문장이 오늘의 운세·신년 오버레이 안에도 있음 — `571641`·`611257`)

**코드에서 확인한 실제 동작** (라이브 index.html + mongsil_library.js, 읽기만):

| 무엇 | 어디에 | 언제까지 |
|---|---|---|
| 무료 풀이 계산 | 브라우저(클라이언트) 안에서 계산 | — |
| 풀이 번호 발급 | `POST https://api.paljagyeol.com/api/drafts` (입력값을 보내 8자리 코드 발급) | 서버 `draft_codes` 는 사용 전까지 `payload_json` 보관, 사용 즉시 `{}` 로 비움 |
| 최근 풀이 번호 | `localStorage.pj_last_draft` · `pj_last_draft_at` (index.html `fix92` 주석 "done.html 자동 채움용 · 24시간 TTL") | 창을 닫아도 **남음** |
| 보관함(비회원) | `localStorage.pj_guest_library` — `보관함에 담기` 를 누르면 `{code, kind, title, topic, productId, amount, deliverable, at}` 최대 20개 (mongsil_library.js `readGuest/writeGuest`) | 창을 닫아도 **남음** (지우기 전까지) |
| 로그인 시트 쿨다운 | `localStorage.pj_kakao_sheet_at` | 남음(시각 1개) |
| 성인 확인 게이트 | `sessionStorage.pjg_gate` | 창 닫으면 사라짐 |
| 프로토타입 언어 | `localStorage.pj_lang` (프로토타입에만) | 남음 |

→ **"창을 닫으면 지워져요"는 사실과 다름** (보관함 목록·최근 풀이 번호가 기기에 남고, 입력값은 풀이 번호 발급 시 서버로 전송됨).

**수정안 (승인 후 반영 · 라이브 KO + JA/EN 동시)**
- KO: `무료 풀이는 이 기기에서 계산하고, 적어 주신 내용은 풀이 번호를 만들 때만 써요. 창을 닫으면 화면은 사라지지만, 보관함에 담은 풀이는 이 기기에 남아요.`
- JA: `無料の鑑定はこの端末の中で計算し、ご入力の内容は鑑定番号を作るときだけ使います。画面を閉じると表示は消えますが、保管庫に入れた鑑定はこの端末に残ります。`
- EN: `The free reading is calculated on this device, and what you enter is used only to create your reading number. Closing the window clears the screen, but readings you kept in your library stay on this device.`

⚠️ 프로토타입 v2 는 이 항목을 **고치지 않았음**(형준님 확인 전 개인정보 문구 변경 금지). KO·JA·EN 모두 라이브 원문 그대로.

## 4. 검수 결과 (390×844 · Playwright · 로컬 HTTP 목 서버로 `/ev`·`/api/*` 200)

`qa/proto_qa_v2.json` · `qa/proto_qa_v2_tabs.json`

| 항목 | KO | JA | EN |
|---|---|---|---|
| `html lang` / `title` | ko / 라이브 동일 | ja / `Paljagyeol（팔자결）｜八つの文字で読む四柱推命` | en / `Paljagyeol — Four Pillars (BaZi) readings in your own words` |
| KO = 라이브 `a03f802e` 텍스트·속성 동일 (`#pjLang`·`#pjTokushoho` 제외) | ✅ 텍스트 999/999 · 속성 125/125 · title 동일 · diff 0 | — | — |
| 가로 넘침 (`scrollWidth` vs `clientWidth` = 390) | 390/390 · 신규 0 | 390/390 · 신규 0 | 390/390 · 신규 0 |
| 콘솔 error / pageerror / requestfailed | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| 언어 선택기 위치 (로고 아래 줄) | 로고 bottom 47 → 선택기 top 70 (여백 23px) · left 로고와 동일(0px) | 동일 (23px) | 로고 bottom 48 → top 70 (22px) |
| 선택기 ↔ 아래 히어로(hcopy) 여백 | 364px | 364px | 364px |
| 겹침 (로고·무료로 보기 버튼·hcopy) | 없음 | 없음 | 없음 |
| 360 / 430 폭에서도 겹침·문서 넘침 | 없음 · sw=cw | 없음 · sw=cw (내부 텍스트 10곳 1~8px scrollWidth 경고: 번역문이 KO보다 길어서 — 문서 가로 스크롤 0, v1 번역폭 그대로) | 없음 · sw=cw (6곳 동일) |
| 언어 전환 클릭 (ko→ja→en→ko) · `?lang=` 갱신 · 원복 | ✅ | ✅ | ✅ |
| 주제 클릭 후 동적 재번역 (`work`) | — | ✅ `今日すぐ見る運勢` · `仕事・転職 いつ、どこへ 移るのがいい？` · `無料で自分の四柱を開く` | — |
| 한글 잔여 (홈) | — | 브랜드 `팔자결` · 사업자 정보만 | 브랜드 `팔자결` · 사업자 정보만 |
| 한글 잔여 (인기·보관함·마이·로그인 시트) | — | **0건** (필터 후) | **0건** |
| 임신 주제 숨김 | 보임(5개) | `none` · 테마 4개 `love·work·wealth·relation` | 동일 |
| 特定商取引法 초안 | 숨김 | 표시 | 숨김 |
| 위기 문구 3문장 JA/EN 번역 시뮬레이션 | — | ✅ 현지 번호 | ✅ 현지 번호 |

캡처: `preview_390_ko_v2.png` · `preview_390_ja_v2.png` · `preview_390_en_v2.png` + 보조 `support_390_{ja,en}_v2_{step,sample,basis,foot}.png` (ko 는 step~foot 까지 동일 이름)

## 5. 형준님 결정이 필요한 것

1. **t95 개인정보 문구** — §3 수정안으로 겉는지 (KO 라이브 + JA/EN 번역 동시).
2. **임신 주제 해외 첫 판 제외** — 프로토타입은 숨김(권고 반영). 라이브 확정 & 남은 문구(t110·t111·t136·t188) 정리 여부.
3. **KO 원문 「(참고)」 (t103)** 제거 — 라이브 KO 1줄 수정.
4. **가격**: ¥150/$1 은 클로드·뮤즈 둘 다 제외 권고 → `PAYPAL_SETUP_CHECKLIST.md` §3.
5. **t47·t48 EN 문구** `Keep close, or keep away` (폭 제한으로 축약) — 클로드 확인.
6. **PayPal 계정 가입·사업자 인증·은행 계좌 연결** — 형준님 직접 (체크리스트 §1).

## 6. 파일

| 파일 | 내용 |
|---|---|
| `proto_dict_v2.py` | 번역 사전 v2 (T 255 · CITIES 65 · ATTRS 45 · CHANGES_V2) |
| `proto_dict_v2_diff.json` | 82건 전→후 diff |
| `scripts/make_dict_v2.py` | v1 → v2 사전 생성 스크립트 |
| `scripts/build_proto_v2.py` · `base/index.a03f802e.html` | 프로토타입 빌드 (라이브 사본 → `prototype/index.html`) |
| `prototype/index.html` | v2 프로토타입 (`?lang=ko|ja|en`) — md5 `f74e1fd3717a25538b2c4e4e739b8a88` |
| `scripts/qa_v2.py` · `scripts/qa_tabs_v2.py` | Playwright 검수 스크립트 |
| `qa/proto_qa_v2.json` · `qa/proto_qa_v2_tabs.json` | 검수 결과 |
| `preview_390_{ko,ja,en}_v2.png` · `support_390_{ko,ja,en}_v2_*.png` | 캡처 |
| `PAYPAL_SETUP_CHECKLIST.md` | PayPal Business (KR) 1단계 오픈 준비 체크리스트 (맨 위 🚀 바로 시작 4줄) |
| `paypal_stub/paypal_config_example.env` | 환경변수 예시 (PAYPAL_MODE·CLIENT_ID·SECRET·WEBHOOK_ID·가격 매핑 JPY/USD) |
| `paypal_stub/paypal_routes_stub.py` | PayPal REST v2 스텁 (create → capture → webhook 서명검증) + orders 마이그레이션 SQL 초안 |
| `paypal_stub/PAYPAL_BUTTON_INTEGRATION_SPEC.md` | 버튼 연동 스펙 (disable-funding=paylater,applepay,googlepay… · enable-funding=card) |
| `paypal_stub/README.md` | 스텁 목록·붙이는 순서 |
| `sources/paypal_kr_merchant_fees_2026-05-28_ko.pdf`(.txt) | PayPal 한국 판매자 수수료 원본 |
