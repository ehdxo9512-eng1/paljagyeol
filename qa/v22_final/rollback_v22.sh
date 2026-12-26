#!/bin/sh
# v22 롤백 원클릭 — 배포 때 만든 백업 /var/backups/paljagyeol/pre-v22-20261227/ 에서 라이브 4파일을 되돌린다.
# (지금은 초안만 — 라이브 무변경. 실행은 배포 후 문제가 있을 때 담당자가 실행한다)
set -e
B=/var/backups/paljagyeol/pre-v22-20261227
SC=/opt/paljagyeol/checkout-server
cp -p $B/topic_maker_v2.html /opt/paljagyeol/topic_maker_v2.html
cp -p $B/latpeed.py $SC/checkout/latpeed.py
cp -p $B/pdfgen.py $SC/checkout/pdfgen.py
cp -p $B/www-index.html /var/www/paljagyeol/index.html
cp -p $B/pages-repo-index.html /opt/paljagyeol/pages-repo/index.html
systemctl restart paljagyeol-checkout
sleep 3
systemctl is-active paljagyeol-checkout
# 기대 md5 (배포 전 롤백 지점): topic_maker f9339de9e709ef672f918da33443e1b7 · latpeed b96f8483d848dac6a12effd4a57a6ccb
#                              pdfgen f60982ffffb21ead30ad1899cec07e07 · index a03f802ea66ab59f02abb7bdccf7c2d3
md5sum /opt/paljagyeol/topic_maker_v2.html $SC/checkout/latpeed.py $SC/checkout/pdfgen.py /var/www/paljagyeol/index.html /opt/paljagyeol/pages-repo/index.html
curl -s -o /dev/null -w "internal=%{http_code}\n" http://127.0.0.1:8787/healthz
