# -*- coding: utf-8 -*-
"""v4_answer_first 로컬 서빙 + Playwright 390×844 무결제 검증 하네스(공용 모듈)."""
import http.server
import json
import os
import pathlib
import re
import socketserver
import threading
import time

os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.localroot/usr/lib/x86_64-linux-gnu:' +
                      os.environ.get('LD_LIBRARY_PATH', ''))
import requests  # noqa
from playwright.sync_api import sync_playwright  # noqa

W = pathlib.Path('/workspace/work/paljagyeol/v5-quick-pick-2026-12-27')
V5_BYTES = (W / 'inputs' / 'index_v5_quick_pick.html').read_bytes()
LIVE_ORIGIN = 'https://paljagyeol.com'
PORT = 8791
BASE = f'http://127.0.0.1:{PORT}/index.html'
UA = ('Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/131.0.0.0 Mobile Safari/537.36')

_CACHE = {}
_ASSET_LOG = []


class ProxyHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def _send(self, status, ctype, body):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if body:
            try:
                self.wfile.write(body)
            except Exception:
                pass

    def do_GET(self):
        path = self.path.split('?')[0]
        if path in ('/', '/index.html'):
            self._send(200, 'text/html; charset=utf-8', V5_BYTES)
            return
        if path == '/ev':
            _ASSET_LOG.append({'path': self.path, 'status': 204, 'src': 'local-204'})
            self._send(204, 'text/plain', b'')
            return
        if self.path in _CACHE:
            status, ctype, body = _CACHE[self.path]
        else:
            try:
                r = requests.get(LIVE_ORIGIN + self.path, timeout=30,
                                 headers={'User-Agent': 'Mozilla/5.0 (v5 qa proxy)'})
                status, ctype, body = r.status_code, r.headers.get('Content-Type', 'application/octet-stream'), r.content
            except Exception as e:  # noqa
                status, ctype, body = 502, 'text/plain', str(e).encode()
            _CACHE[self.path] = (status, ctype, body)
        _ASSET_LOG.append({'path': self.path, 'status': status, 'src': 'proxy-live'})
        self._send(status, ctype, body)


_server = None


def start_server():
    global _server
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    _server = socketserver.ThreadingTCPServer(('127.0.0.1', PORT), ProxyHandler)
    _server.daemon_threads = True
    threading.Thread(target=_server.serve_forever, daemon=True).start()
    return _server


DESKTOP_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
              'Chrome/131.0.0.0 Safari/537.36')


class Session:
    def __init__(self, pw, mock_draft=False, mock_code='QATEST01', mobile=True):
        self.pw = pw
        self.mock_draft = mock_draft
        self.mock_code = mock_code
        self.mobile = mobile
        self.browser = pw.chromium.launch(headless=True, args=['--no-sandbox', '--disable-dev-shm-usage'])
        if mobile:
            self.ctx = self.browser.new_context(
                viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2,
                user_agent=UA, locale='ko-KR', timezone_id='Asia/Seoul')
        else:
            self.ctx = self.browser.new_context(
                viewport={'width': 390, 'height': 844}, is_mobile=False, has_touch=False, device_scale_factor=2,
                user_agent=DESKTOP_UA, locale='ko-KR', timezone_id='Asia/Seoul')
        # 각 케이스 격리: 이전 방문의 '적던 정보' 초안(pj_back_v1)이 남아 pjask 모달이 뜨지 않게 함
        self.ctx.add_init_script("try{sessionStorage.removeItem('pj_back_v1')}catch(e){}")
        self.page = self.ctx.new_page()
        self.errs = {'pageerror': [], 'console': [], 'requestfailed': []}
        self.api = []          # api.paljagyeol.com 요청 기록
        self.drafts_posted = []
        self.reviews_gets = 0
        pg = self.page
        pg.on('pageerror', lambda e: self.errs['pageerror'].append(str(e)[:300]))
        pg.on('console', lambda m: self.errs['console'].append(m.text[:240]) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: self.errs['requestfailed'].append({'url': r.url[:160], 'err': str(r.failure)[:120]}))

        def api_route(route, request):
            url = request.url
            method = request.method
            self.api.append({'method': method, 'url': url[:200]})
            origin = request.headers.get('origin', '')
            cors = {
                'Access-Control-Allow-Origin': origin or '*',
                'Access-Control-Allow-Credentials': 'true',
                'Access-Control-Allow-Headers': 'content-type',
                'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                'Vary': 'Origin',
            }
            if method == 'OPTIONS':
                route.fulfill(status=204, headers=cors)
            elif method == 'POST' and url.split('?')[0].endswith('/api/drafts') and self.mock_draft:
                try:
                    body = json.loads(request.post_data or '{}')
                except Exception:
                    body = {'_raw': (request.post_data or '')[:500]}
                self.drafts_posted.append(body)
                route.fulfill(status=200, headers={**cors, 'Content-Type': 'application/json'},
                              body=json.dumps({'code': self.mock_code, 'expiresAt': '2026-12-28T07:00:00+00:00'}))
            elif method == 'GET' and '/api/' in url:
                route.continue_()
            else:
                # 라이브 서버에 어떤 쓰기도 보내지 않는다 — 차단 기록
                self.api.append({'BLOCKED': True, 'method': method, 'url': url[:200]})
                route.abort()

        pg.route('https://api.paljagyeol.com/**', api_route)
        # 외부 폰트/CDN 등은 그대로 허용 (continue), 127.0.0.1 은 로컬 서버로

    def reset_errs(self):
        self.errs = {'pageerror': [], 'console': [], 'requestfailed': []}

    def clean_errs(self):
        cons = [e for e in self.errs['console'] if 'Failed to load resource' not in e]
        res_fail = [e for e in self.errs['console'] if 'Failed to load resource' in e]
        return {'pageerror': list(self.errs['pageerror']), 'console': cons,
                'console_resource_fail_count': len(res_fail), 'requestfailed': list(self.errs['requestfailed'])}

    def close(self):
        try:
            self.browser.close()
        except Exception:
            pass


