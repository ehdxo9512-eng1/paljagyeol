# 🧪 풀이 패치2 + 500건 스트레스(orig vs patched2) + 재촬영 — 2026-12-31 (격리)

- **모든 작업은 격리 사본에서만** — 라이브 `/opt/paljagyeol/topic_maker_v2.html` md5 `653d60d8…` 그대로(무변경). 지출 0원.
- 사본: `topic_maker_v2.patched2.html` md5 `3e799dc1f5c6841a9f9e732886bec7df` (8,259,197B)
  - 원본 `topic_maker_v2.orig.html` md5 `653d60d87ded9257065967302c46acd6` (8,259,254B) — 라이브 사본 그대로
  - `patch2.diff` = orig → patched2 (이전 패치 ①~⑤ 유지 + 이번 4건) · hunk 8 · +8/-8줄

## 1. 이번 패치 4건 (orig→patched2 diff)
| # | 내용 | 반영 | 실측 확인 |
|---|---|---|---|
| 1 | 달력 근거(연애·일 6쪽, baby 5쪽): 3번째 줄 삭제, 2번째 줄 → 「이 둘과 맞는 날을 기운이 모이는 달에서 골랐어요」 | `DAYS.make` why 2줄로 | 연애 101/101 · 일 100/100 · baby 82/82 (임신 중 18건은 달력 페이지 없음) |
| 2 | 3쪽 근거 1줄: 연애 「태어난 날 아래 글자 {글자}{이/가} 배우자 자리예요」 / 일 「태어난 달 아래 글자 {글자}{이/가} 일터를 뜻해요」 (사주대로 글자·조사) | love/work builder why[0] | 연애 101/101 · 일 100/100 (한자·조사 자동 검증 불일치 0) |
| 3 | 임신·아기 4쪽: 「등불을 밝힌 삼신할머니가 복주머니를 안고 웃고 있어요.」 (앞 「밤마을에 」 삭제) | samsin `.phs` 문구 | baby 상태 4종 × 3명 = 12/12 (`baby4_phs_check.json`) |
| 4 | 본문 문단 `.dp .bd>p{text-wrap:pretty}` | PAGE.css | 통제 비교 501건 · 문단 40,071: 한 단어 낙하(마지막 줄 1단어) **6366 → 0**, 줄 수 증가 문단 **0**, 줄 합계 **112334 → 112334** |

- 기존 패치 유지: 2쪽 「관성\u00a01」 묶음 · 재물 8쪽 02 「돈이 들어오는 길」 · 재물 5쪽 「앞으로 열두 달을 내 사주로 나눠 봤어요」 — 모두 그대로.
- 실촬영 확인: 황보민서 6쪽 근거가 2줄이 됨 — 「내 인연의 별은 흙 기운(관성), 배우자 자리는 午(오)예요.」 / 「이 둘과 맞는 날을 기운이 모이는 달에서 골랐어요.」 → **「이 둘」 = 앞줄의 ① 인연의 별(기운) ② 배우자 자리(글자)** 로 자연스럽게 읽힘. 3쪽은 「태어난 날 아래 글자 午(오)가 배우자 자리예요.」 + 「壬(임) 입장에서 보면 정재예요.」 2줄.

### text-wrap:pretty 통제 비교 (같은 문장·같은 501건: patched2_nopretty vs patched2)
| 주제 | 사례 | 문단 | 한 단어 낙하 nopretty→pretty | 줄 합계 nopretty→pretty | 줄 증가 문단 |
|---|---|---|---|---|---|
| love | 101 | 8100 | 959 → 0 | 22852 → 22852 | 0 |
| work | 100 | 8000 | 1600 → 0 | 22374 → 22374 | 0 |
| wealth | 100 | 9200 | 1380 → 0 | 25597 → 25597 | 0 |
| relation | 100 | 8000 | 1062 → 0 | 22265 → 22265 | 0 |
| baby | 100 | 6771 | 1365 → 0 | 19246 → 19246 | 0 |

- 결론: pretty 는 한 단어 낙하를 6366건 → 0건으로 줄이고 **줄 수 증가 0 · 줄 합계 동일** → 요구 조건 충족(유지).
- 참고(orig→patched2): 근거 문장이 짧아지면서 `PAGE.fit` 이 쪽마다 더 큰 글자 크기 클래스를 고르는 쪽이 생겨 `.bd` 문단 줄 수가 103개 늘고(줄 합계 112235→112334), 한 단어 낙하가 6352→0 로 보임 — 이는 문장 단축에 따른 자동 글자 크기 변화이고 pretty 효과와 무관(위 통제 비교가 pretty 효과).

