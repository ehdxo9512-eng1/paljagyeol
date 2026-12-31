# v33c — 결제 서버 패치 diff · privacy v33b · metrics_lib diff · 배포/롤백 스크립트 (검수용 사본)

2026-12-31 23:3x KST · 피클 🍌 · GitHub `qa` 브랜치 `qa/v33c_server_audit_20261231/`

- 대상: 라이브 배포된 **v33c KAKAO20** (2026-12-31 23:25:54 KST 서버 → 23:26:27 KST 화면)
- 라이브 배포 해시(7/7 일치): `index.html 1000ce64…` (1,198,702B) · `privacy.html 16eeab0a…` (12,512B) ·
  `coupon_api.py 057dbffa…` · `latpeed.py 594ba600…` · `app.py c61c4b25…` · `config.py 1682f9a5…` · `kakao_schema.py 52297349…`
- **비밀값·주문 정보·손님 정보는 뺐습니다.** 아래 "마스킹" 참고.
- `main` 브랜치는 건드리지 않았습니다(이 커밋은 `qa` 브랜치에만).

## 파일

| 경로 | md5 | 크기 | 비고 |
|---|---|---|---|
| `server/diff/server_v33.diff` | `a6a6c3fad43e` | 11,778 | app·config·kakao_schema·latpeed 변경 hunks (+ "Only in … coupon_api.py"). 원문 그대로 |
| `server/patched/coupon_api.py` | `057dbffa39b9` | 9,746 | **신규 파일** 전체 · 라이브와 md5 동일 |
| `server/patched/app.py` | `4b325ec1d4e4` | 94,647 | 전체 · 공개 문의 메일 1곳 마스킹(원본 `c61c4b25…` 94,644B) |
| `server/patched/config.py` | `8a72f82c126f` | 17,093 | 전체 · 공개 문의 메일 1곳 + 루프백 기본값 1곳 마스킹(원본 `1682f9a5…` 17,089B) |
| `server/patched/kakao_schema.py` | `52297349f5c0` | 10,242 | 전체 · 라이브와 md5 동일 |
| `server/patched/latpeed.py` | `594ba600246b` | 114,538 | 전체 · 라이브와 md5 동일 |
| `privacy/privacy.patched_v33b.html` | `16eeab0a393f` | 12,512 | 라이브 `privacy.html`과 md5 동일 · 원문 그대로(공개 문의처는 main `index.html`·`privacy.html`에 이미 게시된 사업자 연락처) |
| `privacy/diff/privacy_v33b.diff` | `69bbc255520d` | 11,515 | 직전 라이브 `privacy.html`(`2b52a166…`) → v33b |
| `metrics/metrics_lib_v33.diff` | `f229c19e109e` | 1,004 | STEPS 1줄에 `f_more, cp_see, cp_tap, cp_ready, cp_x, ch_add` 추가 (205행) · 원본 파일에는 방문자 IP 목록이 있어 diff만 올림 (`a969dd9c…`→`61930fb5…`, 236줄) |
| `scripts/deploy_v33.sh` | `404edf0e1068` | 2,124 | v33 게이트 때 만든 배포 스크립트(서버 먼저 → 화면) |
| `scripts/rollback_v33.sh` | `d6c9435a3b98` | 850 | 위 스크립트의 되돌리기 |
| `scripts/deploy_v33c_stage1.py` | `2eb121e7dda1` | 16,103 | 실제 1단계 배포(해시 대조→백업→서버 5파일 교체·env→restart→API 검증). 호스트 IP·무료 주문 토큰 마스킹 |
| `scripts/deploy_v33c_stage2.py` | `f967cffadda5` | 7,350 | 실제 2단계(프런트 index·privacy 교체). 호스트 IP 마스킹 |
| `scripts/remote/apply_stage1.sh` | `3c281abf70e4` | 2,451 | 서버에서 실행한 교체·env(`COUPON_20_ENABLED=1`·`FREE_TRIAL_ENABLED=0`)·restart. 루프백 헬스체크 주소 2곳 마스킹 |
| `scripts/remote/backup_v33c.sh` | `df999546e50d` | 867 | 배포 전 백업 · 원문 그대로 |
| `scripts/remote/rollback_v33c.sh` | `9bdf7cae101f` | 1,660 | 되돌리기(서버 4파일 + coupon_api.py 삭제 + env + 프런트). **DB는 건드리지 않음** · 원문 그대로 |
| `scripts/smoke_v33c_live.py` | `fa5910b8b70d` | 11,877 | 실라이브 스모크(GET만) · UA 버전 문자열 표기만 `x`로 |
| `scripts/sync_github_v33c.py` | `4ea1a3da3633` | 6,213 | main 미러(완료 커밋 `c0afc076…`) · 원문 그대로 |
| `scripts/post_discord_v33c.py` | `e575d04ff985` | 6,972 | 디코 보고 스크립트 · assert 목록의 핸들 표기 1곳 마스킹 |
| `scan/secret_scan_result.json` | — | — | 업로드 전 파일 전체 정규식 스캔 결과 |

