# work_9900_fixed_28p.pdf — 일·이직 9,900원 28쪽 새 카드형 (2026-12-25)

`flat1_12pdfs/work_9900.pdf`(30쪽)는 **로컬 사본 렌더에서 생긴 경합(race)** 으로 옛 v2 33쪽 DOM에 trim이 먼저 돌아 나온 30쪽 옛 모양입니다.
라이브 서버는 정상이며, **서버 라이브 경로 그대로**(`topic_maker_v2.html` `ef0191e9` + `pdfgen.py` `82a10f32`)로 work 9,900원 한지윤(1992-08-14 09:20 서울 여 · 내 일을 시작하고 싶어요) 주문을 렌더해 28쪽 새 카드형을 확인한 파일입니다.

- 렌더: iwinv 서버 `/opt/paljagyeol/venv/bin/python` → `checkout.pdfgen.render_topic` → `/tmp/probe_hj2/work_9900_hj_srv.pdf` (라이브 파일 무변경·읽기만)
- **28쪽** · 4,033,528 bytes · md5 `568ca8881b35964d20cd41959ec8a412` · title `한지윤님의 일 이야기 · 팔자결` · Author `팔자결`
- `phone_chk.py`: **위험 0** (깨끗함) · 사진(평면화) 쪽 `[1, 6, 10, 28]`
- 11:20 통과본 `open-work-baby-2026-12-25/cand_pdfs/work_9900_p5.pdf`(28쪽)와 같은 쪽 구성: 목차 · 한눈에 보는 나 · 나에게 맞는 일 · 답답한 자리와 함께할 사람 · 내가 빛나는 자리 · 방위 지도 · 좋은 날 · 열두 달 흐름 2쪽 + 12개월 · 다섯 해 3쪽 · 내 질문 1 · 용어 풀이 · 끝
- **원인**: work5 카드 재빌드가 `<script id="work5-layer">`의 `window.__workApply = function(){ ... setTimeout(..., 40) }`로 미뤄지는데, 로컬(느린) 환경에서는 `#mk` 핸들러가 `#pr`을 먼저 켜서 `render_topic`의 `TRIM_9900_JS`가 카드 재빌드 전 v2 DOM(33쪽)에 돌았습니다(removed 3 → 30쪽). 서버에서는 40ms 안에 카드 빌드(38쪽)가 끝나 trim removed 10 → 28쪽.
- **보강(로컬 사본 검증)**: `pdfgen.render_topic`에 work일 때 `#strip > .pg` 수 == `window.__CARDMD_PAGES` 가 될 때까지 기다리는 6줄을 추가 → 로컬에서 3/3 30쪽이던 렌더가 28쪽(서준혁 9900도 28쪽 · 서준혁 19,800원은 40쪽 유지), `phone_chk` 위험 0, 평면화 쪽 `[1, 6, 10, 28]`.
