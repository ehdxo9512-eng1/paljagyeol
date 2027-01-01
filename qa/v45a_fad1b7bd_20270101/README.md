# v45a(`fad1b7bd`) 틀린 글 수정 격리 검수 자료 안내

- `v45a_diff_390.png` — 라이브 v45(`0ccccb4d`) ↔ v45a(`fad1b7bd`) 390×844 실캡처 비교 (4행: 연애 캡션 9,900 / 재물 제목 / 인연 제목 / 신년 버튼·꼬리말 2027)
- `RESULT.md` — 전체 결과·수치·diff·증적 경로
- `evidence/diff_live_vs_v45a.patch` — 양쪽 8,695줄 전수 diff (5줄, 표시 문구 4곳)
- `evidence/qa_v45a_{w390,w320,d1536,ny,login}.json` — 43케이스 1,582 checks 전수 결과
- `evidence/before_v45a.json` — 라이브 v45 기준값 (레이아웃 높이·제목·캡션 비교용)
- `shots/` — 원본 QA 캡처 10장 (390/320/1536 × love none/ready/used · wealth/relation/baby0/baby3 · newyear)
- `qa_v45a.py` · `probe_strip.py` · `build_compare_v45a.py` — 검수·프로브·비교 캡처 스크립트
