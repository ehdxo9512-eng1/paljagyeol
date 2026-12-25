# deep_v25 최종 사본 QA — 재물·인연 4부 → 연애·일 4부 → 990원 5주제 8쪽 (2026-12-25 21:20 KST)

> **라이브 무변경** — 이 폴더는 사본 검증만입니다. `/opt/paljagyeol/*` · `pages-repo` · `ALLOW` · `PJ_HOLD` · `orders` DB 는 손대지 않았습니다.
> 기반: `topic_maker_v2.html` md5 **`fd653427a02ca41ccc765f2d2975cb5a`** (20:05 라이브 = v20 990 사본)
> 작업 폴더: `work/paljagyeol/deep-v25-2026-12-25/`

## 1. 사본 구성

- **`deep_v25.zip`** md5 **`3012846b44e4a75d56726ef2db566f47`** — **20:34 KST 최종(v2)** · 16파일
  - 20:28(v1, `3d1bb402…`)과 차이: `days.js` 3줄만 — 일 편관 「무거운 일 맡겠다고 하기」→「까다로운 면접과 발표 보기」 · 임신 정인 「가까운 어른의 손 빌리기」→「서로 어깨 주물러 주기」 · 임신 편인 「한방에서 저마다 쉬기」→「한방에서 말없이 함께 쉬기」
  - 원본: `deep-v25-2026-12-25/v2/deep_v25.zip` / `v2/extracted/` (zip == 폴더 16파일 바이트 일치)
- **사본 HTML** `topic_maker_v2.deep25.html` md5 **`592b5cf6da45e2718013a473b9765e99`** (7,915,687B)
  - 기반 `fd653427` + deep_v25 모듈 15개(`ending.js` 제외) + **서버 ending.js** (기준 html `deep-js` 안의 것 그대로, `까닭→이유` 2곳 치환) + `deep25-layer.js`(`c18a4cd5…` → 빌드 후 0 까닭)
  - **까닭 → 이유**: 조사 포함 전수 치환 — `까닭이에요→이유예요` · `까닭으로→이유로` · `까닭이→이유가` · `까닭을→이유를` · `까닭은→이유는` · `까닭과→이유와` · `까닭에→이유에` · `까닭도→이유도` · `까닭만→이유만` · 나머지 `까닭→이유`
  - **읽기용 블록 0건 · L14925 `var __code` escaped 문자열 0건 · 전체 0건** (치환 전 200 → 0: 기준 html 잔여 253 중 deep_v20 모듈 53·layer 2는 deep_v25 교체로 사라지고 나머지 198 + 서버 ending 2 = 200)
  - `page.js` `PAGE.fit` 은 `.dp:not(.dy)` — DAYS 날짜 쪽(`.dp.dy`)은 글자 크기를 다시 고르지 않음 (클로드 지시)
- **빌드/검증 스크립트**: `deep-v25-2026-12-25/scripts/` — `make_layer.py` · `build_deep25_html.py` · `probe_deep25.py` · `render_deep25.py` · `check_toc_deep25.py` · `verify_deep25.py` · `verify_990_deep25.py` · `make_captures_deep25.py`

### deep_v25 반영 (클로드 지시 그대로)
1. **DAYS — 「이날 …」 쪽 전체 교체** (`DAYS.html(topic, q, {from,to,today,st}, n, total)` + `DAYS.css`)
   - 제목이 「이날 지원·면접·제안하기 좋아요」(일) · 「이날 약속 잡아요」(연애) · 「둘이 쉬기 좋은 날」(임신) 인 옛 달력/카드 쪽을 통째로 교체
   - `from/to` = 지금 쓰는 **힘이 붙는 달** 날짜 그대로 (일 2027-11-08~12-06 · 연애 2027-03-06~04-04 · 임신 2026-12-25~2027-01-04) · `today` = 오늘(KST) · 연애 `st` = 만나는 중·부부 `couple`, 헤어짐 `rest`, 나머지 `''`
   - **덮어쓰기 차단**: 옛 엔진 `CALDAY` 덮어쓰기 문장(`spans.forEach(... textContent=days[i] …)`)과 `FIXLOVE.day(SIT,dow,i)` 덮어쓰기를 각 1곳 제거(주석 대체) · 임신 `pDate` 쪽은 페이지 전체가 DAYS.html 로 바뀜
   - **DAYS.make 글자 대조**: 사본에서 난 날짜 쪽 본문(날짜·사유 why·할 일 head.go) 이 `DAYS.make` 결과와 글자까지 같은지 검사 → **love · work · baby_p1 전부 `ok: true · miss []`**
