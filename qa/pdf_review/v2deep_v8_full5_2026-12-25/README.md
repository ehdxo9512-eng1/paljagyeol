# v2 '진짜 사주 풀이' deep_v14 전 5주제 통합 사본 — 19,800원 · 9,900원 (2026-12-25 15:30~16:50 KST)

> 폴더 이름은 최초 지시(`qa/pdf_review/v2deep_v8_full5_2026-12-25/`)를 그대로 따랐고, 내용은 **최종 클로드 `deep_v14.zip` (16:03 KST · md5 `75d5c09c37b761c0542f773ee8317583`)** 기준입니다.
> 경로: `deep_v10(15:35) → deep_v14(16:03)`로 전환 (v8/v9 폐기).

**라이브 무변경**: `/opt/paljagyeol/` 그대로 (`topic_maker_v2.html` `0d95be5d` · `pdfgen.py` `a66df72b` · `ALLOW=wealth,relation` · `PJ_HOLD=["love","work","baby"]`). 모든 작업은 사본 `work/paljagyeol/v2-full5-2026-12-25/` 안에서만.

## 사본 구성
- **`topic_maker_v2.v2full5_review.html`** — md5 `e0e9fdd237d702d306b1a585358c63a5` (7,852,207B)
  - 기반: `fixes3-2026-12-25/topic_maker_v2.fix3.html`(`0d95be5d`) 복사 + 글씨체 ② 그대로
  - `<script id="deep-js">` = deep_v14 **`core·traits·fin·love·wealth·relation·work·baby·months·years·answer·page`** 원문 그대로 (읽는 순서 `months.js → years.js → answer.js → page.js`)
  - `<script id="deep2-layer">` = `#mk` 클릭 뒤 **생활 조언 카드 쪽 → deep 쪽 교체** · **달별 12쪽 → `MONTHS.make`(첫 달 `left:1`)** · **다섯 해 글 2쪽 → `YEARS.make`(막대그래프 유지)** · **고민 답 3쪽 → `ANSWER.make`** · 목차 재생성 · 쪽번호 `N / M` 환산 · `zoom=1` `PAGE.fit()` 재적용 · 긴 제목(달 이름표)이 쪽번호에 닿으면 제목 글자만 살짝 축소
  - **클로드 15:35 1번 필수 수정(한 권 안 풀이 모순 0)**: 옛 엔진에서 가장 두터운/적은 기운을 정하는 곳 전부를 `DEEP.read(q).dom/.low` 로 통일 —
    빌드에서 옛 코드 5군데(`GRWE` pick ×5 — 일반 4 + work5-layer 이스케이프 1) · `ansDom()` · `mrpGrpMax()/mrpGrpMin()` · `mrpElMax()/mrpElMin()` · `ansGet` 의 `low:EL.ko[elS[4]]` 를 패치하고, `report2()` 본문 첫머리에서 `window.__deepSyncVals()` 로 deep dom/low·오행을 심는다.
    (본문 `<script>{ … }` 블록 스코프라 window 래핑이 안 먹어 소스 패치로 처리.)
  - `window.__DEEP_GUARD` = `{deep, deepDom, months, monthDom, years, yearDom, answers, ansDom, baseDom, total}` — pdfgen 동적 가드가 읽는다.
  - `window.__deepTrim9900()` = 9,900원 trim (아래 클로드 k 기준)
- **`cs/checkout/pdfgen.py`** — md5 `1efca872673d712a6c9aa8508c9e533c` (사본 · 기반 `a66df72b`)
  - `TRIM_9900_JS` → `window.__deepTrim9900()` 위임
  - 고정 `EXPECTED_PAGES_19800/9900`·`MIN_PAGES_19800` 표 폐기 → **동적 쪽수 가드 `_guard_dynamic_pages()`**:
    `그림·그래프 쪽수(고정) + make(q).pages.length + 달 쪽 + 다섯 해 2 + 고민 답 3 == 실제 쪽수`,
    `deepDom == make`, `baseDom == 기준`, `달/다섯 해/고민 답` 각각의 DOM == 만든 수, `DOM == PDF` 까지 확인. 다르면 `RuntimeError` 로 발송 차단.
    (9,900원은 trim 뒤 남은 `deepKept` 로 같은 식: `고정 + deepKept + monthKept + yearKept + ansKept == 실제 쪽수`, `ansKept == 1`.)
  - `DEEP_BASE_2026` (deep_v14): 고정(그림·그래프 등) 19,800원 `{wealth 12, love 13, relation 10, work 13, baby{wait 14, preg 10, preg_early 8}}` · 9,900원 `{wealth 11, love 10, relation 8, work 7, baby{wait 12, preg 8, preg_early 6}}`
