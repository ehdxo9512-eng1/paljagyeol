#!/usr/bin/env bash
# v33c 1단계 — checkout-server 5파일 원자적 교체 + env(COUPON_20_ENABLED=1 · FREE_TRIAL_ENABLED=0) + restart
set -euo pipefail
STG=/root/v33c-deploy-20261231/staged
LIVE=/opt/paljagyeol/checkout-server/checkout
ENVF=/etc/paljagyeol/checkout-server.env

for f in coupon_api.py app.py config.py kakao_schema.py latpeed.py; do
  install -o root -g paljagyeol -m 0640 "$STG/$f" "$LIVE/.$f.v33tmp"
  mv -f "$LIVE/.$f.v33tmp" "$LIVE/$f"
done
echo "FILES_SWAPPED_AT $(date '+%F %T %Z')"

python3 - <<'PY'
import re
p = '/etc/paljagyeol/checkout-server.env'
s = open(p, encoding='utf-8').read()
s2 = re.sub(r'(?m)^FREE_TRIAL_ENABLED=1[ \t]*$', 'FREE_TRIAL_ENABLED=0', s)
if s2 == s and not re.search(r'(?m)^FREE_TRIAL_ENABLED=0[ \t]*$', s2):
    raise SystemExit('FREE_TRIAL_ENABLED line not found')
if re.search(r'(?m)^COUPON_20_ENABLED=', s2):
    s2 = re.sub(r'(?m)^COUPON_20_ENABLED=.*$', 'COUPON_20_ENABLED=1', s2)
else:
    if not s2.endswith('\n'):
        s2 += '\n'
    s2 += '\n# 2026-12-31 v33c 카카오 로그인 20% 할인 쿠폰 KAKAO20 (0=꺼짐 · 1=켜짐)\nCOUPON_20_ENABLED=1\n'
open('/etc/paljagyeol/.checkout-server.env.v33tmp', 'w', encoding='utf-8').write(s2)
PY
chown root:paljagyeol /etc/paljagyeol/.checkout-server.env.v33tmp
chmod 640 /etc/paljagyeol/.checkout-server.env.v33tmp
mv -f /etc/paljagyeol/.checkout-server.env.v33tmp "$ENVF"
echo "ENV_UPDATED_AT $(date '+%F %T %Z')"
grep -E '^(FREE_TRIAL_ENABLED|COUPON_20_ENABLED)=' "$ENVF"

systemctl restart paljagyeol-checkout
echo "RESTART_ISSUED_AT $(date '+%F %T %Z')"
READY=0
for i in $(seq 1 30); do
  if systemctl is-active --quiet paljagyeol-checkout && curl -fsS -m 3 http://<LOOPBACK>:8787/healthz >/dev/null 2>&1; then
    echo "SERVICE_READY_AT $(date '+%F %T %Z') after ${i}s"
    READY=1
    break
  fi
  sleep 1
done
if [ "$READY" != "1" ]; then
  echo "SERVICE_NOT_READY"
  systemctl status paljagyeol-checkout --no-pager -l | tail -20 || true
  exit 3
fi
systemctl is-active paljagyeol-checkout
systemctl show paljagyeol-checkout -p MainPID -p ActiveEnterTimestamp -p NRestarts
curl -fsS -m 5 http://<LOOPBACK>:8787/healthz; echo
md5sum "$LIVE/coupon_api.py" "$LIVE/app.py" "$LIVE/config.py" "$LIVE/kakao_schema.py" "$LIVE/latpeed.py"
stat -c '%s %a %U:%G %n' "$LIVE/coupon_api.py" "$LIVE/app.py" "$LIVE/config.py" "$LIVE/kakao_schema.py" "$LIVE/latpeed.py"
ls -la "$LIVE" | grep -E 'v33tmp' || echo "NO_TMP_LEFT"
echo "STAGE1_DONE"
