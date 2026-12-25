#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""카카오 로그인·보관함 스키마 마이그레이션 (2026-12-26 사본 · 멱등).

    python3 migrate_kakao_schema.py --db /path/to/checkout.db [--dry-run]

- 하는 일: users / sessions / order_owners 테이블과 인덱스만 IF NOT EXISTS 로 만든다.
- 안 하는 일: orders · draft_codes · events 등 기존 테이블 변경 0 (ALTER/DROP/UPDATE 없음).
- 라이브 반영 전 반드시: 서버 중지 → checkout.db 백업(sqlite3 backup 또는 cp) → 이 스크립트 실행 → 확인.
- --dry-run: 실제로 만들지 않고, 만들 테이블과 지금 있는 테이블만 출력한다.
"""
import argparse
import hashlib
import json
import pathlib
import sqlite3
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from checkout import kakao_schema  # noqa: E402

KEEP_TABLES = ("orders", "draft_codes", "events", "webhook_events", "mock_payments", "meta",
               "payment_stats_log")


def _table_columns(conn, table):
    try:
        return [r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]
    except sqlite3.Error:
        return []


def _fingerprint(conn):
    """기존 테이블 스키마 지문 — 실행 전후가 같아야 '기존 테이블 무변경'을 증명한다."""
    out = {}
    for t in KEEP_TABLES:
        cols = _table_columns(conn, t)
        if cols:
            out[t] = hashlib.sha256(("|".join(cols)).encode("utf-8")).hexdigest()[:16]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="카카오 로그인·보관함 스키마 마이그레이션(멱등)")
    ap.add_argument("--db", required=True, help="checkout.db 경로")
    ap.add_argument("--dry-run", action="store_true", help="만들지 않고 결과만 출력")
    args = ap.parse_args(argv)

    db_path = pathlib.Path(args.db).resolve()
    if not db_path.is_file():
        print(json.dumps({"ok": False, "error": "DB 파일을 찾을 수 없습니다", "db": str(db_path)}, ensure_ascii=False))
        return 2

    conn = sqlite3.connect(str(db_path), timeout=30)
    try:
        before_tables = kakao_schema.existing_tables(conn)
        before_fp = _fingerprint(conn)
        missing = [t for t in kakao_schema.NEW_TABLES if t not in before_tables]
        if args.dry_run:
            result = {"ok": True, "dryRun": True, "db": str(db_path), "existingNewTables":
                      [t for t in kakao_schema.NEW_TABLES if t in before_tables], "wouldCreate": missing,
                      "keepFingerprint": before_fp}
            print(json.dumps(result, ensure_ascii=False, indent=1))
            return 0
        res = kakao_schema.ensure_kakao_schema(conn)
        after_tables = kakao_schema.existing_tables(conn)
        after_fp = _fingerprint(conn)
        out = {
            "ok": True, "db": str(db_path), "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "created": res["created"], "existed": res["existed"],
            "newTablesNow": [t for t in kakao_schema.NEW_TABLES if t in after_tables],
            "keepTablesUnchanged": before_fp == after_fp,
            "keepFingerprintBefore": before_fp, "keepFingerprintAfter": after_fp,
            "ordersColumns": len(_table_columns(conn, "orders")),
        }
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0 if out["keepTablesUnchanged"] else 1
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
