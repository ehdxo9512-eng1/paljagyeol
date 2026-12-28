# Short 04 — "Ten Day Masters" (EN) — 최종 스크립트·자막 대본 (v1 · 클로드·뮤즈 21:23 합의안 · VO ≤1.25x)

- 파일: `work/side-biz-etsy-bazi-en/shorts_en/short_04_ten_day_masters.mp4`
- 규격: 1080×1920 (9:16) · 15.000초 · 30fps · H.264 High / yuv420p · AAC 48kHz stereo 198kbps · 5,618,860 B · md5 `0087ad29c330676e1dbbf8f5c40ac146`
- 음성: 영어 남성 내레이션 (Achird, media-generation `speech` · 훅·아웃트로 **1.25x**, 한자 10단어 각 **1.15x**) · 배경음악: 생성형 앰비언트(`audio/bed_try1.mp3`, VO 아래 자동 더킹) · 통합 라우드니스 −16.1 LUFS · 피크 −0.8 dBFS
- 화면 소재: 실제 27쪽 리포트 `builder_v3/v3/out_1993_f.pdf` (Casey 샘플) 3x 렌더 → p.1 표지 · p.3 사기둥 (1·13컷 CTA 카드 + 샘플 캡션). 10개 한자 카드는 같은 리포트 p.6 「The ten Day Masters」의 10글자·5행 색 구분을 따라 그림.
- 지출: 0원 · 과장 문구 0건 · AI 고지·KASI 고지 상시 표시
- 제작 스크립트: `short_04_build.py` (영상) · `short_04_audio.py` (VO·믹스) · `short_345_sheet.py` (스틸·4컷 시트) · `short_345_measure.py` (픽셀 실측)
- **고정 댓글 메모(필수)**: `Please don't post your birth date here.` — 업로드 시 고정 댓글에 반드시 포함 (댓글로 생일 받지 않음).

## 타임라인 · 화면 자막 · 내레이션 (실제 VO 기준)

| # | 시간 (초) | 화면 자막 (ON-SCREEN) | 내레이션 (VO) | 비주얼 |
|---|---|---|---|---|
| 1 | **0.000–3.150** | **Birth year gives your animal.** / **Birth day gives your Day Master.** | "Birth year gives your animal. Birth day gives your Day Master." | 크림 배경 · p.3 사기둥 4열 전체 + **DAY 기둥 금박 테두리** · 샘플 캡션 |
| 2 | **3.150–11.150** | 10장 카드 0.8초씩: `甲 JIA · YANG WOOD Tree` / `乙 YI · YIN WOOD Vine` / `丙 BING · YANG FIRE Sun` / `丁 DING · YIN FIRE Lantern` / `戊 WU · YANG EARTH Mountain` / `己 JI · YIN EARTH Garden` / `庚 GENG · YANG METAL Metal` / `辛 XIN · YIN METAL Gem` / `壬 REN · YANG WATER River` / `癸 GUI · YIN WATER Rain` (+ `01 / 10` … `10 / 10`) | "Tree." "Vine." "Sun." "Lantern." "Mountain." "Garden." "Metal." "Gem." "River." "Rain." | 크림 배경 · 800px 남색 카드 (140/140px) — 큰 한자 + 이름 + 10칸 진행 점 |
| 3 | **11.150–12.650** | **Only ten.** / **Which one are you?** + 10한자 2×5 격자 | "Only ten. Which one are you?" | 다크 네이비 · 800px 격자 패널 (140/140px) |
| 4 | **12.650–15.000** | **27-page personalized** / **2027 Bazi report** / **$14.99** | "Twenty-seven pages, fourteen ninety-nine." | 다크 네이비 · p.3 + p.1 카드(130/130px) · 하단 4줄 주소 카드 |

VO 시작 시각: 훅 `0.050`(3.066초) · 한자 10단어 슬롯 시작 `3.150 + 0.8×i` (단어 시작 `+0.05`초, 각 0.412 · 0.658 · 0.637 · 0.565 · 0.574 · 0.634 · 0.575 · 0.462 · 0.470 · 0.352초) · 3컷 `11.200`(1.419초) · CTA `12.700`(1.767초) — `audio4/vo_timing.json`
※ 명목 구간(0–3 / 3–11 / 11–12.5 / 12.5–15초)은 VO 길이에 맞춰 장면 전환만 조정 — 한자 10개는 **정확히 0.8초 간격**(3.15~11.15초).
※ 3컷 문구는 1.25x 한도에 맞춰 합의안 `There are only ten. Which one are you?`에서 `Only ten. Which one are you?`로 2단어 줄임(뜻 동일).
※ CTA 내레이션은 `Twenty-seven pages, fourteen ninety-nine.`로 줄임 — `$14.99 · Made with AI tools`는 하단 상자 2번째 줄에 **전 장면 상시 표시**.