## 2. 무작위 500건 스트레스 테스트 — orig(라이브 사본) vs patched2, 같은 명단
- **씨드 20261231** (`scripts/gen_cases.py`, `random.Random(20261231)`) · 주제별 100명 × 5주제 = **500건** + **황보민서 고정 회귀 1건** = 501건
  - 남녀 264/236 · 시간 모름 115(23%) · 이름 2글자 105 / 3글자 291 / 4글자 104 · 도시 국내 349/해외 151 · 상태는 주제별 선택지 골고루 · 질문은 라이브 990 `sample_question`
- **같은 명단 여부**: orig·patched2 모두 **501/501 같은 ID 집합**(500 랜덤 + 고정 회귀 1) — `same_case_ids.identical_sets = True`
- 주제별 레코드: orig {"love": 101, "work": 100, "wealth": 100, "relation": 100, "baby": 100} (합 501 = 100×5 랜덤 + 고정회귀 1 love) / patched2 {"love": 101, "work": 100, "wealth": 100, "relation": 100, "baby": 100}
- 방법: 실제 생성 엔진(topic_maker html)을 `pdfgen._screen_topic_990` 과 같은 순서로 — 폼 입력 → `#dr` → `#mk` → 가드(`CARDGEN_GUARD`, PAGE.over) 결과·`#pr` 활성 대기 → 쪽별 `.bd` 여유·넘침·문단 줄 수 수집(인쇄 좌표 zoom 1, 가드와 동일 좌표). 가드 우회·데이터 shim 없음.

| 사본 | 생성 성공 | 생성 실패 | CARDGEN_GUARD/PAGE.over | 쪽 넘침 최대 px | `.bd` 여유 최소 px | 여유 중앙값 | 여유 ≤0 / ≤2 / ≤5 px 사례 |
|---|---|---|---|---|---|---|---|
| orig (`653d60d8…`) | 501/501 | 0 | **0** | 0 | **-1 px** (id 10) | 1 px | 235 / 381 / 484 |
| patched2 (`3e799dc1…`) | 501/501 | 0 | **0** | 0 | **-1 px** (id 10) | 1 px | 230 / 379 / 484 |

- **실패 0건** (양쪽 모두) — `stress_500_result.json` `failures: []`. **라이브 orig 에서도 넘침 0** → 형준님께 급히 알릴 라이브 넘침 건 없음.
- **고정 회귀 황보민서**(1995-08-19 15:20 서울 여 솔로·썸): orig 성공(넘침 0) · **patched2 성공(넘침 0, `.bd` 여유 최소 4px — 달력 쪽)** → 직전 패치에서 +10px 넘침으로 실패하던 케이스 해결.
- `.bd` 여유 px 정의: `.bd` 의 `clientHeight` − (보이는 자식 `offsetHeight` 합 + rowGap). `offsetHeight` 는 정수 반올림이라 ±1px 오차(그래서 −1px 이 나오지만 `scrollHeight>clientHeight` 넘침은 0 — 페이지 넘침은 `scrollHeight−clientHeight` 로 판정).
- 여유 최소값 상위(작은 순) 10건: 남궁시은(love·10 -1px), 윤성민(love·11 -1px), 서문예준(love·13 -1px), 문민준(love·15 -1px), 다온(love·19 -1px), 차영준(wealth·204 -1px), 남궁예은(wealth·207 -1px), 양지아(wealth·209 -1px), 안태희(love·21 -1px), 독고가은(wealth·211 -1px)

## 3. 고친 쪽 재촬영 (390×693 · dsf 2 → 780×1388 PNG) · 정상 생성(가드 우회 없음)
- 같은 로컬 격리 서버(`real_server.py` → worker → pdfgen → patched2)로 카카오 mock 로그인 → 990 무료 맛보기 → 완성 창 → 「지금 열어 보기」 → `/report/<token>/screen` 촬영.
- **e2e_real_result.json: 66/66 PASS** (사람 5명 × 13~14 체크: 레이아웃 넘침·잘림·깨진 그림·가운데정렬 이탈 0, 이름·상태 반영, 유료 문구 0, 링크 동일, DB 일치 등)

| 재촬영 쪽(필수) | 파일 | `.bd` 여유 px | 넘침 px |
|---|---|---|---|
| 황보민서 연애 6쪽 (필수) | `shots/real_love4_p6_이날약속잡아요.png` | 4 px | 0 |
| 황보민서 연애 3쪽 | `shots/real_love4_p3_내배우자자리.png` | 18 px | 0 |
| 황보민서 연애 5쪽 | `shots/real_love4_p5_2027년1월힘은붙고흔들림.png` | 25 px | 0 |
| 표준 연애 3쪽 | `shots/real_love_p3_내배우자자리.png` | 14 px | 0 |
| 표준 연애 6쪽 | `shots/real_love_p6_이날약속잡아요.png` | 22 px | 0 |
| 표준 일 3쪽 | `shots/real_work_p3_타고난일터자리.png` | 34 px | 0 |
| 표준 일 6쪽 | `shots/real_work_p6_이날지원하고제안하기좋아요.png` | 23 px | 0 |
| 표준 임신·아기 4쪽 | `shots/real_baby_p4_삼신할머니의한마디.png` | 그림 쪽(.ph) — `.bd` 없음 | 0 |
| 표준 임신·아기 5쪽 | `shots/real_baby_p5_둘이쉬기좋은날.png` | 42 px | 0 |

