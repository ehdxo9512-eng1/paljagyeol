# -*- coding: utf-8 -*-
"""v29r2 검증 스캔 — 30부(짝 있는 상태) + 회귀 3부(혼자·썸·이별).

1) 싱글용 옛 문장 잔존 0건 (love_pair.js v2 LOVEPAIR.L 옛 문장 297개, 공백 제거 후 부분일치)
   + 막대 이름 「만남」 단독 줄 0건 · 「연인」 낱말 0건
2) 목차 제목 3개 ↔ 본문 쪽 일치 (30/30):
   「둘 사이에 되풀이되는 일」 · 「2027년의 우리 둘」 · 「둘이 편할 때와 부딪칠 때」
   옛 제목 「연애에서 되풀이되는 일」·「2027년의 연애」·「되는 인연과 안 되는 인연」 0부
3) 클로드 지적 5건 직접 확인 (옛 문구 0건 · 새 문구 있음)
4) 회귀 3부: v28(love-p0)과 쪽별 글자 완전 동일 · 옛 제목 유지
"""
import json, pathlib, re, sys

import pymupdf

W = pathlib.Path('/workspace/work/paljagyeol/love-v29r2-2026-12-26')
P0 = pathlib.Path('/workspace/work/paljagyeol/love-p0-2026-12-26')
PDF = W / 'out/pdf'
REC = W / 'out/rec'
OUT = W / 'out'

L = json.loads((W / 'tmp/lovpair_L.json').read_text(encoding='utf-8'))

NEW_TITLES = ['둘 사이에 되풀이되는 일', '2027년의 우리 둘', '둘이 편할 때와 부딪칠 때']
OLD_TITLES = ['연애에서 되풀이되는 일', '2027년의 연애', '되는 인연과 안 되는 인연']

# 클로드 지적 5건 — 옛 문구(있으면 0이어야 함) / 새 문구(짝 있는 상태 19,800 부)
CLAUDE = [
    ('25쪽 기대도', '기대도 되는 사람이 곁에 와요', '서로 기대는 날이 많아져요', 25),
    ('25쪽 속 깊은', '속 깊은 사람이 보이는 해예요', '서로의 속을 알아보는 해예요', 25),
    ('10쪽 짧게 만나고', '짧게 만나고 여운 남기기', '짧게 이야기하고 푹 쉬기', 10),
    ('37쪽 소개와 도움', '가까운 사람의 소개와 도움을 받아요', '가까운 사람의 조언과 도움을 받아요', 37),
    ('39쪽 끝을 정해 둬요', '시작하기 전에 끝을 정해 둬요', '말한 날에 날짜까지 바로 정해요', 39),
]


def nz(s):
    return re.sub(r'\s+', '', s or '')


LN = [(nz(a), nz(b)) for a, b in L if len(nz(a)) >= 6]


def read_pages(pdf):
    doc = pymupdf.open(str(pdf))
    return [pg.get_text() for pg in doc]


def scan_old(texts):
    hits = []
    for i, t in enumerate(texts, 1):
        tn = nz(t)
        for a, _ in LN:
            if a in tn:
                hits.append((i, a[:40]))
    return hits


