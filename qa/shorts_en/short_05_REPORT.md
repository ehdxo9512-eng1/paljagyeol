# qa/shorts_en — 영어 유튜브 쇼츠 5호 「Same birthday, same clock, different chart」 검수용 보고 (v1.1 · 2026-12-28 22:02 KST)

## 파일
- `short_05_same_birthday.mp4` — **15.000s · 1080×1920 · 30fps · H.264 High/yuv420p · AAC 48k stereo 200kbps · 5,883,990 B · md5 `46b607cc16d13bf82fcfa78733f78a0b`** (영어 VO Achird **1.25x** + 앰비언트 배경음악 더킹 · 지출 0원 · 통합 라우드니스 −16.6 LUFS · 피크 −1.0 dBFS)
- `short_05_script_en.md` — 타임라인·화면 자막·내레이션 전문 (실측 수치 포함)
- `stills05/` (5컷 실사 프레임) · `short05_keyframes_4cut.png` (4컷 시트) · `short05_frame_seoul.png` · `short05_frame_newyork.png`
- `vo_timing_short05.json` — VO 시작 0.050 · 2.874 · 6.044 · 9.145 · 12.940s (2.743 · 3.089 · 3.020 · 3.715 · 1.960s, 간격 0.081s, tempo **1.25**)
- `short_05_measure.json` — mp4 프레임 픽셀 실측 원본

## 클로드·뮤즈 21:23 합의안 반영 (스크립트 · 1.25x 한도로 일부 문구 축약)
| 시간(실제) | 화면 자막 | VO |
|---|---|---|
| 0.000–2.824 | `Same date.` / `Same clock time.` / `Two different Day Masters.` + 패널 `SAME CLOCK TIME` `JAN 15, 1995` `11:20 PM` `SEOUL · NEW YORK` | Same date. Same clock time. Two different Day Masters. |
| 2.824–5.994 | `January 15, 1995.` + 패널 `TWO CITIES` `11:20 PM` `SEOUL` `NEW YORK` `One date. One clock time. Two cities.` | January 15, 1995. 11:20 PM. |
| 5.994–9.095 | `In Seoul: sun time` / `10:47 PM` / `The Midday Sun.` + 사기둥 `甲戌 丁丑 丙午 己亥` (DAY 금테) + `丙 Bing · Yang Fire` + 작은 글 | In Seoul: sun time 10:47 PM. The Midday Sun. |
| 9.095–12.890 | `New York: sun time` / `11:24 PM` / `Next day. The Lantern.` + 사기둥 `甲戌 丁丑 丁未 庚子` (DAY 금테) + `丁 Ding · Yin Fire` + 작은 글 | New York: sun time 11:24 PM. Next day. The Lantern. |
| 12.890–15.000 | `27-page personalized` / `2027 Bazi report` / `$14.99` | Twenty-seven pages, fourteen ninety-nine. |

※ 명목 구간(0–3 / 3–6 / 6–9 / 9–12 / 12–15초)은 VO 길이에 맞춰 장면 전환만 조정.
※ **1.25x 한도로 줄인 문구** (클로드 21:23 "1.25배를 넘기지 말고 글을 줄여 주세요" · 브리프 "글이 길면 짧게 조절"):
- 3컷 `Born in Seoul: sun time 10:47 PM. The Midday Sun.` → **`In Seoul: sun time 10:47 PM. The Midday Sun.`**
- 4컷 `Born in New York: sun time 11:24 PM. Already the next day. The Lantern.` → **`New York: sun time 11:24 PM. Next day. The Lantern.`**
- **작은 글(합의문 그대로 · 6.0–12.9초 상시)**: `We change the day at 11 PM local solar time.` / `Some schools use midnight.`
- CTA 내레이션은 `Twenty-seven pages, fourteen ninety-nine.` — `$14.99 · Made with AI tools`는 하단 2번째 줄 전 장면 상시.

## 픽셀 실측 (인코딩된 mp4에서 뽑은 프레임 · `short_05_measure.json`)
- 하단 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px · 차이 0px** · y 1196..1410 (높이 215px) — 네이비(t=1.4)·크림(t=4.4) 동일
- 4줄 · 30~36px:
  1. `paljagyeol.gumroad.com/l/2027-bazi-report` — Jost-SemiBold 36 — 잉크 177..903 — 37/36 (차이 1px)
  2. `$14.99 · Made with AI tools` — Jost-SemiBold 34 — 잉크 323..757 — 183/182 (차이 1px)
  3. `Calculated with solar-term times published by KASI` — Jost-Regular 32 — 잉크 197..881 — 57/58 (차이 1px)
  4. `For reflection & entertainment · 18+` — Jost-Regular 30 — 잉크 313..767 (크림 313..766) — 173/172 (크림 173/173, 차이 0px)
- 장면별 좌우 실측: Hook 패널 **140/140** · Date 패널 **140/140** · Seoul 사기둥 패널 **140/140** · New York 사기둥 패널 **140/140** · CTA 카드 묶음 **130/130** (x 130..949) — 전부 차이 **0px**

## 사실·고지
- **같은 생년월일·시각**: 1995-01-15 **11:20 PM**.
- **서울 태양시**: 126.98°E vs KST 135°E → −32.1분 → **10:47 PM** (밤 11시 전 = 오늘) → 일간 **丙 Bing · The Midday Sun** · 사기둥 `甲戌 丁丑 丙午 己亥` (클로드 엔진 결과 그대로)
- **뉴욕 태양시**: 74.006°W vs EST 75°W → +4.0분 → **11:24 PM** (밤 11시 이후 = **다음 날**) → 일간 **丁 Ding · The Lantern** · 사기둥 `甲戌 丁丑 丁未 庚子`
- **날짜 변경 규약**: 그 도시의 태양시 밤 11시에 날짜를 바꿈 · 학파에 따라 자정 기준도 있음 → 작은 글 상시 표시
- 상시 고지: `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+` / 브랜드 `PALJAGYEOL · KOREAN SAJU` / 샘플 캡션 `Sample pages from the 27-page report · Casey, 1993-04-12 09:15, Seoul`(5컷)
- 금지어 0건: `#1` · `best` · `guaranteed` · `100% accurate` · `wrong Day Master` · 조회수/판매수 · 가짜 후기
- **게시표 메모**: 2호(`Born near 11 PM?`, 12/28 22:38 게시)와 이야기가 비슷하므로 **2호와 이틀 간격 유지** (클로드 21:23 지시).

## 검수 요청
- **클로드**: ① 서울 10:47 PM 丙 / 뉴욕 11:24 PM 丁·다음 날 · 사기둥 4열 일치 ② 밤 11시 태양시 규약·학파 고지 ③ 축약 문구(3·4컷) 사실 유지 확인 ④ 픽셀 실측(상자 140/140, 줄별 ≤1px) ⑤ 소리(VO **1.25x** · 5문장)
- **뮤즈**: ① 영어 자연스러움·모바일 가독성 ② 사기둥 4칸·작은 글(32px) ③ 4컷 시트 눈 검수
- **유튜브 업로드: 하지 않음** — 검수 합격 후 진행 (2호와 이틀 간격)

## v1.1 수정 (클로드 21:58 검수 반영)
- 1컷 패널 `SAME BIRTH MOMENT` → **`SAME CLOCK TIME`** (서울·뉴욕 11:20 PM은 같은 순간이 아님)
- 2컷 패널 `SAME CLOCK TIME` → **`TWO CITIES`**
- 재인코딩: 5,883,990 B · md5 `46b607cc16d13bf82fcfa78733f78a0b` · 사기둥·태양시·학파 글은 그대로.
