# 🔧 visual_tone_v2 — 클로드 육안 검수 수정 4건 반영 (사본 전용 · 2026-12-27 20:57 KST)

> **라이브 무변경** — 사본 전용(`work/paljagyeol/visual-tone-v1-2026-12-27/`). 작업 종료 시점 실측: `https://paljagyeol.com/index.html` md5 **`c3c5607f9d6560d09bbc4926cd2477b6`** (그대로) · `reviews_section.css 18f7d2b0…` · `reviews_section.js a1256d99…` · `mongsil_library.css 862265d6…` · `mongsil_library.js 0734b9f4…` (전부 그대로).
> 근거: 클로드(`1586706473004830823`) 2026-12-27 20:25 KST `#머니마니머니` 육안 검수 — 「올리기 전에 고칠 것 세 가지 + 작은 것 하나」.

## 0. 결과 한눈에

| 항목 | 값 |
|---|---|
| 새 사본 `index_tone_v2.html` | md5 **`b9d5bc3fc571deec03bc756b036feb0d`** · 1,110,399 B · 8,213줄 |
| 1차 사본 `index_tone_v1.html` | md5 `e32422b006ceb874e8c69d9b1bf3f523` **무변경** (1,108,455 B · 8,198줄) |
| v1 → v2 diff | **6 hunk / +19 −4줄** — ① `mzSum13()` 함수 1줄 추가 ② mz13 else 분기 1줄 치환 ③ st-note 1줄 삭제 ④ 인기 부제 1줄 치환 ⑤ 임신·아기 한 줄 1줄 치환 ⑥ `<style id="tonev2">` 15줄 추가 |
| 자산 오버라이드 4종 | v1과 동일 (`reviews_section.css efe569c0` · `.js 52f72ff0` · `mongsil_library.css 067e69ff` · `.js 11ac1495`) — v2에서 추가 수정 0 |
| `patch.py` | 기준(v5 `c3c5607f`) → `index_tone_v1.html` + `index_tone_v2.html` 재생성 · 치환 **41건** 전부 count 검증 |
| v2 검증 (`qa/verify_tone_v2.json`) | **66 / 66 PASS · 0 FAIL** |
| v5 회귀 (`qa/v5_regression_after_v2.json`) | **ALL_PASS true** — 상태 23/23 · 기타 5/5 · 칩 포커스 0 · 뒤로 가기 · 결과 5/5 · 데스크톱 게이트 |
| `?draft=` 회귀 (`qa/draft_regression_v2.json`) | **all_pass true** — 990 `nmmWR?draft=QATEST01` · 9,900 `gm68X?draft=QATEST01` |
| 추가 상태 5 (`qa/extra_states_v2.json`) | baby:preg(PB2) · love:date · work:biz · wealth:asset · relation:group — 전부 16쪽 · 참고 0 · NL_H 0 · 넘침 0 · 에러 0 |

---

## 1. 반영 내역 — 클로드 검수 4건

| # | 클로드 검수 | 반영 | 근거 (실렌더) |
|---|---|---|---|
| 1 | 「13쪽 가린 판 위에 「힘이 붙는 달 3개 · 이어 가기 좋은 달 2개 · 잠시 지키는 달 7개」를 **14px**로 되살려 주세요」 | 12/16(리스트 13쪽) 가린 글 판 **바로 위**에 `<p class="mz-sum mz-sum13">` 추가. v5 14/16과 **같은 계산** — 새 `mzSum13()` 함수가 `pjY`·`pjVerdict()`로 12달을 다시 세어 **힘이 붙는 달 = rank1 + tone up**, **이어 가기 좋은 달 = keep**, **잠시 지키는 달 = rest** | 5주제 실렌더 값: 연애 `3·2·7` · 재물 `3·2·7` · 직업 `3·5·4` · 임신 `3·4·5` · 귀인 `3·5·4` (합 12) · `font-size 14px` · 판 위 간격 16px · 페이지 넘침 0 · **DBG 사본에서 뽑은 `pjY`·`pjVerdict` 재계산 expected와 글자 하나까지 일치** |
| 2 | 「3쪽 맨 아래 「점수·퍼센트가 아닌 다섯 기운 개수와 균형만 보여 드려요」는 막대를 뺐으니 지워 주세요」 | 2/16(리스트 3쪽) 맨 아래 `<p class="st-note">` 줄 **삭제** (마지막 줄은 초롱 카드 버튼 `.st-acts` 로 끝남) | `.st-note` 0 · 본문에 `점수·퍼센트` 0 (5주제 전부) · `.st-bound` 1 · `.st-acts button` 2 그대로 · 넘침 0 |
| 3 | 「인기 화면 「지금 가장 많이 찾는 풀이예요」 → 「요즘 이런 이야기를 풀어 드려요」 · 임신·아기 「아이 기운이 가장 강한 때」 → 「아이 소식이 가까워지는 때」」 | 인기 화면 부제 `<p class="pj-sub">` 교체 · 인기 타일 「임신·아기」 한 줄 `<em>` 교체 | `?tab=popular` 실렌더: 부제 `요즘 이런 이야기를 풀어 드려요` · 타일 `아이 소식이 가까워지는 때` · 옛 문구 `지금 가장 많이 찾는` 0 · `아이 기운이 가장 강한` 0 (소스 전체 0) |
| 4 | 「6쪽 「물(水)」 상자에서 동그라미가 글자보다 조금 아래로 내려가 있어요. 가운데로 맞춰 주세요」 | **원인**: v5 옛 규칙 `#strip .pg.p5x .sm{margin-top:14px}` 가 `span.em.sm` 에도 걸려 원형 엠블럼이 7px 아래로 밀려 있었음. → `#strip .pg.p5x .oh-hi .em.sm{margin:0;display:inline-flex;align-items:center;justify-content:center;line-height:1;transform:translateY(1.4px)}` — 박스 중앙(0px 마진) + 글자 잉크 중심에 맞춘 1.4px 광학 보정 | DOM: v1 `em` 중심 = `b` 중심 **+7.0px 아래** → v2 **+1.4px** (Hahmlet 한글 잉크 중심 기준) · 픽셀 실측(2× 스크린샷): 원 중심 cy 52.5px vs 글자 잉크 52.0px·「나무」 53.0px → **0.5px 이내** · 원 안 「木」 글자 잉크 중심은 원 중심과 0.5px 차 · 상자 높이 62→48px (여백 정리) · 5주제 모두 동일 |

