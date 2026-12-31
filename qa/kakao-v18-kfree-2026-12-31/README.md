# 카카오 무료 990원 UX v18 후보 — v17 글자 2곳만 수정 (2026-12-31 · 라이브 무변경)

- 기반: **v17** `index.html` **1,172,072B · md5 `1099953d3cb39357f9baeac5d28737b9`** (v16 `4f8c2cc6…` 위 kfree 2/17 카드 + 하단 슬림 바 패치)
- **v18 후보**: `index.html` **1,172,309B · md5 `b8239e85ee5550cc1b47dd52a4198b34`** (v17 + 237B · 바뀐 곳은 `<script id="pjkfjs">` 안 글자 2곳 + 바 문구 분기뿐)
- **격리 e2e 136/136 PASS** — before 3/3 · in 67/67 · out 21/21 · used 14/14 · off 15/15 · guards 16/16
- **라이브 무변경** — `https://paljagyeol.com/` index md5 `60b6807de120861ed4e487cbb2797c6c`(v13) · `/api/kakao/free-trial` 200 `open` (2026-12-31 10:43 KST GET, `live_nochange.txt`). 서버 `/var/www/paljagyeol/index.html` · `/opt/paljagyeol/pages-repo/index.html` 둘 다 60b6807d (`deploy_remote_prep.json`)
- 배포 준비: `/root/kakao-v18-kfree-deploy-20261231/` payload·deploy.sh·rollback.sh 업로드 → `bash deploy.sh --dry-run` **DRY-RUN 통과**(라이브 무변경) · 백업 `/opt/paljagyeol/backups/kakao-v18-kfree-<stamp>` · 롤백은 v13 60b6807d 복원 · 로컬 격리 시험 11/11 PASS(`deploy_local_test.json`) — v17/v16/v13 payload·라이브 v17/v16/v14 거절 포함
- ※ v18 은 v13(60b6807d…) → v18 **직행**만 허용한다. 라이브가 v14/v16/v17 이면 deploy.sh 가 거절한다.

## 1. v17 → v18 변경 ( 글자 2곳뿐 )

| # | 위치 | v17 | v18 |
|---|---|---|---|
| ① | 2/17 카드(`.pg.pjaf`) 990 버튼 — 비로그인+open (`card2()`) | 「핵심 한 장 · 카카오 로그인 첫 1회 무료」 | **「카카오 로그인하고 무료로 받기」** |
| ② | 하단 슬림 바 `#kfbar` (`barupd()`) | 로그인 전·후 모두 「990원 맛보기 1회 무료」 | **로그인 전 「카카오 로그인 첫 1회 무료」** / 로그인 후 「990원 맛보기 1회 무료」 그대로 (aria-label 도 같이) |

- 그 밖에는 한 글자도 안 바뀜: CSS·가드(`__pjKfGo` 4연타 차단)·`me()` 2.5초 타임아웃·1년 보관 안내·379↓ 오늘의 운세 CSS·used/OFF 동작 그대로.
- 바 문구는 `barEl` 생성 시와 매 `barupd()` 마다 `window.__pjKfIn` 에 맞춰 맞춘다(로그인 상태가 늦게 와도 문구가 바로 바뀜).
- 바이트 diff(`diff_v17_v18.json`): 공통 앞 879,882자 + 공통 뒤 10,231자, 가운데 v17 1,289자 → v18 1,489자 (+237B).

## 2. 상태별 문구 (v18)

| 상태 | 2/17 카드 990 버튼 | 하단 슬림 바 `#kfbar` |
|---|---|---|
| 로그인 + open | **990원 맛보기 무료로 받기** (그대로) | **990원 맛보기 1회 무료** (그대로) |
| 비로그인 + open | **카카오 로그인하고 무료로 받기** | **카카오 로그인 첫 1회 무료** |
| used / OFF | 핵심 한 장 먼저 보기 · 990원 (원래 그대로) | 미노출 |

## 3. 격리 e2e — 136/136 PASS (`e2e_kfree_result.json`)

환경: API `127.0.0.1:8787`(`scripts/e2e_server.py` · KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터) + 정적 `127.0.0.1:8800`(`site/index.html` = v18 e2e 사본 · 실글꼴 Gothic A1 로드) · 라이브 GET 0건.

### 3-1. before — v17(직전 후보) 비로그인 390 (3 PASS)
- v17 카드 「핵심 한 장 · 카카오 로그인 첫 1회 무료」 · v17 바 「990원 맛보기 1회 무료」 (수정 전 값 그대로 확인) · 오류 0

