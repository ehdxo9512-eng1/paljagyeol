# 📦 v24 통합 검증 — `free_answer_v2.json` + `answer_v24.js`(99b12f29) 사본 · 사업 19,800원 1권 · gate 8판 PASS (2026-12-27 09:45~ KST)

> **라이브 무변경** · 사본(`work/paljagyeol/v24-free-answer-2026-12-27/`)만 · DB 주문 0 · 결제 0 · 메일 0

## 1. 입력 — Discord `#머니마니머니` 메시지 `1586539018235945063` (클로드 09:19:38 KST)

| 첨부 | 크기 | md5 | sha256 | 판정 |
|---|---:|---|---|---|
| `answer_v24.js` | 280,932B | **`99b12f29b88fa0fda73d727f1a696e93`** | `0cbab31c9c61e18e0b3a4042fd662a5630f06dc754c865ade0250e6082bda8b0` | **md5 기대값 일치 ✓** |
| `free_answer_v2.json` | 26,205B | `3c05dc199ce3a52cf683f68612d28881` | `4e2f822cd9811158fca8906ee600d934c6ef310dc2bd03152f291c7d2225276f` | UTF-8 정상 ✓ |

- (대조용) 직전 `free_answer_v1.json`도 같은 서버에서 재내려받음 — md5 `60451d1325131cb234aa9d1f1bd7dbe7` (26,010B).
- **깨진 글자(U+FFFD·제어문자)**: `answer_v24.js` **0** · `free_answer_v2.json` **0**. `한 줄이라도` 문구 두 파일 모두 **멀쩡**(v1 다운로드본에도 깨짐 0 — 뮤즈가 본 깨짐은 내려받기 화면 문제로 보임).
- `free_answer_v2.json` 구조: `free_answer` 23상태 × 5질문 = **115개 답** + `love_row2_by_status` 15문장. `work`에 **사업 5질문 / 학생 5질문** 새로 들어옴.
- **v1 → v2 변경 22건**(전수 diff):
  - `work/사업` 5문항 새로(손님은 어떻게 모을까·일을 넓혀도 될까·가격을 올려도 될까·함께 일할 사람은·계속할지 줄일지 고민될 때는)
  - `work/학생` 5문항 새로(공부가 손에 안 잡힐 때는·시험에 힘이 붙는 때는·나와 맞는 공부 방법은·진로는 어떻게 정할까·시험 앞두고 떨릴 때는)
  - `wealth/연금·임대·투자` 「지키기 좋은 때는」에 `{n}` 달 수 들어간 문장으로 교체
  - `baby/임신 중` 「몸과 마음 챙길 때는」 → 「몸이 편한 자세로 쉬는 시간」 교체
  - `love_row2` `한 줄이라도` 정상 유지

## 2. `answer_v24.js` 내용 (v22 `d7d0dd20` → v24 `99b12f29`, 564줄 동일)

- 바뀐 줄 **1줄**(554번째 `TIP` 한 줄). 라인 diff: `out/answer_v22_vs_v24.diff`
- `work` TIP 규칙: **규칙 1개 변경 + 4개 추가**
  - 변경: `누구와.{0,10}일|함께 ?일하면` → `누구와.{0,10}일|함께 ?일(하면|할 ?사람)`
  - 추가: `(일|가게|사업|매장).{0,6}(넓히|넓혀|키우|키워|늘리|늘려)` · `(가격|단가|값|요금).{0,8}(올리|올려|인상)` · `(계속|버티|버틸).{0,10}(줄이|줄일|접|그만)` · `시험.{0,10}(떨|긴장|앞두)|떨려서.{0,8}(시험|망)`
- 그 밖 563줄은 v22와 바이트 동일.

## 3. 사본 `topic_maker_v2.v24.html` (라이브 무변경)

