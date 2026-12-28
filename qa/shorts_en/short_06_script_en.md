# Short 06 — "Born in Atlanta in summer?" (EN) — 최종 스크립트·자막 대본 (v1.1 · 클로드 22:32 + 뮤즈 22:43 최종 원고 반영 · VO ≤1.25x)

- 파일: `work/side-biz-etsy-bazi-en/shorts_en/short_06_atlanta_summer.mp4`
- 규격: 1080×1920 (9:16) · 15.000초 · 30fps · H.264 High / yuv420p · AAC 48kHz stereo 192kbps · 6,515,642 B · md5 `25991d83d3e2b0c264c68898472354a7`
- 음성: 영어 남성 내레이션 (Achird, media-generation `speech` · **1.25x** · 5문장) · 배경음악: 생성형 앰비언트(`audio/bed_try1.mp3`, VO 아래 자동 더킹) · 통합 라우드니스 −14.8 LUFS · 피크 −0.5 dBFS
- 지출: 0원 · 과장 문구 0건 · AI 고지·KASI 고지 상시 표시 · 다른 앱 비방 0건
- 제작 스크립트: `short_06_audio.py` (VO·믹스) · `short_06_build.py` (영상) · `short_06_sheet.py` (스틸·4컷 시트) · `short_06_measure.py` (픽셀 실측)

## 확정 원고 (클로드 22:12 → 뮤즈 22:21 다듬기 → 클로드 22:32 최종 → 뮤즈 22:43 접수)

| # | 시간 (초) | 화면 자막 (ON-SCREEN) | 내레이션 (VO) | 비주얼 |
|---|---|---|---|---|
| 1 | **0.000–3.000** | **Born in Atlanta** / **in summer?** + 패널 `ATLANTA · GEORGIA` / `33.75° N · 84.39° W` / `JULY · DAYLIGHT TIME` / `Clock time · EDT (UTC−4)` | "Born in Atlanta in summer?" | 다크 네이비 · 800px 패널 (140/140px) |
| 2 | **3.000–5.900** | **About 4 in 5** / **hour pillars differ** / **from clock time.** + 패널 `CLOCK TIME vs. LOCAL SOLAR TIME` / 아날로그 시계(12:00 → 10:22, 바늘이 98분 뒤로 회전) / `Clock 12:00 → Solar 10:22` / `−98 minutes` | "About four in five hour pillars differ from clock time." | 크림 배경 · 800px 남색 패널 (140/140px) |
| 3 | **5.900–10.380** | **Hour pillars vs. clock time** + 패널 `SUMMER · JULY 1995 TIME ZONES` + 막대 5개: `Atlanta 81%` / `Detroit 77%` / `Houston 68%` / `New York 47%` / `Los Angeles 44%` + 작은 글 2줄 | "Atlanta, eighty-one percent. Los Angeles, forty-four percent." | 다크 네이비 · 800px 패널 (140/140px) · 막대 트랙 720px (x 180..899) · 막대 길이 = round(720 × 값/100) |
| 4 | **10.380–13.020** | **Your chart should use** / **your birthplace,** / **not just the clock.** + 패널: 카드 `CLOCK TIME · what the clock says` (흐림) / 카드 `BIRTHPLACE · local solar time` (금박) | "Your chart should use your birthplace, not just the clock." | 크림 배경 · 800px 남색 패널 (140/140px) · 카드 좌우 38px 대칭 |
| 5 | **13.020–15.000** | **27-page personalized** / **2027 Bazi report** / **$14.99** + 샘플 페이지 카드 2장 + 캡션 + 하단 4줄 주소 상자 | "Twenty-seven pages, fourteen ninety-nine." | 다크 네이비 · p.3 + p.1 카드(130/130px) · 1~5호 공용 CTA |

VO 시작 시각: `0.050 · 3.050 · 5.950 · 10.430 · 13.070`초 (`audio6/vo_timing.json`, 각 1.536 · 2.806 · 3.602 · 2.513 · 1.732초 · **atempo 1.25x**)
장면 시작: `0.000 · 3.000 · 5.900 · 10.380 · 13.020 · 15.000`초 (장면 전환은 VO 시작 0.05초 전 · 장면 길이 3.00 / 2.90 / **4.48** / 2.64 / 1.98초)

