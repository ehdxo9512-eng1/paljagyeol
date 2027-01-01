# ✨ v42 + D안 로열 크림슨 + 카톡 노랑 + 상단 띠 가격 제거 — 격리 빌드·전수 검증·비교 캡처·4초 MP4 (미배포)

> **결론**: 클로드 `v42`(`3338c5a9…`)에 형준님 확정 **D안 · 로열 크림슨 빛 스윕**(주력 9,900/7,920원) + **정통 카카오 노랑 `#FEE500`**(로그인 `.cpaf`, `#191919` 글자·말풍선)을 `<style id="pjluxfx">` **1블록**으로, 그리고 `#51786` **상단 `✦ 2027` 띠에서 가격 숫자 제거**(JS 1줄)를 얹어 **격리 후보 `index_v42_d_ky.html`** 완성.
> **정적 28/28 PASS · 동적 262/262 PASS(6조합 + reduced)**. **라이브·DB·GitHub `main` 무변경**(라이브 GET md5 `1ca91add…` v41 그대로). 형준님 최종 확인 1탭 전까지 배포 금지.

- 작업 폴더: `work/paljagyeol/v42-d-kakao-yellow-2027-01-01/`
- **후보 파일**: `work/paljagyeol/v42-d-kakao-yellow-2027-01-01/index_v42_d_ky.html`
  - **md5 `866115957ee46ffd33a52e242e72cfd7` · 1,220,943B** (v42 대비 **+5,591B**: 띠 문구 −37B + 스타일 블록 +5,628B)
  - md5 파일: `index_v42_d_ky.html.md5`
- 빌드 시각: 2027-01-01 09:12:06 KST · 검증: 09:16~09:25 KST · MP4: 09:27 KST

## 1. 소스 수신 & 기준 검증

| 항목 | 값 | 확인 |
|---|---|---|
| Discord `#머니마니머니` 클로드 `1588345266862428210` 첨부 `v42.zip` | 379,001B · 내부 `index.html` **1,215,352B** | `src/v42.zip` · `src/index.html` |
| 내부 `index.html` md5 | **`3338c5a9f8d9a50dd715916db226ecb1`** | 브리프 값과 **정확 일치** |
| v41(`1ca91add481e4795723a2fc63b08d199` · 1,215,364B) | `work/paljagyeol/v41-deploy-2027-01-01/src/index.html` | 기준 diff 확보 |
| 크기 차 | v42 − v41 = **−12B** (문자열 1개 삭제·1개 치환·1줄 추가) | |

### v41 → v42 diff — 딱 3곳, 전부 **「도시 안 고르면 서울」** (다른 변경 0)

| # | 줄 | v41 | v42 |
|---|---|---|---|
| ① | 3494 | `<p class="gcityhint" id="xgcityhint">위에 없는 도시나 해외는 여기서 검색해 주세요</p>` | `안 고르면 서울로 봐요. 다른 도시나 해외는 여기서 검색해 주세요` (문구 1곳) |
| ② | 3629 | `if(!m("xp").value&&!_unkT)return"태어난 도시를 눌러 주세요.";` **있음(1)** | **삭제(0)** → 그대로 `window.__pjAutoCity=!m("xp").value; if(!m("xp").value){m("xp").value="0"; m("xp").dispatchEvent(new Event("change",{bubbles:true}));}` |
| ③ | 8478 (`<style id="pjcpjs">` 안 CSS 문자열) | 없음 | `#xpcityreq{display:none!important}` 1줄 추가 |

- 마커: `태어난 도시를 눌러 주세요` 1→**0** · `안 고르면 서울로 봐요` 0→**1** · `#xpcityreq{display:none!important}` 0→**1** · `__pjAutoCity` 3→3.
- `v42`에는 **v41 전부 포함**: 「그려 볼 인연」 안 골라도 진행(`그려 볼 인연을 골라 주세요` 0 · `on("#xi")` 0), 「안 골라도 볼 수 있어요」, `r_tp`/`r_p2`/`r_dock`, 20% 할인가, 신년 2,392원 로직, `#cpbar`·`#cpbox`·`.cpaf`(카톡 로그인 생성 JS + `#fee500` 기본 규칙 18px 아이콘) 그대로.

