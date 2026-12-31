#!/usr/bin/env bash
# v33 KAKAO20 쿠폰 — 라이브 배포 스크립트 (준비만 함 · 이 태스크에서 실행 금지!)
#   ① checkout-server 패치(서버 먼저) → COUPON_20_ENABLED=1 env → 재시작 → /api/kakao/coupon 확인
#   ② 그 다음에 화면(v33c index.html) · privacy v33b 교체
# 사용법(실행은 별도 지시 때):  bash deploy_v33.sh /path/to/v33-gates-2026-12-31
set -euo pipefail
SRC="${1:?usage: deploy_v33.sh <v33-gates-2026-12-31 dir>}"
PATCH="$SRC/isolated/checkout-server-patched/checkout"
LIVE=/opt/paljagyeol/checkout-server/checkout
BK=/var/backups/paljagyeol/v33-$(date +%Y%m%d-%H%M%S)
ENVF=/etc/paljagyeol/checkout-server.env
WEB=/var/www/paljagyeol
PAGES=/opt/paljagyeol/pages-repo

test -f "$PATCH/coupon_api.py" || { echo "coupon_api.py 없음"; exit 1; }
mkdir -p "$BK"
cp -a "$LIVE/app.py" "$LIVE/config.py" "$LIVE/kakao_schema.py" "$LIVE/latpeed.py" "$BK"/
cp -a "$WEB/index.html" "$BK/index.live.html"; cp -a "$WEB/privacy.html" "$BK/privacy.live.html"
cp -a "$ENVF" "$BK/checkout-server.env.bak"

# ① 결제 서버 먼저
install -m 0640 -o root -g paljagyeol "$PATCH/coupon_api.py" "$LIVE/coupon_api.py"
install -m 0640 -o root -g paljagyeol "$PATCH/app.py" "$LIVE/app.py"
install -m 0640 -o root -g paljagyeol "$PATCH/config.py" "$LIVE/config.py"
install -m 0640 -o root -g paljagyeol "$PATCH/kakao_schema.py" "$LIVE/kakao_schema.py"
install -m 0640 -o root -g paljagyeol "$PATCH/latpeed.py" "$LIVE/latpeed.py"
grep -q '^COUPON_20_ENABLED=' "$ENVF" || echo 'COUPON_20_ENABLED=1' >> "$ENVF"
# 화면(v33c) 먼저 켜지지 않도록 서버 재시작 → 상태 확인
systemctl restart paljagyeol-checkout
sleep 3
curl -fsS https://api.paljagyeol.com/healthz
echo
curl -fsS https://api.paljagyeol.com/api/kakao/coupon; echo

# ② 확인 뒤 화면 교체 (주석 해제는 별도 확인 후)
install -m 0644 "$SRC/src/v33c/index.html" "$WEB/index.html"
install -m 0644 "$SRC/privacy.patched_v33b.html" "$WEB/privacy.html"
[ -d "$PAGES" ] && install -m 0644 "$SRC/src/v33c/index.html" "$PAGES/index.html"
echo "v33 server+화면 배포 완료 · 백업 $BK"
