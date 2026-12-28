# 🧪 광고 전 전 주제(6종) 발송·PDF 전수 점검 (2026-12-28 12:26~12:31 KST · 무결제 dry-run)

> 형준님 `2026-12-28 12:16 KST`: "그 본격적인 광고에 앞서 모든 주제 발송 및 pdf이상 없는지 다 체크된거지?" · `12:17` "애들도 같이 검수시켜"
> **라이브 DB·실결제·실메일 0건 · 서버 파일/코드 수정 0건.** 실서버 `/tmp/preflight_1228`에서 라이브 코드로만 생성 후 삭제.

## 0. 한눈에

| 항목 | 결과 |
|---|---|
| 주제 구성 | **신년(newyear) + 5갈래(연애 love·재물 wealth·일 work·임신·아기 baby·인연 relation)** — `study(학업)` 주제는 라이브에 **없음**(index/topic_maker/config 0건) → 6번째는 **인연(relation)** |
| 무결제 생성 | **16/16 성공** (신년 2,990 화면 1 · 990 화면 5 · 9,900 PDF 5 · 19,800 PDF 5) · 예외 0 |
| 동적 쪽수 가드 | 10/10 PDF 기대쪽수=DOM=PDF 일치 |
| 990 화면 | 5/5 8쪽 · err 0 · hold=false(9,900원 버튼 ON) · 사진 로딩 OK · 가로 넘침 0 |
| 신년 2,990 화면 | check `{two:2, why:6, steps:0, rows:12, flow:24, bad:false}` · 사진 810×1440 OK · 끝쪽 30일 안내 일치 |
| PDF 위생 | phone_check `danger 0` · 금지어(`참고용`·`undefined`·`NaN`·`[object`·`{{`) **0** · 빈 쪽 0 · 하부 여백 15% 초과 **0**(최대 9.8%) · AI 고지 끝쪽 확인 |
| 라이브 해시 | `topic_maker_v2.html 048fff39` · `pages-repo/index.html 37b1aaa1`(12:17 파비콘 배포로 5dea52f4→37b1aaa1) · `pdfgen 9b2fa001` · `latpeed 2cb64435` · `app 4c640a05` · `delivery 36f8ffca` |
| DB | 주문 전후 동일: orders 9 · max id 17 · paid_sum 19,820 · events 59 · draft_codes 4 |
| 서비스 | `paljagyeol-checkout` active(PID 450975) · `/healthz` 200(내부·외부) · 웹훅 비밀 누락 `403 INVALID_WEBHOOK_SECRET` |
| Discord | 결과 `1586952692171808799` · PDF 캡처 10장 `1586952700384252057` · 990/신년 캡처 9장 `1586952707674214541` (12:43 KST) · 교차검수 요청 `1586946246772400130` (12:17) |

## 1. 주제별 결과

| 주제 | 2,990 신년 | 990 화면 | 9,900 PDF | 19,800 PDF | 판정 |
|---|---|---|---|---|---|
| **신년** newyear | 8/8쪽 · check OK | — | — | — | **PASS** |
| **연애** love | — | 8쪽 | 33쪽 (exp 33) | 41쪽 (exp 41) | **PASS** (경고 37쪽) |
| **재물** wealth | — | 8쪽 | 38쪽 (exp 38) | 43쪽 (exp 43) | **WARN** (한마디 여백) |
| **일** work | — | 8쪽 | 31쪽 (exp 31) | 41쪽 (exp 41) | **PASS** |
| **임신·아기** baby | — | 8쪽 | 33쪽 (exp 33) | 41쪽 (exp 41) | **WARN** (여백·쪽수 표기) |
| **인연** relation | — | 8쪽 | 32쪽 (exp 32) | 38쪽 (exp 38) | **PASS** |

- 가상 인물(검수용): A 윤서아 1992-08-14 09:20 서울 여 · B 강도현 1988-03-22 시각모름 부산 남 · C 김하람 1997-11-03 14:40 대전 여.
- 상태: love 지금은 혼자예요 / wealth 직장에서 월급 받아요 / work 시험을 준비하고 있어요 / baby 자연스럽게 기다리고 있어요 / relation 가족 사이가 고민이에요.
- 생성 시간: 9.1~22.2초/건 · PDF 1.7~3.3MB.
- phone_flatten 위험 쪽 평탄화: love 9900 [6,8,12] 등 → 전부 danger 0.
- `일` PDF는 표지(p1)·끝쪽이 그림 페이지(텍스트 추출 0)라 자동 AI 고지 검사가 False로 나오지만, **끝쪽 그림 안에 「풀이 글과 그림은 AI로 만들었어요」가 보임**(캡처 확인).
- 텍스트 추출 0 + 그림 페이지: love 6·8·12 / baby 7~11·17 / wealth 11·16~17·36 / work 1·6·9·16·34~35·41 / relation 14·32 — 전부 일러스트 또는 위험 쪽 평탄화(캡처 확인).

## 2. 발견 — 고칠 것 (수정 0 · 보고만)

