# -*- coding: utf-8 -*-
"""라이브 실측(읽기 전용 · GET/폼 조작만, 결제·저장 없음) — 무료 화면 생일 전송 여부 · 쿠키 여부.

https://paljagyeol.com/ (라이브 index 697f7486, 14:17 배포) 를 390×844 로 열어
  ① 첫 로드  ② 신년 무료 화면 1990-06-15 입력 → #nyGo  ③ 첫 화면 무료 1990-06-15 → 무료로 내 사주 펼치기
각 단계의 모든 네트워크 요청(URL·메서드·본문)과 쿠키/저장소를 기록한다.
결과: qa/live_privacy_probe.json
"""
import json
import os
import pathlib
import re
import time

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
QA = W / 'qa'
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' + os.environ.get('LD_LIBRARY_PATH', ''))
from playwright.sync_api import sync_playwright  # noqa: E402

out = {'probed_at': time.strftime('%Y-%m-%d %H:%M:%S KST'), 'url': 'https://paljagyeol.com/',
       'phases': {}, 'set_cookie_headers': [], 'all_requests': []}
reqs = []
phase = {'name': 'load'}


def on_request(r):
    try:
        pd = r.post_data
    except Exception:
        pd = None
    rec = {'phase': phase['name'], 'method': r.method, 'url': r.url[:300],
           'post_len': len(pd) if pd else 0, 'post_has_birth': bool(pd and re.search(r'1990|0615|"xy"|"nyY"', pd)),
           'url_has_birth': bool(re.search(r'1990|nyY|xy=1990', r.url))}
    if pd:
        # 생일이 없음을 확인하기 위한 필드 이름만(값은 저장하지 않음)
        try:
            j = json.loads(pd)
            rec['post_keys'] = sorted(j.keys()) if isinstance(j, dict) else type(j).__name__
            if isinstance(j, dict) and 'birth' in j and isinstance(j['birth'], dict):
                rec['birth_keys'] = sorted(j['birth'].keys())
        except Exception:
            rec['post_keys'] = None
    reqs.append(rec)


def on_response(r):
    try:
        sc = r.headers.get('set-cookie')
        if sc:
            out['set_cookie_headers'].append({'phase': phase['name'], 'url': r.url[:200], 'set_cookie': sc[:200]})
    except Exception:
        pass


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    page = ctx.new_page(); page.set_default_timeout(45000)
    page.on('request', on_request)
    page.on('response', on_response)
    page.goto('https://paljagyeol.com/', wait_until='domcontentloaded')
    page.wait_for_timeout(3000)
    out['phases']['load'] = {
        'cookies_after_load': ctx.cookies(),
        'document_cookie': page.evaluate('() => document.cookie'),
        'localStorage_keys': page.evaluate('() => Object.keys(localStorage)'),
        'sessionStorage_keys': page.evaluate('() => Object.keys(sessionStorage)'),
    }

    # ② 신년 무료 화면
    phase['name'] = 'newyear_free'
    try:
        page.evaluate("() => { location.hash = '#newyear'; }")
        page.wait_for_timeout(800)
        page.fill('#nyY', '1990'); page.fill('#nyM', '6'); page.fill('#nyD', '15')
        page.wait_for_timeout(300)
        page.click('#nyGo')
        page.wait_for_timeout(2500)
        out['phases']['newyear_free'] = {
            'result_visible': page.evaluate("() => { const r=document.getElementById('nyRes'); return !!(r && r.getClientRects().length && r.innerText.trim().length>50); }"),
            'result_chars': page.evaluate("() => { const r=document.getElementById('nyRes'); return r? r.innerText.length : 0; }"),
            'cookies': ctx.cookies(),
            'document_cookie': page.evaluate('() => document.cookie'),
            'localStorage_keys': page.evaluate('() => Object.keys(localStorage)'),
            'sessionStorage_keys': page.evaluate('() => Object.keys(sessionStorage)'),
        }
    except Exception as e:
        out['phases']['newyear_free'] = {'error': str(e)[:300]}

    # ③ 첫 화면 무료 사주
    phase['name'] = 'main_free'
    try:
        page.evaluate("() => { location.hash = ''; window.scrollTo(0, 0); }")
        page.wait_for_timeout(500)
        page.fill('#xy', '1990'); page.fill('#xm', '6'); page.fill('#xd', '15')
        page.wait_for_timeout(200)
        # 성별 남성 + 도시(서울) 선택
        try:
            page.evaluate("() => { const b=[...document.querySelectorAll('#xs button')].find(x=>x.textContent.includes('남성')); if(b) b.click(); }")
        except Exception:
            pass
        try:
            page.evaluate("() => { const s=document.getElementById('xp'); const o=[...s.options].find(x=>x.value && x.value.trim()); if(o){ s.value=o.value; s.dispatchEvent(new Event('change',{bubbles:true})); } }")
        except Exception:
            pass
        try:
            page.evaluate("() => { const b=document.querySelector('#xi button'); if(b) b.click(); }")
        except Exception:
            pass
        page.wait_for_timeout(200)
        page.evaluate("() => { const b=document.querySelector('button.gcta[data-go]'); if(b) b.click(); }")
        page.wait_for_timeout(3000)
        out['phases']['main_free'] = {
            'result_visible': page.evaluate("() => { const r=document.getElementById('result'); return !!(r && !r.hidden && r.getClientRects().length); }"),
            'visible_sections': page.evaluate("() => [...document.querySelectorAll('section')].filter(s=>s.getClientRects().length && s.getBoundingClientRect().height>100).map(s=>s.id||s.className).slice(0,5)"),
            'cookies': ctx.cookies(),
            'document_cookie': page.evaluate('() => document.cookie'),
            'localStorage_keys': page.evaluate('() => Object.keys(localStorage)'),
            'sessionStorage_keys': page.evaluate('() => Object.keys(sessionStorage)'),
        }
    except Exception as e:
        out['phases']['main_free'] = {'error': str(e)[:300]}

    browser.close()

out['all_requests'] = reqs
out['summary'] = {
    'total_requests': len(reqs),
    'any_request_with_birth': [r for r in reqs if r.get('url_has_birth') or r.get('post_has_birth')],
    'api_calls': [r for r in reqs if '/api/' in r['url'] or '/ev' in r['url']][:30],
    'ev_calls': [r['url'] for r in reqs if '/ev' in r['url']],
    'cookies_set_any': out['set_cookie_headers'],
    'third_party_hosts': sorted({r['url'].split('/')[2] for r in reqs if '://' in r['url'] and 'paljagyeol.com' not in r['url']}),
}
(QA / 'live_privacy_probe.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out['summary'], ensure_ascii=False, indent=1)[:4000])
print({k: {kk: vv for kk, vv in v.items() if kk != 'cookies'} for k, v in out['phases'].items()})
print('cookies', {k: (v.get('cookies') or []) for k, v in out['phases'].items()})
