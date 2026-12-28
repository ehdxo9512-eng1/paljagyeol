# Short 03 — "Horse or Goat?" (EN) — 최종 스크립트·자막 대본 (v1.1 · 클로드·뮤즈 21:23 합의안 · 클로드 21:58 검수 반영 · VO ≤1.25x)

- 파일: `work/side-biz-etsy-bazi-en/shorts_en/short_03_horse_or_goat.mp4`
- 규격: 1080×1920 (9:16) · 15.000초 · 30fps · H.264 High / yuv420p · AAC 48kHz stereo 198kbps · 7,183,610 B · md5 `b129bf89f9f308e938bcc14475f3eddf`
- 음성: 영어 남성 내레이션 (Achird, media-generation `speech` · **1.25x** · 5문장) · 배경음악: 1호와 같은 생성형 앰비언트(`audio/bed_try1.mp3`, VO 아래 자동 더킹) · 통합 라우드니스 −15.0 LUFS · 피크 −0.8 dBFS
- 화면 소재: 실제 27쪽 리포트 `builder_v3/v3/out_1993_f.pdf` (Casey 샘플 · 1993-04-12 09:15 서울) 3x 렌더 → p.1 표지 · p.3 사기둥 (5컷 CTA 카드 + 샘플 캡션)
- 지출: 0원 · 과장 문구 0건 · AI 고지·KASI 고지 상시 표시 · `around` 유지 · 「어느 쪽이 맞나」 질문 문구 없음
- 제작 스크립트: `short_03_build.py` (영상) · `short_03_audio.py` (VO·믹스) · `short_345_sheet.py` (스틸·4컷 시트) · `short_345_measure.py` (픽셀 실측)

## 타임라인 · 화면 자막 · 내레이션 (실제 VO 기준 · 장면 전환은 VO 시작 0.05초 전)

| # | 시간 (초) | 화면 자막 (ON-SCREEN) | 내레이션 (VO) | 비주얼 |
|---|---|---|---|---|
| 1 | **0.000–3.613** | **A baby born on** / **February 5, 2027.** / **Horse or Goat?** + 캘린더 카드 `FEBRUARY 2027 · FRIDAY` / `5` / `HORSE or GOAT` | "A baby born on February 5, 2027. Horse or Goat?" | 다크 네이비 · 크림 캘린더 카드(140/140px) |
| 2 | **3.613–7.003** | **By Lunar New Year,** / **still a Horse.** + 패널 `LUNAR NEW YEAR 2027` / `FEB 6` / `The lunar year turns on February 6.` / `STILL A HORSE` + 작은 글 `Date by China time.` / `In Korea, Lunar New Year 2027 is February 7.` | "By Lunar New Year, still a Horse. The lunar year turns on February 6." | 크림 배경 · 800px 남색 패널 (140/140px) |
| 3 | **7.003–11.050** | **By the Bazi solar calendar,** / **already a Goat.** + 패널 `BAZI SOLAR CALENDAR` / `AROUND FEB 4` / `That year turns around February 4.` / `ALREADY A GOAT` / `In U.S. Eastern time, the turn is the evening of February 3.` + 작은 글(중국·한국 날짜) | "By the Bazi solar calendar, already a Goat. That year turns around February 4." | 다크 네이비 · 800px 패널 (140/140px) — `around` 유지 |
| 4 | **11.050–12.778** | **Same baby.** / **Two calendars.** + 비교 패널 `BORN FEBRUARY 5, 2027` / `LUNAR NEW YEAR · FEB 6 · HORSE` / `BAZI SOLAR CALENDAR · AROUND FEB 4 · GOAT` + 작은 글(중국·한국 날짜) | "Same baby. Two calendars." | 크림 배경 · 800px 비교 패널 (140/140px) |
| 5 | **12.778–15.000** | **27-page personalized** / **2027 Bazi report** / **$14.99** | "Twenty-seven pages, fourteen ninety-nine." | 다크 네이비 · p.3 + p.1 카드(130/130px) · 하단 4줄 주소 카드 |

VO 시작 시각: `0.080 · 3.663 · 7.053 · 11.100 · 12.828`초 (`audio3/vo_timing.json`, 각 3.383 · 3.191 · 3.847 · 1.528 · 2.022초 · 문장 간 0.200초 · **atempo 1.25x**)
※ 명목 구간(0–3 / 3–6.5 / 6.5–10 / 10–12 / 12–15초)은 VO 길이에 맞춰 장면 전환만 조정 — 문구·순서는 합의안 그대로.
※ CTA 내레이션은 1.25x 한도를 지키기 위해 `Twenty-seven pages, fourteen ninety-nine.`로 줄임 — `$14.99 · Made with AI tools`는 하단 상자 2번째 줄에 **전 장면 상시 표시**.

## 상시 표시 — 하단 주소 상자 (2호 합격 레이아웃 그대로 · 전 장면 공통)

- 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px (차이 0px)** · y 1196..1410 (높이 215px) · 남색 패널 + 금박 2px 테두리
- 내용 **4줄 · 최소 30px**:

