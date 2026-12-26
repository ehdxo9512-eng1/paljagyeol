# -*- coding: utf-8 -*-
"""unified_v27 150부 gate.py 8판 (ac2205d9) 전수 검사.

- gate : unified-v27-2026-12-26/inputs/gate.py (md5 ac2205d981023b66c1b43bd8123b16d6 · 클로드 첨부 그대로)
- each : --date 2026-12-26 --sex --age --asks --graph out/graph/{name}.json --json
         + work/wealth/relation/love → --expect rec['expected'] (love 는 --partner)
         + baby → --state early|mid|wait|care (--expect 없음 · gate 8판 BABY 표)
- out/gate/{name}.json · out/gate_summary.json
usage: python3 unified_v27_gate.py [workers]
"""
import json, pathlib, subprocess, sys, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/unified-v27-2026-12-26')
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
           '--asks', str(rec['asks']), '--graph', str(graph), '--json', str(jf)]
    if rec['topic'] == 'baby':
        cmd += ['--state', rec['state']]
    else:
        cmd += ['--expect', str(rec.get('expected'))]
        if rec['topic'] == 'love':
            cmd += ['--partner', rec.get('partner') or 'm']
    cmd += [str(pdf)]
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    try:
        bad = json.loads(jf.read_text(encoding='utf-8')).get(str(pdf), [])
    except Exception:
        bad = None
    verdict = 'PASS' if p.returncode == 0 else ('STOP' if p.returncode == 2 else 'FAIL')
    res = {'name': name, 'topic': rec['topic'], 'person': rec.get('person'), 'tier': rec['tier'],
           'site_label': rec.get('site_label'), 'canon': rec.get('canon'), 'state': rec.get('state'),
           'pages': rec.get('pages'), 'expected': rec.get('expected'),
           'sex': rec.get('sex'), 'age': rec.get('age'), 'asks': rec.get('asks'),
           'exit': p.returncode, 'n_bad': (len(bad) if bad is not None else None), 'bad': bad,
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
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    files = sorted(REC.glob('*.json'))
    print('UNIFIED-V27 GATE v8', len(files), 'books · workers', workers, flush=True)
    res = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for fut in as_completed([ex.submit(run_one, f) for f in files]):
            r = fut.result(); res.append(r)
            print(f"{r['verdict']} {r['name']} {r['person']} {r.get('site_label')} {r['tier']} pg={r['pages']}/exp={r['expected']} "
                  f"exit={r['exit']} bad={r['n_bad']} kinds={r['kinds']} secs={r['secs']}", flush=True)
    vc = Counter(r['verdict'] for r in res)
    kc = Counter(k for r in res for k in r['kinds'])
    tc = Counter(r['topic'] for r in res)
    tv = Counter((r['topic'], r['verdict']) for r in res)
    summ = {
        'gate': {'file': GATE.name, 'md5': 'ac2205d981023b66c1b43bd8123b16d6'},
        'books': len(res), 'by_topic': dict(tc), 'by_topic_verdict': {f'{k[0]}:{k[1]}': v for k, v in tv.items()},
        'verdict': dict(vc), 'rule_counts_books': dict(kc),
        'total_bad_rows': sum(r['n_bad'] or 0 for r in res),
        'pass_list': sorted(r['name'] for r in res if r['verdict'] == 'PASS'),
        'fail_list': sorted(r['name'] for r in res if r['verdict'] != 'PASS'),
        'fails': {r['name']: r['bad'] for r in res if r['verdict'] != 'PASS'},
    }
    (W / 'out/gate_summary.json').write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding='utf-8')
    print('SUMMARY', json.dumps({k: v for k, v in summ.items() if k not in ('pass_list',)}, ensure_ascii=False)[:2500], flush=True)


if __name__ == '__main__':
    main()
