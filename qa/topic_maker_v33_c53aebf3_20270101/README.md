# v33book(c53aebf3) 가상 인물 PDF 8종 — QA 검수본 (2027-01-01)

- 요청: Discord `#머니마니머니` 클로드 메시지 `1588336092317491321` (2027-01-01 08:20:34 KST)
- **격리 렌더 · 라이브/DB/main 무변경** · 실제 손님 정보 0건(가상 인물만) · 지출 0원

## 기준 파일

- 첨부 `v33book.zip`(5,366,388B · md5 `b84292e3f4e2ed9692f1dfd8d3054730`) 안 `topic_maker_v33.html` — md5 **`c53aebf34d6a997962ed95af19c3fc3a`** · **9,134,999B** ✓ (요청 값과 일치)
- 바탕 라이브: `/opt/paljagyeol/topic_maker_v2.html` `effb11710f803cf7944b5942171749fa` (9,131,125B) — 렌더 전후 그대로(무변경)
- `checkout/pdfgen.py` `63395fa7b10500fa957d061c5b9eaefd` · `checkout/templates/screen.html` `19bec856ecd072350dbf48c3ae7ee594` — 전후 동일
- 렌더: 서버 샌드박스 `/tmp/qa_v33_20270101/` 에서 `pdfgen.render_topic(order)` 를 v33 파일로 호출(`_topic_maker_path` 로 v33 지정, `pdf_assets`·`fonts2` 는 라이브 읽기 전용 심볼릭 링크). 작업 후 샌드박스 삭제 확인.
- 동적 쪽수 가드 `DEEP_BASE_2026` 그대로 통과(8/8). PDF는 손님 발송 0 · DB 쓰기 0.

### v32 → v33 코드에서 바뀐 곳 (19900줄 전수 비교)

1. `phWorkPhoto`: 여성(`x.male===false`)이고 재성이 아니면 `woman_`+`['tiger','monkey','','rooster','rabbit'][x.top]` · 재성(`top=2`)은 기존 `work_2`(남녀 악수) 그대로
2. `phArtPage(...)`: `name==='wealth_4' && male===true` 이면 `work_4` 사용
3. `phMoneyFlow` 가 `x.male` 을 `phArtPage` 로 넘김
4. 열두 달 그래프 x축 둘째 줄 라벨: 첫 막대이고 바로 뒤 막대와 같은 달이면 `월초`, 아니면 `월` (일반 레이어 + 딥 레이어 두 곳)
- 그 밖의 변경 없음(줄 단위 diff: 이 4곳 + 같은 문구가 든 딥 레이어 1곳뿐).

## 8종 (전부 19,800원)

| 파일 | 주제 | 성별 | 생년월일(양력·시각 모름·서울) | mrpGrpMax (`__DEEP_DOM`) | 쪽수 | 바이트 | md5 | 평면화 쪽 |
|---|---|---|---|---|---:|---:|---|---|
| `virtual_work_f_bigeop_19800_20270101.pdf` | 일·이직 (`work`) | 여성 | 1995-03-15 | 비겁 | 46 | 3,123,823 | `ec0d22774619032c55bd69246343b3b8` | 1, 3, 11, 14, 21, 39, 40, 46 |
| `virtual_work_f_siksang_19800_20270101.pdf` | 일·이직 (`work`) | 여성 | 1990-05-20 | 식상 | 46 | 3,136,327 | `38e9f765f2c31f87f4e42606786ce295` | 1, 3, 11, 14, 21, 39, 40, 46 |
| `virtual_work_f_jaeseong_19800_20270101.pdf` | 일·이직 (`work`) | 여성 | 1988-01-05 | 재성 | 46 | 3,172,372 | `f29ecd1235ffcfbc4856e984b0fbdb8f` | 1, 3, 11, 14, 21, 39, 40, 46 |
| `virtual_work_f_gwanseong_19800_20270101.pdf` | 일·이직 (`work`) | 여성 | 1992-11-03 | 관성 | 46 | 3,127,054 | `7096ee4082ab0403b9941ac16d174ee4` | 1, 3, 11, 14, 21, 39, 40, 46 |
| `virtual_work_f_inseong_19800_20270101.pdf` | 일·이직 (`work`) | 여성 | 1989-03-10 | 인성 | 46 | 3,163,344 | `7ed0708fc9f959a6f07487356158e669` | 1, 3, 11, 14, 21, 39, 40, 46 |
| `virtual_work_m_19800_20270101.pdf` | 일·이직 (`work`) | 남성 | 1990-07-22 | 비겁 | 46 | 3,125,474 | `e2471932dde926e7ab8e80ed12ed4765` | 1, 3, 11, 14, 21, 39, 40, 46 |
| `virtual_wealth_m_19800_20270101.pdf` | 재물·돈길 (`wealth`) | 남성 | 1986-04-12 | 식상 | 48 | 2,954,629 | `06b2af6e585e0824d4558f6481de0869` | 3, 16, 22, 41 |
| `virtual_love_f_19800_20270101.pdf` | 연애·결혼 (`love`) | 여성 | 1995-03-15 | 비겁 | 46 | 2,887,751 | `d7f013dcbf6d38fcb0598e32655f3e9c` | 3, 11, 13, 17, 39, 40 |

