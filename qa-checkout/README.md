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
