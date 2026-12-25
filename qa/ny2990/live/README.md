# 🚀 2027 신년 결 2,990원 v7 **정식 라이브** — `qa/ny2990/live/`

**2026-12-25 20:34~20:47 KST** · 클로드 최종 승인(`1585982396812234863` `"올려요!"` 20:27) + 형준님 추가 지시 2건 반영.

> **v6 → v7 순차 배포**
> - **20:34:37** v6(클로드 최종본 `a17d044e` + 형준님 `"가시도 돼요"→"상처도 줘요"` 1곳) 서버·라이브 반영 → main `473495f`
> - **20:41:19** **v7**(`dc203899` + 같은 치환 1곳)로 교체 → **현재 라이브 = v7** · main **`95772a3`**
> - v7도 20:36 도착분을 그대로 올림. v6/v7 모두 `까닭 0`.

## 1. 지금 라이브 상태 (v7)

| 항목 | 값 |
|---|---|
| 라이브 `https://paljagyeol.com/` | HTTP 200 · **1,007,395B** · md5 **`68a0a0471db57e22372140ed377d32bb`** |
| GitHub raw `main/index.html` | md5 `68a0a0471db57e22372140ed377d32bb` 일치 |
| `pages-repo` main | `fc811d1` → `473495f`(v6) → **`95772a3`** (v7) |
| `/opt/paljagyeol/pages-repo/index.html` · `/var/www/paljagyeol/index.html` | 둘 다 `68a0a047…` (640 root:paljagyeol · 644 root:www-data 유지) |
| v7 원본 | `work/paljagyeol/ny2990-v7-2026-12-25/index_ny_v7.html` **`dc203899124b653485bb7cb1b573bd1d`** |
| v7 치환 | `솔직함이 매력도 되고 가시도 돼요` → `솔직함이 매력도 되고 상처도 줘요` 1곳 (전 `가시도 돼요 1 / 상처도 줘요 0 / 가시도 1` → 후 `0 / 1 / 0`, `까닭 0`) |
| 백업 | `/opt/paljagyeol/backups/pdfgen.py.before-nyv7-20261225` (`07c2225d…`) · `pages-repo_index.html.before-nyv7-20261225` (`4c9c4688…`) · `www-paljagyeol_index.html.before-nyv7-20261225` (`4c9c4688…`) · v6 이전 원본은 `*.before-nyv6-20261225` (`pdfgen 4013990f…` · index `423b23de…`) |

### 서버 `checkout/pdfgen.py` (실경로 `/opt/paljagyeol/checkout-server/checkout/pdfgen.py`)

| 상태 | md5 | 변경 |
|---|---|---|
| 20:13 정리 후 원본 | `4013990fa966058d3966b8aa05a3f7df` | `NEWYEAR_CHECK_EXPECT = {two 2, why 6, steps 3, rows 12, flow 36, bad False}` |
| v6 (20:34) | `07c2225de68afdc1b7044a3b00fc8b28` | flow 36→**24** (`NEWYEAR_CHECK_EXPECT` · `_require_newyear_check` 하드코딩 `chk.get("flow") == 36` · docstring) |
| **v7 (20:41, 현재)** | **`713350a0b9bacea36e47bb40cfe6c42a`** | **steps 3→0** (상동 3곳) + **`_newyear_birth_arg` HH:MM → `오전/오후 H:MM` 변환** (아래 §3) · flow 24 유지 |

- `py_compile OK` → `systemctl restart paljagyeol-checkout` active → `internal_healthz=200` · `api_healthz=200` · `site_http=200`
- **무변경 확인**: `latpeed.py` `e97e56e4…` · `templates/screen.html` `54c794dd…` · `/opt/paljagyeol/topic_maker_v2.html` `fd653427…` · `HOLD_HIGH_TIER_AUTOSEND=1` · `ALLOW_HIGH_TIER_AUTOSEND_TOPICS=wealth,relation` · `orders 6 · max id 14` 그대로.

## 2. 서버 드라이런 — 6케이스 전부 PASS (`dryrun_v7_6cases.json`)

가상 인물 **김지민 · 1995-03-14 · 서울 · 여** (시각만 6케이스) · `_screen_newyear` → `_require_newyear_check` 실측.
기대값 `{"two": 2, "why": 6, "steps": 0, "rows": 12, "flow": 24, "bad": false}` (v5/v6의 `steps 3`은 `.ny-act ol li` → v7은 `.ny-dd` 날짜 카드로 바뀌어 0).

| 케이스 | `_newyear_birth_arg` time | check | PASS |
|---|---|---|---:|
| `00:30` | `오전 12:30` | two 2 · why 6 · steps 0 · rows 12 · flow 24 · bad false | ✅ |
| `08:05` | `오전 8:05` | 〃 | ✅ |
| `09:20` | `오전 9:20` | 〃 | ✅ |
| `12:00` | `오후 12:00` | 〃 (html 29,510B) | ✅ |
| `13:50` | `오후 1:50` | 〃 | ✅ |
| `빈 시각` (unknownTime) | `null` | 〃 | ✅ |

