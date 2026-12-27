# 🚀 환불 12곳 · KO 30일 · p17 고화질 — 라이브 배포 완료 (2026-12-28 07:50 KST)

> **승인**: 2026-12-28 07:35:54 KST 형준님 아침 체크리스트 직접 체크(`③ [팔자결] 환불 12곳+30일 묶음 · p17 고화질 배포`).
> 작업 폴더 `work/paljagyeol/refund-30d-p17-2026-12-28/` · 실서버 `49.247.211.241` · 실결제 0 · Discord 보고 `#머니마니머니`.

## 0. 결과 한눈에

| 항목 | 결과 |
|---|---|
| 사전 확인 | `orders` 9건(status paid 9) · pending 0 · paid 미발송 0 · queued/processing 0 · email_inflight 0 · max id 17 |
| 백업 | `/var/backups/paljagyeol/pre-batch-20261228/` (18파일 `cp -a` 원본 + `rollback.sh` · `bash -n` OK) |
| 배포 시각 | 2026-12-28 07:50:11~07:50:14 KST 파일 교체 · 07:50:31 KST `paljagyeol-checkout` 재시작(PID 450975) |
| p17 고화질 | `index.html` **7e520cc7 → 49fbd859** (1,113,196B · 4줄만 변경: 3401·3757·5892·6288 · 줄 수 8,249 동일) |
| KO 30일 분리 | `checkout/` 10파일 · 30일 기준 `COALESCE(first_delivered_at, paid_at, created_at)` · `first_delivered_at` 컬럼 자동 추가(기존 9건 NULL → paid_at 폴백) |
| 환불 12곳 | `refund.html` 529186d1 · `terms.html` c70305f2 · `done.html` 7d6b2801 · `index.html` 49fbd859 · `templates/report.html` 35bd9a7d · `static/checkout.html` 8cc1fdf3 · `app.py` 4c640a05 |
| 실서버 스모크 | **39/39 PASS** (390×844 DPR2 · `?qa=1` · 무결제 · `/api/drafts` POST route 목) |
| DB 무변경 | `orders` 9 · max 17 · paid_sum 19,820 · draft_codes 7 · events 59 (배포 전후 동일) |
| GitHub main | **`2bcaff7d63c3c02656e973180b8d90c2da6778ff`** (prev `2aaa4bbe` · 4파일만 변경 · blob md5 재검증) |
| 남은 수동 항목 | **래피드 4상품 설명 + 동의 항목** (계정 세션 없어 미수정 — 아래 §5) |

## 1. 변경 파일 · 해시

### 1-a. 정적 사이트 (`/var/www/paljagyeol` + `/opt/paljagyeol/pages-repo`, `terms.html`은 www만)

