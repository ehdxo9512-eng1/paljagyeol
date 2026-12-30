# 카카오 990 무료 맛보기 — 진짜 풀이 5주제 × 8쪽 전수 생성·촬영·검수 (2026-12-31)

- 격리 서버에서 **가짜 화면 데이터 shim을 끄고**, 실제 생성 코드(`worker.py` → `pdfgen.build_screen_data` → `_screen_topic_990` → `topic_maker_v2.html` `pick990`)로 **5주제 가상 인물 5명**을 생성해 **8쪽씩 전부 촬영·검수**했습니다.
- 자동 점검 **64/64 PASS** · 8쪽×5주제 = **40장**(보조 10장) · 링크 동일성 5/5(4경로 hash 동일) · **라이브 무변경 · 지출 0원**.
- 작업 폴더: `work/paljagyeol/kakao-real-report-5topics-2026-12-31/` (`scripts/e2e_real_5topics.py` · `scripts/real_server.py` · `evidence/` · `shots/`)

## 1. 격리 환경 (라이브 무연결)
- **API** `127.0.0.1:8787` — `scripts/real_server.py`: `kakao-v9-e2e-2026-12-31/server/checkout` 사본 그대로(무료 맛보기 7파일 패치본), **`pdfgen.build_screen_data` 패치 없음**. `KAKAO_MOCK=1` · `EMAIL_PROVIDER=sink` · `PORTONE_MODE=mock` · `PUBLIC_BASE_URL=http://127.0.0.1:8787`. 로컬 쿠키 shim 1개(`clear_legacy_host_cookie`)만 유지.
- **진짜 생성기** — 라이브 `/opt/paljagyeol/topic_maker_v2.html`을 **SFTP 읽기 전용**으로 복사: `8,259,254B` · md5 `653d60d87ded9257065967302c46adc6`(2026-12-29 12:37:59) + `pdf_assets/` 58장 + `fonts2/` 6개. `TOPIC_MAKER_PATH=<작업폴더>/topic/topic_maker_v2.html`.
- **화면** `127.0.0.1:8800` — v9 `index.html`(API_BASE 127.0.0.1:8787) + 로컬에 없는 정적 파일만 라이브 **읽기 전용 GET 캐시**.
- 외부 LLM 호출 0 · 유료 API 0 · 실결제 0 · 실메일 0(sink `.eml` 캡처).

## 2. 5주제 가상 인물 · 고른 상황
| 주제 | 이름 | 생년월일·시각·도시·성별 | 고른 상황(옵션 → 저장 `status_label`) | 토큰 | 표지 문구 |
|---|---|---|---|---|---|
| **연애** | 김서윤 | 1996-03-14 08:20 · 서울 · 여 | 솔로·썸 → `지금은 혼자예요` | `Oh5utx6Aqk…` | 김서윤님의 연애 이야기 |
| **일** | 박도현 | 1991-11-02 22:10 · 부산 · 남 | 재직·이직 → `이직을 생각하고 있어요` | `FSmRDJLEEJ…` | 박도현님의 일 이야기 |
| **재물** | 이지아 | 1988-07-23 14:45 · 대구 · 여 | 직장에서 월급 받아요 → `직장에서 월급 받아요` | `1eZvQ6E_X9…` | 이지아님의 재물 이야기 |
| **인연** | 최민서 | 1999-05-30 06:05 · 인천 · 여 | 가족 사이가 고민이에요 → `가족 사이가 고민이에요` | `MmN8kslFBk…` | 최민서님의 인연과 귀인 이야기 |
| **임신·아기** | 정하은 | 1993-01-17 11:30 · 서울 · 여 | 자연 기다림 → `자연스럽게 기다리고 있어요` | `3NWWs-SJhL…` | 정하은님의 아이 이야기 |