### 확정 원고 반영 메모
- 클로드 22:12 초안의 `shift from clock time` → 뮤즈 22:21 의견 → 클로드 22:32 최종 **`differ from clock time`** 로 교체 (화면·VO 모두). (숏츠 6호 원고 최종 미세 수정 · Discord `1587236933757829273`)
- **0~3초 훅은 3.0초 꽉 유지**. VO 2번(2.806초)이 2.5초 슬롯보다 길어서 장면 2는 3.00–5.90(2.90초), 장면 3은 합의 4.5초에 맞춰 5.90–10.38(**4.48초** · 뮤즈 "최소 3.5초" 충족), 장면 4 10.38–13.02(2.64초), 장면 5 13.02–15.00(1.98초) — 명목 경계(0/3/5.5/10/12.5/15)에서 VO 길이만큼만 뒤로 밀림.
- **장면 3 내레이션 축약**: 다섯 도시를 모두 읽으면 1.25x에서도 7.35~8.13초가 걸려 4.5초 슬롯을 넘기므로, 대표 두 곳(**Atlanta 81% → Los Angeles 44%**, 최고·최저)만 내레이션으로 읽고 나머지 세 수치는 화면 막대·라벨로 표시.
- 뮤즈 22:43 요청: **제목 Summer 유지** ✓ · **작은 글 문장을 설명란에도** ✓ (`short_06_meta.json`) · **상점 주소를 설명란·댓글에도** ✓

## 작은 글 (5.9–10.38초, 3번 화면 · 합의문 그대로)

- `Clock time vs. local mean solar time, July 1995 time zones.`
- `Assumes births spread evenly through the day.`

## 상시 표시 — 하단 주소 상자 (2호 합격 레이아웃 그대로 · 전 장면 공통)

- 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px (차이 0px)** · y 1196..1410 (높이 215px)
- 내용 **4줄 · 최소 30px**: `paljagyeol.gumroad.com/l/2027-bazi-report` (36) / `$14.99 · Made with AI tools` (34) / `Calculated with solar-term times published by KASI` (32) / `For reflection & entertainment · 18+` (30)
- 실측 출처: **인코딩된 mp4 프레임** t=1.5(네이비) · t=4.7(크림) — `short_06_measure.json` (상자 140/140 · 차이 0px, 4줄 차이 최대 1px)

## 막대 길이 비율 (인코딩된 mp4 프레임 t=8.0 실측 · `short_06_measure.json`)

트랙: x **180..899 (720px)** = 100% · 설계 `길이 = round(720 × 값 / 100)` · 이상적 **7.20 px / %**

| 도시 | 값 | 설계 px | 실측 px (mp4) | 차이 | 실측 px / % | 실측 환산 % |
|---|---|---|---|---|---|---|
| Atlanta | 81% | 583 | **582** | −1 | 7.185 | 80.83 |
| Detroit | 77% | 554 | **554** | 0 | 7.195 | 76.94 |
| Houston | 68% | 490 | **490** | 0 | 7.206 | 68.06 |
| New York | 47% | 338 | **338** | 0 | 7.192 | 46.94 |
| Los Angeles | 44% | 317 | **316** | −1 | 7.182 | 43.89 |

- 실측 px/% 범위 **7.182–7.206** (이상 7.20 대비 편차 **≤0.25%**), 모든 막대 **±1px** 이내 · 막대 높이 32px (y 448..479 / 558..589 / 668..699 / 778..809 / 888..919) · t=9.4 재측정 동일.
- 막대 시작 x = 180 (트랙 좌단과 동일) · 퍼센트 글씨 우측 정렬 x=900 (트랙 우단 899).

## 장면별 좌우 실측 (mp4 프레임)

