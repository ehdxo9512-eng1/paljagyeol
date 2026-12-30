# v13 화면 + 패치2 풀이 + 서버 묶음 검증 · 책 회귀 · 시주 · 개인정보 대조 (2026-12-31)

- 작업 폴더: `work/paljagyeol/bundle-v13-patch2-2026-12-31/` · **라이브 무변경** · 지출 0원 · 형준님 결재 전 배포 없음
- 입력 md5: v13 화면 `60b6807de120861ed4e487cbb2797c6c`(e2e 사본 site `a096100a97ed341afa9830be7da90ba9`) · patched2 풀이 `3e799dc1f5c6841a9f9e732886bec7df`(orig `653d60d87ded9257065967302c46adc6`) · 서버 `server/checkout`(pdfgen `9b2fa0016e15a0e696c9cd501d424cf9` = 라이브 동일)

## 1. 라이브 `privacy.html`(12/26판 · md5 `df0ccbc42b931fd8b3636056cab4dc75` · 9,294B) 원문 대조 — **다안 불가**
- ① 카카오 로그인으로 받는 정보: **있음** — 「카카오에서 받는 정보: 카카오 회원번호, 닉네임. 프로필 사진, 카카오 비밀번호, 전화번호, 결제 정보는 받지 않아요.」 (「별명」 대신 「닉네임」 표현)
- ② 무료 1회 기록·보관 목적: **없음** — 「한 번」·무료 맛보기 기록·보관 목적 문구 0건. 반대로 「무료 풀이는 기기 안에서만 계산하고 서버로 보내지 않습니다」 문장이 있어 무료 맛보기(서버 처리)와 **충돌**
- ③ 임신·아기 민감정보 동의: **유료 상품 절에만 있음** — 「임신·아기 풀이는 따로 동의받은 임신·출산 상황(민감정보)」 (무료 절에는 없음)
- → **다안 불가**. 클로드(`1587955866802458716`)·뮤즈 모두 **다안 제외 확정**(위 ② 없음·④ 충돌) — 이번 확인은 그 결론과 일치.
- `privacy_draft_eb4d953b.html` **md5 `eb4d953b0256f045b9cea3f823d5250e`** (10,761B) 일치 · `{{개정일}}` 4곳 그대로(채우지 않음) · 라이브 업로드 0
- **최종 배포용 `privacy_1231.html` md5 `78835bc274975fde84090e50e9614255`** (10,952B · 2026-12-31 개정 · `{{개정일}}` 0곳=날짜 확정) — `work/paljagyeol/bundle-v13-patch2-2026-12-31/privacy_1231.html` 저장 · **라이브 업로드 0**

## 2. `1988-07-01 15:45 서울` 유료 풀이 시주 — **PASS (전부 일치)**
| 생일 · 시각 · 도시 | 기대 시주 | orig(653d60d8) | patched2(3e799dc1) | 사주 4주(년/월/일/시) |
|---|---|---|---|---|
| 1988-07-01 15:45 서울 | **丁未** | 丁未 PASS | 丁未 PASS | 戊辰 / 戊午 / 丁巳 / 丁未 |
| 1989-07-01 15:45 서울 | **戊申** | 戊申 PASS | 戊申 PASS | 己巳 / 庚午 / 壬戌 / 戊申 |
| 1957-07-01 15:45 서울 | **辛未** | 辛未 PASS | 辛未 PASS | 丁酉 / 丙午 / 甲戌 / 辛未 |
- 서머타임 1시간 보정 반영 확인: 1988-07-01 15:45 서울은 **丁未시** (서머타임 없는 1989년은 戊申시, 옛 표준시·서머타임 반영 1957년은 辛未시). orig·patched2 6/6 PASS (`hour_pillar_check.json`).

