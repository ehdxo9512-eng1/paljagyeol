# v20 라이브 반영 + 실서버 4부 — `qa/live_v20/` (2026-12-25 19:16~19:28 KST)

> 클로드 19:02 최종 통과(`1585960993043783706`) → **1~2단계만 반영**.
> **스위치는 아직 OFF**: `HOLD_HIGH_TIER_AUTOSEND=1` · `ALLOW_HIGH_TIER_AUTOSEND_TOPICS=`(빈 값) · 990원 5주제 `hold`(버튼 숨김) 그대로.
> `latpeed.py` · `config.py` · `index.html` · `terms.html` · `report.html` 은 건드리지 않음.

## 1. 라이브 3파일 (백업 `.before-v20-live-20261225`)

| 파일 | 반영 후 md5 | 이전 md5 |
|---|---|---|
| `/opt/paljagyeol/topic_maker_v2.html` | `fd653427a02ca41ccc765f2d2975cb5a` | `70af3e2f7ade903defb0b939feb066c6` |
| `checkout/pdfgen.py` | `b6f803d54c3627bca8634d2f25b5e6f9` | `ef31662b1510242243d310489b9bf279` |
| `checkout/templates/screen.html` | `9f9ca790768e802302e37bbbe5e346f4` | `7a1597b8f5ba3c6210074683abd6dd2a` |

- `py_compile` OK · `systemctl restart paljagyeol-checkout` → **active** · `internal healthz 200` · `api healthz 200`
- env 확인: `HOLD_HIGH_TIER_AUTOSEND=1` · `ALLOW_HIGH_TIER_AUTOSEND_TOPICS=` (빈 값) 그대로
- 병렬 신년 작업 파일 무변경: `latpeed.py` `e97e56e47a83d0cb0105332a6ea17e6d` · `config.py` `988c6bd71f2b9e23c289a47105ec5420`
- DB 무변경: 주문 6건 · max id 14

### 통합본 구성 (v20 + 990원 보정 6건)
- **`topic_maker_v2.html` = `patched_v20/topic_maker_v2.v20_990.html`** (`fd653427`)
  - deep_v20 14파일 그대로(answer.js 강아지 분류 수정 · page.js `PAGE.over()` · 고민 답 go/no · 인연 다섯 해 동점 1줄) + v20 layer(`de30e4eb`) + 990원 보정 6건의 HTML 몫(연애 4쪽 `가운데(중심부)…` 줄 삭제 · 재물 8/8 03칸 「나에게 되는 돈과 안 되는 돈」)
  - `ending.js` 만 deep_v18 판(`bf8bc378`) + 재물 3번째 칸 보정 — 990 화면 8/8 잠금 3칸을 `ENDING.html` 의 `<span>` 목록에서 읽기 때문(`DEEP18_COLLECT_JS`). deep_v20 `ending.js`(사본 `0466e912` 쪽)는 그 `<span>` 이 없어 990 화면이 `RuntimeError`(잠금 0) → 통합본은 `patched_v20` 판.
  - 두 사본(`0466e912` vs `fd653427`)의 차이 = (a) ending.js 교체 (b) 연애 4쪽 줄 삭제 한 줄. 나머지 13파일 바이트 동일.
- **`pdfgen.py` (`b6f803d5`)** = 라이브 `ef31662b` (deep_v18 990 화면 경로: `SCREEN_*` · `DEEP18_COLLECT_JS` · `_screen_topic_990` · 990그림수리)
  + v20 **동적 쪽수 가드** `DEEP_BASE_2026` · `_guard_dynamic_pages` (고정 EXPECTED 표 폐기)
  + **trim 뒤 `PAGE.over()` 검사** (`trimmed['over']` 비면 통과 · 남으면 RuntimeError)
  + `TRIM_9900_JS` → layer `window.__deepTrim9900` 위임 (k 기준 trim · deepKept/monthKept/yearKept/ansKept/baseKept · over 반환)
  + 990원 보정: `SCREEN_END_TXT` 3건 교체(임신·일·재물) · `SCREEN_PAGES_9900`**연애 33 · 재물 38 · 일 31 · 인연 32 · 임신 37** · 수집 CSS 에 `.dp` 글자 크기 클래스 규칙 포함
