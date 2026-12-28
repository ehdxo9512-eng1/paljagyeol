# ✨ 상·중·하 비주얼·톤 전수 개선 사본 v1 — 완료 보고 (2026-12-27 20:30 KST)

> **라이브 무변경** — 사본 전용(`work/paljagyeol/visual-tone-v1-2026-12-27/`). 작업 종료 시점 실측: `https://paljagyeol.com/index.html` md5 **`c3c5607f9d6560d09bbc4926cd2477b6`** (그대로) · `reviews_section.css 18f7d2b0…` · `reviews_section.js a1256d99…` · `mongsil_library.css 862265d6…` · `mongsil_library.js 0734b9f4…` (전부 그대로).

## 0. 결과 한눈에

| 항목 | 값 |
|---|---|
| 사본 `index_tone_v1.html` | **e32422b0…** · 1,108,455 B · 8,198줄 (기준 `c3c5607f` 1,100,225 B · 8,109줄) · `patch.py` 35건 치환(전부 count 검증) |
| 사본 자산 4종 | `reviews_section.css` **efe569c0…** · `reviews_section.js` **52f72ff0…** · `mongsil_library.css` **067e69ff…** · `mongsil_library.js` **11ac1495…** (라이브 원본은 각각 `18f7d2b0`/`a1256d99`/`862265d6`/`0734b9f4` 그대로) |
| diff | index **27 hunk / +136 −47줄** · reviews.css 1 hunk · reviews.js 5 hunk · mongsil.css 1 hunk · mongsil.js 2 hunk (`qa/line_diff.patch`) |
| 톤 검증 (`qa/verify_tone.json`) | **84 / 84 PASS · 0 FAIL** — 결과 5주제 16쪽씩 × 참고 0 · 12px 미만 0 · 넘침 0 · 에러 0 · 구조 단언 |
| v5 회귀 (`qa/v5_regression_after.json`) | **ALL PASS** — 상태 23/23 원탭 2단계 · 기타 5/5 멈춤 · 예시 칩 포커스 0 · 뒤로 가기 · 결과 5/5 · 데스크톱 게이트 |
| `?draft=` 회귀 (`qa/draft_regression.json`) | **PASS** — 990 → `nmmWR?draft=QATEST01` · 9,900 → `gm68X?draft=QATEST01` (POST `/api/drafts` 는 route 목 · 라이브 쓰기 0) |
| 추가 상태 5 (`qa/extra_states.json`) | baby:preg(PB2) · love:date · work:biz · wealth:asset · relation:group — 전부 16쪽 · 참고 0 · NL_H 0 · exfold open · 에러 0 |
| 후기 데이터 동일성 (`qa/reviews_same.json`) | `cards same: True` — 3건 이름·주제·별점·날짜·본문 **글자 하나까지 동일** |
| 스티어링 2건 반영 | ① 카카오 「카카오로 시작하기」 **노랑 #FEE500 그대로** · 금박 분리는 「무료로 내 사주 보기」 하나(.pj-freebtn) ② 후기는 모양만, 글·별점·날짜 데이터 무변경 |

---

## 1. 반영 내역 — 검수 리스트(상·중·하) 대응표

> 쪽 번호: 클로드·뮤즈 리스트의 "n쪽"은 카드에 찍히는 `data-n` 보다 1 큰 번호(예: 리스트 6쪽 = 카드 `5 / 16` = `p5x`). 아래는 **카드 번호 / 리스트 번호** 병기.

