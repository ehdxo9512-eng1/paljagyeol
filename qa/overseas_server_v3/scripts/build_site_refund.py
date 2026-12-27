# -*- coding: utf-8 -*-
"""out/site/refund.ja.html · refund.en.html 생성 — 환불 안내 정적 사본(페이지 저장소 배치용).

같은 템플릿(out/checkout/templates/refund.html)을 Flask 라우트 /refund?lang=ja|en 으로 렌더한 그대로 저장한다.
ko(refund.html)는 라이브 파일(base/refund.live.html)을 손대지 않고 그대로 복사해 둔다(회귀 0).
결과: qa/site_refund_manifest.json
"""
import hashlib
import json
import os
import pathlib
import sys
import tempfile

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
OUT = W / 'out'
SITE = OUT / 'site'
SITE.mkdir(parents=True, exist_ok=True)
TMP = pathlib.Path(tempfile.mkdtemp(prefix='ov2-refund-build-'))
os.environ.update({
    'CHECKOUT_DATA_DIR': str(TMP / 'data'),
    'CHECKOUT_BACKUP_DIR': str(TMP / 'backups'),
    'PUBLIC_BASE_URL': 'https://api.paljagyeol.com',
    'ENABLE_MOCK_CHECKOUT_UI': 'false',
    'SITE_INDEX_PATH': str(W / 'build' / 'index.live_a03f802e.html'),
})
sys.path.insert(0, str(OUT))
from checkout import app as appmod  # noqa: E402

app = appmod.create_app()
c = app.test_client()
man = {}
live = (W / 'base' / 'refund.live.html').read_bytes()
(SITE / 'refund.html').write_bytes(live)
man['ko'] = {'file': 'out/site/refund.html', 'md5': hashlib.md5(live).hexdigest(), 'bytes': len(live),
             'same_as_live': True}
for lg in ('ja', 'en'):
    r = c.get('/refund?lang=' + lg)
    body = r.get_data()
    assert r.status_code == 200, (lg, r.status_code)
    (SITE / f'refund.{lg}.html').write_bytes(body)
    man[lg] = {'file': f'out/site/refund.{lg}.html', 'md5': hashlib.md5(body).hexdigest(), 'bytes': len(body)}
    print(lg, r.status_code, len(body), man[lg]['md5'])
QA = W / 'qa'; QA.mkdir(exist_ok=True)
(QA / 'site_refund_manifest.json').write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(man, ensure_ascii=False))
