#!/usr/bin/env bash
# v33c 배포 전 백업 — /var/backups/paljagyeol/v33-20261231-<TS>/
set -euo pipefail
TS=$(date +%Y%m%d-%H%M%S)
BK=/var/backups/paljagyeol/v33-20261231-$TS
mkdir -p "$BK"
chmod 700 "$BK"
cp -a /var/www/paljagyeol/index.html "$BK/index.html"
cp -a /var/www/paljagyeol/privacy.html "$BK/privacy.html"
cp -a /opt/paljagyeol/pages-repo "$BK/pages-repo"
cp -a /opt/paljagyeol/checkout-server "$BK/checkout-server"
cp -a /etc/paljagyeol/checkout-server.env "$BK/checkout-server.env"
(
  cd "$BK"
  md5sum index.html privacy.html checkout-server.env \
    checkout-server/checkout/app.py checkout-server/checkout/config.py \
    checkout-server/checkout/kakao_schema.py checkout-server/checkout/latpeed.py \
    pages-repo/index.html pages-repo/privacy.html > MD5SUMS
)
echo "BACKUP_DIR=$BK"
cat "$BK/MD5SUMS"
echo "--- ls"
ls -la "$BK"
du -sh "$BK"
