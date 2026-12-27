# -*- coding: utf-8 -*-
"""SQLite 저장소. 외부 DB 없이 파일 하나로 주문·결제·웹훅·이벤트를 보관한다."""
import hashlib
import json
import pathlib
import re
import secrets
import sqlite3
import threading
from datetime import datetime, timedelta, timezone

from . import config

_LOCK = threading.RLock()
_DB_PATH = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_token TEXT NOT NULL UNIQUE,
    payment_id TEXT NOT NULL UNIQUE,
    idempotency_key TEXT NOT NULL UNIQUE,
    payload_hash TEXT NOT NULL,
    product_id TEXT NOT NULL,
    product_name TEXT NOT NULL,
    amount INTEGER NOT NULL,
    currency TEXT NOT NULL DEFAULT 'KRW',
    status TEXT NOT NULL DEFAULT 'pending',        -- pending|paid|failed|cancelled|refunded
    fail_code TEXT,
    fail_reason TEXT,
    requested_pay_method TEXT NOT NULL,            -- card|kakaopay|tosspay
    paid_method TEXT,
    topic TEXT,
    lang TEXT NOT NULL DEFAULT 'ko',                -- 주문 언어 ko|ja|en (2026-12-27 overseas_server_v1)
    hold_reason TEXT,                               -- 자동 생성 보류 사유(예: CITY_UNRECOGNIZED) — 수동 확인
    entry_channel TEXT NOT NULL DEFAULT 'unknown',  -- ad|search|direct|unknown (2026-12-22 통계)
    utm_source TEXT,
    utm_campaign TEXT,
    referrer_host TEXT,
    customer_name TEXT,
    birth_json TEXT NOT NULL,
    status_label TEXT,
    sensitive_consent_at TEXT,                      -- 임신·아기 민감정보 동의 창 통과 시각(2026-12-23 fix90)
    draft_code TEXT,                                -- 풀이 번호로 만든 주문의 8자리 번호(2026-12-23 fix92 — 결과 바로 보기 조회)
    first_opened_at TEXT,                           -- 고객이 결과물(화면·PDF)을 처음 연 시각(2026-12-23 fix92 — 열람 로그·환불 분쟁 증거)
    questions_json TEXT NOT NULL DEFAULT '[]',
    answers_json TEXT,
    dream_json TEXT,
    deliverable_type TEXT NOT NULL DEFAULT 'pdf',  -- pdf | screen
    regen_count INTEGER NOT NULL DEFAULT 0,
    pdf_status TEXT NOT NULL DEFAULT 'none',       -- none|queued|processing|ready|failed|purged
    pdf_path TEXT,
    pdf_bytes INTEGER,
    pdf_pages INTEGER,
    pdf_gen_ms INTEGER,
    pdf_attempts INTEGER NOT NULL DEFAULT 0,
    pdf_error TEXT,
    pdf_rendered_at TEXT,
    screen_status TEXT NOT NULL DEFAULT 'none',    -- none|queued|processing|ready|failed|purged
    screen_json TEXT,
    screen_attempts INTEGER NOT NULL DEFAULT 0,
    screen_error TEXT,
    screen_rendered_at TEXT,
    download_count INTEGER NOT NULL DEFAULT 0,
    purged_at TEXT,
    purge_reason TEXT,
    sla_alerted_at TEXT,
    delay_alerted_at TEXT,                          -- 1시간 초과 지연·미발송 운영자 알림 1회 기록(2026-12-23)
    auto_refunded_at TEXT,
    refund_reason TEXT,
    cancellation_id TEXT,
    email_to TEXT,                                  -- 래피드 웹훅 주문의 결과 받을 이메일(30일 파기 대상)
    email_status TEXT NOT NULL DEFAULT 'none',      -- none|queued|sending|sent|failed|not_configured
    email_attempts INTEGER NOT NULL DEFAULT 0,
    email_error TEXT,
    email_sent_at TEXT,
    first_delivered_at TEXT,                        -- 풀이가 준비되어 메일이 처음 나간 시각 = 30일 보관 기준(2026-12-27 overseas_server_v6 · 재발송·재열람 시 갱신 금지)
    email_provider_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    paid_at TEXT,
    cancelled_at TEXT,
    refunded_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_pdf ON orders(pdf_status);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_token TEXT NOT NULL,
    at TEXT NOT NULL,
    type TEXT NOT NULL,
    detail_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_events_token ON events(order_token);

CREATE TABLE IF NOT EXISTS webhook_events (
    webhook_id TEXT PRIMARY KEY,
    at TEXT NOT NULL,
    type TEXT,
    payment_id TEXT,
    result TEXT
);

CREATE TABLE IF NOT EXISTS mock_payments (
    payment_id TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT
);

