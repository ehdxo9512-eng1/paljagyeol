# 📦 2027 신년 결 — 번역용 글 전수 추출 + 사람 얼굴 그림 전수 확인 (2026-12-27 09:38~ KST)

> **라이브 무변경** · 읽기 전용 조사 · 기준 라이브 2026-12-27 **09:38:54 KST** 서버 실측

## 0. 기준 라이브 (서버 md5 실측)

| 파일 | 경로 | md5 | 크기 |
|---|---|---|---|
| `index.html` | `/var/www/paljagyeol/index.html` = `/opt/paljagyeol/pages-repo/index.html` | **`a03f802ea66ab59f02abb7bdccf7c2d3`** | 1,064,075B |
| `topic_maker_v2.html` | `/opt/paljagyeol/topic_maker_v2.html` | **`2d7b0c1e8376f42cdbbaa7a5efdd6a51`** | 8,254,935B |
| `newyear_report.html` (PDF 템플릿) | `checkout-server/checkout/templates/` | `69ec115336cf93df1512c5b6eb363453` | 7,436B |
| `newyear_screen.html` (유료 화면 래퍼) | `checkout-server/checkout/templates/` | `6f8e84149b9be47327f2d403e702273d` | 1,529B |
| `pdfgen.py` | `checkout-server/checkout/` | `9b2fa0016e15a0e696c9cd501d424cf9` | 79,710B |
| `latpeed.py` | `checkout-server/checkout/` | `35052c46856c29449c52eac636a6ac49` | 107,438B |
| `config.py` / `app.py` | `checkout-server/checkout/` | `3aa16be5…` / `39418ff9…` | `paljagyeol-checkout` **active** |

- **`topic_maker_v2.html`(2d7b0c1e) 안에는 "신년"이 0건** — 2027 신년 화면·계산·데이터(`NY`, `NYS`, `NY1990`, `NYDEEP`, `NYDAY`, `NYPLUS`)은 전부 **`index.html`** 안에 있음. 그래서 신년 문자열 추출은 `index.html`(무료 화면 + 유료 결과) + `newyear_report.html`(PDF 템플릿) + `newyear_screen.html`(유료 화면 래퍼)에서 했습니다.
- 참고: 현재 라이브 `newyear_990`은 config상 **`deliverable: "screen"` (`화면으로 보기 · PDF 없음`)** — 고객에게 보내는 것은 결제 후 화면(`newyear_screen.html` + `#nyRes` HTML)이고, `newyear_report.html` PDF 템플릿은 지금 주문 경로에는 쓰이지 않음(렌더하면 3쪽). 아래 PDF 쪽수·그림 계수는 이 템플릿으로 실제 렌더해서 확인함.

## 1. 산출물

| 파일 | 내용 |
|---|---|
| **`newyear_strings.json`** | **전수 사전** — ID **1,276개** · 고유 한국어 문구 **1,162개**. 각 항목 `{id, ko, surface, pdf, group, where, note}` + `meta`(라이브 md5·surface 설명·PDF 필드 매핑·i18n_v3 기존 번역) |
| `newyear_free_pdf_strings.md` | **JA/EN 번역 바로 착수용** — 무료 화면 + 유료 PDF + 유료 화면 래퍼 + 공용 UI **251개 ID**(고유 242) 표. `i18n_v3` 열(이미 번역된 것) 포함 |
| `newyear_strings.md` | 전체 1,276개 ID 표(그룹별) |
| `out/tables_raw.json` | 라이브 `index.html`에서 덤프한 신년 데이터 테이블 원본 |
| `out/rendered/screen_render.json` · `newyear_free_390.png` · `newyear_paid_390.png` | 라이브 `index.html` 사본을 Playwright 390×844로 실제 렌더(무료·유료)한 DOM 텍스트·이미지 목록 |
| `out/rendered/newyear_live_render.pdf` · `newyear_pdf_check.json` · `newyear_live_p1~3.png` | 라이브 `pdfgen.render_newyear`로 실제 렌더한 2027 신년 PDF(3쪽)와 쪽별 이미지 수 |
| `out/rendered/icon_newyear_preview.png` | 인기 탭 신년 아이콘(`assets/popular/icon_newyear.webp`) 확인용 |
| `scripts/` | `fetch_live.py` · `fetch_templates.py` · `dump_tables.js` · `dump_literals.js` · `extract_newyear.py` · `make_md.py` · `render_screen.py` · `render_newyear_pdf.py` |

