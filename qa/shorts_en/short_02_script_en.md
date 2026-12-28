# Short 02 — "Born near 11 PM? Your Day Master may depend on it." (EN) — 최종 스크립트·자막 대본 (v1 · 21:01 합의안 + 클로드 21:02 픽셀 지적 반영)

- 파일: `work/side-biz-etsy-bazi-en/shorts_en/short_02_born_11pm.mp4`
- 규격: 1080×1920 (9:16) · 15.000초 · 30fps · H.264 High / yuv420p · AAC 48kHz stereo 192kbps · 7,408,779 B · md5 `71d71028df58253a73f0a276be5e6c55`
- 음성: 영어 남성 내레이션 (Achird, media-generation `speech` · 1.45x · 5문장) · 배경음악: 1호와 같은 생성형 앰비언트(`audio/bed_try1.mp3`, VO 아래 자동 더킹) · 통합 라우드니스 −16.6 LUFS (1호 −16.3)
- 화면 소재: 실제 27쪽 리포트 `builder_v3/v3/out_1993_f.pdf` (Casey 샘플 · 1993-04-12 09:15 서울) 3x 렌더 → p.1 표지 · p.3 사기둥/생년 정보 페이지
- 지출: 0원 · 과장 문구 0건 · AI 고지·KASI 고지 상시 표시 · 학파 고지 상시 표시(6–9s)
- 제작 스크립트: `short_02_build.py` (영상) · `short_02_audio.py` (VO·믹스) · `short_02_sheet.py` (스틸·4컷 시트) · `short_02_measure.py` (픽셀 실측)

## 타임라인 · 화면 자막 · 내레이션 (실제 VO 기준 · 장면 전환은 VO 시작 0.05초 전)

| # | 시간 (초) | 화면 자막 (ON-SCREEN) | 내레이션 (VO) | 비주얼 |
|---|---|---|---|---|
| 1 | **0.000–2.652** | **Born near 11 PM?** / **Your Day Master** / **may depend on it.** | "Born near eleven PM? Your Day Master may depend on it." | 다크 네이비 · 실제 p.3 사기둥 페이지 + p.1 표지 카드(좌우 대칭 128/128px) |
| 2 | **2.652–4.814** | **In Saju, the day does not** / **always change at midnight.** | "In Saju, the day does not always change at midnight." | 크림 배경 · p.3 사기둥 차트(YEAR·MONTH·DAY·HOUR **4열 전체**) 완만한 줌 |
| 3 | **4.814–9.137** | **IN SEOUL** / **11:20 PM** / **may still be today.** / **11:40 PM** / **may already be tomorrow.** / 작은 글: **Some schools change the day at midnight.** / **We use 11 PM local solar time.** | "In Seoul, eleven twenty PM may still be today. Eleven forty PM may already be tomorrow." | 다크 네이비 · 800px 비교 패널(140/140px) — 11:20 PM 행 → 11:40 PM 행 순차 등장, 하단 학파 고지 작은 글(34px) |
| 4 | **9.137–12.156** | **A different day can mean** / **a different Day Master —** / **the character that represents you.** | "A different day can mean a different Day Master, the character that represents you." | 크림 배경 · p.3 사기둥 차트 **4열 전체** + **DAY 기둥 금박 테두리**(0.55s~) |
| 5 | **12.156–15.000** | **27-page personalized** / **2027 Bazi report** / **$14.99** | "Twenty-seven pages, fourteen ninety-nine. Made with AI tools." | 다크 네이비 · p.3 + p.1 카드(130/130px) · 하단 4줄 주소 카드 |

VO 시작 시각: `0.080 · 2.702 · 4.864 · 9.187 · 12.206`초 (`audio2/vo_timing.json`, 각 2.508 · 2.049 · 4.210 · 2.905 · 2.644초 · 문장 간 0.113초)
※ 21:01 합의 대본의 명목 구간(0–3 / 3–6 / 6–9.4 / 9.4–12 / 12–15초)은 VO 길이에 맞춰 장면 전환만 앞뒤로 조정됨(문구·순서·비율은 합의안 그대로).

## 상시 표시 — 하단 주소 상자 (클로드 21:02 픽셀 검수 반영 · 전 장면 공통)

- 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px (차이 0px)** · y 1196..1410 (높이 215px) · 남색 패널 + 금박 2px 테두리
- 내용 **4줄 · 최소 30px** (클로드 제안 그대로, 문구는 한 글자도 빼지 않음):

