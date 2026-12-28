# 🔮 Etsy 영어 사주 리포트 런칭팩 — 2027 Fire Goat (Sample: Alex)

> **작업**: 2026-12-28 15:00~ KST · 피클 · **가입·결제·업로드 0원** (형준님 결재 전) · 산출물: `work/side-biz-etsy-bazi-en/` · 공유: GitHub `qa` 브랜치 `etsy_bazi_en/`
> **지시**: 형준님 15:00 `"ㅇㅋ 할 수 있는거 다 해봐 / 영어사주"` + 스티어링 3건(경쟁 숫자 정정 · 클로드 35쪽 견본과 시너지 · qa 브랜치 공유).

---

## 1. 한눈에

| 항목 | 내용 |
|---|---|
| **영어 사주 견본 PDF** | `sample_2027_bazi_en.pdf` · **20쪽** · US Letter 8.5×11 in (612×792 pt) · 네이비·금박·크림 부티크 · **Alex (1995-07-15 14:30 서울, 남)** — 천문연 절기 엔진 실계산값 |
| **리스팅 이미지 4장** | `cover_mockup.png` · `inside_spread_1.png` · `inside_spread_2.png` · `how_it_works.png` — 각 **2400×1800** PNG, 전부 **실제 PDF 렌더**로 합성 |
| **경쟁 분석** | `COMPETITORS.md` — 상위 5개 리스팅 실측(가게 전체 후기 vs 상품 후기 구분!) · ★1~4 리뷰 원문 · 차별화 5가지 |
| **리스팅 키트** | `LISTING_ETSY_EN.md` — 3티어($9.99·$19.99·$34.99) · SEO 제목(≤140자)·13태그(≤20자 코드 검증) · 붙여넣기용 영문 설명 · AI 고지 · 구매자 입력란 · 24h 5분 배송 매뉴얼 · 한국 셀러 D0 체크리스트 |
| **10 Day Master 영어 카탈로그** | `data/day_master_en.json` — **클로드가 "9개가 없다"고 밝힌 나머지 9개 포함 전 10개 완성** (PDF p.5–6 'field guide'에도 수록) |
| **주문용 엔진 러너** | `scripts/run_order.js` — 생일·시각·도시·성별 → 기둥 4·오행·대운·2027 12개월·best/care·good/bad days JSON (시각 unknown 3기둥 모드 포함) |
| **검증** | `verify_report.txt` — **ALL PASS** (20쪽·612×792·한글 0자·두부 0·약속 문구 0·하부 여백 최악 12.7%·이미지 DPI 758) |

---

## 2. 견본 PDF — Alex의 20쪽 구성

| 쪽 | 내용 |
|---|---|
| 01 | **Cover** — 네이비 + 금박 이중 프레임, 2027 · Year of the Fire Goat, 염소 메달리온(원형), "Alex's Korean Saju Reading", 생일, 丁未 낙관, SAMPLE EDITION |
| 02 | **Welcome + Contents** — 이 책을 읽는 법 3카드 (p.5 / p.12–13 / p.11 안내) |
| 03 | **Your Four Pillars** — 乙亥(Year·Insight·Roots) · 癸未(Month·Pressure·Career) · **丁未(Day·You·highlight)** · 丁未(Hour·Companion·Later) + 생년월일·진태양시(1:58 PM, −32분) + 표 읽는 법 3카드 |
| 04 | **The Five Elements** — 지장간 포함 16개: Wood 5 · Fire 5 · Earth 4 · Metal 0 · Water 2 (보이는 8글자 1·2·3·0·2) + 균형 51/49 + 도움 Water·함께 Metal·과하면 Earth + 계절 조후 |
| 05 | **You are The Lantern (丁 Ding, Yin Fire)** — 일간 프로필 3문단 + Strength / In love / At work / Practice + 고전 표기(Stem·Sits on·Hidden·Elsewhere) |
| 06 | **The ten Day Masters — field guide** — 10개 전부 "You are …" 한 줄 설명 (丁은 YOURS 강조) ← **클로드 9개 누락 보완** |
| 07 | **The deeper pattern** — 食神格(Output) 구조 · 지장간·십성 표 · 4 signature(丁癸 clash · 亥未 half-wood · 天乙貴人 · 華蓋/紅艶) · 12 stages · 십성 10개 한 줄 용어집 |
| 08 | **2027 — the Fire Goat year** — 일간 丁 × 2027 丁 = **Companion** · "A year of standing on your own feet" · watch "Don't carry everything alone" · 약속 "going all the way at my own pace" · 2027이 차트에서 어디인지·입춘·나이 |
| 09 | **2027 at a glance** — 가장 밝은 달 **March 6–Apr 4 (癸卯, 5/5)** / 조심 달 **Oct 8–Nov 7 (庚戌, 1/5)** · 좋은 날 3일 · 피할 날 3일 · 11–1월 두 번째 강세 |
| 10 | **2027 in five areas** — Money · Work & Study · People · Love & Family · Mind & Body (각 "Try this") |
| 11 | **The rhythm of twelve months** — 12개 막대(2→1월) 1~5, 색상·범례·읽는 법·"The shape of your year" |
| 12 | **March 2027 — your brightest month** — 이유 3가지(Water on stem · Hai-Mao-Wei wood frame · Pressure asks you to start) · push ahead(미룬 어려운 일 + 3단계) · 좋은 날 3일(3/16 甲午 · 3/25 癸卯 · 3/31 己酉) |
| 13 | **October 2027 — a month to be careful** — 이유 3가지(Savings · Wei–Xu rub · Earth already full) · watch(Too much thrift and worry) · 피할 날 3일(10/13 乙丑 · 10/25 丁丑 · 11/6 己丑) |
| 14–16 | **The twelve months** — 2–5월 / 6–9월 / 10–1월, 달마다 한 카드(기둥·구간·Strength dots·십성·관계·Flow·Try this) |
| 17 | **The four seasons** — Spring 3.7 · Summer 3.0 · Fall 1.7 · Winter 4.0 + 각 계절 한 줄 + Try this |
| 18 | **Your ten-year luck cycles** — 8개(3–12 壬午 → 73–82 乙亥) · 현재(23–32 庚辰, NOW) · 다음(33–42 己卯, NEXT) |
| 19 | **How this reading was made** — 방법(KASI 24절기·입춘·진태양시·결정적 엔진) · Alex 계산값 표 · Editions 3티어 · How it works 4단계 · AI 고지·면책 |
| 20 | **Closing (navy)** — "May your year be a bright one." + disclaimer + prepared for Alex · sample |

