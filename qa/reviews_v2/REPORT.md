# ⭐ 후기 칸 v2 — 확정 6규칙 · 작성 모달 UX · 만세력 출처 1줄 · 개인정보 처리방침 diff

2026-12-25 04:26~04:45 KST · **라이브 무변경** (시안 · diff · 캡처만) · 작업 폴더 `work/paljagyeol/reviews-v2-2026-12-25/`

입력: 클로드 확정 규칙 `1585712982430843041`(①~⑥ + 출처 1줄) · `1585713017209757868`(빠진 것 누를 때 안내 · 풀이 번호 필수) ·
뮤즈 `1585712943763427463`(0건 숨김 · 가격 없음 · 버튼 안내 · 별점 폭 · 390·430 캡처) · 핸드오프 plan.md 9항목.
v1 시안 폴더 `work/paljagyeol/preview-reviews-kasi-2026-12-25/`는 그대로 두고 v2를 독립 폴더에 새로 만들었습니다.

## 기준 파일 (읽기 전용 사본 · 2026-12-25 04:30 KST 서버 md5 대조 일치)
| 파일 | md5 | 비고 |
|---|---|---|
| `index.html` | `89fc26b43cc432ba4a6b0e31f12b9ab4` | `/var/www/paljagyeol/index.html`·`/opt/paljagyeol/pages-repo/index.html`와 동일 |
| `done.html` | `f3fac9783af19f8675177308569c0ba6` | |
| `privacy.html` | `6dc66332bba48398946d613de2dda75f` | 개인정보 처리방침 diff 기준 |
| `checkout/app.py` | `2a044032153ef356bcbf6db15cd2159a` | |
| `checkout/db.py` | `262b176edbc39328bc07cd2424bccff8` | |
| `checkout/config.py` | `3875ab738f67f219763beb9b590e088f` | |
| `checkout/delivery.py` | `f9e8906a6acb1fcd5eee7493c82814bb` | 리포트 발송 메일 |

- 라이브 `curl https://api.paljagyeol.com/api/reviews` → **404** (후기 API 미적용 그대로) · `paljagyeol-checkout` active(01:09 기동).
- 라이브 `/opt/paljagyeol/*`·DB·env·가격·자동발송·`index.html`·`done.html`·`privacy.html` **전부 무변경**.

