# -*- coding: utf-8 -*-
"""v5_quick_pick vs v4_answer_first — 줄 단위 전수 diff + 의도한 3곳 외 변경 0 검증.

읽기 전용: 라이브 index.html 은 아직 697f7486 (v4 미배포, 18:11 KST 서버 md5 확인).
체인: live 697f7486 + fix4 → v4 504b80be (기존 합격분) · v4 + fix5 → v5 c3c5607f (바이트 일치 재현 확인).
"""
import difflib
import hashlib
import json
import pathlib
import re
import subprocess

W = pathlib.Path('/workspace/work/paljagyeol/v5-quick-pick-2026-12-27')
IN = W / 'inputs'
QA = W / 'qa'
QA.mkdir(parents=True, exist_ok=True)


def md5b(b):
    return hashlib.md5(b).hexdigest()


v4_b = (IN / 'index_v4_answer_first.html').read_bytes()
v5_b = (IN / 'index_v5_quick_pick.html').read_bytes()
rerun_b = (IN / 'index_v4_rerun_fix5.html').read_bytes()
fix5_b = (IN / 'fix5.py').read_bytes()
v4 = v4_b.decode('utf-8')
v5 = v5_b.decode('utf-8')

res = {
    'files': {
        'v4_answer_first': {'md5': md5b(v4_b), 'size': len(v4_b),
                            'source': '기존 v4 합격본 (work/paljagyeol/v4-answer-first-2026-12-27/inputs/index_v4_answer_first.html)'},
        'v5_quick_pick': {'md5': md5b(v5_b), 'size': len(v5_b),
                          'source': 'Discord 1586665626376863896 첨부 index_v5_quick_pick.html (attachment 1586665625592397954)'},
        'fix5_py': {'md5': md5b(fix5_b), 'size': len(fix5_b),
                    'source': 'Discord 1586665626376863896 첨부 fix5.py (attachment 1586665625915494420)'},
        'rerun_fix5_on_v4': {'md5': md5b(rerun_b), 'size': len(rerun_b)},
    },
    'md5_expected_v5': 'c3c5607f9d6560d09bbc4926cd2477b6',
    'md5_expected_v4': '504b80be1e83bfd0d189ce311ee71b6e',
    'v5_md5_match': md5b(v5_b) == 'c3c5607f9d6560d09bbc4926cd2477b6',
    'v4_md5_match': md5b(v4_b) == '504b80be1e83bfd0d189ce311ee71b6e',
    'rerun_fix5_reproduces_v5_bytes': md5b(rerun_b) == md5b(v5_b),
    'size_delta_bytes': len(v5_b) - len(v4_b),
    'v4_lines': v4.count('\n') + 1,
    'v5_lines': v5.count('\n') + 1,
}

# ---- unified diff (줄 단위) ----
patch = subprocess.run(['diff', '-u', str(IN / 'index_v4_answer_first.html'), str(IN / 'index_v5_quick_pick.html')],
                       capture_output=True, text=True).stdout
(QA / 'line_diff.patch').write_text(patch, encoding='utf-8')
hunks = []
cur = None
for ln in patch.splitlines():
    if ln.startswith('@@'):
        m = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', ln)
        cur = {'old_start': int(m.group(1)), 'old_len': int(m.group(2) or 1),
               'new_start': int(m.group(3)), 'new_len': int(m.group(4) or 1), 'lines': []}
        hunks.append(cur)
    elif cur is not None and ln[:1] in ('+', '-', ' ') and not ln.startswith('+++') and not ln.startswith('---'):
        cur['lines'].append(ln)
res['hunk_count'] = len(hunks)
res['hunks_raw'] = [{'old_start': h['old_start'], 'old_len': h['old_len'], 'new_start': h['new_start'], 'new_len': h['new_len'],
                     'removed': sum(1 for x in h['lines'] if x[0] == '-'), 'added': sum(1 for x in h['lines'] if x[0] == '+'),
                     'old_first100': next((x[1:][:100] for x in h['lines'] if x[0] == '-'), ''),
                     'new_first100': next((x[1:][:100] for x in h['lines'] if x[0] == '+'), '')} for h in hunks]

# ---- 최소 변경 조각(문자 단위) 추출 ----
changes = []
for h in hunks:
    o_ln, n_ln = h['old_start'], h['new_start']
    removed, added = [], []
    rem_ln, add_ln = [], []
    for x in h['lines']:
        if x[0] == ' ':
            o_ln += 1; n_ln += 1
        elif x[0] == '-':
            removed.append(x[1:]); rem_ln.append(o_ln); o_ln += 1
        elif x[0] == '+':
            added.append(x[1:]); add_ln.append(n_ln); n_ln += 1
    if len(removed) == 1 and len(added) == 1:
        a, b = removed[0], added[0]
        i = 0
        while i < min(len(a), len(b)) and a[i] == b[i]:
            i += 1
        j = 0
        while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
            j += 1
        old_sub, new_sub = a[i:len(a) - j], b[i:len(b) - j]
        changes.append({'kind': 'replace', 'old': old_sub, 'new': new_sub,
                        'old_line_no': rem_ln[0], 'new_line_no': add_ln[0]})
    else:
        ins = [x for x in added if x not in removed]
        # 한 줄 추가(빈 old)인 경우
        changes.append({'kind': 'add_lines', 'added': ins, 'old_line_no': rem_ln[0] if rem_ln else None,
                        'new_line_no': add_ln[0] if add_ln else h['new_start']})


