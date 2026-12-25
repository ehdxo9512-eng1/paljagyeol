# ny2990 v11 라이브 배포 (2026-12-25 21:47 KST)

- live https://paljagyeol.com/ **md5 `ada4b7e758a17e6ee421211f6843da6f`** (1,010,531B) · HTTP 200
- pages-repo main **`3d87c90`** (before `95772a3` v7) · `/var/www/paljagyeol/index.html` · `/opt/paljagyeol/pages-repo/index.html` 둘 다 같은 md5
- diff 요약 (v7 → v11): 좋은 날 3일(/좋은 날 3일 2곳, /좋은 날 세 번 0) · 네 계절·날짜 근거(.ny-dd) · 비켜 갈 날 버릇 1줄 · 배지 가격 삭제(ny-chip 「2027 신년 결」) · 흐린 줄 3×4 축소 · 좋은 날 한 줄 근거 · from990·도시 검색칸 2줄 분리(위 13px 안내 + placeholder 「예: 뉴욕, 파리」)·통신판매업 제2026-용인기흥-02112호·상처도 줘요·까닭 0 유지
- 서버 드라이런 6/6 PASS (`dryrun_v11_6cases.json`): 기대 `{two:2, why:6, steps:0, rows:12, flow:24, bad:false}` · `좋은 날 3일` true · `좋은 날 세 번` false · `상처도 줘요` true · `가시도` false · `까닭` 0 · `.ny-dd` 6 · 시각 6케이스(00:30→오전 12:30 · 08:05→오전 8:05 · 09:20→오전 9:20 · 12:00→오후 12:00 · 13:50→오후 1:50 · 빈 시각)
- 라이브 360px 실측 (`live_capture_metrics.json`): 무료 — chip `2027 신년 결` · `2,990원` 맨 아래 단추 1곳 · 흐림 104px · `좋은 날 3일` 1 · `상처도 줘요` true · `까닭` 0 · 가로 넘침 0 · JS 오류 0 / 결제 후 — rows 12 · flow 24 · steps 0 · why 6 · two 2 · `.ny-dd` 6 · `이달의 좋은 날 3일` · 그림 2장(810px) 로드 · 가로 넘침 0 · JS/콘솔 오류 0
- 캡처: `ny_free_live_360.png` (360×2230) · `paid_live_360_part1.png`
