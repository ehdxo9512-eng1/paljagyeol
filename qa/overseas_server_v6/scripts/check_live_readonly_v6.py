# -*- coding: utf-8 -*-
"""iwinv 라이브 서버 읽기 전용 확인 (v6 작업 전 라이브 무변경·마이그레이션 안전성 근거).

- 라이브 파일/DB 를 바꾸지 않는다(SELECT·grep·cat 만).
- 개인정보 없음: 주문 수·컬럼·시각 집계만.
- 산출물: qa/live_readonly_v6.json
"""
import json
import os
import pathlib

import paramiko

HOST = '49.247.211.241'
USER = 'root'
KEY = os.path.expanduser('~/.ssh/paljagyeol_iwinv')
W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v6-2026-12-27')
QA = W / 'qa'

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, username=USER, pkey=paramiko.Ed25519Key.from_private_key_file(KEY),
          timeout=30, allow_agent=False, look_for_keys=False)


def sh(cmd):
    i, o, e = c.exec_command(cmd, timeout=60)
    return o.read().decode('utf-8', 'replace').strip(), e.read().decode('utf-8', 'replace').strip()


out = {}
out['server_date'] = sh('date "+%F %T %Z"')[0]
base = '/opt/paljagyeol/checkout-server/checkout/'
out['live_grep_first_delivered_at'] = sh(f"grep -rn 'first_delivered_at' {base} || true")[0]
out['live_app_is_expired_base_line'] = sh(f"grep -n 'paid_at' {base}app.py | head -5")[0]
out['live_db_list_purgeable_line'] = sh(f"grep -n 'COALESCE(paid_at, created_at)' {base}db.py | head -5")[0]
out['live_env_retention'] = sh("grep -E 'REPORT_RETENTION_DAYS|MAINTENANCE_INTERVAL_SECONDS' /etc/paljagyeol/checkout-server.env || true")[0]
out['live_files_md5'] = sh(f"md5sum {base}app.py {base}db.py {base}delivery.py {base}library_api.py {base}maintenance.py {base}templates/report.html {base}templates/report_expired.html {base}i18n/*.json 2>/dev/null || true")[0]

# 라이브 DB — 어디에 있는지 먼저 찾는다(읽기 전용)
out['live_db_candidates'] = sh("find /opt/paljagyeol /var/lib/paljagyeol -maxdepth 4 -name '*.db' 2>/dev/null | head -10")[0]
dbp = ''
for line in out['live_db_candidates'].splitlines():
    if line.strip().endswith('checkout.db'):
        dbp = line.strip()
        break
if dbp:
    py = (
        "import sqlite3, json;"
        f"c=sqlite3.connect('file:{dbp}?mode=ro', uri=True);"
        "cols=[r[1] for r in c.execute('PRAGMA table_info(orders)').fetchall()];"
        "q=lambda s: c.execute(s).fetchone();"
        "o={'db':'" + dbp + "','orders':q('SELECT COUNT(*) FROM orders')[0],"
        "'has_first_delivered_at':'first_delivered_at' in cols,"
        "'has_email_sent_at':'email_sent_at' in cols,"
        "'email_sent_not_null':q('SELECT COUNT(*) FROM orders WHERE email_sent_at IS NOT NULL')[0],"
        "'email_status_sent':q(\"SELECT COUNT(*) FROM orders WHERE email_status='sent'\")[0],"
        "'paid_at_not_null':q('SELECT COUNT(*) FROM orders WHERE paid_at IS NOT NULL')[0],"
        "'purged':q('SELECT COUNT(*) FROM orders WHERE purged_at IS NOT NULL')[0],"
        "'first_paid_at':q('SELECT MIN(paid_at) FROM orders WHERE paid_at IS NOT NULL')[0],"
        "'last_paid_at':q('SELECT MAX(paid_at) FROM orders WHERE paid_at IS NOT NULL')[0],"
        "'max_email_sent_at':q('SELECT MAX(email_sent_at) FROM orders WHERE email_sent_at IS NOT NULL')[0],"
        "'first_delivered_at_like_cols':[x for x in cols if 'deliver' in x]};"
        "print(json.dumps(o, ensure_ascii=False))"
    )
    import shlex
    o, e = sh("/opt/paljagyeol/venv/bin/python -c " + shlex.quote(py))
    try:
        out['live_db_aggregate'] = json.loads(o)
    except Exception:
        out['live_db_aggregate'] = {'raw': o, 'err': e[:300]}
else:
    out['live_db_aggregate'] = {'raw': 'checkout.db not found'}
c.close()
(QA / 'live_readonly_v6.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=1))