### 3-2. 로그인+open — 5주제 × 360·375·390·412 (67 PASS)
| 너비 | 990 버튼 폭 | 문구 | 줄 · 높이 | 하단 바 (2/17 지난 뒤) |
|---|---|---|---|---|
| 360 | 317.4px | 990원 맛보기 무료로 받기 | 1줄 · 48px | 340×58 · 「990원 맛보기 1회 무료」 · 탭바 위 8px · 겹침 0 · hit OK |
| 375 | 328.9px | 같은 문구 | 1줄 · 49.7px | 355×58 · 같은 문구 · 탭바 위 8px · 겹침 0 · hit OK |
| 390 | 342.3px | 같은 문구 | 1줄 · 51.7px | 370×58 · 같은 문구 · 탭바 위 8px · 겹침 0 · hit OK |
| 412 | 361.8px | 같은 문구 | 1줄 · 54.7px | 392×58 · 같은 문구 · 탭바 위 8px · 겹침 0 · hit OK |
- 5주제(love·work·wealth·relation·baby) 모두 `data-n=2 / total 17` · `kffree` · 카카오 옐로 `rgb(255,231,107)→rgb(255,198,26)` · hit OK · 넘침 0 · 가로넘침 0 · 그림깨짐 0 · 페이지오류 0
- 바: bText·aria-label = 「990원 맛보기 1회 무료」 · btnText 「무료 받기」 · X aria=닫기 · scrollW==clientW · 카드로 돌아가면 숨김 → 다시 내리면 보임 → X 닫기 후 다시 스크롤해도 숨김
- baby: 카드 무료 버튼 탭 → **#pjcons 선행**(kfOv 숨김) → 동의 체크·계속 → 「맛보기를 만들고 있어요」 창

### 3-3. 비로그인+open — 5주제 390 (21 PASS)
- 2/17 버튼 **「카카오 로그인하고 무료로 받기」** 1줄 · 344×52 · 카카오 옐로 · hit OK · kfIn=0
- 하단 바 5주제 모두 **「카카오 로그인 첫 1회 무료」**(bText·aria-label) + [무료 받기] + × · 370×58 · hit OK · 탭바 8px 위
- 카드 버튼 탭 → `POST /api/drafts` 1건 → `GET /api/auth/kakao/login?next=%2F%23free%3D<CODE>` 1건 → mock-authorize 도착 (5/5)
- baby: 탭 → #pjcons 보임(동의 전 draft 0건·이동 전) → 동의 → draft 1건 → login #free=CODE

### 3-4. used(실claim 1회 후) — 5주제 (14 PASS)
- 로그인+(메일 보유) 2/17 무료 버튼 탭 → `맛보기가 다 됐어요` 완료 창 · 서버 `state=used` · `order.status=ready`
- 이후 5주제 모두 원래 유료 「핵심 한 장 먼저 보기 · 990원」·`kffree` 없음·바 미노출 · 990 버튼 탭 → 원래 동작(aria-pressed=true)

### 3-5. OFF(`FREE_TRIAL_ENABLED=0`) — 5주제 (15 PASS)
- 5주제 모두 원래 유료 버튼 · `kf-no` · #kfree 없음 · 바 미노출 · 오류 0

