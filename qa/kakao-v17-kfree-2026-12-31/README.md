# 카카오 무료 990원 UX v17 후보 — v16 기반 + 2/17 카드 「990원 맛보기 무료로 받기」 + 하단 탭바 위 슬림 바 (2026-12-31 · 라이브 무변경)

- 기반: 클로드 **v16** `index_kakao_v16.zip` → `index.html` **1,168,003B · md5 `4f8c2cc6633f01fcc7ee585b87700d7c`** (디스코드 `#머니마니머니` 메시지 `1587996880112193578`, 10:01 KST) — v14 4연타 방지 + v15 `__pjKfGo` 2.5초 타임아웃 + 1년 보관 안내 1줄 + 379↓ 오늘의 운세 잘림 수정 포함
- **v17 후보**: `index.html` **1,172,072B · md5 `1099953d3cb39357f9baeac5d28737b9`** (v16 + 4,069B · 바뀐 곳은 `<style id="pjkfcss">` 와 `<script id="pjkfjs">` 안만 · v16 변경분은 한 글자도 안 건드림)
- **격리 e2e 136/136 PASS** — before 3/3 · in 67/67 · out 21/21 · used 14/14 · off 15/15 · guards 16/16
- **라이브 무변경** — `https://paljagyeol.com/` index md5 `60b6807de120861ed4e487cbb2797c6c`(v13) · privacy `78835bc2…` · `/api/kakao/free-trial` 200 `open` (2026-12-31 10:10 KST GET, `live_nochange.txt`). 서버 `/var/www/paljagyeol/index.html` · `/opt/paljagyeol/pages-repo/index.html` 둘 다 60b6807d (`deploy_remote_prep.json`)
- 배포 준비: `/root/kakao-v17-kfree-deploy-20261231/` payload·deploy.sh·rollback.sh 업로드 → `bash deploy.sh --dry-run` **DRY-RUN 통과**(라이브 무변경) · 백업 `/opt/paljagyeol/backups/kakao-v17-kfree-<stamp>` · 롤백은 v13 60b6807d 복원 · 로컬 격리 시험 8/8 PASS(`deploy_local_test.json`) — v16·v14 payload·라이브 v16/v14 거절 포함
- ※ v17 은 v16 위 패치다. 라이브가 v13(60b6807d…)일 때만 deploy.sh 가 통과하고, v16/v14 가 라이브면 거절한다(기반 확인 필요).

## 1. v16 → v17 변경 (7곳 · 전부 pjkfcss/pjkfjs 안)

