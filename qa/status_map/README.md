# `qa/status_map/` — status_map v3 사본 (유산·출산 보류 · 배란 · 약속 · 헤어질까/이혼할까) · 2026-12-26

> **라이브 무변경.** 검수·합격 + 형준님 승인 후에만 반영합니다.
> 이력: v1 라이브 배포(20:41 · `latpeed.py ceb73661`) → v2 사본(qa 커밋 `930f5bf` · `latpeed.py da9dff98`) → **v3 사본(이 커밋 · `latpeed.py 129b9999`)**
> v2 시절 문서(v2 4부 PDF 로그 등)는 qa 커밋 `930f5bf` 의 `qa/status_map/` 에 그대로 남아 있다.

## 1. 클로드 `1586359053330677831` 지적 5건 → v3 사본

| # | 지적 | v3 처리 |
|---|---|---|
| 1 | 임신: 「임신했다가 유산했어요」「임신 중단」「아이를 보냈어요」 → 「지금 임신 중이에요」 책이 나감. `유산\|계류\|사산\|중단\|잃\|보냈` 은 맨 앞에서 보류와 알림 | `_STATUS_HOLD_RULES["baby"]` 맨 앞 · `_status_label_for()` 맨 앞에서 **None** → `BABY_STATUS_HOLD_LOSS` → 웹훅 **422** → `notify_unprocessable()` → 운영자 알림(`extra.statusHold=true`). 알림 힌트 「임신 중으로 바꿔 보내지 말 것」. 주문 0건·개인정보 0 |
| 2 | 임신: 「출산했어요」「출산한 지 두 달」 → 임신 중이 아님. 보류 | `출산했\|출산한 지\|애 낳았` → 맨 앞에서 **None** → `BABY_STATUS_HOLD_BIRTH` (같은 알림 경로) |
| 3 | 임신: `배란` → 시험관이 아니라 「자연스럽게 기다리고 있어요」 | 시험관 규칙에서 `배란` 제거 · 자연 기다림 규칙에 `배란` 추가 (`배란 유도 주사` 는 `주사` 로 시험관 유지) |
| 4 | 연애: `약속` 한 낱말 제거 (「약속을 자꾸 어겨요」가 결혼 앞으로 감) | 결혼 앞 규칙에서 `약속` 제거 · `결혼 …약속` 만 남김 → 「약속을 자꾸 어겨요」는 **None(발송 보류 · LOVE_STATUS_UNRECOGNIZED)** |
| 5 | 연애: 「헤어질까 고민」 → 연애 중, 「이혼할까 고민」 → 기혼 (아직 안 헤어진 분) | love 규칙 맨 앞 0-a~0-d 신설: 이별 표지(전 남친·재회·헤어졌·이혼했…) → 이별 · `이혼할까\|이혼할지` → 기혼 · 배우자+`헤어질까` → 기혼 · `헤어질까\|헤어질지` → 연애 중 |

## 2. 파일 목록

| 경로 | 내용 |
|---|---|
| `status_mapping_table_28.md` | 사이트 QST **28라벨 전수표** + 기타 키워드 규칙 v3 + 보류 코드 + v2→v3 변경 요약 |
| `six_sentences_test.md` | **v3 신규 9문장 + 기존 6문장** 실서버 실측 표 · v1/v2/v3 대조 · 오탐 방지 변형 |
| `pdf_check_v3.md` | 가상 인물 **PDF 3부**(연애 중 · 기혼 · 자연 기다림) 표지·4번째 목차 확인 로그 |
| `diff/latpeed.py.v2_to_v3.diff` | **v2 → v3** 바뀐 줄 (이번 변경) |
| `diff/latpeed.py.diff` | 라이브 v1(20:41) → v3 |
| `diff/latpeed.py.from_original.diff` | 원본(84761890) → v3 |
| `diff/config.py.diff` · `diff/db.py.diff` | 원본 → v1 그대로 (**v3 추가 변경 0**) |
| `patched/latpeed.py` · `patched/config.py` · `patched/db.py` | 반영 대기 사본 3파일 (md5 아래) |
| `pdf/status_map_v3_{dating_윤서아,married_김다온,baby_natural_한지우}_19800.pdf` | 실제 PDF 3부 (라이브 생성기 `f9339de9` 렌더) |
| `captures/status_map_v3_<key>_p01_cover.png` · `_p02_toc.png` · `_p06_p06.png` | 3부 × 표지/목차/6쪽 캡처 |
| `txt/status_map_v3_<key>.txt` | 3부 페이지별 텍스트 추출 |
| `logs/local_tests.log` · `logs/test_results_v3.json` | 로컬 단위 전수 **228/228 통과 · 0 실패** |
| `logs/server_v3_run.log` · `logs/smv3_results.json` | 실서버 읽기 전용 검증 + PDF 3부 결과 원본 |
| `scripts/` | `fetch_live.py` · `build_patch.py` · `run_tests.py` · `srv_status_map_v3.py` · `run_server_check.py` · `build_captures.py` · `build_docs.py` |

