# 🔍 v5_quick_pick (원탭·자판방지) — v4 대비 diff 검증 + 390×844 무결제 검증

- 작업: 2026-12-27 18:07~18:20 KST · **라이브 무변경(사본 전용)**
- 대상: Discord `1586665626376863896` 첨부 `index_v5_quick_pick.html` (md5 **c3c5607f9d6560d09bbc4926cd2477b6**, 1,100,225B) · `fix5.py` (md5 b2e79a1917ef5c6503c7ccf2e24e2719, 730B)
- 기준: v4 합격본 `index_v4_answer_first.html` (md5 **504b80be1e83bfd0d189ce311ee71b6e**, 1,100,050B)
- 현재 라이브: `/var/www/paljagyeol/index.html` md5 **697f748651d82f5e81fd44026f973b67** (14:17:39, 1,097,347B · 18:11·18:19 KST 읽기 전용 확인) → v4도 아직 미배포, v5도 배포 없음

## 1. diff 정밀 검증 — 의도한 **3곳**뿐 · 의도 외 변경 **0건**

| 항목 | 결과 |
|---|---|
| 첨부 md5 검증 | `index_v5_quick_pick.html` **c3c5607f…** ✅ / `fix5.py` b2e79a19… ✅ |
| 재현성 | v4 504b80be에 `fix5.py` 재적용 → **c3c5607f…** 바이트 일치 (`cmp` 동일) |
| 줄 단위 diff | `diff -u` **hunk 3개** · 제거 2줄 + 추가 1줄(치환 2 + 신규 1) · `+175B` · 8,108→8,109줄 · 미분류 **0** (`line_diff.patch`, `diff_analysis.json`) |
| 민감 영역 (전부 원문 그대로) | 결제 URL(latpeed 4종 4=4: gm68X·nmmWR·3yJN5·edFxr) · `prU` 3종 배열 동일 · `?draft=` 5=5 · `pjDraftJoin`(md5 2525ff58…) · `payGo` · 신년 `<style id="nypay">`(md5 5fef187a…)·`nyBuy`·`ny` 토큰 243=243 · 후기 마커/reviews_section · `<script id="evjs">`(md5 c9335a5e…) · **가격 문구** 9,900 20=20·990원 31=31·9,900원 15=15·2,990 10=10·19,800 19=19 · **개인정보 문구** 개인정보 8=8·privacy.html 7=7·이용약관 6=6·terms.html 5=5·생년월일 29=29·동의 9=9 · 외부 URL 집합 동일 · script src/link href 집합 동일 · `<style>` 19=19 · id 추가/제거 0 |
| 새 코드 안전 스캔 | 3조각(합 200자)에 `http(s)://`·`fetch(`·`XHR`·`sendBeacon`·`navigator.`·`cookie`·`storage`·`/ev`·`draft`·`eval`·`url(`·`latpeed`·`window.open` **0건** |

### 바뀐 3곳 전부 (`fix5.py`의 `one()` 3치환과 정확히 일치)
1. **2단계 자동 포커스 게이트** (3660행) — `if(n===2){…xw.focus({preventScroll:true})…}` → `if(n===2&&!matchMedia("(pointer:coarse)").matches){…}` (+41자) → 모바일(coarse)에서는 2단계 자동 이동 직후에도 입력칸 포커스 안 잡음
2. **상태 탭 → 자동 2단계** (3685행 신규 1줄) — `if(on&&o.k!=="etc")setTimeout(()=>{if(hstep===1&&je.s&&je.stk===o.k)setStep(2)},260);` (+88자) → 상태 선택 직후 260ms 뒤 자동 이동. `기타`는 제외, 260ms 안에 다른 선택/다음으로 바뀌면 `hstep===1&&je.stk===o.k` 가드로 중복 이동 안 함
3. **고민 예시 클릭 포커스 게이트** (3693→3694행) — `sync();try{xw.focus()}catch(err){}` → `sync();if(!matchMedia("(pointer:coarse)").matches){try{xw.focus()}catch(err){}}` (26→71자) → 모바일에서 예시 칩을 눌러도 입력칸 포커스 안 잡음

→ 결제 URL·`?draft=`·초안 시트·신년 잠금·가격·개인정보·후기·트래킹 `evjs` **변경 0건**.

## 2. Playwright 390×844 무결제 검증 — **ALL PASS** (`verify_390.json` · `verify_run.log` · `captures/`)

로컬 사본을 127.0.0.1로 서빙(정적 자산은 라이브에서 GET만 프록시, `/ev`는 로컬 204, api.paljagyeol.com 비-GET은 route 차단). 모바일 컨텍스트: 390×844 · is_mobile=True · has_touch=True → `matchMedia("(pointer:coarse)")` **true 확인**. **라이브 쓰기 0**(`/api/*` 호출 0 · POST 0 · 자산 932요청 비200 0 · 라이브 랜딩 0).

