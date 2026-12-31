# 리뷰 작성 팝업 라이브 배포 소스 (2027-01-01)

형준님 `#50619` 승인 — 결제·열람 후 리뷰 작성 팝업 + 상시 버튼 (서버 측 파일 사본).

- 적용 위치(서버): `/opt/paljagyeol/checkout-server/`
  - `checkout/app.py` → `app.py`
  - `checkout/templates/{_rv_popup.html,newyear_screen.html,screen.html,report.html}` → `templates/`
  - `static/{review_popup.css,review_popup.js}` → `static/`
- `main` 브랜치는 정적 사이트 전용이라 이 파일들의 원래 경로가 없어 **무변경**(index.html `98ede735…` 그대로).
- 노출 규칙: 유료(`amount>0`)·결제완료·후기 미작성 주문만. `amount==0` 무료 맛보기·이미 후기 쓴 주문은 `.rvf`/팝업 미노출.
- 자동 팝업 2.5초(끝 도달 후) · 주문당 1회(`localStorage['pj_rv_popup_v1:'+sha256(order_token)[:16]]`) ·
  `screen.html`(990원 업셀 화면)은 자동 팝업 없음(상시 버튼만) · 320px 이하 `등록하기` sticky.
