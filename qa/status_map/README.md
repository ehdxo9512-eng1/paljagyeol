# `qa/status_map/` — status_map v2 사본 (기타 미인식 보류 · 충돌 우선순위) · 2026-12-26

> **라이브 무변경.** 검수·합격 + 형준님 승인 후에만 반영합니다.
> 이전 v1 배포 승인 근거: **형준님 2026-12-26 20:17 KST `[#28644]` "다 고쳐 다!!!!"** (20:41 KST 3파일 배포 완료 — `latpeed.py ceb73661…` · `config.py 3aa16be5…` · `db.py b3d9b802…`)

## 1. 클로드·뮤즈 지적 2건 → v2 사본

| # | 지적 | v2 처리 |
|---|---|---|
| 1 | 「기타」에서 아는 말을 못 찾으면 기본 첫 상태로 보내던 것 → **발송 보류 + 즉시 알림** | `_status_label_for()` 가 키워드를 못 찾으면 **`None`**. `_order_from_draft()`·`normalize()` 가 love·wealth·relation 에서도 None 이면 `PermanentError(<TOPIC>_STATUS_UNRECOGNIZED)` → 웹훅 **422** → `notify_unprocessable()` → `alerts.notify_operator()` (로그 WARNING + `OPERATOR_ALERT_WEBHOOK` **디스코드 운영알림**). 주문 생성 전에 멈춰 DB 주문 0건. 알림에 고객 문장·개인정보 없음(`상태 확인 필요(발송 보류): <코드> — …`, `extra.statusHold=true`). |
| 2 | 키워드 충돌 우선순위 **이별 > 결혼 앞 > 기혼 > 연애 중** | love `기타` 규칙을 이 순서로 재배열(그 뒤 썸). `기타 · 남편과 헤어졌어요` → **헤어진 사람이 생각나요** (v1 은 기혼이에요). 결혼 앞 규칙은 `결혼 생활·결혼한` 을 먹지 않도록 한정, 기혼 규칙에 `결혼한/했`·`아이 아빠/엄마` 추가, 이별에 `이혼` 추가. |

부수 정리: baby `첫째|둘째|터울` → 자연스럽게 기다리고 있어요 추가(「첫째가 있고 둘째 생각 중」) · wealth `휴직` → 직장에서 월급 받아요(사이트 라벨 `휴직 중이에요` 와 같은 상태) · `_STATUS_ETC_DEFAULT` 삭제.

## 2. 파일 목록

| 경로 | 내용 |
|---|---|
| `status_mapping_table_28.md` | 사이트 QST **28라벨 전수표** (v1 → v2 · `#sta` 실옵션 대조 · 기타 키워드 규칙 · 미인식 보류 코드/알림) |
| `six_sentences_test.md` | 클로드 시험 **6문장** 결과 표 + 5주제 매트릭스 + 충돌 우선순위 실측 |
| `pdf_4books_check.md` | 가상 인물 **PDF 4부**(기혼 · 이별 · 구직 중 · 내 일을 해요) 표지·4번째 목차 확인 로그 |
| `diff/latpeed.py.diff` | **v1 → v2** 바뀐 줄 (실제 이번 변경) |
| `diff/latpeed.py.from_original.diff` | 원본(84761890) → v2 전체 (v1+v2) |
| `diff/config.py.diff` · `diff/db.py.diff` | 원본 → v1/v2 (config `기혼이에요` 6종 복원 · db `status_note` 컬럼). **v2 에서 추가 변경 0** |
| `patched/latpeed.py` · `patched/config.py` · `patched/db.py` | 반영 대기 사본 3파일 (md5 아래) |
| `pdf/status_map_v2_{married_kimdaon,breakup_iharam,jobseeking_parkseoyul,mywork_choihangyeol}_19800.pdf` | 실제 PDF 4부 (라이브 생성기 `f9339de9` 렌더) |
| `captures/status_map_v2_<key>_p01_cover.png` · `_p02_toc.png` · `_p06_p06.png` | 4부 × 표지/목차/6쪽 캡처 |
| `txt/status_map_v2_<key>.txt` | 4부 페이지별 텍스트 추출 |
| `logs/local_tests.log` · `logs/test_results_v2.json` | 로컬 단위 전수 **141/141 통과 · 0 실패** |
| `logs/server_v2_run.log` · `logs/smv2_results.json` | 실서버 읽기 전용 검증 + PDF 4부 결과 원본 |
| `scripts/` | `build_patch.py` · `run_tests.py` · `srv_status_map_v2.py` · `run_server_check.py` · `build_docs.py` |

## 3. md5 · 기준 상태