-- 개인정보 원문 없는 결제 통계 로그 (2026-12-22).
-- 이름·생년월일·질문·답변·IP·이메일·전화번호 등은 어떤 컬럼에도 저장하지 않는다.
-- 30일 개인정보 파기(orders purge)와 무관하게 보존한다.
CREATE TABLE IF NOT EXISTS payment_stats_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_token_hash TEXT NOT NULL,                -- SHA-256(order_token) 앞 16자 (비가역)
    event_date TEXT NOT NULL,                      -- YYYY-MM-DD (KST)
    at TEXT NOT NULL,                              -- UTC ISO 시각
    topic TEXT,                                    -- love|work|baby|wealth|relation|newyear|other
    product_id TEXT,
    amount INTEGER,
    pay_method TEXT,                               -- card|kakaopay|tosspay
    outcome TEXT NOT NULL,                         -- paid|failed|cancelled|refunded
    fail_code TEXT,                                -- 실패 시 코드만(개인정보 없음)
    entry_channel TEXT NOT NULL DEFAULT 'unknown', -- ad|search|direct|unknown
    utm_source TEXT,
    utm_campaign TEXT,
    referrer_host TEXT,                            -- 호스트만(경로·쿼리 없음)
    UNIQUE(order_token_hash, outcome)
);
CREATE INDEX IF NOT EXISTS idx_payment_stats_date ON payment_stats_log(event_date);
CREATE INDEX IF NOT EXISTS idx_payment_stats_outcome ON payment_stats_log(outcome);

