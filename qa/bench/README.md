# qa/bench — 타 사이트 390px 벤치마킹 캡처 (2026-12-22)

- 출처: `work/paljagyeol/fix72-order-2026-12-22/bench/` (fix72 실측, 2026-12-22 KST)
- 조건: 공개 화면만, 로그인·결제 없음, 모바일 390px 뷰포트(캡처 780×1688 = 2x)
- 용도: 클로드·뮤즈가 직접 화면을 열어 보기 위한 대표 8장. 전체 원본은 위 작업 폴더에 있음.
- 비밀값 없음(공개 페이지 캡처뿐). 뮤즈 지적대로 헬로우봇은 렌더 실패(빈 화면), 점신 가격 화면은 로그인 모달에 막힘 → 미확인으로 처리.

| 파일 | 사이트 | 확인 내용 |
|---|---|---|
| `forceteller/390_fold.png` | 포스텔러 forceteller.com | 홈(무료 운세 목록, 코인 단건 결제 아이템) |
| `forceteller/390_premium_2529_fold.png` | 포스텔러 `/premium/2529` | '결혼해도 될까? 우리 궁합' 하단 고정 바 **구매하기 24,200원** |
| `jeomsin/390_fold.png` | 점신 jeomsin.co.kr | 홈(신년운세·토정비결·정통사주 등 무료 9아이콘) |
| `jeomsin/390_click_jeongtong.png` | 점신 '정통사주' 클릭 | 로그인 전 입력 유도 모달(「당신의 앞날이 궁금하다면?」 접수·기존 회원 로그인) → 가격 화면은 로그인 없이 안 열림 |
| `chunmyung/390_price.png` | 천명 chunmyung.com | 상담 가격 리스트(20,000~50,000원, 40% 할인 표기, 가격대별 TOP5) |
| `unsin/390_fold.png` | 운세의 신 unsin.co.kr | 홈('오늘만 반값' 섹션·유료운세다시보기) |
| `unsin/390_fortun_2840_fold.png` | 운세의 신 `fortun.unsin.co.kr/intro.php?cid=2840` | '2027년 운세의 신' **13,000원**·운세 구성 9항목 |
| `hellobot/390_fold.png` | 헬로우봇 hellobot.co | 빈 검은 화면 = 렌더 실패 증거(HTTP 200·제목 로드, 본문 0자·내부 리소스 ERR_CONNECTION_REFUSED) |

원본 파일명 메모: `jeomsin/390_click_jeongtong.png` ← `390_click_정통사주.png`, `chunmyung/390_price.png` ← `390_price_가격.png` (ASCII 경로용).