## 확정 규칙 → 반영 확인표 (9/9)
| # | 확정 규칙 | 반영 | 확인 |
|---|---|---|---|
| 1 | 후기 0건이면 섹션 숨김 · "아직 후기가 없어요" 문구 금지 · 1건부터 노출 | `#reviews`는 HTML에 `hidden`으로 시작 · JS `SEC.hidden = items.length === 0` · 빈 상태 문구·버튼 자체 없음 | 0건 캡처 390/430 `secHidden True cards 0` · 본문에 `아직…후기/첫 후기/후기가 없` 0 · 가상 3건 `secHidden False cards 3` |
| 2 | 구매자만 작성 `REVIEW_REQUIRE_ORDER=1` · 풀이 번호 필수 · 진입은 `done.html` + 리포트 메일 | `config.review_require_order()` 기본 **true** · POST에 `orderCode`(8자리) 또는 `orderToken`(메일 링크) 없으면 400 `REVIEW_ORDER_REQUIRED` · 미결제/없는 번호 400 `REVIEW_ORDER_NOT_FOUND` · 같은 주문 409 · 섹션·공개 화면에 '후기 남기기' 버튼 없음(작성 입구는 done·메일 링크만) | 시험 1a·1b·2·9·10a·10b·11a·11c · done.html `rvLink` `?review=1&code=…` · 메일 텍스트·HTML 후기 링크(19a~19d) |
| 3 | 승인 기본값 `approved=0` · 별점 낮다고 빼지 않음 · 욕설·광고·개인정보만 필터 | `REVIEW_AUTO_APPROVE` 기본 0 · 별점 필터 코드 자체 없음 · 금칙어 + 링크·전화·메신저 정규식 + 허니팟 + IP 10분 3회 | 시험 2(approved=0)·3a(승인 전 0건)·3b·3c · **4a·4b 별점 1 접수→승인→게시** · 7(거절 9종) · 13(429) |
| 4 | 별명만 입력 — 주문 이름 자동으로 안 가져옴 | `order.customer_name` 사용 코드 삭제 · 빈 별명은 `이용자` · 별명은 마스킹 저장(`별빛→별*`) | 시험 2(`별*`, 주문 이름 김준서 안 씀) · **6(주문 이름 홍길동 → `이용자`)** |
| 5 | 임신·자녀(`baby`) 후기에는 주제 이름 라벨 미표시 | `_public_review`: `topic == 'baby'`면 응답에서 `topic`·`topicLabel` **둘 다 생략** · 프론트는 `topicLabel` 있을 때만 태그 생성 | 시험 5b(DB topic=baby) · **5c 공개 응답에 topic·topicLabel 없음 · '임신'/'baby' 문자열 0** · 가상 3건 3번째 카드 태그 `''` |
| 6 | 상품 이름만 표시, 가격 없음 | 카드 태그 = topicLabel(재물·돈길 / 2027 신년운세 …) · 가격·금액 문자열 0 | 시험 3c 응답에 `\d원` 0 · mock 캡처 `bodyPriceNearReview False` · 빌드 검사(섹션·모달·CSS·JS에 `\d원` 0) |
| 7 | 모달 UX — 빠진 필수 항목을 누를 때 그 자리에서 안내 · 별점 칸 폭 고르게 | submit 누르면 4곳(풀이 번호·별점·한줄평·동의) 각 칸 아래에 사유 문구 + `aria-invalid`(빨간 테두리) + 첫 칸 자동 포커스 · 입력하면 그 칸 안내가 사라짐 · `.rvm-stars{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}` | 캡처 `03_modal_err_390/430`: `rvErrCode`·`rvErrStars`·`rvErrText`·`rvErrConsent` 4개 표시 · 별점 폭 **390: 64px×5(간격 8, 합 352 = 컨테이너 352)**, **430: 72px×5** · 부분 입력 시 남은 오류만 표시 |
| 8 | 만세력 출처 1줄 — 푸터 위 한 줄만, 결과 하단 제거, 문구 정확히 `"만세력은 한국천문연구원의 절기 시각으로 계산해요."` | `#basis` 아래 · `<footer class="sec foot">` 바로 위 `<p class="kasisrc">` 1개 · lockfoot(결과 하단) 손대지 않음 | 빌드 검사 `만세력은 …` **1회** · `class="kasisrc"` 1개 · `사주의 연주·월주 경계` 0 · 캡처 390/430 `kasiAboveFooter True` · `kasiCount 1` |
| 9 | 개인정보 처리방침(후기 수집·보관 항목) diff 초안 | `privacy.html`에 `<h2>이용자 후기</h2>` 6항목 추가 + 적용일 `2026년 12월 25일 개정` | `out/privacy_reviews.diff` (29줄) · `out/privacy_reviews.html` |

## 산출물 (`out/` · `captures/` · `submit/`)
| 무엇 | 파일 | md5 |
|---|---|---|
| index v2 (0건 → 숨김, 라이브용) | `out/index_reviews.html` | `b43bf6687513c20f4fffb34a6da95b96` |
| index v2 mock(검수용 배너 포함) | `out/index_reviews.mock.html` | `e0c46e1bbc4844ad0e6193c6a7829073` |
| done.html 후기 링크 시안 | `out/done_reviews.html` | `d704cb1bc105725099e255400f77f63f` |
| privacy.html 초안 | `out/privacy_reviews.html` | `cdd62f95eeda44f308131d92e2791ba7` |
| index 프론트 diff | `out/index_reviews.diff` (387줄) | `cec6792e7ab0c59250d41c53a8b7f32b` |
| done 프론트 diff | `out/done_reviews.diff` (42줄) | `85f42d4efee74fd133d06d5ab5385072` |
| 백엔드 diff (db·config·app + 새 `ops/reviews_admin.py`) | `out/reviews_backend.diff` (451줄) | `00132fcf6eb982446ae598aef8fdceb7` |
| 리포트 메일 diff (delivery.py) | `out/email_reviews.diff` (37줄) | `8f6924992a2a88c90262f785202814fe` |
| 개인정보 처리방침 diff | `out/privacy_reviews.diff` (29줄) | `0b39c2eeabd27a8b340bc62a79cc6829` |
| 패치본 (샌드박스 반영) | `out/patched/{app.py,db.py,config.py,delivery.py,reviews_admin.py}` | app `785720c9…` · db `26ce7474…` · config `f054824f…` · delivery `326e4d76…` · admin `b832fa49…` |

