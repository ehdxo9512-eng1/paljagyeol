# 카카오 990원 무료 v13 — 360·375·390·393 실글꼴 재측정 스크린샷 (2026-12-31)

- 화면: Discord `#머니마니머니` 메시지 `1587907220429996273`(클로드, 2026-12-31 03:56 KST) 첨부 `index_kakao_v13.zip`(366,655B) 안 `index.html` **1,166,714B · md5 `60b6807de120861ed4e487cbb2797c6c`** ✅ (v12 `8c5d4fac…` 폐기)
- **v12→v13 diff** (`diff_v12_v13.json`): 바뀐 줄 **2줄뿐**(+85B · 글자 +83)
  - 8428행 `<style id="pjkfcss">`: ① `@media(max-width:404px){#app.landing #hero #pjHeroKf{font-size:14.5px!important}}` 추가 ② `@media(max-width:379px)` `#pjHeroKf` font-size **14 → 13.7px**
  - 2681행 히어로 무료 줄 HTML: `일간 풀이` · `타고난 결` 의 공백 2곳 → **NBSP(U+00A0)** (줄갈림 방지, `word-break:keep-all` · `text-wrap:balance`)
  - 적용 글자 크기: ≤345 **12.3px**(변경 없음) / 346~379 **13.7px** / 380~404 **14.5px** / ≥405 15px(변경 없음). 그 밖의 CSS·HTML·JS 변경 0.
- e2e 사본 `site/index.html` md5 `a096100a97ed341afa9830be7da90ba9` — API 5곳 → `http://127.0.0.1:8787` · `https://paljagyeol.com/img/` 3곳 → `http://127.0.0.1:8800/img/` · `<head>` 맨 앞 `window.PJ_API_BASE` 주입
- **실글꼴**: fonts.googleapis.com(Gothic A1·Hahmlet·Noto Serif KR) · fonts.gstatic.com · cdn.jsdelivr.net(Pretendard) 만 통과 → `live_cache/webfonts/` 캐시. 매 측정 `document.fonts.status == "loaded"` + Gothic A1 로드(500/700 check) 확인. 그 밖의 https 전부 중단(라이브 무연결).
- 격리: API 127.0.0.1:8787(KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터) + 정적 8800. **라이브 무변경 · 지출 0원**
- 결과: e2e v13 **56/56 PASS** · deploy `--dry-run` RC0 + rollback 격리 실실행 **14/14 PASS** (v12·v11·v10·v9 payload 거절 포함)
- 라이브 무변경: index `1347eead4ae320fa5047d97e32eb3cc4` · privacy `df0ccbc42b931fd8b3636056cab4dc75` · `/api/kakao/free-trial` 404
- 스크린샷 8장 (히어로 4 + 무료 줄 클립 4)

## ① 히어로 노란 단추 `#pjHeroKf` — 실글꼴 재측정 (360·375·390·393×664)

| 너비 | 글자 · 자간 | 단추 | span / 문구 | 여유 · 넘침 | 좌우 중심 (text-in-span) | 아이콘 카카오/화살표 · 세로중심 | 간격 카카오→span / span→화살표 | 겹침 | 높이·줄 |
|---|---|---|---|---|---|---|---|---|---|
| 360 | 13.7px · -0.274px | 320×50 | 250 / 242.4px | +7.6 / 0 | +1.0 (+0.0) | 20px/15px · +0.0/+0.0 | 5.0 / 10.0 | 0 | 50px · 1줄 |
| 375 | 13.7px · -0.274px | 335×50 | 265 / 242.4px | +22.6 / 0 | +1.0 (+0.0) | 20px/15px · +0.0/+0.0 | 5.0 / 10.0 | 0 | 50px · 1줄 |
| 390 | 14.5px · -0.29px | 350×50 | 270 / 259.1px | +10.9 / 0 | +1.0 (+0.0) | 20px/15px · +0.0/+0.0 | 5.0 / 10.0 | 0 | 50px · 1줄 |
| 393 | 14.5px · -0.29px | 353×50 | 273 / 259.1px | +13.9 / 0 | +1.0 (+0.0) | 20px/15px · +0.0/+0.0 | 5.0 / 10.0 | 0 | 50px · 1줄 |

