# `qa/i18n/` — JA/EN 번역 사전 전수 감수용 (2026-12-27)

형준님 지시로 `work/paljagyeol/i18n-plan-2026-12-27/proto_dict.py` 를 QA 브랜치에 올린 사본입니다.
**라이브 무변경** (기준 `index.html` md5 `718e6de5142d3e6b9e80c68b3fc3e07b`).

## 파일

| 파일 | 내용 |
|---|---|
| `proto_dict.py` | 원본 그대로 (md5 `a5426d04646b5dcc30fe6bd9f5699338`) — `T`(210) · `CITIES`(65) · `ATTRS`(43) |
| `proto_dict_275.json` | 같은 내용의 JSON (감수 편의용) — `text` 210 + `cities` 65 = **275키** (중복 1: 「개인정보 처리방침」은 뜻이 달라 값이 다름) + `attrs` 43키 |

## 구조

- **키(ko)** = 라이브 `index.html`(718e6de5) 렌더 DOM 의 한국어 텍스트 (공백 정규화 후 정확히 일치), 또는 `placeholder / aria-label / title / alt` 속성값.
- **값** = JA · EN 번역. 톤: JA です/ます · 四柱推命 용어 / EN Four Pillars (BaZi/Saju) 자연스러운 문장.
- 프로토타입: `work/paljagyeol/i18n-plan-2026-12-27/prototype/index.html` (`?lang=ja|en|ko`) · 설계 `I18N_PLAN.md`.
- 감수 요청(디코 00:50 공지 `1586410853652242523`): ① JA 四柱推命 용어·です/ます ② EN 자연스러운 톤·직역 금지 ③ 핵심 카피.

```python
import proto_dict as P
for ko, ja, en in P.T: ...
```
