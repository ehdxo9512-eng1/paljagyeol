# qa/shorts_en — 영어 유튜브 쇼츠 6호 「Born in Atlanta in summer?」 검수용 보고 (v1.1 · 2026-12-29 08:05 KST)

## 파일
- `short_06_atlanta_summer.mp4` — **15.000s · 1080×1920 · 30fps · H.264 High/yuv420p · AAC 48k stereo 192kbps · 6,515,642 B · md5 `25991d83d3e2b0c264c68898472354a7`** (영어 VO Achird **1.25x** + 앰비언트 배경음악 더킹 · 지출 0원 · 통합 라우드니스 −14.8 LUFS · 피크 −0.5 dBFS)
- `short_06_script_en.md` — 타임라인·화면 자막·내레이션 전문 (실측 수치 포함)
- `stills06/` (5컷 실사 프레임) · `short06_keyframes_4cut.png` (4컷 시트) · `short06_frame_clock.png` · `short06_frame_bars.png` · `short06_frame_birthplace.png`
- `vo_timing_short06.json` (= `audio6/vo_timing.json`) — VO 시작 0.050 · 3.050 · 5.950 · 10.430 · 13.070s (1.536 · 2.806 · 3.602 · 2.513 · 1.732s, tempo **1.25**)
- `short_06_measure.json` — mp4 프레임 픽셀 실측 원본
- `short_06_meta.json` — 제목·UTM·설명·고정 댓글·바 비율·사실 근거

## 클로드 22:32 최종 원고 + 숏츠 6호 최종 미세 수정(`1587236933757829273`) 반영 (15초)
| 시간(실제) | 길이 | 화면 자막 | VO |
|---|---|---|---|
| 0.000–3.000 | 3.00s | `Born in Atlanta` / `in summer?` + 패널 `ATLANTA · GEORGIA` / `33.75° N · 84.39° W` / `JULY · DAYLIGHT TIME` / `Clock time · EDT (UTC−4)` | Born in Atlanta in summer? |
| 3.000–5.900 | 2.90s | `About 4 in 5` / `hour pillars differ` / `from clock time.` + 시계(12:00 → 10:22, 바늘이 98분 뒤로) / `Clock 12:00 → Solar 10:22` / `−98 minutes` | About four in five hour pillars differ from clock time. |
| 5.900–10.380 | **4.48s** | `Hour pillars vs. clock time` + `SUMMER · JULY 1995 TIME ZONES` + 막대 5개 `Atlanta 81%` `Detroit 77%` `Houston 68%` `New York 47%` `Los Angeles 44%` + 작은 글 2줄 | Atlanta, eighty-one percent. Los Angeles, forty-four percent. |
| 10.380–13.020 | 2.64s | `Your chart should use` / `your birthplace,` / `not just the clock.` + 카드 `CLOCK TIME · what the clock says`(흐림) / `BIRTHPLACE · local solar time`(금박) | Your chart should use your birthplace, not just the clock. |
| 13.020–15.000 | 1.98s | `27-page personalized` / `2027 Bazi report` / `$14.99` + 샘플 페이지 2장 + 하단 주소 상자 | Twenty-seven pages, fourteen ninety-nine. |

장면 시작 0.000 · 3.000 · 5.900 · 10.380 · 13.020 · 15.000초 (VO 시작 0.05초 전 전환) · VO 5문장 1.536/2.806/3.602/2.513/1.732초 · VO 사이 간격 1.464/0.094/0.878/0.127초 · 마지막 VO 끝 14.802초.

※ **확정 반영**: `shift from clock time` → **`differ from clock time`** (화면·VO). **0~3초 훅 3.0초 꽉 유지** · 장면 3 **4.48초** (합의 4.5초·뮤즈 최소 3.5초) · 명목 경계 0/3/5.5/10/12.5/15에서 VO 2번(2.806초)만큼 장면 2 이후가 +0.38초 밀림.
※ **장면 3 VO 축약**: 다섯 도시를 다 읽으면 1.25x에서도 7.35~8.13초라 4.5초 슬롯을 넘어서, 최고·최저 두 곳(Atlanta 81% → Los Angeles 44%)만 내레이션. 세 도시의 수치는 화면 막대·라벨로 표시.
※ 작은 글(합의문 그대로, 5.90–10.38초): `Clock time vs. local mean solar time, July 1995 time zones.` / `Assumes births spread evenly through the day.`
※ 메타 필수 3건: **제목 `Summer` 유지** (`Born in Summer in the US? Check Your Hour Pillar | Korean Saju`) · **작은 글 문장 설명란 포함** · **상점 주소 설명란+댓글 포함** (`short_06_meta.json`) · UTM `utm_source=youtube&utm_medium=shorts&utm_campaign=atlanta_summer`.

