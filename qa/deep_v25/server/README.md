# deep_v25 서버 실생성 4부 — 재물·인연 9,900 / 19,800 (2026-12-25 21:43 KST)

> iwinv 라이브(`/opt/paljagyeol/`, `49.247.211.241`)의 **배포된 라이브 코드로만** 생성한 4부입니다 (서버 글꼴 검증용).
> 라이브 배포: `topic_maker_v2.html` **`592b5cf6da45e2718013a473b9765e99`** (before `fd653427…`) · `checkout/pdfgen.py` **`04709d789cad237d59766ca393022114`** (before `713350a0…`, `SCREEN_END_TXT` 까닭 2곳 → 이유만)
> 백업: `/opt/paljagyeol/backups/pre-deep25-20261225/`
> `HOLD_HIGH_TIER_AUTOSEND=1` · `ALLOW_HIGH_TIER_AUTOSEND_TOPICS=wealth,relation` 그대로 · `SCREEN_HOLD_TOPICS={love,work,baby}` 그대로 · 주문 6건 / max id 14 그대로

## 생성 조건 (사본 QA 와 같은 대표 인물)
- 재물: 김서준 1965-07-28 15:40 호치민 남 · 「직장에서 월급 받아요」 · 고민 3개(`로또 당첨될까요` / `시어머니가 자꾸 연락 없이 와요` / `강아지 키워도 될까요`) — 9,900 은 첫 고민 1개
- 인연: 이은서 1995-03-08 시각 모름 대구 여 · 「직장·동료 사이가 고민이에요」 · 고민 3개(`팀장이 저만 미워해요` / `도와줄 사람은 언제 나타날까요` / `이직해서 사람 관계가 걱정돼요`) — 9,900 은 첫 고민 1개

## 서버 실생성 결과 (`results.json`)

| PDF | 쪽 | expected/dom | guard_over | trim_over | phone_chk 위험 | /S /Luminosity | PDF 까닭 | bytes | md5 |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| **wealth_19800.pdf** | **44** | 44/44 | `[]` | – | **0** | 0 | 0 | 2,628,008 | `9fbe7b70032fc31d5fdabb692c821fe9` |
| **wealth_9900.pdf** | **38** | 38/38 | `[]` | `[]` | **0** | 0 | 0 | 2,267,058 | `cce10e4577557e1c9b5700ed5c1ce8b7` |
| **relation_19800.pdf** | **38** | 38/38 | `[]` | – | **0** | 0 | 0 | 2,232,518 | `8504abad7b64bb5ef3258f2d1af607b3` |
| **relation_9900.pdf** | **32** | 32/32 | `[]` | `[]` | **0** | 0 | 0 | 1,853,739 | `b1f3eab9400fce6cde3bc0b037be5237` |

- deep 카운트: 재물 19,800 deep 15 · 달 12 · 다섯 해 2 · 답 3 · 고정 12 = 44 / 재물 9,900 deep 12(trim) · 달 12 · 다섯 해 2 · 답 1 · 고정 11 = 38 / 인연 19,800 deep 11 · 달 12 · 다섯 해 2 · 답 3 · 고정 10 = 38 / 인연 9,900 deep 8(trim) · 달 12 · 다섯 해 2 · 답 1 · 고정 9 = 32
- 인연 `five_tie` 1 (다섯 해 동점 1줄 유지) · page_errors 0 · console_errors 0 · `/SMask` 2 (쪽당 1)
- 사본 QA PDF(쪽수 같은 4부)와 쪽수·guards 동일. 파일 크기는 서버 글꼴 메트릭 차이로 소폭 다름.

## 990원 손님 화면 — `SCREEN_END_TXT` 까닭 → 이유 (`t990_results.json`)

| 주제 | 쪽 | h2 | 마지막 문장 | 까닭 | 이유 | hold/CTA | 그림 | 넘침 | 오류 |
|---|---:|---|---|---:|---:|---|---:|---|---|
| 재물 | 8 | 돈을 지키는 자리는 아직 남아 있어요 | **방금 본 돈이 새는 이유**, 어디를 막고 어디서 벌지 9,900원에서 바로 이어져요. | **0** | 2 | CTA ON | 2/2 | `[]` | 0 |
| 임신 | 8 | 나를 채워 주는 이야기는 아직 남아 있어요 | **방금 본 지치는 이유**, 무엇으로 마음을 채울지 9,900원에서 바로 이어져요. | **0** | 2 | hold(버튼 숨김) | 2/2 | `[]` | 0 |

- 캡처: `t990/wealth/08.png` · `t990/baby/08.png` · 합본 `990_deep25_iyu_2topics.png` (`full.png` 는 8쪽 전체)
- 실서버 코드(`pdfgen._screen_topic_990` → `screen.html`)로 렌더한 390px 화면.

## 라이브 상태 메모
- `topic_maker_v2.html` `592b5cf6` — `까닭` 0 · deep_v25(16모듈 + layer) 반영.
- `pdfgen.py` `04709d78` — 라이브 `713350a0` 에서 `SCREEN_END_TXT` 재물·임신 `까닭→이유` 2줄만 변경(AM 변환·flow 24·steps 0 등 v7 수정분 유지). 남은 `까닭` 2건은 주석.
- `paljagyeol-checkout` 재시작 active · internal healthz 200 · api healthz 200.
