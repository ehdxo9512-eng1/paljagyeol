# -*- coding: utf-8 -*-
"""v29 검증 스캔 — 30부(짝 있는 상태) + 회귀 3부(혼자·썸·이별).

1) 싱글용 옛 문장 잔존 0건 (LOVEPAIR.L 옛 문장 254개 + 클로드 예시 3개, 공백 제거 후 부분일치)
2) 20번(목차 행) 제목 「둘이 편할 때와 부딪칠 때」 + 목차 쪽번호 ↔ 본문 쪽 일치
3) 회귀 3부: v28(love-p0)과 쪽별 글자 완전 동일 · 「되는 인연과 안 되는 인연」 유지
"""
import json, pathlib, re, sys, hashlib
import pymupdf

W = pathlib.Path('/workspace/work/paljagyeol/love-v29-2026-12-26')
P0 = pathlib.Path('/workspace/work/paljagyeol/love-p0-2026-12-26')
PDF = W / 'out/pdf'
REC = W / 'out/rec'
OUT = W / 'out'

EXAMPLES = ["따로 연락하기", "소개해 준다는", "여러 사람 떠보기"]
L = json.loads((W / 'tmp/lovpair_L.json').read_text(encoding='utf-8'))


def nz(s):
    return re.sub(r'\s+', '', s or '')


LN = [(nz(a), nz(b)) for a, b in L if len(nz(a)) >= 6]
EXN = [nz(x) for x in EXAMPLES]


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
        for e in EXN:
            if e in tn:
                hits.append((i, 'EX:' + e))
    return hits


def main():
    recs = sorted((json.loads(p.read_text(encoding='utf-8')) for p in REC.glob('*.json')), key=lambda d: d['name'])
    main_recs = [r for r in recs if r.get('group') == 'main']
    reg_recs = [r for r in recs if r.get('group') == 'reg']
    res = {'main_books': len(main_recs), 'reg_books': len(reg_recs), 'per_book': {}}
    agg = {'old_hits_main': 0, 'old_pages_main': 0, 'title_ok': 0, 'toc_ok': 0, 'pages_ok': 0,
           'over_ok': 0, 'phone_ok': 0, 'lum_ok': 0, 'reg_same_text': 0, 'reg_old_title': 0}
    for r in main_recs:
        nm = r['name']
        texts = read_pages(PDF / (nm + '.pdf'))
        n = len(texts)
        hits = scan_old(texts)
        # 목차 페이지(2쪽)에서 제목·쪽번호
        toc = re.sub(r'\s+', ' ', texts[1])
        rows = re.findall(r'(\d\d) (.+?) (\d{1,2})쪽', toc)
        new_rows = [(a, b, int(c)) for a, b, c in rows if '둘이 편할 때와 부딪칠 때' in b]
        old_rows = [(a, b, int(c)) for a, b, c in rows if '되는 인연과 안 되는 인연' in b]
        body_pages = [i + 1 for i, t in enumerate(texts) if '둘이 편할 때와 부딪칠 때' in t and i > 1]
        old_body = [i + 1 for i, t in enumerate(texts) if '되는 인연과 안 되는 인연' in t and i > 1]
        toc_ok = bool(new_rows) and not old_rows and len(body_pages) == 1 and new_rows[0][2] == body_pages[0] and not old_body
        o = {
            'name': nm, 'state': r.get('site_label'), 'person': r.get('person'), 'tier': r.get('tier'),
            'pages': r.get('pages'), 'expected': r.get('expected'), 'ok': r.get('ok'),
            'over': r.get('over'), 'phone_danger': r.get('phone_danger'), 'luminosity': r.get('luminosity'),
            'old_hits': len(hits), 'old_hit_sample': hits[:6],
            'toc_row': new_rows[0] if new_rows else None, 'body_page': body_pages[0] if body_pages else None,
            'old_title_in_toc': bool(old_rows), 'old_title_in_body': old_body,
            'toc_ok': toc_ok,
            'guard': r.get('guard'), 'bytes': r.get('bytes'),
        }
        res['per_book'][nm] = o
        agg['old_hits_main'] += len(hits)
        agg['old_pages_main'] += len({h[0] for h in hits})
        agg['title_ok'] += 1 if (body_pages and not old_body) else 0
        agg['toc_ok'] += 1 if toc_ok else 0
        agg['pages_ok'] += 1 if r.get('pages') == r.get('expected') else 0
        agg['over_ok'] += 1 if (r.get('over') == [] and not r.get('ove_pages')) else 0
        agg['phone_ok'] += 1 if r.get('phone_danger') == 0 else 0
        agg['lum_ok'] += 1 if r.get('luminosity') == 0 else 0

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
    res['reg'] = reg
    (OUT / 'scan_summary.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(agg, ensure_ascii=False))
    for nm, o in res['per_book'].items():
        print(o['name'], o['state'], o['pages'], 'hits', o['old_hits'], 'toc', o['toc_row'], 'body', o['body_page'], 'ok', o['toc_ok'])
    print('REG', json.dumps(reg, ensure_ascii=False))
    bad = [nm for nm, o in res['per_book'].items() if o['old_hits'] or not o['toc_ok']]
    print('BAD', bad)


if __name__ == '__main__':
    main()