### 상
| # | 위치 | 반영 내용 | 근거(검증) |
|---|---|---|---|
| 1 | `5/16`(리스트 6쪽) 다섯 기운 | 원색 젤리 막대 제거 → **오행 리디자인 시안 A(묵색·금박 세선 막대) 이식** — 6px 그라데이션 바 + 한자 원형 엠블럼(木火土金水) + 금빛 다이아 점, `힘의 세기`·`좋은 기운` 금선 라벨·다이아 구분선·`나무(木)` 금선 강조 박스, 헤더 좌우 금선. **`다섯 기운, 이런 사람이에요` 접기는 기본 열림(open) 보장** | `rows=['木 나무 목 1', …]` · `exfoldOpen=True`(5주제) |
| 2 | `3/16`(리스트 3쪽) ↔ `5/16` 숫자 불일치 | `3/16` 초롱 카드의 **「다섯 기운 균형」 막대 블록 삭제**(겉 글자만 값 0·1·4·2·1 제거) → 오행 개수·균형은 `5/16`(지장간 포함 1·3·5·4·3) 하나만 유지. `5/16` 아래 「겉 글자만: …」 삭제 | `bars=0` · `stat균형=False` · `oldSm=0` |
| 3 | `12/16`(리스트 13쪽) 열두 달 그래프 | 가짜 회색 막대 `NL_H` **완전 삭제** → `13/16`·`14/16`과 같은 **가린 글 판(`mzPane(4,8,"9,900원에서 더 보기")`)** 로 교체. 4주제 공통 | `NL_H=0` · `mz13=1` · `mz13col=0` |
| 4 | 전 화면 「참고 / 참고용」 | **표시 문구 전수 제거** — `곁에 두면 좋은 기운(참고)`→`…기운`, `참고해요`→`좋아요`, `조후 참고`→`계절로 보면`, `조후 참고(한난조습)`→`계절로 보면(한난조습)`, 접기 내부 `보탬 표시 = …(참고)`→`…기운`, mst `신강 경향 참고`·`곁에 두면 좋은 기운 참고` small 제거, `보는 참고예요`→`보는 말이에요`, `단정이 아니라 참고예요`→`단정이 아니에요`, 샘플 캡션·질문 라벨·유료 목차 `기운 참고로 고른 날`→`기운에 맞춰 고른 날`, 해몽 `참고 풀이예요`→`풀이예요`, 초롱카드 저장 그림 라벨 | 결과 5주제 `cham=[]` · 홈/보관함/인기/마이/신년·오늘 오버레이 **0** · `참고용` 0 |
| — | 남긴 `참고` (의도) | ① 실제 구매자 후기 원문 「…알려줘서 참고 많이했어요」 — **스티어링: 후기 글 무수정** ② 「참다」 뜻의 다른 낱말(`몸이 아픈데 참고 일하지 마세요`, `참고 쌓아 둔 것`, `참고 넘기기보다/하기보다`) ③ 코드 주석 2곳 | `src.참고 잔여` 목록 |