- `scripts/`: `build_full5_html.py` · `deep2-layer.js`(`749fe799f5488982c2ca31b04836d9c6`) · `patch_pdfgen_dynamic.py` · `render_full5.py` · `check_toc_full5.py` · `make_captures_full5.py` · probe 스크립트
- deep_v14 zip: `work/paljagyeol/deep-v14-2026-12-25/deep_v14.zip` (md5 `75d5c09c37b761c0542f773ee8317583`)

## 렌더 결과 — 19,800원 (render_topic → flat 평면화 → phone_chk · 사본 pdfgen)
| 파일 | 사주(가상 QA) | 쪽 | deep | 달·다섯해·답 | 고정 | phone_chk | 평면화 쪽 | md5 |
|---|---|---:|---:|---|---:|---:|---|---|
| `wealth_19800_full5.pdf` | 김서준 1965-07-28 15:40 (창고 없음) | **44** | 15 | 12·2·3 | 12 | **0** | 11,18,37 | `4d117164419da454e455256275366d5e` |
| `wealth_house_19800_full5.pdf` | 한지윤 1992-08-14 09:20 (창고 있음) | **45** | 16 | 12·2·3 | 12 | **0** | 11,19,38 | `147bc27ec85c0df4bd2f483caab9c4a1` |
| `wealth_unknown_19800_full5.pdf` | 이은서 1995-03-08 시 모름 | **43** | 14 | 12·2·3 | 12 | **0** | 11,17,36 | `df942fb615e855271daf3f5585cb2a76` |
| `love_19800_full5.pdf` | 한지윤 1992-08-14 09:20 | **41** | 11 | 12·2·3 | 13 | **0** | 6,8,12,34,35 | `ba7ec09db38df126d507d8f17ba9a1ac` |
| `relation_19800_full5.pdf` | 이은서 1995-03-08 시 모름 | **38** | 11 | 12·2·3 | 10 | **0** | 14,32 | `7c59b4d3849319ba3770ba8132bba77a` |
| `work_19800_full5.pdf` | 서준혁 1988-03-22 시 모름 | **41** | 11 | 12·2·3 | 13 | **0** | 1,6,9,16,34,35,41 | `2c02ce2027f6c524ab6a363399c389ea` |
| `baby_p1_19800_full5.pdf` | 서준혁 · 기다림(6글자) | **40** | 9 | 12·2·3 | 14 | **0** | 6,7,8,9,10,16,34 | `d8080bed6578446c5cf9c91a61d975d1` |
| `baby_p3_19800_full5.pdf` | 김나윤 1989-01-24 08:10 · 28주 | **25** | 10 | 0·2·3 | 10 | **0** | 7,8,9,10,19 | `e6a96b95c22bc7945d827d7f1b93550f` |
| `baby_p4_19800_full5.pdf` | 박채린 1994-06-18 10:30 · 9주 | **23** | 10 | 0·2·3 | 8 | **0** | 7,8,17 | `0c14fc4ccc9ebc661ea41c3f3f7cc15b` |

## 렌더 결과 — 9,900원 (클로드 k 기준 trim)
| 파일 | 쪽 | deep 유지 | 달 | 다섯해 | 답 | 고정 | phone_chk | md5 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `wealth_9900_full5.pdf` | **38** | 12 | 12 | 2 | 1 | 11 | **0** | `8cea2d09fa6f570eb66a3ba0c6a1ab6a` |
| `love_9900_full5.pdf` | **30** | 7 | 12 | 0 | 1 | 10 | **0** | `f1df7badc725d8977877b644b06c5401` |
| `relation_9900_full5.pdf` | **29** | 8 | 12 | 0 | 1 | 8 | **0** | `ae16fed6d7e761f1e565de3ac538652c` |
| `work_9900_full5.pdf` | **28** | 8 | 12 | 0 | 1 | 7 | **0** | `df4515a46ab3231b77b73e011938fc73` |
| `baby_p1_9900_full5.pdf` | **32** | 7 | 12 | 0 | 1 | 12 | **0** | `6760a2d0986f83967127f91973338d25` |
| `baby_p3_9900_full5.pdf` (참고 · 클로드 수치 없음) | 17 | 8 | 0 | 0 | 1 | 8 | **0** | `f39cea5fbca1eec1752a50d02dce2f5e` |
| `baby_p4_9900_full5.pdf` (참고) | 15 | 8 | 0 | 0 | 1 | 6 | **0** | `4d5e5c7ee06f2da68e997776960533e5` |

**클로드 지정 k 기준(deep_v14 · `1585911368228278324`) 그대로**:
- 재물 38쪽: `한판, 나, 별, 길, 구멍, 그릇, 되는돈, 올해, 빈틈, 얼굴, 합충, 달` (12) + 고정 11 + 달 12 + 다섯 해 2 + 답 1 → 38 ✔
- 연애 30쪽: `한판, 나, 자리, 별, 인연, 되풀이, 올해` (7) + 고정 10 + 달 12 + 답 1 → 30 ✔ (다섯 해 · 흔들 · 그때 조심 제외)
- 인연 29쪽: `한판, 나, 얼굴, 모이는, 빈자리, 가릴, 귀인, 올해` (8) + 고정 8 + 달 12 + 답 1 → 29 ✔
- 일 28쪽: `한판, 나, 일터, 무기, 걸림돌, 되는일, 이직, 올해` (8) + 고정 7 + 달 12 + 답 1 → 28 ✔
- 임신 32쪽(기다림): `한판, 나, 별, 자리, 지침, 부부, 채움, 올해` (6글자는 `자리` 없음 → 7) + 고정 12 + 달 12 + 답 1 → 32 ✔

