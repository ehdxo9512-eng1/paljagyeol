# 무료 11쪽 끝 「9,900원으로 이어서 보기」 버튼 클릭 추적 여부 (읽기 전용 확인, 2026-12-31 21:16 KST)

**결론: `/ev` 이벤트도 DB 기록도 없다. 누른 사람 수를 세는 자동 집계는 현재 0.**
클릭하면 화면 템플릿 JS가 `location.href = https://paljagyeol.com/?from990=<orderToken>` 로 이동만 하고,
홈페이지가 `GET /api/orders/<token>/continue` 를 한 번 부른다. 이 두 요청이 nginx/Flask 로그에 남을 뿐이다.

## 근거 (라이브 읽기 전용)

| 항목 | 값 |
|---|---|
| `topic_maker_v2.html` | md5 `effb11710f803cf7944b5942171749fa` · 9,131,125B (19:58:13) — 그대로 |
| `templates/screen.html` | md5 `a6ee8c9279978c9b18093eb7a90de0c0` (라이브, 수정 안 함) |
| `pdfgen.py` | md5 `63395fa7b10500fa957d061c5b9eaefd` |
| `app.py` | md5 `93d8b84f68d971b2f3e159dc08637a90` |

1. **11쪽 버튼은 `pdfgen.py` `_V18_ENDING_HTML`(`_v18_ending_html`, 1231행 부근)** 이 만든
   `<div class="t990cta" …>9,900원으로 이어서 보기<svg…></div>` — `onclick`/`href`/이벤트 없음.
   (실제 무료 주문 `topic_990` 최신 1건의 `screen_json`: pages **11쪽**, 마지막 쪽 `pg t990next` 「이어지는 이야기」, `t990cta` 존재 · onclick/href 없음)
2. **클릭 핸들러는 `templates/screen.html` 308~318행에만 있다**:
   `el.addEventListener('click', go)` · `var go=function(){ location.href='https://paljagyeol.com/?from990='+encodeURIComponent(<token>); };`
   → **`/ev` 호출 없음** (`fetch`/`sendBeacon`/`XMLHttpRequest` 없음 — screen.html 전체 grep 0건; `/ev`는 100·101행의 CSS 클래스 `.gtrack` 뿐).
3. **홈페이지(`index.html` a694d8e2)의 `?from990=` 처리 블록**: `fetch('https://api.paljagyeol.com/api/orders/<token>/continue')` → 결과 화면을 연다.
   이 블록에 `ev(...)` 호출 없음 → 도착 이벤트(`upsell_9900` 같은 것)도 안 남는다.
4. **서버 `/api/orders/<token>/continue`(`app.py` 1609~1660행)**: 사주·주제 JSON만 돌려주고 `db.add_event` 등 기록 없음.
5. **실제 로그(오늘)**:
   - nginx `access.log`: `GET /ev?` **1,087건** (퍼널 집계는 이 접근 로그에서 뽑는다) ↔ `from990` **0건** · `/continue` **0건**
   - `journalctl -u paljagyeol-checkout`: 오늘 `/continue` **0건** (전 기간 **25건** — 12/27·12/29 등 예전 기록, 오늘 0)
   - DB `events` 테이블 type 목록: `email_sent 14 · content_first_opened 14 · screen_started 13 · screen_ready 13 · latpeed_webhook_received 10 · latpeed_order_created 10 · free_trial_created 4 · refund_failed 2 · pdf_downloaded 2 · pdf_started 1 · pdf_ready 1 · latpeed_webhook_duplicate 1` — 클릭/continue 계열 **없음**

## 클로드 질문에 대한 1줄 답

> **지금 11쪽 9,900원 버튼은 `/ev`도 DB에도 안 세고 있어요.** 누르면 `/?from990=<token>` → `GET /api/orders/<token>/continue` 요청만 남아서 **nginx·서버 로그에서 수동으로만** 셀 수 있고(오늘 0건), `upsell_9900`처럼 자동으로 세려면 screen.html `go()`에 `sendBeacon('https://paljagyeol.com/ev?s=…')` 한 줄을 붙이는 별도 배포가 필요해요. (지금은 안 건드렸어요 — 라이브 무변경)
