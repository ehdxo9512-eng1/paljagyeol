# -*- coding: utf-8 -*-
"""연애(love) v29 — love_pair.js(87e72a52) 적용 사본 전수 렌더.

- HTML : build/topic_maker_v2.unified_v29r2.html
- 본검증 : 3상태(연애 중 s2·결혼 앞 s3·기혼 s5) × 5명 × 2가격(19,800·9,900) = 30부
- 회귀   : 혼자 s0 · 썸 s1 · 헤어진 s4 × 1명(정도윤 n00) × 19,800 = 3부  (싱글용 글 유지 확인)
usage: python3 sweep_love_v29.py [workers] [--force] [--only main|reg|all]
"""
import json, pathlib, re, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/love-v29r2-2026-12-26')
sys.path.insert(0, str(W / 'cs'))
from checkout import pdfgen  # noqa

HTML = W / 'build/topic_maker_v2.unified_v29r2.html'
OUT = W / 'out'
PDF, REC, GRP, TXT = OUT / 'pdf', OUT / 'rec', OUT / 'graph', OUT / 'txt'
for d in (PDF, REC, GRP, TXT):
    d.mkdir(parents=True, exist_ok=True)

PEOPLE = json.loads(pathlib.Path('/workspace/work/paljagyeol/b1-hotfix-2026-12-25/people30.json').read_text(encoding='utf-8'))
BANNED = ["연금", "퇴직금", "며느리", "사위"]

LOVE_I = [1, 7, 14, 21, 28]   # 정도윤 · 한예린 · 조은별 · 노준영 · 탁지윤 (남2·여3)
STATES = ['지금은 혼자예요', '썸이 있어요', '연애 중이에요', '결혼을 앞두고 있어요', '헤어진 사람이 생각나요', '기혼이에요']
LOVE_QS = {
    0: ["제 인연은 언제쯤 나타나나요?", "먼저 연락해도 괜찮아요?", "좋아하는 사람에게 고백해도 될까요?"],
    1: ["썸 타는 사람에게 고백해도 될까요?", "먼저 연락해도 괜찮아요?", "지금 이 사람과 잘 될 수 있을까요?"],
    2: ["지금 만나는 사람과 결혼까지 갈 수 있을까요?", "다툰 날 어떻게 풀어야 할까요?", "둘만의 시간은 어떻게 만들어요?"],
    3: ["결혼 준비가 걱정돼요", "결혼은 언제쯤 하는 게 좋을까요?", "둘만의 시간은 어떻게 만들어요?"],
    4: ["헤어진 사람이 자꾸 생각나요", "재회해도 될까요?", "마음을 정리하려면 어떻게 해야 할까요?"],
    5: ["남편과 대화가 줄었어요", "부부 사이가 권태기인 것 같아요", "둘만의 시간은 어떻게 만들어요?"],
}
MAIN_STATES = [2, 3, 5]          # 연애 중 · 결혼 앞 · 기혼
REG_STATES = [0, 1, 4]           # 혼자 · 썸 · 헤어진


def age_of(P, date='2026-12-26'):
    y, m, d = map(int, date.split('-'))
    a = y - P['y']
    if (P['m'], P['d']) > (m, d):
        a -= 1
    return a


def build_jobs(kind='all'):
    jobs = []
    for s in MAIN_STATES:
        label = STATES[s]
        for n, i in enumerate(LOVE_I):
            P = PEOPLE[i]
            for tier in ('19800', '9900'):
                qs3 = LOVE_QS[s]
                qs = qs3 if tier == '19800' else qs3[:1]
                jobs.append(dict(topic='love', i=i, P=P, n=n, state_idx=s, status_label=label, tier=tier, qs=qs,
                                 name=f'love_{tier}_s{s}_{n:02d}', group='main'))
    for s in REG_STATES:
        label = STATES[s]
        i = LOVE_I[0]
        P = PEOPLE[i]
        qs = LOVE_QS[s]
        jobs.append(dict(topic='love', i=i, P=P, n=0, state_idx=s, status_label=label, tier='19800', qs=qs,
                         name=f'love_19800_s{s}_00', group='reg'))
    if kind == 'main':
        jobs = [j for j in jobs if j['group'] == 'main']
    elif kind == 'reg':
        jobs = [j for j in jobs if j['group'] == 'reg']
    return jobs


def mk_order(j):
    P = j['P']; tier = j['tier']
    kind = 'topic_19800' if tier == '19800' else 'topic_9900'
    birth = {"calendar": "solar", "y": P["y"], "m": P["m"], "d": P["d"], "time": P["time"],
             "unknownTime": not bool(P["time"]), "city": P["city"], "gender": P["gender"]}
    return {"payment_id": f"lv29r2-{j['name']}", "product_id": kind, "topic": 'love',
            "customer_name": P["name"], "birth_json": json.dumps(birth, ensure_ascii=False),
            "questions_json": json.dumps(j['qs'], ensure_ascii=False),
            "status_label": j['status_label'],
            "_pdf_kind": kind, "_topic_maker_path": str(HTML)}


