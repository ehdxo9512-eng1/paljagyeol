# 번들 v3 `?draft=` · 5월 12일 기준 · 해외 v3 도시 검증 — REPORT

> 2026-12-27 12:06~12:40 KST · 피클 · **라이브 무변경(사본·읽기 전용)**
> 작업 폴더 `work/paljagyeol/bundle-v3-check-2026-12-27/` · qa 브랜치 `qa/bundle_v3_check/`
> 입력: 클로드 `1586577345240764447`(11:51) `index_bundle_v3.html` · `1586580379622580265`(12:03) `newyear_lang_v3.zip` · 추가 `1586581211541930036`(12:07) `newyear_lang_v3_1.zip`

## 한눈에

| # | 항목 | 결과 |
|---|---|---|
| 1 | `index_bundle_v3.html` md5 `697f7486…` | ✅ 일치(1,097,347B) · v2(`090f6f54`) 대비 **1줄만** 다름(L3406 `pc990List` 기혼 분기) |
| 1-a | 첫 화면 상단 `<style>`/CSS 원문 | ✅ **0건** (viewport 844px 안 CSS 패턴 0 · `<style>` 여닫 18/18 · body 전체 CSS 원문 줄 0 · `qa/captures/t1_top_390.png`) |
| 1-b | `/api/drafts` 가짜 응답 `{"code":"ABCD2345"}` → 결제 URL `?draft=ABCD2345` | ✅ **4/4 PASS** — 990 `nmmWR` · 9,900 `gm68X` · 19,800 `3yJN5` · 2,990 `edFxr` 모두 `?draft=ABCD2345` · pageerror 0 · 실제 latpeed 요청 0 |
| 1-c | 기혼 카드 첫 줄 「내 부부 사주 한 판」 + 솔로 카드 캡처 | ✅ 기혼 `내 부부 사주 한 판` / 솔로 `내 연애 사주 한 판` · 캡처 `t3_solo_990card_390.png`(솔로 신규) · `t3_married_990card_390.png` |
| 1-d | 990원 8쪽(하람) 약속 날이 5월 12일부터인 기준 | ✅ **맞다 — 앞으로 12개월 중 인연 점수(`raw`) 1위 달(2027-05-06~06-05 乙巳, 4.5)이 Bm → 그 창에서 날 점수 상위 5일** → 5/12·5/15·5/21·5/26·5/28(피할 날 5/11·5/23·6/4) 까지 코드·실측 재현 · 클로드 문장 「앞으로 열두 달 가운데 인연 쪽 힘이 가장 좋은 달이라 5월을 골랐어요」 **사실과 일치** |
| 2 | JA/EN v3(`b2d1c544…`✓) / **v3.1**(`ce8d81bb…`✓) 빌드 | ✅ 4개(v3·v3.1 × ja·en) 오류 0 · 390×844 넘침 0 · 깨진 이미지 0 · EN 표지 `lantern_end.jpg` 810×1440 · `#nyC` 112옵션(111곳: 0~41+73~141) |
| 2-b | 도시별 경계 | ✅ 1990-06-15 23:30 서울(≠) 도쿄·오사카 / 1990-02-04 00:30 서울(≠) 뉴욕·LA — 도시가 계산에 들어감. 단 그 샘플에선 도쿄=오사카, 뉴욕=LA 글자 동일 |
| 2-c | **서버 도시 호환** | ❌ **서버는 도시 번호(73..141)를 아예 안 받는다 — 이름만, 73곳 표(0..72)** · v3.1 새 도시 69개 이름 중 **68개 `서울` fallback**, **`Osaka`는 별칭으로 `도쿄` 오매칭** · `lang` 버림 · 게다가 서버 `NEWYEAR_EXTRACT_JS`가 `#nyC`를 안 골라 v3 기준 index가 라이브에 올라가면 신년 화면 생성 실패 |

---

## 1. 묶음 v3 (`index_bundle_v3.html` `697f748651d82f5e81fd44026f973b67`)

- 다운로드: `inputs/index_bundle_v3.html` 1,097,347B · md5 `697f748651d82f5e81fd44026f973b67` ✓ · sha256 `170aa84e…5363` · 메시지 `1586577345240764447`(11:51:56, 클로드)
- v2→v3: 8,098줄 중 **L3406 한 줄만** — `pc990List()` love 첫 줄이 `N.t[0].indexOf("부부")>0 ? "내 부부 사주 한 판" : "내 연애 사주 한 판"`.
- 재현: `scripts/qa_bundle_v3.py` (로컬 정적 서버 sim/web · 외부요청 전부 차단 · `/api/drafts`만 가로챔) → `qa/qa_bundle_v3.json`

