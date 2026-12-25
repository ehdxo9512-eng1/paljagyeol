# deep_v19 재물·인연 9,900·19,800 사본 — QA 제출 (2026-12-25 18:05 KST)

> 형준님 기준 `클로드가 통과시킨 것만 라이브` — 이 폴더는 **사본 검증만**입니다.
> **라이브 무변경**: SSH·`/opt`·`index.html`·`topic_maker_v2.html`·`pdfgen.py` 안 건드림(별도 태스크가 `990원 deep_v18` 배포 중). 작업 폴더: `work/paljagyeol/v19-wealth-relation-2026-12-25/`

## 사본 구성
- **`deep_v19.zip`** md5 `b1a99412efafd894d3bcb52143cbffd3` (14파일: `core·traits·fin·love·wealth·relation·work·baby·months·years·answer·page·ending·t990`) — zip 14파일 == 폴더 14파일 바이트 일치 확인
- **사본 HTML** `topic_maker_v2.v19_review.html` md5 **`a2c7b9399de9699cd487822ad0b9a0eb`** (7,863,324B)
  - 기반 `topic_maker_v2.fix3.html`(`0d95be5d`) + deep_v19 14파일 원문 + layer(`dbec51490f0098c5329078c04bd40291`)
  - 옛 엔진 dom/low → `DEEP.read(q).dom/.low` 통일 패치(v14 빌드와 동일: pick×5·ansDom·mrpGrpMax/Min·mrpElMax/Min·ansGet)
- **pdfgen 사본** `cs/checkout/pdfgen.py` md5 `7a54a4f6d2b6d40ea6e7b151a369d286` — 동적 쪽수 가드(`DEEP_BASE_2026`) v19 판

### deep_v19 반영 3건 (클로드 17:37 지시)
1. **`page.js` `mo` → `dpg`** — 달·다섯 해·고민 쪽의 옛 `.mo`(grid) CSS 충돌 제거. `.dp.dpg .hd` 금색 상자(`rgb(58,49,32)`) 복귀.
2. **고민 답 `when:{s,d}`** — layer `replaceAnswers` 가 소프트 라벨 적용 **전** 원문 라벨 `근거 2 · …` 와 `.c .g` 천간을 읽도록 수정(기존 `/이때가 좋아요/` 만 보던 탓에 v14 에서 when 이 비어 있었음). 날짜는 `.c b`(날짜 범위) 또는 제목(`.q b`, 예: `2027년 3월 6일~4월 4일`)에서 읽음.
   → ANSWER.make 본문에 **`YYYY년 M월 D일~…에는 甲(갑)이 <십신>으로 들어와요. … 이 고민을 움직이기에 어울리는 때예요.`** 문장 추가. (행운·건강·아기 갈래는 기존대로 날짜 없음)
3. **9,900원 다섯 해 복원** — `DROP_9900` 의 `다섯 해 …` prefix 제거(연애·인연·일) · `DEEP_BASE_2026.topic_9900` `love 10→11 · relation 8→9 · work 7→8` · 9,900 가드에 `year_kept == 2` 체크 추가.
   → 9,900원 **다섯 해 그래프 1쪽 + 글 2쪽 = 3쪽** (연애 33 · 인연 32 · 일 31쪽, 재물은 기존대로 38쪽).

## 렌더 결과 — 19,800원 (render_topic → flat → phone_chk · 사본 pdfgen)
| 파일 | 사주(가상 QA) | 쪽 | deep | 달·다섯해·답 | 고정 | phone_chk | md5 |
|---|---|---:|---:|---|---:|---:|---|
| `wealth.pdf` | 김서준 1965-07-28 15:40 (창고 없음) | **44** | 15 | 12·2·3 | 12 | **0** | `34d4cd53d68adc6b7dfffef888815038` |
| `wealth_house.pdf` | 한지윤 1992-08-14 09:20 (창고 있음) | **45** | 16 | 12·2·3 | 12 | **0** | `b022c736b73c4e6cbcdf1eed35507190` |
| `wealth_unknown.pdf` | 이은서 1995-03-08 시 모름 | **43** | 14 | 12·2·3 | 12 | **0** | `fb887cd219c69691d9166448f9a5e34a` |
| `relation.pdf` | 이은서 1995-03-08 시 모름 | **38** | 11 | 12·2·3 | 10 | **0** | `eaa3111e5c8c2bc64ca2d9544015425e` |
| `love.pdf` (회귀) | 한지윤 1992-08-14 09:20 | **41** | 11 | 12·2·3 | 13 | **0** | `f651563507e6ccd211fb996bdcd50738` |
| `work.pdf` (회귀) | 서준혁 1988-03-22 시 모름 | **41** | 11 | 12·2·3 | 13 | **0** | `b8ed759a2747edaee3f7307ed507c958` |