**9,900원에서 빼는 고정 쪽** (클로드 쪽수에서 역산 — 확인 요청):
- 재물: `흔들리기 쉬운 때`(그림면) 1
- 연애: `다섯 해 사랑의 흐름`(그래프+글) · `흔들리기 쉬운 때` · `그때 조심할 장면`
- 인연: `다섯 해 인연의 흐름` · `부딪히기 쉬운 때`
- 일: `면접과 첫인사에서 조심할 점` · `열두 달 일의 흐름`(그래프) · `열두 달 일의 흐름 · 쉬어 갈 달` · `다섯 해 일의 흐름` · `일이 흔들리기 쉬운 때` · `그때 조심할 장면`
- 임신: `다섯 해 우리 집의 흐름` · `마음이 흔들릴 때`(그림면)
- 질문은 첫 번째 고민 답 1쪽만 남김.
- (참고) 임신 중(preg/early) 9,900 쪽수는 클로드가 주지 않아 **기다림과 같은 규칙**으로 산출: 28주=17쪽 · 9주=15쪽.

## 검증
- **동적 쪽수 가드**: 16부 전부 통과 (`guard_mode` = "그림·그래프 + make(q).pages.length + 달 + 다섯 해 + 고민 답" / 9,900 "그림·그래프 + deep유지(k 기준 trim)"). `res_*.json` 의 `guard_mode`·`deep_guard` 참조.
- **목차 ↔ 실제 쪽**: 16부 전부 `bad 0` (`toc_check.json`) · deep 쪽번호 `N / M` 전부 실제 쪽·전체 쪽수와 일치 (`pn_bad 0`).
- **phone_chk 위험**: 16부 전부 `danger 0` · `phone_flatten_error null`.
- **dom/low 일치**: 16부 각각 한 권 안의 "가장 두터운/센 기운", "가장 적은 기운" 이 `DEEP.read(q).dom/.low` 한 값으로만 통일 (예: 재물 김서준=관성, 한지윤=관성, 이은서=관성 · 연애=관성 · 인연=관성/여린 식상 · 일=인성 · 임신 p1=인성, p3=재성, p4=식상).
- **`left:1` 문구**: 달 쪽이 있는 5부(19,800·9,900 각각) 첫 달 쪽에만 `이미 지난 날은 빼고 오늘부터 남은 날만 봐요.` 1회 (임신 중 p3·p4 는 달 쪽 없음).
- **라벨**: deep 쪽 `짚고 넘어갈 점` · `쓴소리` 0 (v14 `answer.js`/`years.js` 는 자체 라벨: 답 쪽 `이 순서로 풀면 맞아요`/`이 순서로 해 보세요`, 다섯 해 `자리로 본 변화`).
- **제목 ↔ 쪽번호 겹침**: 0 (긴 달 이름표 `힘은 붙고 흔들림도 있는 달` 등은 제목 글자만 0.92배씩 축소).
- 전부 `page_errors []` · `console_errors []`.
- **위기 질문**: `ANSWER.make()` 가 `null` 반환(자살·자해 키워드) → 옛 쪽 유지 경로. `1336` 안내(예: 로또·도박성 질문) 출력 확인.
- **QA 금지 질문**: 테스트 PDF 는 전부 `orders.py` 가상 인물·가상 질문만 사용 (실제 손님 질문 없음).

## 캡처 (대표 3쪽 PNG, `*_v14_*.png`)
재물(`wealth_v14_toc_3p.png` 목차+한판+ 돈앞에서의나 · `wealth_v14_month_year_answer_3p.png` 12월 달 쪽·다섯 해 글·고민 답) · 연애·인연·일·임신 p1/p3/p4 목차+첫 deep 2쪽 · 9,900원 5주제 목차+첫 deep 2쪽.

## 재현
```
python3 v2-full5-2026-12-25/scripts/build_full5_html.py            # HTML 빌드(패치 포함)
python3 v2-full5-2026-12-25/scripts/patch_pdfgen_dynamic.py        # pdfgen 사본 패치(최초 1회)
python3 v2-full5-2026-12-25/scripts/render_full5.py [job ...]      # 16부 렌더
python3 v2-full5-2026-12-25/scripts/check_toc_full5.py             # 목차·쪽번호 대조
python3 v2-full5-2026-12-25/scripts/make_captures_full5.py         # 캡처
```
