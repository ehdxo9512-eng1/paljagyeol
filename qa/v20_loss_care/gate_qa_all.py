# -*- coding: utf-8 -*-
"""gate.py 8판(ac2205d9) — 200문장 대표 30문장 × 2가격 = 60부 검사."""
import json, pathlib, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/v20-loss-care-2026-12-27')
GATE = W / 'inputs' / 'gate.py'
QA = W / 'qa' / 'pdf'
REC = W / 'out' / 'rec'
GRP = W / 'out' / 'graph'
OUTG = W / 'out' / 'gate'
OUTG.mkdir(parents=True, exist_ok=True)


def run_one(rf):
    rec = json.loads(rf.read_text(encoding='utf-8'))
    if not rec.get('ok'):
        return {'name': rec['name'], 'iid': rec['iid'], 'topic': rec['topic'], 'tier': rec['tier'],
                'verdict': 'ERR', 'exit': None, 'n_bad': None, 'bad': [], 'error': rec.get('error')}
    name = rec['name']
    pdf = QA / (name + '.pdf')
    # gate.py 는 파일 이름에서 주제_가격(baby_19800 등)을 읽는다 → 주제를 넣은 하드링크 이름으로 검사
    gdir = W / 'out' / 'gatename'; gdir.mkdir(parents=True, exist_ok=True)
    gname = (name.replace('_19800_v20', '_baby_19800_v20').replace('_9900_v20', '_baby_9900_v20') if rec['topic'] == 'baby' else name)
    gpdf = gdir / gname
    if not gpdf.exists():
        import os; os.link(pdf, gpdf)
    pdf = gpdf
    graph = GRP / (name + '.json')
    jf = OUTG / (name + '.res.json')
    cmd = [sys.executable, str(GATE), '--date', '2026-12-27', '--sex', rec['sex'],
           '--age', str(rec['age']), '--asks', str(rec['asks']),
           '--graph', str(graph), '--expect', str(rec['expected'])]
    if rec['topic'] == 'love':
        cmd += ['--partner', rec.get('partner') or 'm']
    if rec['topic'] == 'baby' and rec.get('state'):
        cmd += ['--state', rec['state']]
    cmd += ['--json', str(jf), str(pdf)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    try:
        bad = json.loads(jf.read_text(encoding='utf-8')).get(str(pdf), [])
    except Exception:
        bad = None
    verdict = 'PASS' if p.returncode == 0 else ('STOP' if p.returncode == 2 else 'FAIL')
    res = {'name': name, 'iid': rec['iid'], 'topic': rec['topic'], 'tier': rec['tier'],
           'exit': p.returncode, 'n_bad': (len(bad) if bad is not None else None),
           'bad': bad or [], 'verdict': verdict, 'stdout': p.stdout.strip()[-1200:],
           'stderr': p.stderr.strip()[:300]}
    (OUTG / (name + '.json')).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    try:
        jf.unlink()
    except Exception:
        pass
    return res


def main():
    files = sorted(REC.glob('*.json'))
    res = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(run_one, f) for f in files]
        for f in as_completed(futs):
            r = f.result()
            res.append(r)
            if r['verdict'] != 'PASS':
                print(f"{r['verdict']} {r['name']} exit={r['exit']} bad={r['n_bad']}", flush=True)
                for b in r['bad'][:20]:
                    print('   ', b, flush=True)
    vc = Counter(r['verdict'] for r in res)
    kc = Counter(b[1] for r in res for b in r['bad'])
    print('GATEALL', len(res), 'books', dict(vc), 'kinds', dict(kc), 'total_bad', sum(r['n_bad'] or 0 for r in res))
    (W / 'out' / 'gate_summary.json').write_text(json.dumps({'verdict': dict(vc), 'kinds': dict(kc), 'total_bad': sum(r['n_bad'] or 0 for r in res)}, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
