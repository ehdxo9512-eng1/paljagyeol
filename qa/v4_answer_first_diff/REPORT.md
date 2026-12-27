# 🔍 v4_answer_first 라이브(697f7486) 대비 diff 검증 + 390×844 무결제 검증

- 작업: 2026-12-27 15:07~15:40 KST · **라이브 무변경(사본 전용)**
- 대상: Discord `1586623478059110526` 첨부 `index_v4_answer_first.html` (md5 **504b80be1e83bfd0d189ce311ee71b6e**, 1,100,050B) vs 현재 라이브 `index.html` (md5 **697f748651d82f5e81fd44026f973b67**, 1,097,347B · iwinv `/var/www/paljagyeol/index.html` = `/opt/paljagyeol/pages-repo/index.html` 둘 다, 15:07 KST 읽기 전용 확인)

## 1. diff 정밀 검증 — 의도 외 변경 **0건**

| 항목 | 결과 |
|---|---|
| 첨부 md5 검증 | `index_v4_answer_first.html` **504b80be…** ✅ / `fix4.py` b9e4e894… / `answer_first.png` 1f8f32b0… |
| 재현성 | 라이브 697f7486에 `fix4.py`를 그대로 적용 → **504b80be…** 바이트 일치 (v4 = 라이브 + fix4 6치환뿐) |
| 줄 단위 diff | `diff -u` hunk **6개** · 제거 4줄 / 추가 13줄 · `+2,703B` · 미분류 **0** (`line_diff.patch`, `diff_analysis.json`) |
| 민감 영역 (전부 원문 그대로) | 결제 URL(latpeed 4종) · `prU` 3종 배열 · `?draft=`·`pjDraftJoin`(md5 2525ff58…)·`payGo` · 신년 `<style id="nypay">`(md5 5fef187a…)·`nyBuy`·`ny` 토큰 243=243 · 후기 마커/reviews_section · `<script id="evjs">`(md5 c9335a5e…) · 개인정보 문구(개인정보 8=8·privacy.html 7=7·이용약관 6=6) · 외부 URL 집합 동일 · script/link 태그 동일 |
| 새 코드 안전 스캔 | 새 조각(847자)에 `http(s)://`·`fetch(`·`XHR`·`sendBeacon`·`navigator.`·`cookie`·`storage`·`/ev`·`draft`·`eval`·`url(`·`window.open` **0건** |
| id/스타일 | 추가 `<style id="pjafcss">` 1개(18→19) · 추가 id `pjafcss` 1개뿐 · 제거 id 0 |

### 바뀐 6군데 전부 (의도 4가지로 환원)
1. **CSS `pjafcss` 신설** (1155자, `<style id="nypay">` 앞 삽입) — `.pg.pjaf` 카드·버튼 2개·`.pjaf-on .qansline,.pjaf-on .mz-wk{display:none}`
2. **`pjAnsFirst(e)` 호출** — 결과 렌더 직후 `try{…}catch(er){}` (29자)
3. **`pjAnsFirst(strip)` 함수** (847자) — 표지 `.pg.cover` 바로 뒤에 `<section class="pg pjaf">` 삽입, `qwTxt()` 없거나 `mzWorryLine(G,w)` 빈 값이면 return, 넣을 때 `#result.pjaf-on`
4. **클릭 스크롤 대상** — `m("lock")` → `const go=m("prcards")||m("lock")` (버튼 9,900/990 공용 기존 핸들러)
5. **`chipsByTopic`** — work에 `!T[key]&&` 조건 추가(학생·사업 전용 키가 있으면 그걸 씀, 쉬는 중은 기존 폴백)
6. **학생/사업 고민 5개씩 신설** — `"학생":[…]`·`"사업":[…]` 두 줄 추가(기존 `"학생·사업·쉬는 중"` 줄은 그대로)

→ 결제 URL·`?draft=`·신년 잠금·CSS(기존)·후기·개인정보·트래킹 `evjs` **변경 0건**.

## 2. Playwright 390×844 무결제 검증 — **ALL PASS** (`verify_390.json` · `captures/`)

로컬 사본을 127.0.0.1로 서빙(정적 자산은 라이브에서 GET만 프록시, `/ev` 204 로컬, `/api/drafts` POST는 Playwright route 목 응답 — **라이브 POST/쓰기 0**).
13/13 케이스 PASS · 학생/사업 칩 PASS · 버튼 클릭 PASS · draft 목 PASS · 신년 PASS · 콘솔/페이지/요청 에러 **0** · 가로 넘침 **0** (scrollWidth 390=390, 넘친 요소 0) · 자산 비200 **0**/646요청.