### 중
| # | 위치 | 반영 내용 | 근거 |
|---|---|---|---|
| 5 | `7/16`(리스트 8쪽) 명식표 | `신강 경향·곁에 두면 좋은 기운·계절로 보면·태어난 달로 보는 타고난 틀` 4블록을 **접기 1개**(`명식표 더 읽기 · 용어와 근거`, **기본 접힘**)로 묶어 월령 득령·통근·투간·건록격이 한 번에 접힘. 표 글자 형광 연두 `#7fe0a8`→**`#8fc4b2`**, 형광 분홍 `#ff938a`→**`#d59490`**, 하늘 `#8fb7ff`→`#93a6cf` (시안 A 저채도 오방색) | `mstfoldOpen=False` · `mstfoldR=4` · `mxe1=rgb(213,148,144)` · `mxe0=rgb(143,196,178)` |
| 6 | 12px 미만 작은 글씨 | **전 화면 12px 바닥** — 3쪽(9.5~11.8) · 15쪽 머리 줄(9.8) · mst 신살·지장간(11.5/10.8) · q1 배지(10.5) · 후기·보관함·홈·오버레이 시계판까지. 결과 5주제 16쪽×5 + 홈 + 보관함 + 오버레이(today·newyear) + 결제 자리 **12px 미만 0** | `small=[]` (전부) |
| 7 | `14/16`(리스트 15쪽) 달마다의 흐름 | 고장처럼 보이던 스켈레톤 달 행(`mz-row nl`)·`mz-sum` 제거 → **가린 글 판 `mzPane(3,9,"19,800원에서 더 보기")`** 로 통일 (4주제 공통, PB2 제외) | `mz14=1` · `mz14row=0` |
| 8 | `9/16`(리스트 10쪽) 그림 | 붉은 실 `guide_thread` 공통 → **재물 = 첫 화면 금빛 초롱 `img/thumb_wealth_350.webp`** · **직업 = 첫 화면 일·이직 `img/thumb_work_350.webp`** (이미 있는 그림 · 새 그림 0). 연애·임신·귀인은 기존 `guide_thread` 유지 | `im9`: wealth `mz9_wealth` · work `mz9_work` · love/baby/relation `guide_thread` |
| 9 | `16/16`(리스트 17쪽) 그림 | 재물·직업·임신의 뿌연 `veil_*` → **연애와 같은 또렷한 초롱 하늘 `veil_love_neutral` 1장으로 통일** (5주제) | `im16.im=veil_love_neutral` (5주제) |
| 10 | 후기 (홈 하단) | ① 회색 ✦ 아바타 → **먹색 원 + 금박 이니셜**(강·박·김, Hahmlet) ② 이름·배지·날짜·별점 몰림 → **하단 메타 행** 분리(날짜 12.5px `#cdbfb4`↑ · 별점 우측) ③ **하단 탭 안전 여백** — 390×844 실측 여유 30px → **64px** | `rvAva=[강,박,김]` · `rvMetas font 12.5px` · `gap 30→64` |
| 11 | 보관함 (`?tab=library` 비로그인) | ① 「무료로 내 사주 보기」 → **금박 그라데이션 `.pj-freebtn`** (카카오 `#FEE500`은 그대로) ② 「로그인 전」 → 옅은 배지(12px·중립 회색 테두리) · 필터 칩 `0` 제거(`전체/화면/PDF/무료`) ③ 비활성 칩·안내 문구 대비·크기↑ ④ 연결 폼 입력 `#12183c`→**네이비 `#0e1528`** · 플레이스홀더 `#6f6a80`→`#9f95a8` · 비활성 버튼 opacity .5→1 (`#d6bf8d`) | `freeBtn linear-gradient` · `kakaoBtn rgb(254,229,0)` · `chips [전체,화면,PDF,무료]` · `input rgb(14,21,40)` |

### 하
| # | 위치 | 반영 내용 | 근거 |
|---|---|---|---|
| 12 | 990원 카드 점 목록 | 두 줄씩 붙던 `ul.pd` → **한 줄 하나**(block·14.5px·금점 유지) | `pd` top 6개 모두 다름 · `display=block` (전 주제) |
| 13 | 신년 첫 화면 · 작은 카드 빨간 하트 | `❤️` 2곳 → **금빛 초롱 SVG**(`#pj-ic-lantern`, 선 1.4~1.5px 금색·글로우) | `❤=0` · `nyLt=1` (카드·오버레이 각 1) |
| 14 | 후기 「후기 3 개」 | → **「후기 3개」 금박 소제목**(Hahmlet 16px · 숫자 17px `#ffe1a0`) · 카드 패딩 16/17/14 · 간격 12 · 본문 14.5→**15.5px** · 행간 1.65→**1.72** | `rvSum='후기 3개'` · `inline-block` · `rvTextFs=15.5px` / lh 26.66px · 카드 높이 218·164·218 |
| 15 | 보관함 「다음에 볼 풀이」 | 점선 → **실선 금박**(`1px solid rgba(244,205,136,.4)`) · 「보러 가기」 11.5→**13.5px** 색 `#ffe3a6` · 빈 상태 카드 패딩 22→13px(높이 126px) | `borderStyle solid` · `go 13.5px` · `empty h=126` |

### 이번 사본에서 제외(합의대로)
- **폰트 4종→2종 통일(클로드 8번)** — 바꿀 곳이 많아 마지막 별도 패치로 분리(브리프 지시).
- **`5/16` 시안 B(오행 오각형 레이더)** — 형준님 선택 대기. 현재는 **A안 뼈대**로 모듈화(CSS는 `#strip .pg.p5x .oh5…` 블록 하나로 분리돼 있어 B 선택 시 그 블록·행 마크업만 교체).
- 귀인 주제·유료 화면 검수(클로드 미검수 영역)는 범위 밖.

