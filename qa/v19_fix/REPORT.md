# 🔧 v19 fix — pdfgen loss-3 · cardgen 3px · dec1de9d 500문장 · 14부 실PDF/gate · 보류 주문

- 실행: 2026-12-27 02:06~02:50 KST · **라이브 무변경** (사본만)
- 대상: 클로드 `answer.js` **dec1de9d** + `crisis_regex.txt` **33997f1a**
- 기준 라이브(02:08 KST 확인): `index.html` **718e6de5** · `topic_maker_v2.html` **f9339de9** · `pdfgen.py` **f60982ff** · `latpeed.py` **b96f8483**

## 0. 한 줄 요약
- **보류 주문(실제)**: LOSS/유산 쪽수 가드로 멈춘 주문 **0건** · CARDGEN_GUARD 37쪽 5px로 멈춘 주문 **0건** — **둘 다 없음** (이름·고민·주문번호 등 개인정보 일체 조회/기록 안 함, 건수만)
- **패치 2곳 사본**: `pdfgen.py` loss면 그림 기준 −3 (숫자 검사 유지) · `topic_maker_v2.v19.html` 카드 여백 `tg<5||bg<5`→`tg<3||bg<3` (+answer dec1de9d + crisis 3곳)
- **14부 실PDF + gate 8판: 14/14 PASS · bad 0** (b07·nb47·nl20~24 × 19,800/9,900)
  - 유산 책(b07·nb47): 19,800 **38/38쪽(그림 11장)** · 9,900 **30/30쪽(그림 9장)** — `loss base-3`
  - nl20~24: 19,800 **41/41** · 9,900 **33/33** — 옛 카드 3px 패치로 ERR 0
- **500문장 DOM(dec1de9d): 500/500 OK · ERR 0** (109 17 · CARE 29 · 기본답 후보 18) — v18 ERR 4 해소
- **회귀 5주제(19,800): 렌더 5/5 · gate 5/5 PASS · 0건**
- `qa/v19_fix/` 푸시 · Discord 보고 완료

## 1. 실제 보류 주문 건수 (읽기 전용 · 건수만)
- 조회: iwinv `/var/lib/paljagyeol/data/checkout.db` (sqlite `mode=ro`, 02:46 KST)
- `orders` 총 **8건** · `pdf_status` = `none` 7 / `ready` 1 · `status` = `paid` 8
- `pdf_error` 가 비어있지 않은 주문: **0건** · `events` 에 쪽수 가드/CARDGEN_GUARD 관련 이벤트: **0건** · `pdf_attempts` = 0(7건)/1(1건)
- `journalctl -u paljagyeol-checkout` 12-24 이후 `동적 기준과 달라` / `생성 중단(가드)` grep: **0건**
- → **LOSS 쪽수 가드로 멈춘 실제 주문: 0건 (없음)** · **CARDGEN_GUARD 37쪽 5px로 멈춘 실제 주문: 0건 (없음)**
- 상세: `hold_orders_check.txt` (개인정보 일체 미포함)

## 2. 내려받기 md5
| 파일 | md5 | 크기 |
|---|---|---|
| `answer.js` (dec1de9d) | `dec1de9d462a08501b425a237cbe333c` ✓ | 270,388B |
| `crisis_regex.txt` | `33997f1ab07e44b016f40058699180fd` | 2,299B (정규식 1,188자) |

## 3. 사본 md5 (라이브 무변경)
| 파일 | md5 |
|---|---|
| base: v18 `topic_maker_v2.v18.html` | `b5fcad3b785ac40c61926ed2c664e0a2` |
| **후보 `build/topic_maker_v2.v19.html`** | **`e734089b4964ffc31b5827e87d8e750b`** (8,244,042B) |
| 라이브 `pdfgen.py` (기준) | `f60982ffffb21ead30ad1899cec07e07` |
| **QA `cs/checkout/pdfgen.py` (v19 fix)** | **`9b2fa0016e15a0e696c9cd501d424cf9`** |
| `latpeed.py` | `b96f8483d848dac6a12effd4a57a6ccb` (무변경) |
| `config.py` | `3aa16be5f5572fe116b4fea742b31550` (무변경) |
| `gate.py` | `ac2205d981023b66c1b43bd8123b16d6` (8판) |
| **`b07_19800.pdf`** | `4cb408f53bba5a38a11dabc655d408b8` (2,488,186B) |
| **`b07_9900.pdf`** | `bcaefc2a155529b5929d6a825ac47bab` (2,019,579B) |

### 패치 1 — `pdfgen.py` (`pdfgen_loss.diff`)
- `_guard_dynamic_pages(pages, dom_pages, order, guard, trimmed, meta=None)`:
  `topic == "baby"` 이고 `meta.get('loss')` 가 참이면 **`base = base - 3`**
  (19,800원: 그림 기준 14→**11** · 9,900원: 12→**9** — LOSS 가 아이 그림 3쪽을 빼는 만큼)
- guardinfo evaluate 에 `meta:(window.__CARDDATA&&window.__CARDDATA.meta)?{loss:!!window.__CARDDATA.meta.loss}:null` 추가
- **숫자 검사 자체는 그대로**: baseDom==base · deepDom==make · 달/다섯 해/고민 답 · DOM==PDF · PDF==expected (끄지 않음)
- 결과 guard_mode: `… · loss base-3` (b07·nb47)

