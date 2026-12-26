# -*- coding: utf-8 -*-
"""unified_v27 150부 전수 스윕 (일 60 · 임신 60 · 재물/인연/연애 30) — 라이브 무변경.

- HTML : build/topic_maker_v2.unified_v27.html
- cs   : unified-v27-2026-12-26/cs (work-open 계측 pdfgen + latpeed v2 사본)
- 이름 : {topic}_{tier}_{i:02d}
usage: python3 sweep_unified_v27.py [workers] [--only=work,baby,other] [--force]
"""
import json, pathlib, re, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/unified-v27-2026-12-26')
sys.path.insert(0, str(W / 'cs'))
from checkout import pdfgen  # noqa
from checkout import latpeed as latpeed_v2  # noqa

HTML = W / 'build/topic_maker_v2.unified_v27.html'
OUT = W / 'out'
PDF, REC, GRP = OUT / 'pdf', OUT / 'rec', OUT / 'graph'
for d in (PDF, REC, GRP):
    d.mkdir(parents=True, exist_ok=True)

PEOPLE = json.loads(pathlib.Path('/workspace/work/paljagyeol/b1-hotfix-2026-12-25/people30.json').read_text(encoding='utf-8'))
BANNED = ["연금", "퇴직금", "며느리", "사위"]


def age_of(P, date='2026-12-26'):
    y, m, d = map(int, date.split('-'))
    a = y - P['y']
    if (P['m'], P['d']) > (m, d):
        a -= 1
    return a


# ============================ 일(work) 30명 × 2 ============================
WORK_STATE_BY_I = {
    '취업 준비': [0, 11, 13, 16, 18],
    '학생': [23, 24, 3, 9, 15],
    '재직·이직': [1, 7, 19, 25, 29],
    '창작·프리랜서': [2, 8, 14, 26, 20],
    '사업': [4, 10, 22, 28, 6],
    '쉬는 중': [5, 17, 21, 27, 12],
}
WORK_STATE_OF_I, WORK_K_OF_I = {}, {}
for st, idxs in WORK_STATE_BY_I.items():
    for k, i in enumerate(idxs):
        WORK_STATE_OF_I[i] = st
        WORK_K_OF_I[i] = k
assert sorted(WORK_STATE_OF_I) == list(range(30))

WORK_QS = {
    '취업을 준비하고 있어요': {
        'myun': ["면접에서 자꾸 떨어지는 이유가 뭘까요?", "올해 안에 합격 소식이 있을까요?", "취업은 언제쯤 될까요?"],
        'base': ["올해 안에 합격 소식이 있을까요?", "지원 많이 넣기 좋은 때는 언제인가요?", "취업은 언제쯤 될까요?"],
    },
    '이직을 생각하고 있어요': {
        'myun_job': ["승진할 수 있을까요?", "상사와 자꾸 부딪혀요", "면접에서 자꾸 떨어지는 이유가 뭘까요?"],
        'base_job': ["승진할 수 있을까요?", "상사와 자꾸 부딪혀요", "연봉 이야기는 언제 꺼내면 좋을까요?"],
        'myun_move': ["지금 회사를 옮겨도 될까요?", "면접에서 자꾸 떨어지는 이유가 뭘까요?", "연봉 이야기는 언제 꺼내면 좋을까요?"],
        'base_move': ["지금 회사를 옮겨도 될까요?", "이직하면 사람 관계가 걱정돼요", "연봉 이야기는 언제 꺼내면 좋을까요?"],
    },
    '내 일을 시작하고 싶어요': {
        'myun': ["카페 창업을 해도 될까요?", "면접에서 자꾸 떨어지는 이유가 뭘까요?", "손님을 어떻게 모을까요?"],
        'base': ["카페 창업을 해도 될까요?", "창업 자금이 걱정돼요", "손님을 어떻게 모을까요?"],
    },
    '쉬면서 방향을 찾고 있어요': {
        'myun': ["쉬는 중인데 방향을 못 찾겠어요", "면접에서 자꾸 떨어지는 이유가 뭘까요?", "다시 일 시작할 수 있을까요?"],
        'base': ["쉬는 중인데 방향을 못 찾겠어요", "다시 일 시작할 수 있을까요?", "어떤 일을 해야 할까요?"],
    },
}


def build_work_jobs():
    jobs = []
    for i, P in enumerate(PEOPLE):
        site_label = WORK_STATE_OF_I[i]
        k = WORK_K_OF_I[i]
        canon = latpeed_v2._status_label_for('work', site_label)
        assert canon, (site_label,)
        s = WORK_QS[canon]
        myun = k in (0, 2, 4)
        if 'myun_job' in s:
            key = ('myun_job' if k != 2 else 'myun_move') if myun else ('base_move' if k == 1 else 'base_job')
        else:
            key = 'myun' if myun else 'base'
        qs3 = s[key]
        for tier in ('19800', '9900'):
            qs = qs3 if tier == '19800' else qs3[:1]
            jobs.append(dict(topic='work', i=i, P=P, site_label=site_label, canon=canon, qkey=key,
                             student=(site_label == '학생'), tier=tier, qs=qs,
                             name=f'work_{tier}_{i:02d}'))
    return jobs