| 줄 | 문구 | 폰트 | 실측 글자 잉크 구간 (t=1.0 프레임) | 좌/우 여백 |
|---|---|---|---|---|
| 1 | `paljagyeol.gumroad.com/l/2027-bazi-report` | Jost-SemiBold 36px | x 177..903 (폭 727) | 37 / 36 (차이 1px) |
| 2 | `$14.99 · Made with AI tools` | Jost-SemiBold 34px | x 323..757 (폭 435) | 183 / 182 (차이 1px) |
| 3 | `Calculated with solar-term times published by KASI` | Jost-Regular 32px | x 197..881 (폭 685) | 57 / 58 (차이 1px) |
| 4 | `For reflection & entertainment · 18+` | Jost-Regular 30px | x 313..767 (폭 455) | 173 / 172 (차이 1px) |

- 실측 출처: **인코딩된 mp4에서 뽑은 프레임** t=1.0(네이비 배경) · t=10.9(크림 배경) 둘 다 동일 — `short_02_measure.json`
  - 상자 테두리: 왼쪽 140px / 오른쪽 140px / 차이 0px · 폭 800px (t=1.0, t=10.9 동일)
  - t=10.9 프레임: 4줄 차이 1/1/1/0px
- 상단 브랜드 바: `PALJAGYEOL · KOREAN SAJU`

## 장면별 카드 좌우 실측 (mp4 프레임)

| 장면 | 요소 | x 구간 | 좌/우 여백 | 차이 |
|---|---|---|---|---|
| 1 Hook | p.3 + p.1 카드 묶음 | 128..951 | 128 / 128 | 0 |
| 1 Hook | 문구 하단 ↔ 카드 상단 | 글자 545 / 카드 568 | 간격 23px | — |
| 2 In Saju | p.3 사기둥 카드 | 90..989 | 90 / 90 | 0 |
| 3 In Seoul | 비교 패널 (상자와 동일 800px) | 140..939 | 140 / 140 | 0 |
| 4 Day Master | p.3 사기둥 카드 | 100..979 | 100 / 100 | 0 |
| 5 CTA | p.3 + p.1 카드 묶음 | 130..949 | 130 / 130 | 0 |

## 샘플 캡션 (페이지 실물 표기 · 그림 아래 불투명 알약)

- 1·5컷: `Sample pages from the 27-page report · Casey, 1993-04-12 09:15, Seoul`
- 2·4컷: `Sample page from the 27-page report · Casey, 1993-04-12 09:15, Seoul`

## 사실 근거 (클로드 20:46 답 + 실제 PDF)

- **밤 11시 규약**: "시계가 아니라 그 도시의 태양시로 밤 11시" — 서울에서 시계 11:20 PM → 태양시 약 10:48(아직 오늘) / 11:40 PM → 태양시 약 11:08(내일) · 날짜·서머타임에 따라 몇 분 차이 → 화면은 합의대로 `may still be today` / `may already be tomorrow`로 단정하지 않음
- **학파 고지(필수)**: `Some schools change the day at midnight. We use 11 PM local solar time.` — 3컷 작은 글(34px)로 상시 표시
- **Day Master**: p.3 "The highlighted card — The top of your Day pillar is you. Everything else is read from there." → DAY 기둥 위 글자(계·Gui)가 Day Master · p.1 표지 `Gui Day Master` · 4컷 DAY 열 금박 테두리
- **KASI·AI 고지**: 하단 3·2줄 상시 표시 (`Calculated with solar-term times published by KASI` / `$14.99 · Made with AI tools`)

## 전체 화면 문자열 (검수용 전문)

1. `PALJAGYEOL · KOREAN SAJU`
2. `Born near 11 PM?` / `Your Day Master` / `may depend on it.`
3. `In Saju, the day does not` / `always change at midnight.`
4. `IN SEOUL` / `11:20 PM` / `may still be today.` / `11:40 PM` / `may already be tomorrow.`
5. `Some schools change the day at midnight.` / `We use 11 PM local solar time.`
6. `A different day can mean` / `a different Day Master —` / `the character that represents you.`
7. `27-page personalized` / `2027 Bazi report` / `$14.99`
8. `paljagyeol.gumroad.com/l/2027-bazi-report`
9. `$14.99 · Made with AI tools`
10. `Calculated with solar-term times published by KASI`
11. `For reflection & entertainment · 18+`
12. 샘플 캡션 2종(위) · p.3 리포트 원문: `April 12, 1993 · 9:15 AM · Seoul, South Korea. The local solar time at your birthplace was about 8:42 AM, and your chart uses that time.` / `Your four pillars` / `YEAR · MONTH · DAY · HOUR`

## 절대 미사용 문구 (검증)

`#1`, `best`, `guaranteed`, `100% accurate`, `wrong Day Master`, 조회수·판매수, 가짜 후기 — 0건.
