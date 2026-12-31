# 신년 결(2,990) 출생 도시 경도보정 — `pdfgen.py` 격리 패치 참고본

2027-01-01 02:xx KST · 🍌 피클 · GitHub `qa` 브랜치 `qa/ny_city_patch_20270101/`
**라이브·DB·index.html·main 무변경** (격리 사본만)

## 이것은 무엇인가
- 무료 신년 미리보기(`chartOf → withBirth → k`)는 사용자가 고른 도시의 tz·경도(`#city`)로 계산되지만, 유료 `newyear_990` 화면 생성기(`pdfgen._newyear_birth_arg` / `NEWYEAR_EXTRACT_JS`)는 `city`를 넘기지 않아 **모든 유료 신년 결이 서울(126.98°) 기준**으로 계산되던 불일치의 서버 패치.
- **2027-01-01 02:31 v38 합의(클로드·뮤즈)**: 화면은 도시 입력칸을 새로 늘리지 않고 **신년 무료 미리보기도 서울 기준으로 통일**(v38 `1e1a2093…`)하기로 확정.
- 따라서 이 패치는 **당장 배포하지 않고, 해외 출생 고객 문의가 올 때 바로 쓸 수 있는 미래 대비용 격리 참고본**으로 보관한다.

## 변경 (라이브 pdfgen.py 최소 diff · +26/−2줄)
- 원문 sha256 `4575d44d0ffed1328e2f425f6a40f80b55d70217cf3788db9ab9bf6c902e17da` (79,980B · 1,535줄)
- 패치후 sha256 `983c2dff1667df6f41a9b1330a75dca3908564378438a5dd90aaa8098549742f` (81,974B)
1. `NEWYEAR_EXTRACT_JS`: `#nyGo` 클릭 전에 메인 폼 `#city` 옵션을 `b.city` 라벨로 선택(라벨→값→`서울`→첫 옵션 순 폴백). `#xp` 가 비어있지 않으면 같은 값으로 맞추고(무료 경로의 xp 우선 덮어쓰기 방지), 오버레이 `id="nyCity"` select가 있으면 같은 라벨로 채움.
2. `_newyear_city(birth)` 헬퍼: `birth.city` → `latpeed.parse_city_text` 로 73개 도시 라벨 정규화. 미전달·빈값·`None`·모르는 도시·비문자열은 `"서울"` (기존 주문 하위호환 100%).
3. `_newyear_birth_arg(birth)` 반환에 `"city": _newyear_city(birth)` 1키 추가.

## 파라미터 계약 (3줄)
1. `buildPayload("ny")` → `POST /api/drafts` **top-level `city`** = `#city` 옵션 textContent 그대로인 도시 라벨(예 `"부산"`, `"제주"`, `"도쿄"`, `"뉴욕"`, 기본 `"서울"`) — 서버 `latpeed.parse_city_text` 가 73개 도시 라벨로 정규화해 draft → 주문 `birth_json.city` 에 저장(서버 추가 변경 0).
2. `pdfgen._newyear_birth_arg(birth)` 가 `birth_json.city` 를 `NEWYEAR_EXTRACT_JS` 인자 **`b.city`** 로 전달(미전달·빈값·`None`·모르는 도시 → `"서울"`).
3. `NEWYEAR_EXTRACT_JS` 가 `#city` 옵션을 라벨로 선택한 뒤 `#nyGo` 클릭(오버레이 `id="nyCity"` select 가 있으면 같은 라벨로 함께 설정) — 무료 미리보기와 같은 `chartOf → withBirth → k` 경로.

## 검증 결과 (격리 · ALL PASS)
- **재현(무패치)**: 1995-05-15 23:10 — 서울·부산·제주·도쿄·뉴욕·빈값 모두 html md5 `5b7baab7…` 동일(버그 확인) · `_newyear_birth_arg` 에 `city` 없음.
- **단위 31건**: `_newyear_city` 폴백(미전달·None·빈값·모르는 도시·비문자열 → 서울) · 별칭/영문(`부산광역시`→부산, `Busan`→부산, `new york`→뉴욕, `오사카`(한글)→서울 — 기존 latpeed 별칭표에 영문 `osaka`만 있음) · `_newyear_birth_arg`.
- **경계 매트릭스 17건** (1995-05-15, 1995 음력 4-16, unknownTime 포함):
  - 부산 23:28 = 丁未/庚子 (서울 丙午/己亥) · 부산 01:28 = 丙午/己丑 (일주 같음·시주 바뀜) · 부산 14:30 = 서울과 동일
  - 제주 23:33 = 丙午/己亥 (서울 丁未/庚子) · 제주 01:33 = 丙午/戊子 · 제주 14:30 = 동일
  - 도쿄 23:10 = 丁未/庚子 (서울 丙午/己亥) · 도쿄 00:55 = 丙午/己丑 · 도쿄 14:30 = 동일
  - 뉴욕 23:45 = 丙午/己亥 (서울 丁未/庚子) · 뉴욕 01:40 = 丙午/戊子 · 뉴욕 14:30 = 동일
  - 각 판: 패치 JS 가 `#city` 를 골라 계산한 차트 P == 같은 페이지 `MJ_chart` 직접(도시 tz·lon) 오라클 == 파이썬 독립 오라클(zoneinfo → UTC → `utc + lon×4분` LMT → 일주 `floor((loc+1h)/day)`·시지 `floor((hh+1)/2)%12`)의 **일주·시주**.
  - 무료 미리보기(`nyPaid=false`) 차트 P == 유료 추출 차트 P (같은 입력·도시).
  - 폴백 3종(미전달·빈값·`아틀란티스`) → 서울 23:28 결과와 동일 · `unknownTime` 부산 == `unknownTime` 서울 · 음력 1995-04-16 23:28 부산 P == 양력 1995-05-15 23:28 부산 P.