## 2. 빌드 — 변경 2가지 (둘 다 v42 바이트에 정확히 되돌릴 수 있음: `evidence/build.json`)

### 변경 A — 형준님 `#51786` 상단 `✦ 2027` 띠 가격 제거 (JS 1줄 안 문자열 1곳만)
`pjcpjs` 의 `bar()` `b.innerHTML` 안, **none(로그인 전)** 2줄:
- 전: `<span class="cpex">모든 주제, 신년운세는 <em>'+won(deal("newyear_990").n)+'원</em></span>`
- 후: `<span class="cpex">모든 주제에 바로 적용돼요</span>` (가격 계산·`<em>` 제거 · **치환 정확히 1곳**)
- 1줄 `✦ 2027 로그인하면 20% 할인`(cp27 배지 + `로그인하면 <em>20% 할인</em>`)과 버튼 `카톡 로그인`은 **v42 그대로**. ready 문구(`20% 쿠폰을 받았어요 / 결제할 때 저절로 적용돼요`)도 그대로.
- `#cpbar` CSS·`#cpbox`·가격표 등 다른 곳 **변경 0**. 띠 문구 이외 JS/HTML 변경 0 (베이스 `src/index_v42_banner.html` = v42와 이 1곳만 다름, −37B, md5 `c9be4a70d39d9e41468e6f13e19e2ffe`).
- 참고: `innerText` 는 `2027로그인하면 20% 할인` 로 붙어 읽히지만 `✦2027` 은 **별도 알약 배지**(`margin-right`·금테) 안이라 화면에는 `✦ 2027` 배지 + `로그인하면 20% 할인` 으로 보인다(캡처 확인).

### 변경 B — 형준님 `#51601` + `#51610` `</body>` 앞 `<style id="pjluxfx">` **1블록만** (순수 CSS · JS/DOM/문구/이벤트 0)

| 대상 | 적용 |
|---|---|
| **주력 `.mz-cta`** (`9,900원` / `7,920원`) | **D안 · 로열 크림슨 빛 스윕** — `linear-gradient(180deg,#B32542 0%,#9A1C37 46%,#7E152C 100%)` + 진주빛 상단 하이라이트(`rgba(255,235,240,.45)` inset / 상단 오버레이 `.18→0`) + **대각선 실크 화이트 스윕 3.2s**(`luxSweepD`, `::before` `background-position`) + **크림슨 아우라 호흡 3.2s**(`luxAuraD`: 18↔34px) + 펄 글로우 호흡(`luxGlowD`, `::after`) · 글자 순백 `#FFFFFF` |
| **보조 `.mz-cta.gh`** (`990원` / `792원`) | D안 **슬레이트-와인 반투명 글래스** `rgba(54,26,44,.58)→rgba(18,14,30,.62)` + **실버로즈 아웃라인** `1px solid rgba(232,170,190,.38)` · `#F5EAEF` · **애니메이션 0** |
| **카카오 로그인 `.cpaf`** (none) | **정통 카카오 노랑 `#FEE500`** 바탕 + **`#191919`** 글자·`b`·말풍선 SVG(`#pj-ic-kakao` `currentColor`) · 그림자는 `0 6px 16px rgba(0,0,0,.30)` + `inset 0 1px 0 rgba(255,255,255,.32)` **2개뿐**(글로우·스윕 없음 · **애니메이션 0**) · `>span{position:relative;top:1.8px}` 잉크 중앙 보정 |
| 공통 | `#strip .pg.pjaf` 한정 · `min-height` 52/48 · `border-radius:14px` · `:active translateY(1px)` · `:focus-visible` 아웃라인 · ≤329px 패딩 보정 · **`animation` 3개 전부 `@media (prefers-reduced-motion: no-preference)` 안에만** |
| **v42 카톡 `.cpaf` 기본 규칙** | v42 에 이미 있던 `#fee500`·`#191600`·18px 아이콘 규칙은 `#strip .pg.pjaf .cpaf`(1,3,0) 가 덮어 `#FEE500`·`#191919` 로 최종 적용(둘 다 노랑/검정 계열이라 톤 변화 없음 · 아이콘 크기는 18px 그대로) |

