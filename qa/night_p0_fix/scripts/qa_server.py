#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""야간 P0/P1 수정 사본 로컬 QA 서버 (라이브 무변경 · 127.0.0.1 전용).

- 정적: inputs/site (라이브 /var/www/paljagyeol 스냅샷) — 단, --patched 면 patched/index.html · patched/mongsil_library.js 사용
- API 모의: /api/auth/me · /api/auth/profile/birth · /api/library · /api/reviews · /api/drafts
  · /api/drafts 는 tests/pkg_v4/checkout/latpeed.parse_draft_input (v4 사본) 로 실제 검증한다.
  · /api/auth/kakao/login 은 카카오 취소를 흉내내어 next 로 되돌린다(?login=error&reason=cancel).
- 기록: __QA_STATS__ (경로별 호출 수) → GET /__qa/stats · POST /__qa/reset
  (Playwright 가 'POST /api/drafts 0건' 을 확인하는 데 쓴다)
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import secrets
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

W = pathlib.Path('/workspace/work/paljagyeol/night-p0-fix-v2-2026-12-26')
SITE = W / 'inputs/site'
PATCHED = W / 'patched'
PKG_V4 = pathlib.Path(os.environ.get('PJ_QA_PKG', str(W / 'tests/pkg_v4')))
if not (PKG_V4 / 'checkout' / '__init__.py').exists():
    PKG_V4 = W / 'tests/pkg_v4'

_lock = threading.Lock()
STATS: dict[str, int] = {}
LAST_DRAFTS: list[dict] = []


def _bump(key: str):
    with _lock:
        STATS[key] = STATS.get(key, 0) + 1


def _load_latpeed():
    sys.path.insert(0, str(PKG_V4))
    import checkout.latpeed as lp  # noqa
    return lp


