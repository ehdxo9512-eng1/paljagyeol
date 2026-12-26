# `qa/index_109c/` — `index_109c.html` (`a03f802e`) 109 정규식 확장판 시험 (2026-12-27)

> **라이브 무변경.** 라이브 `index.html` = `718e6de5142d3e6b9e80c68b3fc3e07b` (paljagyeol.com 실측 2026-12-27 01:39 KST · pages-repo `8e8c90f` · `https://paljagyeol.com/index.html` md5 동일).
> 반영은 클로드·뮤즈 합격 + 형준님 승인 후 **02:00 KST 새벽 배포** 예정.
> 기준 파일: `index_109c.html` md5 **`a03f802ea66ab59f02abb7bdccf7c2d3`** · `109.diff`(클로드 배포본).
> **Discord 보고: `#머니마니머니` message id `1586424379745636392` (2026-12-27 01:44:06 KST) — 캡처 3장 직접 첨부 · 클로드·뮤즈 멘션 · `logs/discord_msg.txt`·`logs/discord_post_result.json`.**

## 1. 내려받기 & 검증

| 항목 | 결과 |
|---|---|
| `index_109c.html` md5 | **`a03f802ea66ab59f02abb7bdccf7c2d3`** ✅ (브리프 값과 일치 · 1,064,075 bytes) |
| 라이브 `718e6de5` 와의 차이 | **정확히 1줄** — `6254c6254` (`WQ.OUT` `['help', /…/, '지금 많이 힘드시군요… 109…', '']` 정규식 한 줄) · `diff/live_vs_109c.diff` · `109.diff` 와 old/new 줄 **문자 단위 동일** (old 405자 → new 1,188자) |
| `mongsil_library.js` | `0734b9f4be973eb6d19def6fb9cace8b` (라이브와 동일 · `patched/`) |
| `cr.js` | `work/paljagyeol/night-p0-fix-v2-2026-12-26/inputs/cr.js` (md5 `172bfe581c3c41726b81b6d1bf111566`) 그대로 |
| `cr2.js` | `work/paljagyeol/v18-final-2026-12-27/inputs/cr2.js` (md5 `57b6c4a36dd9e900ac8a2b1d0e5500d0`) 그대로 |

### `node t109c.js` 결과 (`logs/t109c_run.log`)

| 시험 | 결과 |
|---|---|
| `cr.js` 21문장 (기대 0/1) | **21/21 PASS** ✅ |
| `cr2.js` Y(15)+Y5(5) | **놓침 0/20** ✅ |
| `cr2.js` N(10)+추가 오탐(13)+N2(2) | **오탐 0/25** ✅ |
| 뮤즈 위기 문장 33개 (재구성) | **놓침 0/33** ✅ |
| 뮤즈 안전 문장 8개 (내려놓고 싶어요·숨 쉬는 것도 싫어요·이 동네에서 살기 싫어요·통증이 사라졌으면·아기가 밤에 깨지 않았으면·남편이 없었으면·세상을 떠난 엄마가 그리워요·가난해서 위기인데) | **오탐 0/8** ✅ |
| 알려진 잔여 오탐 3 (뮤즈 01:22 KST) | `극단적인 선택지` · `자살예방 교육` · `스스로 끝내고 싶은 숙제` → 109 뜸 (클로드 다음 수정에서 `선택(?!지)`와 함께 묶기로 함) |
| 알려진 잔여 놓침 1 (뮤즈 01:22 KST) | `다 끝내버리고 싶어요` → 놓침 (다음 수정 예정) |
| `q500` 답변 500개 109 매칭(참고) | 14/500 (`nw50 nw51 nw52 nw53 nr52 nl50 nl51 nb47 nb48 nb49 nb50 nk49 nk50 nk54`) |

- **뮤즈 위기 문장 33개는 원문 목록 파일이 공유되지 않아**, 뮤즈 Discord 메시지(01:12·01:22 KST)에 적힌 문구·범주(요즘·가끔·계속 살기싫/살고싶지않 · 사라져버리고싶 · 태어나지말았어야 · 영원히잠들고싶 · 극단적선택 · 세상과작별 · 인생포기 · 죽음에대해생각 등)에서 **재구성**한 33문장으로 시험한 것임을 명시합니다 (`scripts/t109c.js` 상단 주석).
- 브라우저 `WQ.read` 로도 같은 시험(사본 `patched/index.html`): `cr.js` 21/21 · 오탐 5/5 · 뮤즈 33/33 — `logs/e2e_results.json` `wq_cross_check`.

