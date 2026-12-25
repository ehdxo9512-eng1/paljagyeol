# deep_v20 재물·인연 사본 QA 제출 + 990원 보정 6건 사본 (2026-12-25 18:5x KST)

> 형준님 기준 `클로드가 통과시킨 것만 라이브` — 이 폴더는 **사본 검증만**입니다.
> **라이브 990 무변경**: `/opt/paljagyeol/topic_maker_v2.html` `70af3e2f` · `checkout/pdfgen.py` `ef31662b` · `templates/screen.html` `7a1597b8` 그대로.
> **라이브에서 바뀐 것은 `index.html` 도시 검색칸 1곳뿐** — `/var/www/paljagyeol/index.html` = pages-repo `9ad4b79` `37ca0aa5` (클로드 18:20 정정 반영 · 아래 3번).
> 작업 폴더: `work/paljagyeol/v20-wealth-relation-2026-12-25/`

## 1. 사본 구성 (deep_v20)

- **`deep_v20.zip`** md5 `7be683ba6f31010e4ce58e4114225b52` (14파일 · zip == 폴더 바이트 일치) — v19 와 달라진 것은 `answer.js`(강아지 질문 오분류 수정) · `page.js`(`PAGE.over()` 추가) 둘.
- **사본 HTML** `topic_maker_v2.v20_review.html` md5 **`0466e9125dc1705d3ef258c6609c3889`** (7,868,151B)
  - 기반 `topic_maker_v2.fix3.html`(`0d95be5d`) + deep_v20 14파일 원문 + layer(`de30e4eb3a4353a069d18ca0bbfb235d`)
- **pdfgen 사본** `cs/checkout/pdfgen.py` — 동적 쪽수 가드 v19 판 + **trim 뒤 `PAGE.over()` 검사**(비면 통과, 아니면 `RuntimeError` 로 찍지 않고 멈춤)
- **빌드/검증 스크립트**: `work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/` (`build_v20_html.py` · `probe_v20.py` · `render_v20.py` · `check_toc_full5.py` · `verify_v20.py` · `make_captures_v20.py`)

### deep_v20 반영 4건 (클로드 18:08 지시)
1. **`await document.fonts.ready` → `PAGE.fit()` → `PAGE.over()` 순서 강제** (`page.js` `PAGE.over()` · layer `wrapGuard`/`__deepTrim9900`)
   - `PAGE.over()` 가 비어 있지 않으면 `fonts.ready` → `PAGE.fit()` → `PAGE.over()` 한 번 더, 그래도 남으면 **찍지 않고 멈춤(에러)** — `mk` 가드가 `CARDGEN_GUARD: PAGE.over: N쪽 넘침 (…쪽)` 을 띄우고 `#pr` 잠금 → pdfgen `RuntimeError`. 9,900원 trim 뒤에도 같은 검사(`trimmed.over`).
   - 12부 전부 **`guard_over []` · `trim_over []`** (`verify_v20.json` `over_not_empty_total 0`).
   - **잘렸던 쪽 해결 실측** (PDF 텍스트 최하단 → 쪽 아래 여백, pt):
     | 쪽 | v19 | v20 |
     |---|---|---:|
     | 재물 9,900 p6 | 12.9 | **21.1** |
     | 재물 9,900 p7 | 4.6 | **21.1** |
     | 재물 9,900 p12 | 8.4 | **21.1** |
     | 재물 9,900 p35 | 1.6 | **21.1** |
     | 인연 9,900 p30 | 5.4 | **21.1** |
     → 원인은 **9,900원 trim 의 `PAGE.fit` 이 화면 zoom(1.2)에서 돌던 것** — v20 은 zoom 1(인쇄 좌표)에서 fit → over 검사.
2. **고민 답 「꼭 해 보세요 / 이건 멈추세요」 고민마다 다르게** — 옛 고민 답 쪽의 `해 보기/피하기`(`.do .y` / `.do .n`, `.qyn .y/.n`)에서 `<b>` 라벨·`<br>`을 빼고 글만 읽어 `ANSWER.make` 의 `go`, `no` 로 넘김.
   - v19: 12부 전부 비상용 기본 문구(`아는 것과 모르는 것 나눠 적기 / 혼자 급하게 정하기`) → **v20: `ans_go_default_total 0` · `ans_no_default_total 0`**.
   - 예 (재물 19,800 · `wealth_v20_gono_3p.png` p40·41·42):
     - 로또 → `모을 돈 먼저 떼어 두기` / `잃은 돈 되찾으려 더 쓰기`
     - 시어머니 → `잘해 주신 일은 바로 고맙다고 하기` / `배우자를 사이에 두고 편 가르기 · 괜찮은 척하기`
     - 강아지 → `하루 10분 눈 맞추고 놀기` / `기분 따라 놀아 주기 · 완벽해질 때까지 미루기`
   - 인연 19,800 (`relation_v20_gono_3p.png` p34·35·36): 팀장 → `믿는 동료 한 명과 이야기하기` / `화난 날에 사직 이야기 꺼내기 · 혼자 끙끙 앓기` · 도와줄 사람 → `받은 도움은 바로 고맙다고 하기` · 이직 → `도움받으면 바로 고맙다고 하기` / `옛 회사와 견주어 말하기 · 짐작으로 결론 내기`