def goto_start(pg, session=None):
    pg.goto(BASE, wait_until='load', timeout=60000)
    try:
        pg.wait_for_function("()=>{const g=document.getElementById('gate'); return !g || g.hidden; }", timeout=10000)
    except Exception:
        pass
    pg.wait_for_timeout(500)
    # 페이지 이동으로 끊긴(ERR_ABORTED) 이전 페이지의 미완료 요청은 이 케이스의 오류가 아니므로 초기화
    if session is not None:
        session.reset_errs()


def fill_to_worry(pg, topic, stk, chip=None, worry=None, via='chip', session=None):
    """설문 → 상태 → 고민 단계까지. worry: 직접 입력, chip: 예시 칩 클릭."""
    goto_start(pg, session=session)
    pg.locator(f'#xtp button[data-t="{topic}"]').click()
    pg.wait_for_timeout(250)
    pg.fill('#xn', '검수')
    pg.fill('#xy', '1994')
    pg.fill('#xm', '07')
    pg.fill('#xd', '21')
    pg.locator('#xs button', has_text='여성').click()
    if topic == 'love':
        pg.locator('#xi button[data-v="m"]').click()
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울');
      if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));}
      document.getElementById('xpq').value='서울특별시';}""")
    pg.fill('#xti', '오전 9:10')
    pg.wait_for_timeout(200)
    pg.locator('#app [data-go]').first.click()
    pg.wait_for_timeout(700)
    pg.locator(f'#xa button[data-k="{stk}"]').click()
    pg.wait_for_timeout(250)
    pg.locator('#hnext1').click()
    pg.wait_for_timeout(500)
    if chip:
        pg.locator('#xq button', has_text=chip).first.click()
        pg.wait_for_timeout(250)
    elif worry:
        pg.fill('#xw', worry)
        pg.wait_for_timeout(250)
    # 고민 단계 → 결과
    pg.locator('#hq2 [data-go]').click()
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=30000)
    pg.wait_for_timeout(900)


def goto_hq(pg, topic, session=None):
    """표지 → 설문 → hq 1단계(상태 선택)까지."""
    goto_start(pg, session=session)
    pg.locator(f'#xtp button[data-t="{topic}"]').click()
    pg.wait_for_timeout(250)
    pg.fill('#xn', '검수')
    pg.fill('#xy', '1994')
    pg.fill('#xm', '07')
    pg.fill('#xd', '21')
    pg.locator('#xs button', has_text='여성').click()
    if topic == 'love':
        pg.locator('#xi button[data-v="m"]').click()
    pg.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='서울');
      if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));}
      document.getElementById('xpq').value='서울특별시';}""")
    pg.fill('#xti', '오전 9:10')
    pg.wait_for_timeout(200)
    pg.locator('#app [data-go]').first.click()
    pg.wait_for_selector('#hq1', timeout=10000)
    pg.wait_for_timeout(500)


def fill_to_worry_v5(pg, topic, stk, chip=None, worry=None, session=None):
    """v5 흐름: 상태 탭 → 자동 2단계 이동 → 칩/직접입력 → 결과."""
    goto_hq(pg, topic, session=session)
    pg.locator(f'#xa button[data-k="{stk}"]').click()
    if stk == 'etc':
        pg.wait_for_timeout(300)
        pg.fill('#xetc', '검수용 기타 상황')
        pg.locator('#hnext1').click()
    pg.wait_for_selector('#hq2:not([hidden])', timeout=5000)
    pg.wait_for_timeout(500)
    if chip:
        pg.locator('#xq button', has_text=chip).first.click()
        pg.wait_for_timeout(250)
    elif worry:
        pg.fill('#xw', worry)
        pg.wait_for_timeout(250)
    pg.locator('#hq2 [data-go]').click()
    pg.wait_for_function("()=>{const r=document.getElementById('result'); return r && !r.hidden && document.getElementById('prcards');}", timeout=30000)
    pg.wait_for_timeout(900)
