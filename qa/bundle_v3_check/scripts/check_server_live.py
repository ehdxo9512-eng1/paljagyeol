# -*- coding: utf-8 -*-
"""iwinv 라이브 서버 읽기 전용 확인 — 파일 md5 + 도시/city/lang 처리 지점 라인."""
import hashlib, os, pathlib, paramiko
HOST='49.247.211.241'; USER='root'; KEY=os.path.expanduser('~/.ssh/paljagyeol_iwinv')
OUT=pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27/base/live_now'); OUT.mkdir(parents=True, exist_ok=True)
c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, username=USER, pkey=paramiko.Ed25519Key.from_private_key_file(KEY), timeout=30, allow_agent=False, look_for_keys=False)
sftp=c.open_sftp()
def sh(cmd):
    i,o,e=c.exec_command(cmd, timeout=30); return o.read().decode('utf-8','replace').strip(), e.read().decode('utf-8','replace').strip()
print('server date:', sh('date "+%F %T %Z"')[0])
base='/opt/paljagyeol/checkout-server/checkout/'
files=['app.py','latpeed.py','pdfgen.py','config.py','delivery.py','worker.py','db.py']
for f in files:
    lp=OUT/f
    try:
        sftp.get(base+f, str(lp)); print(f'{f:12s} md5={hashlib.md5(lp.read_bytes()).hexdigest()} size={lp.stat().st_size} mtime={sh("stat -c %y "+base+f)[0]}')
    except Exception as ex: print('ERR', f, ex)
print(sh('md5sum /var/www/paljagyeol/index.html')[0])
print(sh('ls -la /var/www/paljagyeol/ | head -30')[0])
print(sh('ls -la /opt/paljagyeol/checkout-server/checkout/ | head -40')[0])
sftp.close(); c.close()