def pdf_text(fn):
    import pymupdf
    doc = pymupdf.open(str(fn))
    return "\n".join(pg.get_text() for pg in doc), doc.page_count


def do_job(j):
    name = j['name']; P = j['P']; out = OUT
    pdf = PDF / (name + '.pdf')
    rec_path = REC / (name + '.json')
    t0 = time.time()
    rec = {'name': name, 'group': j.get('group'), 'topic': 'love', 'i': j['i'], 'n': j['n'], 'state_idx': j['state_idx'],
           'person': P['name'], 'tier': j['tier'], 'qs': j['qs'], 'site_label': j['status_label'],
           'status_label': j['status_label'],
           'sex': 'm' if P['gender'] == 'male' else 'f', 'age': age_of(P),
           'asks': 1 if j['tier'] == '9900' else 3, 'pdf': str(pdf),
           'partner': 'f' if P['gender'] == 'male' else 'm'}
    try:
        r = pdfgen.render_topic(mk_order(j), pdf)
        raw = pdf.read_bytes()
        txt, npg = pdf_text(pdf)
        (TXT / (name + '.txt')).write_text(txt, encoding='utf-8')
        gd = r.get('deep_guard') or {}
        rec.update({
            'ok': True, 'pages': r.get('pages'), 'expected': r.get('expected_pages'), 'dom_pages': r.get('dom_pages'),
            'guard_mode': r.get('guard_mode'), 'over': gd.get('over'), 'over_pages': gd.get('over_pages'),
            'five_tie': gd.get('five_tie'), 'guard': gd.get('guard'),
            'barlabel': gd.get('barlabel'), 'cap': gd.get('cap'), 'cap_topic': gd.get('cap_topic'),
            'five_label': gd.get('five_label'), 'deep_err': gd.get('deep_err'), 'bar_err': gd.get('bar_err'),
            'trimmed_over': (r.get('trimmed') or {}).get('over'),
            'phone_danger': (r.get('timings', {}).get('phone_check') or {}).get('danger'),
            'phone_flattened_pages': len(r.get('phone_flattened_pages') or []),
            'page_errors': r.get('page_errors') or [],
            'console_errors': [c for c in (r.get('console_errors') or []) if 'Failed to load resource' not in c],
            'warnings_n': len(r.get('warnings') or []), 'bytes': len(raw),
            'luminosity': len(re.findall(rb'/S\s*/Luminosity', raw)),
            'smask': len(re.findall(rb'/SMask', raw)),
            'banned_text': {b: txt.count(b) for b in BANNED},
            'msg': (r.get('msg') or '')[:200],
            'toc': (r.get('deep_guard') or {}).get('toc'),
        })
        gg = r.get('gate_graph') or {}
        (GRP / (name + '.json')).write_text(json.dumps(gg, ensure_ascii=False), encoding='utf-8')
        rec['gate_graph_keys'] = sorted(gg.keys())
    except Exception as e:
        rec.update({'ok': False, 'error': str(e)[:2000]})
    rec['secs'] = round(time.time() - t0, 1)
    rec_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
    return rec


def main():
    args = list(sys.argv[1:])
    force = '--force' in args
    kind = 'all'
    if '--only' in args:
        kind = args[args.index('--only') + 1]
        args.remove('--only'); args.remove(kind)
    for a in list(args):
        if a.startswith('--'):
            args.remove(a)
    workers = int(args[0]) if args else 4
    jobs = build_jobs(kind)
    pending = []
    for j in jobs:
        rf = REC / (j['name'] + '.json'); pf = PDF / (j['name'] + '.pdf')
        if not force and rf.exists() and pf.exists():
            try:
                if json.loads(rf.read_text(encoding='utf-8')).get('ok'):
                    continue
            except Exception:
                pass
        pending.append(j)
    print('LOVE v29 SWEEP START', len(pending), 'pending of', len(jobs), 'workers', workers, flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(do_job, j) for j in pending]
        for f in as_completed(futs):
            r = f.result()
            print(f"{r['name']} {r['person']} {r.get('site_label')} ok={r.get('ok')} "
                  f"pg={r.get('pages')}/{r.get('expected')} over={r.get('over')} phone={r.get('phone_danger')} lum={r.get('luminosity')} "
                  f"{('ERR ' + str(r.get('error'))[:400]) if not r.get('ok') else ''} secs={r.get('secs')}", flush=True)
    ok = sum(1 for j in jobs if (REC / (j['name'] + '.json')).exists() and json.loads((REC / (j['name'] + '.json')).read_text(encoding='utf-8')).get('ok'))
    print('LOVE v29 SWEEP DONE ok', ok, '/', len(jobs), flush=True)


if __name__ == '__main__':
    main()