---

## 2. 변경 지점(코드)

| 파일 | 지점 | 내용 |
|---|---|---|
| `index_tone_v1.html` 3358행 | `me(ve("내 안의 다섯 기운",…` 블록 | 시안 A 마크업(`.oh5` 5행·`.oh-sec/.oh-v/.oh-d/.oh-rule/.oh-hi`) + (참고)·겉 글자만 제거 |
| 4829행 | `stHtml()` | 「다섯 기운 균형」 `mc-sec` 삭제 |
| 4802행 | `stGood()` | `곁에 두면 좋은 기운(참고)` → `(참고)` 제거 |
| 3132·3138·3142·3146·3150행 | `MJ_strength()` | `조후 참고`→`계절로 보면`, `참고돼요`·`참고해요`→`좋아요` |
| 3358행(3곳) | 용어 풀이 문구 | `보는 참고예요`→`보는 말이에요` · `참고가 돼요`→`좋아요` |
| 3248~3251행 | `MJ_chartHtml()` | 4블록 → `details.fold.mstfold`(기본 접힘) + `.mxp` · 조후 제목 변경 |
| 4511~4514행 | `mzTail()` mz13 else | `NL_H` 막대 → `mzPane(4,8,…)` |
| 4519~4532행 | `mzTail()` mz14 | 스켈레톤 행 분기 삭제 → 전 주제 `mzPane(3,9,…)` |
| 4502·4536행 | `mzTail()` mz9·mz16 | mz9 `he("wealth"===n?"mz9_wealth":"work"===n?"mz9_work":"guide_thread",…)` · mz16 `he("veil_love_neutral",…)` |
| 3399행 | `se={…}` | `mz9_wealth:"img/thumb_wealth_350.webp",mz9_work:"img/thumb_work_350.webp"` 추가 · 데스크톱 zoom 목록에 data-im 2개 추가 |
| 3429·5849행 | 홈 작은 카드·신년 오버레이 | `❤️` → `<svg class="ny-lt"><use href="#pj-ic-lantern"/></svg>` + defs 심볼 추가 |
| 7742~7745행 | 보관함 정적 라벨 | `전체 0` 등 → `전체` 등 |
| body 끝 `<style id="tonev1">` | 신규 CSS 1블록 | p5x 시안 A · mst 저채도·접기 · 990 목록 · 12px 바닥 · 안전 여백 · 초롱 |
| `reviews_section.css/.js` | 끝에 append + `buildCard()` | 금박 이니셜 아바타 · `.rv-meta` 하단 행 · 금박 「후기 3개」 · 본문 15.5px |
| `mongsil_library.css/.js` | 끝에 append + `renderLibrary()` | `.pj-freebtn`(금박) · 칩 0 제거 · 대비/크기 · 실선 금박 · 네이비 입력 |

---

## 3. 검증 상세

### 3-1. 톤 검증 (`scripts/verify_tone.py` → `qa/verify_tone.json`, `qa/verify_run.log`) — **84 PASS / 0 FAIL**
- 소스: `NL_H` 0 · `참고용` 0 · `❤/♥` 0 · `mz-col nl` 0 · `mz-row nl` 0
- 결과 5주제(연애 1995-03-10 14:30 / 재물·직업·임신·귀인 1994-07-21 09:10, 서울·여성, v5 흐름):
  - 페이지 16쪽 · `참고` 0 · **12px 미만 0** · 가로 넘침 0 · 페이지/콘솔/요청 에러 0 (5주제 모두)
  - p5x: `.oh-row` 5 (`木 나무 목 1` … `水 물 수 3`) · `exfold.open=true` · 옛 `.el` 0 · `p.sm` 0
  - stat: `.mc-bar` 0 · 본문 `다섯 기운 균형` 0
  - mst: `details.mstfold` 존재·**open=false** · 내부 `.mxr` 4 · `.mx-e0 #8fc4b2` · `.mx-e1 #d59490`
  - mz13 `mzPane` 1 · `.mz-col` 0 / mz14 `mzPane` 1 · `.mz-rows` 0
  - mz9 이미지: love·baby·relation `guide_thread` / wealth `mz9_wealth`(`thumb_wealth_350.webp`) / work `mz9_work`(`thumb_work_350.webp`)
  - mz16: 5주제 모두 `veil_love_neutral`
  - 990원 `.pd li`: 전부 `display:block`, 줄마다 top 다름 (연애 6줄 318/349/379/410/440/471 · 다른 주제 5줄)
  - `.ptoc-sub 12px` · `.prec 12px` · `.pnote 12.5px` · 하트 텍스트 0
