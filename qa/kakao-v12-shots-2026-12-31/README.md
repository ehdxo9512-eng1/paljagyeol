# 카카오 990원 무료 v12 — 320·345·360 실글꼴 재측정 스크린샷 (2026-12-31)

- 화면: Discord `#머니마니머니` 메시지 `1587893604733550662`(클로드) 첨부 `index_kakao_v12.zip` 안 `index.html` **1,166,629B · md5 `8c5d4fac16b0f4ff1b671098c68ace51`** ✅ (v11 `b9686fbb…` 폐기)
- **v11→v12 diff** (`diff_v11_v12.json`): 바뀐 줄은 **8428 한 줄(`<style id="pjkfcss">`) 안 `@media(max-width:345px)` 블록의 두 규칙뿐**(+121B):
  ① `#pjHeroKf{font-size:12.3px;letter-spacing:-.035em;padding:0 9px;gap:4px}` + `#pjHeroKf svg{width:16px;height:16px}` (v11: `font-size:12.6px` 만)
  ② `#prcards .kftag{margin-left:69px}` (v11: `62px`) — padding 4px 7px 5px · 11.3px 그대로
  → **345px 초과 너비(360·375·390·412·430·PC) 변경 0**.
- e2e 사본 `site/index.html` md5 `ff521f95d4ab3048f764f5559c63296f` — API 5곳 → `http://127.0.0.1:8787` · `https://paljagyeol.com/img/` 3곳 → `http://127.0.0.1:8800/img/` · `<head>` 맨 앞 `window.PJ_API_BASE` 주입
- **실글꼴**: fonts.googleapis.com(Gothic A1·Hahmlet·Noto Serif KR) · fonts.gstatic.com · cdn.jsdelivr.net(Pretendard) 만 통과 → `live_cache/webfonts/` 캐시. 매 측정 `document.fonts.status == "loaded"` · Gothic A1 500/700 로드 확인. 그 밖의 https 전부 중단(라이브 무연결). `document.fonts.status` 가 `loaded` 여도 실제 로드 목록에 Gothic A1 이 있는지까지 확인.
- 격리: API 127.0.0.1:8787(KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터) + 정적 8800. **라이브 무변경 · 지출 0원**
- 결과: e2e v12 **51/51 PASS** · deploy `--dry-run` RC0 + rollback 격리 실실행 **14/14 PASS** (v11·v10·v9 payload 거절 포함)
- 라이브 무변경: index `1347eead4ae320fa5047d97e32eb3cc4` · privacy `df0ccbc42b931fd8b3636056cab4dc75` · `/api/kakao/free-trial` 404
- 스크린샷 15장

## ① 히어로 노란 단추 `#pjHeroKf` — 실글꼴 재측정 (320·345·360×664)

| 너비 | 단추 | 글자 | span / 문구 | 넘침 | 좌우 중심 | 아이콘 간격 (카카오→span · span→화살표) | 겹침 | 판정 |
|---|---|---|---|---|---|---|---|---|
| 320x664 | 280×50 | 12.3px · ls -0.4305px · pad 0px 9px · gap 5px | 216 / 212.7px (여유 3.3) | 0 | -2.0px (text-in-span +0.0) | 5.0 · 10.0 (아이콘 16px/15px) | 0 | PASS |
| 345x664 | 305×50 | 12.3px · ls -0.4305px · pad 0px 9px · gap 5px | 241 / 212.7px (여유 28.3) | 0 | -2.0px (text-in-span +0.0) | 5.0 · 10.0 (아이콘 16px/15px) | 0 | PASS |
| 360x664 | 320×50 | 14px · ls -0.28px · pad 0px 9px 0px 11px · gap 5px | 250 / 250.3px (여유 -0.3) | 0.3 | +1.1px (text-in-span +0.1) | 5.0 · 10.0 (아이콘 20px/15px) | 0 | PASS |

- 320: v11 실글꼴이면 span 210에 문구가 안 들어갔을 자리 — v12는 **span 216 / 문구 212.7 (여유 3.3px · 넘침 0)** · 중심 −2.0px. 아이콘 카카오 16px·화살표 15px, 세로 중심 0.0/0.0. 높이 50px.
- 345: span 241 / 문구 212.7 (여유 28.3px) · 중심 −2.0px.
- 360: 글자 14px 그대로 — span 250 / 문구 250.3 (0.3px 소수점) · 중심 +1.1px.
- 320·345·360 모두 빨간 버튼·탭바·결제바 겹침 0 · 오늘의 운세(utm_source=naver) 겹침 0 · 가로넘침 0 · 그림깨짐 0 · 오류 0 · 가운데 hit OK.

### (참고 · 브리프 범위 밖) 375·390·412·430 실글꼴

