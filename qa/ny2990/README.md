# 🌅 2027 신년 결 2,990원 새 글 **ny2990 v5** 사본 — 무료 `ny_free` + 결제 후 360px 전체 (`qa/ny2990/`)

**2026-12-25 20:06~20:25 KST** · 클로드 v5(`ny2990_v5.zip`, `1585976948604010568`) 기준 ·
`work/paljagyeol/ny2990-v5-2026-12-25/index.html` **`f26e7aec`** 를 사본으로 받아 QA 3건만 얹었습니다.

> **라이브 무변경**: `/var/www/paljagyeol/index.html` · `/opt/paljagyeol/pages-repo/index.html` = **`423b23de…`** (main `fc811d1`) 그대로 ·
> `latpeed.py` `e97e56e4…` · `pdfgen.py` `b6f803d5…` 그대로 · pages-repo `main` 새 커밋 없음 · 스위치 무변경.
> **배포는 클로드 최종 "올려요" 뒤에** — 이 폴더는 `qa` 브랜치에만 올라갔습니다.

- **사본 md5**: `ny2990v5_index.html` = **`5bff6e4f5f64424ce2baf600af8ad7a9`** (1,003,231B) — v5 `f26e7aec…`(1,002,468B) + 763B.
- v5 구성: `index.html`(f26e7aec) + `ny1990.js` `35f37298…` · `nyplus.js` `2b454eb5…` · `nydeep.js` `011a10f0…` · `bar.js` `07777fef…` · `nyplus.css` `db6d866b…` · `nydeep.css` `bb5a9d9d…` · `bar.css` `fd07e768…` · `patch.py` `f7af9163…`

## 1. 형준님 지시 — `"까닭"` → `"이유"` 통일 (v5 index.html 전체)

| 치환 | 개수 |
|---|---:|
| 까닭**을** → 이유**를** | 17 |
| 까닭**이에요** → 이유**예요** | 1 |
| 까닭**이** → 이유**가** | 3 |
| 까닭**과** → 이유**와** | 3 |
| 까닭 → 이유 (조사 없음) | 23 |
| **합계** | **47 → 0** (사본 안 `까닭` 0곳 남음) |

- 무료 화면 문구 2곳 포함: `까닭 세 가지와 날짜별로 할 일` → **`이유 세 가지와 날짜별로 할 일`**, `…실리는 달과 까닭` → **`…실리는 달과 이유`**. 무료 결과 텍스트 diff는 이 2줄(`diff_only_kakdak_iyu true`)뿐이고 나머지 구조는 base와 동일.
- 조사까지 맞춤(이유를·이유가·이유예요·이유와). `build_manifest.json > 까닭→이유` 참고.

## 2. 무료 화면 `ny_free` — `captures/ny_free_360.png` (360 × 2,683)

- 새 칸 **「2027년, 나에게 한 줄씩」**: 돈 `내 생각이 돈 버는 길을 열어요` / 일 `틀을 바꾸는 말이 통하는 해예요` / 사람 `솔직함이 매력도 되고 가시도 돼요` / 사랑 `표현이 많아 사이가 뜨거워져요` / 마음 `머리가 바빠 잠이 얕아지기 쉬워요`
- 아래 줄: **`열두 달 가운데 힘이 붙는 달은 5번, 쉬어 갈 달은 6번 와요.`** (몇 월인지는 유료에서)
- 잠금 유지: `ny-lock` 1 · `ny-two.pre` 2칸 · `blurzone` 1 · 새 유료 블록 `nx` **0** · `ny-row` **0** · errors 0

### 뮤즈 크로스체크 2건 — 확인값
| 항목 | 실측 |
|---|---|
| **맨 위 배지 `2,990원` 중복 여부** | **아직 있음** — 무료 화면 맨 위 `.ny-chip` = `2027 신년 결 · 2,990원` (v5 코드에서 `.ny-chip` 은 무료·유료 공용, 가격 조건 없음). 무료 innerText의 `2,990` = **2곳**: ① 맨 위 배지 ② 맨 아래 단추 `2,990원으로 열두 달 펼쳐 보기`. → "2,990원은 맨 아래 단추에만"과 어긋나므로 클로드 확인 필요(사본에서 임의로 안 고침) |
| **총평 흐림 높이** | `.ny-blurzone` **151.5px** · `.ny-overview` 전체 **336.6px** · 보이는 첫 문장 `<p>` **47.5px**(1줄: `새로운 생각과 하고 싶은 말이 많아지는 흐름이에요.`) → 흐림이 총평 상자의 **약 45%** |

## 3. 결제 후 (`nyPaid=true`) 360px 전체 화면 — 가상 인물 김지민

**김지민 · 1995-03-14 양력 오후 2:30 · 여 · 서울** · 360×900 뷰포트, `document.fonts.ready` + 그림 로드 뒤 캡처