| 장면 | 요소 | x 구간 | 좌/우 여백 | 차이 |
|---|---|---|---|---|
| 1 Hook | 남색 패널 | 140..939 | 140 / 140 | 0 |
| 2 Clock | 남색 패널 | 140..939 | 140 / 140 | 0 |
| 3 Bars | 남색 패널 | 140..939 | 140 / 140 | 0 |
| 4 Birthplace | 남색 패널 | 140..939 | 140 / 140 | 0 |
| 5 CTA | p.3 + p.1 카드 묶음 | 130..949 | 130 / 130 | 0 |

## 사실 근거 (7월 서머타임 · 도시 경도 보정만 · 하루 중 출생 시각 균등 가정)

시주(시 기둥)는 태양시 2시간(120분)마다 바뀜. 시계 시각과 지역 평균태양시(LMT)의 차이가 Δ분(0 ≤ Δ < 120)이면, 시계 기준 시주와 태양시 기준 시주가 다른 출생 시각의 비율은 **Δ / 120**. 1995년 7월은 미국 서머타임(EDT/CDT/PDT) 적용 기간(1995년 DST: 4/2–10/29).

| 도시 | 경도 | 7월 시간대 자오선 | Δ = (경도−자오선)×4분 | Δ/120 | 확정 % |
|---|---|---|---|---|---|
| Atlanta | 84.388°W | EDT (UTC−4) · 60°W | **97.55분** (≈98) | 81.29% | **81%** |
| Detroit | 83.046°W | EDT (UTC−4) · 60°W | 92.18분 | 76.82% | **77%** |
| Houston | 95.370°W | CDT (UTC−5) · 75°W | 81.48분 | 67.90% | **68%** |
| New York | 74.006°W | EDT (UTC−4) · 60°W | 56.02분 | 46.69% | **47%** |
| Los Angeles | 118.244°W | PDT (UTC−7) · 105°W | 52.97분 | 44.15% | **44%** |

- **시계 애니메이션**: Atlanta 시계 12:00 → 지역 평균태양시 **10:22** (−97.55분 ≈ **−98분**). 애니메이션은 12:00에서 10:22까지 시계 바늘이 뒤로(반시계) 도는 그림 (장면 2 시작 후 0.12–1.67초).
- **여름 한정**: 이 비율은 7월 서머타임 기준. 겨울(표준시) Atlanta는 약 31%로 떨어짐 → 제목·패널·작은 글 모두 Summer/July 표기 유지.
- **서머타임·시간대 기준연도**: 뮤즈·클로드 합의문 그대로 `July 1995 time zones`.
- AI·KASI 고지: 하단 2·3줄 상시 표시.

## 전체 화면 문자열 (검수용 전문)

1. `PALJAGYEOL · KOREAN SAJU`
2. `Born in Atlanta` / `in summer?`
3. `ATLANTA · GEORGIA` / `33.75° N · 84.39° W` / `JULY · DAYLIGHT TIME` / `Clock time · EDT (UTC−4)`
4. `About 4 in 5` / `hour pillars differ` / `from clock time.`
5. `CLOCK TIME vs. LOCAL SOLAR TIME` / `Clock 12:00 → Solar 10:22` / `−98 minutes`
6. `Hour pillars vs. clock time` / `SUMMER · JULY 1995 TIME ZONES`
7. `Atlanta 81%` / `Detroit 77%` / `Houston 68%` / `New York 47%` / `Los Angeles 44%`
8. `Clock time vs. local mean solar time, July 1995 time zones.` / `Assumes births spread evenly through the day.`
9. `Your chart should use` / `your birthplace,` / `not just the clock.`
10. `CLOCK TIME` / `what the clock says` / `BIRTHPLACE` / `local solar time`
11. `27-page personalized` / `2027 Bazi report` / `$14.99`
12. `Sample pages from the 27-page report · Casey, 1993-04-12 09:15, Seoul`
13. `paljagyeol.gumroad.com/l/2027-bazi-report` / `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+`

## 절대 미사용 문구 (검증)

`#1`, `best`, `guaranteed`, `100% accurate`, `other apps`, `wrong`, 조회수·판매수, 가짜 후기 — **0건**.
