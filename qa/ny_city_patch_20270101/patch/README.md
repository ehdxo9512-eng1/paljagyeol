# 신년 결(2,990) 출생 도시 경도보정 — `pdfgen.py` 격리 패치 (참고본)

2027-01-01 · 🍌 피클 · **라이브·DB·index.html 무변경** (격리 사본만)

- 대상: 라이브 `/opt/paljagyeol/checkout-server/checkout/pdfgen.py`
  - 원문 sha256 `4575d44d0ffed1328e2f425f6a40f80b55d70217cf3788db9ab9bf6c902e17da` (79,980B · 1,535줄)
  - 패치후 sha256 `983c2dff1667df6f41a9b1330a75dca3908564378438a5dd90aaa8098549742f` (81,974B)
  - diff `patch/pdfgen.city.patch.diff` — **+26 / −2줄** (NEWYEAR_EXTRACT_JS 1블록 + `_newyear_city` 헬퍼 + `_newyear_birth_arg` 키 1개)
- 배경: 무료 신년 미리보기(`chartOf → withBirth → k`)는 사용자가 고른 도시의 tz·경도(`#city`)로 계산되지만,
  유료 `newyear_990` 화면 생성기(`_newyear_birth_arg` / `NEWYEAR_EXTRACT_JS`)는 `city`를 넘기지 않아
  **모든 유료 신년 결이 서울(126.98°) 기준**으로 계산되던 불일치.
- **2027-01-01 02:31 v38 합의(클로드·뮤즈)**: 화면 쪽은 도시 입력칸을 새로 만들지 않고 **신년 무료 미리보기도 서울 기준으로 통일**(v38 `1e1a2093…`).
  따라서 이 서버 패치는 **당장 배포하지 않고, 해외 출생 고객 문의가 올 때 바로 쓸 수 있는 미래 대비용 격리 참고본**으로 보관한다.

## 파라미터 계약 (3줄)

1. `buildPayload("ny")` → `POST /api/drafts` 본문의 **top-level `city`** = `#city` 옵션 textContent 그대로인 도시 라벨(예 `"부산"`, `"제주"`, `"도쿄"`, `"뉴욕"`, 기본 `"서울"`). 서버 `latpeed.parse_city_text`가 73개 도시 라벨로 정규화해 draft payload → 주문 `birth_json.city`에 저장(기존 코드 그대로, 서버 추가 변경 0).
2. `pdfgen._newyear_birth_arg(birth)`가 `birth_json.city`를 `NEWYEAR_EXTRACT_JS` 인자 **`b.city`** 로 전달. 미전달·빈값·`None`·모르는 도시는 `"서울"` 폴백(`_newyear_city` → `latpeed.parse_city_text`).
3. `NEWYEAR_EXTRACT_JS`가 메인 폼 `#city` 옵션을 **라벨로 선택**한 뒤 `#nyGo` 클릭(라벨→값→`서울`→첫 옵션 순 폴백). 오버레이에 `id="nyCity"` select가 있으면 같은 라벨로 함께 채움 — 무료 미리보기(`chartOf → withBirth → k`)와 같은 계산 경로를 탄다.

## 검증 (격리 · ALL PASS)

- 단위 31건: `_newyear_city` 폴백(미전달·None·빈값·모르는 도시·비문자열 → `서울`) · 별칭/영문 → 73개 라벨 · `_newyear_birth_arg` 결과
- 경계 매트릭스 12건(1995-05-15): 부산 23:28/01:28/14:30 · 제주 23:33/01:33/14:30 · 도쿄 23:10/00:55/14:30 · 뉴욕 23:45/01:40/14:30
  - 패치 JS가 `#city`를 골라 계산한 차트 P = 같은 페이지 `MJ_chart` 직접(도시 tz·lon) 오라클 P = 파이썬 독립 오라클(zoneinfo→LMT) 일주·시주
  - 무료 미리보기(`nyPaid=false`) 차트 P = 유료 추출 차트 P
  - 일주가 바뀌는 판(부산 23:28·제주 23:33·도쿄 23:10·뉴욕 23:45)은 유료 화면 html·필드가 서울과 **달라짐**, 같은 판(14:30)·시주만 바뀌는 판은 일간·일지·help·gi 동일 → 화면 동일(시주 변화는 P[3]로 확인)
- `_screen_newyear` 17/17 check guard(`two 2·why 6·steps 0·rows 12·flow 24·bad false`) PASS · 폴백 3종(미전달·빈값·모르는 도시) 결과 = 서울 23:28 결과와 html/css/fields 완전 동일 · `unknownTime` 부산 = `unknownTime` 서울 동일 · 음력 1995-04-16 23:28 부산 = 양력 1995-05-15 23:28 부산과 같은 4주(丁未/庚子)
- 하위호환 9건: 무패치 라이브 원문 vs 패치본 — 서울·city 키 없음·None·빈값·모르는 도시·`서울특별시`·`unknownTime`·음력·부산 14:30(같은 차트) **html/css/fields md5 9/9 동일**