**디자인 시스템**: printable-2027과 동일 팔레트(NAVY `#101D2C`·GOLD `#C6A14E`·GOLD LIGHT `#E3C983`·CREAM `#FBF7ED`·RUST `#B0432B`) · 폰트 Playfair Display / Cinzel / Cormorant Garamond / Jost / Noto Serif CJK(한자) — 전부 OFL, PDF 임베드.

---

## 3. Alex의 실제 계산값 (엔진 `MJ_chart` · 1995-07-15 14:30 KST 서울 · male)

```
Year  乙亥  (Yi-Hai)    Yin Wood / Pig (Water)    Insight  · Roots & family
Month 癸未  (Gui-Wei)   Yin Water / Goat (Earth)  Pressure · Career & season
Day   丁未  (Ding-Wei)  Yin Fire / Goat (Earth)   YOU      · You & partner
Hour  丁未  (Ding-Wei)  Yin Fire / Goat (Earth)   Companion· Later years
Day Master 丁 Ding (Yin Fire, The Lantern) · True solar time 13:58 (Seoul −32 min)
Five elements visible 1·2·3·0·2 / with hidden stems 5·5·4·0·2 (sum 16)
Balance 51.08% supporting · str 1 (balanced) · help Water · alongside Metal · excess Earth
Structure 食神格 (Output) · 12 stages 태·관대·관대·관대 · 신살 天乙(year), 華蓋+紅艶(all Goats)
Relations 丁癸 clash (day vs month stem) · 亥未 half wood frame
Luck (backward, male yin year, start age 3): 壬午 3 · 辛巳 13 · 庚辰 23 · 己卯 33 · 戊寅 43 · 丁丑 53 · 丙子 63 · 乙亥 73
2027 丁未 (Fire Goat) → year stem 丁 = Companion (比肩) — "A year of standing on your own feet"
2027 monthly strength (Feb→Jan): 4·5·2·3·4·2·2·2·1·5·5·2
  PEAK 癸卯 Mar 6–Apr 4 (5/5, trine) · CARE 庚戌 Oct 8–Nov 7 (1/5, rub)
  Good days Mar: 16 甲午 · 25 癸卯 · 31 己酉   Avoid Oct: 13 乙丑 · 25 丁丑 · Nov 6 己丑
```

---

## 4. 클로드 35쪽 견본과의 관계 (중복 대신 시너지)

| | 클로드 `saju_2027_english_sample.pdf` | 우리 `sample_2027_bazi_en.pdf` |
|---|---|---|
| 인물 | Emma · 1992-08-14 9:20 AM 뉴욕 | **Alex · 1995-07-15 2:30 PM 서울** |
| 판형 | 405×720 pt 모바일 세로 · 35쪽 | **612×792 pt US Letter · 20쪽** (인쇄용) |
| 톤 | 다크 네이비 모바일 화면 | **크림·네이비·금박 부티크 잡지** |
| 내용 | 한 해 흐름·12개월(달마다 2쪽)·5개 영역·밀/조심 달·좋은 날·계절 | 4기둥·5행·Day Master·십성 구조·**10 Day Master field guide**·12개월·대운 8개·방법론 |
| 부족했던 것 | **Day Master 설명 9개 누락** · 생일→PDF 1클릭 자동화 없음 | **10개 전부 완성**(`data/day_master_en.json` + PDF p.6) · 주문 엔진 러너 `run_order.js` (1클릭 PDF 자동화는 클로드 인계) |
| 용어 | Companion·Rival·Output·Expression·Venture·Savings·Pressure·Status·Insight·Support | **동일 용어** (같은 엔진·같은 번역 테이블) |

