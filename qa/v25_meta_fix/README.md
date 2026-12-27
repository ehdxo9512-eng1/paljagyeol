# qa/v25_meta_fix — 2026-12-27 10:03 KST 클로드 `answer_v25.js` (메타 문장 4개 교체) · 래피드 `?draft=` 990원 시험 링크 준비 (라이브 무변경)

- `REPORT_v25.md` — 요약 보고서 (v25 사본 diff·4문장 확인·41쪽 gate PASS / 래피드 `?draft=` 파라미터·웹훅 customParams 저장 위치 조사)
- `answer_v25.js` — Discord 메시지 `1586550094872842503` 첨부, md5 **`b0fcfabbce4b58f5047994e1bf46e79a`** ✓ (280,932B · 564줄)
- `answer_v24_vs_v25.diff` — answer.js 변경 8줄 (메타 문장 4곳만)
- `build.json` — `topic_maker_v2.v25.html` md5 **`048fff397aa63f2fabd314b1431ab90e`** (base v24 `6c238e3f` · answer.js 블록만 교체 · 블록 밖 0바이트)
- `verify_v25.json` — 4문장 소스/렌더 확인 (v24 PDF → v25 PDF: 옛 문장 2종 0, 새 문장 출력 확인 · 바뀐 쪽 p38·p39만)
- `v25_work_19800_biz.pdf` — 사업(work) 19,800원 1권 41쪽 (md5 `83ac6fb1ab6e624f3e2d56bdf4ad45fe`) · `_p1.png` `_p38.png` `_p39.png`
- `v25_work_19800_biz.gate.json` — gate.py 8판 PASS (exit 0 · bad 0)
- `v25_when_check.pdf` · `.rec.json` — 「좋은 때는 앞의 고민과 같은 달이에요」 출력 확인용 렌더 (41쪽)

라이브 무변경 · DB 쓰기 0 · 결제 0 · 메일 0. 서버 조사는 읽기 전용(파일 읽기·DB mode=ro·dry_run=1 → 카운트 9|59|9 동일).