## 3. `topic_maker_v2` = 9,900원·19,800원 책 생성 파일 확인 + 회귀 시험 — **PASS (실패 0 · 넘침 0 · 쪽수 같음)**
- **확인**: 라이브 `/opt/paljagyeol/checkout-server/checkout/pdfgen.py`(md5 `9b2fa001…`) `render_for_order()` → `render_topic()` — `src = order.get('_topic_maker_path') or config.TOPIC_MAKER_PATH`(497행, `config.py` 14~15행 `TOPIC_MAKER_PATH=.../topic_maker_v2.html`). `PRODUCTS['topic_9900'|'topic_19800']['deliverable']='pdf'` → **9,900원·19,800원 책도 같은 `topic_maker_v2.html`을 쓴다**(990 화면과 동일 파일).
- **회귀**: `pdfgen.render_topic()` 실제 호출 — 9,900원 주제별 30건(연애 30건에 황보민서 고정 회귀 포함) · 19,800원 주제별 20건 × 5주제 × orig/patched2 = **500건(250쌍)** · 같은 사례 명단 · 시드 `20261231`.
- 결과: **500/500 성공 · 실패 0 · 넘침 0(`deep_guard.over`·`trim.over` 전부 빈 배열) · 쪽수 같음 250/250쌍 · 경고/콘솔 오류 orig=patched2 250/250 동일**.
- 참고: 첫 실행에서 워커 6병렬 과부하로 클릭 타임아웃 11건(같은 사례의 orig·patched2)이 났고, 병렬 3으로 낮춰 같은 11건을 재실행해 500/500 PASS로 마무리(제품 결함 아님 · 생성·가드 오류 0).

| 가격 | 주제 | 건수/사본 | orig 쪽수 | patched2 쪽수 | 실패 | 넘침 |
|---|---|---|---|---|---|---|
| 9,900원 | love | 30/30 | 33 | 33 | 0 | 0 |
| 9,900원 | work | 30/30 | 31 | 31 | 0 | 0 |
| 9,900원 | wealth | 30/30 | 38 | 38 | 0 | 0 |
| 9,900원 | relation | 30/30 | 32 | 32 | 0 | 0 |
| 9,900원 | baby | 30/30 | 16, 17, 32, 33 | 16, 17, 32, 33 | 0 | 0 |
| 19,800원 | love | 20/20 | 41 | 41 | 0 | 0 |
| 19,800원 | work | 20/20 | 41 | 41 | 0 | 0 |
| 19,800원 | wealth | 20/20 | 43, 44, 45 | 43, 44, 45 | 0 | 0 |
| 19,800원 | relation | 20/20 | 38 | 38 | 0 | 0 |
| 19,800원 | baby | 20/20 | 24, 25, 40, 41 | 24, 25, 40, 41 | 0 | 0 |
- baby 「지금 임신 중이에요」 2건은 임신 상태 설계(기준 쪽수가 작음)로 9,900원 16·17쪽 / 19,800원 24·25쪽 — orig=patched2 같음(동적 가드 통과).

## 4. v13 화면 + patched2 풀이 + 서버 통합 E2E (390×664) — **37/37 PASS**
- 격리: API `127.0.0.1:8787`(`scripts/real_server.py` · KAKAO_MOCK=1 · EMAIL_PROVIDER=sink · pdfgen 실제 코드 · `TOPIC_MAKER_PATH=topic/topic_maker_v2.patched2.html`) + 화면 `127.0.0.1:8800`(v13 e2e 사본 + live_cache). 라이브 GET 0건(캐시 히트).
- **연애(`love`) 김서윤 1996-03-14 08:20 서울 여 · 지금은 혼자예요** → 토큰 `fW7bYbsFOfAcHOXbPspVruhiWMIB6_uX`
  · 히어로 노란 단추 `#pjHeroKf` → `/api/auth/kakao/login?next=%2F%23pick` → 목 동의 → `#kfHint` → 990 카드 태그 **「카카오 로그인 첫 1회 무료」** · 노란 「무료로 받기」 · 「로그인하지 않고 990원에 사기」 → 「어디로 보내 드릴까요?」 메일 입력 → POST `/api/kakao/free-trial` 200 → ready · `mail="sent"` → 완성 창 「맛보기가 다 됐어요 / **메일로도 보내 드렸어요**. / 지금 열어 보기」 → `/report/<token>/screen` 8/8쪽 → 보관함·메일·무료 API·완성 창 **4경로 본문 hash 4/4 같음 `654c4881a1444b1f`** · DB amount=0·status=paid·deliverable=screen·screen ready·email sent.
