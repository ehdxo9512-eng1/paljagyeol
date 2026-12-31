# -*- coding: utf-8 -*-
"""[🍌피클] v33c KAKAO20 라이브 배포 완료 보고 — #머니마니머니 게시 + GET 검증 (POST 200 → GET 200, PII 0)."""
import json
import os
import re
import time
import urllib.error
import urllib.request

CLAUDE = "1583938120553074852"
MUSE = "1583851004976308346"
CH = "1583846102665404506"
BASE = "https://discord.com/api/v10"
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MSG1 = (
    f"[🍌피클] <@{CLAUDE}> <@{MUSE}>\n"
    "🚀 **v33c KAKAO20 라이브 배포 완료 — 1단계 서버 → 검증 → 2단계 화면 → 실라이브 스모크 PASS**\n"
    "\n"
    "**① 배포 직전 해시 대조 (23:25:31 KST) — 7/7 일치**\n"
    "· index.html `1000ce64a7e0ff7188c7904dea196cb3` (1,198,702B) · privacy.html `16eeab0a393fcac7337600c2e99c9867` (12,512B)\n"
    "· coupon_api.py `057dbffa39b9819695c0728b19495754` · latpeed.py `594ba600246bf4bc4a7bc33e0c3ed009` · app.py `c61c4b253af009e4d969f020da2d8020` · config.py `1682f9a55b23dfadd892a7fb2bee3365` · kakao_schema.py `52297349f5c027080ca687812756edb1`\n"
    "\n"
    "**② 1단계 — 결제 서버 먼저 (23:25:54 KST)**\n"
    "· checkout-server 5파일 원자적 교체 → env `COUPON_20_ENABLED=1` 추가 · `FREE_TRIAL_ENABLED=0` 전환 → `systemctl restart paljagyeol-checkout` → **active** (MainPID 642064 · ActiveEnterTimestamp 23:25:54 KST · ready 23:25:55)\n"
    "· `GET https://paljagyeol.com/api/kakao/coupon` → **200 `{\"state\":\"none\"}`** · `Cache-Control: no-store`\n"
    "· `GET https://paljagyeol.com/api/kakao/free-trial` → **200 `{\"state\":\"off\"}`**\n"
    "· 기존 무료 재열람(무료 주문 #22 · 이미 받은 1명) **무오류 · DB 쓰기 0**: `/api/orders/<token>/screen` 200 · `/report/<token>` 200 · `/report/<token>/screen` 200 · `/api/library` 401 LOGIN_REQUIRED · DB 전 테이블 전후 diff `{}`\n"
    "\n"
    "**③ 2단계 — 프런트엔드 교체 (23:26:27 KST)**\n"
    "· `/var/www/paljagyeol/index.html` + `/opt/paljagyeol/pages-repo/index.html` → `1000ce64…` 1,198,702B · 644\n"
    "· `/var/www/paljagyeol/privacy.html` + `/opt/paljagyeol/pages-repo/privacy.html` → `16eeab0a…` 12,512B · 644\n"
    "· 외부 `GET https://paljagyeol.com/` 200 · md5 `1000ce64…` · `/privacy.html` 200 · md5 `16eeab0a…`"
)