- 5명 모두 이름·생년월일·시각·도시·성별·상황이 서로 다름. **baby는 민감정보 동의 창(`#pjcons` 체크 → `#pjcOk`)을 거쳐** 주문 생성, DB `sensitive_consent_at` 기록 확인: `2026-12-30T16:53:39.941Z`.
- 이름·주제 반영: 표지 본문에 「{이름}님의 … 이야기」가 글자 그대로 일치(5/5). **상태 옵션 반영**: 990 본문은 `pick990`이 `pregnant`·상태별 쪽을 고르는 **연애·baby에서만** 달라짐 — 연애(솔로·썸)는 4쪽 「인연이 있는 곳」·7쪽 「연애에서 되풀이되는 일」·표지 「인연의 때와 사람을」 3/3, baby(자연 기다림)는 4쪽 삼신할머니 「서두르지 않아도 된단다…」 1/1. 일·재물·인연은 같은 사람으로 다른 상태를 생성해 대조한 결과(evidence/status_diff.json) 990 본문이 상태에 따라 달라지지 않음(설계) — DB `status_label`은 옵션과 정확히 매핑됨.

## 3. 생성 시간 (초)
| 주제 | worker `screen_started`→`screen_ready`(elapsed_ms) | 클릭→ready | 클릭→완성 창 |
|---|---|---|---|
| 연애 | **6.55s** (6551ms) | 6.92s | 7.87s |
| 일 | **6.02s** (6019ms) | 6.31s | 7.91s |
| 재물 | **9.38s** (9379ms) | 9.81s | 10.51s |
| 인연 | **6.85s** (6853ms) | 7.20s | 7.90s |
| 임신·아기 | **6.96s** (6959ms) | 7.84s | 8.28s |

- **5주제 worker 생성 시간: 평균 7.15s · 최소 6.02s · 최대 9.38s** (n=5).
- 참고: 클릭→ready 평균 7.62s(최소 6.31s·최대 9.81s), 클릭→완성 창 평균 8.49s. 직전 실사(topic_990 평균 11.4초)보다 빠름 — 격리 로컬·웜 캐시 조건.

## 4. 8쪽 구성 (5주제 전부 8/8)
| 주제 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| 연애 | 표지 | 내 사주 한 판 | 내 배우자 자리 | 인연이 있는 곳 | 2027년 1월 · 잠시 지키는 달 | 이날 약속 잡아요 | 연애에서 되풀이되는 일 | 이어지는 이야기(끝쪽) |
| 일 | 표지 | 내 일 사주 한 판 | 타고난 일터 자리 | 내가 빛나는 자리 | 2027년 1월 · 잠시 지키는 달 | 이날 지원하고 제안하기 좋아요 | 자꾸 걸려 넘어지는 곳 | 이어지는 이야기(끝쪽) |
| 재물 | 표지 | 내 재물 사주 한 판 | 돈의 별 | 열두 달 돈의 흐름 | 등불 아래 한 해의 살림 | 2027년 1월 · 한 번 더 살피는 달 | 돈이 새는 이유 | 이어지는 이야기(끝쪽) |
| 인연 | 표지 | 내 사람 사주 한 판 | 사람들이 먼저 보는 내 얼굴 | 귀인 그림 | 힘이 붙는 세 달 | 2027년 1월 · 힘은 붙고 흔들림도 있는 달 | 곁에 둘 사람, 거리 둘 사람 | 이어지는 이야기(끝쪽) |
| 임신·아기 | 표지 | 부모가 되는 내 마음 | 자녀의 별로 본 마음 | 삼신할머니의 한마디 | 둘이 쉬기 좋은 날 | 2027년 1월 · 마음이 편해지기 쉬운 달 | 내가 지치는 이유 | 이어지는 이야기(끝쪽) |