### 3-6. 가드 (16 PASS)
- **히어로 노란 단추 4연타** → 토스트 「카카오 로그인 화면을 여는 중이에요.」 · `kf-go`(opacity 0.72) · `/api/auth/kakao/login` 요청 **정확히 1건** · 뒤로가기 후 다시 누르기 → 다시 1건 → 동의 후 loggedIn=true
- **2/17 카드 무료 버튼 4연타(비로그인)** → `POST /api/drafts` 1건 · login 1건
- **하단 바 「무료 받기」 4연타(비로그인)** → 바 문구 「카카오 로그인 첫 1회 무료」 확인 · draft 1건 · login 1건
- **me() 무응답(hang)** → 토스트 먼저 · **2.5초** 뒤 로그인 요청 1건
- **신년 결(#newyear)·오늘의 운세(#today)** 오버레이 열면 하단 바 제거 · 기준(결과 화면)에서는 보임

## 4. 스크린샷 (20장)

| 파일 | 설명 |
|---|---|
| `shots/v18_card2_loggedout_390.png` | v18 · 390 · wealth · 비로그인+open — 2/17 카드 990 버튼 「카카오 로그인하고 무료로 받기」(카카오 옐로 강조 · 1줄 · 344×52) |
| `shots/v18_scroll_bar_loggedout_390.png` | v18 · 390 · 비로그인 — 2/17 카드를 지나 스크롤하면 뜨는 슬림 바 「카카오 로그인 첫 1회 무료 [무료 받기] ×」(370×58 · 탭바 8px 위 · aria-label 도 같은 문구) |
| `shots/v18_card2_loggedin_390.png` | v18 · 390 · wealth · 로그인+open — 2/17 카드 990 버튼 「990원 맛보기 무료로 받기」(그대로 · 342.3×51.7) |
| `shots/v18_scroll_bar_loggedin_390.png` | v18 · 390 · 로그인 — 슬림 바 「990원 맛보기 1회 무료 [무료 받기] ×」(그대로 · 370×58) |
| `shots/before_v17_card2_loggedout_390.png` | v17(직전 후보) · 390 · 비로그인 — 수정 전 카드 문구 「핵심 한 장 · 카카오 로그인 첫 1회 무료」 |
| `shots/before_v17_scroll_bar_loggedout_390.png` | v17(직전 후보) · 390 · 비로그인 — 수정 전 슬림 바 「990원 맛보기 1회 무료」 |
| `shots/after_card2_390.png` | v18 · 390 · wealth · 로그인 — 2/17 카드 990 버튼 |
| `shots/after_390.png` | v18 · 390 · 같은 장면 전체 뷰포트 |
| `shots/after_scroll_bar_390.png` | v18 · 390 · 로그인 — 하단 슬림 바 |
| `shots/after_baby_390.png` | v18 · 390 · baby(임신·아기) — 2/17 카드 990 무료 버튼 (동의창 #pjcons 는 탭 뒤 선행) |
| `shots/after_baby_pjcons_390.png` | v18 · 390 · baby — 2/17 무료 버튼 탭 → #pjcons 민감정보 동의창 선행(동의 전 draft 0건) |
| `shots/after_card2_loggedout_390.png` | v18 · 390 · 비로그인 — 2/17 버튼 「카카오 로그인하고 무료로 받기」 → 탭 시 draft 1건 → login?next=…#free=CODE |
| `shots/after_used_390.png` | v18 · 390 · 실claim 후 used — 2/17 버튼 원래 유료 「핵심 한 장 먼저 보기 · 990원」 · 바 없음 |
| `shots/after_off_390.png` | v18 · 390 · FREE_TRIAL_ENABLED=0 — 원래 유료 버튼 그대로 · #kfree 없음 · 바 없음 |
| `shots/after_newyear_ov_390.png` | v18 · 390 — 신년 결(#newyear) 오버레이가 열리면 하단 바 제거(오늘의 운세 #today 도 동일) |
| `shots/after_love_card2_390.png` | v18 · 390 · love — 2/17 카드 990 무료 버튼 |
| `shots/after_work_card2_390.png` | v18 · 390 · work — 2/17 카드 990 무료 버튼 |
| `shots/after_wealth_card2_390.png` | v18 · 390 · wealth — 2/17 카드 990 무료 버튼 |
| `shots/after_relation_card2_390.png` | v18 · 390 · relation — 2/17 카드 990 무료 버튼 |
| `shots/after_baby_card2_390.png` | v18 · 390 · baby — 2/17 카드 990 무료 버튼 |

## 5. 파일

- `e2e_kfree_result.json` · `diff_v17_v18.json` · `patch_build_v18.json` · `live_nochange.txt` · `deploy_remote_prep.json` · `deploy_local_test.json`
- 작업 폴더 `work/paljagyeol/kakao-v18-2026-12-31/` (`RESULT.md` · `dist/index.html` · `dist/deploy.sh` · `dist/rollback.sh` · `dist/MD5SUMS` · `scripts/build_v18.py` · `scripts/e2e_kfree.py`)

## 6. 라이브 무변경 확인 (읽기 전용)

```
GET https://paljagyeol.com/ -> 200 · 1166714 B · md5 60b6807de120861ed4e487cbb2797c6c (v13 60b6807de120861ed4e487cbb2797c6c)
GET https://api.paljagyeol.com/api/kakao/free-trial -> 200 · state=open
at 2026-12-31 10:43:58 KST · live index unchanged (v13) · deploy NOT run
```

