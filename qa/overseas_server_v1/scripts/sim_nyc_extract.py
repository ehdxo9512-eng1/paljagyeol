# -*- coding: utf-8 -*-
"""#nyC 도시 전달 시뮬레이션 — 패치한 서버 pdfgen.NEWYEAR_EXTRACT_JS / _newyear_birth_arg 그대로 실행.

대상: build/v31_ja.html · build/v31_en.html (해외 화면 사본) + base/index.live_a03f802e.html (한국 라이브 · #nyC 없음 회귀).
전부 로컬 file:// · 외부 요청 차단 · 라이브 호출 0.
결과: qa/nyc_sim.json
"""
import hashlib
import json
import os
import pathlib
import re
import sys

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v1-2026-12-27')
OUT = W / 'out'
QA = W / 'qa'; QA.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(OUT))

os.environ.setdefault('CHECKOUT_DATA_DIR', '/tmp/nyc-sim-data')
os.environ.setdefault('SITE_INDEX_PATH', str(W / 'base' / 'index.live_a03f802e.html'))
from checkout import config, pdfgen  # noqa: E402

from playwright.sync_api import sync_playwright  # noqa: E402

JS = pdfgen.NEWYEAR_EXTRACT_JS
EXPECT = pdfgen.NEWYEAR_CHECK_EXPECT
KO_RE = re.compile(r'[가-힣]')

SCREENS = {
    'v31_ja': W / 'build' / 'v31_ja.html',
    'v31_en': W / 'build' / 'v31_en.html',
    'ko_live_a03f802e': W / 'base' / 'index.live_a03f802e.html',
}

CASES = {
    'v31_ja': [
        ('1990-06-15 23:30', 1990, 6, 15, '23:30', [('서울', '서울'), ('도쿄', '도쿄'), ('오사카', 'Osaka')]),
        ('1990-02-04 00:30', 1990, 2, 4, '00:30', [('서울', '서울'), ('뉴욕', '뉴욕'), ('LA', '로스앤젤레스'), ('Washington, D.C.', 'Washington, D.C.')]),
        ('1990-02-04 23:05 (경도 경계)', 1990, 2, 4, '23:05', [('뉴욕', '뉴욕'), ('Washington, D.C.', 'Washington, D.C.')]),
        ('negative: 모르는 도시 Atlantis', 1990, 6, 15, '23:30', [('Atlantis', 'Atlantis')]),
        ('negative: 도시 없음', 1990, 6, 15, '23:30', [('(없음)', None)]),
    ],
    'v31_en': [
        ('1990-06-15 23:30', 1990, 6, 15, '23:30', [('서울', '서울'), ('도쿄', '도쿄'), ('오사카', 'Osaka')]),
        ('1990-02-04 00:30', 1990, 2, 4, '00:30', [('서울', '서울'), ('뉴욕', '뉴욕'), ('LA', '로스앤젤레스'), ('Washington, D.C.', 'Washington, D.C.')]),
        ('1990-02-04 23:05 (경도 경계)', 1990, 2, 4, '23:05', [('뉴욕', '뉴욕'), ('Washington, D.C.', 'Washington, D.C.')]),
        ('negative: 모르는 도시 Atlantis', 1990, 6, 15, '23:30', [('Atlantis', 'Atlantis')]),
        ('negative: 도시 없음', 1990, 6, 15, '23:30', [('(없음)', None)]),
    ],
    'ko_live_a03f802e': [
        ('1990-06-15 23:30 서울(회귀)', 1990, 6, 15, '23:30', [('서울', '서울')]),
        ('1990-02-04 00:30 서울(회귀)', 1990, 2, 4, '00:30', [('서울', '서울')]),
        ('negative: 이 화면에 Osaka (도시 칸 없음)', 1990, 6, 15, '23:30', [('Osaka', 'Osaka')]),
    ],
}