## 5. 자동 + 육안 점검
- **쪽 누락 없음**: 5주제 모두 `#strip > .pg` 8개 · 촬영 40장(쪽별 1장 · 390 CSS px 뷰포트 · `390×693` 쪽 × dsf2 = `780×1386` PNG, `shots/real_<topic>_p1…p8_*.png`).
- **레이아웃**(쪽별 DOM 실측, 5주제 합): 오른쪽 넘침 0 · 아래 넘침 0 · .dp 잘림 0 · 깨진 그림 0 · 가운데정렬 이탈 0/245 · 가로 넘침 0 · `document.fonts.status=loaded`(Gowun Batang·Noto Serif KR·Pretendard 모두 true) · 쪽 그림 2/2 정상(data URI 표지 + `/assets/pdf_assets` 1장).
- **유료 문구 정규식 전수 스캔**(결제·결제완료·환불·카드·주문금액·990원·9,900원·19,800원·2,990원·구매·영수증·청구·유료·할인·쿠폰·카카오페이·토스페이·가격·금액) — 1~7쪽·페이지 크롬(헤더/안내/푸터/버튼/제목) **결제 요구 0건**.
  - **예외 ① (8쪽 '이어지는 이야기' CTA — 5주제 동일)**: 「… 9,900원에서 바로 이어져요.」 / 「9,900원으로 이어서 보기」 / 「PDF 영구 소장 · **결제** 즉시 발송」 / 「9,900원 리포트에 더 담기는 것」 / 「{갈래} 9,900원 · 약 N쪽 프리미엄 PDF」 — 990 유료 상품으로 잇는 설계된 버튼·요약(무료 화면 안내 아님).
  - **예외 ② (재물 5쪽 「등불 아래 한 해의 살림」)**: 「쉬는 달 4월, 10월 / **큰 결제를 비키고** 있는 돈을 살펴요」 — 돈 조언 문장 안의 '결제'(지출)이지 결제 요구·금액·영수증 아님.
    - 재물 5쪽 「등불 아래 한 해의 살림」:  이야기를 이때 꺼내요 쉬는 달 4월, 10월 큰 결제를 비키고 있는 돈을 살펴요 벌이 자리 未(미)의 
  - 그 외 결제·환불·카드·주문금액·결제완료·영수증·청구·쿠폰·유료·구매 매치는 **0건** (`evidence/paid_scan_summary.json`).
- **육안 확인**: 표지·그림 쪽(연애 4쪽·baby 4쪽)·달력/날짜 쪽(work 6쪽)·재물 5쪽·끝쪽(연애 8쪽)·완성 창 캡처를 직접 열어 글자 가운데 정렬·그림 깨짐·폰트·여백 이상 없음을 확인.

## 6. 완성 창 ↔ 메일 ↔ 보관함 링크 동일성 (5/5 실연결)
| 주제 | 토큰 | 완성 창 「지금 열어 보기」 | 메일(HTML) 링크 | 무료 API openPath | 보관함 openPath → #screenBtn | 본문 hash(4경로) |
|---|---|---|---|---|---|---|
| 연애 | `Oh5utx6A…` | `/report/Oh5utx/screen` | `/report/Oh5utx/screen` | `/report/Oh5utx/screen` | `/report/Oh5utx` → `/report/Oh5utx/screen` | **`300198817c8bbbc8`** 4/4 동일 |
| 일 | `FSmRDJLE…` | `/report/FSmRDJ/screen` | `/report/FSmRDJ/screen` | `/report/FSmRDJ/screen` | `/report/FSmRDJ` → `/report/FSmRDJ/screen` | **`b25c7fec0eb6e6b0`** 4/4 동일 |
| 재물 | `1eZvQ6E_…` | `/report/1eZvQ6/screen` | `/report/1eZvQ6/screen` | `/report/1eZvQ6/screen` | `/report/1eZvQ6` → `/report/1eZvQ6/screen` | **`ce9fc8e30d9ffa42`** 4/4 동일 |
| 인연 | `MmN8kslF…` | `/report/MmN8ks/screen` | `/report/MmN8ks/screen` | `/report/MmN8ks/screen` | `/report/MmN8ks` → `/report/MmN8ks/screen` | **`95dd4604528447ba`** 4/4 동일 |
| 임신·아기 | `3NWWs-SJ…` | `/report/3NWWs-/screen` | `/report/3NWWs-/screen` | `/report/3NWWs-/screen` | `/report/3NWWs-` → `/report/3NWWs-/screen` | **`ffd70bf3e1d07be1`** 4/4 동일 |