- 홈: 12px 미만 0 · 에러 0 · 후기 카드 3 · 「후기 3개」 inline-block · `.rv-meta` 3건(날짜 12.5px `rgb(205,191,180)`) · 이니셜 `강·박·김` · 상단 `.rv-rate` 0 · 본문 15.5px · 하트 0 + 초롱 1 · 푸터↔탭바 여유 30→**64px**
- 오버레이: today·newyear 12px 미만 0 · newyear 하트 0 + 초롱 1
- 보관함: 12px 미만 0 · 에러 0 · `.pj-freebtn` 금박 그라데이션 · `#pjLibLoginBtn` `rgb(254,229,0)` **유지** · 칩 `[전체,화면,PDF,무료]` · 다음 카드 `solid` · 보러 가기 13.5px · 입력 `rgb(14,21,40)`·플레이스홀더 `rgb(159,149,168)`·비활성 버튼 opacity 1

### 3-2. v5 회귀 (`scripts/verify_v5_regression.py` → `qa/v5_regression_after.json`) — **ALL PASS**
- 상태 23/23 자동 2단계(`hqn=2` · pressed 1개 · 칩 5 · 자동 포커스 0 · focusLog [])
- 기타 5/5 멈춤(1단계 유지 · `#xetc` 열림·포커스 · 빈 다음 「지금 상황을 한 줄로 적어 주세요.」 · 입력 후 2단계)
- 예시 칩 클릭 후 포커스 0 · 뒤로 가기 정상 · 결과 회귀 5/5(`pjaf` 바로 뒤·visible · q1 일치) · 데스크톱(fine pointer) 게이트 정상
- 자산 요청 783건 비200 0 · `/ev` 로컬 204 5건 · api 쓰기 0

### 3-3. `?draft=` 회귀 (`scripts/verify_draft.py` → `qa/draft_regression.json`) — **PASS**
- `/api/drafts` POST route 목(QATEST01) → 2건(`topic_990`,`topic_9900`) · 시트 코드 QATEST01 · 열림 URL `nmmWR?draft=QATEST01` / `gm68X?draft=QATEST01` · 에러 0

### 3-4. 추가 상태 5 (`scripts/verify_extra_states.py` → `qa/extra_states.json`)
baby:preg(PB2 분기) · love:date · work:biz · wealth:asset · relation:group — 16쪽 · 참고 0 · NL_H 0 · exfold open · mstfold 접힘 · 넘침 0 · 에러 0

### 3-5. 후기 데이터 동일성 (`scripts/verify_reviews_same.py` → `qa/reviews_same.json`)
- before(v5) vs after(사본) 카드 3건 `name/chip/score/date/text` 전부 동일 (`cards same: True`)
- 「후기 3개」는 textContent 자체는 원래 `후기 3개`였고, 화면에서 「후기 3 개」로 보이던 원인은 `.rv-sum` inline-flex `gap:5px` → CSS로 해결

---

## 4. 캡처 (390×844 · 전/후 같은 시나리오)

- `captures/before/` (41장) · `captures/after/` (45장) · `captures/compare/` (12장, before|after 나란히 788×844)
- 핵심 비교(`captures/compare/*_before_after.png`):
  `love_pg02_stat_390` · `love_pg05_p5x_390` · `love_pg07_mst_390` · `love_pg12_month_390` · `love_pg14_detail_390` · `wealth_pg09_guide_390` · `wealth_pg16_veil_390` · `home_reviews_390` · `library_top_390` · `library_form_390` · `lock_990card_390` · `newyear_first_390`
