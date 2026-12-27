# -*- coding: utf-8 -*-
"""v4_answer_first vs 라이브 697f7486 — 줄 단위 전수 diff + 의도 외 변경 0 검증.
읽기 전용: 라이브 파일은 inputs/index.live_from_server.html (서버 15:07 KST 읽기 전용 다운로드).
"""
import difflib
import hashlib
import json
import pathlib
import re
import subprocess
import sys

W = pathlib.Path('/workspace/work/paljagyeol/v4-answer-first-2026-12-27')
IN = W / 'inputs'
QA = W / 'qa'
QA.mkdir(parents=True, exist_ok=True)


def md5b(b):
    return hashlib.md5(b).hexdigest()


live_b = (IN / 'index.live_from_server.html').read_bytes()
v4_b = (IN / 'index_v4_answer_first.html').read_bytes()
rerun_b = (IN / 'index.live_rerun_fix4_out.html').read_bytes()
fix4_b = (IN / 'fix4.py').read_bytes()
live = live_b.decode('utf-8')
v4 = v4_b.decode('utf-8')

res = {
    'files': {
        'live_index': {'md5': md5b(live_b), 'size': len(live_b),
                       'source': 'iwinv 49.247.211.241:/var/www/paljagyeol/index.html 읽기 전용 사본 @ 2026-12-27 15:07 KST (pages-repo 동일 md5)'},
        'v4_answer_first': {'md5': md5b(v4_b), 'size': len(v4_b),
                            'source': 'Discord 1586623478059110526 첨부 index_v4_answer_first.html'},
        'fix4_py': {'md5': md5b(fix4_b), 'size': len(fix4_b),
                    'source': 'Discord 1586623478059110526 첨부 fix4.py'},
        'answer_first_png': {'md5': md5b((IN / 'answer_first.png').read_bytes()),
                             'size': (IN / 'answer_first.png').stat().st_size},
        'rerun_fix4_on_live': {'md5': md5b(rerun_b), 'size': len(rerun_b)},
    },
    'md5_expected_v4': '504b80be1e83bfd0d189ce311ee71b6e',
    'md5_expected_live': '697f748651d82f5e81fd44026f973b67',
    'v4_md5_match': md5b(v4_b) == '504b80be1e83bfd0d189ce311ee71b6e',
    'live_md5_match': md5b(live_b) == '697f748651d82f5e81fd44026f973b67',
    'rerun_fix4_reproduces_v4_bytes': md5b(rerun_b) == md5b(v4_b),
    'size_delta_bytes': len(v4_b) - len(live_b),
    'live_lines': live.count('\n') + 1,
    'v4_lines': v4.count('\n') + 1,
}