- 4경로(완성 창 클릭 후 URL · 메일 HTML `<a href>` · `/api/kakao/free-trial` `order.openPath` · `/api/library` 항목 openPath → `/report/<token>`의 `#screenBtn` → `/report/<token>/screen`)를 **각각 실제로 열어** `#strip` 본문 SHA-256 앞 16자리가 **모두 같은 값**이고 이름이 본문에 있음을 확인. 보관함 항목은 `claimMethod="kakao_free"` · `amount=0` · `deliverable="screen"` · `openPath=/report/<token>`.
- 메일 제목 예: `[팔자결] 연애·결혼 핵심 한 장이 준비됐어요` (sink `.eml` 캡처).

- **DB**(5/5): `amount=0` · `status=paid` · `deliverable_type=screen` · `screen_status=ready` · `email_status=sent` · `screen_json` 8쪽 · `screen_error=null` · 이름/주제/생년월일시·도시·성별이 입력과 일치.

## 7. 라이브 무변경 · 지출 0원
```
라이브 무변경 확인 — 2026-12-31 (KST) 5주제 진짜 풀이 e2e 실행 후

[HTTP GET — 읽기 전용]
https://paljagyeol.com/ → HTTP 200 · 1138637B · md5 1347eead4ae320fa5047d97e32eb3cc4
https://paljagyeol.com/privacy.html → HTTP 200 · 9294B · md5 df0ccbc42b931fd8b3636056cab4dc75
https://api.paljagyeol.com/api/kakao/free-trial → HTTP 404 (라이브에는 무료 맛보기 API 없음 · 404)

[SSH 읽기 전용 md5 — /opt/paljagyeol (변경 0)]
653d60d87ded9257065967302c46adc6  /opt/paljagyeol/topic_maker_v2.html
1347eead4ae320fa5047d97e32eb3cc4  /opt/paljagyeol/pages-repo/index.html
df0ccbc42b931fd8b3636056cab4dc75  /opt/paljagyeol/pages-repo/privacy.html
34c2fbeeac8b5781f70eca2d4f74196c  /opt/paljagyeol/checkout-server/checkout/app.py
a44cca80a1aebafcfedb622eb9de6d8f  /opt/paljagyeol/checkout-server/checkout/config.py
40b4f8c6fa3b0f4b84985b9c1fe2fccb  /opt/paljagyeol/checkout-server/checkout/db.py
547d52a959815152167dc510a6d5f305  /opt/paljagyeol/checkout-server/checkout/delivery.py
35a96003f47d403a8c71b72fde766db9  /opt/paljagyeol/checkout-server/checkout/kakao_auth.py
c71b53790da1f0d7fd09df593684b02d  /opt/paljagyeol/checkout-server/checkout/kakao_schema.py
e9fcb3fc52e5e22cb6b9e4cda276de59  /opt/paljagyeol/checkout-server/checkout/worker.py
74d0556fb741bf5b0b350a4bceed2261  /opt/paljagyeol/checkout-server/checkout/templates/report.html
---
/opt/paljagyeol/topic_maker_v2.html 8259254 2026-12-29 12:37:59.362032856 +0900
/opt/paljagyeol/pages-repo/index.html 1138637 2026-12-30 20:35:16.814545456 +0900
---
10
20810
---
live_healthz=200
```
- 라이브 서버(`/opt/paljagyeol/`) 파일 **읽기만** 함(SFTP get · HTTP GET) · 쓰기·배포·재시작 0 · 라이브 DB 변경 0 · 지출 0원.

## 8. 스크린샷 (shots/)
- `real_<topic>_p1_표지.png` … `real_<topic>_p8_<쪽제목>.png` — 5주제 × 8쪽 = **40장** (쪽 경계별 · 390 뷰포트)
- `real_<topic>_990_card_390x664.png` — 결과 화면 990 카드 (5장)
- `real_<topic>_done_modal_390x664.png` — 「맛보기가 다 됐어요 · 지금 열어 보기」 완성 창 (5장)

## 9. 결과 JSON
- `e2e_real_result.json` — checks 64건 전부 pass · facts(인물·링크·DB·타이밍·레이아웃·촬영목록)
- `timings.json` · `paid_scan_summary.json` · `status_diff.json`(상태 옵션 대조 실험) · `live_nochange.txt`