2. **CAP — 그림·그래프 쪽 글 교체** (`CAP.lines` / `CAP.boxes` + `CAP.css`)
   - `그림 아래 옛 글은 상자와 초록·빨강 칸까지 모두 빼고` CAP 만 넣음 · 글씨는 줄이지 않고 **그림 높이만 줄임** (방위 지도 268→170/152 · 살림 350 · 그릇 390→378)
   - CAP 클래스는 `.c25-*` 로 이름을 바꿔(`.cap25` 안) 옛 `.cp` 규칙과 섞이지 않게 함 (`#strip.typemd .cap25 …`)
   - `흔들` 그림 위 글 = `o.pic` (마음/일/돈/말의 물결) · `쉼` q2 = 쉬어 갈 달 2 + 「비가 그치면」 날짜 · `살림` q2 = 힘이 붙는 달 3(12월·6월·11월) + 쉬는 달 2(1월·10월)
   - **면접 쪽 제목 → 「처음 만나는 자리의 나」** (쪽 제목 + 목차 + 9,900원 trim 제외 목록)
3. **쪽수 가드**: DAYS 쪽은 deep 이 아니라 그림·그래프(고정 쪽)로 셈 → `DEEP_BASE_2026` 그대로 통과 (쪽수 변동 0)

## 2. 1차 — 재물·인연 4부 (통과)

| 파일 | 쪽 | deep·달·다섯해·답·고정 | guard | over | phone_chk | toc | pn | 까닭 | md5 |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| **`wealth_19800.pdf`** | **44** | 15·12·2·3·12 | PASS | `[]` | **0** | 0 | 0 | 0 | `719e4712ea874f15a4b9638b03df9dee` |
| **`wealth_9900.pdf`** | **38** | 12·12·2·1·11 (days 0) | PASS | `[]` | **0** | 0 | 0 | 0 | `142d9345cd92ec4566503fe7bc1862dc` |
| **`relation_19800.pdf`** | **38** | 11·12·2·3·10 | PASS | `[]` | **0** | 0 | 0 | 0 | `8a59fb4fb3618b679ff6f294684d0be0` |
| **`relation_9900.pdf`** | **32** | 8·12·2·1·9 | PASS | `[]` | **0** | 0 | 0 | 0 | `ce131d9977a8cd57f97c5c0253c951bb` |

- 재물 CAP 5곳: 그릇(p8) · 새는길(p11) · 살림(p31) · 흔들(p37, pic=「돈의 물결이 높을 때는 지갑부터 닫아요」) · 쉼(p18) — `cap_wealth_5p.png`
- 인연 CAP 2곳: 흔들(부딪히기 쉬운 때 p32) · 쉼(p14) — `cap_relation_2p.png`
- 인연 다섯 해 동점 1줄 유지 (`relation_19800 p27 · relation_9900 p25`)
- 대표 캡처: `p1_4books.png` · `toc_4books.png` (1쪽 표지·2쪽 목차)

## 3. 2차 — 연애·일 4부

| 파일 | 쪽 | deep·달·다섯해·답·고정 | guard | over | phone_chk | toc | pn | 까닭 | md5 |
|---|---:|---|---|---|---:|---:|---:|---:|---|
| **`love_19800.pdf`** | **41** | deep 11 + days 1 · 12·2·3 · 고정 13(days 포함) | PASS | `[]` | **0** | 0 | 0 | 0 | `032516ca95bb19cfd36880315db56264` |
| **`love_9900.pdf`** | **33** | deep 7 + days 1 · 12·2·1 · 고정 11(days 포함) | PASS | `[]` | **0** | 0 | 0 | 0 | `3b0f7d376995e6d267e5e1844923b542` |
| **`work_19800.pdf`** | **41** | deep 11 + days 1 · 12·2·3 · 고정 13(days 포함) | PASS | `[]` | **0** | 0 | 0 | 0 | `2a89c017667d363dd63e11cc96c4b35c` |
| **`work_9900.pdf`** | **31** | deep 8 + days 1 · 12·2·1 · 고정 8(days 포함) | PASS | `[]` | **0** | 0 | 0 | 0 | `25952eabd5f480aadf459a34bdddfe8e` |