## 2. 추출 범위·개수 (`newyear_strings.json`)

`surface`별:

| surface | 뜻 | ID 수 | 고유 문구 | 이미 i18n_v3에 있음 |
|---|---|---:|---:|---:|
| `free` | 결제 전 무료 화면(홈 신년 카드·인기·오늘/꿈 CTA·신년 오버레이 입력·무료 미리보기 글) | 66 | 61 | 20 |
| `free+paid` | 무료·유료 모두에 나오는 글 (NY 십성 총평, NYS.0, NY1990.A[0] 등) | 135 | 135 | 1 |
| `paid_pdf` | 유료 PDF 템플릿 고정 글 (`newyear_report.html`) | 14 | 13 | 0 |
| `paid_web` | 유료 화면 래퍼 고정 글 (`newyear_screen.html`) | 4 | 4 | 0 |
| `shared` | 신년 오버레이가 함께 쓰는 공용 UI(시각 고르기·생년월일 검증·`PAYNOTE`) | 32 | 32 | 6 |
| `paid` | 결제 후 유료 결과(웹 `#nyRes` nyPaid=true)에만 나오는 풀 — PDF에는 `pdf:true`만 인쇄 | 1,025 | 934 | 9 |
| **합계** | | **1,276** | **1,162** | **36** |

- `pdf: true` = **94개 ID** — PDF 3쪽에 실제로 인쇄될 수 있는 글.
- **번역 먼저 할 묶음(무료+PDF+공용 UI) = 251개 ID(고유 242), 이 중 27개는 i18n-v3 사전에 이미 번역 있음 → 새로 옮길 것 약 215개.**
- 유료 전용 1,025개 중 큰 풀: `NYDEEP` 깊은 글 343(십성×주제×달: 제목·설명·예시·해 볼 것·멈출 것) · 화면 템플릿 리터럴 282 · `NY1990` 다섯 갈래·네 계절 207 · `NYP/NYC/NYF/NYD/NYM/NYS` 등.

### ID 규칙
- `NY.{십성}.t/b/c` — 2027년 한 해 총평 제목/본문/조심할 것 (10 십성 × 3)
- `NYS.{십성}.0~2` · `NYP.{십성}.title/steps.0~2` · `NYC.{십성}.title/wrong/tips.0~1` · `NYM/NYF/NYD.{십성}.0~2`
- `NY1990.K.0~4` · `NY1990.A.{십성}.{0~4}.{0~2}` · `NY1990.S.{계절}.{lv}.{0~1}` · `NY1990.R.{십성}` · `NY1990.P.{십성}`
- `NYDEEP.X.{S|B}.{wealth|work|relation|love}.{십성}.{0~4}` (0 제목·1 설명·2 예시·3 해 볼 것·4 멈출 것) · `NYDEEP.H.{십성}.0~1` · `NYDEEP.Z.0~2`
- `NYDAY.T.{십성}.h/go` · `NYDAY.GO.{십성}`
- `NYPLUS.WORD.{십성}` · `BAR.months.legend.*`
- `scr.{함수}.{번호}` = 신년 화면 코드 리터럴(문장 틀) · `dat.{함수}.{번호}` = 데이터 코드 리터럴
- `entry.*`(입구) · `free.overlay.*`(오버레이 입력) · `paid_pdf.*` · `paid_screen.*` · `shared.*`

### 검증 (빠짐없이)
1. **정적**: 라이브 `index.html`의 신년 코드 블록(무료 화면 L5588–5860 · 데이터 L2797–2863)의 한국어 문자열 리터럴 **전부**가 사전에 있음 — 빠진 리터럴 0(단, `NYDAY.T` 10개는 `|`로 갈라 `.h`/`.go`로 저장, 한자 `財業友情休` 5자는 한국어 아님으로 제외). 데이터 테이블 리프 805개 전부 사전에 있음.
2. **실제 렌더 대조**(Playwright 390×844, 1997-09-05 · 시간 모름):
   - 무료 입력 화면 48줄 → 미커버 **0줄**
   - 무료 결과 화면 52줄 → 미커버 **0줄**
   - 유료 결과 화면 572줄 → 미커버 **0줄**
   (처음에 그래프 범례 `보통 달` 1개가 빠져 있어 `BAR.months.legend.*` 5개를 추가해서 0으로 맞춤)
3. PDF 템플릿(`newyear_report.html`)의 고정 한국어 12줄 → 전부 사전에 있음.

