# qa/i18n_v2 — 홈 KO/JA/EN 사본 v2 + PayPal Business 준비 (2026-12-27)

- 기준 라이브: `pages-repo/index.html` md5 **`a03f802ea66ab59f02abb7bdccf7c2d3`** (`index_109c`, 2026-12-27 02:10 KST) — **라이브 무변경**
- 프로토타입: `work/paljagyeol/i18n-v2-2026-12-27/prototype/index.html` md5 `f74e1fd3717a25538b2c4e4e739b8a88` (`?lang=ko|ja|en`, 언어 선택기 `팔자결` 로고 바로 아래 줄)
- 사전: 텍스트 **255키** + 도시 65 + 속성 **45키** = 365항목 (`proto_dict_v2_review.json`, t번호 = T 0-based)
- 검수: 390×844 KO 라이브 동일(텍스트 999/999·속성 125/125) · JA/EN 넘침 신규 0 · 콘솔 error 0 · 언어 전환·동적 번역 PASS · 탭(인기·보관함·마이)·로그인 시트 한국어 잔여 0

## 파일

| 파일 | 내용 |
|---|---|
| `CHANGELOG_CLAUDE_FIXES.md` | 클로드(00:26·00:53)·뮤즈(00:51) 지적 18항목 반영/보류 표 + t95 개인정보 문구 사실 확인 + 수정안 + 검수 결과 |
| `PAYPAL_SETUP_CHECKLIST.md` | PayPal Business(KR) 1단계 — 맨 위 **🚀 바로 시작 4줄** · 형준님 직접 단계/피클 준비 단계 분리 · APM 금지 규칙 · 가격·수수료·실수령 표(#¥150/$1 제외 권고) · 웹훅·orders 스키마 설계(무변경) |
| `proto_dict_v2.py` | 번역 사전 v2 (T·CITIES·ATTRS·CHANGES_V2) |
| `proto_dict_v2_review.json` | 클로드 전수 검수용 사전 JSON (t번호 포함) |
| `proto_dict_v2_diff.json` | v1→v2 82행 전→후 diff (사유 포함) |
| `preview_390_{ko,ja,en}_v2.png` | 390×844 캡처 (선택기 로고 아래 줄 반영) |
| `support_390_{ko,ja,en}_v2_{step,sample,basis,foot}.png` | 보조 캡처 (주제 카드 4개=임신 숨김, 특상법 초안 JA 푸터 등) |
| `qa/proto_qa_v2.json` · `qa/proto_qa_v2_tabs.json` | Playwright 검수 원본 |
| `scripts/` | make_dict_v2.py · build_proto_v2.py · qa_v2.py · qa_tabs_v2.py |
| `paypal_stub/` | `paypal_config_example.env` · `paypal_routes_stub.py`(REST v2 create/capture·웹훅 서명검증·orders 마이그레이션 SQL) · `PAYPAL_BUTTON_INTEGRATION_SPEC.md`(disable-funding=paylater,applepay,googlepay + enable-funding=card) · `README.md` |
| `BUILD_MANIFEST.md` | md5·바이트 표 |