| # | 대상 | 내용 | 심각도 |
|---|---|---|---|
| 1 | 래피드 `gm68X`·`3yJN5` 설명 | 「지금 열린 주제: 재물·돈길, 인연·귀인, 연애·결혼 **(일·이직, 임신·아기는 준비 중이에요)**」 — 12-26 5/5 오픈과 모순. 쪽수·그림 안내도 3주제(재물 약 38쪽·인연 약 32쪽·연애 약 33쪽 / 43~45·38·41)만이라 일·아기 없음 | **FAIL**(정직성) |
| 2 | `checkout/delivery.py:95` (평문 본문) | 「• **다시 보기(기간 제한 없음)**: …/report/&lt;token&gt;」 ↔ 같은 메일 96줄 「다시 보기 링크는 오늘부터 **30일** 동안 열려 있어요」·실제 만료(`retention_base_iso` 30일)와 충돌. HTML 버전엔 `기간 제한 없음` 0건(정상) — 평문만 옛 문구 | **FAIL**(문구 사실성) |
| 3 | `checkout/config.py:27-28,56,68` | 상품명 「PDF **21~26쪽** / **25~36쪽**」 ↔ 실제 31~38 / 38~43 → 주문 메일 「■ 상품: 자세히 보기 (한 주제 · PDF 21~26쪽)」과 「■ 첨부: PDF 파일 1부 (33쪽)」이 한 통에서 서로 다름 | **WARN**(표기) |
| 4 | 홈 `index.html` PCNT·`library_api.PAGES_BY_TOPIC` | 아기 9,900=**32**/19,800=**40** ↔ 실제 **33/41**(990 끝쪽은 33쪽으로 맞음). 나머지 4주제는 실제와 일치(love 33/41·work 31/41·wealth 38/43~45·relation 32/38) | **WARN**(1쪽 차) |
| 5 | CARDGEN_WARN(통과 경고) | 재물 4·5·6·7·9·10쪽 「한마디」 위·아래 9.7px(&lt;14px) · 연애 37쪽 해보기/피하기 4.0px, 37~38쪽 카드 10.0~10.1px · 아기 38~40쪽 9.0/10.7px(&lt;11px) | **WARN**(마감) |
| 6 | 990 화면 표지 그림 | 재물·인연 표지가 **390×693(1배)** ↔ 연애·일·아기 **780×1386(2배)** — 2배 화면에서 재물·인연 표지만 흐릴 수 있음 | **WARN** |
| 7 | index.html 변경 | 12:17 파비콘 배포로 `5dea52f4→37b1aaa1`. diff = favicon link 3줄 추가뿐 · `favicon.ico/png/apple-touch-icon.png` 200 | ℹ️ 참고 |

### 환불 문구 확인
- 라이브 HTML(`index.html`·`refund.html`·`terms.html`·`done.html`·`privacy.html`) 옛 문구(`7일 안에 전액 환불`·`열어 보기 전이면`·`열람·발송 전`·`단순 변심`·`24시간 안에 못 받아도`·`발송 지연`·`청약철회`·`제작 전 취소`) **0건** · 새 문구 확인(index 3 · refund 1 · done 1 · terms 별도 표현).
- 래피드 4상품 공개 페이지 200 · md5 `nmmWR 24ee0a3f` · `edFxr b6fcbb75` · `gm68X 103b4ce6` · `3yJN5 7728e086` (08:24 반영 후 그대로) · 가격 990/2,990/9,900/19,800 · 새 환불 문구 설명·동의 4/4 · 옛 문구 0 · `isBanned=false` · 구매설문 「풀이 번호 (방금 자동 복사됐어요! …)」 4/4.
- 링크: 라이브 index `prU=[nmmWR, gm68X, 3yJN5]`, 신년 `#nyBuy → edFxr`.

## 3. 재현 방법
- 서버 스크립트 `/tmp/preflight_1228/preflight_run.py`(작업 후 삭제 · 원본은 워크스페이스): `env` 파일을 읽되 `CHECKOUT_DATA_DIR=/tmp/preflight_1228/data`로 강제, `SMTP_HOST=''`·`OPERATOR_ALERT_WEBHOOK=''`, `from checkout import config, latpeed, pdfgen`만 사용(app/db 미호출) → `latpeed.parse_draft_input`·`_status_label_for`·`_questions_for`로 라이브와 동일한 order 구성 → `pdfgen.render_topic` / `pdfgen.build_screen_data`.
- 실패 시엔 PDF를 보내지 않는 가드(동적 쪽수·phone_check·최소쪽수)가 전부 통과.

## 4. 산출물
- 워크스페이스 `work/paljagyeol/preflight-6topics-2026-12-28/`
  - `final/pdfs/*.pdf`(10) · `final/screens/*.json` · `final/extracted/html/*.html` · `final/shots*` · `final/sheets/` · `final/results.json` · `final/pdf_analysis.json` · `final/phone_check.json` · `final/email_texts.json` · `final/reshot.json`
- qa 브랜치 `qa/preflight_6topics_2026-12-28/`: `REPORT.md` · `pdfs/` · `sheets/`(jpg) · `shots/`(jpg) · `json/`
