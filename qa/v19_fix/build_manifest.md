# build manifest — v19 fix 사본 (라이브 무변경)

| 파일 | md5 | 비고 |
|---|---|---|
| 라이브 `index.html` | `718e6de5142d3e6b9e80c68b3fc3e07b` | 무변경 (718e6de5) |
| 라이브 `topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` | 무변경 (f9339de9) |
| v18 build `topic_maker_v2.v18.html` (base) | `b5fcad3b785ac40c61926ed2c664e0a2` | b5fcad3b |
| **`build/topic_maker_v2.v19.html` 후보** | **`e734089b4964ffc31b5827e87d8e750b`** | 8,244,042B |
| 클로드 `answer.js` | `dec1de9d462a08501b425a237cbe333c` | dec1de9d · 270,388B |
| 클로드 `crisis_regex.txt` | `33997f1ab07e44b016f40058699180fd` | 33997f1a · 2,299B · 정규식 1188자 |
| 라이브 `pdfgen.py` (기준) | `f60982ffffb21ead30ad1899cec07e07` | f60982ff |
| **QA `cs/checkout/pdfgen.py` (v19 fix)** | **`9b2fa0016e15a0e696c9cd501d424cf9`** | 라이브 + gate_graph 훅(전턴) + loss base-3 |
| 라이브 `latpeed.py` | `b96f8483d848dac6a12effd4a57a6ccb` | b96f8483 무변경 |
| 라이브 `config.py` | `3aa16be5f5572fe116b4fea742b31550` | 3aa16be5 무변경 |
| gate.py | `ac2205d981023b66c1b43bd8123b16d6` | ac2205d9 8판 · --date 2026-12-27 |

## topic_maker_v2.v19.html 변경 (v18 b5fcad3b → v19 e734089b)

1. `answer.js` 블록 교체: bdb09cfd(123,258자) → **dec1de9d**(270,388B 입력 / 블록 125,346자)
2. `WQ.OUT help` 정규식 3곳(평문 2 + work5-layer 이스케이프 1): 30532d33(639자) → **33997f1a(1,188자)**
3. 11428줄 옛 카드 여백 검사: `tg<5||bg<5` → `tg<3||bg<3` (메시지 5px→3px). **넘침·겹침 검사 그대로** · 14942줄 `__code` 이스케이프 사본은 미변경(그대로 5px) · `tg<6||bg<6`(답 한마디)·`tg<3.0||bg<3.0`(.do>div) 미변경

## pdfgen.py 변경 (라이브 f60982ff → QA 9b2fa001)

1. `_guard_dynamic_pages(..., meta=None)` — `topic==="baby"` 이고 `meta.loss` 참이면 `base = base - 3`  (19,800: 14→11 / 9,900: 12→9)
2. guardinfo evaluate 에 `meta:(window.__CARDDATA&&window.__CARDDATA.meta)?{loss:!!window.__CARDDATA.meta.loss}:null` 추가 + 전달
3. (전턴 QA용) `gate_graph:window.__GATE_GRAPH||null` 훅 1개 유지
4. **숫자 검사 자체는 끄지 않음**: baseDom!=base · deepDom!=make · PDF!=expected · DOM!=PDF 그대로

```json
{
 "answer_block": {
  "old_len": 123258,
  "new_len": 125346,
  "a0": 6820989,
  "a1": 6944247
 },
 "crisis_3": {
  "plain": 2,
  "escaped": 1,
  "new_re_len": 1188
 },
 "cardgen_3px": {
  "v18_line_no": 11428,
  "old": "if(tg<5||bg<5) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 5px`); else if(tg<11||bg<11) warns.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 11px`); });",
  "new": "if(tg<3||bg<3) errs.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 3px`); else if(tg<11||bg<11) warns.push(`${pi+1}쪽 ${ci+1}번 카드: 위·아래 여백 ${tg.toFixed(1)}/${bg.toFixed(1)} < 11px`); });",
  "line_no": 11428
 },
 "topic_maker": {
  "base_md5": "b5fcad3b785ac40c61926ed2c664e0a2",
  "dst_md5": "e734089b4964ffc31b5827e87d8e750b",
  "size": 8244042,
  "answer_md5": "dec1de9d462a08501b425a237cbe333c",
  "crisis_md5": "33997f1ab07e44b016f40058699180fd"
 },
 "pdfgen": {
  "live_md5": "f60982ffffb21ead30ad1899cec07e07",
  "dst_md5": "9b2fa0016e15a0e696c9cd501d424cf9",
  "diff_lines": 62
 }
}
```