# ============================ 임신(baby) 30명 × 2 ============================
BABY_STATE_BY_I = {
    'early': [0, 1, 2, 3, 4, 5, 6, 7],
    'mid': [8, 11, 12, 13, 15, 16, 17, 18],
    'wait': [9, 10, 14, 19, 20, 22, 29],
    'care': [21, 23, 24, 25, 26, 27, 28],
}
BABY_STATE_OF_I = {i: st for st, idxs in BABY_STATE_BY_I.items() for i in idxs}
assert sorted(BABY_STATE_OF_I) == list(range(30))
BABY_STATUS_LABEL = {'early': '지금 임신 중이에요', 'mid': '지금 임신 중이에요',
                     'wait': '자연스럽게 기다리고 있어요', 'care': '시험관이나 인공수정을 준비해요'}
BABY_WEEKS = {'early': [6, 8, 9, 10, 11, 12, 5, 7], 'mid': [14, 16, 20, 24, 28, 30, 32, 36]}
BABY_QS = {
    'wait': [
        ["아이 소식은 언제쯤", "마음 편히 기다리려면", "두 사람이 함께할 일은"],
        ["지금 무엇을 챙기면 좋을까", "쉬어 갈 때는 언제", "아이와 나는 어떤 결일까요"],
        ["아이 소식은 언제쯤", "마음 편히 준비하려면", "아이와 나는 어떤 결일까요"],
    ],
    'care': [
        ["시술을 기다리며 챙길 것은", "마음 편히 지나가려면", "몸 쉬어 갈 때는"],
        ["두 사람이 함께할 일은", "기다리는 동안 챙길 것은", "아이와 나는 어떤 결일까요"],
        ["시험관은 언제 하는 게 좋을까요", "시험관 실패 후 마음이 힘들어요", "아이와 나는 어떤 결일까요"],
    ],
    'mid': [
        ["남은 기간 마음 편히 지내려면", "몸과 마음 챙길 때는", "출산 준비는 언제부터"],
        ["아이와 나는 어떤 결일까요", "두 사람이 함께할 일은", "출산 준비물은 무엇을 챙겨야 할까요"],
        ["산후조리는 어떻게 준비할까요", "출산이 무서워요 어떻게 할까요", "아이와 나는 어떤 결일까요"],
    ],
    'early': [
        ["남은 기간 마음 편히 지내려면", "몸과 마음 챙길 때는", "두 사람이 함께할 일은"],
        ["아이와 나는 어떤 결일까요", "출산 준비는 언제부터", "마음 편히 준비하려면"],
        ["임신 중인데 남편이 안 도와줘요", "아이와 나는 어떤 결일까요", "출산 준비물은 무엇을 챙겨야 할까요"],
    ],
}


def build_baby_jobs():
    jobs = []
    k_in = {s: 0 for s in BABY_STATE_BY_I}
    for i, P in enumerate(PEOPLE):
        st = BABY_STATE_OF_I[i]
        k = k_in[st]; k_in[st] += 1
        week = BABY_WEEKS[st][k % len(BABY_WEEKS[st])] if st in BABY_WEEKS else None
        qs3 = BABY_QS[st][k % len(BABY_QS[st])]
        for tier in ('19800', '9900'):
            qs = qs3 if tier == '19800' else qs3[:1]
            jobs.append(dict(topic='baby', i=i, P=P, state=st, week=week, tier=tier, qs=qs, k=k,
                             status_label=BABY_STATUS_LABEL[st], name=f'baby_{tier}_{i:02d}'))
    return jobs


# ============================ 재물·인연·연애 5명 × 2 × 3 ============================
OTHER_I = [1, 7, 14, 21, 28]          # 정도윤 · 한예린 · 조은별 · 노준영 · 탁지윤 (남2·여3)
OTHER_QS = {
    'wealth': ["올해 돈을 모을 수 있을까요?", "부업을 시작해도 될까요?", "돈이 자꾸 새요"],
    'relation': ["도와줄 사람은 언제 나타날까요?", "가족과 자꾸 부딪혀요", "함께 일하는 사람이 힘들어요"],
    'love': ["제 인연은 언제쯤 나타나나요?", "먼저 연락해도 괜찮아요?", "좋아하는 사람에게 고백해도 될까요?"],
}
OTHER_STA = {
    'wealth': ['직장에서 월급 받아요', '사업·가게를 해요', '프리랜서·부업 중이에요', '학생·취업 준비 중이에요', '직장에서 월급 받아요'],
    'relation': ['가족 사이가 고민이에요', '직장·동료 사이가 고민이에요', '친구 사이가 고민이에요', '모임·이웃 사이가 고민이에요', '가족 사이가 고민이에요'],
    # 2026-12-26: 연애 '연애 중이에요/결혼을 앞두고 있어요/헤어진 사람이 생각나요'(SIT dating/breakup/married)는
    #   deep2-layer 앵커(love-ph1) 실패(anchor missing: love-ph1)로 패치 전 merged_test·현 라이브에서도 생성 중단 → 이번 30부는 single 계열로
    'love': ['지금은 혼자예요', '썸이 있어요', '지금은 혼자예요', '썸이 있어요', '지금은 혼자예요'],
}


