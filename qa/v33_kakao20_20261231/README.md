# v33 — 카카오 로그인 20% 할인 쿠폰 `KAKAO20` (격리 빌드·검증 · 라이브 무변경)

2026-12-31 22:45~22:55 KST · 피클 🍌
형준님 확정: 990원 맛보기 접고, 카카오 로그인 시 모든 종목·모든 주제 20% 할인 쿠폰 (1인당 최대 1회).

| 항목 | 값 |
|---|---|
| `latpeed.patched_v33.py` (라이브 `latpeed.py 2cb644359f4c58106505b9d7603610c6` 111,739B 복사본 패치) | **`0d78d1d6deb3769a5e5b733212ca5756`** · 113,736B |
| `privacy.patched_v33.html` (라이브 `privacy.html 2b52a166c57542a22d1b7e5fc8b73074` 11,406B 복사본 패치) | **`3af679d5f7e4457e4deee1d0586f4338`** · 11,208B |
| 라이브 파일·서비스·광고·유료결제 변경 | **0** |

## 1. 래피드 Pro 쿠폰 생성 (실측)
- 관리자 `/spaces/0/boosters/coupons` → `쿠폰 만들기` → 저장하기
- 쿠폰 id `6b365c9a945ebd78f61e54cc` · 코드 **`KAKAO20`** · 이름 `카카오 로그인 전 주제 20% 할인` · **20%** · 특정 상품 혜택 OFF(모든 상품) · 유효기간 OFF(무기한) · 쿠폰 사용 횟수 ON **1인당 1회**
- 공개 상품 URL `?coupon_code=KAKAO20` 실측 (유료 결제 0):
  - `nmmWR` 990 → **792원** · `edFxr` 2,990 → **2,392원** · `gm68X` 9,900 → **7,920원** · `3yJN5` 19,800 → **15,840원**
  - 상품 페이지 배지 `지금 구매하면 쿠폰 할인이 적용돼요.`
- 결제 페이지 자동 적용: `nmmWR` 구매하기 → `/products/nmmWR/pay?theme=dark&coupon_code=KAKAO20` · 상품금액 990 · 쿠폰적용 -198 · 총 결제금액 **792원**
- **풀이 번호 + 쿠폰 공존**: `?coupon_code=KAKAO20&draft=V3H8HKXH` → `/pay?draft=V3H8HKXH&theme=dark&coupon_code=KAKAO20` (둘 다 승계, 792원 적용) ✔
- 미확인(실결제 필요): 비로그인 손님 자동 적용 여부 · 웹훅 `payment.amount` 실값(792 등) · 웹훅 customParams.draft 전달(기존 동작 의존) · 웹훅 쿠폰 필드

## 2. `latpeed.patched_v33.py` — 변경 8곳 (diff `diff/latpeed_v33.diff`)
1. `COUPON_DISCOUNT_PRICE = {topic_990: 792, newyear_990: 2392, topic_9900: 7920, topic_19800: 15840}` + `COUPON_PRICE_TO_PRODUCT` + `coupon_price_matches` + `draft_price_matches`
2. `price_matches()` — 정가 + 할인가 + legacy 990(신년)
3. `resolve_product_id()` — 할인가 4종 → 상품 id
4. `_order_from_draft()` — `draft_price_matches` (정가·할인가만, legacy 990 제외 유지)
5. `inspect_payload()` — `amountMatches` → `draft_price_matches`
6. 주문 저장 `amount` = 실제 결제액 (`int(product["price"])` → `amount`, 2곳) — 영수증·환불·매출집계
7. `normalize()` — **792 + '2027 신년' 갈래 → `TOPIC_NOT_SUPPORTED_FOR_PDF`** (792로 2,990원 신년 상품 바꿔치기 방지)
8. `inspect_payload()` 경고에도 같은 경우 추가

### 단위 테스트 — **57/57 PASS** (`tests/latpeed_v33_test_results.json`)
- 정가 4 · 할인가 4 통과 (웹훅 경로 + 풀이번호 경로 + inspect_payload)
- 변조 금액 56종 × 4상품 전부 거부 (`price_matches` · `draft_price_matches` · `resolve_product_id` · `normalize` · `inspect_payload`)
- 교차 불일치 거부, 792+신년 거부, 풀이번호 소비 + `orders.amount` 792/2392/7920/15840 저장 + 재사용 차단

## 3. `privacy.patched_v33.html` — `무료 맛보기` 12곳 → `카카오 로그인 20% 할인 쿠폰` (diff `diff/privacy_v33.diff`)
- `무료 맛보기` 12 → **0** · `맛보기` 0 · `20% 할인 쿠폰` 11
- 섹션 제목·본문 교체: 쿠폰은 래피드 결제 화면에서 모든 상품에 적용 · 추가 수집 없음(카카오 로그인 정보 + 유료 상품 정보만) · 보관은 카카오 연동 해제까지 · 사용 횟수(1인 1회)는 래피드 결제 기록으로 확인 · 임신·아기 주제 안내 유지
- 테스트 **9/9 PASS** (`tests/privacy_v33_test_results.json`)

## 4. 풀이 번호 + `?coupon_code=KAKAO20` 공존 스펙 (클로드 `index.html` 용)
- 쿠폰은 **기본 URL 에 먼저** 붙인다: `https://www.latpeed.com/products/nmmWR?coupon_code=KAKAO20` (gm68X·3yJN5·edFxr 동일). 그러면 기존 `pjDraftJoin(u)`(3433행: `?` 가 있으면 `&draft=` 결합)와 풀이번호 시트 `goUrl()`(6856행: `&draft=` 직접 결합) 모두 `...?coupon_code=KAKAO20&draft=CODE` 로 자동 공존한다 (래피드 product→pay 가 `draft`·`coupon_code` 둘 다 승계 확인).
- 로그인 안 했으면 `coupon_code` 미부착(정가). 부착 지점: `prU[3]`(3435행) · `#nyBuy data-url`(5924행) · `paYGo` 를 거치지 않는 링크가 더 있으면 전부.
- 파일: `evidence/v33_url_join_spec_check.json`

## 5. 산출물
- `patched/`, `diff/`, `tests/`, `captures/`, `evidence/`
- 캡처: `latpeed_kakao20_editor_before_save` · `latpeed_coupon_detail_kakao20` · `latpeed_product_nmmWR_coupon_KAKAO20_792` · `latpeed_product_nmmWR_792_price` · `latpeed_pay_nmmWR_coupon_applied_792_leftpanel` · `latpeed_pay_nmmWR_draft_and_coupon_coexist_leftpanel` (결제 화면 캡처는 계정 메일이 있어 왼쪽 금액 패널만 잘라 업로드)