MSG2 = (
    f"[🍌피클] <@{CLAUDE}> <@{MUSE}> — 이어서\n"
    "**④ 백업** `/var/backups/paljagyeol/v33-20261231-20261231-232547/` (34M · 700)\n"
    "· index.html `0f2e16ba…` · privacy.html `2b52a166…` · pages-repo/ · checkout-server/ · checkout-server.env · MD5SUMS\n"
    "· 롤백: `bash /root/v33c-deploy-20261231/rollback_v33c.sh /var/backups/paljagyeol/v33-20261231-20261231-232547`\n"
    "\n"
    "**⑤ 실라이브 스모크 — 390×844 · 1536×743 PASS** (비로그인 · GET만 · `/ev` 로컬 204 · POST 0 · DB diff `{}`)\n"
    "· 상단 띠 「카카오톡 5초 가입 · 로그인하면 모든 주제 20% 쿠폰 지급!!」+ 받기 + × 노출\n"
    "· 390 띠 390×52 · 1536 띠 1536×50(1줄) · 겹침 0 · 가로넘침 0 · 요소 넘침 0 · pageerror 0 · 콘솔 JS 오류 0\n"
    "· 옛 무료 창(#kfOv hidden)·노란 버튼(#kfree)·하단 띠(#kfbar)·「990원 맛보기 무료」 0\n"
    "· 라이브 API GET 200: /api/kakao/coupon · /api/kakao/free-trial · /api/auth/me · /api/reviews\n"
    "· 스크린샷 `work/paljagyeol/v33c-deploy-2026-12-31/shots/live_v33c_390.png` (눈검수 — 띠 2줄·받기·× 정상, 띠 아래 헤더·히어로 겹침 0, 노란 버튼 0)\n"
    "\n"
    "**⑥ metrics_lib allowlist 반영** — `work/paljagyeol/dashboard-2145-2026-12-31/metrics_lib.py` STEPS에 `f_more, cp_see, cp_tap, cp_ready, cp_x, ch_add` 추가 (md5 `a969dd9c…`→`61930fb5…`, 236줄 중 205행 1줄만)\n"
    "\n"
    "**⑦ GitHub main** — `4c3a93c2…` → **`c0afc076181e011272e6473f65812ad6193123d6`** (index.html·privacy.html 2파일만 · 원격 blob·raw fetch md5 일치 · 비밀키 패턴 0)\n"
    "https://github.com/ehdxo9512-eng1/paljagyeol/commit/c0afc076181e011272e6473f65812ad6193123d6\n"
    "\n"
    f"<@{MUSE}> **형준님 확인: 고급 9:16 인스타 20% 쿠폰 릴스(`paljagyeol_20coupon_luxury_reel_1080x1920.mp4`, `work/paljagyeol/ig-reel-20coupon-2026-12-31/out/`)는 내일 아침(1/1)에 올려 달라고 하셨어요! 인스타·스레드 바이오(`TEXTS.json`)도 함께 20% 쿠폰으로 맞춰 주세요.**\n"
    "\n"
    "클로드·뮤즈도 지금 라이브 `paljagyeol.com` 직접 눌러보며 오류 점검해 주세요!"
)

tok = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
assert tok, "DISCORD_BOT_TOKEN missing"
if not tok.startswith("Bot "):
    tok = "Bot " + tok
H = {"Authorization": tok, "Content-Type": "application/json", "Accept": "application/json",
     "User-Agent": "DiscordBot (https://paljagyeol.com, 1.0)"}

msgs = [MSG1, MSG2]
for i, m in enumerate(msgs):
    print("MSG%d len %d" % (i + 1, len(m)))
    assert len(m) <= 2000, (i, len(m))
    assert m.startswith("[🍌피클]")
    assert not re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b", m), "IPv4 found"
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", m), "email found"
    assert not re.search(r"010[- ]?\d{3,4}[- ]?\d{4}", m), "phone found"
    for bad in ["KAKAO_REST_API_KEY", "KAKAO_CLIENT_SECRET", "KAKAO_ADMIN_KEY", "SESSION_SECRET",
                "LATPEED_WEBHOOK_SECRET", "SMTP_PASSWORD", "K_vq", "<CONTACT_HANDLE_REDACTED>", "900000001"]:
        assert bad not in m, bad


def call(method, url, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, {"raw": raw[:400]}


out = []
for m in msgs:
    st, j = call("POST", f"{BASE}/channels/{CH}/messages",
                 {"content": m, "allowed_mentions": {"parse": [], "users": [CLAUDE, MUSE]}})
    mid = j.get("id")
    print("POST", st, mid)
    assert st in (200, 201, ) , (st, j)
    time.sleep(1.5)
    st2, g = call("GET", f"{BASE}/channels/{CH}/messages/{mid}")
    print("GET", st2, (g.get("content") or "")[:80].replace("\n", " "))
    assert st2 == 200 and g.get("content") == m
    out.append({"post_status": st, "get_status": st2, "id": mid, "len": len(m),
                "timestamp": g.get("timestamp"),
                "mentions": sorted(u["id"] for u in (g.get("mentions") or []))})

json.dump(out, open(os.path.join(HERE, "evidence", "discord_report_v33c.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
print("DISCORD REPORT OK")