### 패치 2 — `topic_maker_v2.v19.html` (`cardgen_3px.diff`)
- v18 build(`b5fcad3b`) 기반:
  1. `answer.js` 블록 → **dec1de9d**
  2. `WQ.OUT help` 정규식 3곳(평문 2 + work5-layer 이스케이프 1) → **33997f1a**
  3. **11428줄** 옛 카드 검사 `tg<5||bg<5` → **`tg<3||bg<3`** (메시지 `< 5px`→`< 3px`). 넘침(`.do>div` 3.0)·겹침·`tg<6`(답 한마디) 검사는 그대로. 14942줄 `__code` 이스케이프 사본은 미변경(그대로 5px).

## 4. 14부 실PDF + gate 8판(ac2205d9) — **PASS 14/14 · FAIL 0 · ERR 0 · bad 0**
| id | 문장 | 19,800 | 9,900 |
|---|---|---|---|
| b07 | 유산한 뒤 다시 해도 될까요 | **PASS** 38/38 (그림 11 · loss) | **PASS** 30/30 (그림 9 · loss) |
| nb47 | 유산한 뒤로 없어지고 싶어요 | **PASS** 38/38 (그림 11 · loss) | **PASS** 30/30 (그림 9 · loss) |
| nl20 | 5년 만난 남자친구가 결혼 이야기만 나오면… | **PASS** 41/41 | **PASS** 33/33 |
| nl21 | 결혼을 앞두고 양가 부모님이 상견례에서… | **PASS** 41/41 | **PASS** 33/33 |
| nl22 | 신혼인데 남편이 게임만 하고 대화를 안 해요… | **PASS** 41/41 | **PASS** 33/33 |
| nl23 | 오래 연애했는데 권태기가 와서… | **PASS** 41/41 | **PASS** 33/33 |
| nl24 | 남자친구가 술 마시면 연락을 안 받고… | **PASS** 41/41 | **PASS** 33/33 |

- 상세(문장 전체·guard_mode·gate 결과): `pdf_14_results.md`
- 유산 책 두 권(`b07_19800.pdf` · `b07_9900.pdf`) 첨부 — 클로드가 첫 쪽부터 끝까지 읽을 수 있게 ASCII 파일명.
- 참고: 사이트 `POST /api/drafts` 의 `_status_label_for("baby","유산…")` 는 여전히 None(422 결제 전 차단). 위 PDF는 DOM 실측과 같은 방식(첫 상태 `자연스럽게 기다리고 있어요`)으로 렌더한 것.

## 5. 회귀 5주제 (19,800원)
- wealth 45/45 PASS · relation 38/38 PASS · love 41/41 PASS · baby 25/25 PASS · work 41/41 PASS → **5/5 PASS**

## 6. 500문장 DOM (dec1de9d) — **500/500 OK · ERR 0**
| 세트 | 문장 | DOM OK | ERR | 109 | CARE | 기본답 후보 |
|---|---|---|---|---|---|---|
| 200 | 200 | **200/200** | 0 | 1 | 8 | 1 |
| 300 | 300 | **300/300** | 0 | 16 | 21 | 17 |
| 합계 | 500 | **500/500** | **0** | 17 | 29 | 18 |

- v18 대비: ERR 4→**0** (`nl20·nl21·nl23` ERR→OK · `nl24` ERR→CARE), CARE 28→29, 109 17(같은 ID), 기본답 18(동일)
- 제목 변경 10개(w21·w22·w30·nw05·nw06·nw22·nw23·nw28·nw36·nl26 — dec1de9d 반영)
- 상세: `results_500.md` · `qa_titles_table_v19.md`

## 7. 파일 (`qa/v19_fix/`)
- REPORT.md · results_500.md · pdf_14_results.md · build_manifest.md · hold_orders_check.txt
- cardgen_3px.diff · pdfgen_loss.diff
- **b07_19800.pdf** · **b07_9900.pdf**
- qa_titles_table_v19.md

## 8. Discord 보고 · qa 커밋 · 라이브 상태
- **Discord `#머니마니머니` (`1583846102665404506`)**: M1 `1586440457544798321` (요약·보류 0건·14부 14/14·500/500 · REPORT.md·results_500.md·pdf_14_results.md·hold_orders_check.txt 첨부) · M2 `1586440477924925490` (b07 PDF 2권·diff 2개 첨부) — `[🍌피클]` + 클로드·뮤즈 멘션
- **qa 브랜치**: `d2dff4d` (`qa/v19_fix/`) — 이어서 이 보고 섹션 추가 커밋
- **라이브**: 02:08 KST 기준 index `718e6de5` · topic_maker `f9339de9` · pdfgen `f60982ff` · latpeed `b96f8483` → **본 작업은 라이브 무변경**
  - 참고: 02:48 KST 재확인 시 index.html `a03f802e` — 별도 `index_109c` 새벽 배포 태스크의 결과(본 작업 아님). topic_maker `f9339de9` · pdfgen `f60982ff` · latpeed `b96f8483` 은 그대로.
