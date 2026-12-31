#!/usr/bin/env bash
# v33c 롤백 — 백업에서 checkout-server 4파일 + env + (교체됐다면) 프런트까지 복원 후 재시작
set -euo pipefail
BK="${1:?usage: rollback_v33c.sh <backup dir>}"
LIVE=/opt/paljagyeol/checkout-server/checkout
WEB=/var/www/paljagyeol
PAGES=/opt/paljagyeol/pages-repo
ENVF=/etc/paljagyeol/checkout-server.env

for f in app.py config.py kakao_schema.py latpeed.py; do
  install -o root -g paljagyeol -m 0640 "$BK/checkout-server/checkout/$f" "$LIVE/.$f.v33rb"
  mv -f "$LIVE/.$f.v33rb" "$LIVE/$f"
done
rm -f "$LIVE/coupon_api.py"
install -o root -g paljagyeol -m 0640 "$BK/checkout-server.env" "$ENVF"

if [ -f "$BK/index.html" ]; then
  install -o root -g www-data -m 644 "$BK/index.html" "$WEB/.index.html.v33rb"
  mv -f "$WEB/.index.html.v33rb" "$WEB/index.html"
fi
if [ -f "$BK/privacy.html" ]; then
  install -o root -g www-data -m 644 "$BK/privacy.html" "$WEB/.privacy.html.v33rb"
  mv -f "$WEB/.privacy.html.v33rb" "$WEB/privacy.html"
fi
if [ -f "$BK/pages-repo/index.html" ]; then
  install -o root -g root -m 644 "$BK/pages-repo/index.html" "$PAGES/.index.html.v33rb"
  mv -f "$PAGES/.index.html.v33rb" "$PAGES/index.html"
fi
if [ -f "$BK/pages-repo/privacy.html" ]; then
  install -o root -g www-data -m 644 "$BK/pages-repo/privacy.html" "$PAGES/.privacy.html.v33rb"
  mv -f "$PAGES/.privacy.html.v33rb" "$PAGES/privacy.html"
fi

systemctl restart paljagyeol-checkout
sleep 4
systemctl is-active paljagyeol-checkout
md5sum "$LIVE/app.py" "$LIVE/config.py" "$LIVE/kakao_schema.py" "$LIVE/latpeed.py" "$WEB/index.html" "$WEB/privacy.html" || true
ls -la "$LIVE/coupon_api.py" 2>&1 || true
echo "ROLLBACK_DONE $BK"