def classify(c):
    if c['kind'] == 'replace':
        o, n = c['old'], c['new']
        ctx4 = v4.splitlines()[c['old_line_no'] - 1] if c['old_line_no'] - 1 < len(v4.splitlines()) else ''
        if o == '' and n == '&&!matchMedia("(pointer:coarse)").matches' and 'n===2' in ctx4:
            return '① 2단계 자동 포커스: coarse pointer(모바일)에서는 안 잡음'
        if 'xw.focus()' in o and 'pointer:coarse' in n:
            return '③ 고민 예시 클릭 시 포커스: coarse pointer(모바일)에서는 안 잡음'
        return 'UNCLASSIFIED'
    a = c['added']
    if len(a) == 1 and 'o.k!=="etc"' in a[0] and 'setStep(2)' in a[0] and '260' in a[0]:
        return '② 상태 탭(기타 제외) → 260ms 뒤 자동 2단계 이동'
    return 'UNCLASSIFIED'


for c in changes:
    c['class'] = classify(c)

# ---- 민감 영역 무변경 검증 (v4 → v5) ----
def block(s, start_marker, end_marker):
    i = s.find(start_marker)
    if i < 0:
        return None
    j = s.find(end_marker, i + len(start_marker))
    if j < 0:
        return None
    return s[i:j + len(end_marker)]


sens = {}
lat4 = re.findall(r'https://www\.latpeed\.com/[^\s"\'<>`)\\\\]+', v4)
lat5 = re.findall(r'https://www\.latpeed\.com/[^\s"\'<>`)\\\\]+', v5)
sens['latpeed_urls_identical'] = (lat4 == lat5)
sens['latpeed_urls'] = sorted(set(lat5))
sens['latpeed_url_occurrences_v4_v5'] = [len(lat4), len(lat5)]
prU4 = re.search(r'prU=\[[^\]]*\]', v4).group(0)
sens['prU_identical'] = prU4 == re.search(r'prU=\[[^\]]*\]', v5).group(0)
sens['prU'] = prU4
sens['draft_mentions_v4_v5'] = [v4.count('draft='), v5.count('draft=')]
sens['draft_param_regex_identical'] = ('/[?&]draft=/' in v4) == ('/[?&]draft=/' in v5) and v4.count('/[?&]draft=/') == v5.count('/[?&]draft=/')
pj4 = block(v4, 'function pjDraftJoin(u)', 'function payGo(u)')
pj5 = block(v5, 'function pjDraftJoin(u)', 'function payGo(u)')
sens['pjDraftJoin_identical'] = pj4 == pj5 and pj4 is not None
sens['pjDraftJoin_md5'] = md5b(pj4.encode()) if pj4 else None
pay4 = block(v4, 'function payGo(u)', '\n')
pay5 = block(v5, 'function payGo(u)', '\n')
sens['payGo_identical'] = pay4 == pay5
nycss4 = block(v4, '<style id="nypay">', '</style>')
nycss5 = block(v5, '<style id="nypay">', '</style>')
sens['nypay_style_identical'] = nycss4 == nycss5 and nycss4 is not None
sens['nypay_style_md5'] = md5b(nycss4.encode()) if nycss4 else None
sens['ny_token_counts_v4_v5'] = [len(re.findall(r'\bny[A-Z][A-Za-z0-9_]*', v4)), len(re.findall(r'\bny[A-Z][A-Za-z0-9_]*', v5))]
sens['nyBuy_identical'] = block(v4, 'id="nyBuy"', '>') == block(v5, 'id="nyBuy"', '>')
sens['reviews_markers_identical'] = all(v4.count(k) == v5.count(k) for k in
                                        ['reviews_section.css?v=20261226b', 'reviews_section.js?v=20261226b', 'id="reviews"', 'rv-card'])
ev4 = block(v4, '<script id="evjs">', '</script>')
ev5 = block(v5, '<script id="evjs">', '</script>')
sens['evjs_block_identical'] = ev4 == ev5 and ev4 is not None
sens['evjs_md5'] = md5b(ev4.encode()) if ev4 else None
# 가격 문구/숫자 (민감)
price_keys = ['9,900', '990원', '9,900원', '2,990', '19,800', '1,990']
sens['price_string_counts_v4_v5'] = {k: [v4.count(k), v5.count(k)] for k in price_keys}
sens['price_counts_identical'] = all(v4.count(k) == v5.count(k) for k in price_keys)
sens['price_regex_identical'] = re.findall(r'[\d,]+원', v4) == re.findall(r'[\d,]+원', v5)
# 개인정보 문구
pv_keys = ['개인정보', 'privacy.html', '이용약관', 'terms.html', '생년월일', '동의']
sens['privacy_string_counts_v4_v5'] = {k: [v4.count(k), v5.count(k)] for k in pv_keys}
sens['privacy_counts_identical'] = all(v4.count(k) == v5.count(k) for k in pv_keys)
# 외부 URL 집합
url4 = sorted(set(re.findall(r'https?://[^\s"\'<>`)\\\\]+', v4)))
url5 = sorted(set(re.findall(r'https?://[^\s"\'<>`)\\\\]+', v5)))
sens['external_url_sets_identical'] = url4 == url5
sens['external_urls_added'] = [u for u in url5 if u not in url4]
sens['external_urls_removed'] = [u for u in url4 if u not in url5]
for tag in ['<script src=', '<link rel="stylesheet"']:
    sens['count_' + tag] = [v4.count(tag), v5.count(tag)]