def run_case(page, src, y, m, d, time_s, city):
    page.goto(src.as_uri(), wait_until='domcontentloaded')
    page.wait_for_timeout(500)
    page.evaluate("()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}")
    btn = page.query_selector('button.gqnew[data-ovl="newyear"]')
    if not btn:
        return {'error': 'gqnew 버튼 없음'}
    btn.click()
    page.wait_for_timeout(400)
    birth = {'y': y, 'm': m, 'd': d, 'time': time_s, 'unknownTime': False, 'calendar': 'solar', 'leap': False}
    if city is not None:
        birth['city'] = city
    arg = pdfgen._newyear_birth_arg(birth)
    try:
        data = page.evaluate(JS, arg)
    except Exception as e:
        msg = str(e).split('\n')[0][:200]
        return {'ok': False, 'error': msg, 'arg_city': arg.get('city'), 'arg_time': arg.get('time')}
    html = data.get('html') or ''; css = data.get('css') or ''
    chk = data.get('check') or {}
    text = re.sub(r'<[^>]+>', ' ', html)
    return {
        'ok': True,
        'arg_city': arg.get('city'), 'arg_time': arg.get('time'),
        'check': chk, 'check_pass': all(chk.get(k) == v for k, v in EXPECT.items()),
        'html_len': len(html), 'css_len': len(css),
        'html_sha10': hashlib.sha256(html.encode('utf-8')).hexdigest()[:10],
        'ko_in_html': len(KO_RE.findall(html)), 'ko_in_text': len(KO_RE.findall(text)),
        'text_head': re.sub(r'\s+', ' ', text).strip()[:90],
        'selected_value': page.evaluate("()=>{const c=document.getElementById('nyC'); return c? c.value : null}"),
        'selected_datac': page.evaluate("()=>{const c=document.getElementById('nyC'); if(!c) return null; const o=c.options[c.selectedIndex]; return o? o.getAttribute('data-c') : null}"),
    }