3. **`answer.js` 「강아지 키워도 될까요」 정상 분류** — `area()` 의 길이 기준 `<14` → 공백 제거 `<9` (deep_v20 원문). 재물 3인 모두 강아지 질문 `dom = 그밖` (v19: 벌이/돈 고민).
   - 답 문구: `관성이 센 사주는 남에게 폐가 될지를 먼저 봐요. 내가 바라는 것은 맨 나중에 말해요. … 2026년 12월 25일~2027년 1월 4일에는 庚(경)이 정인으로 들어와요. …` (`wealth.pdf` p42)
4. **인연 다섯 해 막대 동점 1줄** — `.pg.fiveov` 막대 5개 꼭대기가 모두 같으면 `다섯 해 모두 고르게 힘이 실려요` 추가.
   - 인연 막대 5개 높이 `[112,112,112,112,112]` → 줄 추가 (`relation.pdf` p27 · `relation_9900.pdf` p25, `relation_v20_five_tie_1p.png`).
   - 연애 fiveov 는 `[95,70,70,70,120]` 로 동점이 아니라 줄 없음(정상). 재물·일은 fiveov 쪽 자체가 없음.

## 2. 렌더 결과 (render_topic → flat → phone_chk · 사본 pdfgen)

### 9,900원 (핵심 제출)
| 파일 | 쪽 | deep·달·다섯해·답·고정 | guard | over | phone_chk | md5 |
|---|---:|---|---|---|---:|---|
| **`wealth_9900.pdf`** | **38** | 12·12·2·1·11 | PASS | `[]` | **0** | `f61bece108f238334b9fcf62ba8e881e` |
| `wealth_house_9900.pdf` | 38 | 12·12·2·1·11 | PASS | `[]` | 0 | `8629d90cfc589bbe9a7049598dc55bab` |
| `wealth_unknown_9900.pdf` | 38 | 12·12·2·1·11 | PASS | `[]` | 0 | `84a38429fb04652e558c95295d526774` |
| **`relation_9900.pdf`** | **32** | 8·12·2·1·9 | PASS | `[]` | **0** | `379e0f0920e2d9eb40af1da014e199e4` |
| `love_9900.pdf` (회귀) | 33 | 7·12·2·1·11 | PASS | `[]` | 0 | `1ff6ab4276ca74d137b9992f74191652` |
| `work_9900.pdf` (회귀) | 31 | 8·12·2·1·8 | PASS | `[]` | 0 | `90a939a559e250f6f299891008e9aa76` |

### 19,800원 (회귀)
| 파일 | 쪽 | deep·달·다섯해·답·고정 | guard | over | phone_chk | md5 |
|---|---:|---|---|---|---:|---|
| **`wealth.pdf`** | **44** | 15·12·2·3·12 | PASS | `[]` | **0** | `f9a3f1a3d73801c15ff815f68e881e5e` |
| `wealth_house.pdf` | 45 | 16·12·2·3·12 | PASS | `[]` | 0 | `546fa555b0b166a52dcefaaeb4bab163` |
| `wealth_unknown.pdf` | 43 | 14·12·2·3·12 | PASS | `[]` | 0 | `cbf35b6ca911babd3351d278dba7cfdc` |
| **`relation.pdf`** | **38** | 11·12·2·3·10 | PASS | `[]` | **0** | `4c8ceff50ecb3db0018efdf3c6655ae8` |
| `love.pdf` (회귀) | 41 | 11·12·2·3·13 | PASS | `[]` | 0 | `4952df8789598d31aaccd17e567b94c5` |
| `work.pdf` (회귀) | 41 | 11·12·2·3·13 | PASS | `[]` | 0 | `eff754ce4404b3b80e612ccd9418231e` |

