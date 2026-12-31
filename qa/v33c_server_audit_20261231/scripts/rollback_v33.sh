#!/usr/bin/env bash
# v33 되돌리기 — deploy_v33.sh 가 만든 백업에서 복원 (준비만 함 · 실행 금지)
# 사용법: bash rollback_v33.sh /var/backups/paljagyeol/v33-YYYYmmdd-HHMMSS
set -euo pipefail
BK="${1:?usage: rollback_v33.sh <backup dir>}"
LIVE=/opt/paljagyeol/checkout-server/checkout
WEB=/var/www/paljagyeol
PAGES=/opt/paljagyeol/pages-repo
ENVF=/etc/paljagyeol/checkout-server.env
cp -a "$BK/app.py" "$BK/config.py" "$BK/kakao_schema.py" "$BK/latpeed.py" "$LIVE"/
rm -f "$LIVE/coupon_api.py"
cp -a "$BK/index.live.html" "$WEB/index.html"
cp -a "$BK/privacy.live.html" "$WEB/privacy.html"
[ -d "$PAGES" ] && cp -a "$BK/index.live.html" "$PAGES/index.html"
sed -i '/^COUPON_20_ENABLED=/d' "$ENVF"
systemctl restart paljagyeol-checkout
sleep 3
curl -fsS https://api.paljagyeol.com/healthz; echo
echo "v33 롤백 완료 ($BK)"