def build_other_jobs():
    jobs = []
    for topic in ('wealth', 'relation', 'love'):
        for n, i in enumerate(OTHER_I):
            P = PEOPLE[i]
            sta = OTHER_STA[topic][n]
            qs3 = OTHER_QS[topic]
            for tier in ('19800', '9900'):
                qs = qs3 if tier == '19800' else qs3[:1]
                jobs.append(dict(topic=topic, i=i, P=P, status_label=sta, tier=tier, qs=qs, n=n,
                                 name=f'{topic}_{tier}_{n:02d}'))
    return jobs


def mk_order(j):
    P = j['P']; tier = j['tier']; topic = j['topic']
    kind = 'topic_19800' if tier == '19800' else 'topic_9900'
    birth = {"calendar": "solar", "y": P["y"], "m": P["m"], "d": P["d"], "time": P["time"],
             "unknownTime": not bool(P["time"]), "city": P["city"], "gender": P["gender"]}
    o = {"payment_id": f"uv27-{j['name']}", "product_id": kind, "topic": topic,
         "customer_name": P["name"], "birth_json": json.dumps(birth, ensure_ascii=False),
         "questions_json": json.dumps(j['qs'], ensure_ascii=False),
         "status_label": j.get('canon') or j.get('status_label'),
         "_pdf_kind": kind, "_topic_maker_path": str(HTML)}
    if j.get('week'):
        o["week"] = j['week']
    if j.get('student'):
        o["_work_student"] = True
    return o


def pdf_text(fn):
    import pymupdf
    doc = pymupdf.open(str(fn))
    return "\n".join(pg.get_text() for pg in doc)


def do_job(j):
    name = j['name']; P = j['P']; out = OUT
    pdf = PDF / (name + '.pdf')
    rec_path = REC / (name + '.json')
    t0 = time.time()
    rec = {'name': name, 'topic': j['topic'], 'i': j['i'], 'person': P['name'], 'tier': j['tier'],
           'qs': j['qs'], 'site_label': j.get('site_label') or j.get('status_label'),
           'canon': j.get('canon') or j.get('status_label'), 'qkey': j.get('qkey'),
           'student': bool(j.get('student')), 'state': j.get('state'), 'week': j.get('week'),
           'sex': 'm' if P['gender'] == 'male' else 'f', 'age': age_of(P),
           'asks': 1 if j['tier'] == '9900' else 3, 'pdf': str(pdf)}
    if j['topic'] == 'love':
        rec['partner'] = 'f' if P['gender'] == 'male' else 'm'
    try:
        r = pdfgen.render_topic(mk_order(j), pdf)
        raw = pdf.read_bytes()
        txt = pdf_text(pdf)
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
        })
        gg = r.get('gate_graph') or {}
        (GRP / (name + '.json')).write_text(json.dumps(gg, ensure_ascii=False), encoding='utf-8')
        rec['gate_graph_keys'] = sorted(gg.keys())
    except Exception as e:
        rec.update({'ok': False, 'error': str(e)[:1200]})
    rec['secs'] = round(time.time() - t0, 1)
    rec_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
    return rec


ALL_BUILDERS = {'work': build_work_jobs, 'baby': build_baby_jobs, 'other': build_other_jobs}


def main():
    args = list(sys.argv[1:])
    force = '--force' in args
    only = None
    for a in list(args):
        if a.startswith('--only='):
            only = set(a.split('=', 1)[1].split(','))
        if a.startswith('--'):
            args.remove(a)
    workers = int(args[0]) if args else 4
    jobs = []
    for k, fn in ALL_BUILDERS.items():
        if only and k not in only:
            continue
        jobs += fn()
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
    print('UNIFIED-V27 SWEEP START', len(pending), 'pending of', len(jobs), 'workers', workers, flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(do_job, j) for j in pending]
        for f in as_completed(futs):
            r = f.result()
            print(f"{r['name']} {r['person']} {r.get('site_label')}->{r.get('canon')} {r.get('qkey') or ''} ok={r.get('ok')} "
                  f"pg={r.get('pages')}/{r.get('expected')} over={r.get('over')} phone={r.get('phone_danger')} lum={r.get('luminosity')} "
                  f"{('ERR ' + str(r.get('error'))[:300]) if not r.get('ok') else ''} secs={r.get('secs')}", flush=True)
    ok = sum(1 for j in jobs if (REC / (j['name'] + '.json')).exists() and json.loads((REC / (j['name'] + '.json')).read_text(encoding='utf-8')).get('ok'))
    print('UNIFIED-V27 SWEEP DONE ok', ok, '/', len(jobs), flush=True)


if __name__ == '__main__':
    main()