모든 쪽 크기 `293.04×520.08pt`(390×693px) · 상황·고민 3개는 v32 19,800원과 같음(일 「이직을 생각하고 있어요」 · 재물 「직장에서 월급 받아요」 · 연애 「지금은 혼자예요」).
- 성별·생년월일은 8종 모두 다르게 골랐다. `work_f_*` 5종은 `mrpGrpMax` 가 비겁·식상·재성·관성·인성 각각 하나씩 나오도록 생년월일을 코드로 스캔해 고른 것(가상 인물).
- `love_f` 와 `work_f_bigeop` 은 v32에서 쓴 기준 인물과 같은 1995-03-15 여성(비교용).

## 검수 결과 — 8/8 PASS

| 케이스 | 쪽수 | 동적 가드 (base + deep + 달 + 다섯 해 + 고민 답 = 합) | PDF 넘침 | 빈 쪽 | 깨진 이미지 | DOM 넘침(PAGE.over) | pageerror | CARDGEN_GUARD | phone danger | 경고 |
|---|---:|---|---:|---:|---:|---|---:|---|---:|---:|
| `work_f_bigeop` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 0 |
| `work_f_siksang` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 0 |
| `work_f_jaeseong` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 0 |
| `work_f_gwanseong` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 0 |
| `work_f_inseong` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 0 |
| `work_m` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 0 |
| `wealth_m` | 48 | 17 + 14 + 12 + 2 + 3 = 48 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 4 |
| `love_f` | 46 | 18 + 11 + 12 + 2 + 3 = 46 | 0쪽 | 0 | 0 | 0쪽 | 0 | 0 | 0 | 3 |

- **CARDGEN_GUARD 0 · pageerror 0 · 생성 중단 0** — 8종 모두 `#pr` 활성(정상 생성)까지 도달.
- **PDF 넘침 0 · 빈 쪽 0 · 깨진 이미지 0 · `undefined`/`NaN`/`[object` 0 · DOM `.dp` 넘침(`window.__DEEP_OVER`) 0** — 8종 전 쪽.
- **휴대폰 PDF 위험**: `_phone_check_pdf` danger 0(8종) · 위험 쪽은 평면화(표의 평면화 쪽).
- `console_errors` 의 `Failed to load resource: net::ERR_FAILED` 2건은 외부 CDN 차단(로컬 폰트 대체)로 v32와 같은 상시 항목.

### 경고(CARDGEN_WARN) — 넘침 아님 · v32와 동일

- `wealth_m`: 4~7·9~10쪽 「한마디」 위·아래 여백 9.7px(<14px) — v32 `wealth` 19800·9900과 같은 쪽·같은 값.
- `love_f`: 37쪽 「해 보기·피하기」 여백 4px, 38쪽 카드 10px — `8~11px 통과` 경고, v32 `love` 19800과 같은 쪽·같은 값.
- 일 6종: 경고 0.

## 클로드 요청 확인 항목

### ① 일 11쪽 — 여성, 비겁~인성 5가지가 서로 다른 사람 그림 ✓

