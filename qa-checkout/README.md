# qa-checkout — 결제 화면 정적 HTML (QA 목업용 · 비밀값 없음)

`work/paljagyeol/checkout-server/` 원본에서 결제·완료·열람 화면의 정적 HTML/JS만 복사한 QA 전용 폴더입니다.
`main`에는 반영하지 않았고, `qa` 브랜치에만 있습니다.

## 파일

| 경로 | 원본 | 설명 |
|---|---|---|
| `checkout.html` | `checkout-server/static/checkout.html` | 테스트 체크아웃 화면 (원본 그대로, `fetch('/api/config')` 필요) |
| `checkout-mock.html` | `checkout.html` + 내장 목업 설정 | **정적 프리뷰용** — 서버 `/api/config`(PORTONE_MODE=mock) 공개 응답을 파일 안에 넣어 raw URL에서도 바로 렌더됨. 주문·결제 API는 서버 필요 |
| `pj-checkout.js` | `checkout-server/static/pj-checkout.js` | `index.html` 연동용 결제 클라이언트 (원본 그대로) |
| `templates/screen.html` | `checkout-server/checkout/templates/screen.html` | 990원 화면 열람 템플릿 (Jinja 변수 포함, 서버 렌더 필요) |
| `templates/report.html` | `checkout-server/checkout/templates/report.html` | 주문 재열람·완료/실패/환불 템플릿 (Jinja 변수 포함) |
| `templates/newyear_report.html` | `checkout-server/checkout/templates/newyear_report.html` | 2027 신년 결 PDF 템플릿 (Jinja 변수 포함) |
| `templates/checkout_disabled.html` | `checkout-server/checkout/templates/checkout_disabled.html` | 결제 준비 중 화면 |
| `templates/report_404.html` | `checkout-server/checkout/templates/report_404.html` | 주문 없음 화면 |
| `templates/report_expired.html` | `checkout-server/checkout/templates/report_expired.html` | 보관 기간 만료 화면 |

## 담지 않은 것
- `.env`·`.env.example`, `checkout/config.py` 등 서버 코드, `data/`, DB, 로그, PDF 생성 로직(`pdfgen.py`), 유료 본문 데이터
- PortOne 실결제키·API Secret·웹훅 시크릿·채널키 — **0건** (목업 설정은 `storeId: null`, `channels` 전부 `null`)
- 개인정보·내부 서버 주소 — 없음 (공개 안내 이메일 `ehdxo9518@gmail.com`과 공개 API 도메인 `api.paljagyeol.com`만)

## 확인
- `checkout-mock.html`은 `checkout.html`과 화면·스크립트가 같고, 맨 앞에 목업 `/api/config` 응답만 추가했습니다.
- 목업 설정은 2026-12-22 `https://api.paljagyeol.com/api/config` 응답(=`PORTONE_MODE=mock`)과 바이트 단위로 같습니다.

## 2026-12-22 갱신 (checkout 미통과 5건·도시 검색 통일·목업 문구 제거)
- 상품·갈래·지금 상황 기본 선택 제거(사용자가 직접 선택), 상품 고르기 전에는 결제 버튼 꺼짐
- 결제 버튼에 고른 금액 표시(예: `19,800원 결제하기`), 상품 미선택 시 `상품을 먼저 골라 주세요.` 안내
- 지금 상황에 `기타(직접 적기)` 옵션 + 직접 적기 칸(`statusLabel` = `기타 · 입력값`)
- 질문 2 안내문 `두 번째로 궁금한 것 (꼭 적어 주세요)`로 교체
- 체크박스 줄 터치 높이 44px 이상(360/390/430 실측)
- 출생 도시: 20곳 고르기 → 메인(pages-repo/index.html)과 같은 검색·자동완성 목록(국내 39 · 해외 34 = 73곳)
- 목업 전용 문구(`PORTONE_MODE=mock` 안내·`모의 PG 결과` 칸)는 `mode === "mock"` 렌더에서만 만든다. 실서비스(`mode != "mock"`) 렌더에는 0건(문구·DOM 모두).
- `checkout-mock.html`의 내장 목업 설정은 2026-12-22 갱신 `PORTONE_MODE=mock` `/api/config` 응답과 같습니다(`storeId: null`, `channels` 전부 `null`).

## 2026-12-22 fix66 갱신
- `checkout.html`: 생년월일 검증 문구 7종(빈칸·월 1~12·없는 날·평년 2/29·미래·연도 범위·음력 날수) + 틀린 칸 빨간 테두리(`bad`) 반영 (본문 index.html과 같은 규칙·문구).
- `checkout-mock.html`: 내장 목업 `/api/config`의 relation 갈래 label을 `인연·귀인`으로 동기화.