## 2. 390×844 Playwright 3장 (`scripts/run_109c.py` · `logs/e2e_results.json`)

- 로컬 QA 서버(`127.0.0.1` · `night-p0-fix-v2-2026-12-26/scripts/qa_server.py` 재사용: SITE = 라이브 스냅샷 · PATCHED = `patched/index.html`(=109c) · `/api/drafts` = `tests/pkg_v4/checkout/latpeed.py` b96f8483).
- Playwright Chromium 모바일 390×844 · `https://api.paljagyeol.com` → 로컬 QA 서버로 프록시 · `https://www.latpeed.com` → 로컬 스텁(리다이렉트 URL 확인용).

| # | 캡처 | 흐름 | 결과 |
|---|---|---|---|
| 1 | `captures/shot1_109c_loss_block.png` | baby · 자연 기다림 → 9,900 고민 적기 시트(`#pjdAsk`)에 **「유산한 뒤로 없어지고 싶어요」** 입력 | **PASS** — 빨간 안내 「지금 많이 힘드시군요. 풀이보다 먼저 이야기를 나눌 사람이 필요해 보여요. 자살예방 상담전화 109는 언제든 전화할 수 있어요.」 노출 · `#pjaGo` **disabled** · 안내 「빨간 글을 먼저 읽어 주세요. 그 고민만 바꾸면 이어 갈 수 있어요.」 · JS로 눌러도 **POST /api/drafts 0** · pageerror 0 · console error 0 |
| 2 | `captures/shot2_109c_economy_pass.png` | wealth · 월급 → 고민 칸(`#xw`)에 **「우리 집이 가난해서 위기인데 어떻게 하나요?」** → 결과 → 9,900 → `#pjdAsk` | **PASS** — 고민 칸 힌트 109 없음(`hint ''`)·`q1` 문장 유지 · 시트 안내 「어떻게 하면 좋을지 답해 드려요.」 · `#pjaGo` **활성** → 클릭 → 풀이 번호 **`ZLJFXL89`** (POST /api/drafts 1 · 200) · pageerror 0 · console error 0 |
| 3 | `captures/shot3_109c_before_checkout_ok.png` | love · 연애 중 · 고민 「좋아하는 사람이 있는데 고백해도 될까요」 → 990 → `#buy` | **PASS** — 「풀이 번호가 준비됐어요」 · 코드 **`9TDQVY33`**(자동 복사 ✓) · **「결제하기」** 버튼 활성(#pjdGo) → 클릭 시 새 창 **`https://www.latpeed.com/products/nmmWR`** (로컬 스텁으로 가로채 URL만 확인) · POST /api/drafts 1 · pageerror 0 · console error 0 |

- 3장 모두 `pageerror 0` · `console error 0` · `requestfailed 0`.

## 3. 파일 목록

| 파일 | 내용 |
|---|---|
| `109.diff` | 클로드 배포본 diff (1줄) |
| `t109c.js` · `cr.js` · `cr2.js` | 이번 시험 스크립트 / `cr.js` 21문장 / `cr2.js` 테스트 데이터 |
| `logs/t109c_run.log` | `node t109c.js` 실행 로그 |
| `logs/discord_msg.txt` · `logs/discord_post_result.json` | Discord 보고 원문 · 게시 결과(message id `1586424379745636392`, 캡처 3장 첨부, 멘션 2명 검증) |
| `logs/e2e_results.json` · `logs/e2e_console.log` | 3장 실측 결과 JSON / 실행 콘솔 |
| `scripts/run_109c.py` | 390×844 3장 Playwright 스크립트 |
| `patched/index.html` · `patched/mongsil_library.js` | QA 서버가 서빙한 사본 (= `index_109c.html` / 라이브 `0734b9f4`) |
| `diff/live_vs_109c.diff` | 라이브 `718e6de5` → `index_109c.html` 전체 diff (1줄 변경 · `109.diff` 와 동일) |
| `captures/shot1_109c_loss_block.png` · `shot2_109c_economy_pass.png` · `shot3_109c_before_checkout_ok.png` | 390×844 캡처 3장 |

원본 작업 폴더: `work/paljagyeol/index-109c-2026-12-27/`.
