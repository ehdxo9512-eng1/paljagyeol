#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GitHub main 미러 — v33c index.html + privacy v33b 동기화 (Git Data API · 2파일만)."""
import base64
import hashlib
import json
import pathlib
import re
import subprocess

REPO = "ehdxo9512-eng1/paljagyeol"
WD = pathlib.Path(__file__).resolve().parent.parent
ROOT = WD.parent / "v33-gates-2026-12-31"
EV = WD / "evidence" / "github_main_sync_v33c.json"

FILES = {
    "index.html": {
        "src": ROOT / "src/v33c/index.html",
        "new_md5": "1000ce64a7e0ff7188c7904dea196cb3",
        "old_md5": "0f2e16baca61fe325b644ca9720064cc",
        "size": 1198702,
    },
    "privacy.html": {
        "src": ROOT / "privacy.patched_v33b.html",
        "new_md5": "16eeab0a393fcac7337600c2e99c9867",
        "old_md5": "2b52a166c57542a22d1b7e5fc8b73074",
        "size": 12512,
    },
}


def gh(args, body=None, raw=False):
    if isinstance(args, str):
        args = [args]
    cmd = ["gh", "api", *args]
    inp = None
    if body is not None:
        cmd += ["--input", "-"]
        inp = json.dumps(body).encode("utf-8")
    r = subprocess.run(cmd, input=inp, capture_output=True, cwd="/workspace")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[:800])
    out = r.stdout
    return out if raw else (json.loads(out.decode("utf-8")) if out.strip() else None)


data = {}
for name, f in FILES.items():
    b = f["src"].read_bytes()
    assert hashlib.md5(b).hexdigest() == f["new_md5"] and len(b) == f["size"], name
    data[name] = b

ref = gh("repos/%s/git/ref/heads/main" % REPO)
base_sha = ref["object"]["sha"]
base_commit = gh("repos/%s/git/commits/%s" % (REPO, base_sha))
base_tree = base_commit["tree"]["sha"]
tree = gh("repos/%s/git/trees/%s?recursive=1" % (REPO, base_tree))
by_path = {t["path"]: t for t in tree["tree"] if t["type"] == "blob"}
print("BASE main", base_sha, "| files in tree:", len(by_path))

old_bytes = {}
for name, f in FILES.items():
    ent = by_path[name]
    blob = gh("repos/%s/git/blobs/%s" % (REPO, ent["sha"]))
    ob = base64.b64decode(blob["content"])
    old_md5 = hashlib.md5(ob).hexdigest()
    print(" old", name, old_md5, len(ob), "B")
    assert old_md5 == f["old_md5"], (name, old_md5)
    old_bytes[name] = len(ob)

tree_items = []
for name, f in FILES.items():
    blob = gh("repos/%s/git/blobs" % REPO, {"content": base64.b64encode(data[name]).decode("ascii"), "encoding": "base64"})
    tree_items.append({"path": name, "mode": "100644", "type": "blob", "sha": blob["sha"]})
new_tree = gh("repos/%s/git/trees" % REPO, {"base_tree": base_tree, "tree": tree_items})

msg = (
    "v33c: 카카오 로그인 20% 쿠폰 KAKAO20 + 무료 맛보기 종료 — index.html 0f2e16ba→1000ce64 (1,198,702B) · "
    "privacy.html 2b52a166→16eeab0a (12,512B)\n\n"
    "· 화면 v33c: 상단 띠 「카카오톡 5초 가입 · 로그인하면 모든 주제 20% 쿠폰 지급!!」+ 받기 + × · "
    "쿠폰가 792/2,392/7,920/15,840원 · 로그인·사용·끄기 상태(GET /api/kakao/coupon none/ready/used/off) · "
    "옛 990원 무료 창·노란 버튼 제거 · 카카오톡 채널 추가 버튼 · 이벤트 f_more/cp_see/cp_tap/cp_ready/cp_x/ch_add\n"
    "· 서버(같은 날 라이브): checkout-server 5파일(coupon_api.py 신규 057dbffa · app c61c4b25 · config 1682f9a5 · "
    "kakao_schema 52297349 · latpeed 594ba600) + env COUPON_20_ENABLED=1 · FREE_TRIAL_ENABLED=0\n"
    "· privacy v33b: 「2026년 12월 31일에 무료 맛보기를 받으신 분」 항목(제공 후 30일 · 표시 1년) 복원\n"
    "· 형준님 전권 위임(#49665·#49797·#49804) · 라이브 2026-12-31 23:25:54~23:26:27 KST 배포 · "
    "실라이브 390×844·1536×743 스모크 PASS (pageerror 0 · 콘솔 오류 0 · 겹침 0 · 가로넘침 0)"
)
commit = gh("repos/%s/git/commits" % REPO, {"message": msg, "tree": new_tree["sha"], "parents": [base_sha]})
upd = gh("repos/%s/git/refs/heads/main" % REPO, {"sha": commit["sha"], "force": False}, raw=True)

ref2 = gh("repos/%s/git/ref/heads/main" % REPO)
after_sha = ref2["object"]["sha"]
after_commit = gh("repos/%s/git/commits/%s" % (REPO, after_sha))
after_tree = gh("repos/%s/git/trees/%s?recursive=1" % (REPO, after_commit["tree"]["sha"]))
after_map = {t["path"]: t["sha"] for t in after_tree["tree"] if t["type"] == "blob"}
before_map = {t["path"]: t["sha"] for t in tree["tree"] if t["type"] == "blob"}
diff_paths = sorted(p for p in set(before_map) | set(after_map) if before_map.get(p) != after_map.get(p))

remote = {}
for name in FILES:
    blob2 = gh("repos/%s/git/blobs/%s" % (REPO, after_map[name]))
    rb = base64.b64decode(blob2["content"])
    remote[name] = {"md5": hashlib.md5(rb).hexdigest(), "size": len(rb)}

raw_checks = {}
for name, f in FILES.items():
    raw_url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, after_sha, name)
    r = subprocess.run(["curl", "-sS", "-m", "60", raw_url], capture_output=True)
    raw_checks[name] = {"url": raw_url, "md5": hashlib.md5(r.stdout).hexdigest(), "size": len(r.stdout)}

secret_hits = {}
for name, b in data.items():
    txt = b.decode("utf-8", "replace")
    hits = {p: len(re.findall(p, txt)) for p in [r"SECRET", r"REST_API_KEY", r"ADMIN_KEY", r"PRIVATE KEY",
                                                 r"ghp_[A-Za-z0-9]{20,}", r"xox[baprs]-[A-Za-z0-9-]{10,}"]}
    secret_hits[name] = hits

out = {
    "repo": REPO, "base_sha": base_sha, "new_commit_sha": after_sha,
    "remote": remote, "raw_fetch": raw_checks, "blob_diff_paths": diff_paths,
    "commit_url": "https://github.com/%s/commit/%s" % (REPO, after_sha), "message": msg,
    "secret_pattern_hits": secret_hits,
    "old_sizes": old_bytes,
}
EV.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))

assert after_sha == commit["sha"], "ref not updated"
assert diff_paths == ["index.html", "privacy.html"], diff_paths
for name, f in FILES.items():
    assert remote[name]["md5"] == f["new_md5"] and remote[name]["size"] == f["size"], name
    assert raw_checks[name]["md5"] == f["new_md5"] and raw_checks[name]["size"] == f["size"], name
print("GITHUB MAIN SYNC V33C OK")
