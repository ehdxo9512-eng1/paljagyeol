# -*- coding: utf-8 -*-
"""990원(화면) 연애 — 연애 중 · 기혼 2부로 990 경로에도 LOVEPAIR.fix 걸리는지 확인.

pdfgen._screen_topic_990(order) 를 사본 v29 HTML 로 실행 → 8쪽(표지·핵심 6쪽·이어지는 이야기) 덤프.
"""
import os, sys, json, re, pathlib, time

W = pathlib.Path('/workspace/work/paljagyeol/love-v29r2-2026-12-26')
os.environ['TOPIC_MAKER_PATH'] = str(W / 'build/topic_maker_v2.unified_v29r2.html')
os.environ['PUBLIC_BASE_URL'] = 'https://paljagyeol.com'
sys.path.insert(0, str(W / 'cs'))
from checkout import pdfgen, config  # noqa

PEOPLE = json.loads(pathlib.Path('/workspace/work/paljagyeol/b1-hotfix-2026-12-25/people30.json').read_text(encoding='utf-8'))
OUT = W / 'out/screen990'
OUT.mkdir(parents=True, exist_ok=True)


def nz(s):
    return re.sub(r'\s+', '', s or '')


def strip_tags(h):
    h = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    import html as H
    return H.unescape(h)


def main():
    L = json.loads((W / 'tmp/lovpair_L.json').read_text(encoding='utf-8'))
    LN = [(nz(a), nz(b)) for a, b in L if len(nz(a)) >= 6]
    EX = [nz(x) for x in ["따로 연락하기", "소개해 준다는", "여러 사람 떠보기"]]
    out = {}
    for label, pi in (('연애 중이에요', 1), ('기혼이에요', 7)):
        P = PEOPLE[pi]
        birth = {"calendar": "solar", "y": P['y'], "m": P['m'], "d": P['d'], "time": P['time'],
                 "unknownTime": not bool(P['time']), "city": P['city'], "gender": P['gender']}
        order = {"product_id": "topic_990", "topic": "love", "birth_json": json.dumps(birth, ensure_ascii=False),
                 "customer_name": P['name'], "payment_id": f"lv29r2-990-{pi}", "status_label": label}
        t0 = time.time()
        d = pdfgen._screen_topic_990(order)
        secs = round(time.time() - t0, 1)
        pages = d.get('pages') or []
        info = []
        hits_all = []
        for i, pgd in enumerate(pages, 1):
            txt = strip_tags(pgd.get('html', ''))
            tn = nz(txt)
            hits = [a[:50] for a, _ in LN if a in tn] + ['EX:' + e for e in EX if e in tn]
            news = [b[:30] for _, b in LN if b and len(b) >= 8 and nz(b) in tn]
            info.append({'i': i, 'head': pgd.get('head'), 'cls': pgd.get('cls'), 'html_len': len(pgd.get('html', '')),
                         'hits': len(hits), 'hit_sample': hits[:5], 'new_sentences': len(news), 'text_head': re.sub(r'\s+', ' ', txt)[:120]})
            hits_all += [(i, h) for h in hits]
        (OUT / f"screen990_{label.replace(' ', '_')}.json").write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        out[label] = {'person': P['name'], 'secs': secs, 'n_pages': len(pages), 'hold': d.get('hold'),
                      'title': d.get('title'), 'pages': info, 'hits_total': len(hits_all), 'hits': hits_all[:10],
                      'toc': [x.get('b') for x in (d.get('summary') or {}).get('toc', [])]}
        print('==', label, P['name'], 'secs', secs, 'pages', len(pages), 'hits', len(hits_all))
        for x in info:
            print('   ', x['i'], x['head'], '| len', x['html_len'], '| hits', x['hits'], '| new', x['new_sentences'], '|', x['text_head'][:80])
        if hits_all:
            print('    HITS:', hits_all[:10])
    (OUT / 'screen990_summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