- **`screen.html` (`9f9ca790`)** = 8/8 여백 확대 CSS(빈 곳 14~17%→3.2%) + `document.fonts.ready` 뒤 `pageFit`(넘친 `.dp` 만 한 단계↓) · `sheetFit`(일 6쪽 달력 시트)

## 2. 실서버에서 만든 4부 (배포된 라이브 코드 · 가상 인물 · 결제 0건)

가상 인물: 재물 **김서준** 1965-07-28 15:40 호치민 남 · 「직장에서 월급 받아요」 · 고민 `로또 당첨될까요` / `시어머니가 자꾸 연락 없이 와요` / `강아지 키워도 될까요`
인연 **이은서** 1995-03-08 시 모름 대구 여 · 「직장·동료 사이가 고민이에요」 · 고민 `팀장이 저만 미워해요` / `도와줄 사람은 언제 나타날까요` / `이직해서 사람 관계가 걱정돼요`

| 파일 | 쪽 | 가드 expected | `PAGE.over` | trim over | phone_chk 위험 | `/S /Luminosity` | md5 |
|---|---:|---:|---|---|---:|---:|---|
| [`wealth_19800.pdf`](wealth_19800.pdf) | **44** | 44 | `[]` | – | **0** | **0** | `bcd28c00a064f0e59820c34c11e19321` |
| [`wealth_9900.pdf`](wealth_9900.pdf) | **38** | 38 | `[]` | `[]` | **0** | **0** | `d04da0e1b5f969406b9caaae8dae6c2d` |
| [`relation_19800.pdf`](relation_19800.pdf) | **38** | 38 | `[]` | – | **0** | **0** | `4958f8e8439b2b4b778cd8372bffaa7c` |
| [`relation_9900.pdf`](relation_9900.pdf) | **32** | 32 | `[]` | `[]` | **0** | **0** | `720f6a89840f466fa0143b4624e1bb9f` |

- `results.json`: 4부 전부 `ok` · `expected_pages == pages == dom_pages` · `guard_over []` · `trim_over []` · `phone_danger 0` · `luminosity 0` · `page_errors []` · `console_errors []`
- 9,900원 trim 구성: 재물 **deep 12 · 달 12 · 다섯 해 2 · 답 1 · 고정 11 = 38** / 인연 **deep 8 · 달 12 · 다섯 해 2 · 답 1 · 고정 9 = 32**
- 19,800원: 재물 deep 15 · 달 12 · 다섯 해 2 · 답 3 · 고정 12 = 44 / 인연 deep 11 · 달 12 · 다섯 해 2 · 답 3 · 고정 10 = 38
- 인연 **다섯 해 동점 1줄** `five_tie 1` (19,800·9,900 둘 다)
- `/SMask` 2건/부 = 80×76 아이콘(이전과 동일)

## 3. 실서버 990원 4주제 08쪽 (배포본 `_screen_topic_990` → `screen.html`)