res = {'meta': {}, 'screens': {}}
for name, p in SCREENS.items():
    res['meta'][name] = {'md5': hashlib.md5(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size}
res['js_has_nyc'] = "q('nyC')" in JS
res['expect'] = EXPECT

with sync_playwright() as pw:
    browser = pdfgen._launch(pw)
    for name, src in SCREENS.items():
        ctx = browser.new_context(viewport={'width': 1200, 'height': 1600})
        page = ctx.new_page(); page.set_default_timeout(30000)
        page_errors = []
        page.on('pageerror', lambda e: page_errors.append(str(e)[:200]))
        pdfgen._block_external(page)
        out = {'file': str(src), 'nyC_exists': None, 'cases': []}
        # #nyC 존재 여부 — 오버레이(신년 결 입력)를 연 뒤에 확인한다(#nyC 는 오버레이 HTML 이 렌더될 때 생긴다)
        page.goto(src.as_uri(), wait_until='domcontentloaded'); page.wait_for_timeout(500)
        page.evaluate("()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){}; const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none';}}")
        _b = page.query_selector('button.gqnew[data-ovl="newyear"]')
        if _b:
            _b.click(); page.wait_for_timeout(400)
        out['nyC_exists'] = bool(page.evaluate("()=>!!document.getElementById('nyC')"))
        out['nyC_option_count'] = page.evaluate("()=>{const c=document.getElementById('nyC'); return c? [...c.options].filter(o=>o.value!=='').length : 0}")
        for label, y, m, d, ts, cities in CASES[name]:
            for cname, cval in cities:
                r = run_case(page, src, y, m, d, ts, cval)
                r.update({'label': label, 'city_label': cname, 'city_arg': cval})
                out['cases'].append(r)
                if r.get('ok'):
                    print('%-18s %-22s %-18s PASS=%s ok=%s sha=%s len=%d ko=%d/%d sel=%s/%s' % (
                        name, label, cname, r['check_pass'], r['ok'], r['html_sha10'], r['html_len'],
                        r['ko_in_html'], r['ko_in_text'], r['selected_value'], r['selected_datac']), flush=True)
                else:
                    print('%-18s %-22s %-18s ERR=%s' % (name, label, cname, r.get('error')), flush=True)
        out['page_errors'] = page_errors[:5]
        res['screens'][name] = out
        ctx.close()
    browser.close()

# ---- 판정
verdict = {}


def find(name, label, cname):
    for r in res['screens'][name]['cases']:
        if r['label'] == label and r['city_label'] == cname:
            return r
    return None


v = {}
for name in ('v31_ja', 'v31_en'):
    all_pos = [r for r in res['screens'][name]['cases'] if not r['label'].startswith('negative')]
    negs = [r for r in res['screens'][name]['cases'] if r['label'].startswith('negative')]
    v[name] = {
        'all_positive_check_pass': all(r.get('ok') and r.get('check_pass') for r in all_pos),
        'all_positive_ko_zero': all(r.get('ko_in_html') == 0 and r.get('ko_in_text') == 0 for r in all_pos),
        'positive_count': len(all_pos),
        'negatives_threw_error': all((not r.get('ok')) and r.get('error') for r in negs),
        'negative_errors': [r.get('error') for r in negs],
        'nyC_exists': res['screens'][name]['nyC_exists'],
        'nyC_option_count': res['screens'][name].get('nyC_option_count'),
    }
    a = find(name, '1990-06-15 23:30', '서울'); b = find(name, '1990-06-15 23:30', '도쿄'); c = find(name, '1990-06-15 23:30', '오사카')
    d = find(name, '1990-02-04 00:30', '서울'); e = find(name, '1990-02-04 00:30', '뉴욕'); f = find(name, '1990-02-04 00:30', 'LA')
    g = find(name, '1990-02-04 00:30', 'Washington, D.C.')
    v[name]['diff'] = {
        '2330_seoul_ne_tokyo': a['html_sha10'] != b['html_sha10'],
        '2330_seoul_ne_osaka': a['html_sha10'] != c['html_sha10'],
        '2330_tokyo_eq_osaka': b['html_sha10'] == c['html_sha10'],
        '0030_seoul_ne_newyork': d['html_sha10'] != e['html_sha10'],
        '0030_seoul_ne_la': d['html_sha10'] != f['html_sha10'],
        '0030_seoul_ne_washington': d['html_sha10'] != g['html_sha10'],
        '0030_newyork_eq_la': e['html_sha10'] == f['html_sha10'],
        '0030_newyork_eq_washington': e['html_sha10'] == g['html_sha10'],
        '0030_la_eq_washington': f['html_sha10'] == g['html_sha10'],
        'sha': {'서울_2330': a['html_sha10'], '도쿄_2330': b['html_sha10'], '오사카_2330': c['html_sha10'],
                '서울_0030': d['html_sha10'], '뉴욕_0030': e['html_sha10'], 'LA_0030': f['html_sha10'], 'Washington_0030': g['html_sha10']},
    }
    h = find(name, '1990-02-04 23:05 (경도 경계)', '뉴욕'); i2 = find(name, '1990-02-04 23:05 (경도 경계)', 'Washington, D.C.')
    if h and i2:
        v[name]['diff']['2305_newyork_ne_washington'] = h['html_sha10'] != i2['html_sha10']
        v[name]['diff']['sha']['뉴욕_2305'] = h['html_sha10']; v[name]['diff']['sha']['Washington_2305'] = i2['html_sha10']
ko = res['screens']['ko_live_a03f802e']['cases']
v['ko_live_a03f802e'] = {
    'nyC_exists': res['screens']['ko_live_a03f802e']['nyC_exists'],
    'seoul_regression_pass': all(r.get('ok') and r.get('check_pass') for r in ko if r['city_label'] == '서울'),
    'osaka_rejected_no_nyc': next((not r.get('ok') and r.get('error') for r in ko if r['city_label'] == 'Osaka'), None),
    'osaka_error': next((r.get('error') for r in ko if r['city_label'] == 'Osaka'), None),
    'is_korean_index (한글이 남는 게 정상 · 해외만 0 검사)': True,
}
verdict.update(v)
verdict['PASS'] = bool(
    v['v31_ja']['all_positive_check_pass'] and v['v31_ja']['all_positive_ko_zero'] and v['v31_ja']['negatives_threw_error']
    and v['v31_en']['all_positive_check_pass'] and v['v31_en']['all_positive_ko_zero'] and v['v31_en']['negatives_threw_error']
    and v['v31_ja']['diff']['2330_seoul_ne_tokyo'] and v['v31_ja']['diff']['2330_seoul_ne_osaka']
    and v['v31_ja']['diff']['0030_seoul_ne_newyork'] and v['v31_ja']['diff']['0030_seoul_ne_la']
    and v['v31_ja']['diff']['0030_seoul_ne_washington']
    and v['v31_en']['diff']['2330_seoul_ne_tokyo'] and v['v31_en']['diff']['2330_seoul_ne_osaka']
    and v['v31_en']['diff']['0030_seoul_ne_newyork'] and v['v31_en']['diff']['0030_seoul_ne_la']
    and v['v31_en']['diff']['0030_seoul_ne_washington']
    and v['ko_live_a03f802e']['seoul_regression_pass'] and v['ko_live_a03f802e']['osaka_rejected_no_nyc']
)
res['verdict'] = verdict
(QA / 'nyc_sim.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('\nPASS =', verdict['PASS'])
print(json.dumps({k: verdict[k] for k in ('v31_ja', 'v31_en', 'ko_live_a03f802e')}, ensure_ascii=False, indent=1))
sys.exit(0 if verdict['PASS'] else 1)