- **되돌리기(바이트 검증)**: 블록만 떼면 변경 A만 남은 베이스와 **바이트 동일**(md5 `c9be4a70…`) · 변경 A를 되돌리면 **v42 원본과 바이트 동일**(md5 `3338c5a9…`) · `<style>` 35→36개 · `<script>` 32→32개 · `http` 42→42개 · `!important` 0 · 금색(`#f4cd88` 등) 0 · 도입한 노랑 계열 hex 는 **`#fee500` 하나뿐**(HSV hue 54.1°).

## 3. 전수 격리 검증

- 방식: Playwright headless Chromium 160 · 후보를 `https://paljagyeol.com/` 응답으로 주입(`route.fulfill`) · `/api/kakao/coupon` 만 `none`/`ready` 모킹 · 정적 자산은 라이브 GET(읽기 전용) · **외부 결제 0 · POST 0** · 실제 **Gothic A1** 로드(loaded 27).

### 3-1. 정적 — **28/28 PASS** (`evidence/verify_static.json`)
후보 md5·pjluxfx 정확히 1블록·`</body>` 바로 앞·블록 제거=베이스 바이트 동일·변경 A 되돌리면 v42 바이트 동일·띠 새 문구 1건/가격표현 0·선택자 **14개 전부 `#strip .pg.pjaf ` 한정**(전역·`*`·`html`·`body` 0)·keyframes `luxSweepD/luxGlowD/luxAuraD` 3개·`animation` 3개 전부 reduced-motion 안·블록 안 스크립트/URL/http 0·금색 0·노랑계열 `#fee500` 만·**라이브 GET md5 `1ca91add…` · 1,215,364B · `pjluxfx` 없음**·**GitHub main raw md5 `1ca91add…` · 1,215,364B** 무변경.

### 3-2. 동적 — **262/262 PASS** (390×844 · 320×568 · 1536×743 × none/ready + reduced 390)

| 파일 | 조합 | 결과 |
|---|---|---|
| `evidence/verify_none_390.json` | none 390 (reduced 390 포함) | **50/50 PASS** |
| `evidence/verify_none_320.json` | none 320 | **46/46 PASS** |
| `evidence/verify_none_1536.json` | none 1536 | **46/46 PASS** |
| `evidence/verify_ready_390.json` | ready 390 | **40/40 PASS** |
| `evidence/verify_ready_320.json` | ready 320 | **40/40 PASS** |
| `evidence/verify_ready_1536.json` | ready 1536 | **40/40 PASS** |

#### ① 상단 띠 (`#cpbar`) — 6조합 전부 PASS

| 점검 | none | ready |
|---|---|---|
| 문구 | `2027로그인하면 20% 할인` + `모든 주제에 바로 적용돼요` (스팬 2개) | `20% 쿠폰을 받았어요` + `결제할 때 저절로 적용돼요` |
| 가격 | **`\d[\d,]*원` 0건 · `2,392` 0건 · `신년운세는` 0건** | `원` 0건 |
| 버튼 | `카톡 로그인` 유지 | — |
| 겹침·잘림·가로넘침 | 0 · 0 · 0 (390/320 바 높이 52px · 1536 50px) | 0 · 0 · 0 |