- **`_screen_newyear` 유료 화면 17건** — check guard(`two 2·why 6·steps 0·rows 12·flow 24·bad false`) 전건 PASS.
  - 서울 대비 비교 12건: 일주가 바뀌는 판(부산 23:28·제주 23:33·도쿄 23:10·뉴욕 23:45)은 html·필드·rows **달라짐**, 같은 판(14:30)은 **완전 동일**.
  - 시주만 바뀌는 판(01:28·01:33·00:55·01:40)은 차트 P[3] 는 달라지지만 유료 신년 화면은 일간·일지(D·DB)·help·gi 로 쓰여 화면은 동일(모델 입력이 같으면 결과 동일 — 오히려 일관성 확인).
- **하위호환 9건**: 무패치 라이브 원문 vs 패치본 — 서울·city 키 없음·`None`·빈값·모르는 도시·`서울특별시`·`unknownTime`·음력·부산 14:30 **html/css/fields md5 9/9 동일**.

## 파일
| 경로 | md5 | 크기 | 비고 |
|---|---|---|---|
| `evidence/boundary_results.json` | `99430dd8c730` | 52,399 | 경계 매트릭스 전체 결과(ALL PASS) |
| `evidence/compat_compare.json` | `8bfd687beee3` | 1,942 | 하위호환 9건 비교(9/9 동일) |
| `evidence/compat_live.json` | `1465f65ade89` | 3,562 | 무패치 러너 출력 해시 |
| `evidence/compat_patched.json` | `4a8bb9fbb838` | 3,565 | 패치본 러너 출력 해시 |
| `evidence/repro_live_bug.json` | `e16cccaaf4dd` | 2,067 | 재현 결과(부산·제주·도쿄·뉴욕 = 서울과 같은 html md5) |
| `original/pdfgen.live.py` | `63395fa7b105` | 79,980 | 라이브 원문 사본 (sha256 4575d44d… · 79,980B) |
| `patch/README.md` | `9e7ff639a60a` | 3,753 | 패치 설명 + 파라미터 계약 3줄 |
| `patch/pdfgen.city.patch.diff` | `bd1f9c84d198` | 3,981 | unified diff (+26/−2줄) · 라이브 원문 → 패치 |
| `patch/pdfgen.patched.py` | `0a86953b4b61` | 81,974 | 패치 적용 전체 파일 (sha256 983c2dff…) |
| `scripts/build_patch.py` | `d1243c9560a2` | 5,082 | 패치 생성기(원문 해시 검산·치환 4곳 count==1) |
| `scripts/make_instrumented.py` | `37e49b2827e5` | 996 | 테스트 전용 계측 사본 생성(nyLast·MJ_chart 노출) |
| `scripts/repro_live_bug.py` | `3bad60039789` | 2,708 | 라이브(무패치) 버그 재현 — 도시 바꿔도 서울과 동일 |
| `scripts/run_live_compat.py` | `064b81663b78` | 3,145 | 하위호환 비교 러너(무패치/패치본 같은 주문) |
| `scripts/test_boundary.py` | `1e7d4633c7ba` | 21,590 | 경계·폴백·unknownTime·음력 격리 검증 |

## 시크릿 스캔 (`scan/secret_scan_result.json`)
- API 키·비밀번호·토큰·private key·`ghp_`·`xox*`·`sk-`·`AKIA`: **0**
- IPv4: **0** · 이메일: **0** · 휴대폰: **0** · 주문 토큰(`K_…`): **0**
- 테스트 입력은 전부 가상 생년월일(1995-05-15 등)·이름 "테스트" — 손님 정보 0.
