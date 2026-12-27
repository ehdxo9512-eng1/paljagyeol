# qa/v24_biz — 2026-12-27 09:36 디스코드 작업 2건 (라이브 무변경)

## 1) 2027 신년 결 번역용 글 전수 추출 + 사람 얼굴 그림 장수 (`newyear_extract/`)
- `newyear_extract/NEWYEAR_EXTRACT_REPORT.md` — 요약 보고서 (기준 라이브 md5 · 개수 · 검증 · **얼굴 그림 0장(PDF)** 결론)
- `newyear_extract/newyear_strings.json` — **ID 1,276개 · 고유 문구 1,162개** 전수 사전
- `newyear_extract/newyear_free_pdf_strings.md` — JA/EN 바로 착수용(무료+PDF+공용 UI 251 ID, i18n_v3 기존 번역 27개 표시)
- `newyear_extract/newyear_strings.md` — 전체 ID 목록
- `newyear_extract/rendered/` — 라이브 index 사본 Playwright 렌더(무료/유료 390 스크린샷·DOM), 신년 PDF 3쪽 렌더·쪽별 PNG, 아이콘

## 2) v24 통합 검증 (`v24_free_answer/`)
- `v24_free_answer/REPORT_v24.md` — 요약 보고서 (첨부 md5 · 사본 diff · 41쪽 · gate PASS)
- `v24_free_answer/answer_v24.js` (md5 **99b12f29b88fa0fda73d727f1a696e93** ✓) · `free_answer_v2.json` (md5 3c05dc199ce3a52cf683f68612d28881) · `free_answer_v1.json`(대조)
- `v24_free_answer/build.json` — `topic_maker_v2.v24.html` md5 **6c238e3fd8a6f08e946ac49bcaa78930** (base 2d7b0c1e · answer.js 블록만 교체 · 블록 밖 0바이트)
- `v24_free_answer/answer_v22_vs_v24.diff` — answer.js 변경(554줄 TIP · 규칙 1 변경 + 4 추가)
- `v24_free_answer/v24_work_19800_biz.pdf` — 사업(work) 19,800원 1권 41쪽 (md5 2a5b932c4c05fbf937778fab69a75c8c)
- `v24_free_answer/v24_work_19800_biz_p37.png` · `_p38.png` · `_p39.png` — 37~39쪽 캡처(새 사업 답 3개) · `_p1.png` 표지
- `v24_free_answer/v24_work_19800_biz.gate.json` — gate.py 8판 PASS (exit 0 · bad 0)

기준 라이브(09:38:54 KST 실측): index `a03f802e` · topic_maker `2d7b0c1e` · pdfgen `9b2fa001` · latpeed `35052c46` — **라이브 무변경**.
