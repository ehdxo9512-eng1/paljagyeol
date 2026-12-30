# 카카오 990원 무료 v9 — 최종 재촬영 스크린샷 (2026-12-31)

- 화면: `index_kakao_v9.zip` 안 `index.html` md5 **`611a3f21401ae22554bbb8c3660d36a7`** (1,163,776B) — **v8 폐기, v9가 기준**
- **v7→v9 diff**: 한 줄(`<style id="pjkfcss">` … `#kfHint{…}`)의 `#kfHint` 앞에 CSS 규칙 1덩어리(272B) 삽입뿐, 그 외 1,163,504B **바이트 동일**.
  - `#app.landing #hero #pjHeroKf{margin-right:12px!important}`
  - `@media(min-width:1000px){#app.landing #hero .hcopy .hsub{text-align:left!important}body #pjTabbar{left:50px!important;right:auto!important;transform:none!important;width:369px!important;border-radius:18px 18px 0 0}}`
- e2e 사본: `site/index.html` md5 `4b864e7c21aacda2abbc34b7d5ade47f` — API 5곳 → `http://127.0.0.1:8787` · `https://paljagyeol.com/img/` 3곳 → `http://127.0.0.1:8800/img/` · `<head>` 맨 앞에 `window.PJ_API_BASE="http://127.0.0.1:8787"` 주입
- 격리 서버: 127.0.0.1:8787(API · KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터) + 127.0.0.1:8800(정적 · 로컬에 없는 그림 파일은 라이브에서 **읽기 전용 GET** 으로 받아 서빙). **라이브 무변경 · 실제 카카오 로그인 0 · 지출 0원**.
- 결과: e2e v9 **74/74 PASS** · deploy `--dry-run` + rollback 격리 실실행 **14/14 PASS**
- 라이브 무변경 확인: `paljagyeol.com` index md5 `1347eead…` · privacy `df0ccbc4…` · `/api/kakao/free-trial` 404
- 스크린샷 22장 (휴대폰 390×664, PC 1024·1280·1440·1920 + 390 첫 화면) — viewport만 캡처

