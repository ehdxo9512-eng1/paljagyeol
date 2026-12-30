# 카카오 990원 무료 v6 — 격리 클릭 검증 스크린샷 (2026-12-31)

- 화면: `index_kakao_v6.zip` 안 `index.html` md5 **`eb1cf0225f71fabaf7aa27f45b046b9e`** (1,163,413B) — e2e 전용 사본(API 주소만 `http://127.0.0.1:8787` 로 치환, md5 `032616684d657e8f09a798dd8a7146b0`)
- 서버: 격리 로컬 서버(127.0.0.1:8787 · KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터). **라이브 무변경 · 실제 카카오 로그인 0 · 지출 0원**.
- 결과: 단위/통합 **116/116 PASS** · Playwright 클릭 **92/92 PASS** · 배포 dry-run + 롤백 격리 실실행 **14/14 PASS**
- 스크린샷 26장 (390×664 기준, A만 6뷰포트) — viewport만 캡처(주소창·이메일·계정정보 없음)

| 파일 | 내용 |
|---|---|
| `v6_A_first_1280x800.png` | 첫 화면 1280×800 데스크톱 |
| `v6_A_first_360x560.png` | 첫 화면 360×560 — 가장 작은 뷰포트 |
| `v6_A_first_360x640.png` | 첫 화면 360×640 |
| `v6_A_first_390x664.png` | 첫 화면 390×664 — 히어로 노란 배지(카카오 990원 맛보기 1회 무료)와 빨간 버튼, 하단 탭 가림 0 |
| `v6_A_first_390x844.png` | 첫 화면 390×844 |
| `v6_A_first_412x915.png` | 첫 화면 412×915 |
| `v6_B1_mock_authorize_390x664.png` | 로컬 모의 카카오 동의 화면(KAKAO_MOCK=1 · 실제 카카오 아님) |
| `v6_B1_pick_return_hint_390x664.png` | 로그인 복귀 #pick — 「로그인했어요」 안내가 주제 칸 맨 위(#kfHint)에 표시 · 「이름」칸 안 가림 |
| `v6_B2_popup_390x664.png` | 첫 방문 스크롤 팝업 — 「첫 맛보기는 무료로 드려요」 · 노란 카카오 로그인 버튼 |
| `v6_B3_newyear_overlay_no_popup_390x664.png` | 2027 신년 결 오버레이가 열려 있는 동안 팝업 미표시(겹침 0) |
| `v6_B3_popup_after_overlay_closed_390x664.png` | 신년 결 오버레이를 닫고 주제 섹션으로 들어오면 팝업 표시 |
| `v6_C_baby_990_free_card_390x664.png` | 임신·아기 — 990 카드 무료 태그·노란 무료 버튼(동의 창을 먼저 거침) |
| `v6_C_baby_consent_cancel_390x664.png` | 임신·아기 동의 창에서 「그만두기」 — 닫힘 · 풀이 번호 발급 0 · 무료 1회 미차감 |
| `v6_C_baby_consent_dialog_390x664.png` | 임신·아기 민감정보 동의 창(v6 문구) — 「동의하지 않으면 이 풀이는 만들지 않아요」·30일/24시간 구분 |
| `v6_C_baby_consent_ok_390x664.png` | 임신·아기 동의 체크 후 「동의하고 계속하기」 — sensitiveConsentAt 전송·맛보기 만드는 중 |
| `v6_C_baby_free_screen_390x664.png` | 임신·아기 — 무료 완성 화면 |
| `v6_C_love_990_free_card_390x664.png` | 연애 — 990 카드 무료 태그·노란 무료 버튼 |
| `v6_C_love_free_screen_390x664.png` | 연애 — 무료 완성 화면 |
| `v6_C_relation_990_free_card_390x664.png` | 인연 — 990 카드 무료 태그·노란 무료 버튼 |
| `v6_C_relation_free_screen_390x664.png` | 인연 — 무료 완성 화면 |
| `v6_C_wealth_990_free_card_390x664.png` | 재물 — 990 카드 「카카오 첫 1회 무료」 · 노란 「카카오로 무료로 받기」+작은 「로그인하지 않고 990원에 사기」 |
| `v6_C_wealth_free_screen_390x664.png` | 재물 — 무료 완성 → /report/<token>/screen (격리용 가짜 화면 데이터) |
| `v6_C_work_990_free_card_390x664.png` | 일 — 990 카드 무료 태그·노란 무료 버튼(메일 없는 계정 → 메일 입력칸 노출) |
| `v6_C_work_free_screen_390x664.png` | 일 — 무료 완성 화면 |
| `v6_D1_used_result_390x664.png` | 이미 사용 계정 — 무료 문구 0건 · 「990원 결제하기」만 |
| `v6_D2_off_result_390x664.png` | 서버 OFF(FREE_TRIAL_ENABLED=0) — 무료 문구 0건 · 「990원 결제하기」만 |

- v6 변경 확인: 동의 창 문구 3건 수정(위 동의 창 스크린샷) · 「로그인했어요」 안내를 주제 칸 맨 위 `#kfHint`로 옮김(이름칸 겹침 0) · 완성 창 `mail === "sent"`에서만 「메일로도 보내 드렸어요」(5주제 모두 확인).
- 산출: `work/paljagyeol/kakao-v5-e2e-2026-12-30/` (RESULT.md · evidence/ · shots/ · dist/)