| mrpGrpMax | 생년월일 | 11쪽 그림 | 11쪽 문안 「가장 센 …」 | 캡처 |
|---|---|---|---|---|
| 비겁 | 1995-03-15 | `woman_tiger.jpg` | 가장 센 비겁 — 끝까지 버티는 힘을 앞세워요 | `shots/work_f_bigeop_p11_photo.png` |
| 식상 | 1990-05-20 | `woman_monkey.jpg` | 가장 센 식상 — 만든 것을 보여 주며 말해요 | `shots/work_f_siksang_p11_photo.png` |
| 재성 | 1988-01-05 | `work_2.jpg` | 가장 센 재성 — 해낸 일을 숫자로 보여 줘요 | `shots/work_f_jaeseong_p11_photo.png` |
| 관성 | 1992-11-03 | `woman_rooster.jpg` | 가장 센 관성 — 맡은 일을 지켜 낸 이야기를 해요 | `shots/work_f_gwanseong_p11_photo.png` |
| 인성 | 1989-03-10 | `woman_rabbit.jpg` | 가장 센 인성 — 배운 것과 자격을 앞세워요 | `shots/work_f_inseong_p11_photo.png` |

- 6종 한눈에 비교(그림 원본 ↔ PDF 11쪽): **`verify_p11_montage.jpg`** (마지막 칸 `work_m` 은 남성 → `work_0`).
- 11쪽 캡션 글자 확대: **`verify_p11_captions.jpg`** — 5종 모두 「가장 센 비겁/식상/재성/관성/인성」과 「일의 별 …」이 사람마다 다르게 나온다.
- **재성은 기존 남녀 악수 그림(`work_2`) 그대로** ✓ (v33 코드가 재성만 `work_` 유지).
- 참고: 여성 재물 쪽은 이번 8종에 없어 렌더로 확인하지 않았다.

### ② 일 14쪽 여성 — `woman_dragon` 그림 ✓ / ⚠ 함께 봐야 할 것: 이 쪽 문안이 v32와 달라짐

- 여성 5종 14쪽 그림 = **`woman_dragon`** ✓ · 남성 1종 = `interview`(기존). 캡처 `shots/work_f_*_p14_photo.png`, 비교 `verify_p14_montage.jpg`.

- ⚠ **v33 여성 14쪽은 제목·문안이 v32와 다르다(그림만 바뀐 게 아님).** 딥 캡션 레이어가 14쪽을 그림 파일 이름 `img[src*="interview"]` 로 찾는데(`D25_CAP_PLAN.work` 의 `{keyImg:'interview', key:'면접', newTitle:'처음 만나는 자리의 나'}`), 여성은 그림이 `woman_dragon` 이라 그 쪽을 못 찾는다(`window.__DEEP25_CAP` 의 `면접` 항목 `found:false` — 로컬 `evidence/capcheck_result.json`).
  - **v32(여성 1995-03-15) 14쪽**: 제목 「처음 만나는 자리의 나」 + 「첫인상은 乙(을)이, 분위기는 己(기)가 만들어요」 3상자(乙 일간 · 달 위 己 편재 · 옆은 관성) — `shots/compare_v32_work_19800_p14.png`
  - **v33(여성 5종) 14쪽**: 제목 「이직 면접에서 조심할 점」 + 번호 1·2·3 세 줄(옮기려는 이유는 하고 싶은 일로 말해요 / 지금 회사에서 해낸 일 세 가지를 적어 가요 / 언제부터 나올 수 있는지 날짜로 답해요) — `shots/work_f_bigeop_p14_photo.png`
  - **v33 남성(`work_m`) 14쪽**: v32와 같은 딥 캡션 그대로 「처음 만나는 자리의 나」 — `shots/work_m_p14_photo.png`
  - **목차**: 남성은 `12 처음 만나는 자리의 나 14쪽` 가 있지만, 여성 5종 목차에는 이 줄이 없다(목차 30줄 → 29줄, 뒤 번호가 12부터 하나씩 당겨짐. 쪽번호 자체는 실제 쪽과 맞음).
  - 같은 딥 레이어의 다른 항목(`빛`=11쪽 내가 빛나는 자리, `방위`, `쉼`, `흔들`, `장면`)은 여성도 `ok:true` 로 정상 적용됐다. 문제는 14쪽 면접 항목 하나뿐.
  - 클로드 판단 필요: ① 여성 14쪽도 「처음 만나는 자리의 나」 문안이어야 하면 `d25capFind` 가 `woman_dragon` 도 찾게 고쳐야 함(이번 파일에는 없음). ② 「이직 면접에서 조심할 점」 문안이어도 좋으면 그대로 합격.