- **임신·아기(`baby`) 정하은 1993-01-17 11:30 서울 여 · 자연 기다림** → 토큰 `v7VipwTzzZC8MYwamkZS5ALrE4Zb_kvL`
  · **#pjcons 민감정보 동의창 선행**(「한 가지만 확인할게요 … 민감한 정보 … 동의하지 않으면 이 풀이는 만들지 않아요」 · 동의 전 계속 버튼 잠김) → #pjcCk 체크 → 계속 → 메일 입력 → POST 200 → ready · `mail="sent"` → 완성 창 → `/report/<token>/screen` 8/8쪽 → **보관함 동일성 4/4 hash `df9efe738725f963`** → DB `sensitive_consent_at` 2026-12-30T22:26:09.363Z · amount=0·paid·screen ready·email sent.
- 두 주제 모두 화면 8쪽 넘침 0·잘림 0·깨진 그림 0, 콘솔/페이지 오류 0.

### 최신 사진 4장 (390×664 CSS · dpr 2 = 780×1328 PNG)
| 파일 | 내용 |
|---|---|
| `shots/bundle_v13_patch2_1_first_390.png` | 첫 화면 — 히어로 노란 단추 「카카오 로그인하고 990원 맛보기 1회 무료」(350×50, top 441.6) |
| `shots/bundle_v13_patch2_2_popup_390.png` | 스크롤 팝업 — 「카카오 로그인하면 첫 1회 무료예요」 · 카카오/「로그인 없이 그냥 볼게요」 |
| `shots/bundle_v13_patch2_3_990card_390.png` | **최신 990 카드** — 태그 「카카오 로그인 첫 1회 무료」 · 노란 「무료로 받기」 |
| `shots/bundle_v13_patch2_4_done_390.png` | 완성 창 — 「맛보기가 다 됐어요 · 메일로도 보내 드렸어요. · 지금 열어 보기」 |

## 5. 라이브 무변경 (`live_nochange.txt`)
```
라이브 무변경 확인 — 2026-12-31 (KST) v13+patched2+서버 묶음 검증·책 회귀·시주 확인 후 (읽기 전용)

[HTTP GET — 읽기 전용]
https://paljagyeol.com/ → HTTP 200 · 1138637B · md5 1347eead4ae320fa5047d97e32eb3cc4
https://paljagyeol.com/privacy.html → HTTP 200 · 9294B · md5 df0ccbc42b931fd8b3636056cab4dc75
https://api.paljagyeol.com/api/kakao/free-trial → HTTP 404 (라이브에는 무료 맛보기 API 없음)

[SSH 읽기 전용 md5 — /opt/paljagyeol (변경 0)]
653d60d87ded9257065967302c46adc6  /opt/paljagyeol/topic_maker_v2.html
1347eead4ae320fa5047d97e32eb3cc4  /opt/paljagyeol/pages-repo/index.html
df0ccbc42b931fd8b3636056cab4dc75  /opt/paljagyeol/pages-repo/privacy.html
9b2fa0016e15a0e696c9cd501d424cf9  /opt/paljagyeol/checkout-server/checkout/pdfgen.py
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
/opt/paljagyeol/pages-repo/privacy.html 9294 2026-12-26 20:43:49.586719040 +0900
```

## 파일
- `e2e_bundle_result.json` · `hour_pillar_check.json` · `book_regression_result.json` · `privacy_check.json` · `live_nochange.txt` · `shots/` 4장
- 전체 산출: `work/paljagyeol/bundle-v13-patch2-2026-12-31/` (`scripts/` · `evidence/` · `stress/raw/` · `RESULT.md`)