| 파일 | 라이브(전) | 라이브(후) | 크기 | 내용 |
|---|---|---|---|---|
| `index.html` | `7e520cc7…` | **`49fbd859d3101f352501ae4cff490a21`** | 1,113,196 | p17 1줄 + 환불 문구 3곳(ny-4 · pjdMail · #payrf 신설) |
| `refund.html` | `5f0f7d45…` | **`529186d1d45ef0164ae4850f0b1bbc15`** | 4,645 | 환불 규정 개정(머리글 2개 · 5가지 예외 목록 · 생일 재제작 · 적용일) |
| `terms.html` | `a86cccbb…` | **`c70305f22cc60498bc1caf6393e6768f`** | 5,850 | 제31행 발송 안내 · 제37행 구매 취소 · 적용일 |
| `done.html` | `458afbb4…` | **`7d6b280178cc3ed592a3c7642839c78f`** | 20,441 | `lk-note` 1줄 |

- `index.html` 라이브 대비 바뀐 줄: **3401**(p17 `veil_love_neutral:"img/lantern_end.jpg"`), **3757**(paybar `#payrf` 신설), **5892**(ny-4 넷째 줄), **6288**(pjdMail).
- 3401 p17 1줄 변경 직후 바이트 = 승인 사본 `qa/p17_hq/index_p17_hq.html` md5 `e933e4aa9e225641ba8c02263634b2dc`와 **완전 일치** 확인 후 환불 편집 진행.
- 백업 원본 소유·권한 보존: www `root:www-data 644` (done.html `root:root 644`), pages-repo `index root:root 644`·`refund root:www-data 644`·`done root:root 644`.

### 1-b. checkout 서버 (`/opt/paljagyeol/checkout-server/`)

| 파일 | 라이브(전) | 라이브(후) | 비고 |
|---|---|---|---|
| `checkout/app.py` | `39418ff9…` | **`4c640a052299fb855eaedc8714a1160f`** | ko30 + 환불 409 메시지 1줄(+주석 1줄) |
| `checkout/db.py` | `b3d9b802…` | `40b4f8c6fa3b0f4b84985b9c1fe2fccb` | ko30 승인본 그대로 |
| `checkout/delivery.py` | `e2bef0ba…` | `36f8ffca738acaf914d14b1934bbc053` | ko30 승인본 그대로 |
| `checkout/library_api.py` | `ba5fe64d…` | `c7da7b8267523edf83726f645a468372` | ko30 승인본 그대로 |
| `checkout/maintenance.py` | `5f664836…` | `76a89c2811fa7113a0b1bb4cb571be59` | ko30 승인본 그대로 |
| `checkout/templates/report.html` | `de32cf28…` | **`35bd9a7d9e43b3695755e6fc2d0187c3`** | ko30(112·115) + 환불 82·90 |
| `checkout/templates/report_expired.html` | `a49e925f…` | `5334eb11f219d7e058529e4db47652e8` | ko30 승인본 그대로 |
| `checkout/templates/screen.html` | `54c794dd…` | `a6ee8c9279978c9b18093eb7a90de0c0` | ko30 승인본 그대로 |
| `checkout/templates/newyear_report.html` | `69ec1153…` | `3d87b0529be3518d39d3608b4d97ec90` | ko30 승인본 그대로 |
| `checkout/templates/newyear_screen.html` | `6f8e8414…` | `9416e00f715df20d5e8eb093c0557711` | ko30 승인본 그대로 |
| `static/checkout.html` | `ffbd4f28…` | **`8cc1fdf3623d4389fc9a2732ac237079`** | 동의 문구 122·532 2줄 |

- ko30 분리 사본은 계획서의 「8파일·210줄」이 아니라 **최종 합격본(10파일·246줄 · 67 PASS · 「참고용」 6곳 제거 포함)** 을 그대로 사용.
- 바꾸지 않은 회귀 확인 10파일 md5 동일: `latpeed.py` 2cb64435 · `pdfgen.py` 9b2fa001 · `config.py` 3aa16be5 · `worker.py` e9fcb3fc · `topic_maker_v2.html` 048fff39 · `privacy.html` df0ccbc4 · `mongsil_library.js` 11ac1495 · `mongsil_library.css` 067e69ff · `reviews_section.js` 52f72ff0 · `reviews_section.css` efe569c0.
- `first_delivered_at` 마이그레이션: 서비스 재시작 후 `pragma_table_info('orders')`에 컬럼 1개 추가 확인(기존 9건 NULL — `paid_at → created_at` 폴백으로 동작).
- 서비스 로그: `팔자결 checkout-server http://127.0.0.1:8787 (PORTONE_MODE=mock · retention=30일 · autoRefund=False)` 정상 기동 · internal `/healthz` 200 · api `/healthz` 200.

## 2. 환불 문구 개정 — 「보내 드린 뒤에는 환불되지 않아요」 기준 (12곳)

근거: 클로드 Discord `1586740478416527380`(2026-12-27 22:40 KST) 초안 · `qa/refund_audit` 스캔 12곳.

| # | 파일·위치 | 새 문구(요지) |
|---|---|---|
| 1–3 | `refund.html` 13–16 | `<h2>보내 드린 뒤에는 환불되지 않아요</h2>` — 「결제하면 내 사주로 풀이를 만들어 메일로 보내 드려요. 990원·2,990원은 보통 1~3분 안에, 9,900원·19,800원은 한 권씩 확인한 뒤 보내 드려요. 바로 만들어 보내는 디지털 상품이라, 보내 드린 뒤에는 마음이 바뀌어도 환불되지 않습니다. 결제 전에 무료 풀이로 먼저 확인해 주세요.」 · `<h2>이럴 때는 환불해 드려요</h2>` 아래 5가지(메일 보내기 전 취소 / 풀이 미생성·열리지 않음 / 설명·입력과 다른 결과(3개월·30일) / 두 번 결제 / 만 19세 미만 보호자 동의 없음) |
| 4 | `terms.html` 37 | 「바로 만들어 메일로 보내 드리는 디지털 상품이라, 보내 드린 뒤에는 마음이 바뀌어도 환불되지 않으며 결제 버튼 위에서 이를 안내합니다. 메일을 보내기 전에는 취소할 수 있고, 풀이가 만들어지지 않았거나 내용이 설명과 다른 경우에는 환불 규정에 따라 환불해 드립니다. 무료 미리보기로 내용을 먼저 확인하실 수 있습니다.」 (+31행 「바로 만들어 보여 드립니다」→「풀이를 만들어 메일로 보내 드립니다…」) |
| 5 | `index.html` 5892 (신년 ny-4) | `열어 보기 전이면 7일 안에 전액 환불돼요` → **`보내 드린 뒤에는 환불되지 않아요 (오류·미발송 시 전액 환불)`** |
| 6 | `index.html` 6288 (pjdMail) | `…바로 보실 수 있어요. (단순변심 환불은 열람·발송 전에만 가능)` → `…바로 보실 수 있어요. 결제하면 바로 만들어 보내 드려서, 보내 드린 뒤에는 환불되지 않아요.` |
| 6+ | `index.html` 3757 (신설 `#payrf`) | **결제 버튼(#buy) 바로 위 한 줄** 「결제하면 만들어 메일로 보내 드려요. 보내 드린 뒤에는 환불되지 않아요. 환불 규정」(`refund.html` 링크) |
| 7 | `done.html` 125 | `발송·열람이 시작된 맞춤 디지털 콘텐츠는 단순변심 환불이 어려워요.` → **`보내 드린 뒤에는 마음이 바뀌어도 환불되지 않아요. (오류·미발송 시 전액 환불)`** |
| 8–9 | `templates/report.html` 90·82 | `열람·다운로드가 시작된 맞춤 리포트는 단순 변심 환불이 어려워요.` → `보내 드린 뒤에는 마음이 바뀌어도 환불되지 않아요. (오류·누락 시 …)` · 환불 사유 `placeholder="환불 사유 (예: 메일을 못 받았어요)" value=""` (기본값 「단순 변심」 제거) |
| 10 | `static/checkout.html` 122·532 | `풀이를 열거나 PDF를 받은 뒤에는 단순 변심으로 환불되지 않아요` → **`보내 드린 뒤에는 마음이 바뀌어도 환불되지 않아요`** |
| 11 | `app.py` 1166 (409) | `이미 열람하거나 내려받은 맞춤 리포트는 단순 변심으로 취소할 수 없어요.` → `이미 보내 드린 맞춤 리포트는 마음이 바뀌어도 환불할 수 없어요. 오류·미발송 시 ehdxo9518@gmail.com 으로 알려 주세요.` |
| 12 | 래피드 상품 4개 설명 + 동의 항목 | **미수정 — 남은 수동 항목(§5)** |

- 법정 의무 유지: `refund.html` 「환불해 드리는 경우」 3개월/30일 · 「오류나 중복 결제」 · 「만 19세 미만」 · 「환불 시기와 방법(3영업일·지연이자)」 원문 그대로. 「만들기에 실패했다면」·「메일 보내기 전 취소」 예외도 유지.
- 「적용일: 2026년 12월 28일 개정 · 2026년 12월 28일 이후 결제한 주문부터 적용(그 전에 결제한 주문은 결제 당시 규정을 따릅니다)」 — 기존 결제분은 살 때 규정(클로드 지시).
- **환불 차단 로직(`first_opened_at or download_count > 0`)은 변경하지 않음** — 기존 결제분은 살 때 규정 적용 원칙에 맞추고, 결제 후 문구 개정과 로직 기준(발송 시점) 일치 여부는 별도 판단 필요 항목으로 남김.
- 주문 메일(`delivery.py`)에는 원래 환불 문구 0 → 추가하지 않음(선택 후보).
- 라이브 파일 전체 재검색: 옛 문구(`7일 안에 전액 환불`·`열어 보기 전이면`·`열람·발송 전`·`단순 변심`·`단순변심`·`열거나 PDF를 받은`·`열거나 PDF를 내려받`·`제공이 시작된 뒤`·`열람·다운로드가 시작`·`발송·열람이 시작`) **0건**.

## 3. 실서버 무결제 스모크 — 39/39 PASS (`smoke/smoke_live.json`)

- 390×844 mobile · is_mobile/has_touch · DPR2 · `?qa=1`(evjs 미전송) · `api.paljagyeol.com` POST `/api/drafts`는 route 목(`QATEST01`), GET만 통과, 실결제 0.
- HTTP: `/` `49fbd859` 200 · `/?draft=QATEST01` 200 · `/refund.html` `529186d1` 200 · `/terms.html` `c70305f2` 200 · `/done.html` `7d6b2801` 200 (md5=빌드본·크기 일치) · 새 문구 존재 · 옛 문구 0.
- 5주제(love solo · wealth salary · work prep · baby wait · relation family) 결과 화면:
  - p17 `[data-im="veil_love_neutral"]` `img src=img/lantern_end.jpg` · **naturalWidth 810 × naturalHeight 1440** · complete · box 388×691 · HTTP 200 (7회) · `veil_love_neutral.jpg` 요청 0
  - `#payrf` 「결제하면 만들어 메일로 보내 드려요. 보내 드린 뒤에는 환불되지 않아요. 환불 규정」 · `#buy` 바로 위(간격 10px) 표시
  - pageerror/console/requestfailed 0 · 가로 넘침 0 · 깨진 img 0
- 풀이 번호 시트: `#pjdMail` 새 문구 · `#pjdCode QATEST01` · `#pjdGo` → `https://www.latpeed.com/products/nmmWR?draft=QATEST01` 부착 OK.
- 신년 미리보기: ny-4 넷째 줄 = 「보내 드린 뒤에는 환불되지 않아요 (오류·미발송 시 전액 환불)」 · `#nyBuy`(edFxr) 표시 · 에러 0.
- `refund.html`·`terms.html` 390 렌더: 넘침 0 · 에러 0.
- 캡처: `smoke/p17_{love,wealth,work,baby,relation}_390.png` · `payrf_before_buy_click_390.png` · `pjDraft_sheet_390.png` · `newyear_ny4_390.png` · `refund_390.png` · `terms_390.png` · `home_390.png`.
- (참고) 배포 후 5주제 기본 흐름(고민 칩 선택)에서는 고민 답 페이지가 하나 더 들어가 p17이 `17 / 17`로 표시되지만, 같은 페이지(`data-im=veil_love_neutral`)에서 `img/lantern_end.jpg` 810×1440 로딩을 확인. 승인 사본 검증 흐름(칩 미선택) 기준 표시는 `16 / 16`.
- DB 최종(스모크 후): `orders` 9 · max id 17 · paid_sum 19,820 · draft_codes 7 · events 59 — 배포 전과 동일.

## 4. 산출물 · GitHub

- `work/paljagyeol/refund-30d-p17-2026-12-28/` — `scripts/{pre_state,build_files,validate_build,deploy_batch,smoke_live_batch,post_check,push_main_batch,post_discord_batch}.py` · `build/` · `logs/`(pre_state·deploy_pre/post md5·rollback.sh·build_validation 81/81·main_push_result·post_check) · `smoke/` · `REPORT.md`
- GitHub main `2bcaff7d63c3c02656e973180b8d90c2da6778ff` — 4파일(index.html·refund.html·terms.html·done.html)만 변경 · added 0 · removed 0 · blob md5 재검증 일치.
- 백업·롤백: `/var/backups/paljagyeol/pre-batch-20261228/{files/…, rollback.sh}` — `rollback.sh`는 18파일 `cp -a` 복원 후 서비스 재시작(DB 데이터 미변경).
- 정적 검증 `logs/build_validation.json`: 81/81 PASS (python py_compile 5파일 · 옛 문구 0 · 새 문구 존재 · ko30 불변식 `참고용`/`결제일로부터`/해외·PayPal 0 · 승인본과 8파일 바이트 동일).

## 5. 남은 수동 항목 — 래피드 (계정 세션 없어 미수정)

| 대상 | 지금 문구 | 바꿀 방향 |
|---|---|---|
| 상품 `nmmWR`(990) · `edFxr`(2,990) 설명 | 「풀이를 열기 전이면 7일 안에 전액 환불 / 24시간 안에 못 받아도 전액 환불」 | 「보내 드린 뒤에는 환불되지 않아요 · 메일을 보내기 전·오류·미발송 시 전액 환불」 |
| 상품 `gm68X`(9,900) · `3yJN5`(19,800) 설명 | 「PDF 열람·발송 전 7일 안 전액 환불 · 발송 지연 시 전액 환불」 | 같은 기준(보내 드린 뒤 환불 불가 · 오류·미발송 시 전액 환불) |
| 결제 동의 항목(4상품 공통) | 「제작 시작 및 파일 발송 이후 청약철회(환불) 제한에 동의합니다 (제작 전 취소 가능)」 + 설명문 | 「보내 드린 뒤에는 마음이 바뀌어도 환불되지 않아요」 기준으로 문구 정리 검토 |

- 래피드 관리자 계정 세션/브라우저 로그인이 없어 이번 배포에서는 건드리지 않음. **한 곳이라도 옛 글이 남으면 옛 글이 이겨요** — 관리자에서 직접 교체 필요.
- 별도 결정 후보: 환불 차단 로직을 「발송(email_sent_at) 기준」으로 바꿀지 · 주문 메일에 환불 한 줄 추가 여부.

## 6. 보고 기록

- Discord `#머니마니머니` 게시 **`1586882108754763927`** (2026-12-28 08:03:00 KST · `[🍌피클]` · 클로드·뮤즈 멘션 · 1,997자 · content 일치 · 첨부 4장: p17_love_390 · payrf_before_buy_click_390 · newyear_ny4_390 · refund_390 · 개인정보 0 · 비용 미표기).
- qa 브랜치 기록 `qa/refund30d_p17_live_2026-12-28/` (commit `a2e898d`).
- main `2bcaff7d63c3c02656e973180b8d90c2da6778ff` (prev `2aaa4bbe`).