| 줄 | 문구 | 폰트 | 실측 글자 잉크 구간 (t=1.5 프레임) | 좌/우 여백 |
|---|---|---|---|---|
| 1 | `paljagyeol.gumroad.com/l/2027-bazi-report` | Jost-SemiBold 36px | x 177..903 (폭 727) | 37 / 36 (차이 1px) |
| 2 | `$14.99 · Made with AI tools` | Jost-SemiBold 34px | x 323..757 (폭 435) | 183 / 182 (차이 1px) |
| 3 | `Calculated with solar-term times published by KASI` | Jost-Regular 32px | x 197..881 (폭 685) | 57 / 58 (차이 1px) |
| 4 | `For reflection & entertainment · 18+` | Jost-Regular 30px | x 313..767 (폭 455) | 173 / 172 (차이 1px) |

- 실측 출처: **인코딩된 mp4에서 뽑은 프레임** t=1.5(네이비) · t=5.0(크림) — `short_03_measure.json` (상자 좌우 140/140 · 차이 0px, 4줄 차이 최대 1px)

## 장면별 좌우 실측 (mp4 프레임)

| 장면 | 요소 | x 구간 | 좌/우 여백 | 차이 |
|---|---|---|---|---|
| 1 Hook | 캘린더 카드 | 140..939 | 140 / 140 | 0 |
| 2 Lunar | 남색 패널 | 140..939 | 140 / 140 | 0 |
| 3 Bazi | 남색 패널 | 140..939 | 140 / 140 | 0 |
| 4 Compare | 남색 비교 패널 | 140..939 | 140 / 140 | 0 |
| 5 CTA | p.3 + p.1 카드 묶음 | 130..949 | 130 / 130 | 0 |

## 작은 글 (필수 수정본 · 2·3·4컷 표시)

- `Date by China time.`
- `In Korea, Lunar New Year 2027 is February 7.`
- (3컷 추가 사실 메모) `In U.S. Eastern time, the turn is the evening of February 3.`

## 사실 근거

- **2027 음력설**: 중국 시각 **2월 6일** 밤 시작 → 한국 시각 **2월 7일** 새벽 (클로드 21:23 답: "작은 글 `Date by China time. In Korea, Lunar New Year 2027 is February 7.`") → 2월 5일생은 음력으로 **아직 Horse(2026 丙午)**.
- **Bazi 태양력(입춘)**: 2027 입춘 = **2027-02-04 10:46 KST** = **2027-02-03 20:46 EST** (리포트 엔진 `alex_2027_raw.json` `fromMs 1801705560000` 변환 확인) → `around February 4` 필수, 미국 동부는 2월 3일 저녁. 2월 5일생은 Bazi로 **이미 Goat(2027 丁未 Fire Goat)**.
- **날짜·요일**: 2027-02-05 = 금요일(Friday) — 캘린더 카드 표기 확인.
- **둘 다 쓰는 달력**: 우열 질문 없이 `Same baby. Two calendars.`로 마무리 (클로드 지시: 「어느 쪽이 맞나」 문구 없음).
- **AI·KASI 고지**: 하단 2·3줄 상시 표시.

## 전체 화면 문자열 (검수용 전문)

1. `PALJAGYEOL · KOREAN SAJU`
2. `A baby born on` / `February 5, 2027.` / `Horse or Goat?`
3. `FEBRUARY 2027 · FRIDAY` / `5` / `HORSE` `or` `GOAT`
4. `By Lunar New Year,` / `still a Horse.`
5. `LUNAR NEW YEAR 2027` / `FEB 6` / `The lunar year turns on February 6.` / `STILL A HORSE`
6. `Date by China time.` / `In Korea, Lunar New Year 2027 is February 7.`
7. `By the Bazi solar calendar,` / `already a Goat.`
8. `BAZI SOLAR CALENDAR` / `AROUND FEB 4` / `That year turns around February 4.` / `ALREADY A GOAT` / `In U.S. Eastern time, the turn is the evening of February 3.`
9. `Same baby.` / `Two calendars.`
10. `BORN FEBRUARY 5, 2027` / `LUNAR NEW YEAR` `FEB 6` `HORSE` `still a Horse` / `BAZI SOLAR CALENDAR` `AROUND FEB 4` `GOAT` `already a Goat`
11. `27-page personalized` / `2027 Bazi report` / `$14.99`
12. `paljagyeol.gumroad.com/l/2027-bazi-report` / `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+`
13. 샘플 캡션(5컷): `Sample pages from the 27-page report · Casey, 1993-04-12 09:15, Seoul`

## 절대 미사용 문구 (검증)

`#1`, `best`, `guaranteed`, `100% accurate`, `wrong Day Master`, 조회수·판매수, 가짜 후기, 「어느 달력이 맞나」 질문 — 0건. `around` 유지 확인.

## v1.1 수정 (클로드 21:58 검수 반영)
- 2컷 패널 문장 연결: `The lunar year turns on` → `The lunar year turns on February 6.` (FEB 6 큰 글씨 유지, `STILL A HORSE` 배지)
- 재인코딩: 7,183,610 B · md5 `b129bf89f9f308e938bcc14475f3eddf`