| 주제 | 8/8 제목 | 03칸 / 잠금 3칸 | 요약 쪽수 | 그림 | .pn | hold | 넘침(390/360) |
|---|---|---|---:|---:|---:|---|---|
| [`love/08.png`](t990/love/08.png) | 그 사람의 얼굴은 아직 남아 있어요 | 그 사람의 얼굴·분위기 그림 · 마주치기 쉬운 동네와 방향 · 다시 끌리면 안 되는 사람의 표시 | 연애 9,900원 · 약 **33**쪽 | 2/2 | 0 | 안내 | 0 / 0 |
| [`wealth/08.png`](t990/wealth/08.png) | 돈을 지키는 자리는 아직 남아 있어요 | 내 돈의 그릇 그림과 담기는 크기 · 돈이 들어오는 길과 나에게 되는 돈 · **나에게 되는 돈과 안 되는 돈** | 재물 9,900원 · 약 **38**쪽 | 2/2 | 0 | 안내 | 0 / 0 |
| [`work/08.png`](t990/work/08.png) | 내가 움직일 방향은 아직 남아 있어요 | 기운이 맞는 회사 방향과 동네 · 일에서 꺼내 쓸 내 무기 · 자리가 움직이는 달, 지켜야 하는 달 | 일 9,900원 · 약 **31**쪽 | 2/2 | 0 | 안내 | 0 / 0 |
| [`baby/08.png`](t990/baby/08.png) | 나를 채워 주는 이야기는 아직 남아 있어요 | 상상으로 그린 아이 그림 · 나는 어떤 부모가 될까 · 두 사람의 마음이 편해지는 때 | 임신·자녀 9,900원 · 약 **37**쪽 | 2/2 | 0 | 안내 | 0 / 0 |

- 5주제 공통: 8쪽 · `pageerror 0` · 금지어(다음 화·1화·2화) 0 · hold(버튼 없음, 「이어지는 리포트는 더 좋게 다듬는 중이에요.」) · `over []` · `sheetOver []`
- 연애 4쪽 `가운데(중심부)…` 줄 삭제 · 일 6쪽 달력 시트 넘침 0 · 연애 2쪽/인연 7쪽 `.dp` 넘침 0 (이전 사본 검증 `patched_v20/out/`)

## 4. 영향받는 상품 목록 전체

| 상품 | 이번 반영 영향 |
|---|---|
| 990원 · 재물·인연·연애·일·임신·자녀 (화면) | 8/8 문구 4주제(임신·일·재물·연애) · 재물 03칸 · 8쪽 여백/바닥 잘림 · 쪽수 문구 33/38/31/32/37 · 연애 4쪽 줄 삭제 — **hold 5주제 유지** |
| 9,900원 · 재물 | deep_v20 **38쪽** (신규) |
| 9,900원 · 인연 | deep_v20 **32쪽** (신규) |
| 9,900원 · 연애 · 일 | deep_v20 회귀 — 연애 **33** · 일 **31** (v19 QA 와 동일 쪽수) |
| 9,900원 · 임신·자녀 | deep_v20 반영 · baby 는 v20 미실측(쪽수 문구 37 유지) — hold 라 발송 없음 |
| 19,800원 · 재물 | deep_v20 **44**(창고X)·**45**(창고O)·**43**(시 모름) |
| 19,800원 · 인연 | deep_v20 **38** |
| 19,800원 · 연애 · 일 | deep_v20 회귀 41 · 41 |
| 19,800원 · 임신·자녀 | deep_v20 반영 · 미실측 — hold |
| 2027 신년 결 990원 | 무변경 (`latpeed.py`·`config.py` 그대로) |
| 무료 결과 · `index.html` · `terms.html` · `report.html` | 무변경 |

## 5. 다음 단계 (클로드 **"켜요"** 시)
1. `ALLOW_HIGH_TIER_AUTOSEND_TOPICS=wealth,relation` (HOLD 유지 확인)
2. 990원 재물·인연 8/8 「더 좋게 다듬는 중이에요」 → **「9,900원으로 이어서 보기」 버튼 ON** (`SCREEN_HOLD_TOPICS` 에서 wealth·relation 제외)
3. `index.html` 재물 19,800원 쪽수 → **「43~45쪽」**

## 파일
- `wealth_19800.pdf` · `wealth_9900.pdf` · `relation_19800.pdf` · `relation_9900.pdf` — 실서버 생성 4부
- `results.json` · `t990_results.json` — 실서버 검증 원문
- `t990/{love,wealth,work,baby}/08.png` — 실서버 990 4주제 8/8 캡처
- `md5.txt` — 이 폴더 모든 파일 md5
