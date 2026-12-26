# -*- coding: utf-8 -*-
"""연애(love) v29 33부 gate.py 8판 (ac2205d9) 전수 검사.

- gate : inputs/gate.py (md5 ac2205d981023b66c1b43bd8123b16d6 · 클로드 첨부 그대로)
- each : --date 2026-12-26 --sex --age --asks --graph out/graph/{name}.json --json
         --expect rec['expected'] --partner rec['partner']
usage: python3 gate_love_p0.py [workers]
"""
import json, pathlib, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/love-v29r2-2026-12-26')
GATE = W / 'inputs/gate.py'
REC, PDF, GRP, OUTG = W / 'out/rec', W / 'out/pdf', W / 'out/graph', W / 'out/gate'
OUTG.mkdir(parents=True, exist_ok=True)


def run_one(rf):
    rec = json.loads(rf.read_text(encoding='utf-8'))
    name = rec['name']
    pdf = PDF / (name + '.pdf')
    graph = GRP / (name + '.json')
    jf = OUTG / (name + '.res.json')
    cmd = [sys.executable, str(GATE), '--date', '2026-12-26', '--sex', rec['sex'], '--age', str(rec['age']),
           '--asks', str(rec['asks']), '--graph', str(graph), '--expect', str(rec.get('expected')),
           '--partner', rec.get('partner') or 'm', '--json', str(jf), str(pdf)]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    try:
        bad = json.loads(jf.read_text(encoding='utf-8')).get(str(pdf), [])
    except Exception:
        bad = None
    verdict = 'PASS' if p.returncode == 0 else ('STOP' if p.returncode == 2 else 'FAIL')
    res = {'name': name, 'topic': 'love', 'state_idx': rec.get('state_idx'), 'person': rec.get('person'),
           'tier': rec['tier'], 'site_label': rec.get('site_label'), 'pages': rec.get('pages'),
           'expected': rec.get('expected'), 'sex': rec.get('sex'), 'age': rec.get('age'), 'asks': rec.get('asks'),
           'partner': rec.get('partner'), 'exit': p.returncode,
           'n_bad': (len(bad) if bad is not None else None), 'bad': bad,
           'kinds': sorted({b[1] for b in (bad or [])}), 'verdict': verdict,
           'stdout': p.stdout.strip()[-3000:], 'stderr': p.stderr.strip()[:300],
           'secs': round(time.time() - t0, 1)}
    (OUTG / (name + '.json')).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    try:
        jf.unlink()
    except Exception:
        pass
    return res


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    files = sorted(REC.glob('*.json'))
    print('LOVE v29 GATE v8', len(files), 'books · workers', workers, flush=True)
    res = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for fut in as_completed([ex.submit(run_one, f) for f in files]):
            r = fut.result(); res.append(r)
            print(f"{r['verdict']} {r['name']} {r['person']} {r.get('site_label')} {r['tier']} pg={r['pages']}/exp={r['expected']} "
                  f"exit={r['exit']} bad={r['n_bad']} kinds={r['kinds']} secs={r['secs']}", flush=True)
    vc = Counter(r['verdict'] for r in res)
    kc = Counter(k for r in res for k in r['kinds'])
    tc = Counter(r['tier'] for r in res)
    sc = Counter(r.get('site_label') for r in res)
    summ = {
        'gate': {'file': GATE.name, 'md5': 'ac2205d981023b66c1b43bd8123b16d6'},
        'html': {'file': 'topic_maker_v2.unified_v29r2.html', 'md5': 'f9339de9e709ef672f918da33443e1b7'},
        'books': len(res), 'by_tier': dict(tc), 'by_state': dict(sc),
        'verdict': dict(vc), 'rule_counts_books': dict(kc),
        'total_bad_rows': sum(r['n_bad'] or 0 for r in res),
        'pass_list': sorted(r['name'] for r in res if r['verdict'] == 'PASS'),
        'fail_list': sorted(r['name'] for r in res if r['verdict'] != 'PASS'),
        'fails': {r['name']: r['bad'] for r in res if r['verdict'] != 'PASS'},
    }
    (W / 'out/gate_summary.json').write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding='utf-8')
    print('SUMMARY', json.dumps({k: v for k, v in summ.items() if k not in ('pass_list',)}, ensure_ascii=False)[:3000], flush=True)


if __name__ == '__main__':
    main()