sens['script_src_sets_identical'] = sorted(re.findall(r'<script src="[^"]+"', v4)) == sorted(re.findall(r'<script src="[^"]+"', v5))
sens['link_href_sets_identical'] = sorted(re.findall(r'<link[^>]+href="[^"]+"', v4)) == sorted(re.findall(r'<link[^>]+href="[^"]+"', v5))
sens['style_tag_counts_v4_v5'] = [v4.count('<style'), v5.count('<style')]
ids4 = set(re.findall(r'\bid="([^"]+)"', v4))
ids5 = set(re.findall(r'\bid="([^"]+)"', v5))
sens['ids_added'] = sorted(ids5 - ids4)
sens['ids_removed'] = sorted(ids4 - ids5)
# 새 조각 안전 스캔
new_parts = []
for c in changes:
    if c['kind'] == 'replace':
        new_parts.append(c['new'])
    else:
        new_parts.extend(c['added'])
new_all = '\n'.join(new_parts)
scan_terms = ['http://', 'https://', 'fetch(', 'XMLHttpRequest', 'sendBeacon', 'navigator.', 'document.cookie', 'localStorage',
              'sessionStorage', '/ev', 'draft', 'eval(', 'new Function', '@import', 'url(', 'latpeed', 'location.', 'window.open']
sens['new_code_scan'] = {t: new_all.count(t) for t in scan_terms}
sens['new_code_chars'] = [sum(len(x) for x in ([c.get('old', '')] if c['kind'] == 'replace' else c['removed']))
                          if c['kind'] == 'replace' else 0 for c in changes], \
                         [len(c['new']) if c['kind'] == 'replace' else sum(len(x) for x in c['added']) for c in changes]
# 변경된 3줄 주변 문맥(의도 확인용)
ctx = {}
for c in changes:
    ol, nl = c.get('old_line_no'), c.get('new_line_no')
    ctx[f'v4_{ol}_v5_{nl}'] = {
        'v4_prev': v4.splitlines()[ol - 2][:240] if ol and ol - 2 >= 0 else None,
        'v4_line': v4.splitlines()[ol - 1][:300] if ol and ol - 1 < len(v4.splitlines()) else None,
        'v5_line': v5.splitlines()[nl - 1][:300] if nl and nl - 1 < len(v5.splitlines()) else None,
        'v5_next': v5.splitlines()[nl][:240] if nl and nl < len(v5.splitlines()) else None,
    }
res['context'] = ctx

res['changes'] = [{'kind': c['kind'], 'class': c['class'],
                   'old_snippet': (c.get('old') if c['kind'] == 'replace' else '(added line)')[:300],
                   'new_snippet': (c.get('new') if c['kind'] == 'replace' else c['added'][0])[:300],
                   'old_chars': len(c.get('old', '')) if c['kind'] == 'replace' else 0,
                   'new_chars': len(c['new']) if c['kind'] == 'replace' else sum(len(x) for x in c['added']),
                   'old_line_no': c.get('old_line_no'), 'new_line_no': c.get('new_line_no')} for c in changes]
res['unclassified_count'] = sum(1 for c in changes if c['class'] == 'UNCLASSIFIED')
res['sensitive_checks'] = sens
res['all_sensitive_unchanged'] = all(v for k, v in sens.items() if isinstance(v, bool))
res['unintended_changes'] = 0 if (res['unclassified_count'] == 0 and res['all_sensitive_unchanged']) else None

(QA / 'diff_analysis.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('md5 v5', md5b(v5_b), 'match', res['v5_md5_match'], '| rerun==v5', res['rerun_fix5_reproduces_v5_bytes'])
print('hunks', res['hunk_count'], 'changes', len(changes), 'unclassified', res['unclassified_count'])
for c in res['changes']:
    print(' -', c['class'], '| old', c['old_chars'], 'new', c['new_chars'], '|', repr(c['new_snippet'][:120]))
print('sensitive booleans:', {k: v for k, v in sens.items() if isinstance(v, bool)})
print('new_code_scan:', sens['new_code_scan'])
print('ids_added', sens['ids_added'], 'ids_removed', sens['ids_removed'])
print('external_urls_added', sens['external_urls_added'], 'removed', sens['external_urls_removed'])
print('ALL_SENSITIVE_UNCHANGED', res['all_sensitive_unchanged'])