## 백엔드 변경 요약 (`reviews_backend.diff`)
- **DB `reviews`** (v1과 동일 스키마): `topic·rating·body·nickname(마스킹)·verified·order_token_hash(UNIQUE)·approved(기본 0)·approved_at·deleted_at·ip_hash` — 이름·이메일·IP 원문 컬럼 0.
- **config.py**: `review_require_order()` **기본 true**(`REVIEW_REQUIRE_ORDER` 미설정 = 1 · `0/false/no/off`일 때만 끔) · `review_auto_approve()` 기본 0 · `review_rate_limit_per_10min()` 3 · `review_banned_words()`.
- **app.py**
  - `GET /api/reviews?limit&offset` → 승인·비삭제만 `{ok,total,reviews[]}` · `baby`는 `topic`·`topicLabel` 생략 · `Cache-Control: public, max-age=60`.
  - `POST /api/reviews` → 동의 필수 · 별점 1~5(필터 없음) · `_clean_review_text`(태그 제거·평문) · 10~300자 · 금칙어·전화·링크·메신저 차단 · IP 10분 3회(429) · 허니팟 · **주문 확인 필수**: `orderCode`(풀이 번호 8자리 → draft_code/payment_id 대조) 또는 `orderToken`(메일 링크 → `get_by_token`) · 결제 주문만 · 같은 주문 1회(409) · 주제는 주문의 topic을 따름 · 별명은 손님이 적은 값만(마스킹) · 승인 기본 0.
- **ops/reviews_admin.py**: `list [pending|published|all]` · `approve` · `unapprove` · `delete`. 원칙 주석: 욕설·광고·개인정보만 거절, 별점 낮다고 빼지 않음.

## 이메일 추가 (`email_reviews.diff` · delivery.py `build_message`)
- 둘 다 text·html에 `■ 후기: 받아 보신 느낌을 한 줄 남겨 주세요…` + 버튼 `한 줄 후기 남기기` 추가(기존 다시 보기·금액·AI 한 줄 유지).
- 링크: 풀이 번호가 있는 주문 → `https://paljagyeol.com/?review=1&code=<풀이 번호>#reviews` · 없는 주문(래피드 3/5건) → `?review=1&ot=<order_token>#reviews`.
- 프론트 `initQuery`: `ot=`가 있으면 풀이 번호 칸을 숨기고 `결제 확인이 됐어요` 안내, POST에 `orderToken`으로 보냄.
- 참고: 사이트 `pjApplyHash`가 모르는 `#…` 조각을 지워 버려서(`history.replaceState`) 토큰을 조각에 둘 수 없었습니다 → `ot=` 쿼리로. 기본 Referrer-Policy(strict-origin-when-cross-origin)상 해외 폰트·CDN에는 origin만 가고, 같은 서버 접근 로그 수준의 노출(메일의 `/report/<token>` 링크와 동일).

## 시험 · 검사
- **API 단위 시험 `logs/reviews_api_test.json` — 48/48 PASS** (임시 SQLite · Flask test client · 샌드박스):
  0건 목록 · REQUIRE_ORDER 기본 1 · 번호 없이 400 · 풀이 번호 201 pending/verified=1/별명 마스킹/topic 주문 따라감/approved=0 · 승인 전 0건→승인 후 1건 · **별점 1 접수·게시** · **baby 라벨 생략('임신'/'baby' 0)** · **별명 비우면 '이용자'(주문 이름 안 씀)** · 거절 9종(동의·별점 0/6·9자/301자·금칙어·전화·링크·허니팟) · XSS 제거·평문 · 409 · 미결제/없는 번호 400 · **orderToken(메일) 201·verified** · 없는 토큰 400 · 소프트 삭제 · IP 10분 3회 429 · limit/offset·최신순·Cache-Control·CORS · AUTO_APPROVE=1 · REQUIRE_ORDER=0(선택) · CLI 3종+없는 id · 개인정보 원문 컬럼 0 · **메일 링크 4종(code/ot/기존 내용 유지/990원 화면 메일)**.