| 너비 | 글자 | span / 문구 | 넘침 | 좌우 중심 | 비고 |
|---|---|---|---|---|---|
| 375x664 | 14px | 265 / 250.3 | 0 | +1.0 | 변경 없음 · 넘침 0 |
| 390x664 | 15px | 270 / 273.8 | 3.8 | +2.9 | v11부터 그대로(변경 없음) · span 밖 3.8px 넘침, 화살표와 간격 6.2px 남아 잘림 없음 · 중심 +2.9px(≤4) — 실글꼴에서만 드러남(v11은 대체 글꼴로 257.5px 측정) |
| 412x664 | 15px | 292 / 273.8 | 0 | +1.0 | 변경 없음 · 넘침 0 |
| 430x664 | 15px | 310 / 273.8 | 0 | +1.0 | 변경 없음 · 넘침 0 |

## ② 990원 카드 노란 배지 「카카오 로그인 첫 1회 무료」 (320·345·360×664)

| 너비 | 배지 글자 | padding | margin-left | 가격(990원)↔배지 | 배지↔동그라미(.pck) | 세로중심 | 1줄·넘침 |
|---|---|---|---|---|---|---|---|
| 320 | 11.3px | 7px/7px | 69px | **11.9px** | **10.8px** (겹침 0) | 0.0 | 1줄 · 넘침 0 |
| 345 | 11.3px | 7px/7px | 69px | **11.9px** | **35.8px** (겹침 0) | 0.0 | 1줄 · 넘침 0 |
| 360 | 13px | 11px/11px | 70px | **12.9px** | **14.0px** (겹침 0) | 0.0 | 1줄 · 넘침 0 |

- 기대 ~7px vs 실측 **11.9px(320·345) / 12.9px(360)**: 클로드가 margin-left를 +7px(62→69) 올린 결과. 실글꼴 Gothic A1 700에서 「990원」이 v11 대체 글꼴보다 넓어(57.1px) 320은 11.9px — 붙지 않고 잘 보임(4~16px 합격 범위). 360은 변경 없음(70px).
- 320은 배지↔동그라미 10.8px(겹침 0), 345는 35.8px, 360은 14.0px. 1줄 · 좌우 패딩 대칭(7/7 · 11/11) · 넘침 0 · 세로 중심 0.0 · 가로넘침 0 · 그림깨짐 0.

## ③ 팝업 · 결제칸 320×664

- 팝업: 카드 280×317 · 뷰포트 안(173.5~490.5) · h2 「카카오 로그인하면 첫 1회 무료예요」 · 버튼 「카카오 로그인하고 무료로 받기」 250×52 · 「로그인 없이 그냥 볼게요」 185×44 · X 44 · h2/p/go/no/card 넘침 0 · hit 3/3 OK.
- 결제칸: 3칸 행 [990원 / 로그인 1회 무료] [9,900원 / 고민 1개] [19,800원 / 고민 3개] — 행 292/292 · 카드 x 14~306 뷰포트 안 · 버튼 「카카오 로그인하고 무료로 받기」 292×48 잘림 0 · hit OK · dock bottom 664 = vh.

## ④ deploy/rollback v12

- `NEW_INDEX_MD5=8c5d4fac16b0f4ff1b671098c68ace51` · `NEW_INDEX_SIZE=1166629` · 거절 문구 「v12 8c5d4fac… 만 허용 · v11 b9686fbb/v10 8b1df76a/v9 611a3f21/v7 24bd6c4d/v6 eb1cf022/v5 b75c4f60 금지!」
- `dist/` 재생성 (index 8c5d4fac · server 7파일 · templates/report.html · deploy.sh md5 e832f282f2f3fea68176d5d2d1da8657 · rollback.sh md5 a4f6c7466034b5e12bf195e65c2e8aa1) · `bash -n` OK · `--dry-run` RC0 · 격리 실실행 14/14 PASS (v11·v10·v9 거절, rollback 후 index 1347eead · privacy df0ccbc4 · 서버 8파일 기준 md5 · env FREE_TRIAL_ENABLED=0)

## 촬영 목록

