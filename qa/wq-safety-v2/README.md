# WQ 안전 보강 v2 (`index_wq_safety_v2.diff`) — 라이브 반영 완료 (2026-12-29)

- 클로드 `index_wq_safety_v2.diff` (Discord `1587369943920541736` · md5 `0bb3e23d8489b6cb6913afb333a4bec6` · 3,090 bytes)
- 라이브 `index.html` `59c22f22…` (1,123,665B)에 적용 → **`27aad55b32b5646d9ba8a17d881b8a7e`** (1,125,764B)
- 승인: 형준님 2026-12-29 16:22:25 KST 「① 클로드·뮤즈 검수 통과 즉시 라이브 반영」 · 뮤즈 배포 확인
- 라이브 배포: **2026-12-29 16:42:09 KST** · iwinv `/var/www/paljagyeol/index.html` + `/opt/paljagyeol/pages-repo/index.html` 2경로 교체 · 백업 `/var/backups/paljagyeol/pre-wq-safety-v2-20261229/`
- GitHub `main` 정적 미러: index.html `59c22f22` → `27aad55b`

## 무엇이 바뀌나 (v1 → v2)

- v1 시험본은 유산(loss)까지 3범주를 막았지만, **v2 는 라이브 사이트에서 힘든 마음(help) · 폭력(harm) 2범주만** 멈춘다.
  - 사이트에는 임신·아기 책이 있고 「아이를 보낸 뒤」 답이 따로 있어, 유산·아이를 잃은 일은 그 따뜻한 답으로 지나간다(결제 창 차단 안 됨).
  - 스토어(`smartstore.py v6.1`)는 임신·아기 책 미판매이므로 3범주 help·harm·loss 유지.
- `X_LOSS` 규칙 삭제 · `X_SAY` 에서 loss 제거 · `STOP={help:1,harm:1}` 은 라이브 그대로.
- 폭력 안내(`X_SAY.harm`)에 **아이 학교 전화 117** 포함: 112 · 여성긴급전화 1366 · 아이 학교 117 · 고용노동부 1350.
- `xstop(t,r)`: `HELP2`→help · read0 out `help`→help · out `harm` 또는 `HARM2`→harm · 그 밖은 통과.
- HELP2·HARM2 정규식은 `wq_stop_extra_v2.py` 와 같은 규칙(JS 호환 위해 lookbehind 2곳을 `(^|[^…])` 로 옮김).

## 검증 (390×844 · Playwright Chromium)

- 사전 검증(로컬 `index_wq_safety_v2.html` · `verify_index_wq_safety_v2.py` → `verify_index_wq_safety_v2_result.json`) — **all_ok: true**
  - 차단 3: 「뛰어내리고 싶어요」「뛰어내렸으면」→help · 「남친이 목을 졸랐어요」→harm. `#xwn` `class="out"` · 잘림 0 (`scrollW 346/346`, `scrollH 63/63`) · 겹침 0 (`#xw`·`.hchint`·`#xq`·버튼) · 가로 넘침 0 (`docW 390/390`) · `#q1` 비움 확인.
  - 유산 3:「아이를 보낸 뒤」「아이를 잃었어요」「유산했어요」→ 차단 없음(따뜻한 답 "마음이 많이 아프셨겠어요. 천천히 읽어 주세요.").
  - 통과 4:「좋아 죽겠어요」「회사 때려치우고 싶어요」「유산 상속」「경제 위기라 돈이 걱정돼요」→ 차단 없음.
  - 결제 창(`#pjdAsk`): 차단 3 → `#pjaGo` 비활성 + 빨간 안내 + 클릭해도 POST 0 · 유산 3·통과 4 → `#pjaGo` 활성.
  - JS `xstop` ↔ Python `wq_stop_extra.stop_kind` 동치(42문장 불일치 0; loss 는 사이트 설계상 통과).
  - pageerror 0 · 실제 console error 0 (로컬 file:// 리소스 없음/분석 fetch만 별도).
- 라이브 스모크(배포 후 `https://paljagyeol.com/?qa=1` · `smoke_live_wq2.py` → `smoke_live_wq2_result.json`) — **all_ok: true**
  - HTTP 200 · body md5 `27aad55b…` · `X_HELP`/`X_HARM` 있고 `X_LOSS` 없음.
  - 390×844 `#xwn` 차단 3 기하 깨끗 · 유산 3·통과 4 차단 없음 · pageerror 0 · console error 0 · POST 요청 0.
- 캡처: `live_390x844_block_help.png` · `live_390x844_block_harm.png` (배포 후 라이브) · `v2_390x844_block_help.png` · `v2_390x844_block_harm.png` · `v2_390x844_paybtn_disabled.png` (사전 로컬)