- 공통: 문구 「카카오 로그인하고 990원 맛보기 1회 무료」 · `BUTTON` · white-space nowrap · btn scrollW==clientW · 가운데 hit=B(ok) · 빨간 버튼 hit=heroGo2(ok) · 빨간버튼↔노란단추 14.0px · 빨간·탭바·결제바 겹침 0 · 가로넘침 0 · 그림깨짐 0 · 페이지오류 0. padding 은 360·375 `0 9px 0 11px` · 390·393 `0 14px 0 16px`, gap 5px.
- **390** (v12에서 문구 273.8 vs span 270 → 3.8px 넘침이던 곳): 14.5px 적용 → span 270 / 문구 **259.1** = **여유 10.9px · 넘침 0** · 중심 +1.0px(≤4).
- **393**: 14.5px · span 273 / 문구 259.1 = 여유 13.9px · 넘침 0 · 중심 +1.0px.
- **360** (v12에서 250.3 vs 250 → 0.3px): 13.7px 적용 → span 250 / 문구 **242.4** = **여유 7.6px · 넘침 0** · 중심 +1.0px.
- **375**: 13.7px · span 265 / 문구 242.4 = 여유 22.6px · 넘침 0 · 중심 +1.0px.
- 아이콘 간격(경계 상자 기준): 카카오→span 5.0px · span→화살표 10.0px (글자 기준 카카오→글자 8.8~12.0 · 글자→화살표 13.8~17.0) · 세로 중심 0.0/0.0.

## ② 첫 화면 무료 줄(`.hval` 첫 li) — 「타고난 결」·「일간 풀이」 줄갈림 방지 (360·375·390·393×664)

| 너비 | 줄 | 줄 텍스트 | 「일간 풀이」 | 「타고난 결」 | NBSP | 넘침 |
|---|---|---|---|---|---|---|
| 360 | **2줄** | 「정통 명식표 · 일간 풀이 ·」 / 「타고난 결 · 앞으로의 흐름 맛보기」 | 1줄 · 47px | 1줄 · 47px | 2 | 0 (span 279/279 · li 320/320) |
| 375 | **1줄** | 「정통 명식표 · 일간 풀이 · 타고난 결 · 앞으로의 흐름 맛보기」 | 1줄 · 47px | 1줄 · 47px | 2 | 0 (span 284/284 · li 335/335) |
| 390 | **1줄** | 「정통 명식표 · 일간 풀이 · 타고난 결 · 앞으로의 흐름 맛보기」 | 1줄 · 47px | 1줄 · 47px | 2 | 0 (span 284/284 · li 350/350) |
| 393 | **1줄** | 「정통 명식표 · 일간 풀이 · 타고난 결 · 앞으로의 흐름 맛보기」 | 1줄 · 47px | 1줄 · 47px | 2 | 0 (span 284/284 · li 353/353) |

- **v12 → v13 비교** (`free_compare_v12_v13.json`): v12 360×664에서는 「정통 명식표 · 일간 풀이 · 타고난」 / 「결 · 앞으로의 흐름 맛보기」 → **「타고난 결」이 2줄로 갈라졌다**(「타고난 」/「결」). v13 360은 「정통 명식표 · 일간 풀이 ·」 / 「타고난 결 · 앞으로의 흐름 맛보기」 → 두 용어가 각각 한 줄이고, 줄바꿈은 `·` 뒤 일반 공백(U+0020)에서만 일어난다.
- 375·390·393은 v12·v13 모두 1줄(문구 284px) — v13도 「일간 풀이」·「타고난 결」 각각 1줄 · NBSP 2개 유지 · 줄바꿈 0곳.
- 공통: 무료 줄 보임·뷰포트 안(li 상단 387.6px) · 실글꼴(Gothic A1 로드 · Pretendard 우선 font-family) · `word-break: keep-all` · `text-wrap: balance` · font 12.5px · span/li scrollW==clientW · 가로넘침 0 · 그림깨짐 0 · 오류 0.

## ③ deploy/rollback v13

- `NEW_INDEX_MD5=60b6807de120861ed4e487cbb2797c6c` · `NEW_INDEX_SIZE=1166714` · 거절 문구 「v13 60b6807d… 만 허용 · v12 8c5d4fac/v11 b9686fbb/v10 8b1df76a/v9 611a3f21/v7 24bd6c4d/v6 eb1cf022/v5 b75c4f60 금지!」
- `dist/` 재생성 (index 60b6807d · server 7파일 · templates/report.html · deploy.sh md5 662fdc522398dc27f72470916de821cb · rollback.sh md5 8f6bc4217b3d29e31ac0ba473fd4ef36) · `bash -n` OK · `--dry-run` RC0 · 격리 실실행 14/14 PASS (v12·v11·v10·v9 거절, rollback 후 index 1347eead · privacy df0ccbc4 · 서버 8파일 기준 md5 · env FREE_TRIAL_ENABLED=0)

## 촬영 목록