## 마스킹 (업로드본에서만 바꾼 곳 · 그 외 바이트 동일)

1. `server/patched/app.py` — 오류 안내 문구의 공개 문의 메일 → `<PUBLIC_CONTACT_EMAIL>`
2. `server/patched/config.py` — `CONTACT_EMAIL` 값 → `<PUBLIC_CONTACT_EMAIL>`, `PUBLIC_BASE_URL` 기본값 `http://<LOOPBACK>:8787`
3. `scripts/deploy_v33c_stage1.py` — `HOST` → `<SERVER_HOST_REDACTED>`, `FREE_TOKEN`(무료 주문 토큰) → `<ORDER_TOKEN_REDACTED>`
4. `scripts/deploy_v33c_stage2.py` — `HOST` → `<SERVER_HOST_REDACTED>`
5. `scripts/remote/apply_stage1.sh` — 헬스체크 `http://<LOOPBACK>:8787/healthz` (2곳)
6. `scripts/post_discord_v33c.py` — assert 금지어 목록의 핸들 문자열 1곳
7. `scripts/smoke_v33c_live.py` — UA 문자열 `Chrome/131.0.0.x` (IP 아님)

`privacy/privacy.patched_v33b.html`은 라이브 파일과 md5가 같아야 해서 원문 그대로 올렸습니다. 들어 있는 연락처(문의 메일·대표 전화)는 `main`의 `index.html`·`privacy.html`에 이미 공개된 사업자 연락처입니다.

## 스캔 결과 (`scan/secret_scan_result.json`)

- API 키·비밀번호·토큰·프라이빗 키·`ghp_`·`xox*`·`sk-`·`AKIA` 패턴: **0건**
- 서버 IP·외부 IPv4: **0건** (루프백·UA 문자열은 마스킹)
- 주문 토큰(`K_…`): **0건**
- 새 이메일: **0건** (`privacy.patched_v33b.html`의 공개 문의 메일 1곳만 — main 게시분)

## 코드 읽을 때 참고 — 클로드 검수 포인트 5개 (실제 코드 확인)

1. **`used` 판정 메일 일치** — `coupon_api.py:107` `_coupon_used`: ① `coupon_uses(user_id)` ②-a `order_owners`(내 계정 보관함) ②-b `draft_owners`(내 풀이번호) ③ `coupon_api.py:147` `orders`에서 `lower(email_to)=회원 카카오 메일 AND amount IN (792,2392,7920,15840) AND status IN ('paid','refunded')`. ①②는 회원 id로 묶여 섞일 수 없음. ③은 결제칸에 적힌 메일(`payment.email`) 기준이라, 남이 그 회원의 카카오 메일을 직접 적어 할인 결제하면 그 회원이 `used`가 됨(과차단 방향 · 남에게 쿠폰이 생기지 않음). 거꾸로 회원이 다른 메일을 적으면 ③에 안 걸림(래피드 1인 1회로만 막힘).
2. **환불 시 쿠폰 부활?** — `_coupon_used`의 주문 조회가 `status IN ('paid','refunded')`이고, `coupon_uses` 행을 지우는 코드는 서버 전체에 없음(`INSERT OR IGNORE`만 · `coupon_api.py:216`). 환불 경로(`app.py:1452`)는 `orders.status='refunded'`·`refunded_at`만 갱신 → 환불해도 화면은 계속 `used`.
3. **비로그인 풀이번호 + 할인 결제** — `latpeed.py:1631` `_order_from_draft`가 `draft_price_matches`(정가 또는 할인가)만 확인하고 소유자·로그인은 요구하지 않음. 웹훅 `create_order_from_payload` → `_record_coupon_use`(`latpeed.py:2184`) → `record_coupon_use`는 회원을 못 찾으면 `{"status":"no_user"}`(`coupon_api.py:212`) 로그만 남기고, 예외도 `_record_coupon_use`의 try/except가 삼킴 → 이어서 `_enqueue_if_needed`로 주문 생성·워커 큐 등록이 그대로 진행.
4. **재시작 중 생성** — `worker.py:44` `_recover()`가 시작 시 `queued`/`processing`(pdf·screen·email sending)을 다시 큐에 넣음. 실제 재시작(23:25:54 KST) 직전 DB 스냅샷: orders 14 · 최종 갱신 18:40:32 KST(진행 중 주문 0) · 재시작 후 DB 전 테이블 diff `{}`.
5. **새 표 2회 실행·되돌리기** — `kakao_schema.py:149` `ensure_kakao_schema()`는 `CREATE TABLE IF NOT EXISTS`·`CREATE INDEX IF NOT EXISTS`만 실행(멱등), `coupon_api._ensure_schema`도 같은 함수. `rollback_v33c.sh`는 서버 4파일 복원 + `coupon_api.py` 삭제 + env + 프런트 복원만 하고 DB 파일은 건드리지 않음 → 주문 14건 유지.