| 파일 | 라이브 현재 | 사본 v2 | 비고 |
|---|---|---|---|
| `latpeed.py` | `ceb73661efc11b405d47d2da74a03f71` (20:41 v1) | `da9dff98fc24ad5267b74eaa9338184e` | **사본만** — 라이브 무변경 |
| `config.py` | `3aa16be5f5572fe116b4fea742b31550` | 같은 값 (변경 0) | v1 반영분 그대로 |
| `db.py` | `b3d9b8020f55f9be84c1907a31e73a25` | 같은 값 (변경 0) | v1 반영분 그대로 |
| `topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` | — | 렌더에 사용만 |
| `index.html` | `737d672d443228020aad9b1f5feb32ce` | — | QST 28라벨 소스 |
| `pdfgen.py` | `f60982ffffb21ead30ad1899cec07e07` | — | 렌더에 사용만 |
| `app.py` | `39418ff98272871d1be7f9305e7d488a` | — | 무변경 |

## 4. 실측 요약 (전부 실서버 `/opt/paljagyeol/venv` · 패치 v2 모듈)

- **28라벨 전수**: 라이브 `index.html` QST 라벨 28개(비기타 23 + 기타 5) 전부 → `#sta` 실옵션(`#sta 옵션 == config statuses` 5/5 주제)에 들어감. 불일치 **0**. 기타(문장 없음) 5개는 `None`(보류).
- **시험 6문장**:

| 문장 | 주제 | 사이트가 보내는 값 | v2 결과 | 판정 | v1(라이브) 결과 |
|---|---|---|---|---|---|
| 「남편과 헤어졌어요」 | love | `기타 · 남편과 헤어졌어요` | 헤어진 사람이 생각나요 | 발송 | 기혼이에요 ❌ |
| 「곧 결혼해요」 | love | `기타 · 곧 결혼해요` | 결혼을 앞두고 있어요 | 발송 | 결혼을 앞두고 있어요 |
| 「썸 타는 중」 | love | `기타 · 썸 타는 중` | 썸이 있어요 | 발송 | 썸이 있어요 |
| 「첫째가 있고 둘째 생각 중」 | baby | `첫째가 있고 둘째 생각 중` | 자연스럽게 기다리고 있어요 | 발송 | 자연스럽게 기다리고 있어요 |
| 「육아휴직 중」 | work | `기타 · 육아휴직 중` | 쉬면서 방향을 찾고 있어요 | 발송 | 쉬면서 방향을 찾고 있어요 |
| 「그냥 궁금해서요」 | love | `기타 · 그냥 궁금해서요` | **None → `LOVE_STATUS_UNRECOGNIZED`** | **발송 보류(422) + 운영자 알림** | 지금은 혼자예요 ❌ |

- **PDF 4부** (19,800원 · 41~44쪽 · over 0 · phone_danger 0 · /Luminosity 0 · page_errors 0):
  - **기혼** 김다온 → `기혼이에요`(#sta 5): 표지 「**부부 이야기**」·「두 사람의 때와 마음을」 · 4번째 목차 「**우리 둘의 분위기**」(6쪽, 6쪽 그림 제목 일치)
  - **이별** 이하람 → `헤어진 사람이 생각나요`(#sta 4): 표지 「**사랑 이야기**」·「인연의 때와 사람을」 · 4번째 목차 「**내게 편한 사람의 분위기**」(6쪽) · 6번째 목차 「**마음을 쉬게 할 곳**」(8쪽, breakup 전용)
  - **구직 중** 박서율 → `학생·취업 준비 중이에요`(#sta 3): 표지 「**재물 이야기**」 · 4번째 목차 「**돈의 별**」(6쪽) · 44쪽
  - **내 일을 해요** 최한결 → `사업·가게를 해요`(#sta 1): 표지 「**재물 이야기**」 · 4번째 목차 「**돈의 별**」(6쪽) · 43쪽
  - ⚠️ 재물 두 부는 표지·4번째 목차가 **상태별로 갈리지 않음** — 라이브 `topic_maker_v2.html` wealth 갈래는 `#sta` 값을 본문에 읽지 않음(실측: `$('sta')` 사용은 love·work·baby·relation 4갈래에만 있음). 상태 라벨은 #sta 3번/1번에 정확히 선택됐고, wealth 는 선택 상태가 결과물에 영향을 주지 않는 구조(즉 다른 상태의 책이 나갈 위험 없음). love 기혼·이별은 실제로 책이 상태에 맞게 갈림.

## 5. 반영 순서 (합격 + 형준님 승인 후)

1. `/opt/paljagyeol/checkout-server/checkout/latpeed.py` 한 파일만 교체 (config·db 변경 0) — 백업 후 `ceb73661… → da9dff98…`
2. `python3 -m py_compile` → `systemctl restart paljagyeol-checkout` → healthz·기동 로그·md5 확인
3. 실서버 6문장·미인식 보류(422)·운영자 알림 실측
4. 롤백: 백업 `latpeed.py` 복원 + restart