- `verify_v20.json` 요약: `all_guard_pass true` · `phone_danger_total 0` · `luminosity_total 0` · `domlow_conflicts 0` · `toc_bad_total 0` · `pn_bad_total 0` · `page_errors_total 0` · `console_errors_total 0` · `dpg_month_bad_total 0` (72장) · `when_body_lines_total 18` · `five_year_9900_ok true` · `over_not_empty_total 0` · `ans_go_default_total 0` · `ans_no_default_total 0` · `five_tie_pdfs ["relation.pdf","relation_9900.pdf"]`
- 쪽수 변동 없음: 9,900 재물 38 · 인연 32 · 연애 33 · 일 31 / 19,800 재물 44·45·43 · 인연 38 · 연애 41 · 일 41.
- `probe_*.json`: `overNow []` · `overPages []` · `overStored []` 6명 전부 · `dpg bad 0` · `when` 정상(18문장).

## 3. 도시 검색칸 (클로드 18:20 정정) — 라이브 반영 완료

- **칸 위 한 줄(13px, `#cdbb96`)**: `위에 없는 도시나 해외는 여기서 검색해 주세요` (`p#xgcityhint.gcityhint`, `#xpcity` 안 · 도시 버튼 바로 아래·검색칸 바로 위)
- **칸 안 placeholder**: `예: 뉴욕, 파리` (`#xpq`)
- 반영: pages-repo `main` **`9ad4b79`** (`index.html` md5 `37ca0aa5b18484ae262ed2cec0596bde`) → `/var/www/paljagyeol/index.html` 동일 md5 (백업 `index.before-cityhint-20261225.html`) → `https://paljagyeol.com/` **200** · GitHub raw **200** · md5 일치.
- 검증: 390/360/1200 폭 모두 `scrollWidth == clientWidth` (가로 잘림 0) · hint 13px 실측 · `pageerror 0` · `console error 0` → `city_form_390.png` · `city_form_360.png`.
- (같은 날 먼저 `a4e0037` 로 placeholder 만 바꿨던 것을, 정정 지시대로 위 줄 + 짧은 placeholder 로 분리해 `9ad4b79` 로 마무리)

## 4. 990원 보정 6건 — 사본 `patched_v20/` (라이브 미교체 · 캡처 검증)

- **사본 3파일** (모두 `work/paljagyeol/v20-wealth-relation-2026-12-25/patched_v20/`):
  - `topic_maker_v2.v20_990.html` md5 **`fd653427a02ca41ccc765f2d2975cb5a`** — deep_v20(ending.js 만 deep_v18 유지: 8/8 잠금 3칸은 `<span>` 목록에서 읽음 · 재물 3번째 칸 보정) + v20 layer + t990.js · 기반 `topic_maker_v2.fix3.html`
  - `pdfgen.py` md5 **`3f0eaf8831f0bc1e56243fdc15be750b`** — `SCREEN_END_TXT` 3건 교체 · `SCREEN_PAGES_9900` 교체 · 수집 CSS 에 `.dp` 글자클래스 규칙 포함
  - `screen.html` md5 **`9f9ca790768e802302e37bbbe5e346f4`** — 8/8 여백 확대 CSS · 화면 쪽 `pageFit` + `sheetFit` 추가
- 사본 렌더: `patched_v20/out/render/{topic}.html` · 캡처 `patched_v20/out/captures/{topic}/01~08.png` (390×900 2배율, `verify_990_patched.py` · `measure_990.py` · `capture_990_patched.py`)