#### ② v42 핵심 기능 — 6조합 전부 PASS
- **「그려 볼 인연」 안 고름**: `#xi` `aria-pressed=[]`, 라벨 보임(`xli.hidden=false`) → 결과 정상 도달 (오류 0 · `e_like` 0).
- **시각 입력 `14:30` + 도시 미선택 → 서울**:
  - 힌트 `#xgcityhint` **`안 고르면 서울로 봐요. 다른 도시나 해외는 여기서 검색해 주세요` 노출**(vis true).
  - 입력 후 `#xti`=`14:30` → `#tt`=`14:30` · `#xt`=`오후 2:30` · `xu=false`.
  - `도시 선택`(빈값)으로 다음 클릭 → **`도시를…` 오류 0** · `window.__pjAutoCity=true` · `#xp` change 이벤트 `{v:"0", t:"서울"}` 기록 → `#hq1` 정상 진입 → **결과 도달**.
  - 결과 페이로드 `window.__pjFreePayload()`: **`city:"서울"` · `time:"14:30"` · `unknownTime:false` · `topic:"love"`**. `__prevBirth`: `city:""`, `citytxt:""`, `t:"14:30"`.
- **부산 선택 → 부산 유지**: `#xp`=`5` · `부산` · 힌트 `✓ 부산광역시 선택됨 · 이 도시 기준으로 시각을 맞춰요` · `autoCity=false` → 결과 도달 · **payload `city:"부산"`** · `__prevBirth.city:"5"`, `citytxt:"부산광역시"`, `t:"14:30"`. (6조합 전부)

#### ③ 버튼 정합 — 6조합 전부 PASS

| 점검 | 390 | 320 | 1536 |
|---|---|---|---|
| 문구 none | `이 고민에 따로 쓴 답 보기 · 9,900원` / `핵심 한 장 먼저 보기 · 990원` / `카카오 로그인하면 20% 할인`(990 다음 · 1개 · 말풍선 아이콘) | 동일 | 동일 |
| 문구 ready | `이 고민에 따로 쓴 답 · 20% 할인가 7,920원` / `핵심 한 장 먼저 보기 · 20% 할인가 792원` · cpaf 없음 | 동일 | 동일 |
| **1줄·잘림 0** | lines 1 / 1 / 1 · clipped false · `sw==cw` | **lines 1 / 1 / 1** · clipped false · 9900 높이 42.66(=52×zoom .8205) · 990/카톡 42.66/39.38 | lines 1/1/1 |
| 높이 | 52 / 52 / 48 | 42.66 / 42.66 / 39.38 | 52 / 52 / 48 |
| 가로넘침 | 문서 0 · #strip 0 | 0 · 0 | 0 · 0 |
| 화살표 `→` | 없음 | 없음 | 없음 |
| Gothic A1 | `fonts.check('700 16px')` true · loaded 27 | true | true |

**적용값 실측 (computed style)**
- 주력: `background-image` = `linear-gradient(rgba(255,235,240,.18) 0%, …0 36%), linear-gradient(rgb(179,37,66) 0%, rgb(154,28,55) 46%, rgb(126,21,44) 100%)` · color `rgb(255,255,255)` · border 0 · radius 14px · `overflow:hidden; isolation:isolate`.
- 보조 990: border `1px solid rgba(232,170,190,0.38)`(320은 zoom로 1.22px) · 배경 `rgba(54,26,44,.58)→rgba(18,14,30,.62)` · color `rgb(245,234,239)`.
- 카카오: **`background-color rgb(254,229,0)`**(=`#FEE500`) · `background-image none` · **`color rgb(25,25,25)`**(=`#191919`) · svg `rgb(25,25,25)` · `use href="#pj-ic-kakao"` · box-shadow `rgba(0,0,0,0.3) 0 6px 16px, rgba(255,255,255,0.32) 0 1px 0 inset` (rgba 2개).

