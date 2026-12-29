# 후기 즉시 게시 + `?` 운영정책 모달 — v2 (2026-12-29 22:31 클로드·뮤즈 검수 5+1건 반영)

- 라이브 무수정 · 지출 0원. `qa` 브랜치 검수용 사본입니다.
- 기준 라이브 파일(md5): `reviews_api.py` `ba3203e1…` · `reviews_section.js` `52f72ff0…` · `reviews_section.css` `efe569c0…` · `index.html` `a7f8b231…`(ev7)
- 패치본 md5: `reviews_api.py` `ce7b6b7e…`(28,962B) · `reviews_section.js` `bf859577…`(18,299B) · `reviews_section.css` `9c31d694…`(17,387B) · `index.html` `fc28edf0…`(1,129,264B)
- diff 적용 확인: 라이브 원본에 `git apply -p1 instant_publish.diff` / `review_policy_modal.diff` → 결과 md5가 패치본과 4/4 일치.

## 5+1건 반영 위치

| 검수 항목 | 반영 |
|---|---|
| ① 나쁜 후기도 그대로 게시 | 「별로예요」「돈 아까워요」「안 맞아요」「사기 같아요」「환불하고 싶어요」가 `safety_hold_reason()`에서 `""`로 통과 → `is_visible=1` 즉시 게시(201 `published`). `사기꾼`/`먹튀`만 `profanity` 보류 유지. 단위 시험 `test_complaint_phrases_pass` · `test_complaint_phrases_publish_immediately`(6문장 API) 추가 |
| ② 보류 안내 문구 분리 | `is_visible=0` 응답은 `HOLD_MESSAGE` = 「후기를 잘 받았어요. 연락처나 주소(링크)처럼 확인이 필요한 말이 있어 살펴본 뒤 올려 드릴게요.」. 「게시됐어요」는 `published`일 때만. JS도 서버 `message` 그대로 + `status==='pending'` 폴백(`MSG_HOLD`). `test_hold_message_split_from_published` |
| ③ 위기·폭력 문구 분리 | `crisis` → `HELP_MESSAGE`(자살예방 상담전화 109), `violence` → `HARM_MESSAGE`(112·1366·117·1350). `wq_stop_extra_v2.py` `REPLY["help"/"harm"]`에서 **주문 취소 문장(「주문은 원하시는 대로 할게요. 취소하시면 전액 돌려드려요.」) 제외**. `HELP2`/`HARM2` 패턴에 더해 사이트 `WQ.read` help/harm 대표 표현(「죽고 싶어요」「때렸어요」 등) 보강. `test_crisis_message_help_phone_without_cancel` · `test_violence_message_harm_phone_without_cancel` |
| ④ 보류 후기 확인 담당·주기 | 운영정책 모달 항목 추가: 「검토 보류된 후기는 매일 10시·14시·18시·22시 크몽·포스타입 주문 확인 때 함께 살펴보고, 24시간(1일) 이내에 공개 여부를 정해요.」 |
| ⑤ 평점 평균 기준 일치 | `GET /api/reviews` 평균은 이미 `is_visible=1 AND deleted_at IS NULL`(보이는 후기만) — 주석 명시 + 시험 `test_average_uses_visible_reviews_only`(공개 5점·4점 + 비공개 1점 → 평균 4.5). 운영정책 문구를 「평점은 공개된 후기의 고객 별점을 기준으로 산정돼요.」로 수정 |
| + 별점 낮은 불만도 숨기지 않음 | 운영정책 문구 「별점이 낮거나 불만을 적은 후기도 숨기지 않고 그대로 게시돼요.」 추가 |

## 파일

- `reviews_api.py` — 백엔드 패치본(전체). `PUBLISHED_MESSAGE`/`HOLD_MESSAGE`/`HELP_MESSAGE`/`HARM_MESSAGE`, `hold_message(reason)`, 필터 보강, 응답 문구 분기, 평균 주석.
- `reviews_section.js` — 프론트 패치본(전체). 완료 문구 폴백(`MSG_HOLD`).
- `reviews_section.css` — 프론트 패치본(전체, v1과 동일).
- `instant_publish.diff` — 라이브 `reviews_api.py` → 패치본 (1파일 · 10 hunk · +130/-17).
- `review_policy_modal.diff` — 라이브 `index.html`·`reviews_section.css`·`reviews_section.js` → 패치본 (3파일 · 14 hunk · +120/-9).
- `title_390.png` — 제목 `후기` 옆 `?`(18px 원, 44px 터치, 간격 7px).
- `modal_390.png` — 운영정책 모달(항목 10개, 390×844에서 잘림·스크롤 없음).
- `hold_390.png` — 보류(pending) 완료 시트 문구 캡처.
- `tests/` — `test_reviews_instant.py`(20/20 PASS) · `test_reviews_legacy_compat.py`(32/32 PASS) · `reviews_schema.sql`(루트에도 있음 — `reviews_api.SCHEMA_PATH`가 같은 폴더에서 읽음).
  - 이 폴더에서 돌리는 법: `python3 -m unittest discover -s tests -p "test_reviews_instant.py"` · `python3 -m unittest discover -s tests -p "test_reviews_legacy_compat.py"`(임시 SQLite만 사용, 라이브 무접촉)
- `logs/` — 단위 시험·Playwright 결과 JSON/로그.
- `scripts/test_modal_390.py` — 390px Playwright 시험 스크립트(로컬 HTTP 서버, 라이브 무접촉).

## 시험 결과 (라이브 무접촉)

- Python 단위·API: 신규 `test_reviews_instant.py` **20/20 PASS**, 기존 호환 `test_reviews_legacy_compat.py` **32/32 PASS** → 합 52/52.
- Playwright 390×844: **55/55 PASS** (`logs/test_modal_390.json`, `ok: true`). 모달 항목 10/10, 잘림 0, `scrollH == clientH`(647), 가로 넘침 0, 뷰포트 안(196~844px). 완료 문구 4종(published/pending/crisis/violence) + pending message 누락 폴백까지 확인. pageerror 0.

## 적용 순서(검수 통과 뒤에만 — 아직 라이브 미적용)

1. 백업 → `/opt/paljagyeol/checkout-server/checkout/`에 `git apply -p1 instant_publish.diff` → `systemctl restart paljagyeol-checkout` → `/healthz`·`/api/reviews` 확인.
2. `/var/www/paljagyeol/`에 `git apply -p1 review_policy_modal.diff` → `index.html`은 `/opt/paljagyeol/pages-repo/index.html`·GitHub main과 동기화(2경로 md5 일치).
