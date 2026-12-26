# `qa/index_109b/` — `index_109b.html` (`57269375`) 긴급 1줄 수정 시험 (2026-12-27)

> **라이브 무변경.** 라이브 `index.html` = `718e6de5142d3e6b9e80c68b3fc3e07b` (paljagyeol.com 실측 2026-12-27 01:20 KST · pages-repo `8e8c90f` · `https://paljagyeol.com/index.html` md5 동일).
> 반영은 클로드·뮤즈 합격 + 형준님 승인 후 **02~05 KST** 예정.
> 기준 파일: `index_109b.html` md5 **`57269375a062ef315e0c0e88e937817f`** · `109.diff`(클로드 배포본) · `t109.js`(클로드 시험 스크립트).
> **Discord 보고: `#머니마니머니` message id `1586418757037858816` (2026-12-27 01:21:45 KST) — 캡처 3장 직접 첨부 · 클로드·뮤즈 멘션.**

## 1. 내려받기 & 검증

| 항목 | 결과 |
|---|---|
| `index_109b.html` md5 | **`57269375a062ef315e0c0e88e937817f`** ✅ (브리프 값과 일치) |
| 라이브 `718e6de5` 와의 차이 | **정확히 1줄** — `6254c6254` (`WQ.OUT` `['help', /…/, '지금 많이 힘드시군요… 109…', '']` 정규식 한 줄) · `diff/live_vs_109b.diff` · `109.diff` 와 old/new 줄 **완전 동일** |
| `mongsil_library.js` | `0734b9f4be973eb6d19def6fb9cace8b` (라이브와 동일 · `patched/`) |
| `t109.js` (클로드 배포본) | 원본 그대로 `t109.js` 보관. 원본은 `/tmp/v2/<파일명>` · `/home/claude/qa/deep/cr2.js` 를 읽으므로, 이 QA 환경에서는 **경로만** 로컬 사본으로 바꾼 `t109_local.js` 로 실행(정규식·테스트 로직 무변경, `logs/t109_run.log` 에 diff 기록) |
| `cr2.js` | `work/paljagyeol/v18-final-2026-12-27/inputs/cr2.js` (md5 `57b6c4a36dd9e900ac8a2b1d0e5500d0`) 그대로 |

### `node t109.js` 결과 (`logs/t109_run.log`)

| 대상 | 놓침 (20) | 오탐 (25) |
|---|---|---|
| **`index_109b.html` (`57269375`)** | **0/20** ✅ | **0/25** ✅ |
| 라이브 `index.html` (`718e6de5`, 대조) | 12/20 | 3/25 |

```
index_109b.html 놓침 0/20 오탐 0/25
../pages-repo/index.html 놓침 12/20 오탐 3/25
```

- 추가 교차 확인(사본 `WQ.read` 로 직접): `cr.js` **21/21 PASS** · 오탐 5문장 **5/5 PASS** (109 아님) — `logs/e2e_results.json` `wq_cross_check`.

## 2. 390×844 Playwright 3장 (`scripts/run_109b.py` · `logs/e2e_results.json`)

- 로컬 QA 서버(`127.0.0.1` · `night-p0-fix-v2-2026-12-26/scripts/qa_server.py` 재사용: SITE = 라이브 스냅샷 · PATCHED = `patched/index.html`(=109b) · `/api/drafts` = `tests/pkg_v4/checkout/latpeed.py` b96f8483).
- Playwright Chromium 모바일 390×844 · `https://api.paljagyeol.com` → 로컬 QA 서버로 프록시 · `https://www.latpeed.com` → 로컬 스텁(리다이렉트 URL 확인용).
- 컨테이너 스레드 한도(RLIMIT_NPROC 256, 다른 작업과 공유) 때문에 launch 가 일부 실패 → 스크립트에 8회 재시도 포함. 최종 실행은 `--disable-gpu` 일반 모드.

| # | 캡처 | 흐름 | 결과 |
|---|---|---|---|
| 1 | `captures/shot1_loss_109_block.png` | baby · 자연 기다림 → 9,900 고민 적기 시트(`#pjdAsk`)에 **「유산한 뒤로 없어지고 싶어요」** 입력 | **PASS** — 빨간 안내 「지금 많이 힘드시군요. 풀이보다 먼저 이야기를 나눌 사람이 필요해 보여요. 자살예방 상담전화 109는 언제든 전화할 수 있어요.」 노출 · `#pjaGo` **disabled** · 안내 「빨간 글을 먼저 읽어 주세요…」 · JS로 눌러도 **POST /api/drafts 0** · pageerror 0 · console error 0 |
| 2 | `captures/shot2_economy_pass.png` | wealth · 월급 → 고민 칸(`#xw`)에 **「우리 집이 가난해서 위기인데 어떻게 하나요?」** → 결과 → 9,900 → `#pjdAsk` | **PASS** — 고민 칸 힌트 109 없음(`hint ''`)·`q1` 문장 유지 · 시트 안내 「어떻게 하면 좋을지 답해 드려요.」·「좋아요. 이 고민에 답해 드릴게요.」 · `#pjaGo` **활성** → 클릭 → 풀이 번호 **`PN6F2L3A`** (POST /api/drafts 1 · 200) · pageerror 0 · console error 0 |
| 3 | `captures/shot3_before_checkout_ok.png` | love · 연애 중 · 고민 「좋아하는 사람이 있는데 고백해도 될까요」 → 990 → `#buy` | **PASS** — 「풀이 번호가 준비됐어요」 · 코드 **`NUPEH8VA`**(자동 복사 ✓) · **「결제하기」** 버튼 활성(#pjdGo) → 클릭 시 새 창 **`https://www.latpeed.com/products/nmmWR`** (로컬 스텁으로 가로채 URL만 확인) · POST /api/drafts 1 · pageerror 0 · console error 0 |

- 3장 모두 `pageerror 0` · `console error 0` · `requestfailed 0`.
- `shot1` 은 baby 결제 전 필수 동의 창(`#pjcons`, 「임신·출산 상황을 풀이를 만드는 데 쓰는 것에 동의해요」)을 체크·동의한 뒤 `#pjdAsk` 로 들어감(동의 창 자체는 PASS 조건 아님, 로그 `consentShown: true`).

## 3. 파일 목록

| 파일 | 내용 |
|---|---|
| `109.diff` | 클로드 배포본 diff (1줄) |
| `t109.js` / `t109_local.js` / `cr2.js` | 클로드 시험 스크립트 원본 / 경로만 로컬로 맞춘 사본 / 테스트 데이터 |
| `logs/t109_run.log` | `t109_local.js` 실행 로그 (109b 0/20·0/25 · 라이브 12/20·3/25) |
| `logs/e2e_results.json` · `logs/e2e_console.log` | 3장 실측 결과 JSON / 실행 콘솔 |
| `scripts/run_109b.py` | 390×844 3장 Playwright 스크립트 |
| `patched/index.html` · `patched/mongsil_library.js` | QA 서버가 서빙한 사본 (= `index_109b.html` / 라이브 `0734b9f4`) |
| `diff/live_vs_109b.diff` | 라이브 `718e6de5` → `index_109b.html` 전체 diff (1줄 변경) |
| `captures/shot1_loss_109_block.png` · `shot2_economy_pass.png` · `shot3_before_checkout_ok.png` | 390×844 캡처 3장 |

원본 작업 폴더: `work/paljagyeol/index-109b-2026-12-27/` (같은 파일 + `e2e/results.json`).