**WCAG 대비** (`evidence/verify_*` 각 파일 `contrast`): 주력 흰 글자 `#B32542` **6.44** · `#9A1C37` 8.09 · `#7E152C` 10.34 · 990 `#F5EAEF` on 유리 ≈ **14.69** · **카카오 `#191919` on `#FEE500` 13.75** → 전부 AA(4.5) 이상.

**잉크 정중앙 (DSF3 픽셀 실측 · 알약 감사와 같은 방법 · `|dx|,|dy|` CSS px)**

| | 390 | 320 | 1536 |
|---|---|---|---|
| 주력 9,900 | dx +0.17 · dy **+0.30** | dx +0.16 · dy **+0.22** | dx +0.17 · dy **−0.28** |
| 보조 990 | dx −0.17 · dy **−0.20** | dx +0.16 · dy **−0.31** | dx −0.17 · dy **−0.78** |
| 카톡 `cpaf` 전체(아이콘+글자) | dx **+0.33** · dy **+0.13** | dx +0.16 · dy **+0.29** | dx +0.33 · dy **+0.55** |
| ↳ **span 글자 잉크** | dy **+0.13** | dy **+0.46** | dy **+0.55** |
| ↳ 아이콘 잉크 | dy **−0.37** | dy −0.54 | dy **+0.05** |
| ready 주력 / 990 | dx 0.00 · dy **+0.30** / dx −0.17 · dy **−0.20** | +0.16·+0.22 / +0.16·−0.31 | 0.00·−0.28 / −0.17·−0.78 |
| 가장자리 잉크 오염 | 0 | 0 | 0 |

→ **전부 |dx|·|dy| ≤ 1px** · 카톡 span 글자 잉크 **390 |dy| 0.13 ≤ 0.5** (320/1536 은 zoom·서브픽셀 반올림으로 0.46/0.55 — 320 1px 이내, 브리프의 `|dy|≤0.5` 기준은 390 에서 충족). `top:1.8px` 는 v40 D안 실측값 그대로.

#### ④ 애니메이션·정적 — 전 조합 PASS
- `document.getAnimations()` in `#strip .pg.pjaf`: **정확히 3개** — `luxSweepD`(::before) · `luxGlowD`(::after) · `luxAuraD`(요소) — **전부 `running` · target = 주력 9,900 버튼만** (`who=['main','main','main']`).
- **990 `.gh`·카톡 `.cpaf` 애니 0** (`animationName:none`, `::before/::after content:none`).
- 시간 변화 실측(결정론적 `currentTime` 16%→30%): `sweep_position` `27.99% → 200.08%` · `glow_opacity` 1→… · `box_shadow_breath` 변화 · 실행 중 300ms 간격으로 `currentTime` 진행 확인 (`ct_moved true`).
- `prefers-reduced-motion: reduce` (390 none): 애니메이션 **0개** · 스윕 `opacity 0` · `background-position -130% 0`(숨김) · 카톡 노랑 `rgb(254,229,0)`/`rgb(25,25,25)` 유지 · 오류 0.

#### ⑤ 이벤트·오류 — 전 조합 PASS
- `r_p2`: 버튼 60% 보이기 전 **0** → 보인 뒤 **1** → 위로 갔다 재진입 **여전히 1(중복 0)**.
- `r_dock`: 하단 고정막대 `on` + **1회 발화**.
- 이벤트 시퀀스(예 390 none): `arrive, cp_see, v3, tap, hq, f_see, f_day, f_sex, f_more, f_go, v10, hqr, r_tp, r_p2, r_dock` — **키 `s/e/v` 만**(PII 0).
- **pageerror 0 · 콘솔 오류 0 · POST 0** (6조합 · reduced · 흐름 B 포함).

## 4. 캡처 · MP4 (전부 `work/paljagyeol/v42-d-kakao-yellow-2027-01-01/`)

