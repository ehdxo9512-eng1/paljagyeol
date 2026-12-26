# -*- coding: utf-8 -*-
"""라이브 파일 읽기 전용 수집 (iwinv /opt/paljagyeol, 변경 0) — status_map v3"""
import hashlib, os, pathlib
import paramiko

HOST = '49.247.211.241'; USER = 'root'; KEY = os.path.expanduser('~/.ssh/paljagyeol_iwinv')
OUT = pathlib.Path('/workspace/work/paljagyeol/status-map-v3-2026-12-26/inputs')
OUT.mkdir(parents=True, exist_ok=True)

FILES = {
    '/opt/paljagyeol/checkout-server/checkout/latpeed.py': 'live_latpeed.py',
    '/opt/paljagyeol/checkout-server/checkout/pdfgen.py': 'live_pdfgen.py',
    '/opt/paljagyeol/checkout-server/checkout/config.py': 'live_config.py',
    '/opt/paljagyeol/checkout-server/checkout/db.py': 'live_db.py',
    '/opt/paljagyeol/checkout-server/checkout/app.py': 'live_app.py',
    '/opt/paljagyeol/checkout-server/checkout/alerts.py': 'live_alerts.py',
    '/opt/paljagyeol/checkout-server/checkout/worker.py': 'live_worker.py',
    '/opt/paljagyeol/checkout-server/checkout/reviews_api.py': 'live_reviews_api.py',
    '/opt/paljagyeol/topic_maker_v2.html': 'live_topic_maker_v2.html',
    '/var/www/paljagyeol/index.html': 'live_index.html',
}

def main():
    c = paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, username=USER, pkey=paramiko.Ed25519Key.from_private_key_file(KEY), timeout=30, allow_agent=False, look_for_keys=False)
    sftp = c.open_sftp()
    for f, lname in FILES.items():
        lp = OUT / lname
        sftp.get(f, str(lp))
        print(f'{lname:28s} md5={hashlib.md5(lp.read_bytes()).hexdigest()} size={lp.stat().st_size}')
    for cmd in ['date "+%F %T %Z"', 'systemctl is-active paljagyeol-checkout',
                'sqlite3 /var/lib/paljagyeol/data/checkout.db "select count(*) from orders; select count(*) from reviews;"']:
        i, o, e = c.exec_command(cmd, timeout=20)
        print('$', cmd, '->', o.read().decode('utf-8', 'replace').strip())
    sftp.close(); c.close()

if __name__ == '__main__':
    main()
