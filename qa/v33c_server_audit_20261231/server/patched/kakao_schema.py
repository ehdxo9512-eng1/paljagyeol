# -*- coding: utf-8 -*-
"""카카오 로그인·내 풀이 보관함 스키마 (2026-12-26 사본).

새 테이블 3개만 만든다 — **기존 orders / draft_codes / events 테이블은 건드리지 않는다**
(ALTER TABLE 없음 · DROP 없음 · 데이터 변경 없음).

    users          카카오 회원번호(숫자)·닉네임·프로필 사진(선택)
    sessions       로그인 세션. 세션 토큰 원문은 저장하지 않고 SHA-256 해시만 둔다
    order_owners   보관함 항목 = (user_id → 주문/무료 풀이) 귀속 기록
                   · 유료·화면 주문: orders.order_token 참조
                   · 무료 풀이 스냅샷: order_token NULL + saved_key

별도 마이그레이션 스크립트는 `migrate_kakao_schema.py` (같은 폴더의 상위).
라이브 배포 때만 실행한다:  python3 migrate_kakao_schema.py --db /opt/paljagyeol/checkout-server/data/checkout.db
"""
import pathlib
import sqlite3

#: 새로 만드는 테이블 이름(기존 테이블 아님을 확인용)
NEW_TABLES = ("users", "sessions", "order_owners", "user_birth_profiles", "draft_owners", "free_trials",
              "free_trial_hashes", "coupon_uses")

SCHEMA_SQL = """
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

-- 2026-12-26 보관함 자동 저장: 로그인 상태에서 발급한 풀이 번호(draft_codes.code)의 주인.
--   POST /api/drafts 가 세션 쿠키(user_id)를 확인해 기록하고, 래피드 웹훅(paid)이
--   order_owners 에 자동으로 담을 때(claim_method='auto_paid') 이 표만 읽는다.
--   ※ 기존 draft_codes · orders · order_owners 는 그대로 둔다(ALTER 없음).
CREATE TABLE IF NOT EXISTS draft_owners (
    draft_code TEXT PRIMARY KEY,              -- draft_codes.code (8자리 풀이 번호)
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_draft_owners_user ON draft_owners(user_id);

-- 2026-12-31 카카오 990원 무료 맛보기 1회 기록 (1인 1회 · 카카오 회원번호 UNIQUE 원자적 잠금).
--   · user_id PRIMARY KEY = 한 계정당 1행 (동시 요청 2건이어도 INSERT는 1건만 성공)
--   · kakao_id UNIQUE = 같은 카카오 회원번호로 동시에 두 번 INSERT 되지 않게 하는 원자적 잠금
--     (연결 끊기(unlink) 시 auth_unlink 가 이 표의 행도 함께 지운다 — 2026-12-31 · 안내문 약속. 재가입 시 새로 1회 가능)
--   · order_token UNIQUE = 무료 주문(orders.order_token, amount=0) 하나에만 묶인다
--   · 생성 실패(screen_status='failed') 시 행을 지워 다시 시도할 수 있게 한다(1회 미차감)
CREATE TABLE IF NOT EXISTS free_trials (
    user_id INTEGER PRIMARY KEY,
    kakao_id TEXT NOT NULL UNIQUE,
    order_token TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_free_trials_order ON free_trials(order_token);
CREATE INDEX IF NOT EXISTS idx_free_trials_kakao ON free_trials(kakao_id);

-- 2026-12-31 P0 (형준님 지시): 카카오 연결 끊기(unlink) 후 같은 카카오 계정이 무료 맛보기를
--   다시 받는 악용을 막는다. 개인정보(users·free_trials·order_owners 등)는 기존대로 전부 삭제하고,
--   이 표에는 복원 불가 HMAC-SHA256 해시만 남긴다(카카오 회원번호 원문 없음 · 탈퇴 시에도 지우지 않음).
--   · get/post /api/kakao/free-trial 은 free_trials 또는 이 해시 둘 다 확인한다.
--   · 생성 실패(screen_status='failed')로 1회를 돌려줄 때는 이 해시도 함께 지운다(1회 미차감 유지).
--   · 2026-12-31 보완: 무료를 실제로 받은 분만 남긴다(생성 실패 후 해제한 분은 남기지 않음).
--   · 2026-12-31 보완: 보관 기간 365일(1년) — 해제한 날(used_at)부터 1년, 조회 시·정리 루틴에서 자동 삭제(privacy_1231b 안내문 일치).
CREATE TABLE IF NOT EXISTS free_trial_hashes (
    kakao_hash TEXT PRIMARY KEY,              -- HMAC-SHA256(SERVER_PEPPER, kakao_id) 64 hex
    used_at    TEXT NOT NULL                  -- 무료를 받은 시각 · 탈퇴 시에는 해제한 날로 갱신(UTC ISO8601 · 1년 뒤 만료)
);

-- 2026-12-31 v33 카카오 로그인 20% 할인 쿠폰(KAKAO20) 사용 기록 — 한 사람에 한 번.
--   · user_id PRIMARY KEY = 한 계정당 1행(동시 결제 2건이어도 INSERT OR IGNORE 로 1건만 남는다)
--   · 할인가(792/2392/7920/15840) 결제 웹훅이 들어오면 coupon_api.record_coupon_use 가 기록한다
--   · 응답에는 쓰지 않는다(used 판정 전용) · 카카오 연동 해제(users 삭제) 시 CASCADE 로 함께 지워진다
CREATE TABLE IF NOT EXISTS coupon_uses (
    user_id    INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    kakao_id   TEXT,
    order_token TEXT,
    product_id TEXT,
    amount     INTEGER,
    coupon_code TEXT NOT NULL DEFAULT 'KAKAO20',
    used_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_coupon_uses_order ON coupon_uses(order_token);
"""


def existing_tables(conn):
    return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}


def ensure_kakao_schema(conn: sqlite3.Connection) -> dict:
    """새 테이블 3개를 IF NOT EXISTS로 만든다(멱등). 반환: {created:[...], existed:[...]}."""
    before = existing_tables(conn)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    after = existing_tables(conn)
    created = [t for t in NEW_TABLES if t in after and t not in before]
    existed = [t for t in NEW_TABLES if t in before]
    return {"created": created, "existed": existed}


def ensure_kakao_schema_at(db_path) -> dict:
    """파일 경로로 직접 스키마를 확인·생성한다(별도 마이그레이션 스크립트와 같은 함수)."""
    p = str(db_path)
    pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(p, timeout=30)
    try:
        return ensure_kakao_schema(conn)
    finally:
        conn.close()