### PB2(임신 중) 분기
- 12/16 이 `앞으로 다섯 해, 아이 기운의 흐름` 장으로 바뀌는 PB2(임신 중·시험관 등 `sta` 2~5)는 달 그래프가 아니므로 **`mzSum13()` 을 넣지 않음** — 가린 판 1개 유지 · 16쪽 · 참고 0 · 넘침 0 · 에러 0 (`qa/verify_tone_v2.json` → `pb2`).

### 변경 지점 (index_tone_v2.html)
| 위치 | 내용 |
|---|---|
| 4470행 (신규) | `function mzSum13(){…}` — `pjY` 12개 확인 · `pjVerdict(m)` 로 `rank===1||tone==="up"` / `tone==="rest"` / else 집계 · 합이 12가 아니면 빈 문자열(안전) |
| 4514행 | mz13 **else**(열두 달) 분기 — `'</p>'+mzSum13()+mzPane(4,8,"9,900원에서 더 보기")` (4511~4515행 `if(PB2){…}else{…}`) |
| 4817~4821행 | stat 끝 — v1의 `<p class="st-note">점수·퍼센트가 아닌 …</p>` 줄 삭제 후 `.st-msg` 바로 뒤 `</div></section>` 로 이어짐 |
| 7667행 | `<p class="pj-sub">요즘 이런 이야기를 풀어 드려요</p>` |
| 7699행 | `<em>아이 소식이 가까워지는 때</em>` |
| body 끝 (신규) | `<style id="tonev2">` — `.oh-hi .em.sm` 중앙 보정 · `.mz-sum.mz-sum13` 14px / 숫자 `<b>` 15px·금색 `#f4cd88` / 줄바꿈 `white-space:nowrap` |

---

## 2. 검증 상세

### 2-1. `scripts/verify_tone_v2.py` → `qa/verify_tone_v2.json` · `qa/verify_tone_v2_run.log` — **66 / 66 PASS**
- 소스: `점수·퍼센트` 0 · `지금 가장 많이 찾는` 0 · `아이 기운이 가장 강한` 0 · 새 문구 인기 1 / 임신·아기 1 · `mzSum13` 정의 1 + 호출 1 · `<style id="tonev2">` 1 · (v1 유지) `참고용` 0 · `NL_H` 0 · `mz-col nl`/`mz-row nl` 0 · ❤/♥ 0 · `index_tone_v1.html` md5 `e32422b0` 무변경
- 결과 5주제(연애 1997-09-05 14:30 / 재물·직업·임신·귀인 1994-07-21 09:10, 서울·여성, v5 흐름) 각 16쪽:
  - 12/16: `.mz-sum13` 존재 · 가려진 판 1 · `.mz-col` 0 · `font-size 14px` · 판 바로 위(간격 16px) · 페이지 안 · 합 12 · **expected(pjY·pjVerdict)와 완전 일치**
  - 2/16: `.st-note` 0 · `점수·퍼센트` 0 · 버튼 2개 유지
  - 5/16: `.em.sm` `margin-top 0` · `display flex` · `transform matrix(…, 1.4)` · em–b 중심차 1.4px · 엠블럼 글자 木火土金水
  - 상속: 참고 0 · 12px 미만 0 · 넘침 0 · 콘솔/페이지/요청 에러 0 · `exfold open` · `.mc-bar` 0 · `mstfold` 접힘 · mz14 가린 판 1 · mz16 `veil_love_neutral` · 하트 0