class Handler(BaseHTTPRequestHandler):
    patched = False
    server_version = 'pj-qa/1.0'

    def log_message(self, fmt, *args):  # 조용히
        pass

    def _send(self, status: int, body: bytes, ctype: str = 'application/json; charset=utf-8', extra=None):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def _json(self, status: int, obj, extra=None):
        self._send(status, json.dumps(obj, ensure_ascii=False).encode('utf-8'), extra=extra)

    def _cookie(self, name: str) -> str:
        c = self.headers.get('Cookie') or ''
        for part in c.split(';'):
            if '=' in part:
                k, v = part.strip().split('=', 1)
                if k == name:
                    return v
        return ''

    def _serve_file(self, path: pathlib.Path, ctype: str | None = None):
        if not path.exists() or not path.is_file():
            self._json(404, {'error': {'code': 'NOT_FOUND', 'message': 'not found'}})
            return
        if ctype is None:
            ext = path.suffix.lower()
            ctype = {
                '.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8',
                '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
                '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
                '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.woff': 'font/woff',
                '.ttf': 'font/ttf', '.otf': 'font/otf', '.txt': 'text/plain; charset=utf-8',
            }.get(ext, 'application/octet-stream')
        self._send(200, path.read_bytes(), ctype)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        p = parsed.path
        if p == '/__qa/stats':
            with _lock:
                self._json(200, {'stats': dict(STATS), 'lastDrafts': list(LAST_DRAFTS)})
            return
        if p in ('/', '/index.html'):
            _bump('GET /')
            f = (PATCHED / 'index.html') if (self.patched and (PATCHED / 'index.html').exists()) else (SITE / 'index.html')
            self._serve_file(f, 'text/html; charset=utf-8')
            return
        if p == '/mongsil_library.js':
            _bump('GET /mongsil_library.js')
            f = (PATCHED / 'mongsil_library.js') if (self.patched and (PATCHED / 'mongsil_library.js').exists()) else (SITE / 'mongsil_library.js')
            self._serve_file(f, 'application/javascript; charset=utf-8')
            return
        if p == '/ev':
            _bump('GET /ev')
            self._send(204, b'', 'text/plain')
            return
        if p == '/api/auth/me':
            _bump('GET /api/auth/me')
            if self._cookie('pj_qa_me') == '1':
                self._json(200, {'loggedIn': True, 'enabled': True,
                                 'user': {'id': 9001, 'nickname': '테스트'}})
            else:
                self._json(200, {'loggedIn': False, 'enabled': True})
            return
        if p == '/api/auth/profile/birth':
            _bump('GET /api/auth/profile/birth')
            self._json(200, {'profile': None})
            return
        if p == '/api/auth/kakao/login':
            _bump('GET /api/auth/kakao/login')
            q = urllib.parse.parse_qs(parsed.query)
            nxt = (q.get('next') or ['/'])[0]
            # 카카오 로그인 취소를 흉내: next 로 되돌리며 login=error&reason=cancel
            sep = '&' if '?' in nxt else '?'
            loc = nxt + sep + 'login=error&reason=cancel'
            self._send(302, b'', 'text/plain', extra={'Location': loc})
            return
        if p == '/api/library':
            _bump('GET /api/library')
            if self._cookie('pj_qa_me') == '1':
                self._json(200, {'items': []})
            else:
                self._json(401, {'error': {'code': 'UNAUTHORIZED', 'message': '로그인이 필요해요.'}})
            return
        if p == '/api/reviews':
            _bump('GET /api/reviews')
            self._json(200, {'ok': True, 'total': 0, 'count': 0, 'average': 0, 'page': 1, 'size': 3, 'pages': 0, 'reviews': []})
            return
        if p == '/api/config':
            _bump('GET /api/config')
            self._json(200, {'ok': True})
            return
        if p == '/healthz':
            self._json(200, {'ok': True, 'mode': 'qa'})
            return
        if p.startswith('/api/'):
            _bump('GET ' + p)
            self._json(404, {'error': {'code': 'NOT_FOUND', 'message': 'not found'}})
            return
        # 정적 파일
        rel = urllib.parse.unquote(p.lstrip('/'))
        target = (SITE / rel).resolve()
        try:
            target.relative_to(SITE.resolve())
        except ValueError:
            self._json(403, {'error': {'code': 'FORBIDDEN', 'message': 'forbidden'}})
            return
        if target.is_dir():
            self._json(404, {'error': {'code': 'NOT_FOUND', 'message': 'not found'}})
            return
        _bump('GET static')
        self._serve_file(target)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        p = parsed.path
        if p == '/__qa/reset':
            with _lock:
                STATS.clear()
                LAST_DRAFTS.clear()
            self._json(200, {'ok': True})
            return
        if p == '/api/drafts':
            _bump('POST /api/drafts')
            n = int(self.headers.get('Content-Length') or 0)
            raw = self.rfile.read(n) if n else b''
            try:
                body = json.loads(raw.decode('utf-8') or '{}')
            except Exception:
                self._json(400, {'error': {'code': 'INVALID_JSON', 'message': '본문을 해석할 수 없어요.'}})
                return
            lp = _load_latpeed()
            try:
                payload = lp.parse_draft_input(body)
            except lp.DraftInputError as e:
                with _lock:
                    LAST_DRAFTS.append({'status': e.http_status, 'code': e.code, 'message': e.message,
                                        'topic': body.get('topic')})
                self._json(e.http_status, {'error': {'code': e.code, 'message': e.message}})
                return
            alphabet = lp.DRAFT_CODE_ALPHABET
            code = ''.join(secrets.choice(alphabet) for _ in range(8))
            with _lock:
                LAST_DRAFTS.append({'status': 200, 'code': code, 'topic': payload.get('topic')})
            self._json(200, {'code': code, 'expiresAt': '2026-12-27T23:59:59+09:00'})
            return
        if p == '/api/auth/logout':
            self._json(200, {'ok': True}, extra={'Set-Cookie': 'pj_qa_me=; Path=/; Max-Age=0'})
            return
        if p.startswith('/api/'):
            _bump('POST ' + p)
            self._json(404, {'error': {'code': 'NOT_FOUND', 'message': 'not found'}})
            return
        self._json(404, {'error': {'code': 'NOT_FOUND', 'message': 'not found'}})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--patched', action='store_true')
    ap.add_argument('--host', default='127.0.0.1')
    args = ap.parse_args()
    Handler.patched = args.patched
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(json.dumps({'ok': True, 'url': f'http://{args.host}:{args.port}', 'patched': args.patched}), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