서로 다른 SKU(엔트리 신년 vs 프리미엄 US Letter)로 **같은 상점에 둘 다 올릴 수 있는 재료**다.

---

## 5. 4장 리스팅 이미지

| 파일 | 내용 |
|---|---|
| `cover_mockup.png` | 네이비 배경, 왼쪽 타이틀("2027 · Korean Saju Reading · 20-page personalised PDF") + 오른쪽에 실제 표지(살짝 기울임)와 안쪽 페이지 2장 피크 |
| `inside_spread_1.png` | p.3 Four Pillars + p.4 Five Elements (실제 페이지 2장, 크림 배경, 캡션) |
| `inside_spread_2.png` | p.11 12개월 리듬 + p.12 March peak month |
| `how_it_works.png` | 4단계(Order → We compute → We write → You receive) + 실제 페이지 썸네일(표지·p.3·p.12·p.19) + 3 promise chips |

---

## 6. 검증 (`scripts/verify_pdf.py` → `verify_report.txt`)

```
pages: 20 (expected 20) -> PASS
page size 612x792 pt (US Letter) all 20 pages -> PASS
Korean (Hangul) characters: 0 -> PASS
CJK glyphs drawn with non-CJK fonts (tofu risk): 0 -> PASS
required facts/strings present: 29/29 -> PASS
promise/guarantee phrases: 0 -> PASS ; 'does not guarantee/promise' present: True
bottom empty gap (interior pages): worst p19 100.8pt = 12.7% (limit 15%) -> PASS
pages with <120 chars: none -> PASS
fonts embedded: 5 -> Cinzel / Cormorant Garamond / Jost / Noto Serif CJK / Playfair Display
images placed: 2, lowest effective DPI: 757.9 -> PASS
OVERALL: ALL PASS
```

QA 중 실제로 잡아 고친 결함(기록): ① 문단 글꼴 미설정으로 글자 겹침 → `para()`에 setFont ② `tracked()`의 자간(`Tc`)이 이후 텍스트까지 퍼짐 → Tc 0 리셋 ③ 한자 인라인(丁·癸卯·亥卯未 등)이 라틴 폰트에서 두부(□) → 전부 로마자로, 한자는 CJK 폰트로만 ④ p.5/9/12/13/17/18 하부 여백 → 레이아웃 재배치(최악 12.7%).

---

## 7. 재빌드

```bash
cd work/side-biz-etsy-bazi-en
python3 scripts/build_pdf.py        # 20쪽 PDF
python3 scripts/verify_pdf.py       # ALL PASS
python3 scripts/build_mockups.py    # 리스팅 이미지 4장 (2400×1800)
# 새 주문 계산(엔진):
node scripts/run_order.js --name=Maya --y=1991 --m=3 --d=8 --h=17 --mi=20 --tz=America/New_York --lon=-74 --male=0 > data/orders/order.json
```
- 원본 데이터: `data/alex_2027_raw.json` (Alex 계산 결과) · `data/ny_tables_en.json` (신년 십성별 영어 문장) · `data/ny1990_en.json` (5개 영역·계절) · `data/day_master_en.json`
- 참고(클로드 원본): `ref/saju_2027_english_sample.pdf` · 렌더 `ref/preview/`
- 엔진 원본: `work/paljagyeol/i18n-newyear-extract-2026-12-27/base/live_index.html`의 `MJ_*` (KASI 12절 1920–2100 표)에서 추출 → `scripts/_engine_calc.js` · `_nyday.js`

---

## 8. 하지 않은 것 · 다음 단계

**하지 않음(지시대로 0원)**: Etsy 가입 · Payoneer 가입 · 본인인증 · 샵 개설비 결제 · 상품 업로드 · 광고. (GitHub qa 푸시 · 디스코드 검수 요청만 함.)

**형준님 결재 대기**
1. Etsy 샵 개설비 **최대 ~US$29 (1회, 환불 불가)** + Payoneer·Persona 본인인증 진행.
2. 4주·3건 판매 기준 못 넘기면 접기 (클로드 카드 문구).

**클로드·뮤즈 검수 포인트**
- 뮤즈: 영어 어색한 문장 5개, 9.99/19.99가 아깝지 않은지, 나쁜 리뷰 불만(★1 Day Master 오류·★4 배경 산만)이 이 견본에 없는지.
- 클로드: Day Master 9개 보완 확인(`day_master_en.json`), `run_order.js`를 '생일→PDF 1클릭' 자동화에 연결, 35쪽과의 역할 분담.