| 파일 | 내용 |
|---|---|
| `v9_baby_990_card_390x664.png` | 임신·아기 — 990 카드 배지 「990원」 옆 정렬(간격 9.0px, 중심차 0.0px, 패딩 11/11) |
| `v9_baby_done_mail_sent_390x664.png` | 임신·아기 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」 |
| `v9_baby_free_screen_390x664.png` | 임신·아기 — 무료 화면(격리용 가짜 화면 데이터) |
| `v9_desktop_1024x768.png` | PC 1024×768 — 빨간 「무료로 내 사주 펼치기」(#heroGo2) 뷰포트 안(hit=heroGo2) · 탭바(#pjTabbar left 50px·369px)가 빨간 버튼·노란 배지·이름칸을 안 덮음(red y=0) · 배지↔버튼 가로 12.0px · 「회원가입 없이…」 왼쪽 정렬 2줄 · 그림 깨짐 0 |
| `v9_desktop_1280x800.png` | PC 1280×800 — 빨간 버튼 뷰포트 안(hit=heroGo2) · 탭바가 왼쪽(50px)으로 가 빨간 버튼·이름칸 안 덮음 · 배지↔버튼 세로 8.0px · 「회원가입 없이…」 왼쪽 정렬 2줄 · 그림 깨짐 0 |
| `v9_desktop_1440x900.png` | PC 1440×900 — 빨간 버튼 뷰포트 안(hit=heroGo2) · 탭바 겹침 red y=0 x=182.7(안 겹침) · 배지↔버튼 세로 8.0px · 「회원가입 없이…」 왼쪽 정렬 2줄 · 그림 깨짐 0 |
| `v9_desktop_1920x1080.png` | PC 1920×1080 — 빨간 버튼 뷰포트 안(hit=heroGo2) · 탭바 겹침 red y=0 x=49(안 겹침) · 배지↔버튼 세로 8.0px · 「회원가입 없이…」 왼쪽 정렬 2줄 · 그림 깨짐 0 |
| `v9_desktop_390x664.png` | 휴대폰 390×664 첫 화면 — 빨간 버튼 뷰포트 안(hit=heroGo2) · 탭바(596.6px~) 겹침 red y=0 · 배지↔버튼 세로 8.0px · 가로 넘침 0 · 그림 깨짐 0 (휴대폰 6너비 320/360/375/390/412/430 모두 PASS) |
| `v9_love_990_card_390x664.png` | 연애 — 990 카드 배지 「990원」 옆 정렬(간격 9.0px, 중심차 -0.1px, 패딩 11/11) |
| `v9_love_done_mail_sent_390x664.png` | 연애 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」 |
| `v9_love_free_screen_390x664.png` | 연애 — 무료 화면(격리용 가짜 화면 데이터) |
| `v9_relation_990_card_390x664.png` | 인연 — 990 카드 배지 「990원」 옆 정렬(간격 9.0px, 중심차 0.0px, 패딩 11/11) |
| `v9_relation_done_mail_sent_390x664.png` | 인연 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」 |
| `v9_relation_free_screen_390x664.png` | 인연 — 무료 화면(격리용 가짜 화면 데이터) |
| `v9_return_hint_390x664.png` | 복귀 화면 390×664 — window.PJ_API_BASE 후 #kfHint 한 줄(「로그인했어요. 주제를 고르고 생일을 넣으면 990원 맛보기를 한 번 무료로 받아요.」)만 · 「로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요」 0건 · 복귀 직후 성공 토스트 「카카오로 로그인했어요 · 초롱님」 함께 표시 |
| `v9_wealth_990_card_390x664.png` | 재물 — 990 카드: 노란 「카카오 첫 1회 무료」 배지가 「990원」 바로 옆(간격 9.0px, 세로중심차 0.0px, 패딩 11/11, 글자 가운데) |
| `v9_wealth_990_card_paid_scrolled_390x664.png` | 재물 — 같은 화면에서 스크롤만 내리면 「로그인하지 않고 990원에 사기」(14px, 44px 높이)가 보이고 누를 수 있음(스크롤 전에는 뷰포트 밖) |
| `v9_wealth_done_mail_sent_390x664.png` | 재물 — 완성 창 mail="sent": 「맛보기가 다 됐어요」 + 「메일로도 보내 드렸어요. 보관함에서 30일 동안 다시 볼 수 있어요.」 + 「지금 열어 보기」 |
| `v9_wealth_free_screen_390x664.png` | 재물 — 「지금 열어 보기」 → /report/<token>/screen (격리용 가짜 화면 데이터) |
| `v9_work_990_card_390x664.png` | 일 — 990 카드 배지 「990원」 옆 정렬(간격 9.0px, 중심차 0.0px, 패딩 11/11) |
| `v9_work_done_mail_sent_390x664.png` | 일 — 완성 창 mail="sent" · 「메일로도 보내 드렸어요」(메일 없는 계정 → 메일칸 입력 후) |
| `v9_work_free_screen_390x664.png` | 일 — 무료 화면(격리용 가짜 화면 데이터) |

## v9 핵심 확인 (질문 답)
1. **PC 1024×768** — 빨간 「무료로 내 사주 펼치기」(`#heroGo2`)가 아래 메뉴(`#pjTabbar`)에 안 가려짐: 버튼 629.1~677.1px · 탭바 700.6px~ (겹침 0) · hit=heroGo2. 배지↔버튼 가로 12.0px · 배지 한 줄(nowrap) 잘림 0 · 「회원가입 없이…」 왼쪽 정렬 2줄 · 가로 넘침 0 · 그림 깨짐 0.
2. **PC 1280×800 · 1440×900 · 1920×1080** — 모두 빨간 버튼 뷰포트 안(hit=heroGo2) · 탭바가 왼쪽(50px, 369px)으로 가 빨간 버튼·노란 배지·이름칸을 안 덮음(red y=0) · 배지↔버튼 세로 8.0px · 「회원가입 없이…」 왼쪽 정렬 2줄 · 가로 넘침 0 · 그림 깨짐 0.
3. **휴대폰 6너비(320·360·375·390·412·430 × 664)** — 모두 빨간 버튼 뷰포트 안(hit=heroGo2) · 탭바 겹침 red y=0 · 배지↔버튼 세로 8.0px · 배지 잘림 0 · 가로 넘침 0 · 그림 깨짐 0.
4. **990 카드 5주제** — 배지가 「990원」 바로 옆(간격 9.0px, 세로중심차 0.0~-0.1px, 패딩 11/11, 글자 가운데) · 360/390/430px 동일 · 그림 깨짐 0.
5. **복귀 화면** — `#kfHint` 한 줄만 · 「로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요」 0건 · `/api/auth/me` → 격리 API · 이름칸 겹침 0px.
6. **완성 창 mail="sent"** — 5갈래 모두 「메일로도 보내 드렸어요」 표시 · GET /api/kakao/free-trial `order.mail == "sent"` · 「지금 열어 보기」 → /report/<token>/screen 200.

- 첫 방문 팝업(`#pjKfPop`)은 PC 화면 촬영 전에 「로그인 없이 그냥 볼게요」로 닫고 측정(1024에서 1회 뜸 · `popupDismissed: true`).
- 산출: `work/paljagyeol/kakao-v9-e2e-2026-12-31/` (RESULT.md · evidence/e2e_v9_result.json · evidence/diff_v7_v9.json · shots/ · dist/)

## 라이브 무변경 확인
```
== live no-change check 2026-12-30T16:10:35Z ==
paljagyeol.com index md5: 1347eead4ae320fa5047d97e32eb3cc4 (expect 1347eead4ae320fa5047d97e32eb3cc4) http 200 OK
paljagyeol.com/index.html md5: 1347eead4ae320fa5047d97e32eb3cc4 (expect 1347eead4ae320fa5047d97e32eb3cc4) http 200 OK
privacy.html md5: df0ccbc42b931fd8b3636056cab4dc75 (expect df0ccbc42b931fd8b3636056cab4dc75) http 200 OK
GET https://api.paljagyeol.com/api/kakao/free-trial -> 404
```