### T1 첫 화면 상단
- 390×844, scrollY 0, viewport 안 텍스트 노드 29개(CSS 패턴 정규식 `[{}]|color-scheme|--e\d|@media|font-family|z-index|:root|!important` → **0건**), `<style>` 18 / `</style>` 18, body innerText 전체에서 CSS 원문 줄 **0**, `documentElement.scrollWidth 390 = innerWidth 390`, pageerror 0.
- 캡처 `qa/captures/t1_top_390.png` — 「팔자결 / 무료로 보기 / 그대가 태어난 날의 여덟 글자…」 정상 렌더(배경 rgb(5,7,15)).

### T2 `?draft=` 부착 (가짜 응답 본문 정확히 `{"code":"ABCD2345"}`)
| 상품 | 결제 버튼 경로 | 이동 URL(window.open 실측) | 결과 |
|---|---|---|---|
| 990원 | 연애 → `#prcards .pc[data-i=0]` → `#buy` → 시트(즉시 요청) → `#pjdGo` | `https://www.latpeed.com/products/nmmWR?draft=ABCD2345` | PASS |
| 9,900원 | `data-i=1` → `#buy` → 고민 1개 입력 → `#pjaGo` → `#pjdGo` | `https://www.latpeed.com/products/gm68X?draft=ABCD2345` | PASS |
| 19,800원 | `data-i=2` → `#buy` → 고민 3개 입력 → `#pjaGo` → `#pjdGo` | `https://www.latpeed.com/products/3yJN5?draft=ABCD2345` | PASS |
| 2,990원 신년 | `.gqnew` → 1995-03-14 오후 2:30 → `#nyGo` → `#nyBuy` → `#pjdGo` | `https://www.latpeed.com/products/edFxr?draft=ABCD2345` | PASS |

- 시트 상태: 네 번 모두 `pjdOk` 노출·`pjdCode=ABCD2345`·`window.__pjDraftCode=ABCD2345`·`pjdBad/pjdLoad` 숨김. (시트의 `#pjdErr`는 숨겨진 자리라 이전 문구가 남아 있음 — 표시 안 됨)
- POST `/api/drafts` 본문 4건 캡처(`qa_bundle_v3.json → t2_draft.requests`): productId `topic_990`/`topic_9900`/`topic_19800`/`newyear_990`, city `서울`, 신년은 `time "14:30"`.
- 실제 latpeed 요청 0건(모두 차단) · pageerror 0 (콘솔 오류는 외부 폰트 CDN 차단 8건뿐).

### T3 카드 첫 줄 (연애 4상태)
| 상태 | 990 카드 제목(b) | 990 리스트 첫 줄 |
|---|---|---|
| 솔로 | 내 연애 사주 핵심 한 장 | **내 연애 사주 한 판** |
| 연애 중 | 내 연애 사주 핵심 한 장 | 내 연애 사주 한 판 |
| 이별 | 내 연애 사주 핵심 한 장 | 내 연애 사주 한 판 |
| 기혼 | 내 부부 사주 핵심 한 장 | **내 부부 사주 한 판** |