| 보정 | 반영 | 검증 |
|---|---|---|
| 1. 임신 8/8 | 제목 `나를 채워 주는 이야기는 아직 남아 있어요` · `방금 본 지치는 까닭, 무엇으로 마음을 채울지 9,900원에서 바로 이어져요.` | `990_v20_08_baby.png` |
| 2. 일 8/8 | `내가 움직일 방향은 아직 남아 있어요` · `방금 본 걸림돌을 넘어, 어느 쪽 회사가 맞을지 9,900원에서 바로 이어져요.` | `990_v20_08_work.png` |
| 3. 재물 8/8 | `돈을 지키는 자리는 아직 남아 있어요` · `방금 본 돈이 새는 까닭, 어디를 막고 어디서 벌지 9,900원에서 바로 이어져요.` · 03 `나에게 되는 돈과 안 되는 돈` | `990_v20_08_wealth.png` |
| 4. 8쪽 위아래 빈 곳 | h2 22→27px · q 13.5→15.2px · 칸 높이 48→64px (`padding 13→20`) · 칸 간격 8→16px · 잠금 머리 `margin 26→44` · 합계 `margin-top 16→26` — 글자 클래스·버튼·01·02·03 금빛 세리프·1.2px SVG 자물쇠 유지, 하단 **13.5 / 14px bold #E8CA82** 실측 그대로 | 빈 곳 14.4~16.6% → **3.2%** (위 22px·아래 22px, 5주제 동일) · 360 폭도 21px |
| 5. 바닥 붙거나 잘린 쪽 (연애 2·인연 7·일 6) | 원인: 990 고객 화면(`screen.html`)은 `fonts2` 를 안 불러와 **Noto 대체 글씨체**로 그려지는데, 제작기에서 fonts2 로 고른 크기 클래스를 그대로 씀 → ① `screen.html` 에 `pageFit` 추가 — `document.fonts.ready` 뒤 넘친 `.dp` 만 한 단계씩 줄임(맞는 쪽은 그대로) ② 수집 CSS 가 `PAGE.css` 의 `.dp.x/.l/.m/.s/.t/.u` 규칙을 항상 포함(전엔 지금 쓴 클래스 규칙만 담겨 다시 맞출 때 클래스가 안 먹었음) ③ 일 6쪽은 `.dp` 가 아닌 옛 달력 쪽(`.sheet.calpage`)이라 `sheetFit` — 마지막 칸 윗 여백 5px→0 으로 당겨 sheet 넘침 5px→0 | `.dp` 넘침 **5주제 8쪽 전부 0** — 연애 2쪽 `dp b0`(v19: 15px 넘침) · 인연 7쪽 `dp s`(19px) · 일 6쪽 sheet 넘침 0 · 390/360 `sw==cw` · `990_v20_relation_07_fixed.png` · `990_v20_work_06_fixed.png` · `990_v20_08_love.png`(2쪽 포함) |
| 6. 연애 4쪽 `가운데(중심부)에서…` 줄 제거 · 쪽수 숫자 | `연애 4/8` `인연이 있는 곳` 아래 줄 삭제 (`동네 식당처럼 함께 한 끼 먹는 곳` 만) · `SCREEN_PAGES_9900` **연애 33 · 재물 38 · 일 31 · 인연 32** (baby 는 v19 미실측이라 37 유지) | `990_v20_love_04_no_center.png` · 요약줄 `연애 9,900원 · 약 33쪽 프리미엄 PDF` / 재물 38 / 일 31 / 인연 32 |

- 5주제 990 사본 공통: 8쪽 · 그림 2/2 · `.pn` 0 · 금지어(다음 화·다음화·1화·2화) 0 · hold(버튼 숨김) 5주제 · 390/360 넘침 0 · `pageerror 0` · 요약 글씨 13.5px / 14px rgb(232,202,130) · 자물쇠 `stroke-width 1.2` 그대로.

## 캡처 PNG (이 폴더)
- **잘렸던 쪽**: `wealth_9900_v20_p06.png` · `p07` · `p12` · `p35` · `relation_9900_v20_p30.png` · `wealth_9900_v20_clipfix_4p.png` · `relation_9900_v20_clipfix_1p.png`
- **고민 답 go/no**: `wealth_v20_gono_3p.png` (p40·41·42) · `relation_v20_gono_3p.png` (p34·35·36)
- **인연 다섯 해 동점 1줄**: `relation_v20_five_tie_1p.png` (p27) · `relation_9900_v20_five_tie_1p.png` (p25)
- **990 수정본 08**: `990_v20_08_baby.png` · `990_v20_08_work.png` · `990_v20_08_wealth.png` · `990_v20_08_love.png` · `990_v20_08_4topics_montage.png` · `990_v20_love_04_no_center.png` · `990_v20_relation_07_fixed.png` · `990_v20_work_06_fixed.png`
- **도시 검색칸**: `city_form_390.png` · `city_form_360.png`
- 대표 3쪽: `wealth_v20_toc_3p.png` · `relation_v20_toc_3p.png` · `wealth_9900_v20_toc_3p.png` · `relation_9900_v20_toc_3p.png` · `wealth_9900_v20_5yr_3p.png` · `relation_9900_v20_5yr_5p.png`

## 재현
```
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/build_v20_html.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/probe_v20.py wealth wealth_house wealth_unknown relation love work
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/render_v20.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/check_toc_full5.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/verify_v20.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/make_captures_v20.py
# 990 사본
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/scripts/build_v20_990_html.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/patched_v20/verify_990_patched.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/patched_v20/measure_990.py
python3 work/paljagyeol/v20-wealth-relation-2026-12-25/patched_v20/capture_990_patched.py
```