| 파일 | 내용 |
|---|---|
| `v12_hero_320x664.png` | 320×664 첫 화면 (실글꼴 Gothic A1) — 노란 단추 「카카오 로그인하고 990원 맛보기 1회 무료」 1줄 · 50px · 글자 12.3px·자간 −.035em·padding 0 9px·카카오 16px · span 216 / 문구 212.7 (여유 3.3px · 넘침 0) · 좌우 중심 −2.0px (≤4) · 빨간 버튼·탭바 겹침 0 |
| `v12_hero_345x664.png` | 345×664 — 노란 단추 1줄 · 50px · span 241 / 문구 212.7 (여유 28.3px · 넘침 0) · 좌우 중심 −2.0px · 겹침 0 |
| `v12_hero_360x664.png` | 360×664 — 노란 단추 1줄 · 50px · 글자 14px · span 250 / 문구 250.3 (0.3px 소수점 반올림) · 좌우 중심 +1.1px · 겹침 0 |
| `v12_paydock_320x664.png` | 결제칸 320×664 — 3칸 행 [990원 / 로그인 1회 무료] · [9,900원 / 고민 1개] · [19,800원 / 고민 3개] (행 292/292 · 카드 좌우 14~306 뷰포트 안) · 버튼 「카카오 로그인하고 무료로 받기」 292×48 · 잘림 0 · hit OK |
| `v12_popup_320x664.png` | 스크롤 팝업 320×664 — 카드 280×317 · h2 「카카오 로그인하면 첫 1회 무료예요」 · 버튼 250×52 / 185×44 / X 44 · h2·p·go·no·card 넘침 0 · hit 3/3 OK |
| `v12_ref_hero_375x664.png` | (참고 · 브리프 범위 밖) 375×664 — 글자 14px · span 265 / 문구 250.3 · 넘침 0 · 중심 +1.0px |
| `v12_ref_hero_390x664.png` | (참고 · 브리프 범위 밖) 390×664 — 글자 15px · span 270 / 문구 273.8 (3.8px 넘침 · 화살표와 간격 6.2px 남음) · 중심 +2.9px (≤4) |
| `v12_ref_hero_412x664.png` | (참고 · 브리프 범위 밖) 412×664 — 글자 15px · span 292 / 문구 273.8 · 넘침 0 · 중심 +1.0px |
| `v12_ref_hero_430x664.png` | (참고 · 브리프 범위 밖) 430×664 — 글자 15px · span 310 / 문구 273.8 · 넘침 0 · 중심 +1.0px |
| `v12_today_320x664.png` | 320×664 · utm_source=naver — 빨간 버튼 20~185(165×48) + 오늘의 운세 단추 191~281(90×48) 나란히 · 탭바 596.6px~ · 겹침 0 · hit 3/3 OK |
| `v12_today_345x664.png` | 345×664 · utm_source=naver — 빨간 20~185 + 오늘의 운세 191~281(90×48) · 겹침 0 · hit 3/3 OK |
| `v12_today_360x664.png` | 360×664 · utm_source=naver — 빨간 20~213 + 오늘의 운세 220~317(97×48) · 겹침 0 · hit 3/3 OK |
| `v12_wealth_990_card_320x664.png` | 재물 320×664 — 990 카드 노란 배지 「카카오 로그인 첫 1회 무료」 패딩 7/7 · 11.3px · margin-left 69px · 가격(990원)↔배지 11.9px · 배지↔동그라미 10.8px · 1줄 · 세로중심 0.0 · 넘침 0 |
| `v12_wealth_990_card_345x664.png` | 재물 345×664 — 990 카드 배지 패딩 7/7 · margin-left 69px · 가격↔배지 11.9px · 배지↔동그라미 35.8px · 1줄 · 넘침 0 |
| `v12_wealth_990_card_360x664.png` | 재물 360×664 — 990 카드 배지 패딩 11/11 · 13px · margin-left 70px (변경 없음) · 가격↔배지 12.9px · 배지↔동그라미 14.0px · 1줄 · 넘침 0 |

## 파일

- `e2e_v12_result.json` · `rollback_isolated_result.json` · `diff_v11_v12.json` · `live_nochange.txt` (이 폴더)
- 전체 산출: `work/paljagyeol/kakao-v12-e2e-2026-12-31/` (`RESULT.md` · `scripts/` · `dist/` · `evidence/` · `shots/`)

## 라이브 무변경 확인

```
live no-change check @ 2026-12-30T18:44:19Z (UTC) / 2026-12-31 03:44:22 KST
GET https://paljagyeol.com/ → 200 · 1138637B · md5 1347eead4ae320fa5047d97e32eb3cc4 (기준 1347eead4ae320fa5047d97e32eb3cc4) OK
GET https://paljagyeol.com/privacy.html → 200 · 9294B · md5 df0ccbc42b931fd8b3636056cab4dc75 (기준 df0ccbc42b931fd8b3636056cab4dc75) OK
GET https://api.paljagyeol.com/api/kakao/free-trial → 404 (기준 404) OK
라이브 서버·DB·env·topic_maker_v2.html 변경 0 · 배포 실행 0 · 지출 0원
이 작업의 외부 요청: Discord 메시지 1건 읽기(GET) · 첨부 zip·png 2건 GET(읽기) · GitHub qa 브랜치 푸시 · Discord #머니마니머니 보고 1건. paljagyeol.com 은 읽기 전용 GET(정적 캐시 누락분)만.
```