- 솔로 카드 캡처: `qa/captures/t3_solo_990card_390.png` (요소 단독) · `t3_solo_card_390.png`(#prcards) · `t3_solo_result_390.png`
- 기혼: `t3_married_990card_390.png` · `t3_married_card_390.png`

### T4 990원 8쪽 「이날 약속 잡아요」 2027년 5월 12일 기준 검증

재현: 라이브 `pdfgen.py 9b2fa001`의 `build_screen_data(topic_990)` + 라이브 `topic_maker_v2.html 2d7b0c1e` + `screen.html 54c794dd`로 하람(1994-07-21 09:10 서울·여 · 「지금은 혼자예요」) 화면 재생성 → `qa/order17_sim/` (8쪽, `sim_meta.json` — 12:21 KST 실행, 오늘=2026-12-27). 6쪽 텍스트 = 2027년 5월 · 5/12(수)·5/15(토)·5/21(금)·5/26(수)·5/28(금) · 피할 날 5/11·5/23·6/4 (직전 11:20본과 동일).

**코드 경로 (라이브 `topic_maker_v2.html`, 19,716줄)**
| 줄 | 코드 | 의미 |
|---|---|---|
| L2429 | `const NOW=new Date(),T0=Date.UTC(NOW.getFullYear(),NOW.getMonth(),NOW.getDate())` | 오늘(브라우저 KST → 2026-12-27 UTC 자정) |
| L2438 | `function score(x,s,b,t)` | 달/날 점수. `t='love'` → 별 `x.spouse`(인연의 별), 자리 `x.c.DB`(배우자 자리). 기본 2 + 인연의 별 겉/속(+1/+2, 둘 다 +2) + 육합 +1.5 · 삼합 +1 · 충 −1 · 형 −0.5 · 도화 +1 → `[v(1~5), 이유, raw, 관계]` |
| L2452 | `function months(x,t)` | 오늘 든 사주 달부터 **12개월** 슬라이스, `from=max(T0, 달시작+9h)`, `to=다음달 시작+9h−1d` |
| **L6370-6371** | `M=months(x,t); ord=[...M].sort((a,b)=>b.raw-a.raw||a.from-b.from), best=ord.slice(0,3), Bm=ord[0], low=…` | **Bm = 앞으로 12개월 중 raw 최고 달** |
| L6394 | `H+=… +v2cal(c,x,t,Bm)+ …` | 달력 쪽은 Bm으로 그린다 |
| L3569 | `function v2cal(c,x,t,Bm){ const D=days(x,t,Bm.from,Bm.to,5); … span(Bm) … }` | 19,800원 책의 원래 달력 쪽 글 = 「**2027년 5월 6일~6월 5일**에서 고른 좋은 날 5일…」 |
| L19349 | `d25range(txt)` | 그 글에서 범위를 읽어 `{from:'2027-05-06', to:'2027-06-05'}` |
| L19421 | `opt={from:rng.from,to:rng.to,today:d25today(),st}` | 990 화면이 이 쪽을 DAYS로 다시 그린다 |
| L18151 | `var DAYS=(function(){ … make(topic,q,o) … })` | 창 안 날마다 점수 v → 충(배우자 자리) 날은 피할 날, 상위 5일(같은 십성 −50·같은 지지 −3·2일 내 −4) → 날짜순 |

**실측 값 (하람, 2026-12-27 KST · `qa/probe_990_may.json`)**
- 사주: `甲戌 辛未 戊申 丙辰` (D=戊, DB=申), 인연의 별=나무(관성), 배우자 자리=申, 도화=酉.
- 12개월 raw (내림차순 아님, 시간순):

| 창 | 간지 | raw | v | 이유 |
|---|---|---|---|---|
| 2026-12-27~2027-01-05 | 庚子 | 3.0 | 3 | 배우자 자리와 삼합 |
| 2027-01-06~02-03 | 辛丑 | 2.0 | 2 | 잔잔 |
| 2027-02-04~03-05 | 壬寅 | 2.0 | 2 | 인연의 별 속으로 + 충 |
| 2027-03-06~04-04 | 癸卯 | 3.0 | 3 | 인연의 별 속으로 |
| 2027-04-05~05-05 | 甲辰 | 4.0 | 4 | 인연의 별 겉으로 + 삼합 |
| **2027-05-06~06-05** | **乙巳** | **4.5** | **5** | **인연의 별(나무) 겉으로 + 배우자 자리(申)와 육합** |
| 2027-06-06~07-07 | 丙午 | 2.0 | 2 | 잔잔 |
| 2027-07-08~08-07 | 丁未 | 2.0 | 2 | 잔잔 |
| 2027-08-08~09-07 | 戊申 | 2.0 | 2 | 잔잔 |
| 2027-09-08~10-08 | 己酉 | 3.0 | 3 | 도화 |
| 2027-10-09~11-07 | 庚戌 | 2.0 | 2 | 잔잔 |
| 2027-11-08~12-07 | 辛亥 | 2.0 | 2 | 잔잔 |

- `ord` 상위: **5/6(4.5) → 4/5(4.0) → 2026-12-27(3.0) → 3/6(3.0) → 9/8(3.0)** → **Bm = 2027-05-06~06-05 (乙巳)**.
- `DAYS.make('love', {p: pillars, sex:'f'}, {from:'2027-05-06', to:'2027-06-05', today:'2026-12-27', st:''})` 재현 결과 = **5/12 (2.96, 상관) · 5/15 (4.58, 편관) · 5/21 (4.96, 식신) · 5/26 (6.18, 정관) · 5/28 (3.08, 정인)**, 피할 날 **5/11 · 5/23 · 6/4** — 8쪽 6면 문구와 글자까지 일치.
- 달력 제목이 「2027년 5월」인 이유: 날/피할 날 표시가 5월 7개 · 6월 1개 → 표시 많은 달(5월)을 달력으로. (5/6~5/11은 상위 5일에서 밀려 첫 좋은 날이 5/12)
- 5쪽 「2027년 1월 · 잠시 지키는 달」은 `pick990`의 `m:1` 자리 — `monthLeft(=4)<15`라 달 쪽 두 번째(2027년 1월)가 뽑힌 것(Bm과 무관). `pdfgen._screen_month_left` L1369.
- **결론**: 약속 날은 "앞으로 12개월 중 인연 점수 1위인 달(5/6~6/5 乙巳)의 창에서 날 점수 상위 5일". 클로드가 넣으려는 한 줄 「앞으로 열두 달 가운데 인연 쪽 힘이 가장 좋은 달이라 5월을 골랐어요」는 **사실과 맞음** (더 정확히는 그 달이 5월 6일~6월 5일이라 표현을 원하면 "5월(5/6~6/5)"). 기준을 바꿔야 할 이유 없음.

---

## 2. JA/EN 신년 v3 · v3.1 빌드 검증

- `inputs/newyear_lang_v3.zip` md5 **`b2d1c544245a1bd3b32c0355c32d89de`** ✓(107,401B, 메시지 `1586580379622580265`)
- 추가: `inputs/newyear_lang_v3_1.zip` md5 **`ce8d81bbb78664102b2696ba91a8cd7a`** ✓(108,049B, 메시지 `1586581211541930036` 12:07) — v3와 다른 파일은 `ny/ny_v3.py` 1개(14,224→15,352B). v3.1 변경: ① 도시 선택 시 `data-c`(기존 42곳=한국어 이름 / 새 69곳=영어 이름) ② 결제 본문 `city`=고른 도시(안 고르면 ja 도쿄/en 뉴욕)·`lang` ③ 1~12시 가드 제거(02:30 허용).
- 빌드: `python3 build_ny_lang.py inputs/index_bundle_v3.html ja|en out.html` (v3 `inputs/lang_v3/ny`, v3.1 `inputs/lang_v3_1/ny`) → 둘 다 「남은 한국어 글: 62」 출력, 오류 0.

| 산출 | md5 | bytes |
|---|---|---|
| `build/v3_ja.html` | `a9588f6c392b2ede90027f937d71aea6` | 1,112,317 |
| `build/v3_en.html` | `813051489a6a043165a7ee818e6880cf` | 1,096,644 |
| `build/v31_ja.html` | `b4ef7fe4d1b6162f79fce523c0ff3971` | 1,114,535 |
| `build/v31_en.html` | `09ff44a956929a180676689b445bc682` | 1,098,862 |

재현: `scripts/qa_lang_v3.py` → `qa/qa_lang_v3.json` · 캡처 `qa/captures/ny_{v3,v31}_{ja,en}_{free,paid,cover}_390.png`

### 390×844 실측 (4개 빌드 모두)
- pageerror **0** (콘솔 오류는 외부 폰트 차단뿐) · 가로 넘침 **0**(free·paid, `docSw 390 = docCw 390`) · 깨진 이미지 **0**.
- 무료 화면 img 0. 유료(`pjNewYearUnlock()`) JA 2장: `guide_cover.jpg` 810×1440 + `lantern_end.jpg` 810×1440 · **EN 1장: `lantern_end.jpg` 810×1440** (표지·끝 모두 — `guide_cover` 0회 ✓).
- `#nyC`: 옵션 **112**(안내 1 + 도시 **111**: 값 0~41 42곳 + 73~141 69곳) · label `生まれた都市` / `City of birth`.
- 시각 입력 + 도시 미선택 → `#nyGo` 막힘: ja 「生まれた時刻を入れた方は、いちばん近い都市も選んでください。」 / en “You entered a birth time, so please choose the nearest city too.” → 결과 없음 ✓ · 시각 모름(`#nyU`)이면 도시 없이 통과 ✓.
- 무료 결과 check: `two 2 · why 0 · rows 1 · flow 2 · buyBtn 1 · lock 1` / 유료: `two 2 · why 6 · steps 0 · rows 12 · flow 24` · `#nyRes` 가시 한국어 **0**.

### 도시 경계 (무료 `#nyRes` innerText md5[:10], ja/en 동일 패턴)
| 생일·시각 | 서울(0) | 도쿄(8) | 오사카(86) | 뉴욕(32) | LA(37) |
|---|---|---|---|---|---|
| 1990-06-15 23:30 (ja) | `3ffd36958b` | `0a83a5e820` | `0a83a5e820` | — | — |
| 1990-06-15 23:30 (en) | `e4235309fe` | `cf91c210cd` | `cf91c210cd` | — | — |
| 1990-02-04 00:30 (ja) | `3646e52ca0` | — | — | `7228b16f27` | `7228b16f27` |
| 1990-02-04 00:30 (en) | `1fe05281a7` | — | — | `1949b94b94` | `1949b94b94` |

→ **서울 ≠ 도쿄/오사카**, **서울 ≠ 뉴욕/LA** (도시가 계산에 들어감 ✓). 다만 이 샘플에선 도쿄=오사카, 뉴욕=LA 글자가 같음(23:15 도쿄=오사카도 같음). 클로드 문장을 "서울과 도쿄·오사카가 다르다 / 서울과 뉴욕·LA가 다르다"로 읽으면 그대로 맞음.

### 결제 본문(`/api/drafts` 가로챈 실측, `qa_lang_v3.json → langs.*.payload`)
| 빌드 | 입력 | 결과 |
|---|---|---|
| v3 (ja/en) | 02:30 · 大阪(86) · `#nyBuy` | ❌ 시트 BAD 「입력한 정보를 찾지 못했어요…」, 요청 없음 (1~12시 가드) |
| v3 (ja/en) | 시각 모름 · 도시 없음 | 요청 `city:"서울"` (고정) |
| **v3.1** (ja/en) | 02:30 · 大阪(86) | ✅ 요청 `time:"02:30"`, `city:"Osaka"`, `lang:"ja"`/`"en"` (시트 code ABCD2345) |
| **v3.1** (ja/en) | 시각 모름 · 도시 없음 | 요청 `city:"도쿄"`(ja) / `"뉴욕"`(en), `lang` 포함 |

### 서버 신년 화면 추출 시뮬레이션 (라이브 `pdfgen.NEWYEAR_EXTRACT_JS` 그대로)
- 4개 빌드 모두, 서버가 지금처럼 도시를 안 넘기면(`_newyear_birth_arg`는 `{y,m,d,time,unknownTime,lunar,leap}`만) → `#nyErr` 도시 안내가 뜨고 `#nyRes` 없음 → 추출 예외 **「신년 결과를 만들지 못했어요」**.
- `#nyC`를 8(도쿄)로 골라 주면: check `{two:2, why:6, steps:0, rows:12, flow:24, bad:false}` **PASS** · html 30,354자(ja)/40,857자(en) · 한국어 0자 (city 8 vs 86은 그 샘플에서 같은 html).
- ⚠️ 지금 라이브 `/var/www/paljagyeol/index.html`는 `a03f802e`(도시 칸 없음)라 현재 `newyear_990` 발송은 정상. **v3/v3.1 기준 index를 라이브에 올리는 순간, 서버 `NEWYEAR_EXTRACT_JS`가 `#nyC`를 안 골라 시각 입력 손님 전원이 화면 생성 실패**하게 됨(서버 수정 없이 올리면 안 됨).

---

## 3. 서버 도시 번호(`73..141`) 허용 여부 — iwinv 읽기 전용 실측 (12:13:58 KST)

`base/live_now/`(app·latpeed·pdfgen·config·delivery·worker·db md5 = 10:55 스냅샷과 동일) · `topic_maker_v2.html` 2d7b0c1e · `/var/www/paljagyeol/index.html` a03f802e · `scripts/check_server_live.py` · `scripts/server_city_check.py` → `qa/server_city_check.json`

| 파일 | md5 |
|---|---|
| `checkout/latpeed.py` | `35052c46856c29449c52eac636a6ac49` (12-27 07:33) |
| `checkout/pdfgen.py` | `9b2fa0016e15a0e696c9cd501d424cf9` (12-27 07:33) |
| `checkout/app.py` | `39418ff98272871d1be7f9305e7d488a` (12-26 20:21) |
| `checkout/config.py` | `3aa16be5f5572fe116b4fea742b31550` |

- **서버는 도시 "번호"를 받지 않는다.** `POST /api/drafts` → `app.py` L517·L540 → `latpeed.parse_draft_input` L909~912: `city_raw=body["city"]`(문자열 ≤30자) → `parse_city_text` L695~717 → **`CITY_NAMES` 73곳(0~72) L53~62** + `CITY_ALIASES` L63~ 안의 이름/별칭으로만 매칭, 실패 시 `("서울", False)`.
- 실측(`qa/server_city_check.json`):
  - 숫자 문자열 `"73"`·`"86"`·`"141"` → 모두 `("서울", False)`.
  - v3.1 기존 도시 42개(한국어 이름, `data-c`) → **42/42 정상 매칭**.
  - v3.1 새 도시 69개(영어 이름) → **매칭 1 / fallback 서울 68**. 그 1개는 `Osaka` → 별칭 `"osaka":"도쿄"`(latpeed.py L102) → **`도쿄`로 잘못 저장**.
  - `parse_draft_input(city="Osaka", lang="ja")` → payload `city="도쿄"`, `lang` 키 **없음**(버려짐). `"Washington, D.C."` → `서울`.
- 신년 화면 쪽: `pdfgen._screen_newyear` L1154 → `src=config.SITE_INDEX_PATH`(L1158; config L17~18 = `/opt/paljagyeol/pages-repo/index.html`) → `_extract_newyear_full` L778 → `NEWYEAR_EXTRACT_JS` L212~234 은 `#nyC`를 건드리지 않음(`#nyC` 선택자 pdfgen 0회 — `nyC` 검색 2건은 모두 `#nyCal`) · `_newyear_birth_arg` L759~777 반환에 `city` 없음 → 주문 `birth_json.city`가 있어도 신년 화면 계산엔 전달되지 않음.
- **정리: "72까지만 받는지"가 아니라 "번호는 아예 안 받고 이름으로만 73곳(0~72)까지"**. 새 도시 73~141은 서버 어디에서도 인식되지 않는다(서울 fallback 또는 Osaka→도쿄 오매칭).

### 라이브 전에 서버에서 고칠 것 (제안)
1. `latpeed.CITY_NAMES`/별칭에 새 69곳(영어 이름 + 도시 좌표·표준시는 index `CITY` 표와 같은 값) 추가, `"osaka"` 별칭이 도쿄로 보내는 줄(L102) 수정.
2. `pdfgen._newyear_birth_arg`에 `city` 추가 + `NEWYEAR_EXTRACT_JS`가 `#nyC`를 고르게(주문 `birth_json.city` → `#nyC` option `data-c` 매칭, 없으면 중단 — 조용히 서울 금지). `lang`도 함께 넘겨 `SITE_INDEX_PATH`를 언어별로.
3. `lang` 저장(`orders`/`draft_codes` 등) 및 메일·화면 언어 분기 — 기존 `PAYPAL_AUTOMATION_CHECKLIST.md` C0~C10 항목.
4. 그 전까지 v3/v3.1 기준 index는 `SITE_INDEX_PATH`(라이브 index)에 절대 올리지 않기.

---

## 산출물
| 파일 | 내용 |
|---|---|
| `REPORT.md` | 이 문서 |
| `scripts/qa_bundle_v3.py` · `qa/qa_bundle_v3.json` | 묶음 v3 T1~T3 원본 |
| `scripts/shot_solo_cards.py` · `qa/solo_card_shot.json` | 솔로·기혼 990카드 단독 캡처 |
| `scripts/sim_order17.py` · `qa/order17_sim/` | 하람 990 8쪽 재생성(screen_json·html·sim_meta) |
| `scripts/probe_990_may.py` · `qa/probe_990_may.json` | 5월 기준 실측(12개월 raw·ord·Bm·DAYS.make) |
| `scripts/qa_lang_v3.py` · `qa/qa_lang_v3.json` | JA/EN v3·v3.1 4빌드 QA |
| `scripts/check_server_live.py` · `base/live_now/` | iwinv 읽기 전용 md5·파일 스냅샷 |
| `scripts/server_city_check.py` · `qa/server_city_check.json` | 서버 도시 표·fallback 실측 |
| `qa/captures/*.png` | t1_top_390 · t2_sheet_990 · t2_sheet_newyear2990 · t3_{solo,married}_990card_390 · t3_{solo,married}_card_390 · t3_solo_result_390 · ny_{v3,v31}_{ja,en}_{free,paid,cover}_390 |
| `discord/inputs_meta.json` · `inputs_meta_extra.json` | Discord 첨부 md5 기록 |
| `build/v3_*.html` · `build/v31_*.html` | 빌드 산출 4개 |
