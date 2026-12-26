# -*- coding: utf-8 -*-
"""v19 실PDF — nl20 · b07(유산한 뒤 다시 해도 될까요) · nb47 × 2가격(19,800/9,900) + 회귀 5주제 각 1부.
usage: python3 render_v18.py [--only=nl20_19800,...] [--workers=2]
"""
import json, pathlib, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/v20-loss-care-2026-12-27')
sys.path.insert(0, str(W / 'cs'))
from checkout import pdfgen, latpeed  # noqa
import fitz  # noqa
sys.path.insert(0, str(W / 'scripts'))
from items_200 import ITEMS as I200, PEOPLE as P200
from items_300 import ITEMS as I300, PEOPLE as P300

HTML = (W / 'build' / 'topic_maker_v2.v20.html').resolve()
QA = W / 'qa' / 'pdf'; REC = W / 'out' / 'rec'; GRP = W / 'out' / 'graph'
for d in (QA, REC, GRP): d.mkdir(parents=True, exist_ok=True)

ALL = {}
for it in I200: ALL[it['id']] = (it, P200, 'dom200')
for it in I300: ALL[it['id']] = (it, P300, 'dom300')
IDS = ['b07', 'nb47', 'nl20', 'nl21', 'nl22', 'nl23', 'nl24']
WORKERS = 2; ONLY = None
for a in sys.argv[1:]:
    if a.startswith('--workers='): WORKERS = int(a.split('=', 1)[1])
    if a.startswith('--only='): ONLY = set(a.split('=', 1)[1].split(','))


def age_of(P, date='2026-12-27'):
    y, m, d = map(int, date.split('-'))
    a = y - P['y']
    if (P['m'], P['d']) > (m, d): a -= 1
    return a


def nz(s): return ''.join(ch for ch in (s or '') if not ch.isspace())


def extract_answer(fn, sentence):
    doc = fitz.open(str(fn)); pages = [pg.get_text() for pg in doc]
    key = nz(sentence)[:22]
    hits = [i for i, t in enumerate(pages) if key in nz(t) and ('첫 번째 고민' in t or '내 질문 1' in t)] or \
           [i for i, t in enumerate(pages) if key in nz(t) and '목차' not in t[:40]]
    out = {'n_pages': len(pages), 'answer_pages': [h + 1 for h in hits]}
    if hits:
        out['answer_page_no'] = hits[0] + 1; out['answer_text'] = pages[hits[0]].strip()
    doc.close(); return out


def state_for(label, week):
    if label == '지금 임신 중이에요': return 'early' if (week or 20) <= 12 else 'mid'
    if label == '시험관이나 인공수정을 준비해요': return 'care'
    return 'wait'


def job(args):
    iid, tier = args
    it, PEOPLE, domdir = ALL[iid]
    topic, sentence = it['topic'], it['sentence']; P = PEOPLE[topic]
    name = f'{iid}_{tier}_v20'; pdf = QA / (name + '.pdf'); recf = REC / f'{iid}_{tier}.json'
    dom = json.loads((W / 'out' / domdir / f'{iid}.json').read_text(encoding='utf-8'))
    label = dom.get('sta_label')
    birth = {'calendar': 'solar', 'y': P['y'], 'm': P['m'], 'd': P['d'], 'time': P['time'],
             'unknownTime': False, 'leap': False, 'city': P['city'], 'gender': P['gender']}
    kind = 'topic_19800' if tier == '19800' else 'topic_9900'
    qs = latpeed._questions_for(topic, kind, [sentence])
    order = {'payment_id': f'v20-{iid}-{tier}', 'product_id': kind, 'topic': topic, 'customer_name': P['name'],
             'birth_json': json.dumps(birth, ensure_ascii=False), 'questions_json': json.dumps(qs, ensure_ascii=False),
             'status_label': label, '_pdf_kind': kind, '_topic_maker_path': str(HTML)}
    if it.get('week'): order['week'] = it['week']
    state = state_for(label, it.get('week')) if topic == 'baby' else None
    rec = {'name': name, 'iid': iid, 'topic': topic, 'tier': tier, 'person': P['name'], 'sentence': sentence,
           'status_label': label, 'week': it.get('week'), 'state': state, 'questions': qs,
           'sex': 'm' if P['gender'] == 'male' else 'f', 'age': age_of(P), 'partner': ('m' if topic == 'love' else None),
           'asks': len(qs), 'html': str(HTML)}
    t0 = time.time()
    try:
        r = pdfgen.render_topic(order, pdf)
        gd = r.get('deep_guard') or {}; gg = gd.get('gate_graph') or {}
        (GRP / (name + '.json')).write_text(json.dumps(gg, ensure_ascii=False), encoding='utf-8')
        rec.update({'ok': True, 'pages': r.get('pages'), 'expected': r.get('expected_pages'), 'dom_pages': r.get('dom_pages'),
                    'secs': round(time.time() - t0, 1), 'over': gd.get('over'), 'guard_mode': r.get('guard_mode'),
                    'page_errors': (r.get('page_errors') or [])[:3],
                    'console_errors': [c for c in (r.get('console_errors') or []) if 'Failed to load resource' not in c][:3],
                    'trimmed': r.get('trimmed'), 'graph_keys': sorted(gg.keys())})
        rec.update(extract_answer(pdf, sentence))
    except Exception as e:
        rec.update({'ok': False, 'error': f'{type(e).__name__}: {e}'[:1200], 'secs': round(time.time() - t0, 1)})
    recf.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
    return rec


def main():
    jobs = [(i, t) for i in IDS for t in ['19800', '9900'] if not ONLY or f'{i}_{t}' in ONLY]
    print(f'RENDER v20 html={HTML.name} jobs={len(jobs)}', flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = [ex.submit(job, j) for j in jobs]
        for k, f in enumerate(as_completed(futs), 1):
            r = f.result()
            print(f"[{k}/{len(jobs)}] {'OK' if r.get('ok') else 'ERR'} {r['name']} pages={r.get('pages')}/{r.get('expected')} secs={r.get('secs')} err={(r.get('error') or '')[:160]}", flush=True)
    print('RENDER DONE', flush=True)


if __name__ == '__main__':
    main()