- **캡처·DOM 검사 `logs/reviews_capture.json`** (390px·430px, 오류 0):
  - `01_zero_390/430_view.png`, `_wrap.png` — 후기 섹션 없음 · 푸터 위 만세력 출처 1줄 (`secHidden True cards 0`).
  - `02_mock3_390/430_wrap.png` — 가상 3건(재물·돈길 ★5 / 2027 신년운세 ★5 / **baby ★4 — 태그 없음**) · 검수용 배너 · 카드에 임신·가격 0.
  - `03_modal_err_390/430.png` — 빈 채로 `후기 남기기` 누르면 4곳에 빨간 안내 · 별점 5칸 같은 폭(64×5 / 72×5).
  - `04_modal_success_390/430.png` — mock POST → `후기를 받았어요. 확인 후 게시돼요.` + `접수 완료`.
  - `05_done_link_390/430.png` — done.html `한 줄 후기 남기기` 버튼 · 번호 넣으면 `?review=1&code=ABCD2345#reviews`.
  - `06_entry_code_390_view.png` — done 링크 진입 → 모달 열림 · 풀이 번호 `ABCD2345` 채워짐.
  - `07_mail_entry_390.png` — 메일 `ot=` 진입 → 풀이 번호 칸 대신 `결제 확인이 됐어요` · POST에 orderToken.
  - `08_email_390_ot.png` / `08_email_390_code.png` — 리포트 메일 하단 후기 상자(공개 주소 `https://paljagyeol.com` 기준).
- 빌드 정적 검사: `만세력은 한국천문연구원의 절기 시각으로 계산해요.` 1회 · `class="kasisrc"` 1개 · `사주의 연주·월주 경계` 0 · `아직…후기/첫 후기/rvEmpty` 0 · 섹션 hidden · 후기 블록 `\d원` 0 · 오류 안내 요소 4개.

## QA · 공유
- `qa` 브랜치 **`qa/reviews_v2/`**: `REPORT.md` · diff 5종 · `privacy_reviews.html` · `captures/` PNG 20장.
- Discord `#머니마니머니` 완료 보고 + 판정 요청 (아래 메시지).

## 검수 포인트 (남는 선택지)
1. **메일 토큰 링크**(`?review=1&ot=<order_token>`) — 풀이 번호 없는 래피드 주문용. 이메일 본문에 이미 `/report/<token>` 이 있어 같은 수준 노출로 봤습니다. 줄이려면 나중에 별도 8자리 '후기 번호' 발급으로 바꿀 수 있습니다.
2. **별명 비우기 허용**(→ `이용자`) — 별명을 필수로 바꿀지는 1줄 변경.
3. **섹션에 '후기 남기기' 버튼 없음** — 작성 입구를 done·메일 링크만으로 좁힌 결과입니다(공개 화면에는 체험 버튼 없음).
4. **후기 주제는 주문 topic 자동**(손님이 고르지 않음) — 상품 이름이 실제 결제 상품과 어긋날 일 없음.
5. i18n 번역 키는 이번에도 없음(한국어 문구만).

## 라이브 반영 순서 (클로드 판정 + 형준님 확인 뒤에만)
1. `db.py`·`config.py`·`app.py`·`delivery.py` 패치 + `ops/reviews_admin.py` → `py_compile` → `systemctl restart paljagyeol-checkout`
2. `curl https://api.paljagyeol.com/api/reviews` → `{"ok":true,"total":0,"reviews":[]}`
3. `index.html`·`done.html`·`privacy.html` 교체(pages-repo 커밋·push + `/var/www/paljagyeol`·`/opt/paljagyeol/pages-repo`)
4. 라이브 390/430 재캡처 → 0건 숨김·출처 1줄 확인 → 클로드·뮤즈 판정 → 형준님 확인