- 추가: `after/love_pg07_mst_open_390.png`(접기 펼친 모습) · `after/lock_19800card_el.png`(추천 12px) · `after/zoom_newyear_lantern.png` · `after/zoom_homecard_lantern.png` · `after/work_pg09_guide_390.png` · `after/baby_pg16_veil_390.png` 등
- 계측: `qa/capture_before.json` · `qa/capture_after.json` (990 목록 top · 탭바 여유 · exfold open)

---

## 5. 파일 (`work/paljagyeol/visual-tone-v1-2026-12-27/`)

- `index_tone_v1.html` · `reviews_section.css` · `reviews_section.js` · `mongsil_library.css` · `mongsil_library.js` (사본)
- `patch.py` (기준 → 사본 재생성 · count 검증 35건 · 무결 시 exit)
- `REPORT.md` (이 문서)
- `scripts/`: `harness.py` · `capture.py` · `verify_tone.py` · `verify_v5_regression.py` · `verify_draft.py` · `verify_extra_states.py` · `verify_reviews_same.py` · `dump_dom.py` · `probe_*.py`, `scan_after_chamgo2.py`, `cap_*.py`
- `qa/`: `verify_tone.json` · `verify_run.log` · `v5_regression_after.json` · `draft_regression.json` · `extra_states.json` · `reviews_same.json` · `patch_result.json` · `capture_before.json` · `capture_after.json` · `line_diff.patch` · `dom_v5/`(기준 DOM 덤프) · `small_before.json`(기준 12px 미만 목록) · `captures_v5_reg/`
- `captures/`: before / after / compare

## 6. 재현
```bash
python3 work/paljagyeol/visual-tone-v1-2026-12-27/patch.py                 # 기준 → 사본 재생성
cd work/paljagyeol/visual-tone-v1-2026-12-27/scripts
LD_LIBRARY_PATH=/workspace/.localroot/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH \
  python3 verify_tone.py && python3 verify_v5_regression.py && python3 verify_draft.py \
  && python3 verify_extra_states.py && python3 verify_reviews_same.py \
  && python3 capture.py before && python3 capture.py after
```

## 7. 미검증 / 한계 / 후속
- **실제 기기 미검증** — 390×844 헤드리스(DPR2·mobile·touch)만. iPhone safe-area·실기기 폰트 렌더·스크롤 성능은 미확인. 안전 여백은 `env(safe-area-inset-bottom)` 포함 식으로 넣어 두었으나 실기기 실측 안 함.
- **시안 B 미적용** — 형준님 선택 대기. B 확정 시 `tonev1`의 `.oh5`~`.oh-hi` 블록과 3358행 마크업만 교체.
- **폰트 4→2 통일 미포함** — 클로드 8번, 마지막 별도 패치 예정.
- **mz9 이미지 원본 해상도** — 첫 화면 썸네일 원본(350×350 webp)을 그대로 씀(새 그림 0). 390 폭 기준 약 1.1× 업스케일이라 아주 약간 부드러움. 필요하면 1024 원본(로컬 `thumbs-v3/thumb_wealth.jpg`, `thumbs-v2/thumb_work_v2.jpg`)을 서버 자산으로 올려 교체 가능.
- **후기 원문 1건의 「참고」** — 스티어링(후기 글 무수정) 우선으로 유지. 「참고/참고용 잔여 0」은 후기 원문을 제외한 모든 화면에서 0.
- **인기 탭 썸네일 라벨(8px·11.5px)·로그인 시트·인기 타일**은 이번 검수 리스트 범위 밖이라 손대지 않음(측정 표에도 미포함).
- 990 카드 목록: 연애는 6항목 · 다른 주제는 5항목(원래 데이터 그대로).
- 배포 전 필요 작업: 라이브 `index.html` + 4개 자산 교체·캐시 버스터(`reviews_section.css/js?v=`, `mongsil_library.css/js?v=`), 그리고 이 사본은 **검수·형준님 승인 전 라이브 무변경**.
