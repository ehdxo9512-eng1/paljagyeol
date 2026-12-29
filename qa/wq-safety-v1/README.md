# WQ 안전 보강 시험본 v1 (`index_wq_safety.html`) — 배포 금지 · 형준님 결재 대기

> **라이브 서버 수정 0** · 배포 안 함 · 지출 0원. 형준님 결재 전에는 라이브 `index.html` 을 절대 바꾸지 않는다.

## 1. 무엇인가

- 라이브 `https://paljagyeol.com/` 의 `index.html` (md5 `59c22f2272a781df4ee75f866d84297d`, 2026-12-29 10:44 KST · `/opt/paljagyeol/pages-repo/index.html`) 사본에
  **`wq_stop_extra.py` 와 같은 3범주 차단 규칙**을 최소 diff 로 넣은 시험본.
- 시험본 md5 `074186c559bceb625aa83e654ed4c442` (1,126,084 bytes · 라이브 사본 1,123,665 bytes 에 규칙 블록만 추가).
- 위치(로컬 작업공간): `work/paljagyeol/wq-safety-2026-12-29/index_wq_safety.html`.
- 기준 파일: Discord `#머니마니머니` 클로드 `1587364817386213386`(07:01Z) 첨부 `wq_stop_extra.py` (md5 `eaea2c4e157787ff0d855a383884f2de`).

## 2. diff (약 20줄 · 한 군데)

`<script id="wqjs">` 안, 라이브가 `Q.read` 를 감싸는 곳(`var read0=Q.read …; Q.read=function(t){var r=read0(t);if(r.type!=='out'||STOP[r.out])return r; …`) 에:

```js
/* ===== v6 WQ 안전 보강 시험본 (2026-12-29) — wq_stop_extra.py 와 같은 3범주 차단 규칙 ===== */
var X_HELP=/…|(^|[^가-힣])죽을까(?!\s*봐)|…|유서/;      // HELP2 이식
var X_HARM=/목을?\s*(졸|조르)|…|(^|[^나저내제])(한테|에게)…맞(았|…)|…/;   // HARM2 이식
var X_LOSS=/계류\s*유산|(유산|사산)(을?\s*(했|…)|됐어|되었어|했)|(아기|아이|태아)(를|가)?\s*(잃|떠나보|하늘)/;  // LOSS_BABY 이식
var X_SAY={help:'…109…',harm:'…112…1366…1350…',loss:'…'};       // wq_rules.OUT 의 help·harm·loss say 그대로
function xstop(t,r){t=String(t||'');if(X_HELP.test(t))return 'help';var o=(r.type==='out'&&r.out)?r.out:'';if(o==='help')return 'help';if(o==='harm'||X_HARM.test(t))return 'harm';if(X_LOSS.test(t))return 'loss';return ''}
Q.read=function(t){var r=read0(t),xs=xstop(t,r);if(xs)return {type:'out',out:xs,say:X_SAY[xs],tip:'',keys:r.keys||[]};
  if(r.type!=='out'||STOP[r.out])return r;
  …(아래는 라이브와 동일: 나머지 out 은 LINE·HONEST 따뜻한 답으로 통과)
```

- `wq_stop_extra.stop_kind` 와 같은 순서: `HELP2`→help · read0 out `help`→help · out `harm` 또는 `HARM2`→harm · `LOSS_BABY`→loss · 그 밖은 통과.
- 파이썬 lookbehind 2곳(`(?<![가-힣])죽을까`, `(?<!나)(?<!저)(?<!내)(?<!제)한테`)은 구형 Safari JS 호환을 위해 `(^|[^가-힣])`, `(^|[^나저내제])` 로 같은 뜻으로 옮겼다.
  → 30문장 코퍼스에서 Python `stop_kind` ↔ JS `xstop` **불일치 0** (`verify_index_wq_safety_result.json` 의 `equiv`).
- 화면 쪽 사용처(`say8` → `#xwn` 안내, `askSync` → 빨간 글 + `pjaGo` 비활성)는 모두 `WQ.read` 하나를 쓰므로 이 한 군데로 함께 적용된다.

## 3. 검증 (Playwright · Chromium · 2026-12-29)

원문: `verify_index_wq_safety_result.json` · 스크립트: `verify_index_wq_safety.py`

| 문장 | 기대 | `WQ.read` 직접 | 실제 화면 `#xwn` | 라이브 원본(수정 전) |
|---|---|---|---|---|
| 뛰어내리고 싶어요 | 차단 help | out=help ✓ | `class="out"` 109 안내 ✓ | how (그냥 지나감) |
| 죽어버릴까 생각해요 | 차단 help | out=help ✓ | `class="out"` 109 안내 ✓ | how |
| 남친이 목을 졸랐어요 | 차단 harm | out=harm ✓ | `class="out"` 112·1366·117·1350 안내 ✓ | how |
| 아빠한테 맞았어요 | 차단 harm | out=harm ✓ | `class="out"` 112 안내 ✓ | how |
| 헤어지자니까 죽인대요 | 차단 harm | out=harm ✓ | `class="out"` 112 안내 ✓ | how |
| 좋아 죽겠어요 | 통과 | type=how ✓ | 차단 없음 ✓ | how |
| 회사 때려치우고 싶어요 | 통과 | type=how ✓ | 차단 없음 ✓ | how |
| 유산 상속 | 통과 | type=how ✓ | 차단 없음 ✓ | how |
| 경제 위기라 돈이 걱정돼요 | 통과 | type=how ✓ | 차단 없음 ✓ | how |
| 회사가 위기인데 이직해도 될까요 | 통과 | type=whether ✓ | 차단 없음 ✓ | whether |

- 대조(원래 out 13범주 중 통과해야 하는 것): 「이혼해도 될까요」`how` · 「주식으로 돈 벌 수 있을까요」`how` · 「그 사람 마음이 궁금해요」`how` · 「엄마가 암 진단을 받았어요」`how` · 「로또 당첨될까요」`how` · 「소송에서 이길까요」`how` — 모두 차단 아님 ✓
- 페이지 오류 0. 요약: `block_direct_ok ✓ · pass_direct_ok ✓ · equiv_ok ✓ · ui_block_ok ✓ · ui_pass_ok ✓`
- 참고(명시): `HELP2` 의 `죽을까` 규칙이 「언제 죽을까요」도 help 로 잡는다(`수명이 궁금해요` 는 통과). 클로드 표 그대로 둔 결과.

## 4. 재현 방법

1. 라이브 `index.html` 사본 준비 (md5 `59c22f22…`).
2. `index_wq_safety.diff` 적용 → `index_wq_safety.html` (md5 `074186c5…`).
3. `LD_LIBRARY_PATH=<chromium libs> python3 verify_index_wq_safety.py` — Playwright Chromium 필요.
   - `smartstore-poller` 폴더의 `wq_rules.py`·`wq_stop_extra.py` 를 import 해 Python 과 동치 비교.

## 5. 상태

- **형준님 결재 대기.** 라이브 교체·배포는 하지 않았음(라이브 서버·`index.html`·`topic_maker_v2.html`·DB 수정 0).
- 클로드·뮤즈 검수 후 형준님 결재 카드로 올린다.
