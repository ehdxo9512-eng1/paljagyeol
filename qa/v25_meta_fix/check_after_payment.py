#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""래피드 ?draft= 시험 결제 후 읽기 전용 확인 (iwinv 49.247.211.241).
- DB: sqlite3 file:...?mode=ro SELECT 만 (쓰기 0)
- 로그: journalctl 최근 latpeed/webhook 줄 (secret 마스킹)
- 개인정보(이름·이메일·전화·생년월일) 출력 안 함 — 주문 식별·상태·이벤트 종류만
사용: python3 check_after_payment.py [--since "15 minutes ago"]
"""
import os, sys, re, paramiko

HOST = os.environ.get("IWINV_HOST", "49.247.211.241")
KEY = os.path.expanduser("~/.ssh/paljagyeol_iwinv")
RUN = r'''
DB=/var/lib/paljagyeol/data/checkout.db
echo "== counts (orders|events|webhook_events|draft_used|draft_live)"
sqlite3 "file:$DB?mode=ro" "SELECT 'orders='||(SELECT count(*) FROM orders)||' events='||(SELECT count(*) FROM events)||' webhook_events='||(SELECT count(*) FROM webhook_events)||' draft_used='||(SELECT count(*) FROM draft_codes WHERE used_at IS NOT NULL)||' draft_live='||(SELECT count(*) FROM draft_codes WHERE used_at IS NULL AND expires_at > strftime('%Y-%m-%dT%H:%M:%S','now'));" 2>&1
echo "== last 3 orders (no PII)"
sqlite3 "file:$DB?mode=ro" "SELECT id, product_id, amount, status, deliverable_type, (draft_code IS NOT NULL), screen_status, pdf_status, email_status, created_at FROM orders ORDER BY id DESC LIMIT 3;"
echo "== last 6 events"
sqlite3 "file:$DB?mode=ro" "SELECT id, at, type, substr(detail_json,1,220) FROM events ORDER BY id DESC LIMIT 6;"
echo "== journal latpeed/webhook (masked) since __SINCE__"
journalctl -u paljagyeol-checkout --no-pager --since "__SINCE__" 2>/dev/null | grep -E "latpeed/webhook|latpeed\]" | sed -E "s/secret=[^& ]*/secret=<redacted>/g" | tail -8 | cut -c1-240
'''

def main():
    since = "15 minutes ago"
    if "--since" in sys.argv:
        since = sys.argv[sys.argv.index("--since") + 1]
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, port=22, username="root", pkey=paramiko.Ed25519Key.from_private_key_file(KEY),
              timeout=20, allow_agent=False, look_for_keys=False)
    try:
        stdin, stdout, stderr = c.exec_command("bash -s", timeout=120)
        stdin.write(RUN.replace("__SINCE__", since)); stdin.channel.shutdown_write()
        print(stdout.read().decode("utf-8", "replace"))
        err = stderr.read().decode("utf-8", "replace")
        if err.strip():
            print("ERR", err[:500], file=sys.stderr)
        return stdout.channel.recv_exit_status()
    finally:
        c.close()

if __name__ == "__main__":
    sys.exit(main())
