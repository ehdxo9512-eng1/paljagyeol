# 무료 완주 직후 9,900원 업셀 버튼 — 문구 교체 v2 (2026-12-31)

- **후보 파일**: `index_after.html` · **1,187,110B · md5 `dc4498c99e78dbbf9226a5212d1954cd`** · 8450줄
  (바탕 = 라이브 v31 `a694d8e2c9ba59996f1ddce71ed11549` 1,185,877B · **+1,233B** · 바뀐 줄 3개 그대로 7994·8429·8447)
- **라이브 무변경**: `/var/www/paljagyeol/index.html` · `/opt/paljagyeol/pages-repo/index.html` 둘 다 `a694d8e2…` (19:58:13 그대로) · 외부 `GET https://paljagyeol.com/` 200 · 1,185,877B · 동일 md5
  `topic_maker_v2.html` `effb11710f803cf7944b5942171749fa` 그대로

## 바뀐 것 (v1 `cb23e6c4` → v2 `dc4498c9`)

| # | 위치 | 내용 |
|---|---|---|
| ① | 8429 `#kfUp` 버튼 라벨 | `9,900원으로 전체 PDF 이어서 보기 →` → **`9,900원으로 더 자세히 이어 보기`** + 기존 꺾쇠 아이콘 `<svg aria-hidden="true"><use href="#pj-ic-chev"/></svg>` (화살표 `→` 제거 · 「전체 PDF」 제거) |
| ② | 8429 `#kfOv .kfup` CSS | `gap:3px` · `#kfOv .kfup svg{width:18px;height:18px;flex:none;display:block}` · `@media(max-width:345px){#kfOv .kfup{font-size:13.4px;gap:1px;padding-left:8px;padding-right:8px}#kfOv .kfup svg{width:16px;height:16px}}` — **320에서도 1줄** |

그 외(7994 `STEPS` `upsell_9900` · `ov()` hidden 토글 · `done()` up:1 · `up()` 함수 · `#kfUp` 클릭 핸들러 · 9,900원 기존 카드/#buy 재사용)는 v1(`cb23e6c4`)과 동일.

## 격리 실글꼴 검증 — **84/84 PASS** (`verify_verdict_v2.json` · `upsell_verify_v2.json`)

격리 `127.0.0.1:8800`(v31·후보 사본) + API `127.0.0.1:8787`(checkout 사본 · KAKAO_MOCK=1) + `/ev` 204 mock · 시나리오마다 새 context · 실제 클릭/입력.

| 항목 | 390×844 | 360×640 | 320×568 |
|---|---|---|---|
| 완료창 `#kfGo`(지금 열어 보기, 1순위) | 노출 · 304×52 · hit OK | 노출 · 274×52 · hit OK | 노출 · 234×52 · hit OK |
| `#kfUp` 문구 | **9,900원으로 더 자세히 이어 보기** · 15px · **1줄** | 14.2px · **1줄** | 13.4px · **1줄** |
| `#kfUp` 크기/위치 | 304×50 · top 546.8 · gap 10 · 겹침 −10 | 274×50 · top 444.8 · gap 10 · 겹침 −10 | 234×50 · top 421.6 · gap 10 · 겹침 −10 |
| 꺾쇠 `#pj-ic-chev` | 18×18 · 글자 오른쪽 | 18×18 | 16×16 |
| 넘침(글자·버튼·가로) | 0 | 0 | 0 |
| 카드 안 · 화면 안 | ✔ · 카드 350×374 | ✔ · 카드 320×374 | ✔ · 카드 280×399.6 |
| 탭바 겹침/가림 | 0 · upOverTabbar false | 0 | 0 (탭바 top 500.6 ↔ 버튼 bottom 471.6 · 겹침 −29) |
| `upsell_9900` → `/ev` | **204** · 1회 · 키 e,s,v 3개 · PII 0 | 204 · 1회 | 204 · 1회 |
| 클릭 → 「고민 1개를 적어 주세요」 시트 | 열림 · 앞서 적은 고민 그대로 · **이 단계엔 9,900원 가격 미노출**(#pjdItem은 hidden) | 동일 | 동일 |
| 계속하기 → 풀이 번호 시트 | **「고민 1개 리포트 · 9,900원」 노출** · 8자리 번호 | 동일 | 동일 |
| 결제창 | `https://www.latpeed.com/products/gm68X?draft=CODE` | 동일 | 동일 |
| `pageerror` / 콘솔 JS 오류 | 0 / 0 | 0 / 0 | 0 / 0 |
| before(v31) | `#kfUp` 없음 · 완료창 동일 | 동일 | 동일 |

- 「지금 열어 보기」 클릭 → 기존대로 `/report/<token>/screen` 이동 · `upsell_9900` 미발화 · 오류 0.
- 클릭 후 시트 가격: **고민 입력(ask) 단계에선 9,900원이 화면에 안 보이고**, 「이 고민으로 계속하기」 뒤 **풀이 번호(ok) 단계에서 「고민 1개 리포트 · 9,900원」** 이 보인다. 결제 버튼(`#buy` 「9,900원 결제하기」)은 결과 화면 하단(시트 뒤)에 있다.

## 11쪽 「9,900원으로 이어서 보기」 버튼 클릭 추적 (읽기 전용 확인)

**`/ev` 이벤트 없음 · DB 기록 없음 — 자동 집계 0.**
`templates/screen.html` 308~318행 `.t990cta` 클릭 → `location.href='https://paljagyeol.com/?from990=<token>'` 이동만 (`fetch`·`sendBeacon`·`ev` 없음) → 홈페이지 `index.html` from990 블록이 `GET /api/orders/<token>/continue` 호출(`add_event` 없음).
→ nginx `access.log`(`/?from990=`) · Flask journal(`/continue`)에 **원시 로그**만 남는다. 오늘 `from990`·`continue` 0건 (all-time journal 25건은 12/27·12/29 기록). DB `events` type에 클릭/continue 계열 없음.
자세히: `screen_9900_tracking.md` · `screen_9900_tracking.json`

## 파일

- `index_after.html` — v2 후보 (md5 `dc4498c9…`)
- `upsell_before_390.png` — 라이브 v31 완료창 (버튼 없음)
- `upsell_after_390.png` · `upsell_after_360.png` · `upsell_after_320.png` — v2 완료창 (새 문구 + 꺾쇠)
- `upsell_after_click_390.png` — 클릭 직후 「고민 1개를 적어 주세요」 시트
- `upsell_after_click_320.png` · `upsell_after_code_390.png` · `upsell_after_code_320.png` — 참고 (320 클릭 시트 · 풀이 번호 시트에서 9,900원 노출)
- `verify_verdict_v2.json` · `static_checks_v2.json` · `upsell_verify_v2.json` · `live_unchanged_v2.json`
- `screen_9900_tracking.md` · `screen_9900_tracking.json` · `facebook_post_check.json`