-- 풀이 번호(draft code) — 2026-12-23 fix84.
-- 손님이 웹(paljagyeol.com)에서 이미 입력·검증한 값을 래피드 결제 전까지 24시간만 임시 보관한다.
-- code: 8자리 추측 불가 무작위(0·O·1·I 제외) · used_at NULL=미사용 · 사용 즉시 1회용 소비.
-- 개인정보(이름·생년월일·시각·도시·성별·고민)는 payload_json 에만 두고, 사용되면 즉시 '{}' 로 비운다.
CREATE TABLE IF NOT EXISTS draft_codes (
    code TEXT PRIMARY KEY,
    payload_json TEXT NOT NULL,
    product_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used_at TEXT,
    order_token TEXT,
    lang TEXT NOT NULL DEFAULT 'ko',                -- 풀이 번호 언어 ko|ja|en (2026-12-27 overseas_server_v1)
    sensitive_consent_at TEXT                       -- 임신·아기 민감정보 동의 창 통과 시각(2026-12-23 fix90)
);
CREATE INDEX IF NOT EXISTS idx_draft_codes_expires ON draft_codes(expires_at);
"""


KST = timezone(timedelta(hours=9))
STATS_OUTCOMES = ("paid", "failed", "cancelled", "refunded")
STATS_TOPICS = ("love", "work", "baby", "wealth", "relation", "newyear")

# 풀이 번호에 쓰는 문자 — 0/O·1/I 처럼 눈으로 헷갈리는 글자는 뺀 32자(대문자+숫자)
DRAFT_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
DRAFT_CODE_LENGTH = 8


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# 기존 DB 파일에도 새 컬럼을 자동으로 붙인다(로컬 데이터 보존).
_MIGRATE_COLUMNS = {
    "draft_codes": {
        "sensitive_consent_at": "TEXT",
        "lang": "TEXT NOT NULL DEFAULT 'ko'",
    },
    "orders": {
        "sensitive_consent_at": "TEXT",
        "draft_code": "TEXT",
        "first_opened_at": "TEXT",
        "lang": "TEXT NOT NULL DEFAULT 'ko'",
        "hold_reason": "TEXT",
        "status_note": "TEXT",           # 2026-12-26: 사이트 '기타(직접 적기)' 상황 문장 보존
        "dream_json": "TEXT",
        "deliverable_type": "TEXT NOT NULL DEFAULT 'pdf'",
        "screen_status": "TEXT NOT NULL DEFAULT 'none'",
        "screen_json": "TEXT",
        "screen_attempts": "INTEGER NOT NULL DEFAULT 0",
        "screen_error": "TEXT",
        "screen_rendered_at": "TEXT",
        "download_count": "INTEGER NOT NULL DEFAULT 0",
        "purged_at": "TEXT",
        "purge_reason": "TEXT",
        "sla_alerted_at": "TEXT",
        "delay_alerted_at": "TEXT",
        "auto_refunded_at": "TEXT",
        "entry_channel": "TEXT NOT NULL DEFAULT 'unknown'",
        "utm_source": "TEXT",
        "utm_campaign": "TEXT",
        "referrer_host": "TEXT",
        "email_to": "TEXT",
        "email_status": "TEXT NOT NULL DEFAULT 'none'",
        "email_attempts": "INTEGER NOT NULL DEFAULT 0",
        "email_error": "TEXT",
        "email_sent_at": "TEXT",
        "first_delivered_at": "TEXT",     # 2026-12-27 overseas_server_v6 — 30일 기준 = 처음 받은 때(메일 최초 발송)
        "email_provider_id": "TEXT",
    },
}


def _migrate(conn):
    for table, cols in _MIGRATE_COLUMNS.items():
        have = {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}
        for col, ddl in cols.items():
            if col not in have:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
    # 풀이 번호로 주문 찾기(2026-12-23 fix92) — 컬럼 추가 뒤에만 인덱스를 만든다.
    try:
        conn.execute("CREATE INDEX IF NOT EXISTS idx_orders_draft_code ON orders(draft_code)")
    except sqlite3.OperationalError:
        pass


def init_db(path=None):
    global _DB_PATH
    if path is None:
        path = config.DATA_DIR / "checkout.db"
    path = str(path)
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        conn = sqlite3.connect(path, timeout=30)
        try:
            # SQLite WAL: 읽기·쓰기 동시성 확보 + sqlite3 backup API로 일일 스냅샷
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.executescript(SCHEMA)
            _migrate(conn)
            conn.commit()
        finally:
            conn.close()
        _DB_PATH = path
        # 테스트용 장애 주입 카운터 초기화 (운영에서는 환경변수 없음)
        ft = config.env("CHECKOUT_TEST_FAIL_TIMES", "")
        if ft:
            conn = sqlite3.connect(path, timeout=30)
            try:
                conn.execute(
                    "INSERT INTO meta(key,value) VALUES('fault_fail_times',?) "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                    (str(int(ft)),),
                )
                conn.commit()
            finally:
                conn.close()
    return path


def db_path():
    if _DB_PATH is None:
        init_db()
    return _DB_PATH


def _conn():
    c = sqlite3.connect(db_path(), timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA busy_timeout=30000")
    return c


def _row(r):
    return dict(r) if r is not None else None


# ---------------------------------------------------------------------------
# orders
# ---------------------------------------------------------------------------
def create_order(fields: dict) -> dict:
    cols = ",".join(fields.keys())
    marks = ",".join(["?"] * len(fields))
    with _LOCK:
        c = _conn()
        try:
            c.execute(f"INSERT INTO orders({cols}) VALUES({marks})", list(fields.values()))
            c.commit()
        finally:
            c.close()
    return get_by_token(fields["order_token"])


def get_by_token(token: str):
    c = _conn()
    try:
        return _row(c.execute("SELECT * FROM orders WHERE order_token=?", (token,)).fetchone())
    finally:
        c.close()


def get_by_payment_id(payment_id: str):
    c = _conn()
    try:
        return _row(c.execute("SELECT * FROM orders WHERE payment_id=?", (payment_id,)).fetchone())
    finally:
        c.close()


def get_by_idempotency(key: str):
    c = _conn()
    try:
        return _row(c.execute("SELECT * FROM orders WHERE idempotency_key=?", (key,)).fetchone())
    finally:
        c.close()


def get_by_draft_code(code: str):
    """8자리 풀이 번호로 만든 주문 찾기(2026-12-23 fix92)."""
    c = _conn()
    try:
        return _row(c.execute("SELECT * FROM orders WHERE draft_code=? ORDER BY id DESC LIMIT 1", (code,)).fetchone())
    finally:
        c.close()


def mark_first_opened(token: str, via: str = "") -> bool:
    """고객이 결과물(화면·PDF)을 처음 연 시각을 1회만 기록한다(2026-12-23 fix92).

    - 결제 완료(paid) 주문만 기록한다. 이미 first_opened_at 이 있으면 덮어쓰지 않는다.
    - 반환: 이번 호출로 새로 기록했으면 True.
    """
    now = now_iso()
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET first_opened_at=?, updated_at=? "
                "WHERE order_token=? AND first_opened_at IS NULL AND status='paid'",
                (now, now, token),
            )
            hit = cur.rowcount == 1
            if hit:
                c.execute(
                    "INSERT INTO events(order_token, at, type, detail_json) VALUES(?,?,?,?)",
                    (token, now, "content_first_opened",
                     json.dumps({"via": via or None}, ensure_ascii=False)),
                )
            c.commit()
            return hit
        finally:
            c.close()


def update_order(token: str, **fields) -> dict:
    if not fields:
        return get_by_token(token)
    fields["updated_at"] = now_iso()
    sets = ",".join(f"{k}=?" for k in fields.keys())
    with _LOCK:
        c = _conn()
        try:
            c.execute(f"UPDATE orders SET {sets} WHERE order_token=?", list(fields.values()) + [token])
            c.commit()
        finally:
            c.close()
    return get_by_token(token)


def list_orders_by_pdf_status(statuses):
    q = ",".join("?" * len(statuses))
    c = _conn()
    try:
        rows = c.execute(f"SELECT * FROM orders WHERE pdf_status IN ({q}) ORDER BY id", list(statuses)).fetchall()
        return [dict(r) for r in rows]
    finally:
        c.close()


def list_orders_by_screen_status(statuses):
    q = ",".join("?" * len(statuses))
    c = _conn()
    try:
        rows = c.execute(
            f"SELECT * FROM orders WHERE deliverable_type='screen' AND screen_status IN ({q}) ORDER BY id",
            list(statuses),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        c.close()


def claim_pdf_start(token: str) -> bool:
    """대기(queued) 상태인 주문만 처리중(processing)으로 원자적으로 바꾼다."""
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET pdf_status='processing', pdf_attempts=pdf_attempts+1,"
                " pdf_error=NULL, updated_at=? WHERE order_token=? AND pdf_status='queued' AND status='paid'",
                (now_iso(), token),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def complete_pdf(token: str, attempt: int, **fields) -> bool:
    """이번 시도(attempt)가 아직 processing일 때만 성공 결과를 기록한다."""
    fields["updated_at"] = now_iso()
    sets = ",".join(f"{k}=?" for k in fields.keys())
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                f"UPDATE orders SET {sets} WHERE order_token=? AND status='paid' AND pdf_status='processing' AND pdf_attempts=?",
                list(fields.values()) + [token, attempt],
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def fail_pdf(token: str, attempt: int, error: str) -> bool:
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET pdf_status='failed', pdf_error=?, pdf_bytes=NULL, pdf_pages=NULL, updated_at=? "
                "WHERE order_token=? AND status='paid' AND pdf_status='processing' AND pdf_attempts=?",
                (error[:500], now_iso(), token, attempt),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def enqueue_pdf(token: str, only_if_status=None) -> bool:
    """PDF 생성을 대기로 되돌린다. only_if_status가 있으면 그 상태일 때만 바꾼다."""
    with _LOCK:
        c = _conn()
        try:
            if only_if_status:
                cur = c.execute(
                    "UPDATE orders SET pdf_status='queued', updated_at=? WHERE order_token=? AND status='paid' AND pdf_status=?",
                    (now_iso(), token, only_if_status),
                )
            else:
                cur = c.execute(
                    "UPDATE orders SET pdf_status='queued', updated_at=? WHERE order_token=? AND status='paid'",
                    (now_iso(), token),
                )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


# ---------------------------------------------------------------------------
# 화면(screen) 제공 상품 — 990원 3종. PDF 없이 screen_json 만 생성한다.
# ---------------------------------------------------------------------------
def claim_screen_start(token: str) -> bool:
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET screen_status='processing', screen_attempts=screen_attempts+1,"
                " screen_error=NULL, updated_at=? WHERE order_token=? AND status='paid'"
                " AND deliverable_type='screen' AND screen_status='queued'",
                (now_iso(), token),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def complete_screen(token: str, attempt: int, screen_json: str) -> bool:
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET screen_status='ready', screen_json=?, screen_error=NULL,"
                " screen_rendered_at=?, updated_at=? WHERE order_token=? AND status='paid'"
                " AND screen_status='processing' AND screen_attempts=?",
                (screen_json, now_iso(), now_iso(), token, attempt),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def fail_screen(token: str, attempt: int, error: str) -> bool:
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET screen_status='failed', screen_error=?, screen_json=NULL, updated_at=? "
                "WHERE order_token=? AND status='paid' AND screen_status='processing' AND screen_attempts=?",
                (error[:500], now_iso(), token, attempt),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def enqueue_screen(token: str, only_if_status=None) -> bool:
    with _LOCK:
        c = _conn()
        try:
            if only_if_status:
                cur = c.execute(
                    "UPDATE orders SET screen_status='queued', screen_error=NULL, updated_at=? "
                    "WHERE order_token=? AND status='paid' AND deliverable_type='screen' AND screen_status=?",
                    (now_iso(), token, only_if_status),
                )
            else:
                cur = c.execute(
                    "UPDATE orders SET screen_status='queued', screen_error=NULL, updated_at=? "
                    "WHERE order_token=? AND status='paid' AND deliverable_type='screen'",
                    (now_iso(), token),
                )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


# ---------------------------------------------------------------------------
# 이메일 전달(래피드 즉시 발송) — email_status none→queued→sending→sent|failed|not_configured
# ---------------------------------------------------------------------------
def list_orders_by_email_status(statuses):
    q = ",".join("?" * len(statuses))
    c = _conn()
    try:
        rows = c.execute(
            f"SELECT * FROM orders WHERE email_to IS NOT NULL AND email_to<>'' AND email_status IN ({q}) ORDER BY id",
            list(statuses),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        c.close()


def enqueue_email(token: str, only_if_status=None) -> bool:
    with _LOCK:
        c = _conn()
        try:
            if only_if_status:
                cur = c.execute(
                    "UPDATE orders SET email_status='queued', email_error=NULL, updated_at=? "
                    "WHERE order_token=? AND status='paid' AND email_to IS NOT NULL AND email_status=?",
                    (now_iso(), token, only_if_status),
                )
            else:
                cur = c.execute(
                    "UPDATE orders SET email_status='queued', email_error=NULL, updated_at=? "
                    "WHERE order_token=? AND status='paid' AND email_to IS NOT NULL AND email_status<>'sent'",
                    (now_iso(), token),
                )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def claim_email_start(token: str) -> bool:
    """email_status='queued' 인 주문만 원자적으로 sending 으로 바꾼다(중복 발송 방지)."""
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET email_status='sending', email_attempts=email_attempts+1,"
                " email_error=NULL, updated_at=? WHERE order_token=? AND status='paid'"
                " AND email_to IS NOT NULL AND email_to<>'' AND email_status='queued'",
                (now_iso(), token),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def complete_email(token: str, attempt: int, provider: str = "", provider_id=None) -> bool:
    """메일 발송 성공 기록. 2026-12-27 overseas_server_v6 — first_delivered_at 은 COALESCE 로 **최초 1회만** 기록한다.

    재발송으로 complete_email 이 다시 불려도 이미 값이 있으면 그대로 둔다(30일 기준·만료일 불변).
    """
    with _LOCK:
        c = _conn()
        try:
            now = now_iso()
            cur = c.execute(
                "UPDATE orders SET email_status='sent', email_error=NULL, email_sent_at=?,"
                " first_delivered_at=COALESCE(first_delivered_at, ?),"
                " email_provider_id=?, updated_at=? WHERE order_token=? AND email_status='sending'"
                " AND email_attempts=?",
                (now, now, (str(provider_id)[:200] if provider_id else None), now, token, attempt),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def fail_email(token: str, attempt: int, status: str, error: str) -> bool:
    if status not in ("failed", "not_configured"):
        status = "failed"
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "UPDATE orders SET email_status=?, email_error=?, updated_at=? "
                "WHERE order_token=? AND email_status='sending' AND email_attempts=?",
                (status, (error or "")[:400], now_iso(), token, attempt),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def increment_download_count(token: str) -> int:
    with _LOCK:
        c = _conn()
        try:
            c.execute(
                "UPDATE orders SET download_count=download_count+1, updated_at=? WHERE order_token=?",
                (now_iso(), token),
            )
            c.commit()
            r = c.execute("SELECT download_count FROM orders WHERE order_token=?", (token,)).fetchone()
            return int(r["download_count"]) if r else 0
        finally:
            c.close()


# ---------------------------------------------------------------------------
# 30일 보관 기준 시각 — 2026-12-27 overseas_server_v6
#   처음 받은 때(메일 최초 발송 first_delivered_at) → 없으면 결제 시각(paid_at) → 주문 생성(created_at)
#   app.py is_expired · delivery.py _expired · library_api.py _order_open_state 와
#   아래 list_purgeable SQL 이 모두 같은 순서를 쓴다.
# ---------------------------------------------------------------------------
RETENTION_BASE_SQL = "COALESCE(first_delivered_at, paid_at, created_at)"


def retention_base_iso(order: dict):
    """30일 보관 기준 시각(ISO 문자열 또는 None) — first_delivered_at → paid_at → created_at."""
    o = order or {}
    return o.get("first_delivered_at") or o.get("paid_at") or o.get("created_at")


# ---------------------------------------------------------------------------
# 정리(만료 파기) · 24시간 SLA 대상 조회
# ---------------------------------------------------------------------------
def list_purgeable(cutoff_iso: str):
    """보관 기간이 지났고 아직 파기하지 않은 주문(상태 무관 — 입력값이 남은 주문 모두).

    2026-12-27 overseas_server_v6 — 30일 기준 = COALESCE(first_delivered_at, paid_at, created_at).
    """
    c = _conn()
    try:
        rows = c.execute(
            "SELECT * FROM orders WHERE purged_at IS NULL "
            f"AND {RETENTION_BASE_SQL} <= ? ORDER BY id", (cutoff_iso,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        c.close()


def mark_purged(token: str, now: str, reason: str) -> dict:
    """저장된 입력값·화면 데이터·PDF 포인터를 실제로 지운다(주문 최소 기록만 남김).

    개인정보 없는 payment_stats_log(통계 로그)는 이 파기 로직에서 건드리지 않는다(계속 보존).
    """
    with _LOCK:
        c = _conn()
        try:
            c.execute(
                "UPDATE orders SET birth_json='{}', questions_json='[]', answers_json=NULL, dream_json=NULL,"
                " customer_name=NULL, status_label=NULL, screen_json=NULL,"
                " pdf_path=NULL, pdf_bytes=NULL, pdf_pages=NULL, pdf_error=NULL, screen_error=NULL,"
                " email_to=NULL, email_error=NULL,"
                " pdf_status=CASE WHEN pdf_status='purged' THEN pdf_status ELSE 'purged' END,"
                " screen_status=CASE WHEN screen_status='purged' THEN screen_status ELSE 'purged' END,"
                " purged_at=?, purge_reason=?, updated_at=? WHERE order_token=?",
                (now, reason, now, token),
            )
            c.commit()
            return get_by_token(token)
        finally:
            c.close()


def list_sla_exceeded(cutoff_iso: str):
    """결제 완료 후 SLA 시간이 지나도록 결과물이 failed 로 남은 주문."""
    c = _conn()
    try:
        rows = c.execute(
            "SELECT * FROM orders WHERE status='paid' AND purged_at IS NULL AND auto_refunded_at IS NULL "
            "AND COALESCE(paid_at, created_at) <= ? "
            "AND ((deliverable_type='pdf' AND pdf_status='failed') OR (deliverable_type='screen' AND screen_status='failed')) "
            "ORDER BY id", (cutoff_iso,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        c.close()


def list_delay_exceeded(cutoff_iso: str):
    """결제 완료 후 지연 알림 기준 시간이 지났는데도 아직 고객에게 전달되지 않은 주문(2026-12-23).

    - 생성 지연: 결과물(pdf/screen) 상태가 none·queued·processing (생성이 끝나지 않음)
    - 발송 지연: 결과물은 ready 인데 email_to 가 있고 email_status 가 sent 가 아님(미발송)
    생성 실패(failed)는 process_overdue_refunds 의 1시간 초과 알림이 따로 처리한다.
    중복 방지: delay_alerted_at
    """
    c = _conn()
    try:
        rows = c.execute(
            "SELECT * FROM orders WHERE status='paid' AND purged_at IS NULL AND auto_refunded_at IS NULL "
            "AND delay_alerted_at IS NULL AND COALESCE(paid_at, created_at) <= ? "
            "AND ("
            "  (deliverable_type='pdf' AND ("
            "     COALESCE(pdf_status,'none') IN ('none','queued','processing')"
            "     OR (pdf_status='ready' AND email_to IS NOT NULL AND email_to<>'' AND COALESCE(email_status,'none')<>'sent')"
            "  ))"
            "  OR (deliverable_type='screen' AND ("
            "     COALESCE(screen_status,'none') IN ('none','queued','processing')"
            "     OR (screen_status='ready' AND email_to IS NOT NULL AND email_to<>'' AND COALESCE(email_status,'none')<>'sent')"
            "  ))"
            ") ORDER BY id", (cutoff_iso,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        c.close()


# ---------------------------------------------------------------------------
# payment_stats_log — 개인정보 원문 없는 결제 통계 로그
# ---------------------------------------------------------------------------
def order_token_hash(token: str) -> str:
    """주문 토큰의 비가역 키(SHA-256 앞 16자). 통계 로그에는 원문 order_token을 저장하지 않는다."""
    return hashlib.sha256(str(token).encode("utf-8")).hexdigest()[:16]


def _clean_stat_code(value, limit: int = 60):
    if value is None:
        return None
    s = re.sub(r"[^A-Za-z0-9_]", "", str(value))[:limit]
    return s or None


def record_payment_stat(order_token: str, outcome: str, fail_code=None) -> bool:
    """주문 상태 전이(paid|failed|cancelled|refunded)를 무개인정보 통계 로그로 1건 기록.

    - orders에서 비개인정보 컬럼(topic·product_id·amount·결제수단·유입경로)만 읽어 넣는다.
    - 같은 주문 + 같은 outcome은 UNIQUE(order_token_hash, outcome)로 1회만 기록한다.
    - 이름·생년월일·질문·답변·꿈·IP·이메일·전화번호는 어떤 형태로도 저장하지 않는다.
    """
    outcome = str(outcome or "").strip().lower()
    if outcome not in STATS_OUTCOMES:
        return False
    o = get_by_token(order_token)
    if not o:
        return False
    now = datetime.now(timezone.utc)
    at = now.isoformat(timespec="seconds")
    event_date = now.astimezone(KST).strftime("%Y-%m-%d")   # KST 기준 날짜
    topic = str(o.get("topic") or "").strip().lower()
    topic = topic if topic in STATS_TOPICS else ("other" if topic else None)
    pay_method = _clean_stat_code(o.get("paid_method") or o.get("requested_pay_method"), 20)
    code_arg, fail_code = fail_code, None
    if outcome in ("failed", "cancelled"):
        fail_code = _clean_stat_code(code_arg if code_arg is not None else o.get("fail_code"), 60)
    entry_channel = str(o.get("entry_channel") or "unknown").strip().lower()
    if entry_channel not in ("ad", "search", "direct", "unknown"):
        entry_channel = "unknown"
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "INSERT OR IGNORE INTO payment_stats_log("
                "order_token_hash, event_date, at, topic, product_id, amount, pay_method, outcome,"
                " fail_code, entry_channel, utm_source, utm_campaign, referrer_host"
                ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (order_token_hash(order_token), event_date, at, topic, o.get("product_id"),
                 int(o["amount"]) if o.get("amount") is not None else None, pay_method, outcome,
                 fail_code, entry_channel, o.get("utm_source"), o.get("utm_campaign"),
                 o.get("referrer_host")),
            )
            c.commit()
            return cur.rowcount == 1
        finally:
            c.close()


def list_payment_stats(since=None, until=None):
    """payment_stats_log 조회(개인정보 컬럼 없음). since/until = YYYY-MM-DD(KST, 포함)."""
    q = "SELECT * FROM payment_stats_log WHERE 1=1"
    args = []
    if since:
        q += " AND event_date >= ?"
        args.append(since)
    if until:
        q += " AND event_date <= ?"
        args.append(until)
    q += " ORDER BY id"
    c = _conn()
    try:
        return [dict(r) for r in c.execute(q, args).fetchall()]
    finally:
        c.close()


# ---------------------------------------------------------------------------
# draft_codes — 풀이 번호(2026-12-23 fix84)
# ---------------------------------------------------------------------------
def generate_draft_code(length: int = DRAFT_CODE_LENGTH) -> str:
    """추측 불가 무작위 8자리(secrets) — 32^8 = 2^40 경우의 수."""
    return "".join(secrets.choice(DRAFT_CODE_ALPHABET) for _ in range(int(length)))


def create_draft(payload: dict, product_id: str, ttl_hours: int = 24, sensitive_consent_at: str = None,
                 lang: str = "ko") -> dict:
    """입력값을 풀이 번호로 임시 보관(기본 24시간). 같은 번호가 겹치면 다시 뽑는다.

    sensitive_consent_at: 임신·아기(baby) 풀이만 — 민감정보 동의 창을 거친 시각(fix90).
    lang: 주문 언어(ko|ja|en, 기본 ko) — 2026-12-27 overseas_server_v1.
    """
    lang_val = str(lang or "ko").strip().lower()
    if lang_val not in ("ko", "ja", "en"):
        lang_val = "ko"
    now = datetime.now(timezone.utc)
    created = now.isoformat(timespec="seconds")
    expires = (now + timedelta(hours=int(ttl_hours))).isoformat(timespec="seconds")
    blob = json.dumps(payload, ensure_ascii=False)
    with _LOCK:
        c = _conn()
        try:
            for _ in range(8):
                code = generate_draft_code()
                try:
                    c.execute(
                        "INSERT INTO draft_codes(code, payload_json, product_id, created_at, expires_at, sensitive_consent_at, lang) "
                        "VALUES(?,?,?,?,?,?,?)",
                        (code, blob, product_id, created, expires, sensitive_consent_at, lang_val),
                    )
                    c.commit()
                    return {"code": code, "expiresAt": expires, "createdAt": created}
                except sqlite3.IntegrityError:
                    continue
            raise RuntimeError("draft code collision")
        finally:
            c.close()


def get_draft(code: str):
    c = _conn()
    try:
        return _row(c.execute("SELECT * FROM draft_codes WHERE code=?", (code,)).fetchone())
    finally:
        c.close()


def create_order_from_draft(code: str, fields: dict):
    """풀이 번호를 원자적으로 1회 소비하고 주문을 만든다(같은 트랜잭션).

    - used_at IS NULL AND expires_at > now 일 때만 성공.
    - 성공 시 payload_json='{}' 로 비워 개인정보를 더 들고 있지 않는다(주문으로 옮겨짐).
    반환: ("ok", order) | ("used", None) | ("expired", None) | ("invalid", None)
    """
    now = now_iso()
    with _LOCK:
        c = _conn()
        try:
            c.execute("BEGIN IMMEDIATE")
            cur = c.execute(
                "UPDATE draft_codes SET used_at=?, order_token=?, payload_json='{}' "
                "WHERE code=? AND used_at IS NULL AND expires_at > ?",
                (now, fields["order_token"], code, now),
            )
            if cur.rowcount == 1 and not fields.get("draft_code"):
                fields = dict(fields, draft_code=code)
            if cur.rowcount != 1:
                row = c.execute("SELECT code, used_at, expires_at FROM draft_codes WHERE code=?", (code,)).fetchone()
                c.rollback()
                if row is None:
                    return ("invalid", None)
                if row["used_at"]:
                    return ("used", None)
                return ("expired", None)
            cols = ",".join(fields.keys())
            marks = ",".join(["?"] * len(fields))
            c.execute(f"INSERT INTO orders({cols}) VALUES({marks})", list(fields.values()))
            c.commit()
        except Exception:
            try:
                c.rollback()
            except Exception:
                pass
            raise
        finally:
            c.close()
    return ("ok", get_by_token(fields["order_token"]))


def purge_expired_drafts(now: datetime = None) -> int:
    """만료(24시간 초과)·미결제 풀이 번호 자동 삭제. 반환: 지운 행 수."""
    now = now or datetime.now(timezone.utc)
    now_s = now.isoformat(timespec="seconds")
    old_s = (now - timedelta(hours=24)).isoformat(timespec="seconds")
    with _LOCK:
        c = _conn()
        try:
            cur = c.execute(
                "DELETE FROM draft_codes WHERE expires_at <= ? OR (used_at IS NOT NULL AND used_at <= ?)",
                (now_s, old_s),
            )
            c.commit()
            return int(cur.rowcount or 0)
        finally:
            c.close()


# ---------------------------------------------------------------------------
# events / webhook dedupe / mock payments / meta
# ---------------------------------------------------------------------------
def add_event(order_token: str, type_: str, detail=None):
    with _LOCK:
        c = _conn()
        try:
            c.execute(
                "INSERT INTO events(order_token, at, type, detail_json) VALUES(?,?,?,?)",
                (order_token, now_iso(), type_, json.dumps(detail, ensure_ascii=False) if detail is not None else None),
            )
            c.commit()
        finally:
            c.close()


def list_events(order_token: str):
    c = _conn()
    try:
        rows = c.execute("SELECT at, type, detail_json FROM events WHERE order_token=? ORDER BY id", (order_token,)).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            try:
                d["detail"] = json.loads(d.pop("detail_json") or "null")
            except Exception:
                d["detail"] = None
            out.append(d)
        return out
    finally:
        c.close()


def record_webhook(webhook_id: str, type_: str, payment_id: str, result: str) -> bool:
    """처음 받은 webhook-id면 True, 이미 처리한 것이면 False."""
    with _LOCK:
        c = _conn()
        try:
            try:
                c.execute(
                    "INSERT INTO webhook_events(webhook_id, at, type, payment_id, result) VALUES(?,?,?,?,?)",
                    (webhook_id, now_iso(), type_, payment_id, result),
                )
                c.commit()
                return True
            except sqlite3.IntegrityError:
                return False
        finally:
            c.close()


def save_mock_payment(payment_id: str, payload: dict):
    with _LOCK:
        c = _conn()
        try:
            ts = now_iso()
            c.execute(
                "INSERT INTO mock_payments(payment_id, status, payload_json, created_at, updated_at) VALUES(?,?,?,?,?) "
                "ON CONFLICT(payment_id) DO UPDATE SET status=excluded.status, payload_json=excluded.payload_json, updated_at=excluded.updated_at",
                (payment_id, payload.get("status", "READY"), json.dumps(payload, ensure_ascii=False), ts, ts),
            )
            c.commit()
        finally:
            c.close()


def get_mock_payment(payment_id: str):
    c = _conn()
    try:
        r = c.execute("SELECT payload_json FROM mock_payments WHERE payment_id=?", (payment_id,)).fetchone()
        if not r:
            return None
        return json.loads(r["payload_json"])
    finally:
        c.close()


def meta_get(key: str, default=None):
    c = _conn()
    try:
        r = c.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return r["value"] if r else default
    finally:
        c.close()


def meta_set(key: str, value):
    with _LOCK:
        c = _conn()
        try:
            c.execute(
                "INSERT INTO meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)),
            )
            c.commit()
        finally:
            c.close()


def consume_fault() -> bool:
    """테스트용: 남은 장애 주입 횟수가 있으면 하나 소모하고 True."""
    with _LOCK:
        c = _conn()
        try:
            r = c.execute("SELECT value FROM meta WHERE key='fault_fail_times'").fetchone()
            if not r:
                return False
            n = int(r["value"] or "0")
            if n <= 0:
                return False
            c.execute("UPDATE meta SET value=? WHERE key='fault_fail_times'", (str(n - 1),))
            c.commit()
            return True
        finally:
            c.close()