- 사람별 `.bd` 여유(990 화면 8쪽 전체 · e2e facts): love: 2쪽 내 사주 한 판=23px, 3쪽 내 배우자 자리=14px, 5쪽 2027년 1월 · 잠시 =52px, 6쪽 이날 약속 잡아요=22px, 7쪽 연애에서 되풀이되는 일=10px / work: 2쪽 내 일 사주 한 판=1px, 3쪽 타고난 일터 자리=34px, 5쪽 2027년 1월 · 잠시 =71px, 6쪽 이날 지원하고 제안하기 좋=23px, 7쪽 자꾸 걸려 넘어지는 곳=10px / wealth: 2쪽 내 재물 사주 한 판=23px, 3쪽 돈의 별=9px, 6쪽 2027년 1월 · 한 번=71px, 7쪽 돈이 새는 이유=32px / baby: 2쪽 부모가 되는 내 마음=11px, 3쪽 자녀의 별로 본 마음=26px, 5쪽 둘이 쉬기 좋은 날=42px, 6쪽 2027년 1월 · 마음이=25px, 7쪽 내가 지치는 이유=5px / love4: 2쪽 내 사주 한 판=23px, 3쪽 내 배우자 자리=18px, 5쪽 2027년 1월 · 힘은 =25px, 6쪽 이날 약속 잡아요=4px, 7쪽 연애에서 되풀이되는 일=10px
- **재물 완성 창 타이밍 1건 재실행**: 완성 창이 뜬 뒤 「메일로도 보내 드렸어요」 문구가 뜰 때까지 기다리고 **1.2초 더 대기 후** 캡처 → `shots/real_wealth_done_modal_390x664.png` 에 「메일로도 보내 드렸어요. / 보관함에서 30일 동안 다시 볼 수 있어요.」 표시 확인 (kfP = 「메일로도 보내 드렸어요. 보관함에서 30일 동안 다시 볼 수 있어요.」, mail=sent). 5명 모두 완성 창 문구 PASS.
- shots/: 위 9장 + 각 사람 8쪽 전체 · 완성 창 · 990 카드 = 50장 (`shots_manifest.json`).

## 4. 검증 체크
- `patch2_checks.json`: **19/19 PASS** — 소스 diff 4건·기존 유지·실측 문구(연애/일 3쪽 조사, 연애/일/baby 달력 2줄, baby 4쪽 12/12)·스트레스 양쪽 501/501·pretty 통제 비교·같은 명단.
- `baby4_phs_check.json`: baby 4쪽 `.phs` 문구 — 상태 4종 × 3명 12/12 (신규 문구 있고 「밤마을에」 없음).
- `e2e_real_result.json`: 66/66 PASS.

## 5. 라이브 무변경 · 지출 0원
- `live_nochange.txt` — HTTP GET: `/` md5 `1347eead…`(1,138,637B) · `/privacy.html` md5 `df0ccbc4…` · api free-trial 404. SSH 읽기 전용: `/opt/paljagyeol/topic_maker_v2.html` md5 `653d60d8…` (8,259,254B, 2026-12-29 12:37 그대로) · checkout 서버 파일 md5 전부 이전과 동일.
- 유료 API·실결제·실메일 발송 0 (EMAIL_PROVIDER=sink, PORTONE_MODE=mock, KAKAO_MOCK=1). 지출 0원.
- 배포 보류: patched2 는 아직 라이브에 반영되지 않음 — 형준님 승인 후 배포.

## 6. 파일
- `patch2.diff` · `md5.txt` · `stress_500_cases.json`(씨드 20261231) · `stress_500_result.json` · `patch2_checks.json` · `baby4_phs_check.json` · `e2e_real_result.json` · `audit_text_*.json` · `linecheck_text_*.json` · `shots/` + `shots_manifest.json` · `live_nochange.txt`
- (작업 폴더에만) `stress/stress_500_pages_detail.json` 1.5MB — 501건 × 2사본 쪽별 `.bd` 여유·넘침 전수, `stress/nopretty_archive/` — pretty 통제 비교용 원자료, `scripts/` 전부.