- 인기: 부제 · 임신·아기 타일 · 옛 문구 0 · 에러 0
- PB2(baby:preg): 16쪽 · `mz-sum13` 0 · 가린 판 1 · 제목 「앞으로 다섯 해, 아이 기운의 흐름」 · 참고 0 · 넘침 0 · 12px 미만 0 · 에러 0

### 2-2. v5 회귀 — `qa/v5_regression_after_v2.json` (`TONE_HTML=index_tone_v2.html`)
- 상태 23/23 자동 2단계 · 기타 5/5 멈춤 · 예시 칩 후 포커스 0 · 뒤로 가기 · 결과 5/5 · 데스크톱(fine pointer) 게이트 · 자산 요청 783건 비200 0 · `/ev` 로컬 204 5건 · **`all_pass: true`**

### 2-3. `?draft=` 회귀 — `qa/draft_regression_v2.json`
- `/api/drafts` POST route 목(QATEST01) 2건 · 열림 URL `nmmWR?draft=QATEST01` / `gm68X?draft=QATEST01` · `all_pass: true` · 라이브 쓰기 0

### 2-4. 추가 상태 5 — `qa/extra_states_v2.json`
- baby:preg · love:date · work:biz · wealth:asset · relation:group — 전부 16쪽 · 참고 0 · NL_H 0 · 가린 판 mz13/mz14 1 · 넘침 0 · 에러 0

---

## 3. 캡처 (`captures/v2/` · 390×844 · 무결제)

| 파일 | 내용 |
|---|---|
| `tone_v2_pg12.png` · `tone_v2_pg12_full.png` | 12/16 — 가린 판 위 14px 「힘이 붙는 달 3개 · 이어 가기 좋은 달 2개 · 잠시 지키는 달 7개」 |
| `tone_v2_pg02.png` · `tone_v2_pg02_full.png` | 2/16 — 맨 아래 문구 삭제(버튼 아래 여백) |
| `tone_v2_popular_baby.png` | 인기 화면 — 부제 「요즘 이런 이야기를 풀어 드려요」 · 임신·아기 「아이 소식이 가까워지는 때」 |
| `tone_v2_pg05_align.png` · `tone_v2_pg05_align_zoom.png` (3×) · `tone_v2_pg05.png` | 5/16 강조 박스 「나무(木)」 원형 엠블럼 세로 중앙 |
| `compare_pg12_v1_v2.png` · `compare_pg02_v1_v2.png` · `compare_popular_baby_v1_v2.png` · `compare_pg05_align_v1_v2.png` | 좌 v1 · 우 v2 나란히 |
| `v1_*` (8장) · `capture_v2.json` | 같은 시나리오 v1 캡처 · 계측 (`v1_ohhi cy em 380.83 vs b 373.83` → v2 `375.23 vs 373.83`) |

---

## 4. 재현
```bash
python3 work/paljagyeol/visual-tone-v1-2026-12-27/patch.py      # v5 → v1(e32422b0) + v2(b9d5bc3f) 재생성
cd work/paljagyeol/visual-tone-v1-2026-12-27/scripts
LD_LIBRARY_PATH=/workspace/.localroot/usr/lib/x86_64-linux-gnu python3 verify_tone_v2.py
TONE_HTML=index_tone_v2.html QA_SUFFIX=_v2 LD_LIBRARY_PATH=… python3 verify_v5_regression.py
TONE_HTML=index_tone_v2.html QA_SUFFIX=_v2 LD_LIBRARY_PATH=… python3 verify_draft.py
TONE_HTML=index_tone_v2.html QA_SUFFIX=_v2 LD_LIBRARY_PATH=… python3 verify_extra_states.py
LD_LIBRARY_PATH=… python3 capture_v2.py
```

## 5. 미검증 / 한계
- 390×844 헤드리스(DPR2·mobile·touch)만 — 실제 기기 미검증(v1과 동일).
- 인기 타일 썸네일 라벨(8px·10.5px·11.5px)은 v1 REPORT대로 범위 밖 그대로(이번 4건과 무관).
- `mz-sum13` 은 12/16 열두 달 그래프(비-PB2)에만 표시 — PB2의 「앞으로 다섯 해」 장에는 미표시(의도).
- 라이브 반영 없음 — 형준님 승인 + 내일 09시 v5 숫자 확인 뒤 전후 그림 제시 순서(클로드·뮤즈 합의).