## 10 Day Masters 대조 (합의 원고 ↔ 리포트 p.6)

| # | 한자 | 발음·오행 | 화면 이름 (합의) | 리포트 p.6 정식명 |
|---|---|---|---|---|
| 1 | 甲 | JIA · Yang Wood | Tree | The Tall Tree |
| 2 | 乙 | YI · Yin Wood | Vine | The Vine and Flower |
| 3 | 丙 | BING · Yang Fire | Sun | The Midday Sun |
| 4 | 丁 | DING · Yin Fire | Lantern | The Lantern |
| 5 | 戊 | WU · Yang Earth | Mountain | The Mountain |
| 6 | 己 | JI · Yin Earth | Garden | The Garden Soil |
| 7 | 庚 | GENG · Yang Metal | Metal | The Raw Metal |
| 8 | 辛 | XIN · Yin Metal | Gem | The Polished Gem |
| 9 | 壬 | REN · Yang Water | River | The River and Sea |
| 10 | 癸 | GUI · Yin Water | Rain | The Dew and Spring Rain |

## 상시 표시 — 하단 주소 상자 (2호 합격 레이아웃 그대로 · 전 장면 공통)

- 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px (차이 0px)** · y 1196..1410 (높이 215px)
- 내용 **4줄 · 최소 30px**: `paljagyeol.gumroad.com/l/2027-bazi-report` (36) / `$14.99 · Made with AI tools` (34) / `Calculated with solar-term times published by KASI` (32) / `For reflection & entertainment · 18+` (30)
- 실측 출처: **인코딩된 mp4 프레임** t=11.9(네이비) · t=3.5(크림) — `short_04_measure.json` (상자 140/140 · 차이 0px, 4줄 차이 최대 1px · 앞 3줄 37/36, 183/182, 57/58, 173/172)

## 장면별 좌우 실측 (mp4 프레임)

| 장면 | 요소 | x 구간 | 좌/우 여백 | 차이 |
|---|---|---|---|---|
| 1 Hook | p.3 사기둥 카드 | 100..979 | 100 / 100 | 0 |
| 2 한자 카드 (1·6·10) | 남색 카드 | 140..939 | 140 / 140 | 0 |
| 3 Only ten | 남색 격자 패널 | 140..939 | 140 / 140 | 0 |
| 4 CTA | p.3 + p.1 카드 묶음 | 130..949 | 130 / 130 | 0 |

## 전체 화면 문자열 (검수용 전문)

1. `PALJAGYEOL · KOREAN SAJU`
2. `Birth year gives your animal.` / `Birth day gives your Day Master.`
3. `THE TEN DAY MASTERS` / `01 / 10` … `10 / 10`
4. `甲` `JIA · YANG WOOD` `Tree` / `乙` `YI · YIN WOOD` `Vine` / `丙` `BING · YANG FIRE` `Sun` / `丁` `DING · YIN FIRE` `Lantern` / `戊` `WU · YANG EARTH` `Mountain` / `己` `JI · YIN EARTH` `Garden` / `庚` `GENG · YANG METAL` `Metal` / `辛` `XIN · YIN METAL` `Gem` / `壬` `REN · YANG WATER` `River` / `癸` `GUI · YIN WATER` `Rain`
5. `Only ten.` / `Which one are you?` + 10한자·이름 격자
6. `27-page personalized` / `2027 Bazi report` / `$14.99`
7. `paljagyeol.gumroad.com/l/2027-bazi-report` / `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+`
8. 샘플 캡션(1·4컷): `Sample page(s) from the 27-page report · Casey, 1993-04-12 09:15, Seoul` · p.3 리포트 원문 `Your four pillars` / `YEAR · MONTH · DAY · HOUR`

## 절대 미사용 문구 (검증)

`#1`, `best`, `guaranteed`, `100% accurate`, `wrong Day Master`, 조회수·판매수, 가짜 후기 — 0건.