### 무료 화면 vs 유료 결과 구분
- **무료 화면**: 오버레이 입력(태어난 날·양력/음력·년/월/일·윤달·태어난 시각·`2027년 한 해 결 보기`·안내), 무료 미리보기(총평 제목 + 첫 문장 + 모자이크 자리표시, `2027년, 나에게 한 줄씩` 5갈래 첫 줄, 비교적 밝게 잡히는 달 1개, 두 칸 잠금, 열두 달 잠금 카드, `2,990원으로 열두 달 펼쳐 보기`).
- **유료 PDF (3쪽)**: 표지 1쪽(제목·forline·총평·조심할 것·밝게 잡히는 달·`이 PDF 보는 법`·안내·주문번호) + `2027년 열두 달 — 나머지 열한 달`(1쪽) + `2027년 열두 달 — 이어서` + 요약 그리드(1쪽). 데이터 필드 매핑은 `newyear_strings.json`의 `meta.pdf_field_map` 참고.
- **유료 웹 결과**: PDF 내용 + `다섯 갈래로 보는 2027년`(NY1990.A 3줄) + `열두 달의 힘` 그래프 + 두 칸(밀고 나갈 것/주의할 달: NYP/NYC, nyReason, NYDAY 좋은 날·비켜 갈 날) + `네 계절을 이렇게 보내요` + 열두 달 깊은 글(NYDEEP.X 4주제 4행·좋은 날·해 볼 것) + `올해 나와 한 약속`.

## 3. 사람 얼굴/인물 그림 전수 확인 ★

| 화면/책 | 그림 | 파일명 | 위치(쪽/자리) | 크기 | 사람/얼굴 |
|---|---|---|---|---|---:|
| **유료 PDF 책** (`newyear_report.html`) | **이미지 0장** | — | 1·2·3쪽 모두 `get_images()` 0 | — | **0장 (얼굴 0)** |
| 무료 화면 (오버레이·무료 미리보기) | 0장 | — | `#nyRes img` = [] | — | 0 |
| 유료 웹 결과 (결제 후 `#nyRes`, 재열람 화면도 같은 HTML) | 1 | **`img/guide_cover.jpg`** | 맨 위 `.nx-cover`(총평 위) | 810×1440 | **인물 1명 — 동양 여성(한복·등불을 든 모습), 얼굴 있음** |
| 유료 웹 결과 | 1 | **`img/lantern_end.jpg`** | 맨 끝 `.nx-end`(약속 아래) | 810×1440 | 사람 없음(등불·한옥 마당) — 0명 |
| 인기 탭 신년 입구 아이콘 | 1 | `assets/popular/icon_newyear.webp` | 인기 화면 카드 | 512×512 | 사람 없음(해·구름·등불) — 0명 |

- **PDF 렌더 실측**: `out/rendered/newyear_live_render.pdf` — **3쪽**(표지 1 + 열두 달 2), 쪽별 이미지 `[0, 0, 0]`, **총 이미지 0장** (`newyear_pdf_check.json`).
- **결론**:
  - **신년 책(PDF) 안에는 사람 얼굴/인물 그림이 0장** → EN PDF는 그림 교체 없이 바로 오픈 가능.
  - 단, **결제 후 웹 결과 화면 맨 위에 `guide_cover.jpg`(동양 여성 1명, 얼굴 있음) 1장**이 있음. EN 고객이 보는 웹 결과까지 서양인 그림으로 맞추려면 이 **1장만 교체**하면 됨(나머지 `lantern_end.jpg`·아이콘은 사람 없음).
  - 무료 화면에는 이미지 자체가 0장.
  - 참고로 `guide_cover.jpg`는 다른 리포트(guide_*)에서도 쓰는 공용 상상화.

## 4. 다음 단계 메모
- 클로드 JA 번역은 `newyear_free_pdf_strings.md`(251 ID)부터 시작하면 되고, 유료 웹까지 번역할 때는 `newyear_strings.json`의 `surface: "paid"` 1,025개(고유 934)를 이어서.
- `i18n_v3` 필드가 있는 36개는 i18n-v3 사전(`proto_dict_v3.T`)의 JA/EN 번역을 그대로 재사용 가능(가격 `¥680`/`$4.99` 반영본).
- 무료 화면 문구 중 `한 해 총평과 열두 달 전체는 2,990원으로 펼쳐져요.` 등 27개는 v3 사전에 이미 번역이 있음(자동 재사용).
- 이 작업은 추출만 했고 **라이브 파일은 한 바이트도 바꾸지 않았습니다.**