| 파일 | 내용 |
|---|---|
| [`captures/paid_360_full.png`](captures/paid_360_full.png) | **360 × 20,320** 한 장 풀샷 (헤더→고지 끝까지) |
| [`captures/paid_360_part1.png`](captures/paid_360_part1.png) … [`part5`](captures/paid_360_part5.png) | 4,064px씩 5분할 |
| [`captures/overlay_360.png`](captures/overlay_360.png) / [`overlay_filled_360.png`](captures/overlay_filled_360.png) | 오버레이 첫 화면(시계 기본 선택 없음) / 오후 2:30 입력 상태 |

### 클로드 확인사항 (실측 · `metrics.json > v5_checklist`)
| 항목 | 값 |
|---|---:|
| 달 `ny-row` | **12** |
| `dt` (흐름·근거) | **24** (2×12) |
| `.nd-i` | **48** (4×12) |
| `.nd-d` | **12** (`.nd-g`·`.nd-e` 도 각 12) |
| 새 블록 | `nx-cover` **2** · `section.nx` **3** · `nx-c` **5** · `nx-s` **4** · `nx-h` **9** · `svg.bg` **1** |
| 기존 블록 | `ny-two>.ny-t` **2** · `.ny-c`(까닭) **6** · `.ny-act ol li` **3** · `.ny-row dl dd` **24** |
| CSS | `.ny-res .nx…` 규칙 **49** · `.ny-res .nd-…` **10** · `.ny-res .nx .bg` **1** · `.ny-res .nx .bk` **5** · `.ny-res .nx .by` **7** (bar.css 전부 `.ny-res .nx`/`.ny-res .nd-` 스코프) |
| 그림 2장 | `https://paljagyeol.com/img/guide_cover.jpg` (810px 로드) · `https://paljagyeol.com/img/lantern_end.jpg` (810px 로드) |
| `?from990=` URL 정리 | v5 코드에 **있음** — `q.get('from990')` 처리 후 `P.open()` 다음 줄 `history.replaceState(null,"",location.pathname)` (실토큰으로 실행은 안 함) |
| 밝게 잡히는 달 / 그래프 | **2027년 6월** · 금색 막대 **5개 (5·6·7·8·9월)** — v5 `st: x===best‖x.v>=4` 그대로 |
| 가로 넘침 / 오류 | `docSW 360 == innerWidth` · 요소 스캔 위반 **0** · JS 오류 **0** · 콘솔 오류 **0** · undefined/NaN **0** · `2,990` 아닌 `990원` **0** |

### ⚠️ 서버 가드 주의 — `flow` 36 → 24
- 라이브 `pdfgen.NEWYEAR_CHECK_EXPECT` = `{two 2, why 6, steps 3, rows 12, flow 36, bad false}`.
- v5 사본에 라이브 `NEWYEAR_EXTRACT_JS` 를 그대로 돌리면 **`flow 24`** (v5 `nyFull` 의 `<dl>` 이 흐름·근거 2개 × 12달, 「해 볼 것」은 `.nd-*` 로 이동) → 나머지는 다 맞는데 **flow 만 어긋나 서버 `_require_newyear_check` 에서 RuntimeError**.
- 대책 제안: 서버 `pdfgen.NEWYEAR_CHECK_EXPECT["flow"]` 36 → **24** (또는 html 에 dd 36 유지). 서버 파일은 건드리지 않았습니다.
- 추출기 시험값(`metrics.json > extract_guard_server_js`): base_v5·사본 모두 `two 2 · why 6 · steps 3 · rows 12 · flow 24 · bad false` · html 28,493자 · css 17,195(사본 17,197)자 · `nx-cover` 2 · `section.nx` 3 · `nx-c` 5 · `nx-s` 4 · `svg.bg` 1.

## 4. ① `"오전"` 기본 선택 — 빈 시각 칸 계산 결과 (`time_blank_check.json`)

**빈 칸 그대로 「2027년 한 해 결 보기」 → 계산은 `"모름"(unknown · 시주 없는 3주)` 로 맞다. `"오전"`으로 계산되지 않는다.**

| 경우 (1995-03-14) | chart.unknown | 기둥 수 | 기둥 | 비고 |
|---|---:|---:|---|---|
| **빈 칸 그대로** | **true** | **3** | `1:11, 5:3, 0:4` | `태어난 시각을 몰라요` 체크와 **완전 동일** |
| 몰라요 체크 | true | 3 | `1:11, 5:3, 0:4` | – |
| `오전 12:00` | false | 4 | `1:11, 5:3, 0:4, 0:0` | 빈 칸과 다름 |
| `오후 2:30` | false | 4 | `1:11, 5:3, 0:4, 7:7` | 빈 칸과 다름 |