### ① 상태 23가지 자동 다음 이동 — **23/23 PASS**
5주제 23개 비-기타 상태 전부: 탭 → 650ms 뒤 `#hq1` 숨김 · `#hq2` 표시 · `hqn="2"` · 해당 상태만 `aria-pressed=true` · 고민 예시 칩 5개 · 넘침 0 · 에러 0.

| 주제 | 상태 (23) |
|---|---|
| 연애 (4) | solo·date·back·married |
| 직업 (6) | prep·move·free·student·biz·rest |
| 임신 (3) | wait·ivf·preg |
| 재물 (6) | salary·side·biz·asset·leave·rest |
| 관계 (4) | family·work·friend·group |

### ② 기타 — 멈춤 **5/5 PASS** (5주제 각각)
- `기타` 탭 → 650ms 뒤에도 `#hq1` 유지 · `#hqn="1"` · `#hq2` 숨김 · `aria-pressed=['etc']` · `#xetcwrap` 열림 · `#xetc` 표시·포커스(직접 적기용, 의도)
- 빈 채로 `다음` → 오류 문구 「지금 상황을 한 줄로 적어 주세요.」 · 1단계 유지
- 한 줄 입력 후 `다음` → 2단계 · `#hqn="2"` · `aria-pressed=['etc']` · `#xw` 포커스 0

### ③ 고민 입력칸 자동 포커스 0 — **PASS**
- 자동 2단계 이동 직후: `activeElement` = BODY, `focusin` 로그 `#xw` **0/23**, `#xw` focused false
- 예시 칩 클릭 2회(사이 blur): `xw.value` = 칩 문구 정확 · `focusin` 로그 `#xw` **0** · `activeElement`는 칩 버튼(≠ `#xw`) — `captures/chip_click_mobile_390.png`
- 참고(게이트 반대쪽 확인, 데스크톱 fine pointer 컨텍스트): `coarse=false` · 자동 이동 뒤 `activeId="xw"` (focusin `xw@4319`) · 칩 클릭 뒤 `activeId="xw"` → 기존 데스크톱 동작 유지

### ④ 뒤로 가기 — **PASS** (`captures/back_prev_step_390.png`)
1. 2단계에서 `#bk`(뒤로) → 1단계 · `hqn="1"` · `aria-pressed=['solo']` 유지
2. 다른 상태(`date`) 선택 → 다시 자동 2단계 (`hqn="2"` · `['date']`)
3. `#bk` → 1단계(`date` 유지) → `#bk` → 이전 화면(표지, `#xy` 보임) · `window.__hqBack` null · 넘침 0
- 참고 관찰: 뒤로 온 1단계에서 **이미 눌린 상태를 다시 누르면 선택이 풀리고**(기존 토글 동작) 자동 이동하지 않음 → 한 번 더 누르거나 `다음`으로 진행 (`same_state_retap_observation: pressed []`). 차단 요인은 아님.

### ⑤ 회귀 — 5주제 결과까지 **5/5 PASS**
자동 이동 → 고민 예시 칩 → 「내 여섯 글자 펼치기」 → 결과 표시 · `q1`=칩 문구 · v4 「고민에 먼저 답할게요」 카드(`.pjaf`) 표시 · 에러 0 · 넘침 0 (`captures/result_love_solo_390.png`)

### 에러·넘침
전 케이스 콘솔 에러 **0** · 페이지 에러 **0** · 요청 실패 **0** · 가로 넘침 **0** (scrollWidth 390=390, `#step` 내부 넘침 0).

## 3. 라이브 무변경 확인
- 18:11:08·18:19:38 KST `md5 /var/www/paljagyeol/index.html` = `697f748651d82f5e81fd44026f973b67` (14:17:39 그대로 · v4/v5 미배포)
- QA 중 라이브 서버 쓰기 0: `/api/*` 요청 0 · `/ev` 로컬 204 · 자산은 GET만(932요청, 비200 0; 라이브 로그 `Mozilla/5.0 (v5 qa proxy)` 행 116 = 전부 정적 자산, 랜딩 0)
- checkout.db 스냅샷(18:19) mtime 16:49:20 그대로 · orders 9/max 17 · draft_codes 4 그대로

## 4. 파일
- `qa/REPORT.md` · `qa/diff_analysis.json` · `qa/line_diff.patch` · `qa/verify_390.json` · `qa/verify_run.log`
- `qa/captures/`: `chip_click_mobile_390.png` · `back_prev_step_390.png` · `result_love_solo_390.png`
- `scripts/`: `diff_analysis.py` · `qa_v5.py` · `verify_v5_390.py`
- `inputs/`: `fix5.py` (첨부 원본)