- 6케이스 모두 html에 **`상처도 줘요` true / `가시도` false / `2,990` true**, `.ny-dd` **6**개(좋은 날 3 + 비켜 갈 날 3 — 김지민 기준), `all_pass true`.
- v7 로컬 추출 3인 테스트: 김지민(95-03-14 오후 2:30) `steps 0·flow 24·ny-dd 6`, 무시(82-11-02) `steps 0·flow 24·ny-dd 5`.

### §3. AM 시각 회귀 발견 + 수정 (v6에서 새로 생긴 `nyAmbigT` 가드)

- v6/v7 index에 새로 생긴 `nyAmbigT()` — `#nyTi`에 `"09:20"`처럼 **오전/오후 없는 01~12시 HH:MM**을 넣으면 `"오전인지 오후인지 함께 적어 주세요 (예: 오후 2:30)"`로 거부.
- 서버 `_newyear_birth_arg`가 주문 `birth_json`의 `time`(`"09:20"`, HH:MM 24시간)을 그대로 넘기므로 **오전 출생 고객의 유료 신년 화면 생성이 `신년 결과를 만들지 못했어요`로 실패**할 상태였음 (v6 이전 라이브 `fc811d1`엔 `nyAmbigT` 0건 → 실제 주문 13번 `09:20`도 `ready`·flow 36 성공).
- **수정(형준님 A안 승인 20:39)**: `_newyear_birth_arg`에서 `^(\d{1,2}):(\d{2})$` → `h<12` `"오전 "+(12 if 0 else h)`, `h>=12` `"오후 "+(12 if 12 else h-12)` 으로 변환 (이미 오전/오후가 있거나 `unknownTime`·빈 값은 그대로). 위 6케이스로 검증.

## 4. 라이브 실제 화면 360px 캡처 (Playwright · `https://paljagyeol.com/?v=nyv7live` → `live_capture_metrics.json`)

### 무료 화면 — [`captures/ny_free_live_360.png`](captures/ny_free_live_360.png) (360 × 2,582)

| 확인 | 실측 |
|---|---|
| 맨 위 배지 `2,990원` 없음 | `.ny-chip` = `2027 신년 결` (가격 없음) · 무료 화면 전체 `2,990` **1곳** = 맨 아래 단추 `2,990원으로 열두 달 펼쳐 보기` |
| 총평 흐림 줄어듦 | `.ny-blurzone` **104px** (v5 151.5px) · `.ny-overview` 289.1px · 보이는 첫 문장 47.5px 1줄 |
| `까닭` 0 | **0건** · `가시도` false · **`상처도 줘요` true** |
| 잠금 유지 | `.ny-lock` 1 · `.ny-two.pre` 1 · 유료 블록(`nx`) 0 · `ny-row` 0 · JS 오류 0 |

### 결제 후(`nyPaid=true`) — [`captures/paid_live_360_full.png`](captures/paid_live_360_full.png) (360 × 20,818) + [`part1`](captures/paid_live_360_part1.png)…[`part5`](captures/paid_live_360_part5.png) (4,164px씩 5분할)

| 확인 | 실측 |
|---|---|
| 열두 달 모두 채워짐 | `ny-row` **12** · `dl dd`(flow) **24** · `dt` 24 · `.nd-i` 48 · `.nd-d` 12 · `two` 2 · `why` 6 · `steps` 0 |
| v7 날짜 카드 | **`.ny-dd` 6** (`.ny-dl` 2 — `이달의 좋은 날 세 번` 3 + `큰일은 이날을 비켜 가세요` 3) · `ny-act ol li` **0** · `날짜별로 이렇게 하세요` **0** · [요소 컷](captures/live_nyv7_days_block.png) |
| 그림 2장 로드 | `img/guide_cover.jpg` naturalWidth **810** · `img/lantern_end.jpg` **810** (둘 다 complete) |
| 가로 넘침 0 | docSW 360 == bodySW 360 == innerWidth 360 · 넘침 요소 0 |
| JS 오류 0 | pageerror 0 · console error 0 |
| `✋` 이모지 | paid 텍스트 `✋` **13** · `👊` 1 (무료에도 각 1) |
| 새 블록 | `nx-cover` 2 · `section.nx` 3 · `nx-c` 5 · `nx-s` 4 · `nx-h` 9 |
| 금지어/깨짐 | `까닭` 0 · `가시도` false · `상처도 줘요` true · `bad` false · `paid=true` |

## 5. Discord

`#머니마니머니` (1583846102665404506) — `[🍌피클] <@1583938120553074852> <@1583851004976308346>` 보고 (v7 배포 완료 · `"형준님 직접 요청: 가시도 돼요 → 상처도 줘요 1곳 반영"` · flow 24 / steps 0 · AM 시각 6케이스 PASS · `qa/ny2990/live/` 링크 + 캡처 · `deep_v25.zip` 수령 확인·다음 차례 예고).
