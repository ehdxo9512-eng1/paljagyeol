# -*- coding: utf-8 -*-
"""카카오 로그인(OAuth 2.0 Authorization Code) — 2026-12-26 사본 모듈.

- REST API 키 + 리다이렉트 URI 방식만 쓴다(JS SDK 없음 → 스크립트 로딩·CSP 부담 0).
- 키는 **환경변수 이름으로만** 읽는다(os.environ.get). 값은 로그·파일·응답에 남기지 않는다.
      KAKAO_REST_API_KEY, KAKAO_CLIENT_SECRET, KAKAO_ADMIN_KEY,
      KAKAO_REDIRECT_URI, SESSION_SECRET, SESSION_TTL_DAYS,
      KAKAO_LOGIN_ENABLED(기본 0 → 라우트 404), KAKAO_MOCK(로컬 테스트 전용 1),
      KAKAO_COOKIE_SECURE(기본: mock이면 0, 아니면 1)
- 카카오에서 받는 정보: 회원번호(숫자) · 닉네임. **딱 이 둘만.**
  · 2026-12-26 형준님 최종 승인([#25791]): 처리방침(회원번호·닉네임)과 맞춰 프로필 사진은
    요청(scope)하지도, 읽지도, 저장하지도 않는다 → profile_image_url 은 항상 NULL.
    인가 URL 의 scope 는 `profile_nickname` 으로 고정한다.
  · 이메일은 비즈앱 전환이 안 돼 있어 받지 않는다(컬럼만 준비, NULL).
- 토큰(access/refresh)은 저장하지 않고 버린다. 로그인 뒤 카카오 API는 unlink(어드민 키)뿐.
- 세션 쿠키 `pj_session`: HttpOnly · SameSite=Lax · Path=/ · Max-Age=30일(2592000) · Secure(운영).
  DB에는 세션 토큰 원문이 아니라 SHA-256 해시만 저장한다.
- CSRF: OAuth `state`는 HMAC 서명 + 10분 만료 + 쿠키 대조. POST(logout/unlink)는 Origin 확인.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import html
import json
import logging
import os
import secrets
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

from flask import Blueprint, Response, jsonify, redirect, request

import re as _re

from . import config, db, kakao_schema

log = logging.getLogger("kakao-auth")

_schema_ready = False


def _ensure_schema():
    """users/sessions/order_owners/user_birth_profiles 가 없으면 만든다(멱등 · 기존 테이블 무변경)."""
    global _schema_ready
    if not _schema_ready:
        kakao_schema.ensure_kakao_schema_at(db.db_path())
        _schema_ready = True

bp = Blueprint("kakao_auth", __name__)

DEFAULT_REDIRECT_URI = "https://api.paljagyeol.com/api/auth/kakao/callback"
DEFAULT_NEXT = "/?tab=library"
#: 2026-12-26 핫픽스 — 콜백은 api.paljagyeol.com 에서 끝나므로 복귀는 사이트 절대 URL 로 보낸다.
#: (상대 경로 "/?tab=library" 를 그대로 보내면 브라우저가 api 서브도메인에 머물러
#:  체크아웃 404 "결제 화면을 준비하고 있어요" 페이지가 떴다.)
DEFAULT_SITE_ORIGIN = "https://paljagyeol.com"
STATE_TTL_SECONDS = 600
STATE_COOKIE = "pj_oauth_state"
STATE_COOKIE_PATH = "/api/auth/kakao"
SESSION_COOKIE = "pj_session"
SESSION_COOKIE_PATH = "/"
KAKAO_AUTHORIZE_URL = "https://kauth.kakao.com/oauth/authorize"
KAKAO_TOKEN_URL = "https://kauth.kakao.com/oauth/token"
KAKAO_ME_URL = "https://kapi.kakao.com/v2/user/me"
KAKAO_UNLINK_URL = "https://kapi.kakao.com/v1/user/unlink"
HTTP_TIMEOUT = 8

#: 로컬 모의 OAuth(KAKAO_MOCK=1) 프로필 사진 — staging 정적 경로. 운영에서는 쓰이지 않는다.
MOCK_PROFILE_IMAGE = os.environ.get("KAKAO_MOCK_PROFILE_IMAGE",
                                    "/staging/assets/mongsil/cloud_dosa_transparent.png")
_MOCK_USERS = {
    "u1": {"kakao_id": "900000001", "nickname": "초롱"},
    "u2": {"kakao_id": "900000002", "nickname": "둘째"},
}


class KakaoError(Exception):
    def __init__(self, code: str, status: int = 0):
        super().__init__(code)
        self.code = code
        self.status = status


# ---------------------------------------------------------------------------
# 환경 읽기 (값을 절대 출력하지 않는다)
# ---------------------------------------------------------------------------
def _env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def _truthy(v) -> bool:
    return str(v).strip().lower() in ("1", "true", "yes", "on")


def is_mock() -> bool:
    return _truthy(_env("KAKAO_MOCK", "0"))


def is_enabled() -> bool:
    """KAKAO_LOGIN_ENABLED=1 이면 켜짐(기본 0 → 관련 라우트 전부 404). KAKAO_MOCK=1 은 로컬 전용. """
    if is_mock():
        return True
    return _truthy(_env("KAKAO_LOGIN_ENABLED", "0"))


def is_configured() -> bool:
    if is_mock():
        return True
    return bool(_env("KAKAO_REST_API_KEY")) and bool(_env("KAKAO_CLIENT_SECRET")) and bool(_env("SESSION_SECRET"))


def session_secret() -> str:
    s = _env("SESSION_SECRET")
    if s:
        return s
    if is_mock():
        return "mock-local-session-secret-not-for-production"
    return ""


def session_ttl_days() -> int:
    try:
        v = int(_env("SESSION_TTL_DAYS", "30") or "30")
    except ValueError:
        v = 30
    return max(1, min(v, 365))


def redirect_uri() -> str:
    return _env("KAKAO_REDIRECT_URI", DEFAULT_REDIRECT_URI)


def cookie_secure() -> bool:
    """운영은 항상 Secure. 로컬 mock(HTTP)만 기본 0 — KAKAO_COOKIE_SECURE 로 강제 가능."""
    v = _env("KAKAO_COOKIE_SECURE", "")
    if v:
        return _truthy(v)
    return not is_mock()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _connect() -> sqlite3.Connection:
    c = sqlite3.connect(db.db_path(), timeout=30)
    c.row_factory = sqlite3.Row
    return c


def _error(code: str, message: str, status: int = 400):
    return jsonify({"error": {"code": code, "message": message}}), status


def _no_store(resp):
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["Pragma"] = "no-cache"
    return resp


# ---------------------------------------------------------------------------
# next(돌아갈 주소) 검증 — 같은 사이트 경로만 허용
# ---------------------------------------------------------------------------
def site_origin() -> str:
    """복귀 리다이렉트의 기준 도메인(예: https://paljagyeol.com).

    SITE_ORIGIN 이 있으면 그 값. 없으면 운영(비-mock)은 DEFAULT_SITE_ORIGIN,
    로컬·스테이징 모의 테스트(KAKAO_MOCK=1)는 ""(상대 경로 유지).
    """
    v = _env("SITE_ORIGIN", "")
    if v:
        return v.rstrip("/")
    if is_mock():
        return ""
    return DEFAULT_SITE_ORIGIN


def site_url(path: str) -> str:
    """같은 사이트 경로 → 사이트 절대 URL(운영) / 경로 그대로(로컬 mock)."""
    n = normalize_next(path)
    o = site_origin()
    return (o + n) if o else n


def cookie_domain() -> str:
    """세션 쿠키 Domain(예: .paljagyeol.com). 비어 있으면 호스트 전용 쿠키."""
    return _env("KAKAO_COOKIE_DOMAIN", "")


def normalize_next(next_url, default: str = DEFAULT_NEXT) -> str:
    """'/'로 시작하는 같은 사이트 경로만 허용. '//', 'http', '\\' 차단 → 기본값."""
    if not isinstance(next_url, str):
        return default
    n = next_url.strip()
    if not n or len(n) > 512 or not n.startswith("/") or n.startswith("//"):
        return default
    if "\\" in n or "\r" in n or "\n" in n or "\t" in n or "://" in n:
        return default
    try:
        dec = urllib.parse.unquote(n)
    except Exception:
        return default
    if dec.startswith("//") or "://" in dec or "\\" in dec:
        return default
    return n


# ---------------------------------------------------------------------------
# state — HMAC 서명 · 10분 만료
# ---------------------------------------------------------------------------
def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _sign(raw: str) -> str:
    return hmac.new(session_secret().encode("utf-8"), raw.encode("ascii"), hashlib.sha256).hexdigest()[:32]


def make_state(next_url: str = "/") -> str:
    payload = {"n": normalize_next(next_url), "t": int(time.time()), "r": secrets.token_urlsafe(12)}
    raw = _b64e(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    return raw + "." + _sign(raw)


def verify_state(state) -> dict | None:
    """서명·만료 확인. 통과하면 {"n": next, "t": ts, "r": nonce}, 아니면 None."""
    try:
        if not state or not isinstance(state, str) or "." not in state:
            return None
        raw, sig = state.rsplit(".", 1)
        if not session_secret():
            return None
        if not hmac.compare_digest(_sign(raw), sig):
            return None
        payload = json.loads(_b64d(raw).decode("utf-8"))
        t = int(payload.get("t") or 0)
        if t <= 0 or int(time.time()) - t > STATE_TTL_SECONDS:
            return None
        if int(payload.get("t") or 0) - int(time.time()) > 60:   # 미래 시각 위조 방지
            return None
        payload["n"] = normalize_next(payload.get("n"))
        return payload
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 카카오 HTTP (REST) + 모의 어댑터(KAKAO_MOCK=1 — 로컬 전용)
# ---------------------------------------------------------------------------
def _http_json(url: str, data: dict | None = None, headers: dict | None = None, timeout: int = HTTP_TIMEOUT):
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers or {},
                                 method="POST" if body is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace") or "{}"
            return int(r.status), json.loads(raw)
    except urllib.error.HTTPError as e:
        try:
            j = json.loads(e.read().decode("utf-8", "replace") or "{}")
        except Exception:
            j = {}
        return int(e.code), j if isinstance(j, dict) else {}
    except Exception:
        return 0, {}


def build_authorize_url(state: str, redirect_uri_: str | None = None) -> str:
    q = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": _env("KAKAO_REST_API_KEY"),
        "redirect_uri": redirect_uri_ or redirect_uri(),
        "state": state,
        # 2026-12-26 [#25791]: 처리방침과 맞춘 scope — 닉네임만 요청(프로필 사진·이메일 요청 안 함)
        "scope": "profile_nickname",
    })
    return KAKAO_AUTHORIZE_URL + "?" + q


def _mock_profile(key: str, with_image: bool) -> dict:
    base = _MOCK_USERS.get(key)
    if base:
        kakao_id, nickname = base["kakao_id"], base["nickname"]
    else:
        num = 900000000 + int(hashlib.sha256(str(key).encode("utf-8")).hexdigest()[:8], 16) % 90000000
        kakao_id, nickname = str(num), "게스트" + str(key)[:8]
    # 2026-12-26 [#25791]: 모의 어댑터도 프로필 사진을 넘기지 않는다(운영과 같은 동작)
    return {"kakao_id": kakao_id, "nickname": nickname, "profile_image_url": None}


def exchange_code(code: str) -> dict:
    """인가 코드 → access_token. KAKAO_MOCK=1 이면 'mock:<user>:<withimg|noimg>' 를 그대로 토큰으로."""
    if is_mock():
        if not str(code).startswith("mock:"):
            raise KakaoError("invalid_mock_code")
        return {"access_token": str(code), "token_type": "bearer"}
    st, j = _http_json(KAKAO_TOKEN_URL, data={
        "grant_type": "authorization_code",
        "client_id": _env("KAKAO_REST_API_KEY"),
        "redirect_uri": redirect_uri(),
        "code": code,
        "client_secret": _env("KAKAO_CLIENT_SECRET"),
    }, headers={"Content-Type": "application/x-www-form-urlencoded;charset=utf-8"})
    if st != 200 or not j.get("access_token"):
        raise KakaoError("token_exchange_failed", st)
    return j


def fetch_user(access_token: str) -> dict:
    """access_token → {kakao_id, nickname, profile_image_url(=항상 None)}.

    2026-12-26 [#25791]: 회원번호·닉네임만 받는다 — 응답에 프로필 사진이 들어와도 읽지도, 저장하지도 않는다.
    """
    if is_mock():
        parts = str(access_token).split(":")
        key = parts[1] if len(parts) > 1 and parts[1] else "u1"
        return _mock_profile(key, False)
    st, j = _http_json(KAKAO_ME_URL, headers={"Authorization": "Bearer " + access_token})
    if st != 200 or not j.get("id"):
        raise KakaoError("user_fetch_failed", st)
    acc = j.get("kakao_account") or {}
    prof = acc.get("profile") or {}
    nickname = str(prof.get("nickname") or "").strip()[:40] or "카카오 사용자"
    return {"kakao_id": str(j["id"]), "nickname": nickname, "profile_image_url": None}


def unlink_kakao(kakao_id: str) -> bool:
    """카카오 연결 해제(어드민 키 · 서버 전용). KAKAO_MOCK=1 이면 네트워크 없이 성공."""
    if is_mock():
        return True
    key = _env("KAKAO_ADMIN_KEY")
    if not key:
        raise KakaoError("admin_key_missing")
    st, _ = _http_json(KAKAO_UNLINK_URL, data={"target_id_type": "user_id", "target_id": str(kakao_id)},
                       headers={"Authorization": "KakaoAK " + key,
                                "Content-Type": "application/x-www-form-urlencoded;charset=utf-8"})
    return st == 200


# ---------------------------------------------------------------------------
# 사용자·세션 저장
# ---------------------------------------------------------------------------
def _upsert_user(prof: dict) -> dict:
    now = _now()
    kid = str(prof["kakao_id"])
    c = _connect()
    try:
        row = c.execute("SELECT id FROM users WHERE kakao_id=?", (kid,)).fetchone()
        if row:
            # [#25791] 프로필 사진은 저장하지 않는다 — 항상 NULL
            c.execute("UPDATE users SET nickname=?, profile_image_url=NULL, updated_at=?, withdrawn_at=NULL WHERE id=?",
                      (prof.get("nickname"), now, row["id"]))
            uid = row["id"]
        else:
            cur = c.execute(
                "INSERT INTO users(kakao_id, nickname, profile_image_url, email, created_at, updated_at) "
                "VALUES(?,?,?,?,?,?)",
                (kid, prof.get("nickname"), None, None, now, now))
            uid = cur.lastrowid
        c.commit()
        r = c.execute("SELECT id, kakao_id, nickname, profile_image_url, created_at FROM users WHERE id=?",
                      (uid,)).fetchone()
        return dict(r)
    finally:
        c.close()


def new_session_token() -> tuple[str, str]:
    """(쿠키 원문, SHA-256 해시). DB에는 해시만 저장한다."""
    raw = secrets.token_urlsafe(32)
    return raw, hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _token_hash(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _ua_hash() -> str | None:
    ua = request.headers.get("User-Agent") or ""
    if not ua:
        return None
    return hashlib.sha256(ua.encode("utf-8", "replace")).hexdigest()[:16]


def create_session(user_id: int, token_hash: str) -> str:
    now = datetime.now(timezone.utc)
    created = now.isoformat(timespec="seconds")
    expires = (now + timedelta(days=session_ttl_days())).isoformat(timespec="seconds")
    c = _connect()
    try:
        c.execute("INSERT INTO sessions(token_hash, user_id, created_at, expires_at, last_seen_at, ua_hash) "
                  "VALUES(?,?,?,?,?,?)", (token_hash, user_id, created, expires, created, _ua_hash()))
        c.execute("DELETE FROM sessions WHERE expires_at <= ?", (_now(),))   # 만료 세션 정리
        c.commit()
    finally:
        c.close()
    return expires


def get_session_user(raw_token: str | None) -> dict | None:
    """쿠키 원문 → sessions·users 조회(만료·탈퇴 컷). 반환: {id, kakaoId, nickname, profileImage, createdAt}."""
    if not raw_token:
        return None
    th = _token_hash(raw_token)
    now = _now()
    c = _connect()
    try:
        r = c.execute(
            "SELECT s.expires_at, s.last_seen_at, u.id AS uid, u.kakao_id, u.nickname, u.profile_image_url, "
            "u.created_at, u.withdrawn_at FROM sessions s JOIN users u ON u.id = s.user_id "
            "WHERE s.token_hash=?", (th,)).fetchone()
        if not r:
            return None
        if r["withdrawn_at"] or not r["expires_at"] or r["expires_at"] <= now:
            c.execute("DELETE FROM sessions WHERE token_hash=?", (th,))
            c.commit()
            return None
        # last_seen_at 은 1시간에 한 번만 갱신(쓰기 최소화)
        try:
            prev = datetime.fromisoformat(r["last_seen_at"]) if r["last_seen_at"] else None
            if prev is None or (datetime.now(timezone.utc) - prev).total_seconds() > 3600:
                c.execute("UPDATE sessions SET last_seen_at=? WHERE token_hash=?", (now, th))
                c.commit()
        except Exception:
            pass
        return {"id": r["uid"], "kakaoId": r["kakao_id"], "nickname": r["nickname"],
                "profileImage": r["profile_image_url"], "createdAt": r["created_at"]}
    finally:
        c.close()


def session_cookie_values() -> list:
    """요청에 실린 pj_session 쿠키 값 전부(순서 유지 · 빈 값·중복 제거).

    2026-12-26 핫픽스 — 같은 이름(pj_session) 쿠키가 두 개면(호스트 전용 api.paljagyeol.com
    옛 쿠키 + Domain=.paljagyeol.com 새 쿠키) 브라우저는 둘 다 보낸다(오래된 것 먼저).
    request.cookies.get() 은 첫 값만 읽으므로 무효한 옛 세션을 보고 로그아웃으로 판정했다.
    """
    try:
        vals = list(request.cookies.getlist(SESSION_COOKIE))
    except Exception:
        vals = []
    if not vals:
        v = request.cookies.get(SESSION_COOKIE)
        if v:
            vals = [v]
    out = []
    for v in vals:
        if v and v not in out:
            out.append(v)
    return out


def current_user() -> dict | None:
    """쿠키에 pj_session 이 여러 개면 살아 있는 세션을 찾을 때까지 차례로 확인한다."""
    for raw in session_cookie_values():
        u = get_session_user(raw)
        if u:
            return u
    return None


def delete_session(raw_token: str | None) -> None:
    if not raw_token:
        return
    c = _connect()
    try:
        c.execute("DELETE FROM sessions WHERE token_hash=?", (_token_hash(raw_token),))
        c.commit()
    finally:
        c.close()


def purge_expired_sessions() -> int:
    c = _connect()
    try:
        cur = c.execute("DELETE FROM sessions WHERE expires_at <= ?", (_now(),))
        c.commit()
        return cur.rowcount
    finally:
        c.close()


def user_has_active_session(user_id: int) -> bool:
    c = _connect()
    try:
        r = c.execute("SELECT 1 FROM sessions WHERE user_id=? AND expires_at > ? LIMIT 1",
                      (user_id, _now())).fetchone()
        return bool(r)
    finally:
        c.close()


# ---------------------------------------------------------------------------
# 쿠키
# ---------------------------------------------------------------------------
def session_cookie_kwargs() -> dict:
    kw = {"max_age": session_ttl_days() * 86400, "path": SESSION_COOKIE_PATH,
          "httponly": True, "samesite": "Lax", "secure": cookie_secure()}
    d = cookie_domain()
    if d:
        kw["domain"] = d
    return kw


def set_session_cookie(resp, raw_token: str):
    resp.set_cookie(SESSION_COOKIE, raw_token, **session_cookie_kwargs())
    return resp


def clear_session_cookie(resp):
    kw = {"path": SESSION_COOKIE_PATH, "httponly": True, "samesite": "Lax", "secure": cookie_secure()}
    d = cookie_domain()
    if d:
        kw["domain"] = d
    resp.delete_cookie(SESSION_COOKIE, **kw)
    return resp


def clear_legacy_host_cookie(resp):
    """호스트 전용(api.paljagyeol.com) pj_session 쿠키도 함께 지운다(2026-12-26 핫픽스).

    Domain=.paljagyeol.com 을 쓰기 전(09:00 로그인)에 저장된 호스트 전용 쿠키는 같은 이름의
    다른 쿠키로 남아 브라우저가 함께 보낸다. Domain 속성 없이 지우면 이 응답의 호스트
    (api.paljagyeol.com) 전용 쿠키만 지우고 Domain 쿠키는 그대로 둔다.
    """
    kw = {"path": SESSION_COOKIE_PATH, "httponly": True, "samesite": "Lax", "secure": cookie_secure()}
    resp.delete_cookie(SESSION_COOKIE, **kw)
    return resp


def set_state_cookie(resp, state: str):
    resp.set_cookie(STATE_COOKIE, state, max_age=STATE_TTL_SECONDS, path=STATE_COOKIE_PATH,
                    httponly=True, samesite="Lax", secure=cookie_secure())
    return resp


def clear_state_cookie(resp):
    resp.delete_cookie(STATE_COOKIE, path=STATE_COOKIE_PATH, httponly=True,
                       samesite="Lax", secure=cookie_secure())
    return resp


# ---------------------------------------------------------------------------
# CSRF (POST) — Origin 확인. Origin 헤더가 있으면 같은 호스트이거나 ALLOWED_ORIGINS만.
# ---------------------------------------------------------------------------
def csrf_origin_ok() -> bool:
    origin = (request.headers.get("Origin") or "").strip().rstrip("/")
    if not origin:
        return True   # 브라우저가 아닌 요청(테스트·서버 간). 쿠키는 SameSite=Lax 라 교차 사이트 POST엔 안 실린다.
    if origin == request.host_url.rstrip("/"):
        return True
    allowed = [o.strip().rstrip("/") for o in _env("ALLOWED_ORIGINS", "").split(",") if o.strip()]
    if not allowed:
        allowed = [o.strip().rstrip("/") for o in config.env("ALLOWED_ORIGINS", "").split(",") if o.strip()]
    return origin in allowed


def _wants_html() -> bool:
    return "text/html" in (request.headers.get("Accept") or "")


def _html_page(title: str, body: str, status: int = 200) -> Response:
    doc = (
        "<!doctype html><html lang='ko'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>" + html.escape(title) + "</title>"
        "<style>body{margin:0;background:#070a14;color:#f7ece4;font-family:sans-serif;display:flex;"
        "align-items:center;justify-content:center;min-height:100vh;padding:24px;text-align:center}"
        "a{color:#f4cd88}p{line-height:1.6}</style></head><body><div>" + body + "</div></body></html>"
    )
    resp = Response(doc, status=status, mimetype="text/html")
    return _no_store(resp)


def _with_query(url: str, **params) -> str:
    p = urllib.parse.urlsplit(url)
    q = dict(urllib.parse.parse_qsl(p.query, keep_blank_values=True))
    q.update({k: v for k, v in params.items() if v is not None})
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode(q), p.fragment))


# ---------------------------------------------------------------------------
# 라우트
# ---------------------------------------------------------------------------
def _login_disabled():
    return _error("NOT_FOUND", "없는 API입니다.", 404)


@bp.get("/api/auth/kakao/login")
def kakao_login():
    """로그인 시작 — state 쿠키 설정 후 카카오 인가 화면(또는 로컬 모의 화면)으로 302."""
    if not is_enabled():
        return _login_disabled()
    if not is_configured():
        return _error("KAKAO_NOT_CONFIGURED", "카카오 로그인 설정이 아직 준비되지 않았어요.", 503)

    nxt = normalize_next(request.args.get("next"))
    state = make_state(nxt)
    if is_mock():
        mock_user = (request.args.get("mock_user") or "u1").strip()[:16] or "u1"
        q = urllib.parse.urlencode({"state": state, "mock_user": mock_user})
        target = "/api/auth/kakao/mock-authorize?" + q
    else:
        target = build_authorize_url(state, redirect_uri())
    resp = redirect(target, code=302)
    set_state_cookie(resp, state)
    log.info("[kakao] login start mock=%s", is_mock())
    return _no_store(resp)


@bp.get("/api/auth/kakao/mock-authorize")
def kakao_mock_authorize():
    """로컬 테스트 전용(KAKAO_MOCK=1) 모의 동의 화면. 운영에선 404."""
    if not is_mock() or not is_enabled():
        return _login_disabled()
    state = request.args.get("state") or ""
    if not state or not hmac.compare_digest(request.cookies.get(STATE_COOKIE) or "", state):
        return _html_page("로그인 요청 오류", "<p>로그인 요청이 올바르지 않아요. 팔자결로 돌아가 다시 시도해 주세요.</p>", 400)
    payload = verify_state(state)
    if not payload:
        return _html_page("로그인 요청 만료", "<p>로그인 요청이 만료됐어요. 팔자결로 돌아가 다시 시도해 주세요.</p>", 400)
    mu = urllib.parse.quote((request.args.get("mock_user") or "u1").strip()[:16] or "u1")
    st = urllib.parse.quote(state)
    base = "/api/auth/kakao/callback?state=" + st + "&code="
    body = (
        "<p style='display:inline-block;margin:0 0 14px;padding:4px 10px;border:1px solid #f4cd8866;"
        "border-radius:99px;font-size:12px;color:#f4cd88'>로컬 테스트용 모의 카카오 로그인 · KAKAO_MOCK=1</p>"
        "<h1 style='font-size:20px'>팔자결에 카카오 계정으로 로그인</h1>"
        "<p style='color:#b9a8a0;font-size:13px'>이 화면은 실제 카카오가 아니에요. 로컬 사본에서만 보여요.</p>"
        "<p><a id='mockConsent' href='" + base + urllib.parse.quote("mock:" + urllib.parse.unquote(mu) + ":withimg", safe="")
        + "' style='display:block;padding:14px 18px;border-radius:12px;background:#FEE500;color:#191600;"
        "font-weight:700;text-decoration:none'>동의하고 계속하기 (회원번호 · 닉네임)</a></p>"
        "<p style='font-size:12px;color:#8c8aa0'>회원번호·닉네임만 받아요. 프로필 사진·이메일은 받지 않아요.</p>" 
    )
    return _html_page("모의 카카오 로그인", body, 200)


@bp.get("/api/auth/kakao/callback")
def kakao_callback():
    """카카오 콜백 — state 검증 → 토큰 교환 → 회원 조회 → 세션 쿠키 → next 로 302."""
    if not is_enabled():
        return _login_disabled()
    if not is_configured():
        return _error("KAKAO_NOT_CONFIGURED", "카카오 로그인 설정이 아직 준비되지 않았어요.", 503)

    state = request.args.get("state") or ""
    cookie_state = request.cookies.get(STATE_COOKIE) or ""
    payload = verify_state(state)
    if not payload or not cookie_state or not hmac.compare_digest(cookie_state, state):
        log.info("[kakao] callback rejected: invalid state")
        if site_origin():
            # 2026-12-26 핫픽스 — api 서브도메인에 머물지 않고 사이트로 돌려보낸다.
            back = site_url(payload["n"] if payload else DEFAULT_NEXT)
            resp = redirect(_with_query(back, login="error", reason="state"), code=302)
            clear_state_cookie(resp)
            return _no_store(resp)
        if _wants_html():
            return _html_page("로그인 요청 만료",
                              "<h1>로그인 요청이 만료됐어요</h1><p>팔자결로 돌아가 다시 시도해 주세요.</p>"
                              "<p><a href='" + html.escape(site_url(payload["n"] if payload else DEFAULT_NEXT)) + "'>돌아가기</a></p>", 400)
        return _error("INVALID_STATE", "로그인 요청이 만료되었거나 올바르지 않아요. 다시 시도해 주세요.", 400)

    nxt = payload["n"] or DEFAULT_NEXT
    back = site_url(nxt)   # 항상 사이트 절대 URL(운영) — api.paljagyeol.com 404 방지

    # 사용자가 동의 화면에서 취소·거부한 경우
    if request.args.get("error"):
        resp = redirect(_with_query(back, login="error", reason="kakao"), code=302)
        clear_state_cookie(resp)
        return _no_store(resp)

    code = (request.args.get("code") or "").strip()
    if not code:
        resp = redirect(_with_query(back, login="error", reason="kakao"), code=302)
        clear_state_cookie(resp)
        return _no_store(resp)

    try:
        tok = exchange_code(code)
        prof = fetch_user(tok["access_token"])
    except KakaoError as e:
        log.warning("[kakao] callback failed: %s", e.code)   # 사유 코드만(개인정보 0)
        resp = redirect(_with_query(back, login="error", reason="kakao"), code=302)
        clear_state_cookie(resp)
        return _no_store(resp)

    user = _upsert_user(prof)
    raw_token, token_hash = new_session_token()
    create_session(user["id"], token_hash)
    resp = redirect(back, code=302)
    set_session_cookie(resp, raw_token)
    # 2026-12-26 핫픽스 — 예전에 남은 호스트 전용(api) pj_session 쿠키를 함께 지워 중복을 없앤다.
    clear_legacy_host_cookie(resp)
    clear_state_cookie(resp)
    log.info("[kakao] login ok user_id=%s", user["id"])   # 닉네임·사진·kid 로그 금지
    return _no_store(resp)


@bp.get("/api/auth/me")
def auth_me():
    """현재 로그인 상태. 캐시 금지. 로그인 안 했으면 200 {loggedIn:false, enabled:bool}.

    enabled = KAKAO_LOGIN_ENABLED(카카오 로그인이 켜져 있는지). 꺼져 있으면(enabled:false)
    프론트가 카카오 버튼·「로그인 전」 배지·번호 연결 칸·평생 보관 문구를 숨긴다.
    다시 켤 때는 env KAKAO_LOGIN_ENABLED=1 만 바꾸면 코드 수정 없이 되돌아온다.
    """
    if not is_enabled():
        resp = jsonify({"loggedIn": False, "enabled": False})
        return _no_store(resp)
    u = current_user()
    if not u:
        resp = jsonify({"loggedIn": False, "enabled": True})
        return _no_store(resp)
    resp = jsonify({"loggedIn": True, "enabled": True, "user": {
        "id": u["id"], "nickname": u["nickname"], "profileImage": u["profileImage"],
        "createdAt": u["createdAt"],
    }})
    return _no_store(resp)


@bp.post("/api/auth/logout")
def auth_logout():
    """로그아웃 — 세션 행 삭제 + 쿠키 만료. 카카오 쪽 연결은 유지."""
    if not is_enabled():
        return _login_disabled()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    for _raw in session_cookie_values():
        delete_session(_raw)
    resp = jsonify({"ok": True})
    clear_session_cookie(resp)
    clear_legacy_host_cookie(resp)
    return _no_store(resp)


@bp.post("/api/auth/unlink")
def auth_unlink():
    """카카오 연결 끊기 — 카카오 unlink → 보관함·세션·회원 정보 삭제. 되돌릴 수 없다."""
    if not is_enabled():
        return _login_disabled()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "로그인한 뒤 이용할 수 있어요.", 401)
    if not is_mock() and not _env("KAKAO_ADMIN_KEY"):
        return _error("KAKAO_NOT_CONFIGURED", "카카오 연결 끊기 설정이 아직 준비되지 않았어요.", 503)
    try:
        ok = unlink_kakao(u["kakaoId"])
    except KakaoError as e:
        log.warning("[kakao] unlink failed: %s", e.code)
        ok = False
    if not ok:
        return _error("UNLINK_FAILED", "카카오 연결을 끊지 못했어요. 잠시 뒤 다시 시도해 주세요.", 502)

    now = _now()
    c = _connect()
    try:
        c.execute("UPDATE users SET withdrawn_at=?, nickname=NULL, profile_image_url=NULL, email=NULL, updated_at=? "
                  "WHERE id=?", (now, now, u["id"]))
        c.execute("DELETE FROM sessions WHERE user_id=?", (u["id"],))
        c.execute("DELETE FROM order_owners WHERE user_id=?", (u["id"],))
        try:
            c.execute("DELETE FROM user_birth_profiles WHERE user_id=?", (u["id"],))
        except sqlite3.OperationalError:
            pass
        c.execute("DELETE FROM users WHERE id=?", (u["id"],))   # 개인정보 파기 — 연결 끊기 즉시 삭제
        c.commit()
    finally:
        c.close()
    resp = jsonify({"ok": True, "unlinked": True})
    clear_session_cookie(resp)
    clear_legacy_host_cookie(resp)
    log.info("[kakao] unlink ok user_id=%s", u["id"])
    return _no_store(resp)


# ---------------------------------------------------------------------------
# 출생 정보 계정 저장 + 자동 입력 (2026-12-26 형준님 추가 요청)
#   GET    /api/auth/profile/birth   — 내 출생 정보 조회 (로그인 필요)
#   PUT    /api/auth/profile/birth   — 저장·수정
#   DELETE /api/auth/profile/birth   — 삭제 (즉시 파기)
# 계정 사이에 공유되지 않고 본인 세션(user_id)으로만 조회한다. 연결 끊기(unlink) 시 함께 삭제.
# ---------------------------------------------------------------------------
def get_birth_profile(user_id: int) -> dict | None:
    _ensure_schema()
    c = _connect()
    try:
        r = c.execute("SELECT * FROM user_birth_profiles WHERE user_id=?", (user_id,)).fetchone()
        return dict(r) if r else None
    finally:
        c.close()


def _profile_public(row: dict | None) -> dict | None:
    if not row:
        return None
    return {
        "birthName": row.get("birth_name"),
        "birthDate": row.get("birth_date"),
        "isLunar": bool(row.get("is_lunar")),
        "isLeap": bool(row.get("is_leap")),
        "birthTime": row.get("birth_time"),
        "timeUnknown": bool(row.get("time_unknown")),
        "gender": row.get("gender"),
        "birthCity": row.get("birth_city"),
        "updatedAt": row.get("updated_at"),
    }


def _norm_time24(raw) -> str:
    """'오후 2:30' · '14:30' · '2시 30분' → 'HH:MM' (형식이 안 맞으면 '')."""
    t = str(raw or "").strip()
    if not t:
        return ""
    ampm = ""
    mm = _re.match(r"^(오전|오후|am|pm)\s*", t, _re.I)
    if mm:
        ampm = mm.group(1).lower()
        t = t[mm.end():].strip()
    t = t.replace("시", ":").replace("분", "").replace("時", ":")
    nums = _re.findall(r"\d{1,2}", t)
    if not nums:
        return ""
    h = int(nums[0])
    mi = int(nums[1]) if len(nums) > 1 else 0
    if ampm in ("오후", "pm") and h < 12:
        h += 12
    if ampm in ("오전", "am") and h == 12:
        h = 0
    if not (0 <= h <= 23 and 0 <= mi <= 59):
        return ""
    return "%02d:%02d" % (h, mi)


def _parse_birth_profile(body: dict):
    """요청 본문 검증 → (값 dict, None) 또는 (None, (code, message))."""
    if not isinstance(body, dict):
        return None, ("INVALID_INPUT", "요청 본문을 해석할 수 없습니다.")
    birth_date = str(body.get("birthDate") or "").strip()
    m = _re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", birth_date)
    if not m:
        return None, ("INVALID_BIRTH_DATE", "생년월일을 1990-03-15 형식으로 적어 주세요.")
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not (1921 <= y <= 2026):
        return None, ("INVALID_BIRTH_DATE", "출생 연도는 1921~2026년 사이여야 해요.")
    try:
        datetime(y, mo, d)
    except ValueError:
        return None, ("INVALID_BIRTH_DATE", "존재하지 않는 생년월일이에요.")

    is_lunar = bool(body.get("isLunar"))
    is_leap = bool(body.get("isLeap")) and is_lunar
    time_unknown = bool(body.get("timeUnknown"))
    birth_time = None
    if not time_unknown:
        raw_t = str(body.get("birthTime") or "").strip()
        if raw_t:
            t24 = _norm_time24(raw_t)
            if not t24:
                return None, ("INVALID_BIRTH_TIME", "태어난 시각을 '오후 2:30' 또는 '14:30'처럼 적어 주세요.")
            birth_time = t24
        else:
            time_unknown = True

    g = str(body.get("gender") or "").strip().lower()
    if not g:
        gender = None                      # 선택 비움 허용(보관함 이메일 claim 으로 저장할 때 등)
    elif g in ("m", "male", "남", "남성"):
        gender = "male"
    elif g in ("f", "female", "여", "여성"):
        gender = "female"
    else:
        return None, ("INVALID_GENDER", "성별을 골라 주세요.")

    birth_name = str(body.get("birthName") or "").strip()[:20] or None
    birth_city = str(body.get("birthCity") or "").strip()[:40] or None
    return {
        "birth_name": birth_name, "birth_date": "%04d-%02d-%02d" % (y, mo, d),
        "is_lunar": 1 if is_lunar else 0, "is_leap": 1 if is_leap else 0,
        "birth_time": birth_time, "time_unknown": 1 if time_unknown else 0,
        "gender": gender, "birth_city": birth_city,
    }, None


@bp.get("/api/auth/profile/birth")
def birth_profile_get():
    """내 출생 정보 조회. 로그인 안 했으면 401 LOGIN_REQUIRED."""
    if not is_enabled():
        return _login_disabled()
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인하면 출생 정보를 저장할 수 있어요.", 401)
    row = get_birth_profile(u["id"])
    return _no_store(jsonify({"loggedIn": True, "profile": _profile_public(row)}))


@bp.put("/api/auth/profile/birth")
def birth_profile_put():
    """내 출생 정보 저장·수정(로그인 본인만). 자동 입력(Auto-Prefill)에 쓴다."""
    if not is_enabled():
        return _login_disabled()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인하면 출생 정보를 저장할 수 있어요.", 401)
    body = request.get_json(silent=True) or {}
    vals, err = _parse_birth_profile(body)
    if err:
        return _error(err[0], err[1], 400)
    _ensure_schema()
    now = _now()
    c = _connect()
    try:
        c.execute(
            "INSERT INTO user_birth_profiles(user_id, birth_name, birth_date, is_lunar, is_leap, birth_time, "
            "time_unknown, gender, birth_city, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET birth_name=excluded.birth_name, birth_date=excluded.birth_date, "
            "is_lunar=excluded.is_lunar, is_leap=excluded.is_leap, birth_time=excluded.birth_time, "
            "time_unknown=excluded.time_unknown, gender=excluded.gender, birth_city=excluded.birth_city, "
            "updated_at=excluded.updated_at",
            (u["id"], vals["birth_name"], vals["birth_date"], vals["is_lunar"], vals["is_leap"],
             vals["birth_time"], vals["time_unknown"], vals["gender"], vals["birth_city"], now, now))
        c.commit()
    finally:
        c.close()
    row = get_birth_profile(u["id"])
    log.info("[kakao] birth profile saved user_id=%s", u["id"])   # 값은 로그에 남기지 않는다
    return _no_store(jsonify({"ok": True, "profile": _profile_public(row)}))


@bp.delete("/api/auth/profile/birth")
def birth_profile_delete():
    """내 출생 정보 삭제(즉시 파기). 로그인 필요."""
    if not is_enabled():
        return _login_disabled()
    if not csrf_origin_ok():
        return _error("FORBIDDEN_ORIGIN", "허용되지 않은 요청이에요.", 403)
    u = current_user()
    if not u:
        return _error("LOGIN_REQUIRED", "카카오로 로그인하면 출생 정보를 지울 수 있어요.", 401)
    _ensure_schema()
    c = _connect()
    try:
        c.execute("DELETE FROM user_birth_profiles WHERE user_id=?", (u["id"],))
        c.commit()
    finally:
        c.close()
    log.info("[kakao] birth profile deleted user_id=%s", u["id"])
    return _no_store(jsonify({"ok": True, "profile": None}))