| 파일 | 내용 |
|---|---|
| `v13_freeline_360x664.png` | 360×664 첫 화면 무료 줄 클립 — 줄 2: 「정통 명식표 · 일간 풀이 ·」 / 「타고난 결 · 앞으로의 흐름 맛보기」 · 「일간 풀이」 1줄 · 「타고난 결」 1줄 · NBSP 2 · 넘침 0 |
| `v13_freeline_375x664.png` | 375×664 첫 화면 무료 줄 클립 — 줄 1: 「정통 명식표 · 일간 풀이 · 타고난 결 · 앞으로의 흐름 맛보기」 · 「일간 풀이」 1줄 · 「타고난 결」 1줄 · NBSP 2 · 넘침 0 |
| `v13_freeline_390x664.png` | 390×664 첫 화면 무료 줄 클립 — 줄 1: 「정통 명식표 · 일간 풀이 · 타고난 결 · 앞으로의 흐름 맛보기」 · 「일간 풀이」 1줄 · 「타고난 결」 1줄 · NBSP 2 · 넘침 0 |
| `v13_freeline_393x664.png` | 393×664 첫 화면 무료 줄 클립 — 줄 1: 「정통 명식표 · 일간 풀이 · 타고난 결 · 앞으로의 흐름 맛보기」 · 「일간 풀이」 1줄 · 「타고난 결」 1줄 · NBSP 2 · 넘침 0 |
| `v13_hero_360x664.png` | 360×664 첫 화면 (실글꼴 Gothic A1) — 노란 단추 「카카오 로그인하고 990원 맛보기 1회 무료」 1줄 · 50px · 글자 13.7px · 자간 -0.274px · span 250 / 문구 242.4 (여유 7.6px · 넘침 0) · 좌우 중심 +1.0px (≤4) · 카카오 20px/화살표 15px, 간격 5.0/10.0 · 겹침 0 |
| `v13_hero_375x664.png` | 375×664 첫 화면 (실글꼴 Gothic A1) — 노란 단추 「카카오 로그인하고 990원 맛보기 1회 무료」 1줄 · 50px · 글자 13.7px · 자간 -0.274px · span 265 / 문구 242.4 (여유 22.6px · 넘침 0) · 좌우 중심 +1.0px (≤4) · 카카오 20px/화살표 15px, 간격 5.0/10.0 · 겹침 0 |
| `v13_hero_390x664.png` | 390×664 첫 화면 (실글꼴 Gothic A1) — 노란 단추 「카카오 로그인하고 990원 맛보기 1회 무료」 1줄 · 50px · 글자 14.5px · 자간 -0.29px · span 270 / 문구 259.1 (여유 10.9px · 넘침 0) · 좌우 중심 +1.0px (≤4) · 카카오 20px/화살표 15px, 간격 5.0/10.0 · 겹침 0 |
| `v13_hero_393x664.png` | 393×664 첫 화면 (실글꼴 Gothic A1) — 노란 단추 「카카오 로그인하고 990원 맛보기 1회 무료」 1줄 · 50px · 글자 14.5px · 자간 -0.29px · span 273 / 문구 259.1 (여유 13.9px · 넘침 0) · 좌우 중심 +1.0px (≤4) · 카카오 20px/화살표 15px, 간격 5.0/10.0 · 겹침 0 |

## 파일

- `e2e_v13_result.json` · `rollback_isolated_result.json` · `diff_v12_v13.json` · `free_compare_v12_v13.json` · `live_nochange.txt` (이 폴더)
- 전체 산출: `work/paljagyeol/kakao-v13-e2e-2026-12-31/` (`RESULT.md` · `scripts/` · `dist/` · `evidence/` · `shots/`)

## 라이브 무변경 확인

```
live no-change check @ 2026-12-30T19:07:39Z (UTC) / 2026-12-31 04:07:39 KST
GET https://paljagyeol.com/ → 200 · 1138637B · md5 1347eead4ae320fa5047d97e32eb3cc4 (기준 1347eead4ae320fa5047d97e32eb3cc4) OK
GET https://paljagyeol.com/privacy.html → 200 · 9294B · md5 df0ccbc42b931fd8b3636056cab4dc75 (기준 df0ccbc42b931fd8b3636056cab4dc75) OK
GET https://api.paljagyeol.com/api/kakao/free-trial → 404 (기준 404) OK
라이브 서버·DB·env·topic_maker_v2.html 변경 0 · 배포 실행 0 · 지출 0원
이 작업의 외부 요청: Discord 메시지 1건 읽기(GET) · 첨부 zip GET(읽기) · GitHub qa 브랜치 푸시 · Discord #머니마니머니 보고 1건. paljagyeol.com 은 읽기 전용 GET 3건.
```