- 연애 DAYS: p10 (19800·9900) `2027년 3월` 5일 + 피할 날 2 — `days_love_9900_p10.png`
- 일 DAYS: p8 (19800·9900) `2027년 11월` 5일 + 피할 날 2 — `days_work_9900_p08.png`
- 연애 CAP 4곳: 방위(p9) · 흔들(p34) · 장면(p35) · 쉼(p12) — `cap_love_4p.png`
- 일 CAP 6곳: 빛(p6) · 방위(p7) · 면접→**처음 만나는 자리의 나**(p9) · 쉼(p16) · 흔들(p34) · 장면(p35) — `cap_work_6p.png` · `cap_work_09_first_meet.png`
- 대표 캡처: `p1_love_work.png` · `toc_love_work.png`

## 4. 990원 5주제 8쪽 (화면 · `_screen_topic_990`)

| 주제 | 쪽 | pn | 그림 | hold/CTA | 390 sw | 360 sw/cw | 오류 | h2 |
|---|---:|---:|---:|---|---:|---|---|---|
| 재물 | 8 | 0 | 2/2 | CTA ON | 390 | 360/360 | 0 | …등불 아래 한 해의 살림 · **돈이 새는 이유** |
| 인연 | 8 | 0 | 2/2 | CTA ON | 390 | 360/360 | 0 | …힘이 붙는 세 달 · 곁에 둘 사람, 거리 둘 사람 |
| 연애 | 8 | 0 | 2/2 | hold | 390 | 360/360 | 0 | …**이날 약속 잡아요**(DAYS 6/8) |
| 일 | 8 | 0 | 2/2 | hold | 390 | 360/360 | 0 | …**내가 빛나는 자리**(CAP) · **이날 지원·면접·제안하기 좋아요**(DAYS) |
| 임신 | 8 | 0 | 2/2 | hold | 390 | 360/360 | 0 | …**둘이 쉬기 좋은 날**(DAYS) · **내가 지치는 이유** |

- 990 화면 5주제 모두 **까닭 0** · 금지어(다음 화·1화·2화) 0 · 요약줄 13.5px / 14px `rgb(232,202,130)` 그대로
- 사본 `cs/checkout/pdfgen.py` — 20:05 라이브 pdfgen(`4013990f`) + `SCREEN_END_TXT` 재물·임신 `까닭→이유` 2곳 (라이브는 아직 까닭 그대로 — 아래 5번)
- 캡처: `990/990_deep25_<topic>_8p.png`(8쪽 몽타주 5장) · `990/990_*_days.png` · `990/990_*_iyu.png` · `990/990_work_04_vit.png` · `990/990_wealth_05_salim.png`

## 5. `까닭` 잔여 전수 스캔 (21:18~21:20 KST)