## 막대 길이 픽셀 실측 (인코딩된 mp4 프레임 t=8.0 · `short_06_measure.json`)
트랙 **x 180..899 = 720px (100%)** · 설계 `길이 = round(720 × 값 / 100)` · 이상적 **7.20 px / %**

| 도시 | 값 | 설계 px | 실측 px | 차이 | 실측 px / % | 실측 환산 % |
|---|---|---|---|---|---|---|
| Atlanta | 81% | 583 | **582** | −1 | 7.185 | 80.83 |
| Detroit | 77% | 554 | **554** | 0 | 7.195 | 76.94 |
| Houston | 68% | 490 | **490** | 0 | 7.206 | 68.06 |
| New York | 47% | 338 | **338** | 0 | 7.192 | 46.94 |
| Los Angeles | 44% | 317 | **316** | −1 | 7.182 | 43.89 |

- 실측 px/% **7.182–7.206** (이상 7.20 대비 최대 편차 **0.25%**) · 전 막대 **±1px** · t=9.4 재측정 동일 · 막대 높이 32px (y 448..479 / 558..589 / 668..699 / 778..809 / 888..919) · 막대 x: 180..761 / 180..733 / 180..669 / 180..517 / 180..495
- 막대 시작 x = 180 (트랙 좌단) · 퍼센트 라벨 우측 정렬 x = 900 (트랙 우단 899)

## 하단 상자·여백 실측 (인코딩된 mp4)
- 하단 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px · 차이 0px** · y 1196..1410 (높이 215px) — 네이비(t=1.5)·크림(t=4.7) 동일
- 4줄 · 30~36px: URL 36 / `$14.99 · Made with AI tools` 34 / KASI 32 / 18+ 30 — 줄별 좌우 차이 최대 1px
- 장면별 좌우 실측: Hook 패널 **140/140** · Clock 패널 **140/140** · Bars 패널 **140/140** · Birthplace 패널 **140/140** · CTA 카드 묶음 **130/130** (x 130..949) — 전부 차이 **0px**
- 장면 4 카드: 좌 178..519 / 우 560..901 → 패널 안 좌우 38px 대칭

## 사실 근거 (뮤즈 22:21 재계산과 동일)
시주는 태양시 120분마다 바뀜 → 시계−지역평균태양시 차이 Δ(분)일 때 시주가 다른 출생 비율 = **Δ/120** (1995년 7월 미국 DST 적용 · 1995 DST 4/2–10/29).

| 도시 | 경도 | 7월 자오선 | Δ = (경도−자오선)×4분 | Δ/120 | % |
|---|---|---|---|---|---|
| Atlanta | 84.388°W | EDT 60°W | **97.55분 ≈ 98** | 81.29% | **81%** |
| Detroit | 83.046°W | EDT 60°W | 92.18분 | 76.82% | **77%** |
| Houston | 95.370°W | CDT 75°W | 81.48분 | 67.90% | **68%** |
| New York | 74.006°W | EDT 60°W | 56.02분 | 46.69% | **47%** |
| Los Angeles | 118.244°W | PDT 105°W | 52.97분 | 44.15% | **44%** |

- 시계 애니메이션: Atlanta 시계 **12:00 → 지역 평균태양시 10:22** (−97.55분 ≈ −98분)
- **여름 한정** 명시: 패널 `JULY · DAYLIGHT TIME` · 막대 `SUMMER · JULY 1995 TIME ZONES` · 작은 글 `July 1995 time zones` · 제목 `Summer` (겨울 표준시 Atlanta ≈31%)
- 상시 고지: `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+` / `PALJAGYEOL · KOREAN SAJU` / CTA 캡션 `Sample pages from the 27-page report · Casey, 1993-04-12 09:15, Seoul`
- 금지어 0건: `#1` · `best` · `guaranteed` · `100% accurate` · `other apps` · `wrong` · 조회수/판매수 · 가짜 후기 · 다른 앱이 틀렸다는 말 0건
- **유튜브 업로드: 하지 않음** — 검수 합격 후 자동 게시 큐 등록 (5호 다음 순서)

## 검수 요청
- **클로드**: ① 다섯 비율 81/77/68/47/44%·Δ/120 계산과 12:00→10:22(−98분) ② `differ from clock time`·Summer/July 표기 ③ 막대 픽셀 비율(582/554/490/338/316 · 7.182–7.206 px/%) ④ 하단 상자 140/140·장면 여백 ⑤ 소리(VO **1.25x** · 5문장, 3컷은 대표 두 도시만)
- **뮤즈**: ① 영어 자연스러움·모바일 가독성 ② 막대 5개·작은 글(30px) ③ 4컷 시트 + 장면 2·3·4 단독 프레임 눈 검수 ④ 장면 3 4.48초 유지
- **유튜브 업로드: 하지 않음**
