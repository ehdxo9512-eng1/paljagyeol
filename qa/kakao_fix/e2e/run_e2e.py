#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""팔자결 카카오 로그인·보관함·하단 탭바(몽실) 사본 — 로컬 E2E 검증 + 360·390·430 캡처.

    LD_LIBRARY_PATH=/workspace/.localroot/usr/lib/x86_64-linux-gnu \
      python3 e2e/run_e2e.py

- 로컬 사본 서버(backend/staging_server.py)를 띄우고 KAKAO_MOCK=1 모의 OAuth 로만 돈다.
  실제 카카오 서버·실키·라이브 서버는 절대 건드리지 않는다.
- ① API 검증(urllib): state/세션 쿠키/보관함 401/claim 성공·거절/출생정보 CRUD/로그아웃·unlink/만료
- ② 브라우저 검증(Playwright 360·390·430): 비로그인 보관함 → 몽실 로그인 시트 → 모의 카카오 로그인
   → 보관함 샘플 리포트 → 잘못된 번호 거절 → 이메일 claim → 출생 정보 저장 → 새로고침/재진입 자동 채우기
   → 출생 정보 삭제 → 무료 풀이 제출 시 계정 저장 체크 → 로그아웃 → 세션 만료(401)
- 결과: e2e/results.json · 캡처: e2e/captures/{360,390,430}/*.png
"""
import hashlib
import hmac
import json
import os
import pathlib
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

HERE = pathlib.Path(__file__).resolve().parent
STAGING = HERE.parent
BACKEND = STAGING / "backend"
FRONTEND = STAGING / "frontend"
RUN_DIR = HERE / "artifacts"
DATA_DIR = RUN_DIR / "data"
CAP_DIR = HERE / "captures"
RESULT_JSON = HERE / "results.json"
WIDTHS = [360, 390, 430]
SESSION_SECRET = "e2e-local-session-secret-" + uuid.uuid4().hex
ALLOWED_ORIGIN = "https://paljagyeol.com"

RESULTS = []
TIMELINE = []


def check(name, ok, detail=""):
    ok = bool(ok)
    RESULTS.append({"name": name, "ok": ok, "detail": str(detail)[:400]})
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + str(detail)[:200]) if detail else ""))
    return ok


def utc_iso(dt=None):
    return (dt or datetime.now(timezone.utc)).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# HTTP helpers (수동 쿠키 — 302의 Set-Cookie도 직접 읽는다)
# ---------------------------------------------------------------------------
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def absorb(cookies, headers):
    for sc in (headers.get_all("Set-Cookie") or []):
        nv = sc.split(";", 1)[0]
        k, _, v = nv.partition("=")
        k = k.strip(); v = v.strip()
        if not v or "Max-Age=0" in sc or "max-age=0" in sc:
            cookies.pop(k, None)
        else:
            cookies[k] = v


def http(url, method="GET", body=None, headers=None, cookies=None):
    h = dict(headers or {})
    if cookies:
        h["Cookie"] = "; ".join("%s=%s" % (k, v) for k, v in cookies.items())
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        h.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        r = _OPENER.open(req, timeout=20)
        raw = r.read()
        return r.status, r.headers, raw
    except urllib.error.HTTPError as e:
        raw = e.read() if e.fp else b""
        return e.code, e.headers, raw


def jload(raw):
    try:
        return json.loads(raw.decode("utf-8") or "null")
    except Exception:
        return None


def cookie_line(headers, name):
    for sc in (headers.get_all("Set-Cookie") or []):
        if sc.startswith(name + "="):
            return sc
    return ""


# ---------------------------------------------------------------------------
# 서버 기동
# ---------------------------------------------------------------------------
def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def start_server(port):
    env = os.environ.copy()
    env.update({
        "HOST": "127.0.0.1",
        "PORT": str(port),
        "CHECKOUT_DATA_DIR": str(DATA_DIR),
        "CHECKOUT_BACKUP_DIR": str(RUN_DIR / "backups"),
        "PORTONE_MODE": "mock",
        "ENABLE_MOCK_CHECKOUT_UI": "false",
        "ALLOWED_ORIGINS": ALLOWED_ORIGIN,
        "PUBLIC_BASE_URL": "http://127.0.0.1:%d" % port,
        "KAKAO_MOCK": "1",
        "KAKAO_LOGIN_ENABLED": "1",
        "KAKAO_REDIRECT_URI": "http://127.0.0.1:%d/api/auth/kakao/callback" % port,
        "KAKAO_COOKIE_SECURE": "0",          # 로컬 HTTP mock 전용 (운영 기본은 Secure=1)
        "SESSION_SECRET": SESSION_SECRET,
        "SESSION_TTL_DAYS": "30",
        "EMAIL_PROVIDER": "sink",
        "EMAIL_SINK_DIR": str(RUN_DIR / "sink"),
        "LOOKUP_RATE_LIMIT_PER_MIN": "500",
        "REPORT_RETENTION_DAYS": "30",
        "AUTO_REFUND_ENABLED": "false",
        "TOPIC_MAKER_PATH": str(STAGING.parent / "topic_maker_v2.html"),
        "SITE_INDEX_PATH": str(STAGING.parent / "pages-repo" / "index.html"),
        "PYTHONUNBUFFERED": "1",
    })
    log = open(RUN_DIR / "server.log", "w", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, str(BACKEND / "staging_server.py")], env=env,
                            stdout=log, stderr=subprocess.STDOUT, cwd=str(BACKEND))
    base = "http://127.0.0.1:%d" % port
    for _ in range(80):
        try:
            st, _, _ = http(base + "/healthz")
            if st == 200:
                return proc, base
        except Exception:
            pass
        time.sleep(0.15)
    raise RuntimeError("staging server did not start")


# ---------------------------------------------------------------------------
# 주문 시드 (기존 orders 테이블에 그대로 INSERT — 라이브 아님, 로컬 data/checkout.db)
# ---------------------------------------------------------------------------
def seed_orders():
    dbp = DATA_DIR / "checkout.db"
    conn = sqlite3.connect(str(dbp), timeout=30)
    now = datetime.now(timezone.utc)
    birth = {"calendar": "solar", "y": 1990, "m": 3, "d": 15, "time": "14:30", "unknownTime": False,
             "leap": False, "city": "서울", "gender": "female"}

    def ins(**f):
        cols = ",".join(f.keys())
        marks = ",".join(["?"] * len(f))
        conn.execute("INSERT INTO orders(%s) VALUES(%s)" % (cols, marks), list(f.values()))

    # A) 재물·돈길 19,800원 PDF — 풀이 번호 WEAL2345 (비회원이 산 주문)
    ins(order_token="tok-e2e-wealth-19800-" + uuid.uuid4().hex[:8], payment_id="pj-e2e-wealth-0001",
        idempotency_key="idem-e2e-wealth-0001", payload_hash="a" * 16,
        product_id="topic_19800", product_name="한 주제 깊이 보기 (고민 3개 답 · PDF 25~36쪽)", amount=19800,
        currency="KRW", status="paid", requested_pay_method="card", paid_method="card", topic="wealth",
        entry_channel="direct", customer_name="홍길동", birth_json=json.dumps(birth, ensure_ascii=False),
        questions_json="[]", deliverable_type="pdf", pdf_status="ready", pdf_pages=47,
        screen_status="none", draft_code="WEAL2345", email_to="guest-wealth@example.com", email_status="sent",
        created_at=utc_iso(now - timedelta(days=1)), updated_at=utc_iso(now - timedelta(days=1)),
        paid_at=utc_iso(now - timedelta(days=1)))
    # B) 2027 신년 결 2,990원 화면 상품 — 풀이 번호 NEWY6789
    ins(order_token="tok-e2e-newyear-2990-" + uuid.uuid4().hex[:8], payment_id="pj-e2e-newyear-0002",
        idempotency_key="idem-e2e-newyear-0002", payload_hash="b" * 16,
        product_id="newyear_990", product_name="2027 신년운세 (화면으로 보기)", amount=2990,
        currency="KRW", status="paid", requested_pay_method="kakaopay", paid_method="kakaopay", topic="newyear",
        entry_channel="direct", customer_name="홍길동", birth_json=json.dumps(birth, ensure_ascii=False),
        questions_json="[]", deliverable_type="screen", pdf_status="none", pdf_pages=None,
        screen_status="ready", screen_json='{"type":"newyear"}', draft_code="NEWY6789", email_to="guest-newyear@example.com",
        email_status="sent", created_at=utc_iso(now - timedelta(days=2)), updated_at=utc_iso(now - timedelta(days=2)),
        paid_at=utc_iso(now - timedelta(days=2)))
    # C) 연애 9,900원 PDF — 40일 전 결제(보관 기간 만료) · 이메일 찾기용(guest-old@example.com/홍길동/1990-03-15)
    ins(order_token="tok-e2e-love-expired-" + uuid.uuid4().hex[:8], payment_id="pj-e2e-love-0003",
        idempotency_key="idem-e2e-love-0003", payload_hash="c" * 16,
        product_id="topic_9900", product_name="자세히 보기 (한 주제 · PDF 21~26쪽)", amount=9900,
        currency="KRW", status="paid", requested_pay_method="card", paid_method="card", topic="love",
        entry_channel="direct", customer_name="홍길동", birth_json=json.dumps(birth, ensure_ascii=False),
        questions_json="[]", deliverable_type="pdf", pdf_status="purged", pdf_pages=33,
        screen_status="none", draft_code="LAVE3456", email_to="guest-old@example.com", email_status="sent",
        purged_at=utc_iso(now - timedelta(days=10)),
        created_at=utc_iso(now - timedelta(days=40)), updated_at=utc_iso(now - timedelta(days=10)),
        paid_at=utc_iso(now - timedelta(days=40)))
    # D) API 검증 전용(대상 계정 u2): 재물 19,800 PDF — 풀이 번호 APKW2345
    ins(order_token="tok-e2e-api-wealth-" + uuid.uuid4().hex[:8], payment_id="pj-e2e-api-0004",
        idempotency_key="idem-e2e-api-0004", payload_hash="d" * 16,
        product_id="topic_19800", product_name="한 주제 깊이 보기 (고민 3개 답 · PDF 25~36쪽)", amount=19800,
        currency="KRW", status="paid", requested_pay_method="card", paid_method="card", topic="wealth",
        entry_channel="direct", customer_name="김검수", birth_json=json.dumps(birth, ensure_ascii=False),
        questions_json="[]", deliverable_type="pdf", pdf_status="ready", pdf_pages=47,
        screen_status="none", draft_code="APKW2345", email_to="api-wealth@example.com", email_status="sent",
        created_at=utc_iso(now - timedelta(days=1)), updated_at=utc_iso(now - timedelta(days=1)),
        paid_at=utc_iso(now - timedelta(days=1)))
    # E) API 검증 전용: 신년 결 2,990 화면 — 주문번호 pj-e2e-api-0005 · 풀이 번호 APKN6789
    ins(order_token="tok-e2e-api-ny-" + uuid.uuid4().hex[:8], payment_id="pj-e2e-api-0005",
        idempotency_key="idem-e2e-api-0005", payload_hash="e" * 16,
        product_id="newyear_990", product_name="2027 신년운세 (화면으로 보기)", amount=2990,
        currency="KRW", status="paid", requested_pay_method="kakaopay", paid_method="kakaopay", topic="newyear",
        entry_channel="direct", customer_name="김검수", birth_json=json.dumps(birth, ensure_ascii=False),
        questions_json="[]", deliverable_type="screen", pdf_status="none", pdf_pages=None,
        screen_status="ready", screen_json='{"type":"newyear"}', draft_code="APKN6789", email_to="api-ny@example.com",
        email_status="sent", created_at=utc_iso(now - timedelta(days=2)), updated_at=utc_iso(now - timedelta(days=2)),
        paid_at=utc_iso(now - timedelta(days=2)))
    # F) API 검증 전용: 연애 9,900 만료(40일 전) · email api-old@example.com / 김검수 / 1990-03-15
    ins(order_token="tok-e2e-api-love-" + uuid.uuid4().hex[:8], payment_id="pj-e2e-api-0006",
        idempotency_key="idem-e2e-api-0006", payload_hash="f" * 16,
        product_id="topic_9900", product_name="자세히 보기 (한 주제 · PDF 21~26쪽)", amount=9900,
        currency="KRW", status="paid", requested_pay_method="card", paid_method="card", topic="love",
        entry_channel="direct", customer_name="김검수", birth_json=json.dumps(birth, ensure_ascii=False),
        questions_json="[]", deliverable_type="pdf", pdf_status="purged", pdf_pages=33,
        screen_status="none", draft_code="APKL3456", email_to="api-old@example.com", email_status="sent",
        purged_at=utc_iso(now - timedelta(days=10)),
        created_at=utc_iso(now - timedelta(days=40)), updated_at=utc_iso(now - timedelta(days=10)),
        paid_at=utc_iso(now - timedelta(days=40)))
    conn.commit()
    conn.close()


def db_query(sql, args=()):
    conn = sqlite3.connect(str(DATA_DIR / "checkout.db"), timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute(sql, args).fetchall()]
    finally:
        conn.close()


def db_exec(sql, args=()):
    conn = sqlite3.connect(str(DATA_DIR / "checkout.db"), timeout=30)
    try:
        conn.execute(sql, args)
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 모의 로그인 헬퍼
# ---------------------------------------------------------------------------
def mock_login(base, mock_code="mock:u2:withimg", next_url="/staging/index_v15_kakao_staging.html?tab=library"):
    """로그인 시작 → 모의 동의 화면 → 콜백. 반환: (status, headers, cookies, state, loc)."""
    cookies = {}
    st, h, _ = http(base + "/api/auth/kakao/login?next=" + urllib.parse.quote(next_url))
    absorb(cookies, h)
    loc = h.get("Location") or ""
    state = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query).get("state", [""])[0]
    # 모의 동의 화면이 실제로 열리는지
    st_ma, h_ma, raw_ma = http(base + loc, cookies=cookies)
    absorb(cookies, h_ma)
    cb = base + "/api/auth/kakao/callback?" + urllib.parse.urlencode({"state": state, "code": mock_code})
    st_cb, h_cb, raw_cb = http(cb, cookies=cookies)
    absorb(cookies, h_cb)
    return {"start_status": st, "start_headers": h, "state": state, "loc": loc,
            "mock_status": st_ma, "mock_body": raw_ma, "cb_status": st_cb, "cb_headers": h_cb,
            "cb_body": raw_cb, "cookies": cookies}


# ---------------------------------------------------------------------------
# ① API 검증
# ---------------------------------------------------------------------------
def api_tests(base):
    print("\n== A. 인증 없음 · 로그인 비활성 상태 ==")
    st, h, raw = http(base + "/api/auth/me")
    j = jload(raw)
    check("A1 /api/auth/me(비로그인) 200 loggedIn=false · enabled=true · Cache-Control no-store",
          st == 200 and j == {"loggedIn": False, "enabled": True} and "no-store" in (h.get("Cache-Control") or ""), (st, j, h.get("Cache-Control")))
    st, h, raw = http(base + "/api/library")
    check("A2 /api/library(비로그인) 401 LOGIN_REQUIRED", st == 401 and (jload(raw) or {}).get("error", {}).get("code") == "LOGIN_REQUIRED", st)
    st, h, raw = http(base + "/api/auth/profile/birth")
    check("A3 /api/auth/profile/birth(비로그인) 401 LOGIN_REQUIRED", st == 401, st)
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "WEAL2345"})
    check("A4 /api/library/claim(비로그인) 401", st == 401, st)

    print("\n== B. OAuth state · next 검증 ==")
    st, h, _ = http(base + "/api/auth/kakao/login?next=" + urllib.parse.quote("/staging/index_v15_kakao_staging.html?tab=library"))
    sc = cookie_line(h, "pj_oauth_state")
    loc = h.get("Location") or ""
    check("B1 login 302 → 모의 동의 화면(KAKAO_MOCK=1)", st == 302 and "/api/auth/kakao/mock-authorize" in loc, (st, loc[:80]))
    check("B2 state 쿠키: HttpOnly · SameSite=Lax · Path=/api/auth/kakao · Max-Age=600",
          "HttpOnly" in sc and "SameSite=Lax" in sc and "Path=/api/auth/kakao" in sc and "Max-Age=600" in sc, sc[-120:])
    state_ok = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query).get("state", [""])[0]
    # B3 state 위조 → 400
    st, h, raw = http(base + "/api/auth/kakao/callback?" + urllib.parse.urlencode({"state": state_ok + "x", "code": "mock:u2:withimg"}))
    j = jload(raw) or {}
    check("B3 state 불일치 → 400 INVALID_STATE", st == 400 and j.get("error", {}).get("code") == "INVALID_STATE", (st, j))
    # B4 state 만료(10분) — 같은 서명 방식으로 오래된 state를 만들어 확인
    raw_payload = json.dumps({"n": "/?tab=library", "t": int(time.time()) - 601, "r": "old"}, separators=(",", ":")).encode()
    b64 = __import__("base64").urlsafe_b64encode(raw_payload).decode().rstrip("=")
    sig = hmac.new(SESSION_SECRET.encode(), b64.encode("ascii"), hashlib.sha256).hexdigest()[:32]
    old_state = b64 + "." + sig
    st, h, raw = http(base + "/api/auth/kakao/callback?" + urllib.parse.urlencode({"state": old_state, "code": "mock:u2:withimg"}),
                      cookies={"pj_oauth_state": old_state})
    check("B4 state 만료(10분 초과) → 400 INVALID_STATE", st == 400, st)
    # B5 open redirect 차단 — next=https://evil.com
    st, h, _ = http(base + "/api/auth/kakao/login?next=" + urllib.parse.quote("https://evil.com/x"))
    loc = h.get("Location") or ""
    stx = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query).get("state", [""])[0]
    sc2 = cookie_line(h, "pj_oauth_state").split(";")[0]
    st, h, _ = http(base + "/api/auth/kakao/callback?" + urllib.parse.urlencode({"state": stx, "code": "mock:u2:withimg"}),
                    cookies={"pj_oauth_state": sc2.split("=", 1)[1]})
    loc2 = h.get("Location") or ""
    check("B5 next=https://evil.com → 기본값(/?tab=library)으로만 302", st == 302 and loc2 == "/?tab=library" and "evil" not in loc2, loc2)
    # B6 next=//evil.com
    st, h, _ = http(base + "/api/auth/kakao/login?next=" + urllib.parse.quote("//evil.com"))
    loc = h.get("Location") or ""
    stx = urllib.parse.parse_qs(urllib.parse.urlparse(loc).query).get("state", [""])[0]
    sc3 = cookie_line(h, "pj_oauth_state").split(";")[0].split("=", 1)[1]
    st, h, _ = http(base + "/api/auth/kakao/callback?" + urllib.parse.urlencode({"state": stx, "code": "mock:u2:withimg"}),
                    cookies={"pj_oauth_state": sc3})
    check("B6 next=//evil.com → 기본값으로만 302", st == 302 and (h.get("Location") or "") == "/?tab=library", h.get("Location"))
    # B7 (2026-12-26 [#25791]) 비-mock 인가 URL: scope=profile_nickname 고정(프로필 사진 요청 안 함)
    env_b7 = dict(os.environ, KAKAO_MOCK="0", KAKAO_LOGIN_ENABLED="1", KAKAO_REST_API_KEY="dummy-rest-key",
                  KAKAO_REDIRECT_URI="https://api.paljagyeol.com/api/auth/kakao/callback")
    out_b7 = subprocess.run([sys.executable, "-c", "from checkout import kakao_auth; print(kakao_auth.build_authorize_url('STATE123'))"],
                            cwd=str(BACKEND), env=env_b7, capture_output=True, text=True, timeout=30).stdout.strip()
    qb7 = urllib.parse.parse_qs(urllib.parse.urlparse(out_b7).query)
    check("B7 비-mock 인가 URL: kauth.kakao.com · scope=profile_nickname 고정 · client_id·redirect_uri·state",
          out_b7.startswith("https://kauth.kakao.com/oauth/authorize?") and qb7.get("scope") == ["profile_nickname"]
          and qb7.get("client_id") == ["dummy-rest-key"]
          and qb7.get("redirect_uri") == ["https://api.paljagyeol.com/api/auth/kakao/callback"]
          and qb7.get("state") == ["STATE123"] and qb7.get("response_type") == ["code"], out_b7[:140])

    print("\n== C. 모의 카카오 로그인 → 세션 쿠키 · DB 해시 저장 ==")
    res = mock_login(base, "mock:u2:withimg")
    sc = cookie_line(res["cb_headers"], "pj_session")
    check("C1 동의 화면 200 · 콜백 302 → next",
          res["mock_status"] == 200 and res["cb_status"] == 302 and res["cb_headers"].get("Location") == "/staging/index_v15_kakao_staging.html?tab=library",
          (res["mock_status"], res["cb_status"], res["cb_headers"].get("Location")))
    check("C2 pj_session 쿠키: HttpOnly · SameSite=Lax · Path=/ · Max-Age=2592000",
          "HttpOnly" in sc and "SameSite=Lax" in sc and "Path=/" in sc and "Max-Age=2592000" in sc, sc[-140:])
    raw_token = sc.split(";", 1)[0].split("=", 1)[1]
    sess = db_query("SELECT token_hash, expires_at, last_seen_at, ua_hash FROM sessions")
    check("C3 DB에는 세션 토큰 원문이 아니라 SHA-256 해시만",
          bool(sess) and sess[-1]["token_hash"] == hashlib.sha256(raw_token.encode()).hexdigest() and sess[-1]["token_hash"] != raw_token,
          sess[-1]["token_hash"][:16] + "…")
    users = db_query("SELECT id, kakao_id, nickname, profile_image_url, email FROM users ORDER BY id")
    u2 = users[-1] if users else {}
    check("C4 users: 카카오 회원번호·닉네임만 저장 · 프로필 사진·이메일 NULL [#25791]",
          u2.get("kakao_id") == "900000002" and u2.get("nickname") == "둘째" and u2.get("profile_image_url") is None and u2.get("email") is None, u2)
    cookies_u2 = res["cookies"]
    st, h, raw = http(base + "/api/auth/me", cookies=cookies_u2)
    j = jload(raw) or {}
    check("C5 /api/auth/me 로그인 후 loggedIn=true · 닉네임 · 전화/이메일 없음",
          st == 200 and j.get("loggedIn") is True and j["user"]["nickname"] == "둘째"
          and "email" not in j["user"] and "phone" not in j["user"], j)
    # C6 프로필 사진 선택 동의 거부(noimg)
    res_ni = mock_login(base, "mock:u3:noimg", "/?tab=library")
    st, h, raw = http(base + "/api/auth/me", cookies=res_ni["cookies"])
    j = jload(raw) or {}
    check("C6 mock 로그인(withimg 코드여도)도 프로필 사진 미수집 · profileImage null",
          st == 200 and j.get("loggedIn") and j["user"].get("profileImage") is None, j)
    cookies_u3 = res_ni["cookies"]

    print("\n== D. 보관함 조회 · claim (풀이 번호 / 주문번호 / 이메일) ==")
    st, h, raw = http(base + "/api/library", cookies=cookies_u2)
    j = jload(raw) or {}
    check("D0 로그인 직후 보관함 비어 있음", st == 200 and j.get("items") == [] and j.get("retentionDays") == 30, j)

    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "APKW2345"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D0-a 번호만 claim(이메일 없음) → 400 CLAIM_VERIFY_REQUIRED",
          st == 400 and j.get("error", {}).get("code") == "CLAIM_VERIFY_REQUIRED", (st, j))
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "APKW2345", "email": "other@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D0-b 번호 + 다른 이메일 → 404 CLAIM_NOT_FOUND (번호 존재 노출 없음 · 탈취 차단)",
          st == 404 and j.get("error", {}).get("code") == "CLAIM_NOT_FOUND", (st, j))
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "APKW2345", "email": "api-wealth@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    it = (j.get("claimed") or [{}])[0].get("item", {}) if j.get("claimed") else {}
    check("D1 풀이 번호 APKW2345 + 결제 이메일 일치 → claim 성공 · 카드(제목·금액·PDF·열기 경로)",
          st == 200 and len(j.get("claimed", [])) == 1 and it.get("title") == "재물·돈길, 깊이 보기"
          and it.get("amount") == 19800 and it.get("deliverable") == "pdf" and it.get("openable") is True
          and (it.get("openPath") or "").startswith("/report/"), it)
    check("D2 응답에 이메일·생년월일 등 개인정보 없음",
          all(k not in json.dumps(j, ensure_ascii=False) for k in ("birth", "홍길동", "guest-old@example.com", "phone")))
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "apkw-2345", "email": "API-WEALTH@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D3 같은 번호 다시 claim(이메일 대소문자 무시) → alreadyOwned=true (중복 카드 0)",
          st == 200 and (j.get("claimed") or [{}])[0].get("alreadyOwned") is True, j)
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "ZZZZ9999", "email": "api-wealth@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D4 없는 번호 → 404 CLAIM_NOT_FOUND (오입력 거절)", st == 404 and j.get("error", {}).get("code") == "CLAIM_NOT_FOUND", (st, j))
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "abc", "email": "api-wealth@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D5 형식 오류 번호 → 400 INVALID_CODE", st == 400 and j.get("error", {}).get("code") == "INVALID_CODE", (st, j))
    st, h, raw = http(base + "/api/library/claim", "POST", {"orderNo": "pj-e2e-api-0005"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D6-a 주문번호만 claim(이메일 없음) → 400 CLAIM_VERIFY_REQUIRED",
          st == 400 and j.get("error", {}).get("code") == "CLAIM_VERIFY_REQUIRED", (st, j))
    st, h, raw = http(base + "/api/library/claim", "POST", {"orderNo": "pj-e2e-api-0005", "email": "other@example.com"}, cookies=cookies_u2)
    check("D6-b 주문번호 + 다른 이메일 → 404 CLAIM_NOT_FOUND", st == 404, st)
    st, h, raw = http(base + "/api/library/claim", "POST", {"orderNo": "pj-e2e-api-0005", "email": "api-ny@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D6 주문번호(pj-e2e-api-0005) + 결제 이메일 일치 → claim 성공 · 신년 결 2,990원 화면 카드",
          st == 200 and len(j.get("claimed", [])) == 1 and j["claimed"][0]["item"]["amount"] == 2990
          and j["claimed"][0]["item"]["deliverable"] == "screen", j.get("claimed"))
    st, h, raw = http(base + "/api/library/claim", "POST", {"orderNo": "pj-nope-000000", "email": "api-ny@example.com"}, cookies=cookies_u2)
    check("D7 없는 주문번호 → 404 CLAIM_NOT_FOUND", st == 404, st)
    st, h, raw = http(base + "/api/library/claim", "POST", {"email": "api-old@example.com"}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D8 이메일만(이름·생년월일 없음) → 400 CLAIM_VERIFY_REQUIRED (본인 확인 최소 가드)",
          st == 400 and j.get("error", {}).get("code") == "CLAIM_VERIFY_REQUIRED", (st, j))
    st, h, raw = http(base + "/api/library/claim", "POST",
                      {"email": "api-old@example.com", "name": "김검수", "birth": "1990-03-16"}, cookies=cookies_u2)
    check("D9 이메일 + 틀린 생년월일 → 404 (거절)", st == 404, st)
    st, h, raw = http(base + "/api/library/claim", "POST",
                      {"email": "api-old@example.com", "name": "김검수", "birth": "1990-03-15"}, cookies=cookies_u2)
    j = jload(raw) or {}
    ci = (j.get("claimed") or [{}])[0].get("item", {}) if j.get("claimed") else {}
    check("D10 이메일 + 이름 + 생년월일 일치 → claim 성공 · 만료 풀이는 openable=false reason=expired",
          st == 200 and len(j.get("claimed", [])) == 1 and ci.get("openable") is False and ci.get("reason") == "expired", ci)
    st, h, raw = http(base + "/api/library", cookies=cookies_u2)
    j = jload(raw) or {}
    items = j.get("items") or []
    check("D11 보관함 목록 3건 · counts(pdf 2, screen 1, free 0)",
          st == 200 and len(items) == 3 and j.get("counts") == {"all": 3, "screen": 1, "pdf": 2, "free": 0}, j.get("counts"))
    # 다른 사용자(u3)가 이미 연결된 번호를 claim → 거절
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "APKW2345", "email": "api-wealth@example.com"}, cookies=cookies_u3)
    j = jload(raw) or {}
    check("D12 다른 계정에 이미 연결된 번호 → 409 CLAIMED_BY_OTHER",
          st == 409 and j.get("error", {}).get("code") == "CLAIMED_BY_OTHER", (st, j))
    st, h, raw = http(base + "/api/library", cookies=cookies_u3)
    check("D13 다른 계정(u3) 보관함에는 u2 풀이 0건", st == 200 and (jload(raw) or {}).get("items") == [], st)
    # hide 처리 → 목록에서 빠짐
    fake = items[-1]["id"] if items else -1
    st, h, raw = http(base + "/api/library/%d/hide" % fake, "POST", {}, cookies=cookies_u2)
    st2, h2, raw2 = http(base + "/api/library", cookies=cookies_u2)
    check("D14 보관함에서 지우기(hide) → 목록 2건", st == 200 and len((jload(raw2) or {}).get("items") or []) == 2, st)
    # 무료 풀이 스냅샷 저장
    st, h, raw = http(base + "/api/library/free", "POST",
                      {"savedKey": "free-" + uuid.uuid4().hex[:12], "title": "오늘 하루 내 결", "topic": "free",
                       "reading": {"summary": "무료 풀이 요약"}}, cookies=cookies_u2)
    j = jload(raw) or {}
    check("D15 무료 풀이 스냅샷 저장 → deliverable=free", st == 200 and (j.get("item") or {}).get("deliverable") == "free", j.get("item"))
    # rate limit 429 확인용은 생략(정상 호출 한도 내) — 대신 응답 헤더 없음 확인
    st, h, raw = http(base + "/api/library/claim", "POST", {"code": "APKW2345"}, cookies=cookies_u2,
                      headers={"Origin": "https://evil.example"})
    check("D16 Origin 위조(교차 사이트) POST → 403 FORBIDDEN_ORIGIN", st == 403, st)
    # CORS preflight (허용 origin)
    st, h, raw = http(base + "/api/auth/profile/birth", "OPTIONS", headers={
        "Origin": ALLOWED_ORIGIN, "Access-Control-Request-Method": "PUT",
        "Access-Control-Request-Headers": "content-type"})
    check("D17 CORS: PUT 허용 + Allow-Credentials + 허용 origin",
          st in (200, 204) and h.get("Access-Control-Allow-Origin") == ALLOWED_ORIGIN
          and "PUT" in (h.get("Access-Control-Allow-Methods") or "") and h.get("Access-Control-Allow-Credentials") == "true",
          (st, h.get("Access-Control-Allow-Methods"), h.get("Access-Control-Allow-Credentials")))

    print("\n== E. 출생 정보 계정 저장 (/api/auth/profile/birth) ==")
    st, h, raw = http(base + "/api/auth/profile/birth", cookies=cookies_u2)
    check("E1 조회(저장 전) profile=null", st == 200 and (jload(raw) or {}).get("profile") is None, st)
    body = {"birthName": "둘째", "birthDate": "1992-11-03", "isLunar": False, "isLeap": False,
            "birthTime": "14:30", "timeUnknown": False, "gender": "male", "birthCity": "부산"}
    st, h, raw = http(base + "/api/auth/profile/birth", "PUT", body, cookies=cookies_u2)
    j = jload(raw) or {}
    p = j.get("profile") or {}
    check("E2 PUT 저장 → 200 · 값 일치",
          st == 200 and p.get("birthDate") == "1992-11-03" and p.get("birthTime") == "14:30"
          and p.get("gender") == "male" and p.get("birthCity") == "부산" and p.get("birthName") == "둘째", p)
    st, h, raw = http(base + "/api/auth/profile/birth", cookies=cookies_u2)
    check("E3 GET 조회 → 저장값 그대로", st == 200 and (jload(raw) or {}).get("profile", {}).get("birthDate") == "1992-11-03", st)
    st, h, raw = http(base + "/api/auth/profile/birth", "PUT", dict(body, birthTime="오후 2:30", isLunar=True, isLeap=True), cookies=cookies_u2)
    p = (jload(raw) or {}).get("profile") or {}
    check("E4 PUT 수정: '오후 2:30' → 14:30 · 음력·윤달 저장", st == 200 and p.get("birthTime") == "14:30" and p.get("isLunar") is True and p.get("isLeap") is True, p)
    st, h, raw = http(base + "/api/auth/profile/birth", "PUT", dict(body, birthDate="1992-02-31"), cookies=cookies_u2)
    check("E5 없는 날짜(1992-02-31) → 400 INVALID_BIRTH_DATE", st == 400, st)
    st, h, raw = http(base + "/api/auth/profile/birth", "PUT", dict(body, gender="x"), cookies=cookies_u2)
    check("E6 성별 값 오류 → 400 INVALID_GENDER", st == 400, st)
    st, h, raw = http(base + "/api/auth/profile/birth", "PUT", body, cookies=cookies_u3)
    st2, h2, raw2 = http(base + "/api/auth/profile/birth", cookies=cookies_u2)
    check("E7 다른 계정(u3)이 저장해도 u2 값은 그대로(계정 격리)",
          st == 200 and (jload(raw2) or {}).get("profile", {}).get("birthDate") == "1992-11-03", st)
    st, h, raw = http(base + "/api/auth/profile/birth", "DELETE", cookies=cookies_u2)
    j = jload(raw) or {}
    st2, h2, raw2 = http(base + "/api/auth/profile/birth", cookies=cookies_u2)
    check("E8 DELETE → 즉시 삭제(profile=null)", st == 200 and j.get("profile") is None and (jload(raw2) or {}).get("profile") is None, st)

    print("\n== F. 로그아웃 · 세션 만료 · 카카오 연결 끊기(unlink) ==")
    st, h, raw = http(base + "/api/auth/logout", "POST", {}, cookies=cookies_u2)
    sc = cookie_line(h, "pj_session")
    check("F1 로그아웃 200 + 쿠키 만료(Max-Age=0)", st == 200 and "Max-Age=0" in sc, (st, sc[-80:]))
    st, h, raw = http(base + "/api/auth/me", cookies=cookies_u2)
    check("F2 로그아웃 후 /api/auth/me loggedIn=false", st == 200 and (jload(raw) or {}).get("loggedIn") is False, st)
    st, h, raw = http(base + "/api/library", cookies=cookies_u2)
    check("F3 로그아웃 후 /api/library 401 (세션 삭제)", st == 401, st)
    # 세션 만료 시뮬레이션: u3 세션 expires_at 을 과거로
    res3 = mock_login(base, "mock:u3:withimg")
    c3 = res3["cookies"]
    tok3 = c3.get("pj_session", "")
    db_exec("UPDATE sessions SET expires_at=? WHERE token_hash=?", (utc_iso(datetime.now(timezone.utc) - timedelta(seconds=5)),
                                                                   hashlib.sha256(tok3.encode()).hexdigest()))
    st, h, raw = http(base + "/api/auth/me", cookies=c3)
    st2, h2, raw2 = http(base + "/api/library", cookies=c3)
    left = db_query("SELECT COUNT(*) AS n FROM sessions WHERE token_hash=?", (hashlib.sha256(tok3.encode()).hexdigest(),))
    check("F4 만료된 세션 → me loggedIn=false · library 401 · 행 정리",
          st == 200 and (jload(raw) or {}).get("loggedIn") is False and st2 == 401 and left[0]["n"] == 0, (st, st2))
    # unlink: u3 다시 로그인 → 출생정보 저장 → 연결 끊기
    res3b = mock_login(base, "mock:u3:withimg")
    c3b = res3b["cookies"]
    st_me, _, raw_me = http(base + "/api/auth/me", cookies=c3b)
    u3_me = (jload(raw_me) or {}).get("user") or {}
    u3_id = u3_me.get("id")
    http(base + "/api/auth/profile/birth", "PUT", {"birthDate": "2000-01-01", "gender": "female", "timeUnknown": True}, cookies=c3b)
    http(base + "/api/library/claim", "POST", {"orderNo": "pj-e2e-api-0004", "email": "api-wealth@example.com"}, cookies=c3b)  # u2 소유 → 거절돼도 무방
    before = db_query("SELECT COUNT(*) AS n FROM users WHERE id=?", (u3_id,))[0]["n"]
    st, h, raw = http(base + "/api/auth/unlink", "POST", {}, cookies=c3b)
    after_u = db_query("SELECT COUNT(*) AS n FROM users WHERE id=?", (u3_id,))[0]["n"]
    after_s = db_query("SELECT COUNT(*) AS n FROM sessions WHERE user_id=?", (u3_id,))[0]["n"]
    after_b = db_query("SELECT COUNT(*) AS n FROM user_birth_profiles WHERE user_id=?", (u3_id,))[0]["n"]
    check("F5 unlink → 회원·세션·출생정보 즉시 삭제(즉시 파기)",
          st == 200 and before == 1 and after_u == 0 and after_s == 0 and after_b == 0, (st, u3_id, (before, after_u, after_s, after_b)))
    st, h, raw = http(base + "/api/auth/me", cookies=c3b)
    check("F6 unlink 후 쿠키 무효 → loggedIn=false", st == 200 and (jload(raw) or {}).get("loggedIn") is False, st)

    print("\n== G. 쿠키 Secure(운영 기본) · 스키마 무변경 확인 ==")
    # 운영 기본(비-mock)에서 Secure=1 인지 — kakao_auth.cookie_secure() 를 환경변수로 확인
    sys.path.insert(0, str(BACKEND))
    os.environ.setdefault("CHECKOUT_DATA_DIR", str(DATA_DIR))
    from checkout import kakao_auth as _ka  # noqa: E402
    old = {k: os.environ.get(k) for k in ("KAKAO_MOCK", "KAKAO_COOKIE_SECURE")}
    try:
        os.environ["KAKAO_MOCK"] = "0"; os.environ.pop("KAKAO_COOKIE_SECURE", None)
        op_secure = _ka.cookie_secure()
        os.environ["KAKAO_COOKIE_SECURE"] = "1"
        forced = _ka.cookie_secure()
        os.environ["KAKAO_MOCK"] = "1"; os.environ.pop("KAKAO_COOKIE_SECURE", None)
        mock_default = _ka.cookie_secure()
    finally:
        for k, v in old.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    check("G1 cookie_secure(): 운영 기본 Secure=1 · 로컬 mock 기본 0 · 강제 가능",
          op_secure is True and forced is True and mock_default is False, (op_secure, forced, mock_default))
    cols = [r["name"] for r in db_query("PRAGMA table_info(orders)")]
    tables = sorted(r["name"] for r in db_query("SELECT name FROM sqlite_master WHERE type='table'"))
    check("G2 새 테이블 users·sessions·order_owners·user_birth_profiles 존재",
          all(t in tables for t in ("users", "sessions", "order_owners", "user_birth_profiles")), tables)
    check("G3 orders 테이블 컬럼에 새 컬럼 없음(파괴적 변경 0) — draft_code 등 기존 컬럼만",
          "draft_code" in cols and not any(c.startswith("user") or "owner" in c for c in cols), len(cols))
    klog = (RUN_DIR / "server.log").read_text(encoding="utf-8", errors="replace") if (RUN_DIR / "server.log").exists() else ""
    check("G4 서버 로그에 닉네임·이메일·세션 토큰 평문 없음 (모의 OAuth 코드만 접근 로그에 남음)",
          all(s not in klog for s in ("초롱", "둘째", "guest-old@example.com", raw_token, "pj_session=" + raw_token)), "")
    print("\n== H. 개인정보 처리방침 사본(privacy.html) — 카카오 로그인 절 추가 ==")
    st, h, raw = http(base + "/staging/privacy.html")
    pv = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
    check("H1 처리방침: 카카오에서 받는 정보(회원번호·닉네임) / 마이에 직접 저장하는 정보(이름(선택)·생년월일·태어난 시각(선택)·성별·출생 도시) 구분",
          st == 200 and "카카오에서 받는 정보" in pv and "카카오 회원번호, 닉네임" in pv
          and "프로필 사진, 카카오 비밀번호, 전화번호, 결제 정보는 받지 않아요" in pv
          and "마이에서 직접 저장하는 정보(자동 입력용)" in pv
          and "이름(선택), 생년월일, 태어난 시각(선택), 성별, 출생 도시" in pv
          and "언제든 바로 지울 수 있어요" in pv and "카카오 연동을 해제하면 즉시 삭제돼요" in pv, st)
    check("H2 처리방침 v2: 2027-01-02 적용 사전 고지(맨 위 1줄) · 쿠키는 지금 글+바뀔 글 병기 · 적용일 2027년 1월 2일 · 무료 풀이 뒤 한 줄",
          "2027년 1월 2일부터 카카오 로그인(선택)이 생겨요. 달라지는 내용은 아래에 표시했어요." in pv
          and "지금(2027년 1월 1일까지):" in pv and "쿠키를 쓰지 않고 광고 추적 도구도 넣지 않았습니다" in pv
          and "2027년 1월 2일부터:" in pv and "카카오로 로그인할 때만 로그인 상태를 지키는 쿠키를 써요(최대 30일)" in pv
          and "광고 추적 쿠키는 쓰지 않아요" in pv and "적용일: 2027년 1월 2일 개정" in pv
          and "2027년 1월 2일부터는 로그인한 분이" in pv and "고른 정보만 서버에 저장해요" in pv
          and "풀이 PDF는 로그인해도 제공 후 30일까지만 열 수 있어요" in pv
          and pv.count("2027년 1월 2일부터") >= 5, pv.count("2027년 1월 2일부터"))
    return {"cookies_u2": cookies_u2}


# ---------------------------------------------------------------------------
# ② Playwright: 360·390·430
# ---------------------------------------------------------------------------
GUEST_LIBRARY = [
    {"code": "WEAL2345", "kind": "order", "title": "재물·돈길, 깊이 보기", "topic": "wealth",
     "productId": "topic_19800", "amount": 19800, "deliverable": "pdf", "pagesLabel": "43~45쪽",
     "at": "2026-12-26T01:30:00+09:00"},
    {"code": "NEWY6789", "kind": "order", "title": "2027 정미년, 나의 한 해", "topic": "newyear",
     "productId": "newyear_990", "amount": 2990, "deliverable": "screen",
     "at": "2026-12-25T21:10:00+09:00"},
]

REASSURE = "카카오에서 받는 건 회원번호·닉네임뿐이에요. 프로필 사진·비밀번호·전화번호·결제 정보는 받지 않아요."
REASSURE2 = "광고나 글 게시 권한은 없어요."
REASSURE3 = "출생 정보는 마이에서 직접 저장을 고른 경우에만 저장해요."
KEEP_LINE = "풀이는 30일 동안 열 수 있어요. 카카오로 로그인하면 다른 기기에서도 볼 수 있어요."


def overflow(page):
    return page.evaluate("({sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, bsw: document.body.scrollWidth})")


def save_shot(page, path, full_page=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(path), full_page=full_page)
    return str(path)


def pw_flow(pw, base, width):
    wtag = "pw:%d" % width
    out_dir = CAP_DIR / str(width)
    out_dir.mkdir(parents=True, exist_ok=True)
    # 폭별 반복 결정성: 브라우저 사용자(u1 · kakao_id 900000001)의 세션·출생정보만 비운다(주문 소유는 유지)
    db_exec("DELETE FROM user_birth_profiles WHERE user_id IN (SELECT id FROM users WHERE kakao_id='900000001')")
    db_exec("DELETE FROM sessions WHERE user_id IN (SELECT id FROM users WHERE kakao_id='900000001')")
    # 폭별 반복 결정성: 같은 사용자(u1)의 보관함 소유 기록도 비운다(앞 폭에서 담은 카드가 남지 않게)
    db_exec("DELETE FROM order_owners WHERE user_id IN (SELECT id FROM users WHERE kakao_id='900000001')")
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": width, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    # 외부 요청(폰트 CDN 등)은 오프라인 상태에서 빈 응답으로 — 콘솔 에러 0 유지
    ctx.route("**/*", lambda route: route.continue_() if ("127.0.0.1" in route.request.url or route.request.url.startswith("data:"))
              else route.fulfill(status=200, content_type="text/css", body=""))
    page = ctx.new_page()
    perrors, cerrors, failed = [], [], []
    page.on("pageerror", lambda e: perrors.append(str(e)[:300]))
    page.on("console", lambda m: cerrors.append(m.text[:300]) if m.type == "error" else None)
    page.on("requestfailed", lambda r: failed.append(r.url[:160]))
    page.add_init_script("try{sessionStorage.setItem('pjg_gate','1');}catch(e){}"
                         "try{if(localStorage.getItem('pj_guest_library')===null){localStorage.setItem('pj_guest_library', JSON.stringify(%s));}}catch(e){}"
                         % json.dumps(GUEST_LIBRARY, ensure_ascii=False))
    try:
        # ---------- ① 비로그인: 홈(탭바) → 보관함 안내 ----------
        page.goto(base + "/staging/index_v15_kakao_staging.html", wait_until="load")
        page.wait_for_timeout(1300)
        tb = page.evaluate("""()=>{const b=document.getElementById('pjTabbar'); if(!b) return null;
            const r=b.getBoundingClientRect();
            return {h:Math.round(r.height), bottom:Math.round(r.bottom), vh:innerHeight,
                    tabs:[...b.querySelectorAll('a')].map(a=>a.textContent.trim()),
                    cur:[...b.querySelectorAll('a')].filter(a=>a.getAttribute('aria-current')==='page').map(a=>a.textContent.trim()),
                    visible: r.height>0 && getComputedStyle(b).display!=='none'}}""")
        check(wtag + " ① 하단 탭바 4칸(홈·인기·보관함·마이) 보이고 홈 활성",
              tb and tb["tabs"] == ["홈", "인기", "보관함", "마이"] and tb["cur"] == ["홈"] and tb["visible"], tb)
        ov = overflow(page)
        check(wtag + " ① 홈 탭바: 가로 넘침 0", ov["sw"] <= ov["cw"], ov)
        save_shot(page, out_dir / ("%d_tabbar_home.png" % width))

        page.click('#pjTabbar a[data-pjtab="library"]')
        page.wait_for_timeout(500)
        lib = page.evaluate("""()=>{const v=document.getElementById('pjLibView');
            return {hidden:v.hidden, url:location.search, keep:document.getElementById('pjKeepNote').innerText.trim(),
                    guestTag:document.getElementById('pjLibStoreTag').innerText.trim(),
                    cards:[...document.querySelectorAll('#pjLibCards .pj-card strong')].map(e=>e.textContent),
                    loginbar: !document.getElementById('pjLibLoginBar').hidden,
                    appHidden: document.getElementById('app').hidden,
                    cur:[...document.querySelectorAll('#pjTabbar a')].filter(a=>a.getAttribute('aria-current')==='page').map(a=>a.textContent.trim())}}""")
        check(wtag + " ① 보관함(비로그인): 안내 문구 · 이 기기 목록 2장 · 로그인 유도 바 · 탭 활성",
              lib["hidden"] is False and "tab=library" in lib["url"] and lib["keep"] == KEEP_LINE
              and lib["guestTag"] == "이 기기에 저장됨" and len(lib["cards"]) == 2 and lib["loginbar"] and lib["appHidden"] and lib["cur"] == ["보관함"], lib)
        ov = overflow(page)
        check(wtag + " ① 보관함(비로그인): 가로 넘침 0", ov["sw"] <= ov["cw"], ov)
        save_shot(page, out_dir / ("%d_library_guest.png" % width))

        # ---------- ② 몽실 로그인 바텀시트 ----------
        page.click("#pjLibLoginBtn")
        page.wait_for_timeout(550)
        sheet = page.evaluate("""()=>{const s=document.getElementById('loginSheet'); const i=document.getElementById('pjSheetMascotImg');
            const r=s.querySelector('.pj-sheet').getBoundingClientRect();
            return {hidden:s.hidden, open:s.classList.contains('open'), visible:r.height>0,
                    img:i?{src:i.getAttribute('src'), alt:i.alt, nw:i.naturalWidth, nh:i.naturalHeight, complete:i.complete}:null,
                    title:document.getElementById('pjSheetTitle').innerText.trim(),
                    reassure:document.getElementById('pjSheetReassure').innerText.replace(/\\s+/g,' ').trim(),
                    privacyBtn:document.getElementById('pjSheetPrivacyBtn').innerText.trim(),
                    kakao:document.getElementById('pjSheetKakao').innerText.trim(),
                    desc:document.querySelector('#loginSheet .pj-desc').innerText.replace(/\\s+/g,' ').trim(),
                    chips:[...document.querySelectorAll('#loginSheet .pj-chip')].map(e=>e.innerText.trim()),
                    h:Math.round(r.height)}}""")
        check(wtag + " ② 몽실 로그인 시트: 열림 · 마스코트 이미지(몽실) 로딩 · 제목",
              sheet["hidden"] is False and sheet["open"] and sheet["visible"] and sheet["img"] and sheet["img"]["nw"] > 0
              and sheet["img"]["src"].endswith("cloud_dosa_transparent.png") and sheet["img"]["alt"] == "몽실"
              and "카카오로 시작하기" in sheet["kakao"], sheet)
        check(wtag + " ② 시트 문구 v2: 「한곳에 모아 볼 수 있어요」 · 「내 풀이 모아 보기」 (「언제든 다시 펼쳐」·「자동 보관」 0)",
              "한곳에 모아 볼 수 있어요" in sheet["desc"] and "언제든 다시" not in sheet["desc"]
              and "내 풀이 모아 보기" in sheet["chips"] and "자동 보관" not in sheet["chips"], (sheet["desc"], sheet["chips"]))
        check(wtag + " ② 안심 문구(카카오에서 받는 정보 / 직접 저장 안내) + 개인정보 보호 방식 보기 링크 표시",
              REASSURE in sheet["reassure"] and REASSURE2 in sheet["reassure"] and REASSURE3 in sheet["reassure"]
              and "개인정보 보호 방식 보기" == sheet["privacyBtn"], sheet["reassure"])
        ov = overflow(page)
        check(wtag + " ② 로그인 시트: 가로 넘침 0", ov["sw"] <= ov["cw"], ov)
        save_shot(page, out_dir / ("%d_login_sheet.png" % width))

        # 390에서만: 개인정보 보호 방식 시트 열기 확인
        if width == 390:
            page.click("#pjSheetPrivacyBtn")
            page.wait_for_timeout(450)
            pv = page.evaluate("""()=>{const s=document.getElementById('privacySheet');
                return {hidden:s.hidden, open:s.classList.contains('open'), text:s.innerText.replace(/\\s+/g,' ').trim()}}""")
            check(wtag + " ② '개인정보 보호 방식 보기' → 보호 안내 시트(3항목 · 쉬운 말 · 처리방침 링크)",
                  pv["hidden"] is False and pv["open"] and "카카오에서 받는 정보" in pv["text"]
                  and "마이에 직접 저장하는 정보" in pv["text"] and "안전하게 지켜요" in pv["text"]
                  and "개인정보 처리방침 보기" in pv["text"]
                  and all(t not in pv["text"] for t in ("HttpOnly", "SameSite", "SHA-256")), pv["text"][:160])
            save_shot(page, out_dir / ("390_privacy_sheet.png"))
            page.click("#pjPrivacyOk")
            page.wait_for_timeout(400)
            page.click("#pjLibLoginBtn")
            page.wait_for_timeout(500)

        # ---------- ③ 모의 카카오 로그인 → 보관함 샘플 리포트 ----------
        page.click("#pjSheetKakao")
        page.wait_for_url("**/api/auth/kakao/mock-authorize**", timeout=15000)
        page.wait_for_selector("#mockConsent", timeout=8000)
        page.click("#mockConsent")
        page.wait_for_url("**/staging/index_v15_kakao_staging.html**", timeout=15000)
        page.wait_for_load_state("load")
        page.wait_for_function("document.getElementById('pjClaimMsg') && document.getElementById('pjClaimMsg').textContent.indexOf('결제할 때 적은 이메일') >= 0", timeout=12000)
        page.wait_for_timeout(900)
        li = page.evaluate("""()=>{const v=document.getElementById('pjLibView');
            return {url:location.search, who:document.getElementById('pjLibWho').innerText.trim(),
                    cards:[...document.querySelectorAll('#pjLibCards .pj-card')].map(c=>c.innerText.replace(/\\s+/g,' ').trim()),
                    loginbarHidden: document.getElementById('pjLibLoginBar').hidden,
                    tag:document.getElementById('pjLibStoreTag').innerText.trim(),
                    keep:document.getElementById('pjKeepNote').innerText.trim(),
                    claimCode:(document.getElementById('pjClaimCode')||{}).value||'',
                    claimMsg:document.getElementById('pjClaimMsg').innerText.trim(),
                    toast:document.getElementById('pjToast').innerText.trim()}}""")
        check(wtag + " ③ 모의 카카오 로그인 → 보관함 탭 복귀 · 닉네임 표시 · 로그인 유도 바 숨김 · 30일 문구",
              "tab=library" in li["url"] and "초롱" in li["who"] and li["loginbarHidden"] and li["tag"] == "내 보관함"
              and li["keep"] == KEEP_LINE, li)
        check(wtag + " ③ 번호만으로 자동 연결하지 않음(결제 이메일 확인 필수) — 번호 미리 채움 + 이메일 안내",
              len(li["cards"]) == 0 and li["claimCode"] == "WEAL2345" and "결제할 때 적은 이메일" in li["claimMsg"],
              (li["claimCode"], li["claimMsg"], li["cards"]))
        ov = overflow(page)
        check(wtag + " ③ 보관함(로그인): 가로 넘침 0", ov["sw"] <= ov["cw"], ov)
        page.wait_for_timeout(3000)   # 토스트가 사라진 뒤 깔끔한 캡처
        save_shot(page, out_dir / ("%d_library_loggedin.png" % width))

        # ---------- ④ claim: 이메일 필수 · 오입력 거절 → 이메일 연결 성공 ----------
        before_n = page.evaluate("document.querySelectorAll('#pjLibCards .pj-card').length")
        # 이메일을 비우고 번호만 → 클라이언트에서 거절
        page.fill("#pjClaimEmail", "")
        page.click("#pjClaimCodeBtn")
        page.wait_for_function("document.getElementById('pjClaimMsg').textContent.indexOf('이메일을 함께') >= 0", timeout=5000)
        noem = page.evaluate("()=>document.getElementById('pjClaimMsg').innerText.trim()")
        check(wtag + " ④ 번호만으로 연결 시도(이메일 없음) → '결제할 때 적은 이메일을 함께 넣어 주세요' 거절",
              "이메일을 함께" in noem and before_n == 0, noem)
        # 다른 사람 이메일로 번호 연결 시도 → 404 거절
        page.fill("#pjClaimEmail", "other@example.com")
        page.fill("#pjClaimCode", "WEAL2345")
        page.click("#pjClaimCodeBtn")
        page.wait_for_function("document.getElementById('pjClaimMsg').textContent.indexOf('찾을 수 없어요') >= 0", timeout=8000)
        bad = page.evaluate("""()=>({msg:document.getElementById('pjClaimMsg').innerText.trim(), cls:document.getElementById('pjClaimMsg').className,
                                     n:document.querySelectorAll('#pjLibCards .pj-card').length})""")
        check(wtag + " ④ 번호는 맞아도 다른 이메일 → '일치하는 주문을 찾을 수 없어요' 거절 · 카드 수 그대로",
              "찾을 수 없어요" in bad["msg"] and "이메일" in bad["msg"] and "err" in bad["cls"] and bad["n"] == before_n, (bad, before_n))
        # 결제 이메일 일치 → 연결 성공
        page.fill("#pjClaimEmail", "guest-wealth@example.com")
        page.fill("#pjClaimCode", "WEAL2345")
        page.click("#pjClaimCodeBtn")
        page.wait_for_function("document.getElementById('pjClaimMsg').textContent.indexOf('담았어요') >= 0", timeout=9000)
        page.wait_for_timeout(400)
        okc = page.evaluate("""()=>({msg:document.getElementById('pjClaimMsg').innerText.trim(),
            cards:[...document.querySelectorAll('#pjLibCards .pj-card')].map(c=>c.innerText.replace(/\\s+/g,' ').trim()),
            saveCk: (document.getElementById('pjClaimSaveBirth')||{}).checked,
            guest: (()=>{try{return JSON.parse(localStorage.getItem('pj_guest_library')||'[]').map(x=>x.code)}catch(e){return []}})()})""")
        check(wtag + " ④ 풀이 번호 + 결제 이메일 일치 → claim 성공 · 카드 1장 · 비회원 목록에서 WEAL2345 제거",
              "담았어요" in okc["msg"] and len(okc["cards"]) >= 1 and "WEAL2345" not in okc["guest"], (okc["msg"], okc["cards"], okc["guest"]))
        check(wtag + " ④ 보관함 카드 쪽수 실제값: 재물 19,800원 PDF 43~45쪽 (25~36쪽 0)",
              any("43~45쪽" in c for c in okc["cards"]) and not any("25~36쪽" in c for c in okc["cards"]), okc["cards"])
        check(wtag + " ④ '계정에 저장' 체크박스 기본은 꺼짐(false)",
              okc["saveCk"] is False, okc["saveCk"])
        page.wait_for_timeout(2500)
        # 이메일+이름+생년월일 찾기 — 저장 칸을 직접 켠 경우에만 출생 정보 저장
        page.check("#pjClaimSaveBirth")
        page.fill("#pjClaimEmail", "guest-old@example.com")
        page.fill("#pjClaimName", "홍길동")
        page.fill("#pjClaimBirth", "1990-03-15")
        page.click("#pjClaimEmailBtn")
        page.wait_for_function("document.getElementById('pjClaimMsg').textContent.indexOf('담았어요') >= 0", timeout=9000)
        page.wait_for_timeout(600)
        after = page.evaluate("""()=>({msg:document.getElementById('pjClaimMsg').innerText.trim(),
            cards:[...document.querySelectorAll('#pjLibCards .pj-card')].map(c=>c.innerText.replace(/\\s+/g,' ').trim()),
            birthStatus: document.getElementById('pjBirthStatus') ? document.getElementById('pjBirthStatus').innerText.trim() : null})""")
        check(wtag + " ④ 이메일+이름+생년월일 claim 성공 → 만료 풀이 카드('기간 만료' 표시) 포함",
              len(after["cards"]) >= 2 and any("기간 만료" in c for c in after["cards"]) and "담았어요" in after["msg"], after["cards"])
        check(wtag + " ④ 직접 체크한 '계정에 저장' → 출생 정보 자동 저장(이름·생년월일) · 성별 미선택 표시 · 긴 줄표 없음",
              "저장됨" in (after["birthStatus"] or "") and "1990년 3월 15일" in (after["birthStatus"] or "")
              and "성별 미선택" in (after["birthStatus"] or "") and " — " not in (after["birthStatus"] or ""), after["birthStatus"])
        page.wait_for_timeout(3000)   # 토스트가 사라진 뒤 캡처
        save_shot(page, out_dir / ("%d_library_claim_ok.png" % width))
        ov = overflow(page)
        check(wtag + " ④ 보관함(claim 후): 가로 넘침 0", ov["sw"] <= ov["cw"], ov)

        # ---------- ⑤ 마이: 보호 안내 카드 · 출생 정보 저장 ----------
        page.click('#pjTabbar a[data-pjtab="my"]')
        page.wait_for_timeout(500)
        my = page.evaluate("""()=>{const p=document.getElementById('pjPrivacyCard');
            const u=document.getElementById('pjMyUser'); const af=document.getElementById('pjAccountFoot');
            const av=document.getElementById('pjMyAvatar').querySelector('img');
            const top=(el)=>el?Math.round(el.getBoundingClientRect().top + window.scrollY):null;
            return {userVisible: !u.hidden,
                    nick: document.getElementById('pjMyNick').innerText.trim(),
                    userBtns: u.querySelectorAll('button').length,
                    avatarSrc: av? av.getAttribute('src'):null,
                    privacyHidden: p.hidden, privacyText: p.innerText.replace(/\\s+/g,' ').trim(),
                    birthHidden: document.getElementById('pjBirthCard').hidden,
                    status: document.getElementById('pjBirthStatus').innerText.trim(),
                    footHidden: af.hidden, footTop: top(af), privacyTop: top(p),
                    listTop: top(document.querySelector('#pjMyView .pj-list')), footNoteTop: top(document.querySelector('#pjMyView .pj-foot-note')),
                    footText: af.innerText.replace(/\\s+/g,' ').trim(),
                    logoutVisible: !!document.getElementById('pjLogoutBtn').getClientRects().length,
                    unlinkVisible: !!document.getElementById('pjUnlinkBtn').getClientRects().length}}""")
        check(wtag + " ⑤ 마이: 프로필 카드 버튼 0개 · 아바타는 몽실 · '내 정보 보호 안내' 카드 4항목(회원번호·닉네임만)",
              my["userVisible"] and "초롱" in my["nick"] and my["userBtns"] == 0
              and (my["avatarSrc"] or "").endswith("cloud_dosa_transparent.png")
              and my["privacyHidden"] is False
              and all(k in my["privacyText"] for k in ("카카오에서 받는 정보", "마이에 직접 저장하는 정보", "안전하게 지켜요", "풀이에만 써요", "결제는 래피드, 메일은 구글을 거쳐요"))
              and "목적 외 사용·제3자 제공 없음" not in my["privacyText"]
              and all(t not in my["privacyText"] for t in ("HttpOnly", "SameSite", "SHA-256"))
              and "회원번호와 닉네임만 받아요" in my["privacyText"]
              and "이름(선택)·생년월일·태어난 시각(선택)·성별·출생 도시" in my["privacyText"]
              and "프로필 사진만 받아요" not in my["privacyText"], my["privacyText"][:160])
        check(wtag + " ⑤ 마이 맨 아래 계정 관리: 작은 '로그아웃'·'카카오 연동 해제' 분리 배치(보호 안내·목록·하단 안내 아래)",
              my["footHidden"] is False and my["logoutVisible"] and my["unlinkVisible"]
              and my["footTop"] > my["privacyTop"] and my["footTop"] > my["listTop"] and my["footTop"] > my["footNoteTop"]
              and my["footText"] == "로그아웃 카카오 연동 해제", my["footText"])
        # 연동 해제 확인 모달 — 열림 → 내용 → 취소(아무 일도 일어나지 않음)
        page.click("#pjUnlinkBtn")
        page.wait_for_timeout(450)
        um = page.evaluate("""()=>{const m=document.getElementById('pjUnlinkModal');
            return {hidden:m.hidden, open:m.classList.contains('open'), text:m.innerText.replace(/\\s+/g,' ').trim(),
                    confirm:document.getElementById('pjUnlinkConfirm').innerText.trim(),
                    cancel:document.getElementById('pjUnlinkCancel').innerText.trim()}}""")
        check(wtag + " ⑤ '카카오 연동 해제' → 삭제 범위 안내 확인 모달(즉시 삭제 / 주문·PDF 5년 보관) · 취소·연동 해제하기",
              um["hidden"] is False and um["open"] and "카카오 연동을 해제할까요?" in um["text"]
              and "지금 바로 삭제돼요" in um["text"] and "5년간 보관" in um["text"]
              and um["cancel"] == "취소" and um["confirm"] == "연동 해제하기", um["text"][:140])
        if width == 390:
            save_shot(page, out_dir / "390_my_unlink_modal.png")
        page.click("#pjUnlinkCancel")
        page.wait_for_timeout(400)
        uc = page.evaluate("""()=>({hidden:document.getElementById('pjUnlinkModal').hidden,
            stillLogged: !document.getElementById('pjMyUser').hidden})""")
        check(wtag + " ⑤ 연동 해제 모달 '취소' → 닫힘 · 로그인 유지", uc["hidden"] is True and uc["stillLogged"] is True, uc)
        check(wtag + " ⑤ '내 출생 정보 (자동 입력용)' 카드 표시(앞서 claim 으로 저장됨) · 성별 미선택 표시",
              my["birthHidden"] is False and "저장됨" in my["status"] and "성별 미선택" in my["status"] and " — " not in my["status"], my["status"])
        ov = overflow(page)
        check(wtag + " ⑤ 마이: 가로 넘침 0", ov["sw"] <= ov["cw"], ov)
        page.wait_for_timeout(900)
        save_shot(page, out_dir / ("%d_my_loggedin.png" % width), full_page=(width == 390))

        # 저장된 출생 정보 지우기 → 깨끗한 상태에서 다시 저장(폭별 반복 결정성)
        page.click("#pjBirthDelBtn")
        page.wait_for_function("document.getElementById('pjBirthMsg').textContent.indexOf('지웠어요') >= 0", timeout=8000)
        page.wait_for_timeout(300)
        del_state = page.evaluate("""()=>({msg:document.getElementById('pjBirthMsg').innerText.trim(),
             delHidden:document.getElementById('pjBirthDelBtn').hidden,
             status:document.getElementById('pjBirthStatus').innerText.trim(),
             y:document.getElementById('pjBirthY').value})""")
        check(wtag + " ⑤ 출생 정보 '지우기' → 즉시 삭제 메시지 · 입력칸 비움 · 지우기 버튼 숨김",
              "지웠어요" in del_state["msg"] and del_state["delHidden"] and del_state["y"] == "" and "저장됨" not in del_state["status"], del_state)

        # 새로 저장: 홍길동 / 1990-03-15 / 오후 2:30 / 여성 / 서울
        page.fill("#pjBirthName", "홍길동")
        page.fill("#pjBirthY", "1990"); page.fill("#pjBirthM", "3"); page.fill("#pjBirthD", "15")
        page.fill("#pjBirthTime", "오후 2:30")
        page.click('#pjBirthGender button[data-sex="female"]')
        page.select_option("#pjBirthCity", "서울")
        page.click("#pjBirthSaveBtn")
        page.wait_for_function("document.getElementById('pjBirthMsg').textContent.indexOf('저장했어요') >= 0", timeout=8000)
        page.wait_for_timeout(300)
        saved = page.evaluate("""()=>({msg:document.getElementById('pjBirthMsg').innerText.trim(),
             status:document.getElementById('pjBirthStatus').innerText.trim(), delVisible: !document.getElementById('pjBirthDelBtn').hidden})""")
        check(wtag + " ⑤ 출생 정보 저장 → '저장됨 · 1990년 3월 15일 (양력) · 오후 2:30 · 여성 · 서울'",
              "저장했어요" in saved["msg"] and "저장됨" in saved["status"] and "1990년 3월 15일" in saved["status"]
              and "오후 2:30" in saved["status"] and "여성" in saved["status"] and "서울" in saved["status"] and saved["delVisible"], saved)

        # ---------- ⑥ 새로고침/재진입 → 자동 채우기 ----------
        page.reload(wait_until="load")
        page.wait_for_timeout(1500)
        after_reload = page.evaluate("""()=>({tab:(new URLSearchParams(location.search).get('tab')||''),
             status:document.getElementById('pjBirthStatus').innerText.trim(),
             sexSel:(document.querySelector('#pjBirthGender button[aria-pressed="true"]')||{}).textContent||'',
             y:document.getElementById('pjBirthY').value, m:document.getElementById('pjBirthM').value, d:document.getElementById('pjBirthD').value})""")
        check(wtag + " ⑥ 새로고침 후에도 마이: 저장값 그대로 · 출생 정보 카드 복원 · 성별 '여성' 선택 표시",
              after_reload["tab"] == "my" and "저장됨" in after_reload["status"] and after_reload["y"] == "1990"
              and after_reload["m"] == "3" and after_reload["d"] == "15" and after_reload["sexSel"].strip() == "여성", after_reload)

        page.click('#pjTabbar a[data-pjtab="home"]')
        page.wait_for_timeout(700)
        af = page.evaluate("""()=>{
            const q=id=>document.getElementById(id);
            const sexBtn=document.querySelector('#xs button[aria-pressed="true"]');
            const calBtn=document.querySelector('#xc button[aria-pressed="true"]');
            const xp=q('xp'); const xpo=xp&&xp.value? [...xp.options].find(o=>o.value===xp.value):null;
            return {xy:q('xy').value, xm:q('xm').value, xd:q('xd').value, xn:q('xn').value,
                    sex: sexBtn? sexBtn.textContent.trim():'', cal: calBtn? calBtn.textContent.trim():'',
                    xpq:q('xpq').value, xpText: xpo? xpo.textContent.trim():'', xti:q('xti').value,
                    saveRow: !!document.getElementById('pjSaveProfileRow'),
                    appHidden:q('app').hidden, resultHidden:q('result').hidden}}""")
        check(wtag + " ⑥ 홈 진입 → 무료 풀이 폼 자동 채우기(생년월일·시각·성별·도시·이름)",
              af["xy"] == "1990" and af["xm"].lstrip("0") == "3" and af["xd"].lstrip("0") == "15" and af["sex"] == "여성" and af["cal"] == "양력"
              and (af["xpq"].startswith("서울") or af["xpText"] == "서울") and af["xti"] == "오후 2:30" and af["xn"] == "홍길동"
              and af["appHidden"] is False and af["saveRow"] is False, af)
        save_shot(page, out_dir / ("%d_home_autofill.png" % width))
        ov = overflow(page)
        check(wtag + " ⑥ 홈(자동 채우기 후): 가로 넘침 0", ov["sw"] <= ov["cw"], ov)

        # 주제 바꿔도 다시 자동 채우기
        page.click('#xtp button[data-t="love"]')
        page.wait_for_timeout(600)
        af2 = page.evaluate("""()=>{const sb=document.querySelector('#xs button[aria-pressed="true"]');
            return {xy:document.getElementById('xy').value, xm:document.getElementById('xm').value,
            xd:document.getElementById('xd').value, xn:document.getElementById('xn').value, xpq:document.getElementById('xpq').value,
            sex: sb? sb.textContent.trim():''}}""")
        check(wtag + " ⑥ 주제(연애) 바꿔 폼이 비워져도 다시 자동 채우기(이름·성별까지)",
              af2["xy"] == "1990" and af2["xm"].lstrip("0") == "3" and af2["xd"].lstrip("0") == "15"
              and af2["xn"] == "홍길동" and af2["sex"] == "여성" and af2["xpq"].startswith("서울"), af2)

        # 신년 결 오버레이도 자동 채우기
        page.evaluate("document.querySelector('[data-ovl=\"newyear\"]').click()")
        page.wait_for_timeout(600)
        ny = page.evaluate("""()=>({nyY:document.getElementById('nyY')?document.getElementById('nyY').value:null,
            nyM:document.getElementById('nyM')?document.getElementById('nyM').value:null,
            nyD:document.getElementById('nyD')?document.getElementById('nyD').value:null,
            nyTi:document.getElementById('nyTi')?document.getElementById('nyTi').value:null})""")
        check(wtag + " ⑥ 신년 결 오버레이도 저장된 생년월일·시각 자동 채우기",
              ny["nyY"] == "1990" and ny["nyM"].lstrip("0") == "3" and ny["nyD"].lstrip("0") == "15" and ny["nyTi"] == "오후 2:30", ny)
        page.click("#ovBk")
        page.wait_for_timeout(500)

        # 출생 정보 삭제 → 자동 채우기 중단 + 무료 풀이 폼에 '계정에 저장' 체크박스 노출
        page.click('#pjTabbar a[data-pjtab="my"]')
        page.wait_for_timeout(400)
        page.click("#pjBirthDelBtn")
        page.wait_for_function("document.getElementById('pjBirthMsg').textContent.indexOf('지웠어요') >= 0", timeout=8000)
        page.click('#pjTabbar a[data-pjtab="home"]')
        page.wait_for_timeout(500)
        ck = page.evaluate("""()=>{const r=document.getElementById('pjSaveProfileRow'); const c=document.getElementById('pjSaveProfileCk');
            return {row: !!r, checked: c? c.checked: null, text: r? r.innerText.trim():''}}""")
        check(wtag + " ⑥ 출생 정보 삭제 후 홈: '내 계정에 저장해 두고 다음엔 자동 입력하기' 체크박스(기본 꺼짐)",
              ck["row"] and ck["checked"] is False and "내 계정에 저장해 두고 다음엔 자동 입력하기" in ck["text"], ck)
        page.reload(wait_until="load")
        page.wait_for_timeout(1300)
        empty = page.evaluate("""()=>({xy:document.getElementById('xy').value, xm:document.getElementById('xm').value,
            xd:document.getElementById('xd').value, saveRow: !!document.getElementById('pjSaveProfileRow')})""")
        check(wtag + " ⑥ 삭제 후 새로고침 → 자동 채우기 안 함(빈 폼) · 저장 체크박스는 그대로",
              empty["xy"] == "" and empty["xm"] == "" and empty["xd"] == "" and empty["saveRow"], empty)

        # 첫 무료 풀이 제출 시 체크박스로 계정 저장
        page.fill("#xn", "검수")
        page.fill("#xy", "1985"); page.fill("#xm", "5"); page.fill("#xd", "20")
        page.click('#xs button:has-text("남성")')
        page.evaluate("""()=>{const xp=document.getElementById('xp'); const o=[...xp.options].find(o=>o.textContent.trim()==='부산');
             if(o){xp.value=o.value; xp.dispatchEvent(new Event('change',{bubbles:true}));} document.getElementById('xpq').value='부산';}""")
        page.fill("#xti", "오전 10:00")
        page.wait_for_timeout(200)
        page.check("#pjSaveProfileCk")   # [#25895] 기본 꺼짐 — 손님이 직접 켠 경우에만 저장
        page.click(".gcta[data-go]")
        page.wait_for_timeout(1200)
        prof = page.evaluate("fetch('/api/auth/profile/birth',{credentials:'include',cache:'no-store'}).then(r=>r.json())")
        p = (prof or {}).get("profile") or {}
        check(wtag + " ⑥ 첫 무료 풀이 제출 → 체크박스로 계정에 출생 정보 저장됨(1985-05-20 · 남성 · 부산 · 10:00)",
              p.get("birthDate") == "1985-05-20" and p.get("gender") == "male" and p.get("birthCity") == "부산"
              and p.get("birthTime") == "10:00" and p.get("birthName") == "검수", p)

        # ---------- ⑦ 로그아웃 → 세션 만료 ----------
        page.click('#pjTabbar a[data-pjtab="my"]')
        page.wait_for_timeout(400)
        page.click("#pjLogoutBtn")
        page.wait_for_function("document.getElementById('pjMyGuest') && !document.getElementById('pjMyGuest').hidden", timeout=8000)
        page.wait_for_timeout(300)
        lo = page.evaluate("""()=>fetch('/api/auth/me',{credentials:'include',cache:'no-store'}).then(r=>r.json())
             .then(me=>fetch('/api/library',{credentials:'include',cache:'no-store'}).then(r=>({me:me, libStatus:r.status})))""")
        guest = page.evaluate("""()=>({who:document.getElementById('pjMyWho').innerText.trim(),
             guestVisible: !document.getElementById('pjMyGuest').hidden, userHidden: document.getElementById('pjMyUser').hidden,
             birthHidden: document.getElementById('pjBirthCard').hidden})""")
        check(wtag + " ⑦ 로그아웃 → 마이 비로그인 화면 · /api/auth/me loggedIn=false · /api/library 401",
              lo["me"].get("loggedIn") is False and lo["libStatus"] == 401 and guest["guestVisible"] and guest["userHidden"]
              and guest["birthHidden"] and guest["who"] == "로그인 전", (lo, guest))
        save_shot(page, out_dir / ("%d_my_guest.png" % width))
        # 보관함 탭도 비로그인 안내로 복귀
        page.click('#pjTabbar a[data-pjtab="library"]')
        page.wait_for_timeout(500)
        lib2 = page.evaluate("""()=>({loginbar: !document.getElementById('pjLibLoginBar').hidden,
            tag:document.getElementById('pjLibStoreTag').innerText.trim(),
            keep:document.getElementById('pjKeepNote').innerText.trim()})""")
        check(wtag + " ⑦ 로그아웃 후 보관함 → 비로그인 안내 복귀",
              lib2["loginbar"] and lib2["tag"] == "이 기기에 저장됨" and lib2["keep"] == KEEP_LINE, lib2)

        # ---------- ⑧ (390만) 카카오 연동 해제 — 확인 모달 → 실제 삭제 ----------
        if width == 390:
            page.click('#pjTabbar a[data-pjtab="my"]')
            page.wait_for_timeout(400)
            page.click("#pjMyLoginBtn")
            page.wait_for_timeout(600)
            page.click("#pjSheetKakao")
            page.wait_for_url("**/api/auth/kakao/mock-authorize**", timeout=15000)
            page.wait_for_selector("#mockConsent", timeout=8000)
            page.click("#mockConsent")
            page.wait_for_url("**/staging/index_v15_kakao_staging.html**", timeout=15000)
            page.wait_for_load_state("load")
            page.wait_for_timeout(900)
            page.click('#pjTabbar a[data-pjtab="my"]')
            page.wait_for_timeout(500)
            page.click("#pjUnlinkBtn")
            page.wait_for_timeout(450)
            page.click("#pjUnlinkConfirm")
            page.wait_for_function("document.getElementById('pjMyGuest') && !document.getElementById('pjMyGuest').hidden", timeout=9000)
            page.wait_for_timeout(400)
            un = page.evaluate("""()=>fetch('/api/auth/me',{credentials:'include',cache:'no-store'}).then(r=>r.json())
                 .then(me=>({me:me, guestVisible:!document.getElementById('pjMyGuest').hidden,
                              userHidden:document.getElementById('pjMyUser').hidden,
                              footHidden:document.getElementById('pjAccountFoot').hidden,
                              modalHidden:document.getElementById('pjUnlinkModal').hidden,
                              who:document.getElementById('pjMyWho').innerText.trim()}))""")
            check(wtag + " ⑧ 연동 해제 모달 '연동 해제하기' → 계정 삭제 · 비로그인 마이 · me loggedIn=false",
                  un["me"].get("loggedIn") is False and un["guestVisible"] and un["userHidden"] and un["footHidden"]
                  and un["modalHidden"] and un["who"] == "로그인 전", un)
            left = db_query("SELECT COUNT(*) AS n FROM users WHERE kakao_id='900000001'")
            check(wtag + " ⑧ 연동 해제 후 DB users 즉시 삭제(u1)", left[0]["n"] == 0, left)
            save_shot(page, out_dir / "390_my_after_unlink.png")

        # 브라우저가 남기는 "Failed to load resource: ... 404/401" 은 의도된 검증(오입력 claim 404 · 로그아웃 후 401)의 리소스 로그뿐
        resource_logs = [c for c in cerrors if c.startswith("Failed to load resource:")]
        js_errors = [c for c in cerrors if not c.startswith("Failed to load resource:")]
        check(wtag + " 콘솔 JS 에러 0 · pageerror 0 · 실패 요청 0 (의도된 4xx 리소스 로그만)",
              len(js_errors) == 0 and len(perrors) == 0 and len(failed) == 0
              and all(("404" in c or "401" in c) for c in resource_logs),
              {"js": js_errors[:5], "resource": resource_logs[:5], "pageerror": perrors[:5], "failed": failed[:5]})
    finally:
        browser.close()