## 렌더 결과 — 9,900원
| 파일 | 쪽 | deep 유지 | 달 | 다섯해 | 답 | 고정 | phone_chk | md5 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `wealth_9900.pdf` | **38** | 12 | 12 | 2 | 1 | 11 | **0** | `fe115ac7ce0b64f9863b9f55a582b874` |
| `wealth_house_9900.pdf` | **38** | 12 | 12 | 2 | 1 | 11 | **0** | `a50ccdd2699250a937d2ccbac529baac` |
| `wealth_unknown_9900.pdf` | **38** | 12 | 12 | 2 | 1 | 11 | **0** | `5ce3c514d484ad0f3051685e16908d6f` |
| `relation_9900.pdf` | **32** | 8 | 12 | **2 (복원)** | 1 | 9 | **0** | `b763c5ebf20bee9e3b9567c5d209e70c` |
| `love_9900.pdf` | **33** | 7 | 12 | **2 (복원)** | 1 | 11 | **0** | `f7d8c3a80d8d593332f431249adcbb6c` |
| `work_9900.pdf` | **31** | 8 | 12 | **2 (복원)** | 1 | 8 | **0** | `a5f5937137621d55555b5f29d51b816c` |

**9,900원 쪽수**: 연애 **33쪽** (클로드·형준님 `9,900원 · 총 33쪽` 과 일치) · 인연 **32쪽** · 일 **31쪽** · 재물 38쪽(변동 없음).
**다섯 해 복원 확인**: 9,900 PDF 페이지 실측 — `relation_9900` p25(그래프)+p26·27(글 2) · `love_9900` p25+26·27 · `work_9900` p24+25·26 · `wealth_9900` p30+31·32 (각 그래프 1 + 글 2 = 3쪽 · `five_year_9900_ok true`).

## 검증 결과 (전부 0)
`verify_v19.json` · `toc_check.json` · `res_*.json`
- **동적 쪽수 가드 PASS**: 12부 전부 `pages == expected_pages` · `guard_mode` 채워짐 (`그림·그래프 + make(q).pages.length + 달 + 다섯 해 + 고민 답` / 9,900 `그림·그래프 + deep유지(k 기준 trim)`). `baseDom == 기준`, `deepDom == make`, `yearDom == 2`, `ansDom == 만든 답` 전부 통과.
- **phone_chk 위험 0**: 12부 전부 render `phone_danger 0` + `phone_chk` 재검 `danger 0` (risk `{}`). `phone_flatten_error null`.
- **`/S /Luminosity` 0**: 12부 raw 바이트 grep 0. (`/SMask` 2건/부 = 80×76 작은 아이콘 이미지 — v14 와 동일, phone_chk danger 0)
- **목차 bad 0** · **쪽번호 `N / M` pn_bad 0**: 12부 전부 (`toc_check.json`).
- **dom/low 충돌 0**: 한 권 안 '가장 센/두터운 기운' 과 '가장 옅은/적은 기운' 전부 한 값 —
  wealth(김서준)=관성/비겁 · wealth_house(한지윤)=관성/재성 · wealth_unknown(이은서)=관성/식상 · relation(이은서)=관성/식상 · love(한지윤)=관성/재성 · work(서준혁)=인성/비겁 — probe `DEEP.read(q).dom/.low` 와 일치.