- 클라 payload(빈 칸): `time:null · unknownTime:true` — base·사본 동일.
- 서버(라이브 읽기전용): `parse_draft_input(빈 페이로드)` → `time null · unknownTime true` → `_newyear_birth_arg` → `{time:null, unknownTime:true}`.
  라이브 `_screen_newyear` 를 **시주가 결과를 바꾸는 생일 1988-01-15** 로 실행: 빈 시각 html 10,639자(md5 `138caeab1b`, `癸 편재…삼합`, 돕는 0) vs `00:00` 10,725자(md5 `4ce3f34846`, `丙 정인… 돕는 불 기운`) → **빈 칸 ≠ 오전 00:00**.
- **v5 원본에서 실측한 표시·입력 버그 2건 → 사본에서 수정**
  | # | v5 원본(f26e7aec) | ny2990v5 사본 |
  |---|---|---|
  | ⓐ 시계 표시 | 시각 칸 비었는데 **`오전` 금색 선택**(`am:true pm:false`) | 선택 없음 + "**오전·오후를 먼저 골라 주세요**" |
  | ⓑ `2:30` 직접 입력 | blur에 **`오전 2:30`** 으로 바뀜 · payload `time:"02:30"·unknownTime:false` | 오류 "**오전인지 오후인지 함께 적어 주세요. (예: 오후 2:30)**" · 결과 안 만듦 · payload `null` |
  | ⓑ 시계 `30분`만 | **`오전 12:30`** | 아무 일 없음 |
  | ⓑ `1분 더하기`만 | **`오전 12:01`** | 아무 일 없음 |
  | ⓑ `오전`만 누름 | `오전 12:00` | `오전 12:00` (명시 선택) |
- `14:30`·`오전 12:00`·`오후 2:30` 은 수정 후에도 통과. 빈 칸은 여전히 `time:null·unknownTime:true`.
- 컷: [`captures/compare_clock_before_after.png`](captures/compare_clock_before_after.png)

## 5. ② 결과 칩 자간 — 오버레이 상단 표기와 통일

| | 글꼴 | 크기/굵기 | 자간 | 글자 폭 |
|---|---|---|---:|---:|
| 오버레이 상단 `.ov-eb` | Hahmlet | 11.5px / 700 | `.1em` = **1.15px** | 146.7px |
| 결과 칩 **전** `.ny-chip` (v5) | Pretendard | 10.5px / 800 | `.04em` = 0.42px | 117.56px |
| 결과 칩 **후** `.ny-chip` (사본) | **Hahmlet** | **11.5px / 700** | **`.1em` = 1.15px** | **146.7px** (= `.ov-eb`) |

- 규칙: `font:700 11.5px/1.4 Hahmlet,serif;letter-spacing:.1em;padding:3px 10px`
- 컷: [`compare_chip_before_after.png`](captures/compare_chip_before_after.png) · [`compare_ovlabel_vs_chip_after.png`](captures/compare_ovlabel_vs_chip_after.png)

## 6. 클로드 다음 판 메모 2건 (`1585976948604010568`) — 아직 미반영 (다음 판)
1. 990원에서 이어 온 손님(`?from990=`): 열리면 **9,900원 결제 카드로 바로** (지금은 무료 16칸을 처음부터 다시 내려야 함)
2. 제목이 「이은서님의 인연 / ·귀인 이야기」로 끊김 → **「이은서님의 / 인연·귀인 이야기」** 로 줄바꿈

## 7. 파일

| 파일 | 비고 |
|---|---|
| `ny2990v5_index.html` | 사본 본체 `5bff6e4f…` (v5 `f26e7aec…` + 까닭→이유 47 + ① 시계 + ② 칩) |
| `time_blank_check.json` | ① 실측 원자료 (클라 base_v5/v5사본 · 서버) |
| `metrics.json` | 캡처 실측 · v5 체크리스트 · ny_free(배지·흐림 높이) · 추출기 가드 · 무료 회귀 · 서버 1988-01-15 |
| `build_manifest.json` | 치환 16건(까닭→이유 5 + 칩 1 + 시계 10) · before/after md5 |
| `captures/` | 위 캡처 12장 |

## 8. 다음 단계
1. 클로드 통과 → v5 사본(＋`flow 24` 서버 반영) → `/var/www/paljagyeol/index.html`·`/opt/paljagyeol/pages-repo/index.html` 배포.
2. 확인 대기: 무료 배지 `2,990원` 중복(남김) · 총평 흐림 151.5px · `flow` 가드 24.
3. 로컬 전용 형준님 PDF는 `work/paljagyeol/ny2990-v2-qa-2026-12-25/private/hj_ny2990_v5_19970905.pdf` (qa·Discord 미업로드).
