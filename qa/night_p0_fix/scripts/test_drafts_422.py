# -*- coding: utf-8 -*-
"""POST /api/drafts v4 통합 시험 — 라이브 app.py(무변경 39418ff9) + patched/latpeed.py(v4) Flask test_client.

· 임시 DB(CHECKOUT_DATA_DIR=/tmp/pj_night_appdata)만 사용 — 라이브 DB·파일 무변경.
· 422 로 거르는 경우 draft_codes 행이 생기지 않는지(돈 받기 전)까지 확인한다.
"""
import json
import os
import pathlib
import shutil
import sys

W = pathlib.Path('/workspace/work/paljagyeol/night-p0-fix-v2-2026-12-26')
DATA = '/tmp/pj_night_appdata'
shutil.rmtree(DATA, ignore_errors=True)
os.environ['CHECKOUT_DATA_DIR'] = DATA
sys.path.insert(0, str(W / 'tests/pkg_v4'))

from checkout import app as appmod  # noqa
from checkout import db  # noqa

app = appmod.create_app()
app.config['TESTING'] = True
c = app.test_client()


def count_drafts():
    import sqlite3
    con = sqlite3.connect(db.db_path(), timeout=30)
    try:
        return con.execute('select count(*) from draft_codes').fetchone()[0]
    finally:
        con.close()


def body(topic='baby', **kw):
    d = {'productId': 'topic_9900' if topic == 'work' else 'topic_19800', 'topic': topic,
         'name': '검증', 'birth': {'y': 1995, 'm': 5, 'd': 15}, 'lunar': False, 'leap': False,
         'time': '13:50', 'unknownTime': False, 'city': '서울', 'gender': 'female',
         'worries': ['아이 소식이 언제쯤 올까요']}
    d.update(kw)
    return d


CASES = [
    ('baby 상태 미선택', body('baby', babyStatus=None, statusLabel=''), 422, 'BABY_STATUS_MISSING'),
    ('baby 출산 무서워서 미뤄요', body('baby', babyStatus='출산이 무서워서 미뤄요', statusLabel='기타 · 출산이 무서워서 미뤄요'), 422, 'BABY_STATUS_UNRECOGNIZED'),
    ('baby 임신이 안 돼요', body('baby', babyStatus='임신이 안 돼요', statusLabel='기타 · 임신이 안 돼요'), 422, 'BABY_STATUS_UNRECOGNIZED'),
    ('baby 유산', body('baby', babyStatus='임신했다가 유산했어요', statusLabel='기타 · 임신했다가 유산했어요'), 422, 'BABY_STATUS_HOLD_LOSS'),
    ('baby 출산', body('baby', babyStatus='출산했어요', statusLabel='기타 · 출산했어요'), 422, 'BABY_STATUS_HOLD_BIRTH'),
    ('love 기타 미인식', body('love', statusLabel='기타 · 그냥 궁금해서요'), 422, 'LOVE_STATUS_UNRECOGNIZED'),
    ('work 상태 미선택', body('work', statusLabel=None), 422, 'WORK_STATUS_MISSING'),
    ('work 기타 미인식', body('work', statusLabel='기타 · 그냥 궁금해서요'), 422, 'WORK_STATUS_UNRECOGNIZED'),
    ('wealth 기타 미인식', body('wealth', statusLabel='기타 · 그냥 궁금해서요'), 422, 'WEALTH_STATUS_UNRECOGNIZED'),
    ('relation 기타 미인식', body('relation', statusLabel='기타 · 그냥 궁금해서요'), 422, 'RELATION_STATUS_UNRECOGNIZED'),
    ('baby 임신 준비 3주째예요', body('baby', babyStatus='임신 준비 3주째예요', statusLabel='기타 · 임신 준비 3주째예요'), 200, None),
    ('baby 자연 기다림', body('baby', babyStatus='자연 기다림', statusLabel='자연 기다림'), 200, None),
    ('baby 임신 중', body('baby', babyStatus='임신 중', statusLabel='임신 중'), 200, None),
    ('love 기타 인식', body('love', statusLabel='기타 · 헤어질까 고민이에요'), 200, None),
    ('love 상태 미선택(안 골라도 돼요)', body('love', statusLabel=None), 200, None),
    ('love 상태 결혼 앞(v2 신규 칩)', body('love', statusLabel='결혼 앞'), 200, None),
    ('work 기타 인식', body('work', statusLabel='기타 · 육아휴직 중'), 200, None),
    ('wealth 상태 미선택(안 골라도 돼요)', body('wealth', statusLabel=None), 200, None),
    ('relation 기타 인식', body('relation', statusLabel='기타 · 가족이랑 자꾸 부딪혀요'), 200, None),
    ('newyear', {'productId': 'newyear_990', 'topic': 'newyear', 'name': '검증', 'birth': {'y': 1995, 'm': 5, 'd': 15},
                 'lunar': False, 'leap': False, 'time': None, 'unknownTime': True, 'city': '서울', 'gender': 'female', 'worries': []}, 200, None),
]

rows = []
fails = []
before = count_drafts()
rejected = 0
accepted = 0
for name, b, want_status, want_code in CASES:
    n0 = count_drafts()
    r = c.post('/api/drafts', json=b)
    j = r.get_json() or {}
    n1 = count_drafts()
    ok = (r.status_code == want_status)
    code = (j.get('error') or {}).get('code')
    msg = (j.get('error') or {}).get('message')
    if want_code is None:
        ok = ok and isinstance(j.get('code'), str) and len(j.get('code')) == 8
        accepted += 1
    else:
        ok = ok and code == want_code and bool(msg) and ('지금 상황에 가까운 것을 하나만 골라 주세요' in msg)
        ok = ok and (n1 == n0)   # 422 는 draft_codes 행 0 (돈 받기 전에 거름)
        rejected += 1
    rows.append({'case': name, 'status': r.status_code, 'code': code, 'message': msg,
                 'drafts_before': n0, 'drafts_after': n1, 'ok': ok})
    if not ok:
        fails.append(rows[-1])

out = {'total': len(CASES), 'passed': len(CASES) - len(fails), 'failed': len(fails),
       'rejected_422': rejected, 'accepted_200': accepted, 'drafts_before': before, 'rows': rows, 'fails': fails}
(W / 'out/drafts_422_results.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('TOTAL', len(CASES), 'PASS', len(CASES) - len(fails), 'FAIL', len(fails))
for r in rows:
    print(('OK  ' if r['ok'] else 'FAIL'), r['case'], '→', r['status'], r['code'] or '', (r['message'] or '')[:60], f"drafts {r['drafts_before']}→{r['drafts_after']}")
sys.exit(0 if not fails else 1)
