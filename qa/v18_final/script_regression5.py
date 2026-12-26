# -*- coding: utf-8 -*-
"""회귀 안전망 — 라이브 5주제 정상 선택형(상태 선택 + 기본 추천 질문 3개) 각 1부(19,800원) 렌더 + gate 8판.
라이브 무변경 — 사본(e2e/abdc = build/topic_maker_v2.v18.html)에서만."""
import json, pathlib, sys, subprocess, datetime
W = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
sys.path.insert(0, str(W / 'cs'))
sys.path.insert(0, str(W / 'scripts'))
from checkout import pdfgen, latpeed
from items_200 import PEOPLE

HTML = (W / 'build/topic_maker_v2.v18.html').resolve()
QA = W / 'qa_regression'; QA.mkdir(parents=True, exist_ok=True)
OUT = W / 'out' / 'regression'; OUT.mkdir(parents=True, exist_ok=True)
GATE = W / 'inputs' / 'gate.py'

LABELS = {'wealth': '직장에서 월급 받아요', 'relation': '가족 사이가 고민이에요', 'love': '연애 중이에요',
          'baby': '지금 임신 중이에요', 'work': '이직을 생각하고 있어요'}
STATE = {'baby': 'mid'}   # 20주차 기준

res = []
for topic in ['wealth', 'relation', 'love', 'baby', 'work']:
    P = PEOPLE[topic]
    qs = latpeed.SUGGESTED[topic][:3]
    label = LABELS[topic]
    birth = {'calendar': 'solar', 'y': P['y'], 'm': P['m'], 'd': P['d'], 'time': P['time'], 'unknownTime': False,
             'leap': False, 'city': P['city'], 'gender': P['gender']}
    kind = 'topic_19800'
    order = {'payment_id': f'reg5-{topic}', 'product_id': kind, 'topic': topic, 'customer_name': P['name'],
             'birth_json': json.dumps(birth, ensure_ascii=False), 'questions_json': json.dumps(qs, ensure_ascii=False),
             'status_label': label, '_pdf_kind': kind, '_topic_maker_path': str(HTML), 'week': 20}
    pdf = QA / f'reg5_{topic}_19800.pdf'
    rec = {'topic': topic, 'questions': qs, 'label': label}
    try:
        r = pdfgen.render_topic(order, pdf)
        gd = r.get('deep_guard') or {}
        rec.update({'ok': True, 'pages': r.get('pages'), 'expected': r.get('expected_pages'), 'over': gd.get('over'),
                    'page_errors': (r.get('page_errors') or [])[:2]})
        (QA / f'reg5_{topic}_graph.json').write_text(json.dumps(gd.get('gate_graph') or {}, ensure_ascii=False), encoding='utf-8')
    except Exception as e:
        rec.update({'ok': False, 'error': f'{type(e).__name__}: {e}'[:600]})
    print(topic, 'render', rec.get('ok'), rec.get('pages'), rec.get('expected'), rec.get('error', ''))
    # gate
    if rec.get('ok'):
        y, m, d = map(int, datetime.date.today().isoformat().split('-'))
        age = y - P['y'] - (1 if (P['m'], P['d']) > (m, d) else 0)
        cmd = [sys.executable, str(GATE), '--date', datetime.date.today().isoformat(), '--sex', 'm' if P['gender'] == 'male' else 'f',
               '--age', str(age), '--asks', '3', '--graph', str(QA / f'reg5_{topic}_graph.json'), '--expect', str(rec['expected']),
               '--json', str(QA / f'reg5_{topic}_gate.json'), str(pdf)]
        if topic == 'love': cmd += ['--partner', 'm']
        if topic == 'baby': cmd += ['--state', 'mid']
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        try: bad = json.loads((QA / f'reg5_{topic}_gate.json').read_text()).get(str(pdf), [])
        except Exception: bad = None
        rec.update({'gate_exit': p.returncode, 'gate_bad': bad})
        print('   gate', p.returncode, (bad or [])[:3])
    res.append(rec)

(OUT / 'regression5.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
ok = sum(1 for r in res if r.get('ok'))
gp = sum(1 for r in res if r.get('gate_exit') == 0)
print('REGRESSION5 render ok', ok, '/5 · gate pass', gp, '/5')