def main():
    recs = sorted((json.loads(p.read_text(encoding='utf-8')) for p in REC.glob('*.json')), key=lambda d: d['name'])
    main_recs = [r for r in recs if r.get('group') == 'main']
    reg_recs = [r for r in recs if r.get('group') == 'reg']
    res = {'main_books': len(main_recs), 'reg_books': len(reg_recs),
           'L_size': len(L), 'per_book': {}}
    agg = {'old_hits_main': 0, 'old_pages_main': 0, 'title_ok': 0, 'toc_ok': 0, 'pages_ok': 0,
           'over_ok': 0, 'phone_ok': 0, 'lum_ok': 0, 'reg_same_text': 0, 'reg_old_title': 0,
           'mannam_bar_main': 0, 'yeonin_main': 0, 'claude_old_hits': 0}
    claude_tot = {c[0]: {'old': 0, 'new': 0, 'old_pages': [], 'n': 0} for c in CLAUDE}
    for r in main_recs:
        nm = r['name']
        texts = read_pages(PDF / (nm + '.pdf'))
        n = len(texts)
        hits = scan_old(texts)
        mannam_bar = sum(1 for t in texts for ln in t.split('\n') if ln.strip() == '만남')
        yeonin = sum(t.count('연인') for t in texts)
        toc = re.sub(r'\s+', ' ', texts[1])
        rows = re.findall(r'(\d\d) (.+?) (\d{1,2})(?:~(\d{1,2}))?쪽', toc)
        tinfo = {}
        tok = True
        for title in NEW_TITLES:
            tr = [(a, b, int(c), d) for a, b, c, d in rows if title in b]
            body = [i + 1 for i, t in enumerate(texts) if i > 1 and title in t]
            ok = bool(tr) and len(body) == 1 and tr[0][2] == body[0]
            tinfo[title] = {'toc': tr[0] if tr else None, 'body': body[0] if body else None, 'ok': ok}
            tok = tok and ok
        old_t = {ot: any(ot in t for t in texts) for ot in OLD_TITLES}
        # 클로드 5건 (쪽 번호는 19,800 기준; 9,900은 같은 문장이 남는지만 본다)
        c_hit = 0
        for key, old_s, new_s, pno in CLAUDE:
            on = nz(old_s)
            nn = nz(new_s)
            found_old = [i + 1 for i, t in enumerate(texts) if on in nz(t)]
            found_new = [i + 1 for i, t in enumerate(texts) if nn in nz(t)]
            claude_tot[key]['old'] += len(found_old)
            claude_tot[key]['new'] += len(found_new)
            claude_tot[key]['n'] += 1
            if found_old:
                claude_tot[key]['old_pages'].append([nm, found_old])
                c_hit += len(found_old)
        o = {
            'name': nm, 'state': r.get('site_label'), 'person': r.get('person'), 'tier': r.get('tier'),
            'pages': r.get('pages'), 'expected': r.get('expected'), 'ok': r.get('ok'),
            'over': r.get('over'), 'phone_danger': r.get('phone_danger'), 'luminosity': r.get('luminosity'),
            'old_hits': len(hits), 'old_hit_sample': hits[:6],
            'mannam_bar_lines': mannam_bar, 'yeonin_count': yeonin,
            'titles': tinfo, 'old_titles': old_t, 'toc_ok': tok, 'claude_old_hits': c_hit,
            'guard': r.get('guard'), 'bytes': r.get('bytes'),
        }
        res['per_book'][nm] = o
        agg['old_hits_main'] += len(hits)
        agg['old_pages_main'] += len({h[0] for h in hits})
        agg['title_ok'] += 1 if all(v['ok'] for v in tinfo.values()) else 0
        agg['toc_ok'] += 1 if tok else 0
        agg['pages_ok'] += 1 if r.get('pages') == r.get('expected') else 0
        agg['over_ok'] += 1 if (r.get('over') == [] and not r.get('over_pages')) else 0
        agg['phone_ok'] += 1 if r.get('phone_danger') == 0 else 0
        agg['lum_ok'] += 1 if r.get('luminosity') == 0 else 0
        agg['mannam_bar_main'] += mannam_bar
        agg['yeonin_main'] += yeonin
        agg['claude_old_hits'] += c_hit

    # 회귀 3부 — v28(love-p0)과 비교
    reg = {}
    for r in reg_recs:
        nm = r['name']
        texts = read_pages(PDF / (nm + '.pdf'))
        p0pdf = P0 / 'out/pdf' / (nm + '.pdf')
        p0texts = read_pages(p0pdf) if p0pdf.exists() else None
        same = (p0texts is not None and p0texts == texts)
        old_title = any('되는 인연과 안 되는 인연' in t for t in texts[1:])
        new_title = any('둘이 편할 때와 부딪칠 때' in t for t in texts[1:])
        hits = scan_old(texts)
        reg[nm] = {'state': r.get('site_label'), 'person': r.get('person'), 'tier': r.get('tier'),
                   'pages': r.get('pages'), 'same_as_v28': same, 'old_title_present': old_title,
                   'new_title_present': new_title, 'old_hit_count': len(hits),
                   'p0_exists': p0texts is not None}
        agg['reg_same_text'] += 1 if same else 0
        agg['reg_old_title'] += 1 if (old_title and not new_title) else 0
    res['agg'] = agg
    res['claude_5'] = claude_tot
    res['reg'] = reg
    (OUT / 'scan_summary.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(agg, ensure_ascii=False))
    print('CLAUDE5', json.dumps({k: {'old': v['old'], 'new': v['new'], 'n': v['n'], 'old_pages': v['old_pages'][:3]} for k, v in claude_tot.items()}, ensure_ascii=False))
    for nm, o in res['per_book'].items():
        print(o['name'], o['state'], o['pages'], 'hits', o['old_hits'], '만남bar', o['mannam_bar_lines'], '연인', o['yeonin_count'],
              'toc', {k[:6]: (v['toc'][2] if v['toc'] else None, v['body']) for k, v in o['titles'].items()}, 'ok', o['toc_ok'])
    print('REG', json.dumps(reg, ensure_ascii=False))
    bad = [nm for nm, o in res['per_book'].items() if o['old_hits'] or not o['toc_ok'] or any(o['old_titles'].values())]
    print('BAD', bad)


if __name__ == '__main__':
    main()