## 3. md5 · 기준 상태

| 파일 | 라이브 현재 | 사본 v3 | 비고 |
|---|---|---|---|
| `latpeed.py` | `ceb73661efc11b405d47d2da74a03f71` (20:41 v1) | `129b9999f6d557530f92feb6c896933c` | **사본만** — 라이브 무변경 |
| `config.py` | `3aa16be5f5572fe116b4fea742b31550` | 같은 값 (변경 0) | v1 반영분 그대로 |
| `db.py` | `b3d9b8020f55f9be84c1907a31e73a25` | 같은 값 (변경 0) | v1 반영분 그대로 |
| `topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` | — | 렌더에 사용만 |
| `index.html` | `737d672d443228020aad9b1f5feb32ce` | — | QST 28라벨 소스 |
| `pdfgen.py` | `f60982ffffb21ead30ad1899cec07e07` | — | 렌더에 사용만 |
| `app.py` | `39418ff98272871d1be7f9305e7d488a` | — | 무변경 |

## 4. 실측 요약 (전부 실서버 `/opt/paljagyeol/venv` · 패치 v3 모듈)

- **28라벨 전수**: 비기타 23/23 `#sta` 실옵션 일치(`#sta` 옵션 == config statuses 5/5 주제) · 기타 5 = None(보류). v2 와 같음.
- **시험 15문장(기존 6 + 신규 9)** 전부 기대대로:

| 문장 | 주제 | v3 결과 | 판정 |
|---|---|---|---|
| 「임신했다가 유산했어요」 | baby | **None** | 발송 보류(PermanentError 422) · `BABY_STATUS_HOLD_LOSS` |
| 「임신 중단」 | baby | **None** | 발송 보류(PermanentError 422) · `BABY_STATUS_HOLD_LOSS` |
| 「아이를 보냈어요」 | baby | **None** | 발송 보류(PermanentError 422) · `BABY_STATUS_HOLD_LOSS` |
| 「출산했어요」 | baby | **None** | 발송 보류(PermanentError 422) · `BABY_STATUS_HOLD_BIRTH` |
| 「출산한 지 두 달」 | baby | **None** | 발송 보류(PermanentError 422) · `BABY_STATUS_HOLD_BIRTH` |
| 「배란일」 | baby | 자연스럽게 기다리고 있어요 | 발송 대기(주문 생성) |
| 「약속을 자꾸 어겨요」 | love | **None** | 발송 보류(PermanentError 422) · `LOVE_STATUS_UNRECOGNIZED` |
| 「헤어질까 고민이에요」 | love | 연애 중이에요 | 발송 대기(주문 생성) |
| 「이혼할까 고민이에요」 | love | 기혼이에요 | 발송 대기(주문 생성) |
| 「남편과 헤어졌어요」 | love | 헤어진 사람이 생각나요 | 발송 대기(주문 생성) |
| 「곧 결혼해요」 | love | 결혼을 앞두고 있어요 | 발송 대기(주문 생성) |
| 「썸 타는 중」 | love | 썸이 있어요 | 발송 대기(주문 생성) |
| 「첫째가 있고 둘째 생각 중」 | baby | 자연스럽게 기다리고 있어요 | 발송 대기(주문 생성) |
| 「육아휴직 중」 | work | 쉬면서 방향을 찾고 있어요 | 발송 대기(주문 생성) |
| 「그냥 궁금해서요」 | love | **None** | 발송 보류(PermanentError 422) · `LOVE_STATUS_UNRECOGNIZED` |

- **PDF 3부** (19,800원 · 41쪽 · over 0 · phone_danger 0 · /Luminosity 0 · page_errors 0):
  - **연애 중** 윤서아 → `연애 중이에요`(#sta 2): 표지 「**연애 이야기**」 · 04 「**내게 편한 사람의 분위기**」(6쪽) · 06 「둘이 가 보면 좋은 곳」
  - **기혼** 김다온 → `기혼이에요`(#sta 5): 표지 「**부부 이야기**」 · 04 「**우리 둘의 분위기**」(6쪽)
  - **자연 기다림** 한지우 → `자연스럽게 기다리고 있어요`(#sta 0): 표지 「**아이 이야기**」 · 04 「**아이와 나 사이**」(6쪽)

## 5. 반영 순서 (합격 + 형준님 승인 후)

1. `/opt/paljagyeol/checkout-server/checkout/latpeed.py` 한 파일만 교체 (config·db 변경 0) — 백업 후 `ceb73661… → 129b9999…`
2. `python3 -m py_compile` → `systemctl restart paljagyeol-checkout` → healthz·기동 로그·md5 확인
3. 실서버 15문장·보류(422)·운영자 알림 실측
4. 롤백: 백업 `latpeed.py` 복원 + restart
