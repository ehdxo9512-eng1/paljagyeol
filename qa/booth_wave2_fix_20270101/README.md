# BOOTH 2차 4종 — 요일·겹침 수정본 (QA 2차, 2027-01-01)

클로드 1차 검수(`#2번째-부업방 1588560232592703561`) 지적 4건 전부 수정한 최종본입니다.
원본 1차 QA: `qa/booth_wave2_20270101/thumbs/`.

## 고친 것 (4장만 변경, 나머지 12장은 1차와 바이트 동일)

| 상품 | 파일 | 지적 | 수정 내용 | 실측 |
|---|---|---|---|---|
| ④ スケジュール表 | `full/04_schedule/01_thumbnail_1200.png` | **불합격 — 요일 오류** | 예시 주간표 `1月5日（月）〜1月11日（日）` → **`1月4日（月）〜1月10日（日）`**, 칸 날짜 **1/4(월) ~ 1/10(일)** | 2027년 1/4=월 … 1/10=일 (Python `calendar`) |
| ④ スケジュール表 | 같은 썸네일 | 배지가 가운데 그림 모서리 덮음 | 가운데 그림 620×349 → **548×308**, top 52 → 112 | 배지 여백 좌 52 / 우 12.7 / 상 3px, 제목 잉크와 32.2px |
| ① 和風サムネ枠 | `full/01_oshougatsu/01_thumbnail_1200.png` | 배지가 가운데 그림 모서리 덮음 | 가운데 그림 660×371 → **558×314**, top 52 → 112 (내부 텍스트 비례 축소 58→49px) | 배지 여백 좌 47 / 우 50.7 / 상 5px, 제목 잉크와 10.7px |
| ② リボン＆レース | `full/02_ribbon/03_preview_parts_1200.png` | 「800×600 透過PNG…」 글자 아래가 첫 줄 상자에 닿음 / ④ 「OK」 줄떨어짐 | 리본 상자 2줄 **20px 아래로**(y 196→216, 2행 428→448) / ④ 문구 **`④ OBSの「画像」でも使えます`** | 부제 잉크와 첫 줄 상자 **17px 간격**, ④ 한 줄(OK 없음) |
| ③ Sorairo (비공개 초안) | `full/03_sorairo/02_preview_layouts_1200.png` | 제목이 양쪽 배지와 맞붙음 | 제목 `レイアウト3種（1920×1080 透過PNG）` → **`1920×1080 透過PNG`**(48px) | 배지 여백 좌 81.7 / 우 40.5px |

## ④ 달력 전수 대조 결과 (`build/check_p4_calendar.py` · `build/p4_calendar_audit.json`)
- 2027-01-01 = **금요일**, 01-04 = **월**, 01-05 = **화**, 01-10 = **일** (`calendar` 모듈).
- 파는 ZIP `schedule_2027_8designs_v1.0.zip`: SVG 8 + PNG 8. 무료 ZIP `schedule_2027_sample_weekly_pastel_sky.zip`: SVG 1 + PNG 1.
- **ZIP·`files/` 안의 월간표 4종·주간표 4종·SVG는 전부 빈칸(기입식) 템플릿** — 구체 날짜 0건, 요일 헤더 `月 火 水 木 金 土 日` 순서 정상 → **틀린 날짜 없음 = ZIP 재생성/재압축 불필요(파일 교체 없음)**.
- 실제로 날짜가 박혀 있던 곳은 썸네일용 예시 이미지 `example_weekly_filled_1920x1080.png` 한 곳 → 수정 후 재생성.
- 월간 예시 `example_monthly_filled_1920x1080.png`(2027年1月): 1일=金 칸 시작, 1~31일 전부 `calendar.weekday(2027,1,d)`와 1:1 일치 확인.
- 틀린 문자열(`1月5日（月）`, `1月11日`, `1/11`)은 `listing_ja.md`·README·ZIP 내 텍스트에 0건.

## 파일
- `full/01_oshougatsu/` 01~04 (1200×1200) — 01만 변경
- `full/02_ribbon/` 01~04 — 03만 변경
- `full/03_sorairo/` 01~04 — 02만 변경 (초안 유지)
- `full/04_schedule/` 01~04 + `example_weekly_filled_1920x1080.png`, `example_monthly_filled_1920x1080.png` — 01만 변경
- 검증 JSON 원본: `work/booth-wave2-2027-01-01/build/fix_measurements.json`, `p4_calendar_audit.json`
- 이전(1차) 이미지 백업: `work/booth-wave2-2027-01-01/build/before_fix_20270101/`

## BOOTH 반영 상태
- 상태: **이미지 수정·검증 완료 / BOOTH 재업로드는 대기** (브라우저 사용 한도 소진으로 `manage.booth.pm` 접속 불가 → 새벽 4시 리셋 또는 리셋 티켓 후 반영 예정). 반영되면 이 항목에 item별 교체 결과·비로그인 curl 결과를 추가합니다.