| # | 위치 | 바뀐 것 |
|---|---|---|
| 1 | pjkfcss | `body.kf-go` 흐림 규칙에 새 무료 단추(`#strip .pg.pjaf .mz-cta.kffree`)·하단 바 버튼(`#kfbar .kfbg`) 추가 |
| 2 | pjkfcss 끝 | `#strip .pg.pjaf .mz-cta.kffree` 카카오 옐로 강조(그라데이션 #ffe76b→#ffc61a · #231900 · 800) + `#kfbar` 슬림 바 CSS |
| 3·4 | box() | 숨김 분기·끝에 `card2();barupd()` 훅 |
| 5 | deco() | 끝에 `card2()` 훅 |
| 6 | pjkfjs 새 함수 | `card2()`(2/17 카드 990 버튼 상태별 문구·클래스) · `barupd()`(하단 바 표시 조건) · scroll/resize 리스너 · 캡처 클릭(카드 `.kffree`→`begin()`, 바 `[무료 받기]`→`begin()`, `×`→이번 결과 화면에서 닫기) |
| 7 | me().then · 관찰자 | `card2();barupd()` + `#strip` childList 관찰자 + `#ov` hidden/class 관찰자 |

## 2. 동작 (형준님 #46600 지시 반영)

### 2-1. 2/17 카드(`고민에 먼저 답할게요`) 990 버튼
| 상태 | 문구 | 스타일 | 탭 |
|---|---|---|---|
| 로그인 + open | **990원 맛보기 무료로 받기** | 카카오 옐로 강조 · 1줄 · 48~54.7px | `begin()` → `start()` (받기 직결) |
| 비로그인 + open | **핵심 한 장 · 카카오 로그인 첫 1회 무료** | 카카오 옐로 강조 · 1줄 | `begin()` → draft `POST /api/drafts` 1건 → `/api/auth/kakao/login?next=…%23free=CODE` |
| used / OFF | 핵심 한 장 먼저 보기 · 990원 (원래 그대로) | 짙은 남색 `.gh` | 원래 동작(990 카드 선택 + #prcards 스크롤) |
- **baby**: 카드 무료 버튼도 `begin()` → 990 카드 선택 → `#buy` → **#pjcons 민감정보 동의창 선행**(동의 전 draft 0건) → 동의 후 `sensitiveConsentAt` 실려 진행.
- 9,900원 버튼(`이 고민에 따로 쓴 답 보기 · 9,900원`)은 그대로.

### 2-2. 하단 슬림 바 `#kfbar`
- **2/17 카드를 지나 아래로 스크롤**(카드 bottom < 0)했을 때만 — 하단 탭바 바로 8px 위(높이 58 · 좌우 10px · max-width 460) `990원 맛보기 1회 무료` + `[무료 받기]` + `×`(aria-label 닫기)
- `×` → 이번 결과 화면에서는 다시 안 뜸(위로 갔다 다시 내려도 안 뜸 · 새 결과 화면에서 초기화)
- 카드로 돌아가면 숨김 · 다시 내리면 보임 · **used / OFF / 신년 결(#newyear) / 오늘의 운세(#today) / #kfree 가 보이는 맨 아래 / #paydock(on) 에서는 미노출**
- 맨 아래 기존 `#kfree` 카드는 v14 그대로 유지

## 3. 격리 e2e — 131/131 PASS (`e2e_kfree_result.json`)

- 환경: API `127.0.0.1:8787`(`scripts/e2e_server.py` · KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · 가짜 화면 데이터) + 정적 `127.0.0.1:8800`(site/index.html = v17 e2e 사본 · 실글꼴 Gothic A1 로드) · 라이브 GET 0건

### 3-1. 로그인+open — 5주제 × 360·375·390·412 (60 PASS)
| 너비 | 990 버튼 | 문구 | 줄 · 높이 | 하단 바 (2/17 지난 뒤) |
|---|---|---|---|---|
| 360 | 317.4px | 990원 맛보기 무료로 받기 | 1줄 · 48px | 340×58 · 탭바 위 8px · 겹침 0 · hit OK |
| 375 | 328.9px | 같은 문구 | 1줄 · 49.7px | 355×58 · 탭바 위 8px · 겹침 0 · hit OK |
| 390 | 342.3px | 같은 문구 | 1줄 · 51.7px | 370×58 · 탭바 위 8px · 겹침 0 · hit OK |
| 412 | 361.8px | 같은 문구 | 1줄 · 54.7px | 392×58 · 탭바 위 8px · 겹침 0 · hit OK |
- 5주제(love·work·wealth·relation·baby) 390 모두 `data-n=2 / total 17` 카드 · 버튼 「990원 맛보기 무료로 받기」 · `kffree` · 카카오 옐로 `rgb(255,231,107)→rgb(255,198,26)` · hit OK · 넘침 0 · 가로넘침 0 · 그림깨짐 0 · 페이지오류 0
- 바: `bText=990원 맛보기 1회 무료` · `btnText=무료 받기` · X aria=닫기 · btn/x hit OK · scrollW==clientW · 카드로 돌아가면 숨김 → 다시 내리면 보임 → X 닫기 후 다시 스크롤해도 숨김
- baby: 카드 무료 버튼 탭 → **#pjcons 선행**(kfOv 숨김) → 동의 체크·계속 → 「맛보기를 만들고 있어요」 창

### 3-2. 비로그인+open — 5주제 390 (21 PASS)
- 2/17 버튼 「핵심 한 장 · 카카오 로그인 첫 1회 무료」 1줄 · 344×52 · 카카오 옐로 · hit OK · kfIn=0
- 하단 바 5주제 모두 노출·hit OK · 카드 버튼 탭 → `POST /api/drafts` 1건 → `GET /api/auth/kakao/login?next=%2F%23free%3D<CODE>` 1건 → mock-authorize 도착 (5/5)
- baby: 탭 → #pjcons 보임(동의 전 draft 0건·이동 전) → 동의 → draft 1건 → login #free=CODE

### 3-3. used(실claim 1회 후) — 5주제 (14 PASS)
- 로그인+(메일 보유) 2/17 무료 버튼 탭 → `맛보기가 다 됐어요` 완료 창 · 서버 `state=used` · `order.status=ready`
- 이후 5주제 모두 2/17 버튼 원래 유료 「핵심 한 장 먼저 보기 · 990원」·`kffree` 없음·바 미노출 · 990 버튼 탭 → 원래 동작(990 카드 aria-pressed=true · scrollY 13,641)

### 3-4. OFF(FREE_TRIAL_ENABLED=0) — 5주제 (15 PASS)
- 5주제 모두 원래 유료 버튼 · `kf-no` · #kfree 없음 · 바 미노출 · 오류 0

### 3-5. 가드 (16 PASS) — v14 4연타 차단 포함
- **히어로 노란 단추 4연타** → 토스트 「카카오 로그인 화면을 여는 중이에요.」 · `kf-go`(opacity 0.72) · `/api/auth/kakao/login` 요청 **정확히 1건**
- **뒤로가기 후 다시 누르기** → 로그인 요청 다시 1건 (+1) → 동의 후 loggedIn=true
- **2/17 카드 무료 버튼 4연타(비로그인)** → `POST /api/drafts` 1건 · login 1건 · **하단 바 「무료 받기」 4연타** → draft 1건 · login 1건
- **v16 me() 무응답(hang)** → 토스트 먼저(0.6s 안) · **2.5s** 뒤 로그인 요청 1건 (v16 `Promise.race` 2.5초 타임아웃 그대로 동작)
- **신년 결(#newyear)·오늘의 운세(#today)** 오버레이 열면 하단 바 제거(bar 없음) · 기준(결과 화면)에서는 보임

## 4. 스크린샷 (17장)

| 파일 | 설명 |
|---|---|
| `shots/before_390.png` | v16 원본 · 390 · wealth · 로그인+open — 2/17 카드 990 버튼 「핵심 한 장 먼저 보기 · 990원」(짙은 남색) · 하단 바 없음 |
| `shots/before_scroll_390.png` | v16 원본 · 2/17 카드 지나 스크롤 — 하단 바 없음 |
| `shots/before_bottom_390.png` | v16 원본 · 맨 아래 #kfree 카드 자리 (문서 y≈12,662 · 스크롤 12,625) |
| `shots/after_card2_390.png` | v17 · 390 · wealth · 로그인+open — 2/17 카드 990 버튼 「990원 맛보기 무료로 받기」(카카오 옐로 강조 · 1줄 · 51.7px) |
| `shots/after_390.png` | v17 · 390 · 같은 장면(2/17 카드) 전체 뷰포트 — after_card2_390.png 와 같은 순간 |
| `shots/after_scroll_bar_390.png` | v17 · 390 — 2/17 카드를 지나 스크롤하면 탭바 8px 위에 뜨는 슬림 바 「990원 맛보기 1회 무료 [무료 받기] ×」(top 530.6~588.6 · 높이 58) |
| `shots/after_baby_390.png` | v17 · 390 · baby(임신·아기) — 2/17 카드 990 무료 버튼 (동의창 #pjcons 는 탭 뒤 선행) |
| `shots/after_baby_pjcons_390.png` | v17 · 390 · baby — 2/17 무료 버튼 탭 → #pjcons 민감정보 동의창 선행(동의 전 draft 0건) |
| `shots/after_card2_loggedout_390.png` | v17 · 390 · 비로그인+open — 2/17 버튼 「핵심 한 장 · 카카오 로그인 첫 1회 무료」(1줄) → 탭 시 draft 1건 → login?next=…#free=CODE |
| `shots/after_used_390.png` | v17 · 390 · 실claim 후 used — 2/17 버튼 원래 유료 「핵심 한 장 먼저 보기 · 990원」 · 바 없음 |
| `shots/after_off_390.png` | v17 · 390 · FREE_TRIAL_ENABLED=0 — 원래 유료 버튼 그대로 · #kfree 없음 · 바 없음 |
| `shots/after_newyear_ov_390.png` | v17 · 390 — 신년 결(#newyear) 오버레이가 열리면 하단 바 제거(오늘의 운세 #today 도 동일) |
| `shots/after_love_card2_390.png` | v17 · 390 · love — 2/17 카드 990 무료 버튼 |
| `shots/after_work_card2_390.png` | v17 · 390 · work — 2/17 카드 990 무료 버튼 |
| `shots/after_wealth_card2_390.png` | v17 · 390 · wealth — 2/17 카드 990 무료 버튼 |
| `shots/after_relation_card2_390.png` | v17 · 390 · relation — 2/17 카드 990 무료 버튼 |
| `shots/after_baby_card2_390.png` | v17 · 390 · baby — 2/17 카드 990 무료 버튼 |

## 5. 파일

- `e2e_kfree_result.json` · `diff_v14_v15.json` · `patch_build.json` · `live_nochange.txt` · `deploy_remote_prep.json` · `deploy_local_test.json`
- 작업 폴더 `work/paljagyeol/kfree-top-move-2026-12-31/` (`RESULT.md` · `dist/index.html` · `dist/deploy.sh` · `dist/rollback.sh` · `scripts/build_patch.py` · `scripts/e2e_kfree.py`)

## 6. 라이브 무변경 확인 (읽기 전용)

```
{
 "index": {
  "status": 200,
  "bytes": 1166714,
  "md5": "60b6807de120861ed4e487cbb2797c6c",
  "body": null
 },
 "privacy": {
  "status": 200,
  "bytes": 10952,
  "md5": "78835bc274975fde84090e50e9614255",
  "body": null
 },
 "free_trial_api": {
  "status": 200,
  "bytes": 47,
  "md5": null,
  "body": "{\"state\":\"open\",\"hasEmail\":false,\"order\":null}\n"
 },
 "at": "2026-12-31 10:10:19 KST"
}
```