| 항목 | 값 |
|---|---|
| base 라이브 | `topic_maker_v2.html` **`2d7b0c1e8376f42cdbbaa7a5efdd6a51`** (8,254,935B) — 09:38:54 KST 서버 실측 |
| 교체 범위 | **`deep_v25/answer.js` 블록만** (a0=6,823,520 → a1=6,952,854). 헤더 `d7d0dd20` → `99b12f29`, 본문 = `answer_v24.js` 바이트 그대로 |
| **사본 `build/topic_maker_v2.v24.html`** | **`6c238e3fd8a6f08e946ac49bcaa78930`** · **8,256,739B** |
| 블록 밖 변경 | **0바이트** — prefix sha256 `b2ce0ecd…` 동일 · suffix sha256 `fe93cfe3…` 동일 · 블록 밖 diff 0줄 |
| 블록 크기 | 279,243B → 281,047B · 566줄 → 566줄 |
| 마커 확인 | 옛 `d7d0dd20` **0회** · 새 `99b12f29` **1회** · 파일 전체 U+FFFD **0** |

## 4. 사업(work) 19,800원 1권 실제 렌더

- 대상: **정도윤(1990-11-03 07:40 서울, 남)** · 상태 라벨 **`내 일을 시작하고 싶어요`** · 상품 `topic_19800` (19,800원)
- 질문 3개(사업 새 질문 그대로):
  1. `일을 넓혀도 될까요?` → p37 **「석 달 버틸 돈이 있으면 한 곳만 넓혀요」**
  2. `가격을 올려도 될까요?` → p38 **「새 손님에게 먼저 새 값을 말해요」**
  3. `계속할지 줄일지 고민될 때는` → p39 **「그만둘 선을 먼저 정해 두면 덜 흔들려요」**
- 사용 코드: 라이브 `latpeed.py` `35052c46` · `pdfgen.py` `9b2fa001` · `gate.py` 8판 `ac2205d9` · 사본 v24 html `6c238e3f` (무결제 경로: `parse_draft_input` → `_order_from_draft` → `render_topic`)
- 결과: **41/41쪽** (expected 41 · dom 41) · `over []` · `page_errors []` · `console_errors []` · 질문 3/3 PDF 안에서 찾음 (9.6초)
- **PDF**: `qa/pdf/v24_work_19800_biz.pdf` — md5 **`2a5b932c4c05fbf937778fab69a75c8c`** · 2,833,027B
- **gate.py 8판: PASS (exit 0 · bad 0)** — `합격 v24_work_19800_biz.pdf 41쪽 0건 (글자를 못 읽는 그림 쪽 [1, 6, 9, 16, 34, 35, 41]: 사람이 봐요) / 모두 1 권, 걸린 것 0`
- 오타 스캔: `이유가에요` 0 · `이유과` 0 · `이유이` 0 · `이유을` 0 · `까닭` 0 · U+FFFD 0
- **37~39쪽 PNG 캡처**: `qa/pdf/v24_work_19800_biz_p37.png` · `_p38.png` · `_p39.png` (+ 표지 `_p1.png`) — 587×1041, 눈으로 확인(넘침 없음)

## 5. 파일
- `inputs/`: `answer_v24.js` · `free_answer_v2.json` · `free_answer_v1.json` · `attach_urls.json` · `topic_maker_v2.live.html` · `gate.py` · `fill.json`
- `build/topic_maker_v2.v24.html`
- `out/`: `build.json` · `answer_v22_vs_v24.diff` · `rec/v24_work_19800_biz.json` · `graph/v24_work_19800_biz.json` · `gate/v24_work_19800_biz.json` · `gate_summary.json`
- `qa/pdf/`: PDF 1부 + PNG 4장
- `scripts/`: `fetch_discord_v24.py` · `build_v24.py` · `render_v24.py` · `gate_v24.py`

## 6. 라이브 상태
- 09:38:54 KST 실측 그대로 — `index.html` `a03f802e` · `topic_maker_v2.html` `2d7b0c1e` · `pdfgen.py` `9b2fa001` · `latpeed.py` `35052c46` · `paljagyeol-checkout` active. **이 작업으로 바뀐 라이브 파일 없음.**