### ③ 재물 35쪽 남성 — `work_4` ✓

- `wealth_m` 35쪽 「등불 아래 한 해의 살림」 그림 = **`work_4`**(등불 아래 장부 쓰는 남자). 캡처 `shots/wealth_m_p35_art.png`, 비교 `verify_wealth_p35_montage.jpg`.
- 코드 조건이 `male===true` 일 때만 `work_4` 로 바꾸므로 **여성 재물은 기존 `wealth_4` 그대로** — 다만 이번 8종에는 여성 재물이 없어 렌더로는 확인하지 않았다(코드 확인만).

### ④ 열두 달 그래프 첫 칸 「1월초」와 「1월」 ✓

- 8종 모두 그래프 x축이 **첫 막대 `1` 아래 `월초`, 두 번째 막대 `1` 아래 `월`** 로 갈린다.
  - 일 6종 20쪽 · 재물 21쪽 · 연애 16쪽 (3.0배 캡처 `shots/*_pNN_monthgraph.png` 8장)
  - 텍스트 추출에도 `1 월초` / `1 월` 이 그대로 잡힘(`evidence/qa_verification.json` → `graph_has_1wolcho` 8/8 true)
- 월 쪽 제목은 v32 그대로 `2027년 1월 초 · …` / `2027년 1월 · …`, 뒤 문안도 `1월 초의 이야기…` 그대로.
- v32 그래프(라벨 `1월` 하나) 비교: `shots/compare_v32_love_19800_p16_monthgraph.png` · `shots/compare_v32_work_19800_p20_monthgraph.png`

## v32와 같은 인물(1995-03-15 여성) 비교

- **일** v32 `work_19800` ↔ v33 `work_f_bigeop`: 46쪽 그대로. 글 텍스트 차이는 20쪽 그래프 라벨에 `초` 1글자 삽입 + 목차 14쪽 줄 빠짐(위 ②)뿐. 그림은 11쪽 `work_0`→`woman_tiger`, 14쪽 `interview`→`woman_dragon`.
- **연애** v32 `love_19800` ↔ v33 `love_f`: 46쪽 그대로. 글 텍스트 차이는 16쪽 그래프 라벨에 `초` 1글자 삽입뿐. 그림 변화 없음(love 코드 무변경).

## 이 폴더

- `virtual_<case>_19800_20270101.pdf` × 8 — 본문 PDF
- `contact_<case>.jpg` × 8 — 전 쪽 콘택트시트(8열 · 195×346 · 쪽 번호)
- `shots/` — 81장: 표지·목차 16 · 1월 초/1월 두 쪽 16 · 답 24 · 그래프 8 · 일 11·14쪽 12 · 재물 35쪽 1 · v32 비교 4
- `verify_p11_montage.jpg` · `verify_p11_captions.jpg` · `verify_p14_montage.jpg` · `verify_wealth_p35_montage.jpg` — 그림 원본 ↔ PDF 대조
- `PAGE_INDEX.md` — 8종 쪽별 제목 목차 (그림쪽 표시)
- `README.md` — 이 문서

## 재현 · 증적 (로컬 작업 폴더 `work/paljagyeol/v33book-c53aebf3-qa-2027-01-01/`)

- `scripts/scan_dates.py` — 서버 샌드박스에서 v33 쪽 `read()→chart()→__deepSyncVals()→__DEEP_DOM` 로 후보 생년월일 스캔(비겁~인성 5그룹)
- `scripts/srv_gen_v33.py` · `scripts/run_srv_v33.py` — 샌드박스 렌더·회수 · `scripts/local_qa_v33.py` — 콘택트시트·캡처 · `scripts/verify_v33.py` · `scripts/build_v33_docs.py` · `scripts/srv_capcheck_v33.py` — 딥 캡션 적용 확인
- `evidence/result_<case>.json` — 렌더·가드·쪽별 QA·전 쪽 텍스트 · `evidence/qa_verification.json` · `evidence/capcheck_result.json` · `evidence/local_qa_summary.json` · `evidence/live_after_check.txt`
- 라이브 서버 파일·DB·GitHub `main` 무변경. 이 폴더는 `qa` 브랜치에만 올렸다.

