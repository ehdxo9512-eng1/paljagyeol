# -*- coding: utf-8 -*-
"""라이브 파일 읽기 전용 수집 (iwinv) — 변경 없음"""
import hashlib, os, pathlib, paramiko
HOST='49.247.211.241'; USER='root'; KEY=os.path.expanduser('~/.ssh/paljagyeol_iwinv')
OUT=pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27/base/live'); OUT.mkdir(parents=True, exist_ok=True)
c=paramiko.SSHClient(); c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, username=USER, pkey=paramiko.Ed25519Key.from_private_key_file(KEY), timeout=30, allow_agent=False, look_for_keys=False)
sftp=c.open_sftp()
def sh(cmd):
    i,o,e=c.exec_command(cmd, timeout=25); return o.read().decode('utf-8','replace').strip(), e.read().decode('utf-8','replace').strip()
print(sh('date "+%F %T %Z"')[0])
print(sh('md5sum /var/www/paljagyeol/index.html /var/www/paljagyeol/done.html /var/www/paljagyeol/refund.html /var/www/paljagyeol/terms.html /var/www/paljagyeol/privacy.html /opt/paljagyeol/checkout-server/checkout/app.py /opt/paljagyeol/checkout-server/checkout/db.py /opt/paljagyeol/checkout-server/checkout/config.py /opt/paljagyeol/checkout-server/checkout/delivery.py /opt/paljagyeol/checkout-server/checkout/mailer.py /opt/paljagyeol/checkout-server/checkout/worker.py /opt/paljagyeol/checkout-server/checkout/latpeed.py /opt/paljagyeol/checkout-server/checkout/pdfgen.py')[0])
print(sh('ls -la /opt/paljagyeol/checkout-server/checkout/ | head -60')[0])
print(sh('ls -la /opt/paljagyeol/checkout-server/checkout/templates/')[0])
print(sh('ls -la /var/www/paljagyeol/ | head -40')[0])
files={
 '/var/www/paljagyeol/index.html':'index.html',
 '/var/www/paljagyeol/done.html':'done.html',
 '/var/www/paljagyeol/refund.html':'refund.html',
 '/var/www/paljagyeol/terms.html':'terms.html',
 '/var/www/paljagyeol/privacy.html':'privacy.html',
 '/opt/paljagyeol/checkout-server/checkout/app.py':'app.py',
 '/opt/paljagyeol/checkout-server/checkout/db.py':'db.py',
 '/opt/paljagyeol/checkout-server/checkout/config.py':'config.py',
 '/opt/paljagyeol/checkout-server/checkout/delivery.py':'delivery.py',
 '/opt/paljagyeol/checkout-server/checkout/mailer.py':'mailer.py',
 '/opt/paljagyeol/checkout-server/checkout/worker.py':'worker.py',
 '/opt/paljagyeol/checkout-server/checkout/latpeed.py':'latpeed.py',
 '/opt/paljagyeol/checkout-server/checkout/pdfgen.py':'pdfgen.py',
 '/opt/paljagyeol/checkout-server/checkout/templates/report_expired.html':'report_expired.html',
 '/opt/paljagyeol/checkout-server/checkout/templates/report_404.html':'report_404.html',
 '/opt/paljagyeol/checkout-server/checkout/templates/report_hold.html':'report_hold.html',
 '/opt/paljagyeol/checkout-server/checkout/templates/report.html':'report.html',
 '/opt/paljagyeol/checkout-server/checkout/templates/screen.html':'screen.html',
 '/opt/paljagyeol/checkout-server/checkout/templates/newyear_report.html':'newyear_report.html',
 '/opt/paljagyeol/checkout-server/checkout/templates/newyear_screen.html':'newyear_screen.html',
}
for f,l in files.items():
    lp=OUT/l
    try:
        sftp.get(f, str(lp)); print(f'{l:26s} md5={hashlib.md5(lp.read_bytes()).hexdigest()} size={lp.stat().st_size}')
    except Exception as ex: print('ERR', l, ex)
sftp.close(); c.close()
