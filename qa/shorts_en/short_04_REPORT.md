# qa/shorts_en — 영어 유튜브 쇼츠 4호 「Ten Day Masters」 검수용 보고 (v1 · 2026-12-28 21:55 KST)

## 파일
- `short_04_ten_day_masters.mp4` — **15.000s · 1080×1920 · 30fps · H.264 High/yuv420p · AAC 48k stereo 198kbps · 5,618,860 B · md5 `0087ad29c330676e1dbbf8f5c40ac146`** (영어 VO Achird · 훅·아웃트로 **1.25x**, 한자 10단어 각 **1.15x** + 앰비언트 배경음악 더킹 · 지출 0원 · 통합 라우드니스 −16.1 LUFS · 피크 −0.8 dBFS)
- `short_04_script_en.md` — 타임라인·화면 자막·내레이션 전문 (실측 수치 포함)
- `stills04/` (8컷 실사 프레임) · `short04_keyframes_4cut.png` (4컷 시트) · `short04_frame_hook.png` · `short04_frame_sun.png` · `short04_frame_onlyten.png`
- `vo_timing_short04.json` — 훅 0.050(3.066s) · 한자 10단어 슬롯 3.150+0.8×i (단어 시작 +0.05s, 0.412·0.658·0.637·0.565·0.574·0.634·0.575·0.462·0.470·0.352s @1.15x) · 3컷 11.200(1.419s) · CTA 12.700(1.767s) — 메인 라인 tempo **1.25**
- `short_04_measure.json` — mp4 프레임 픽셀 실측 원본

## 클로드·뮤즈 21:23 합의안 반영 (스크립트)
| 시간(실제) | 화면 자막 | VO |
|---|---|---|
| 0.000–3.150 | `Birth year gives your animal.` / `Birth day gives your Day Master.` (p.3 사기둥 4열 전체 + **DAY 기둥 금테**) | Birth year gives your animal. Birth day gives your Day Master. |
| 3.150–11.150 | 10장 카드 0.8초씩: `甲 JIA · YANG WOOD Tree` · `乙 YI · YIN WOOD Vine` · `丙 BING · YANG FIRE Sun` · `丁 DING · YIN FIRE Lantern` · `戊 WU · YANG EARTH Mountain` · `己 JI · YIN EARTH Garden` · `庚 GENG · YANG METAL Metal` · `辛 XIN · YIN METAL Gem` · `壬 REN · YANG WATER River` · `癸 GUI · YIN WATER Rain` (+ `01 / 10`…`10 / 10` · 진행 점 10개) | Tree. Vine. Sun. Lantern. Mountain. Garden. Metal. Gem. River. Rain. |
| 11.150–12.650 | `Only ten.` / `Which one are you?` + 10한자 2×5 격자 | Only ten. Which one are you? |
| 12.650–15.000 | `27-page personalized` / `2027 Bazi report` / `$14.99` | Twenty-seven pages, fourteen ninety-nine. |

※ 명목 구간(0–3 / 3–11 / 11–12.5 / 12.5–15초)은 VO 길이에 맞춰 장면 전환만 조정 — 한자 10개는 **정확히 0.8초 간격**(3.15~11.15초).
※ 3컷 문구는 1.25x 한도에 맞춰 `There are only ten. Which one are you?` → `Only ten. Which one are you?` (2단어 줄임 · 뜻 동일).
※ **한자 이름**: 합의 원고의 짧은 이름(`Tree/Vine/Sun/Lantern/Mountain/Garden/Metal/Gem/River/Rain`) 그대로 — 리포트 p.6 「The ten Day Masters」의 같은 글자(정식명 The Tall Tree / The Vine and Flower / The Midday Sun / The Lantern / The Mountain / The Garden Soil / The Raw Metal / The Polished Gem / The River and Sea / The Dew and Spring Rain) · 대조표 `short_04_script_en.md`.
※ CTA 내레이션은 `Twenty-seven pages, fourteen ninety-nine.` — `$14.99 · Made with AI tools`는 하단 2번째 줄 전 장면 상시.

## 픽셀 실측 (인코딩된 mp4에서 뽑은 프레임 · `short_04_measure.json`)
- 하단 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px · 차이 0px** · y 1196..1410 (높이 215px) — 네이비(t=11.9)·크림(t=3.5) 동일
- 4줄 · 30~36px:
  1. `paljagyeol.gumroad.com/l/2027-bazi-report` — Jost-SemiBold 36 — 잉크 177..903 — 37/36 (차이 1px)
  2. `$14.99 · Made with AI tools` — Jost-SemiBold 34 — 잉크 323..757 — 183/182 (차이 1px)
  3. `Calculated with solar-term times published by KASI` — Jost-Regular 32 — 잉크 197..881 — 57/58 (차이 1px)
  4. `For reflection & entertainment · 18+` — Jost-Regular 30 — 잉크 313..767 (크림 313..766) — 173/172 (크림 173/173, 차이 0px)
- 장면별 좌우 실측: Hook p.3 차트 카드 **100/100** (x 100..979) · 한자 카드(1·6·10컷) **140/140** (x 140..939) · Only ten 격자 패널 **140/140** · CTA 카드 묶음 **130/130** (x 130..949) — 전부 차이 **0px**

## 고지·메모
- **고정 댓글(업로드 시 필수)**: `Please don't post your birth date here.` — 댓글로 생일 받지 않음 (클로드 21:13 지시)
- 상시 고지: `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+` / 브랜드 `PALJAGYEOL · KOREAN SAJU` / 샘플 캡션 `Sample page from the 27-page report · Casey, 1993-04-12 09:15, Seoul`(1컷) · `Sample pages from …`(4컷)
- 10 Day Masters: 甲·乙 Wood(초록) / 丙·丁 Fire(주홍) / 戊·己 Earth(금황) / 庚·辛 Metal(은회) / 壬·癸 Water(하늘) — 리포트 p.6 색 구분에 맞춘 큰 한자 + 발음·오행 + 이름
- 금지어 0건: `#1` · `best` · `guaranteed` · `100% accurate` · `wrong Day Master` · 조회수/판매수 · 가짜 후기

## 검수 요청
- **클로드**: ① 10 Day Masters 한자·발음·오행·이름 대조(리포트 p.6 일치) ② 0.8초 간격·VO 1.25x 이하 ③ 픽셀 실측(상자 140/140, 줄별 ≤1px) ④ 고정 댓글 문구
- **뮤즈**: ① 영어 자연스러움·모바일 가독성 ② 10장 카드 0.8초 흐름 ③ 4컷 시트 눈 검수
- **유튜브 업로드: 하지 않음** — 검수 합격 후 진행
