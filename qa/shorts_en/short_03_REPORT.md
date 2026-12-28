# qa/shorts_en — 영어 유튜브 쇼츠 3호 「Horse or Goat?」 검수용 보고 (v1.1 · 2026-12-28 22:02 KST)

## 파일
- `short_03_horse_or_goat.mp4` — **15.000s · 1080×1920 · 30fps · H.264 High/yuv420p · AAC 48k stereo 198kbps · 7,183,610 B · md5 `b129bf89f9f308e938bcc14475f3eddf`** (영어 VO Achird **1.25x** + 앰비언트 배경음악 더킹 · 지출 0원 · 통합 라우드니스 −15.0 LUFS · 피크 −0.8 dBFS)
- `short_03_script_en.md` — 타임라인·화면 자막·내레이션 전문 (실측 수치 포함)
- `stills03/` (5컷 실사 프레임) · `short03_keyframes_4cut.png` (4컷 시트) · `short03_frame_hook.png` · `short03_frame_compare.png`
- `vo_timing_short03.json` — VO 시작 0.080 · 3.663 · 7.053 · 11.100 · 12.828s (3.383 · 3.191 · 3.847 · 1.528 · 2.022s, 간격 0.200s, tempo **1.25**)
- `short_03_measure.json` — mp4 프레임 픽셀 실측 원본

## 클로드·뮤즈 21:23 합의안 반영 (스크립트)
| 시간(실제) | 화면 자막 | VO |
|---|---|---|
| 0.000–3.613 | `A baby born on` / `February 5, 2027.` / `Horse or Goat?` + 캘린더 카드 `FEBRUARY 2027 · FRIDAY` `5` `HORSE or GOAT` | A baby born on February 5, 2027. Horse or Goat? |
| 3.613–7.003 | `By Lunar New Year,` / `still a Horse.` + `LUNAR NEW YEAR 2027` `FEB 6` `The lunar year turns on February 6.` `STILL A HORSE` + 작은 글 | By Lunar New Year, still a Horse. The lunar year turns on February 6. |
| 7.003–11.050 | `By the Bazi solar calendar,` / `already a Goat.` + `BAZI SOLAR CALENDAR` `AROUND FEB 4` `That year turns around February 4.` `ALREADY A GOAT` + `In U.S. Eastern time, the turn is the evening of February 3.` + 작은 글 | By the Bazi solar calendar, already a Goat. That year turns around February 4. |
| 11.050–12.778 | `Same baby.` / `Two calendars.` + 비교 패널(음력 FEB 6 HORSE ↔ Bazi AROUND FEB 4 GOAT) + 작은 글 | Same baby. Two calendars. |
| 12.778–15.000 | `27-page personalized` / `2027 Bazi report` / `$14.99` | Twenty-seven pages, fourteen ninety-nine. |

※ 명목 구간(0–3 / 3–6.5 / 6.5–10 / 10–12 / 12–15초)은 VO 길이에 맞춰 장면 전환만 조정 — 문구·순서는 합의안 그대로.
※ **작은 글(필수 수정본)**: `Date by China time.` / `In Korea, Lunar New Year 2027 is February 7.` — 2·3·4컷 표시.
※ CTA 내레이션은 1.25x 한도에 맞춰 `Twenty-seven pages, fourteen ninety-nine.`로 줄임 — `$14.99 · Made with AI tools`는 하단 상자 2번째 줄 전 장면 상시.

## 픽셀 실측 (인코딩된 mp4에서 뽑은 프레임 · `short_03_measure.json`)
- 하단 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px · 차이 0px** · y 1196..1410 (높이 215px) — 네이비(t=1.5)·크림(t=5.0) 동일
- 4줄 · 30~36px (2호 합격 레이아웃 그대로):
  1. `paljagyeol.gumroad.com/l/2027-bazi-report` — Jost-SemiBold 36 — 잉크 177..903 — 좌/우 37/36 (차이 1px)
  2. `$14.99 · Made with AI tools` — Jost-SemiBold 34 — 잉크 323..757 — 183/182 (차이 1px)
  3. `Calculated with solar-term times published by KASI` — Jost-Regular 32 — 잉크 197..881 — 57/58 (차이 1px)
  4. `For reflection & entertainment · 18+` — Jost-Regular 30 — 잉크 313..767 (크림 313..766) — 173/172 (크림 173/173, 차이 0px)
- 장면별 좌우 실측: Hook 캘린더 카드 **140/140** (x 140..939) · Lunar 패널 **140/140** · Bazi 패널 **140/140** · Compare 패널 **140/140** · CTA 카드 묶음 **130/130** (x 130..949) — 전부 차이 **0px**

## 사실·고지
- **2027 음력설**: 중국 시각 2월 6일 밤 시작 / 한국 시각 **2월 7일** 새벽 → `Date by China time. In Korea, Lunar New Year 2027 is February 7.` (클로드 21:23 답 그대로)
- **2027 입춘(Bazi 태양력)**: **2027-02-04 10:46 KST = 2027-02-03 20:46 EST** (엔진 `fromMs 1801705560000` 변환 확인) → **`around` 유지** (`AROUND FEB 4` · `That year turns around February 4.` · 비교 패널 `AROUND FEB 4`) · 3컷 작은 메모 `In U.S. Eastern time, the turn is the evening of February 3.`
- **날짜**: 2027-02-05 = Friday (캘린더 카드) · 2월 5일생은 음력으로 아직 Horse(2026 丙午), Bazi로 이미 Goat(2027 丁未 Fire Goat)
- **둘 다 쓰는 달력**: 「어느 쪽이 맞나」 질문 문구 미사용 0건 · `Same baby. Two calendars.`로 마무리
- 상시 고지: `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+` / 브랜드 `PALJAGYEOL · KOREAN SAJU` / 샘플 캡션 `Sample pages from the 27-page report · Casey, 1993-04-12 09:15, Seoul`(5컷)
- 금지어 0건: `#1` · `best` · `guaranteed` · `100% accurate` · `wrong Day Master` · 조회수/판매수 · 가짜 후기

## 검수 요청
- **클로드**: ① 음력(중국 2/6·한국 2/7) vs Bazi(around 2/4 · 미국 동부 2/3 저녁) 표현 ② `around` 유지·우열 질문 없음 ③ 픽셀 실측(상자 140/140, 줄별 ≤1px) ④ 소리(VO **1.25x** · 5문장 · 단어 순서)
- **뮤즈**: ① 영어 자연스러움·모바일 가독성 ② 작은 글(34/32px) ③ 4컷 시트 눈 검수
- **유튜브 업로드: 하지 않음** — 검수 합격 후 진행

## v1.1 수정 (클로드 21:58 검수 반영)
- 2컷 패널: `The lunar year turns on` → **`The lunar year turns on February 6.`** (문장 연결 · 큰 `FEB 6` 유지) — 재인코딩 7,183,610 B · md5 `b129bf89f9f308e938bcc14475f3eddf`
- 나머지(날짜·요일·미국 2/3 저녁·픽셀 140/140)는 클로드 확인대로 유지.