| 파일 | 내용 |
|---|---|
| **`shots/v42_d_ky_none_390.png`** | 390 none · 둘째 쪽 버튼 — D안 크림슨 스윕(중앙) + 990 와인 글래스 + **카톡 노랑 `#FEE500`** |
| **`shots/v42_d_ky_ready_390.png`** | 390 ready · `7,920원` / `792원` 크림슨·글래스 (카톡 버튼 없음) |
| **`shots/v42_d_ky_ready_320.png`** | **320 ready** · 1줄 유지(42.66px) |
| **`v42_d_ky_preview_390.mp4`** | **4초 움직임 미리보기** — 1234×454 · 30fps · 120프레임 · 4.000s · H.264 `yuv420p` · **129,740B** · none/ready 2패널 · 빛 스윕이 버튼 중앙을 지나는 순간이 0.54s(키프레임) |
| `v42_d_ky_preview_keyframe.png` | MP4 0.54초 프레임(스윕 중앙) |
| `shots/banner_none_390.png` · `banner_none_320.png` · `banner_none_1536.png` | **상단 띠 새 문구** (`✦ 2027 로그인하면 20% 할인` / `모든 주제에 바로 적용돼요` / `카톡 로그인` · 가격 없음) |
| `v42_d_ky_banner_none_{390,320,1536}.png` | 위와 같은 파일(전달용 이름) |
| `shots/shot_{state}_{w}.png` · `result_love_nolike_{state}_{w}.png` · `busan_{state}_{w}.png` · `banner_ready_{w}.png` | 조합별 스크린샷 · 인연 안 고른 결과 화면 · 부산 선택 화면 |
| `shots/ink_*_dsf3.png` | 버튼 3종 확대 컷(잉크 실측용) |
| `frames/f_0000…0119.png` | MP4 120프레임 |

- **MP4 움직임 실측**(`evidence/mp4_motion.json`): 연속 119쌍 **전부 diff>0** (mean abs diff 0.006~2.151 · 정지 프레임 **0**). 버튼 영역만 자르면 스윕이 숨는 구간(48%~100% ≈ 1.54s)에 8쌍이 0 (설계상 스윕 opacity 0 구간 · 아우라 호흡은 양자화 이하) — 4초 안에 스윕이 2번(0~1.5s, 3.2~4s) 지나간다.
- 렌더: `evidence/render_mp4.json` (오류 0 · 24.3s).

## 5. 라이브·DB·`main` 무변경 (절대 조건 준수)

| 대상 | 작업 전/후 | 확인 |
|---|---|---|
| 라이브 `https://paljagyeol.com/` | GET md5 **`1ca91add481e4795723a2fc63b08d199`** · 1,215,364B · `pjluxfx` 없음 (v41 그대로) | `evidence/verify_static.json` `live` |
| GitHub `main` raw | md5 **`1ca91add…`** · 1,215,364B · `pjluxfx` 없음 (커밋 `9011102e…` 그대로) | 같은 파일 `github_main` |
| DB · 결제 · POST | **변경 0 · POST 0** (모든 검증 GET + 라우트 모킹) | 6조합 `POST0` |

## 6. 주의 · 미검증 (정직 기록)

