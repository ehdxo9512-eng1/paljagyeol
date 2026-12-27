#!/usr/bin/env bash
# 2026-12-28 묶음 배포 롤백 — pre-batch-20261228 백업 복원 + 서비스 재시작. checkout.db 데이터는 건드리지 않는다(새 first_delivered_at 컬럼은 구 코드가 무시).
set -euo pipefail
BK="/var/backups/paljagyeol/pre-batch-20261228"
echo "[rollback] start $(date '+%F %T %Z')"
restore(){ rel="$1"; src="$BK/files$rel"; [ -s "$src" ] || { echo "[rollback] missing $src" >&2; exit 1; }; cp -a "$src" "$rel"; echo "[rollback] restored $rel $(md5sum "$rel" | cut -d' ' -f1)"; }
restore "/var/www/paljagyeol/index.html"
restore "/var/www/paljagyeol/refund.html"
restore "/var/www/paljagyeol/terms.html"
restore "/var/www/paljagyeol/done.html"
restore "/opt/paljagyeol/pages-repo/index.html"
restore "/opt/paljagyeol/pages-repo/refund.html"
restore "/opt/paljagyeol/pages-repo/done.html"
restore "/opt/paljagyeol/checkout-server/checkout/app.py"
restore "/opt/paljagyeol/checkout-server/checkout/db.py"
restore "/opt/paljagyeol/checkout-server/checkout/delivery.py"
restore "/opt/paljagyeol/checkout-server/checkout/library_api.py"
restore "/opt/paljagyeol/checkout-server/checkout/maintenance.py"
restore "/opt/paljagyeol/checkout-server/checkout/templates/report.html"
restore "/opt/paljagyeol/checkout-server/checkout/templates/report_expired.html"
restore "/opt/paljagyeol/checkout-server/checkout/templates/screen.html"
restore "/opt/paljagyeol/checkout-server/checkout/templates/newyear_report.html"
restore "/opt/paljagyeol/checkout-server/checkout/templates/newyear_screen.html"
restore "/opt/paljagyeol/checkout-server/static/checkout.html"
systemctl restart paljagyeol-checkout
sleep 2
systemctl is-active paljagyeol-checkout
echo "[rollback] done $(date '+%F %T %Z')"