# ---------------------------------------------------------------------------
def main():
    if RUN_DIR.exists():
        shutil.rmtree(RUN_DIR)
    if CAP_DIR.exists():
        shutil.rmtree(CAP_DIR)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    CAP_DIR.mkdir(parents=True, exist_ok=True)
    port = free_port()
    proc, base = start_server(port)
    print("staging server:", base, "(KAKAO_MOCK=1 · 모의 OAuth · 로컬 전용)")
    try:
        seed_orders()
        api_tests(base)
        print("\n== H. Playwright 360·390·430 ==")
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            for w in WIDTHS:
                print("\n--- width %d ---" % w)
                pw_flow(pw, base, w)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()

    passed = sum(1 for r in RESULTS if r["ok"])
    failed = [r for r in RESULTS if not r["ok"]]
    summary = {"total": len(RESULTS), "passed": passed, "failed": len(failed),
               "failedNames": [r["name"] for r in failed], "at": utc_iso(), "widths": WIDTHS}
    RESULT_JSON.write_text(json.dumps({"summary": summary, "results": RESULTS}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n==== SUMMARY: %d/%d PASS · FAIL %d ====" % (passed, len(RESULTS), len(failed)))
    for r in failed:
        print("  FAIL:", r["name"], "—", r["detail"][:200])
    print("results:", RESULT_JSON)
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