- **`dpg` 달 쪽 12장 잘린 글자 띠 0**: 6명 프로브 × 달 쪽 12장 = **72장** — zoom=1(인쇄 좌표) 실측에서 `display:flex`(구 `.mo` grid 0) · `scrollHeight<=clientHeight` · 가로 overflow 0 · 자식 이탈 0 · `.hd` 배경 `rgb(58,49,32)`(금색) 전부 통과, `bad 0`. 옛 `mo` 클래스 남은 행 0. (달 쪽 12장 몽타주 PNG 첨부)
- **고민 답 `when:{s,d}` 정상 전달**: 프로브 `__DEEP_WHENS` + PDF 본문 문장 **18건** 확인 —
  - wealth(김서준): 시어머니 `2026년 12월 25일~2027년 1월 4일` 庚 정인 · 강아지 같은 날짜 庚 정인 / 로또(행운 갈래)=when 없음(설계대로)
  - wealth_house(한지윤): 시어머니 庚 편인 · 강아지 `2027년 5월 6일~6월 5일` 乙 상관
  - wealth_unknown(이은서): 시어머니 `2027년 7월 7일~8월 7일` 丁 정인 · 강아지 `2027년 10월 8일~11월 7일` 庚 식신
  - relation(이은서): 팀장 `2027년 5월 6일~6월 5일` 乙 정관 · **도와줄 사람 `2027년 3월 6일~4월 4일` 癸 정재** · 이직 乙 정관
  - love(한지윤): 인연 `2027년 3월 6일~4월 4일` 癸 겁재 · 연락 辛 정인 · 고백 丙 편재 / work(서준혁): 壬 편관·편관 · `2027년 11월 8일~12월 6일` 辛 정재
  - 본문 예: `2027년 3월 6일~4월 4일에는 癸(계)가 정재로 들어와요. 차곡차곡 쌓는 기운이라 현실에 맞는 답이 나와요. 이 고민을 움직이기에 어울리는 때예요.` (→ `relation_v19_dpg_5yr_when_3p.png` 3번째 쪽)
- **page_errors 0 · console_errors 0** (12부). `CARDGEN_WARN` 경고 2건/부는 v14 와 동일한 기존 '한마디 여백' 경고(에러 아님).
- `answer.js` v19 `safe()` 필터 적용 — 행운(로또) 답의 단계·해보기에서 날짜/투자 표현 제거 확인(첫 고민 '1336' 안내 유지).

## 캡처 PNG
- 19,800: `wealth_v19_toc_3p.png`(목차·한판·돈앞에서의나) · `wealth_v19_dpg_5yr_when_3p.png`(달 dpg·다섯 해·**고민 답 when**) · `wealth_v19_month12_montage.png`(달 12장) · `wealth_house_v19_toc_3p.png` · `wealth_house_v19_dpg_5yr_when_3p.png` · `wealth_unknown_v19_toc_3p.png` · `relation_v19_toc_3p.png` · `relation_v19_dpg_5yr_when_3p.png`(달 dpg·다섯 해 그래프·**3월 6일~4월 4일 when**) · `relation_v19_month12_montage.png`(달 12장)
- 9,900: `wealth_9900_v19_toc_3p.png` · `wealth_9900_v19_5yr_3p.png` · `relation_9900_v19_toc_3p.png` · **`relation_9900_v19_5yr_3p.png`** · **`love_9900_v19_5yr_3p.png`** · **`work_9900_v19_5yr_3p.png`** (다섯 해 그래프 1 + 글 2)

## 재현
```
python3 work/paljagyeol/v19-wealth-relation-2026-12-25/scripts/build_v19_html.py
python3 work/paljagyeol/v19-wealth-relation-2026-12-25/scripts/probe_v19.py wealth wealth_house wealth_unknown relation love work
python3 work/paljagyeol/v19-wealth-relation-2026-12-25/scripts/render_v19.py [job ...]
python3 work/paljagyeol/v19-wealth-relation-2026-12-25/scripts/check_toc_full5.py
python3 work/paljagyeol/v19-wealth-relation-2026-12-25/scripts/verify_v19.py
python3 work/paljagyeol/v19-wealth-relation-2026-12-25/scripts/make_captures_v19.py
```