# ---- unified diff (줄 단위) ----
patch = subprocess.run(['diff', '-u', str(IN / 'index.live_from_server.html'), str(IN / 'index_v4_answer_first.html')],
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
    elif cur is not None and (ln.startswith('+') or ln.startswith('-')) and not ln.startswith('+++') and not ln.startswith('---'):
        cur['lines'].append(ln[:1] + ln[1:])
res['hunk_count'] = len(hunks)
res['hunks_raw'] = [{'old_start': h['old_start'], 'old_len': h['old_len'], 'new_start': h['new_start'], 'new_len': h['new_len'],
                     'removed': sum(1 for x in h['lines'] if x[0] == '-'), 'added': sum(1 for x in h['lines'] if x[0] == '+'),
                     'old_first80': next((x[1:][:80] for x in h['lines'] if x[0] == '-'), ''),
                     'new_first80': next((x[1:][:80] for x in h['lines'] if x[0] == '+'), '')} for h in hunks]

# ---- 최소 변경 조각(문자 단위) 추출 ----
changes = []
for h in hunks:
    removed = [x[1:] for x in h['lines'] if x[0] == '-']
    added = [x[1:] for x in h['lines'] if x[0] == '+']
    if len(removed) == 1 and len(added) == 1:
        a, b = removed[0], added[0]
        i = 0
        while i < min(len(a), len(b)) and a[i] == b[i]:
            i += 1
        j = 0
        while j < min(len(a), len(b)) - i and a[-1 - j] == b[-1 - j]:
            j += 1
        old_sub, new_sub = a[i:len(a) - j], b[i:len(b) - j]
        changes.append({'kind': 'replace', 'old': old_sub, 'new': new_sub, 'line_in_hunk': h['old_start'],
                        'old_line_no': h['old_start'], 'new_line_no': h['new_start']})
    else:
        changes.append({'kind': 'block', 'old_start': h['old_start'], 'new_start': h['new_start'],
                        'removed': removed, 'added': added,
                        'old_len': sum(len(x) for x in removed), 'new_len': sum(len(x) for x in added)})

# 최소 조각 분류
CLASS = []


def classify(c):
    if c['kind'] == 'replace':
        o, n = c['old'], c['new']
        if o == 'm("lock")' and n == 'const go=m("prcards")||m("lock");' or ('prcards' in n and 'go.scrollIntoView' in n):
            return '② 버튼 클릭 시 가격 카드(#prcards)로 스크롤(기존 #lock top → #prcards)'
        if o == '' and 'try{pjAnsFirst(e)}catch(er){}' in n:
            return '① 결과 렌더 직후 pjAnsFirst(e) 호출(표지 뒤 답 카드 삽입)'
        if 'chipsByTopic' in n or n == '!T[key]&&':
            return '④ 학생·사업 고민 칩 분기(!T[key] 조건 추가)'
        if '학생' in n and '사업' in n and '[' in n:
            return '④ 학생·사업 고민 5개씩 신설'
        return 'UNCLASSIFIED'
    a = c['added']
    if len(a) == 1 and a[0].startswith('<style id="pjafcss">'):
        return '① 「고민에 먼저 답할게요」 카드 CSS(pjafcss)'
    if len(a) >= 3 and any('function pjAnsFirst(strip)' in x for x in a):
        return '① pjAnsFirst() 함수(표지 뒤 답 카드 + 9,900/990 버튼)'
    if any('"학생":[' in x for x in a) and any('"사업":[' in x for x in a):
        return '④ 학생·사업 고민 5개씩 신설'
    return 'UNCLASSIFIED'


for c in changes:
    c['class'] = classify(c)

# ---- 민감 영역 무변경 검증 ----
def block(s, start_marker, end_marker):
    i = s.find(start_marker)
    if i < 0:
        return None
    j = s.find(end_marker, i + len(start_marker))
    if j < 0:
        return None
    return s[i:j + len(end_marker)]


sens = {}
# 결제 URL
lat_live = re.findall(r'https://www\.latpeed\.com/[^\s"\'<>`)\\]+', live)
lat_v4 = re.findall(r'https://www\.latpeed\.com/[^\s"\'<>`)\\]+', v4)
sens['latpeed_urls_identical'] = (lat_live == lat_v4)
sens['latpeed_urls'] = sorted(set(lat_v4))
sens['latpeed_url_occurrences_live_v4'] = [len(lat_live), len(lat_v4)]
# prU 배열
prU = re.search(r'prU=\[[^\]]*\]', live).group(0)
sens['prU_identical'] = prU == re.search(r'prU=\[[^\]]*\]', v4).group(0)
sens['prU'] = prU
# ?draft= / pjDraftJoin / payGo
sens['draft_mentions_live_v4'] = [live.count('draft='), v4.count('draft=')]
sens['draft_param_regex_identical'] = ('/[?&]draft=/' in live) == ('/[?&]draft=/' in v4) and live.count('/[?&]draft=/') == v4.count('/[?&]draft=/')
pj_live = block(live, 'function pjDraftJoin(u)', 'function payGo(u)')
pj_v4 = block(v4, 'function pjDraftJoin(u)', 'function payGo(u)')
sens['pjDraftJoin_identical'] = pj_live == pj_v4 and pj_live is not None
sens['pjDraftJoin_md5'] = md5b(pj_live.encode()) if pj_live else None
pay_live = block(live, 'function payGo(u)', '\n')
pay_v4 = block(v4, 'function payGo(u)', '\n')
sens['payGo_identical'] = pay_live == pay_v4
# 신년(ny) 블록
nycss_live = block(live, '<style id="nypay">', '</style>')
nycss_v4 = block(v4, '<style id="nypay">', '</style>')
sens['nypay_style_identical'] = nycss_live == nycss_v4 and nycss_live is not None
sens['nypay_style_md5'] = md5b(nycss_live.encode()) if nycss_live else None
sens['ny_token_counts_live_v4'] = [len(re.findall(r'\bny[A-Z][A-Za-z0-9_]*', live)), len(re.findall(r'\bny[A-Z][A-Za-z0-9_]*', v4))]
sens['nyBuy_identical'] = block(live, 'id="nyBuy"', '>') == block(v4, 'id="nyBuy"', '>')
# 후기(reviews)
sens['reviews_markers_identical'] = all(live.count(k) == v4.count(k) for k in
                                        ['reviews_section.css?v=20261226b', 'reviews_section.js?v=20261226b', 'id="reviews"', 'rv-card'])
sens['reviews_js_block_identical'] = block(live, '<!-- 팔자결 실제 후기', '<!-- /팔자결 실제 후기') == block(v4, '<!-- 팔자결 실제 후기', '<!-- /팔자결 실제 후기') if '<!-- 팔자결 실제 후기' in live else None
# evjs 트래킹
ev_live = block(live, '<script id="evjs">', '</script>')
ev_v4 = block(v4, '<script id="evjs">', '</script>')
sens['evjs_block_identical'] = ev_live == ev_v4 and ev_live is not None
sens['evjs_md5'] = md5b(ev_live.encode()) if ev_live else None
# 개인정보 관련 문구
pv_keys = ['개인정보', 'privacy.html', '이용약관', 'terms.html']
sens['privacy_string_counts_live_v4'] = {k: [live.count(k), v4.count(k)] for k in pv_keys}
sens['privacy_counts_identical'] = all(live.count(k) == v4.count(k) for k in pv_keys)
# 외부 URL 집합
url_live = sorted(set(re.findall(r'https?://[^\s"\'<>`)\\]+', live)))
url_v4 = sorted(set(re.findall(r'https?://[^\s"\'<>`)\\]+', v4)))
sens['external_url_sets_identical'] = url_live == url_v4
sens['external_urls_added'] = [u for u in url_v4 if u not in url_live]
sens['external_urls_removed'] = [u for u in url_live if u not in url_v4]
# 스크립트/링크 태그
for tag in ['<script src=', '<link rel="stylesheet"']:
    sens['count_' + tag] = [live.count(tag), v4.count(tag)]
sens['script_src_sets_identical'] = sorted(re.findall(r'<script src="[^"]+"', live)) == sorted(re.findall(r'<script src="[^"]+"', v4))
sens['link_href_sets_identical'] = sorted(re.findall(r'<link[^>]+href="[^"]+"', live)) == sorted(re.findall(r'<link[^>]+href="[^"]+"', v4))
# style 태그 / id
sens['style_tag_counts_live_v4'] = [live.count('<style'), v4.count('<style')]
ids_live = set(re.findall(r'\bid="([^"]+)"', live))
ids_v4 = set(re.findall(r'\bid="([^"]+)"', v4))
sens['ids_added'] = sorted(ids_v4 - ids_live)
sens['ids_removed'] = sorted(ids_live - ids_v4)
sens['pjafcss_id_count_v4'] = v4.count('id="pjafcss"')
# PHP/서버 코드, 키 노출 등
sens['token_like_added'] = sorted(set(re.findall(r'[A-Za-z0-9_]*KEY[A-Za-z0-9_]*|token|secret', str([c.get('new', '') for c in changes]))))[:10]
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
sens['new_code_chars'] = [sum(len(x) for x in ([c.get('old', '')] if c['kind'] == 'replace' else c['removed'])) ,
                          sum(len(x) for x in ([c.get('new', '')] if c['kind'] == 'replace' else c['added']))]
# 의도된 4변경 외 변화 0: 모든 변경 조각이 UNCLASSIFIED 아님
res['changes'] = [{'kind': c['kind'], 'class': c['class'],
                   'old_snippet': (c.get('old') if c['kind'] == 'replace' else '(block %d lines)' % len(c['removed']))[:200],
                   'new_snippet': (c.get('new') if c['kind'] == 'replace' else '(block %d lines)' % len(c['added']))[:200],
                   'old_chars': (len(c['old']) if c['kind'] == 'replace' else c['old_len']),
                   'new_chars': (len(c['new']) if c['kind'] == 'replace' else c['new_len'])} for c in changes]
res['unclassified_count'] = sum(1 for c in changes if c['class'] == 'UNCLASSIFIED')
res['sensitive_checks'] = sens
res['all_sensitive_unchanged'] = all(v for k, v in sens.items() if isinstance(v, bool))
res['unintended_changes'] = 0 if (res['unclassified_count'] == 0 and res['all_sensitive_unchanged']) else None

(QA / 'diff_analysis.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print('hunks', res['hunk_count'], 'changes', len(changes), 'unclassified', res['unclassified_count'])
for c in res['changes']:
    print(' -', c['class'], '| old', c['old_chars'], 'new', c['new_chars'], '|', repr(c['new_snippet'][:70]))
print('sensitive booleans:', {k: v for k, v in sens.items() if isinstance(v, bool)})
print('new_code_scan:', sens['new_code_scan'])
print('ids_added', sens['ids_added'], 'ids_removed', sens['ids_removed'])
print('external_urls_added', sens['external_urls_added'], 'removed', sens['external_urls_removed'])
print('ALL_SENSITIVE_UNCHANGED', res['all_sensitive_unchanged'])
