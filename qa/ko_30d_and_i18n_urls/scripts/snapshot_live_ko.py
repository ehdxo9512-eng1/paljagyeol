# -*- coding: utf-8 -*-
"""iwinv 라이브 KO 서버 읽기 전용 스냅샷 — base/live/checkout/ + qa/live_snapshot.json.

- 라이브 파일을 바꾸지 않는다(SFTP 읽기 · md5/grep만).
- 비밀값 없음: 소스 파일·파일 목록·md5·env '키 이름'만.
"""
import hashlib
import json
import os
import pathlib

import paramiko

HOST = '49.247.211.241'
USER = 'root'
KEY = os.path.expanduser('~/.ssh/paljagyeol_iwinv')
W = pathlib.Path('/workspace/work/paljagyeol/ko-30d-split-2026-12-27')
BASE = W / 'base' / 'live'
QA = W / 'qa'
DOCS = W / 'docs'
DOCS.mkdir(parents=True, exist_ok=True)

c = paramiko.SSHClient()
c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
c.connect(HOST, username=USER, pkey=paramiko.Ed25519Key.from_private_key_file(KEY),
          timeout=30, allow_agent=False, look_for_keys=False)


def sh(cmd):
    i, o, e = c.exec_command(cmd, timeout=120)
    return o.read().decode('utf-8', 'replace').strip(), e.read().decode('utf-8', 'replace').strip()


out = {}
out['server_date'] = sh('date "+%F %T %Z"')[0]
CM = '/opt/paljagyeol/checkout-server/checkout'
out['checkout_files'] = sh(f'cd /opt/paljagyeol/checkout-server && find checkout -type f -not -path "*__pycache__*" | sort')[0].splitlines()
out['checkout_md5'] = sh(f'cd /opt/paljagyeol/checkout-server && find checkout -type f -not -path "*__pycache__*" -print0 | sort -z | xargs -0 md5sum')[0]

sftp = c.open_sftp()
for rel in out['checkout_files']:
    dst = BASE / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    sftp.get('/opt/paljagyeol/checkout-server/' + rel, str(dst))
sftp.close()

# 스냅샷 파일 md5 재확인 (라이브 md5와 일치해야 함)
live_md5 = {}
for line in out['checkout_md5'].splitlines():
    h, p = line.split(None, 1)
    live_md5[p.strip()] = h
snap = {}
for rel in out['checkout_files']:
    d = BASE / rel
    snap[rel] = {'md5': hashlib.md5(d.read_bytes()).hexdigest(), 'bytes': d.stat().st_size}
out['snapshot_match_live'] = all(snap[r]['md5'] == live_md5.get(r) for r in out['checkout_files'])

# 라이브 관련 사실 (읽기 전용 · 비밀값 0)
out['env_selected'] = sh("grep -E '^(SITE_INDEX_PATH|SITE_ORIGIN|PUBLIC_BASE_URL|REPORT_RETENTION_DAYS|MAINTENANCE_INTERVAL_SECONDS|HOST|PORT|PORTONE_MODE)=' /etc/paljagyeol/checkout-server.env")[0]
out['env_site_index_ja_en'] = sh("grep -E 'SITE_INDEX_PATH_JA|SITE_INDEX_PATH_EN' /etc/paljagyeol/checkout-server.env || echo '(none)'")[0]
out['live_grep_first_delivered_at'] = sh(f"grep -rn 'first_delivered_at' {CM} || true")[0]
out['live_grep_gyeolje_wording'] = sh(f"grep -rn '결제일로부터' {CM} || true")[0]
out['live_grep_cheoeum_wording'] = sh(f"grep -rn '처음 받은 날부터' {CM} || true")[0]
out['live_nginx_site_conf_md5'] = sh('md5sum /etc/nginx/sites-available/paljagyeol')[0]
out['live_nginx_site_conf'] = sh('cat /etc/nginx/sites-available/paljagyeol')[0]
out['live_site_root_listing'] = sh('ls -la /var/www/paljagyeol/')[0]
out['live_pages_repo_listing'] = sh('ls -la /opt/paljagyeol/pages-repo/')[0]
out['live_site_index_md5'] = sh('md5sum /var/www/paljagyeol/index.html /opt/paljagyeol/pages-repo/index.html 2>/dev/null || true')[0]
out['live_site_has_ja_en_files'] = sh('ls /var/www/paljagyeol/ja /var/www/paljagyeol/en /var/www/paljagyeol/index.ja.html /var/www/paljagyeol/index.en.html 2>&1 || true')[0]
out['live_robots_txt'] = sh('cat /var/www/paljagyeol/robots.txt')[0]
out['live_sitemap_xml'] = sh('cat /var/www/paljagyeol/sitemap.xml')[0]
out['live_index_head'] = sh('head -c 2200 /var/www/paljagyeol/index.html')[0]
out['live_service'] = sh('systemctl is-active paljagyeol-checkout || true')[0]
out['snapshot'] = snap
(QA / 'live_snapshot.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
(DOCS / 'live_nginx_paljagyeol.conf.txt').write_text(out['live_nginx_site_conf'] + '\n', encoding='utf-8')
c.close()
print(json.dumps({k: (v if k not in ('checkout_files', 'checkout_md5', 'snapshot', 'live_nginx_site_conf', 'live_index_head', 'live_site_root_listing', 'live_pages_repo_listing') else '...') for k, v in out.items()}, ensure_ascii=False, indent=1))
print('files', len(out['checkout_files']), 'match', out['snapshot_match_live'])