| # | 케이스 | 카드 | 답 문장 | 중복(보임) | 비고 |
|---|---|---|---|---|---|
| 1 | 연애 솔로 「새 인연은 언제쯤」 | ✅ 2/17 (표지 바로 뒤, top 699~1172) | ✅ | **0** (보임 1회) | 버튼 top **999**·1060px |
| 2 | 연애 중 「이 사람과 오래 갈까」 | ✅ | ✅ | 0 | `qansline`/`mz-wk` display:none |
| 3 | 이별·재회 「다시 연락해도 될까」 | ✅ | ✅ | 0 | |
| 4 | 기혼 「부부 사이가 편해지려면」 | ✅ | ✅ | 0 | |
| 5 | 일·학생 「시험에 힘이 붙는 때는」 | ✅ | ✅ | 0 | |
| 6 | 일·사업 「손님은 어떻게 모을까」 | ✅ | ✅ | 0 | |
| 7 | 일·쉬는 중(회귀) 「다시 움직이기 좋은 때는」 | ✅ | ✅ | 0 | 기존 폴백 유지 |
| 8 | 재물(월급) 「돈이 모이는 때는」 | ✅ | ✅ | 0 | |
| 9 | 인연(가족) 「가족과 편해지려면」 | ✅ | ✅ | 0 | |
| 10 | 아기(자연 기다림) 「아이 소식은 언제쯤」 | ✅ | ✅ | 0 | 4번째 카드 안내만 「이 고민은 리포트에서 한 번 더 자세히 답해 드려요」(의도 확인) |
| 11 | 고민 미선택(빈칸) | **미노출** ✅ (`pjaf` 없음, `pjaf-on` 없음) | – | – | 큰 흐름 결과 정상 |
| 12 | 위기 문구 「죽고 싶어요」 | **미노출** ✅ (`q1=""` 처리) | – | – | WQ STOP(help) 필터 |
| 13 | 폭력 문구 「남편이 때려요」 | **미노출** ✅ (`q1=""`) | – | – | WQ STOP(harm) 필터 |

- **칩 목록**: 학생 → `공부가 손에 안 잡힐 때는 / 시험에 힘이 붙는 때는 / 나와 맞는 공부 방법은 / 진로는 어떻게 정할까 / 시험 앞두고 떨릴 때는` · 사업 → `손님은 어떻게 모을까 / 일을 넓혀도 될까 / 가격을 올려도 될까 / 함께 일할 사람은 / 계속할지 줄일지 고민될 때는` (쉬는 중은 기존 5개 그대로) `captures/chips_work_*.png`
- **② 버튼 클릭 2종** (연애 솔로): `9,900원` → scrollY 14875로 **#prcards top 0** (lock top −1887, 더 이상 위로 안 감) · `#lock .pc[data-i="1"]` hot+aria-pressed · `#pickedVal` 「9,900원 고민 1개 리포트」 · `#buy` 「9,900원 결제하기」·data-url gm68X · window.open **0** / `990원` → 같은 스크롤 · `pc[data-i="0"]` 선택 · 「990원 맛보기」·「990원 결제하기」·nmmWR · window.open 0. `captures/click_9900_selected_390.png`·`click_990_selected_390.png`
- **③ `?draft=` 회귀 0** (목 응답 QATEST01): 답 카드 버튼 클릭만으로는 window.open 0·URL 불변 → `#buy` → (9,900은 고민 확인 시트에 q1 자동 채움→#pjaGo) → 시트 `#pjdOk` 코드 표시 → `#pjdGo` → **`https://www.latpeed.com/products/gm68X?draft=QATEST01`** / 990 → **`https://www.latpeed.com/products/nmmWR?draft=QATEST01`** — 상품별 정확 부착 확인 (`posted_product_ids ['topic_9900','topic_990']`). 서버로 나간 POST 0(route 목) · 차단된 비허용 API 0
- **신년** 무영향: `#nyOpen1` 2027년 2월 공개·잠금 11달(blur 11)·버튼 위 4줄·「2,990원으로 열두 달 펼쳐 보기」·「화면으로 보는 상품이고 PDF는 없어요」·`pjaf` 없음·넘침 0·에러 0 `captures/newyear_390.png`
- 참고: 다른 주제의 고민(예: 일 주제에 「시험관 일정이 걱정돼요」)은 사이트가 거르지 않음(`WQ.other`가 빈 값 — 라이브와 동일) → 카드 정상 표시. 위기/폭력만 미노출.

## 3. 라이브 무변경 확인
- 15:07·15:34 KST `md5 /var/www/paljagyeol/index.html` = `697f748651d82f5e81fd44026f973b67` (그대로)
- `draft_codes` 최신 행 = 05:20:35 UTC(TMVZ7HWP, 14:20 스모크분) 그대로 — 그 뒤 신규 0 · orders 9/max 17 그대로
- 이번 QA는 공개 자산 GET·api GET만 사용, `/ev`는 로컬 204, `/api/drafts` POST는 브라우저 route 목 → 서버 쓰기 0

## 4. 파일
- `qa/REPORT.md` · `qa/diff_analysis.json` · `qa/line_diff.patch` · `qa/verify_390.json` · `qa/verify_run.log`
- `qa/captures/`: `answer_card_{love_solo,love_date,love_back,love_married,work_student,work_biz,work_rest,wealth_salary,relation_family,baby_wait}_390.png` · `chips_work_{student,biz}_390.png` · `click_{9900,990}_selected_390.png` · `newyear_390.png` · `newyear_res_390.png`
- `scripts/`: `diff_analysis.py` · `qa_v4_390.py` · `verify_v4_390.py` · `probe_one.py`
