# 카카오 무료 990원 UX v19c 후보 — v19b(클로드 inapp) + #kfHint 한옥 톤 + used 3상태 + #kfIn·#kfToast 톤 (2026-12-31 · 라이브 무변경)

- 기반: **v18** `index.html` **1,172,309B · md5 `b8239e85ee5550cc1b47dd52a4198b34`** (현재 라이브) → 클로드 **v19b** `be3102bbe35b6fa65291176a47bf4dbf` (1,174,839B) → 피클 **v19c**
- **v19c 후보**: `index.html` **1176961B · md5 `6c5faa25584dc4a7ef6b1a775e822495`** (v19b + R4~R7 4곳)
- **격리 e2e 230/230 PASS** — app 97/97 · flow 42/42 · reg 32/32 · hint 32/32 · bar 27/27
- 배포 준비: `/root/kakao-v19-inapp-deploy-20261231/` dry-run 통과 · 로컬 격리 시험 13/13 PASS

## 1. 바뀐 것 (v18 → v19)

| # | 내용 |
|---|---|
| v19b | 클로드 v19b 그대로 — 기기별 크롬/사파리 문구 · 「옮긴 뒤에는 생일을 다시 적어 주세요.」 · 복사 문구 1줄 · 1.8초 뒤 「안 열리면 주소를 복사해 주세요」 · `:is(#pjKfPop,#kfIn)` |
| R4 | `#kfHint` — 딥네이비 그라데이션(#1d2748→#0c1229) + #f4cd88 테두리 + 금빛 글로우 · 금빛 알약 배지 + 금빛 볼드 본문 |
| R5 | `hint()` — open(🎁 로그인 완료 · 첫 1회 무료 / 990원 맛보기 1회 무료 / 주제를 고르고 생일을 넣으면 바로 열려요.) · used+order(무료 맛보기는 이미 받으셨어요 / 보관함에서 다시 볼 수 있어요.) · used+!order(카카오 990원 무료 맛보기는 이미 사용하셨어요. / 연동 해제 시 기존 풀이 기록은 파기돼 다시 열 수 없어요.) |
| R6 | `<style id="v19tone">` — `#kfIn` 카드 한옥 톤(딥네이비 그라데이션·#f4cd88 테두리·금빛 글로우·금빛 단추 #ffe76b→#f4cd88) |
| R7 | `#kfToast` 도 같은 한옥 톤 + `.kfh-*` 스타일 공유(결과 화면 복귀 시 폴백) |

## 2. 상태별 #kfHint

| state / order | 배지 | 본문 | 아래줄 |
|---|---|---|---|
| open (로그인 복귀) | 🎁 로그인 완료 · 첫 1회 무료 | **990원 맛보기 1회 무료** | 주제를 고르고 생일을 넣으면 바로 열려요. |
| used + order | — | 무료 맛보기는 이미 받으셨어요 | 보관함에서 다시 볼 수 있어요. |
| used + !order (연동 해제 후 재로그인 등) | — | 카카오 990원 무료 맛보기는 이미 사용하셨어요. | 연동 해제 시 기존 풀이 기록은 파기돼 다시 열 수 없어요. |

## 3. 격리 e2e (`e2e_inapp_result.json`)

환경: API `127.0.0.1:8787` (`scripts/e2e_server.py` · 서버 코드 = 라이브 `/opt/paljagyeol/checkout-server/checkout` 6파일 그대로(해시 차단 패치 포함) · KAKAO_MOCK=1 · 이메일 sink · 가짜 화면) + 정적 `127.0.0.1:8800` (`site/index.html` = v19 e2e 사본) · 라이브 GET 0건.

- **app** — 캐시워크/당근 Android·iOS UA × 390·320: 히어로 노란 단추 → `#kfIn` 문구·버튼·레이아웃·hit → 주소 복사하기(클립보드 `https://127.0.0.1:8800/`) → 「그냥 여기서 로그인하기」 `/api/auth/kakao/login` 정확히 1건 → mock-authorize. × 닫기·다시 열림·배경 탭 닫기, #pjKfPop 경로.
- **flow** — 앱 안에서 2/17 카드 무료 버튼 / 하단 슬림 바 [무료 받기] → POST /api/drafts 1건 → `#kfIn` → 그냥 로그인 1건.
- **reg** — 카카오톡 인앱(KAKAOTALK UA)·일반 Chrome(Android·데스크톱): `#kfIn` 이 아예 없음 + v18 흐름 그대로(히어로 로그인 → mock 동의 → 복귀 힌트, 비로그인 카드 → draft 1 → login 1, 로그인 후 카드/바 문구).
- **hint** — v18(전) vs v19(후) open 390·320 · used+order 390(+ 보관함 /api/library amount=0 무료 주문 노출) · used+!order 390(연동 해제 → 재로그인).
- **bar** — #kfbar 3상태: 비로그인 open(390·320) 「카카오 로그인 첫 1회 무료」 · 로그인 open 「990원 맛보기 1회 무료」 · 로그인 used 미노출 · × 닫기 유지 · [무료 받기] 클릭 · scroll 대상 = window 계측.

## 4. 스크린샷 (25장)

| 파일 | 설명 |
|---|---|
| `shots/v19_inapp_android_390.png` | v19c · 캐시워크 Android UA · 390 — #kfIn 안내창 (크롬에서 열기 / 주소 복사하기 / 그냥 여기서 로그인하기, 「옮긴 뒤에는 생일을 다시 적어 주세요.」) |
| `shots/v19_inapp_ios_390.png` | v19c · 캐시워크 iOS UA · 390 — #kfIn 안내창 (주소 복사하기 / 그냥 여기서 로그인하기 · 사파리 문구 · 크롬 단추 없음) |
| `shots/v19_inapp_karrot_android_390.png` | v19c · 당근(KARROT 26.52.0) Android UA · 390 — #kfIn 안내창 |
| `shots/v19_inapp_karrot_ios_390.png` | v19c · 당근 iOS UA · 390 — #kfIn 안내창 |
| `shots/v19_inapp_karrot_android_320.png` | v19c · 당근 Android · 320 — #kfIn 안내창 |
| `shots/v19_inapp_cashwalk_android_320.png` | v19c · 캐시워크 Android · 320 — #kfIn 안내창 |
| `shots/v19_inapp_chrome_timeout_390.png` | v19c · 캐시워크 Android · 「크롬에서 열기」 탭 → 1.8초 뒤 단추 「안 열리면 주소를 복사해 주세요」 |
| `shots/v19_inapp_from_pjkfpop_390.png` | v19c · 당근 Android · 주제 팝업(#pjKfPop) 「카카오 로그인하고 무료로 받기」 → #kfIn |
| `shots/v19_kfhint_390.png` | v19c · 390 — 로그인 복귀 #kfHint open (금빛 알약 배지 「🎁 로그인 완료 · 첫 1회 무료」 + 금빛 볼드 「990원 맛보기 1회 무료」 + 「주제를 고르고 생일을 넣으면 바로 열려요.」) |
| `shots/v19_kfhint_320.png` | v19c · 320 — #kfHint open |
| `shots/v19_kfhint_used_order_390.png` | v19c · 390 — #kfHint used+order 「무료 맛보기는 이미 받으셨어요 / 보관함에서 다시 볼 수 있어요.」 |
| `shots/v19_kfhint_used_noorder_390.png` | v19c · 390 — #kfHint used+!order(연동 해제 후 재로그인) 「카카오 990원 무료 맛보기는 이미 사용하셨어요. / 연동 해제 시 기존 풀이 기록은 파기돼 다시 열 수 없어요.」 |
| `shots/v19_kfhint_used_noorder_toast_390.png` | v19c · 390 — 결과 화면 복귀(#xtp 없음) → #kfToast 폴백도 같은 한옥 톤·같은 문구 |
| `shots/v19_library_free_390.png` | v19c · 390 — 보관함 탭에 amount=0 무료 맛보기 주문 노출 |
| `shots/v18_kfhint_before_390.png` | v18(전) · 390 — 옛 #kfHint (밋밋한 남색 + 흰 글씨) |
| `shots/v18_kfhint_before_320.png` | v18(전) · 320 — 옛 #kfHint |
| `shots/v19_bar_loggedout_390.png` | v19c · 390 — 비로그인 open 하단 슬림 바 「카카오 로그인 첫 1회 무료 [무료 받기] ×」 |
| `shots/v19_bar_loggedin_390.png` | v19c · 390 — 로그인 open 하단 슬림 바 「990원 맛보기 1회 무료 [무료 받기] ×」 |
| `shots/v19_bar_loggedout_320.png` | v19c · 320 — 비로그인 open 하단 슬림 바 |
| `shots/v19_bar_loggedin_320.png` | v19c · 320 — 로그인 open 하단 슬림 바 |
| `shots/v19_bar_loggedin_click_390.png` | v19c · 로그인 open — 하단 바 [무료 받기] → draft → 「맛보기를 만들고 있어요」 |
| `shots/v19_bar_inapp_dialog_390.png` | v19c · 캐시워크 Android — 하단 바 [무료 받기] → draft → #kfIn |
| `shots/v19_inapp_card_karrot_android_320.png` | v19c · 당근 Android · 320 — 2/17 카드 무료 버튼 → draft → #kfIn |
| `shots/v19_inapp_card_cashwalk_ios_390.png` | v19c · 캐시워크 iOS · 390 — 2/17 카드 무료 버튼 → draft → #kfIn |
| `shots/v19_inapp_bar_cashwalk_android_390.png` | v19c · 캐시워크 Android · 390 — 하단 바 [무료 받기] → draft → #kfIn |

## 5. 파일

- `patch_build_v19.json` · `e2e_inapp_result.json` · `e2e_inapp_{app,flow,reg,hint,bar}.json` · `live_nochange.txt` · `deploy_remote_prep.json` · `deploy_local_test.json` · `live_server_files.json` · `qa_README.md`
- 작업 폴더 `work/paljagyeol/kakao-v19-2026-12-31/`

## 6. 라이브 무변경 확인 (읽기 전용)

```
live check 2026-12-31 11:41:43 KST (GET only)
GET https://paljagyeol.com/  status=200 md5=b8239e85ee5550cc1b47dd52a4198b34 bytes=1172309
GET https://api.paljagyeol.com/api/kakao/free-trial  {"status": 200, "body": {"state": "open", "hasEmail": false, "order": null}}
GET https://paljagyeol.com/privacy.html  {"status": 200, "md5": "2b52a166c57542a22d1b7e5fc8b73074", "bytes": 11406, "has_nickname": true, "has_purpose": true, "has_retention": true}
```

