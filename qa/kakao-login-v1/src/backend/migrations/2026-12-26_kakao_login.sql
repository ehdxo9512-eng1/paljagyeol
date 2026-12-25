-- 팔자겔 카카오 로그인·보관함·출생정보 스키마 (2026-12-26 사본)
-- 적용: python3 migrate_kakao_schema.py --db <checkout.db>
-- 기존 orders / draft_codes / events 테이블 무변경 (CREATE TABLE IF NOT EXISTS 만)
-- 2026-12-26 카카오 로그인 (사본) — users / sessions / order_owners
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kakao_id TEXT NOT NULL UNIQUE,            -- 카카오 회원번호(id) 숫자 문자열
    nickname TEXT,                            -- 필수 동의(profile_nickname)
    profile_image_url TEXT,                   -- 선택 동의(profile_image) — 동의 안 하면 NULL
    email TEXT,                               -- 비즈앱 전이면 NULL (컬럼만 준비)
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    withdrawn_at TEXT                         -- 연결 끊기(unlink) 시각 — 이 행은 즉시 삭제한다
);
CREATE INDEX IF NOT EXISTS idx_users_kakao ON users(kakao_id);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,              -- SHA-256(쿠키 원문) — 원문 저장 금지
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,                 -- created_at + SESSION_TTL_DAYS(기본 30일)
    last_seen_at TEXT,
    ua_hash TEXT                              -- User-Agent의 SHA-256 앞 16자(원문 UA 없음)
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_exp  ON sessions(expires_at);

CREATE TABLE IF NOT EXISTS order_owners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    order_token TEXT,                         -- orders.order_token (유료·화면 주문) — 무료면 NULL
    draft_code TEXT,                          -- 비회원 풀이 번호(8자리) — claim 경로 기록
    claim_method TEXT NOT NULL DEFAULT 'code',  -- code | order_no | email | free
    kind TEXT NOT NULL DEFAULT 'order',       -- order | free
    saved_key TEXT,                           -- 무료 풀이 스냅샷 중복 방지 키(클라이언트 uuid)
    title TEXT NOT NULL,                      -- 예: "재물·돈길, 깊이 보기"
    topic TEXT,                               -- love|work|baby|wealth|relation|newyear|free
    product_id TEXT,                          -- newyear_990|topic_990|topic_9900|topic_19800|NULL
    amount INTEGER,                           -- 0(무료)|990|2990|9900|19800
    deliverable_type TEXT,                    -- screen|pdf|free
    reading_json TEXT,                        -- 무료 풀이 요약(최소) — 민감정보 금지
    saved_at TEXT NOT NULL,
    last_opened_at TEXT,
    hidden_at TEXT,                           -- 사용자가 보관함에서 지운 시각
    UNIQUE(user_id, order_token)
);
CREATE INDEX IF NOT EXISTS idx_order_owners_user  ON order_owners(user_id, saved_at DESC);
CREATE INDEX IF NOT EXISTS idx_order_owners_order ON order_owners(order_token);
CREATE INDEX IF NOT EXISTS idx_order_owners_draft ON order_owners(draft_code);
CREATE UNIQUE INDEX IF NOT EXISTS uq_order_owners_free
    ON order_owners(user_id, saved_key) WHERE saved_key IS NOT NULL;

-- 2026-12-26 (형준님 추가 요청): 출생 정보 계정 저장 + 자동 입력(Auto-Prefill).
-- 로그인한 본인만 저장·조회·수정·삭제할 수 있고, 연결 끊기(unlink) 시 함께 파기한다.
-- ※ 기존 users 테이블은 그대로 둔다(ALTER 없음) — 별도 테이블로 둔다.
CREATE TABLE IF NOT EXISTS user_birth_profiles (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    birth_name TEXT,                          -- 풀이에서 부를 호칭 (선택)
    birth_date TEXT NOT NULL,                 -- YYYY-MM-DD (입력한 달력 기준 날짜 · is_lunar 로 양/음력 구분)
    is_lunar INTEGER NOT NULL DEFAULT 0,      -- 1 = 음력
    is_leap INTEGER NOT NULL DEFAULT 0,       -- 1 = 음력 윤달 (is_lunar=1 일 때만)
    birth_time TEXT,                          -- 'HH:MM' 24시간 | NULL(시각 모름)
    time_unknown INTEGER NOT NULL DEFAULT 0,  -- 1 = 태어난 시각을 몰라요
    gender TEXT,                              -- male | female
    birth_city TEXT,                          -- 태어난 도시 이름 (예: 서울)
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
