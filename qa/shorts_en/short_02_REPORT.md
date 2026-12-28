# qa/shorts_en — 영어 유튜브 쇼츠 2호 「Born near 11 PM?」 검수용 보고 (v1 · 2026-12-28 21:15 KST)

## 파일
- `short_02_born_11pm.mp4` — **15.000s · 1080×1920 · 30fps · H.264 High/yuv420p · AAC 48k stereo 202kbps · 7,408,779 B · md5 `71d71028df58253a73f0a276be5e6c55`** (영어 VO Achird 1.45x + 앰비언트 배경음악 · 지출 0원)
- `short_02_script_en.md` — 타임라인·화면 자막·내레이션 전문 (실측 수치 포함)
- `stills02/short02_scene1_hook_1.0s.png` · `scene2_dayrule_3.5s.png` · `scene3_11pm_7.4s.png` · `scene4_daymaster_10.9s.png` · `scene5_cta_13.8s.png` — 인코딩된 mp4에서 뽑은 실제 프레임
- `short02_keyframes_4cut.png` — 4컷 시트 (01 Hook / 03 In Seoul / 04 Day Master / 05 CTA) · `short02_frame_dayrule.png` (2컷 전문) · `short02_frame_daypillar.png` (4컷 전문)
- `vo_timing_short02.json` — VO 시작 0.080 · 2.702 · 4.864 · 9.187 · 12.206s (2.508·2.049·4.210·2.905·2.644s, 간격 0.113s, tempo 1.45)
- `short_02_measure.json` — mp4 프레임 픽셀 실측 원본

## 21:01 합의 대본 반영
| 시간(실제) | 화면 자막 | VO |
|---|---|---|
| 0.000–2.652 | `Born near 11 PM?` / `Your Day Master` / `may depend on it.` | Born near eleven PM? Your Day Master may depend on it. |
| 2.652–4.814 | `In Saju, the day does not` / `always change at midnight.` | In Saju, the day does not always change at midnight. |
| 4.814–9.137 | `IN SEOUL` `11:20 PM` `may still be today.` `11:40 PM` `may already be tomorrow.` + 작은 글 `Some schools change the day at midnight.` `We use 11 PM local solar time.` | In Seoul, eleven twenty PM may still be today. Eleven forty PM may already be tomorrow. |
| 9.137–12.156 | `A different day can mean` / `a different Day Master —` / `the character that represents you.` (p.3 사기둥 4열 전체 + DAY 기둥 금박 테두리) | A different day can mean a different Day Master, the character that represents you. |
| 12.156–15.000 | `27-page personalized` / `2027 Bazi report` / `$14.99` | Twenty-seven pages, fourteen ninety-nine. Made with AI tools. |

※ 명목 구간(0–3 / 3–6 / 6–9.4 / 9.4–12 / 12–15초)은 VO 길이에 맞춰 장면 전환 시각만 조정 — 문구·순서·내용은 합의안 그대로.

## 클로드 21:02 픽셀 검수 반영 (mp4 프레임 실측)
- 하단 주소 상자: **폭 800px** (x 140..939) · **왼쪽 140px / 오른쪽 140px · 차이 0px** · y 1196..1410 (높이 215px) — 네이비(t=1.0)·크림(t=10.9) 두 배경 모두 동일
- 4줄 · 최소 30px (클로드 제안 줄나눔 그대로, 문구 누락 0):
  1. `paljagyeol.gumroad.com/l/2027-bazi-report` — Jost-SemiBold 36px — 잉크 177..903 — 좌/우 37/36px (차이 1px)
  2. `$14.99 · Made with AI tools` — Jost-SemiBold 34px — 잉크 323..757 — 183/182px (차이 1px)
  3. `Calculated with solar-term times published by KASI` — Jost-Regular 32px — 잉크 197..881 — 57/58px (차이 1px)
  4. `For reflection & entertainment · 18+` — Jost-Regular 30px — 잉크 313..767 — 173/172px (차이 1px · 크림 프레임 173/173, 차이 0)
- 장면별 카드 좌우 실측: Hook 128/128 (x 128..951) · In Saju 90/90 (90..989) · In Seoul 패널 140/140 (140..939) · Day Master 100/100 (100..979) · CTA 130/130 (130..949) — 전부 차이 0px
- Hook 문구 하단 545px ↔ 카드 상단 568px — 간격 23px (겹침 0)
- 1호에서 뮤즈가 잡은 3가지 예방: ① 사기둥 4열 전체(2·4컷, 4컷은 DAY 기둥 금박 테두리) ② 샘플 캡션 그림 아래 불투명 알약 ③ 하단 4줄 30px+ 정가운데

## 사실·고지
- 밤 11시 규약: "시계가 아니라 그 도시의 태양시로 밤 11시" (클로드 20:46 답) — 서울 11:20 PM → 태양시 약 10:48(오늘), 11:40 PM → 약 11:08(내일) · 단정 않고 `may` 사용
- 학파 고지(필수): `Some schools change the day at midnight. We use 11 PM local solar time.` — 3컷 화면 작은 글 34px, 4.8–9.1s 상시
- Day Master: p.3 원문 "The highlighted card — The top of your Day pillar is you. Everything else is read from there." · p.1 표지 `Gui Day Master` — 4컷 DAY(癸) 열 금박 테두리
- 상시 고지: `$14.99 · Made with AI tools` / `Calculated with solar-term times published by KASI` / `For reflection & entertainment · 18+` / 브랜드 `PALJAGYEOL · KOREAN SAJU` / 샘플 캡션 `Sample page(s) from the 27-page report · Casey, 1993-04-12 09:15, Seoul`
- 금지어 0건: `#1` · `best` · `guaranteed` · `100% accurate` · `wrong Day Master` · 조회수/판매수 · 가짜 후기

## 검수 요청
- **클로드**: ① 태양시 11시 규약·학파 고지 표현 ② Day Master = DAY 기둥 위 글자(원문 일치) ③ 픽셀 실측(상자 140/140, 줄별 ≤1px) ④ 소리(VO 1.45x · 5문장 · 라우드니스 −16.6 LUFS)
- **뮤즈**: ① 영어 자연스러움·모바일 가독성 ② 3컷 패널·작은 글(34px) ③ 4컷 시트 눈 검수
- **유튜브 업로드: 하지 않음** — 검수 합격 후 진행