| 대상 | 까닭 | 비고 |
|---|---:|---|
| deep_v25 원본 16모듈 | **0** | 클로드가 57곳 치환 완료 |
| **사본 `topic_maker_v2.deep25.html`** | **0** | 읽기용 블록 0 · L14925 `__code` 0 |
| 사본 8부 PDF | **0** | `verify_deep25.json` `kkadak_pdf_total 0` |
| 사본 990 화면 5주제 | **0** | `out/990/render/*.html` |
| 라이브 `/opt/paljagyeol/topic_maker_v2.html` (`fd653427`) | 253 | 아직 옛 판 (무변경) |
| 라이브 `checkout/pdfgen.py` (`713350a0`) | **4** | **손님 화면 2** — `SCREEN_END_TXT` 재물 「방금 본 돈이 새는 까닭, …」 · 임신 「방금 본 지치는 까닭, …」 + 주석 2 → 이번 `cs` 사본에서 치환 |
| 라이브 `screen.html` · `app.py` · `latpeed.py` | 0 | |
| 라이브 `/var/www/paljagyeol/index.html` · `pages-repo/index.html` (`68a0a047`) | 0 | ny2990 v6/v7 에서 이미 치환 |
| 래피드(Latpeed) 4상품 상세 공개 페이지 | gm68X 0 · 3yJN5 0 · nmmWR 0 · **edFxr 3** | edFxr(2027 신년운세)만 「까닭 세 가지와 날짜별 할 일」 등 3곳 남음 — 상품 상세 편집은 래피드 관리자에서 |
| 옛 그림 쪽(사본의 옛 쪽) | 0 | 전수 치환으로 사본 안 옛 그림 쪽에도 0 |

## 6. 전수조사 163건 중 v25 로 사라진 것 / 남은 것

- `p0_calendar_advice.csv` 113건(제작기 쪽)을 사본 8부 PDF 본문에 그대로 grep → **110건 사라짐 · 3건 남음**
- 남은 3건은 전부 **인연 「힘이 붙는 세 달」의 「세 달을 쓰는 법」** 카드 — 「힘이 붙는 달에 먼저 다가가요」 · 「세 달 가운데 한 달을 골라 중요한 말이나 약속을 잡아 보세요」 · 「세 달에 한 명씩, 도와준 동료에게 인사해요」 (CAP key 표에 없는 쪽 — 클로드가 바로 써 주시면 다음 판에 반영)
- 신년 2,990원 50건은 이번 deep_v25 사본 범위 밖(ny2990 v6/v7 트랙)

## 7. 캡처 PNG

- **days3**: `captures/days3_love_work_baby990.png` (연애 19,800 p10 · 일 19,800 p8 · 임신 990 5/8) · `days_love_9900_p10.png` · `days_work_9900_p08.png`
- **cap**: `cap_wealth_5p.png` · `cap_love_4p.png` · `cap_work_6p.png` · `cap_relation_2p.png` · `cap_work_09_first_meet.png` · `cap_wealth_31_salim.png` · `cap_wealth_08_geureut.png` · `cap_work_34_heundeul.png`
- **p1 · 목차**: `p1_4books.png` · `toc_4books.png` · `p1_love_work.png` · `toc_love_work.png`
- **990 8쪽**: `990/990_deep25_*_8p.png` · `990/990_*_days.png` · `990/990_*_iyu.png` …

## 8. 검증 요약 (`verify_deep25.json`)

`all_guard_pass true` · `phone_danger_total 0` · `luminosity_total 0` · `domlow_conflicts 0` · `toc_bad_total 0` · `pn_bad_total 0` · `page_errors_total 0` · `console_errors_total 0` · `dpg_month_bad_total 0`(60장) · `over_not_empty_total 0` · `ans_go_default_total 0` · `ans_no_default_total 0` · `five_tie_pdfs [relation_19800, relation_9900]` · `kkadak_pdf_total 0` · `d25_days_ok true` · `d25_cap_n 17` · `d25_cap_ok true` · `d25_fit_over 0` · `d25_err_total 0`

- probe: `d25fit` — 그릇 390→378 · 살림 350 유지 · 방위(연애) 170 유지 · 방위(일) 170→152 · **over 0**
- `d25cap` 17곳 = 재물 5 · 연애 4 · 일 6 · 인연 2
- `probe_baby_p1.json` — 임신(기다림) DAYS: from 2026-12-25 → 2027-01-04 · 5일 · ok true (기준 확인용; 이번 8부에 임신 PDF 는 없음)

## 9. 재현

```
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/make_layer.py
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/build_deep25_html.py
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/probe_deep25.py wealth relation love work baby_p1
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/render_deep25.py
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/check_toc_deep25.py
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/verify_deep25.py
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/make_captures_deep25.py
python3 work/paljagyeol/deep-v25-2026-12-25/scripts/verify_990_deep25.py
```
