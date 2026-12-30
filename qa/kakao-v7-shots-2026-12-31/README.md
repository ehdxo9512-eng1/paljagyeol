# 카카오 990원 무료 v7 — 핵심 재촬영 스크린샷 (2026-12-31)

- 화면: `index_kakao_v7.zip` 안 `index.html` md5 **`24bd6c4d5227dec94b79fcd7b4f6b200`** (1,163,504B) — v6 대비 바뀐 곳: `.kftag` CSS 한 곳(가격 옆 배치: grid-row 1 · justify-self start · width max-content · text-align center · padding 4px 11px 5px · margin-left 70px)
- e2e 사본: `site/index.html` md5 `61e231140521d83e5300f074e1e4c427` — API 5곳 → `http://127.0.0.1:8787` · `https://paljagyeol.com/img/` 3곳 → `http://127.0.0.1:8800/img/` · `<head>` 맨 앞에 `window.PJ_API_BASE="http://127.0.0.1:8787"` 주입
- 격리 서버: 127.0.0.1:8787(API · KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터) + 127.0.0.1:8800(정적 · 로컬에 없는 그림 파일 `img/…`·`assets/…`은 라이브에서 **읽기 전용 GET** 으로 받아 서빙). **라이브 무변경 · 실제 카카오 로그인 0 · 지출 0원**.
- 결과: e2e v7 **49/49 PASS** · deploy `--dry-run` + rollback 격리 실실행 **14/14 PASS** · 라이브 `paljagyeol.com` index md5 `1347eead…` · privacy `df0ccbc4…` · `/api/kakao/free-trial` 404 그대로
- 스크린샷 19장 (390×664 기준, 데스크톱 2장은 1280×800) — viewport만 캡처

| 파일 | 내용 |
|---|---|
| `v7_baby_990_card_390x664.png` | 임신·아기 — 990 카드 배지 「990원」 옆 정렬 |
| `v7_baby_done_mail_sent_390x664.png` | 임신·아기 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」 |
| `v7_baby_free_screen_390x664.png` | 임신·아기 — 무료 화면(격리용 가짜 화면 데이터) |
| `v7_desktop_isolated_1280x800.png` | 격리 사본 v7 1280×800 — 그림 프록시 후: 가운데 패널 guide_cover 보임 · 갈래 카드 5개 그림 보임 · 그림 깨짐 0. 단 하단 탭바가 「이름」 입력칸을 22px 덮음(라이브와 동일) |
| `v7_live_1347eead_desktop_1280x800.png` | 라이브 1347eead 실제 1280×800 (읽기 전용 캡처) — 격리와 같은 그림·같은 배치. 하단 탭바가 「이름」 입력칸을 28px 덮음 → 기존 라이브 결함 |
| `v7_love_990_card_390x664.png` | 연애 — 990 카드 배지 「990원」 옆 정렬 |
| `v7_love_done_mail_sent_390x664.png` | 연애 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」 |
| `v7_love_free_screen_390x664.png` | 연애 — 무료 화면(격리용 가짜 화면 데이터) |
| `v7_relation_990_card_390x664.png` | 인연 — 990 카드 배지 「990원」 옆 정렬 |
| `v7_relation_done_mail_sent_390x664.png` | 인연 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」 |
| `v7_relation_free_screen_390x664.png` | 인연 — 무료 화면(격리용 가짜 화면 데이터) |
| `v7_return_hint_390x664.png` | 복귀 화면 390×664 — window.PJ_API_BASE 설정 후 #kfHint 한 줄(주제 칸 맨 위)만 남음 · 「로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요」 0건 · 복귀 직후 2.8초 성공 토스트「카카오로 로그인했어요 · 초롱님」외 겹치는 안내 없음 |
| `v7_wealth_990_card_390x664.png` | 재물 — 990 카드: 노란 「카카오 첫 1회 무료」 배지가 「990원」 바로 옆(간격 9px, 세로중심 0.0px, 패딩 11/11) · 카드 안으로 정렬 |
| `v7_wealth_990_card_paid_scrolled_390x664.png` | 재물 — 같은 화면에서 스크롤만 내리면 「로그인하지 않고 990원에 사기」(14px, 44px 높이)가 보이고 누를 수 있음(스크롤 전에는 뷰포트 밖 top≈1395px) |
| `v7_wealth_done_mail_sent_390x664.png` | 재물 — 완성 창 mail="sent": 「맛보기가 다 됐어요」 + 「메일로도 보내 드렸어요. 보관함에서 30일 동안 다시 볼 수 있어요.」 + 「지금 열어 보기」 |
| `v7_wealth_free_screen_390x664.png` | 재물 — 「지금 열어 보기」 → /report/<token>/screen (격리용 가짜 화면 데이터) |
| `v7_work_990_card_390x664.png` | 일 — 990 카드 배지 「990원」 옆 정렬 |
| `v7_work_done_mail_sent_390x664.png` | 일 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」(메일 없는 계정 → 메일칸 입력 후) |
| `v7_work_free_screen_390x664.png` | 일 — 무료 화면(격리용 가짜 화면 데이터) |

## 4건 질문 답 요약
1. **두 안내 겹침** — `PJ_API_BASE` 를 격리 API로 넣으니 「로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요」는 0건. `#kfHint` 한 줄만 남음. 복귀 직후 2.8초 동안 mongsil_library 성공 토스트 「카카오로 로그인했어요 · 초롱님」이 함께 보였다 사라짐(모순 아님 · `v7_return_hint_390x664.png`).
2. **990 카드 5장** — 배지가 「990원」 바로 옆(간격 9px, 세로중심차 0.0~0.1px, 패딩 11/11, 글자 가운데) · 360/390/430px 동일 · 그림 깨짐 0.
3. **작은 「로그인하지 않고 990원에 사기」** — 990 카드를 고른 직후 화면(390×664)에서는 뷰포트 아래(top≈1395px)라 스크롤 없이 안 보임. 스크롤하면 보이고 클릭 가능(`v7_wealth_990_card_paid_scrolled_390x664.png`).
4. **데스크톱 1280×800** — 가운데 빈 패널·깨진 그림 5곳은 격리 사본에 그림 파일이 없어서였음(그림 서빙 후 라이브와 동일, 깨짐 0). 하단 탭바가 「이름」칸을 덮는 것은 라이브 1347eead 에도 있음(격리 22px · 라이브 28px) → 기존 라이브 결함.
5. **완성 창 mail="sent"** — 5갈래 모두 「메일로도 보내 드렸어요」 표시 · GET /api/kakao/free-trial `order.mail == "sent"` · `v7_*_done_mail_sent_390x664.png`.

- 산출: `work/paljagyeol/kakao-v7-e2e-2026-12-31/` (RESULT.md · evidence/e2e_v7_result.json · shots/ · dist/)