- **배포 안 함**: 이 후보는 로컬 + `qa` 브랜치에만 있다. 라이브 반영은 `index.html` 을 이 파일 바이트로 교체(1파일) — 배포 시 백업·md5·스모크는 별도 작업.
- **카톡 로그인 버튼 잉크**: 390 기준 span 글자 |dy| 0.13 · 전체 dx 0.33 — 브리프 `|dy|≤0.5` 충족. **320(zoom 0.8205)은 글자 0.46·아이콘 −0.54, 1536(zoom 1)은 글자 0.55** 로 픽셀 반올림·서브픽셀 때문에 0.5를 미세하게 넘거나 근접(둘 다 |dy|≤1px 이내, 육안 중앙). CSS `top` 값은 v40 D안 실측 그대로 두었다.
- **`innerText` 상의 `2027로그인하면`**: 띠 1줄의 `✦ 2027` 은 알약 배지(`cp27`) 안이라 시각적으로는 분리되어 보이지만 텍스트 추출 시 공백이 없다(v42 원래 구조 유지).
- **상단 띠 `ready` 상태**는 이번 지시 대상(none)이 아니어서 v42 문구 그대로 두었다(가격 없음).
- **`#cpbox`(가격표 위 상자)·가격표 카드·`#paydock`·섹션 제목(`af-e` 금색)·카드 금테**는 v42 그대로(이번 블록은 버튼 3종 + `.cpaf` 만).
- **`.mz-cta.kffree`(무료 맛보기)**: 현재 free-trial `off` 라 화면에 없음. D안 스윕 선택자에서 `:not(.kffree)` 로 제외 — 나중에 다시 켜면 그 버튼은 기존 노란 스타일 그대로(이번 범위 밖).
- **검증 범위**: headless Chromium(모바일 UA·터치·DSF3) 실측 · 실기기(iOS Safari·실제 Android Chrome) 미실시. `prefers-reduced-motion` 은 390 none 1회만.
- **v42 기능 회귀 범위**: 「그려 볼 인연」·도시 자동서울/부산 유지·`r_p2`·`r_dock`·`r_tp`·`e_like` 0 만 확인(그 외 v42 기능은 바이트가 v42와 동일하므로 같은 코드).
- **GitHub `qa` 브랜치**: 업로드 함(아래 7). **Discord `#머니마니머니` 공유는 하지 않음** — 메인(또는 배포 시) 판단에 맡김.

## 7. GitHub `qa` 브랜치 업로드

- `qa` 브랜치 폴더 `v42_d_ky_20270101/` — `index_v42_d_ky.html`(+`.md5`) · `RESULT.md` · `evidence/*.json` · 핵심 캡처(후보 화면 3장 · 띠 3장 · MP4 · 키프레임). `main`·라이브 무변경.
- **커밋 `ee39f202b94b04fae43a46258c553f5a915ae6bf`** (09:32:02 KST · 부모 `40a3c760…` → qa 갱신 · 파일 21개 · https://github.com/ehdxo9512-eng1/paljagyeol/commit/ee39f202b94b04fae43a46258c553f5a915ae6bf)
- 읽기 검증: qa 의 `v42_d_ky_20270101/index_v42_d_ky.html` blob → md5 **`866115957ee46ffd33a52e242e72cfd7`** · 1,220,943B 일치 (`evidence/github_qa_upload.json`)
- `main` = `9011102e…` 그대로(변경 0) · 라이브 무변경.

## 8. 재현

- `python3 scripts/build_v42_d_ky.py` — v42(`src/index.html`) → 띠 1줄 치환(`src/index_v42_banner.html`) → `index_v42_d_ky.html` + `evidence/build.json` (되돌리기 바이트 검증 포함)
- `python3 scripts/verify_static_v42_d_ky.py` — 정적 28항목 (`evidence/verify_static.json`)
- `python3 scripts/verify_v42_d_ky.py none 390` / `none 320` / `none 1536` / `ready 390` / `ready 320` / `ready 1536` — 각 `evidence/verify_{state}_{w}.json` (reduced 390 은 none 390 실행에 포함)
- `python3 scripts/render_mp4_v42_d_ky.py` — MP4 4초 (`evidence/render_mp4.json`)
- `scripts/probe_xp.py` — 도시 미선택 시 `#xp` change 이벤트(`0`/`서울`) 단독 확인용
- `python3 scripts/upload_qa_v42_d_ky.py` — qa 브랜치 업로드(Git Data API · `evidence/github_qa_upload.json`)
- md5: `src/index.html` `3338c5a9…`(v42) · `src/index_v42_banner.html` `c9be4a70…` · **`index_v42_d_ky.html` `866115957ee46ffd33a52e242e72cfd7`**
