#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v33c KAKAO20 라이브 배포 — 2단계: 프런트엔드 교체 (v33c index + privacy v33b)."""
import hashlib
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

import paramiko

KEY = os.path.expanduser("~/.ssh/paljagyeol_iwinv")
HOST = "<SERVER_HOST_REDACTED>"
WD = pathlib.Path(__file__).resolve().parent.parent
ROOT = WD.parent / "v33-gates-2026-12-31"
EV = WD / "evidence"
REMOTE = "/root/v33c-deploy-20261231/staged"

IDX_MD5 = "1000ce64a7e0ff7188c7904dea196cb3"
IDX_SIZE = 1198702
PRV_MD5 = "16eeab0a393fcac7337600c2e99c9867"
PRV_SIZE = 12512
OLD_IDX = "0f2e16baca61fe325b644ca9720064cc"
OLD_PRV = "2b52a166c57542a22d1b7e5fc8b73074"

TARGETS = {
    "/var/www/paljagyeol/index.html": (IDX_MD5, "root", "www-data"),
    "/opt/paljagyeol/pages-repo/index.html": (IDX_MD5, "root", "root"),
    "/var/www/paljagyeol/privacy.html": (PRV_MD5, "root", "www-data"),
    "/opt/paljagyeol/pages-repo/privacy.html": (PRV_MD5, "root", "www-data"),
}


def connect():
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, port=22, username="root",
              pkey=paramiko.Ed25519Key.from_private_key_file(KEY),
              timeout=25, allow_agent=False, look_for_keys=False)
    return c


def run(c, cmd, timeout=180):
    si, so, se = c.exec_command(cmd, timeout=timeout)
    return so.channel.recv_exit_status(), so.read().decode("utf-8", "replace"), se.read().decode("utf-8", "replace")


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read()


def main():
    res = {"started_at": time.strftime("%Y-%m-%d %H:%M:%S KST")}
    c = connect()

    # precheck (still old)
    rc, out, err = run(c, "md5sum /var/www/paljagyeol/index.html /var/www/paljagyeol/privacy.html /opt/paljagyeol/pages-repo/index.html /opt/paljagyeol/pages-repo/privacy.html")
    print("PRE:\n" + out.strip())
    lines = dict((l.split()[1], l.split()[0]) for l in out.strip().splitlines())
    for p in TARGETS:
        exp_old = OLD_IDX if p.endswith("/index.html") else OLD_PRV
        if lines.get(p) != exp_old:
            print("PRECHECK FAIL", p, lines.get(p))
            sys.exit(3)

    # staged verify
    rc, out, err = run(c, "cd %s && md5sum index.html privacy.html && stat -c '%%s %%n' index.html privacy.html" % REMOTE)
    print("STAGED:\n" + out.strip())
    if "%s  index.html" % IDX_MD5 not in out or "%s  privacy.html" % PRV_MD5 not in out:
        print("STAGED MISMATCH")
        sys.exit(3)

    apply_sh = r'''set -eu
STG=/root/v33c-deploy-20261231/staged
TS=$(date +%s)
install -o root -g www-data -m 644 "$STG/index.html"   /var/www/paljagyeol/.index.html.v33tmp
mv -f /var/www/paljagyeol/.index.html.v33tmp /var/www/paljagyeol/index.html
install -o root -g root     -m 644 "$STG/index.html"   /opt/paljagyeol/pages-repo/.index.html.v33tmp
mv -f /opt/paljagyeol/pages-repo/.index.html.v33tmp /opt/paljagyeol/pages-repo/index.html
install -o root -g www-data -m 644 "$STG/privacy.html" /var/www/paljagyeol/.privacy.html.v33tmp
mv -f /var/www/paljagyeol/.privacy.html.v33tmp /var/www/paljagyeol/privacy.html
install -o root -g www-data -m 644 "$STG/privacy.html" /opt/paljagyeol/pages-repo/.privacy.html.v33tmp
mv -f /opt/paljagyeol/pages-repo/.privacy.html.v33tmp /opt/paljagyeol/pages-repo/privacy.html
echo "FRONT_SWAPPED_AT $(date '+%F %T %Z')"
md5sum /var/www/paljagyeol/index.html /var/www/paljagyeol/privacy.html /opt/paljagyeol/pages-repo/index.html /opt/paljagyeol/pages-repo/privacy.html
stat -c '%s %a %U:%G %y %n' /var/www/paljagyeol/index.html /var/www/paljagyeol/privacy.html /opt/paljagyeol/pages-repo/index.html /opt/paljagyeol/pages-repo/privacy.html
ls -la /var/www/paljagyeol/ /opt/paljagyeol/pages-repo/ | grep -E 'v33tmp' || echo "NO_TMP_LEFT"
'''
    rc, out, err = run(c, apply_sh)
    print(out)
    if err.strip():
        print("STDERR:", err[:500])
    (EV / "stage2_apply_out.txt").write_text(out + "\n---STDERR---\n" + err, encoding="utf-8")
    if rc != 0 or "FRONT_SWAPPED_AT" not in out:
        print("APPLY FAILED")
        sys.exit(3)
    res["apply_out"] = out.strip()

    # post-check files
    rc, out, err = run(c, "md5sum /var/www/paljagyeol/index.html /var/www/paljagyeol/privacy.html /opt/paljagyeol/pages-repo/index.html /opt/paljagyeol/pages-repo/privacy.html && stat -c '%s %a %U:%G %n' /var/www/paljagyeol/index.html /var/www/paljagyeol/privacy.html /opt/paljagyeol/pages-repo/index.html /opt/paljagyeol/pages-repo/privacy.html")
    post = out.strip()
    print("POST:\n" + post)
    res["post_files"] = post
    for p, (md5, user, group) in TARGETS.items():
        if "%s  %s" % (md5, p) not in post:
            print("POST MD5 MISMATCH", p)
            sys.exit(3)
    if post.count("644 ") < 4:
        print("PERM MISMATCH")
        sys.exit(3)

    # external verification
    ts = int(time.time())
    ext = {}
    st, h, b = http_get("https://paljagyeol.com/?_cb=v33c%d" % ts)
    ext["index"] = {"status": st, "md5": hashlib.md5(b).hexdigest(), "size": len(b), "last_modified": h.get("last-modified", ""), "cache_control": h.get("cache-control", "")}
    print("EXT /:", ext["index"])
    st, h, b2 = http_get("https://paljagyeol.com/privacy.html?_cb=v33c%d" % ts)
    ext["privacy"] = {"status": st, "md5": hashlib.md5(b2).hexdigest(), "size": len(b2), "last_modified": h.get("last-modified", "")}
    print("EXT /privacy.html:", ext["privacy"])
    # plain GETs (no cache buster) too
    st, h, b3 = http_get("https://paljagyeol.com/")
    ext["index_plain"] = {"status": st, "md5": hashlib.md5(b3).hexdigest(), "size": len(b3)}
    st, h, b4 = http_get("https://paljagyeol.com/privacy.html")
    ext["privacy_plain"] = {"status": st, "md5": hashlib.md5(b4).hexdigest(), "size": len(b4)}
    print("EXT plain:", ext["index_plain"], ext["privacy_plain"])
    res["external"] = ext

    ok = (
        ext["index"]["status"] == 200 and ext["index"]["md5"] == IDX_MD5 and ext["index"]["size"] == IDX_SIZE
        and ext["privacy"]["status"] == 200 and ext["privacy"]["md5"] == PRV_MD5 and ext["privacy"]["size"] == PRV_SIZE
        and ext["index_plain"]["md5"] == IDX_MD5 and ext["privacy_plain"]["md5"] == PRV_MD5
    )
    # text markers from served copy
    txt = b3.decode("utf-8", "replace")
    markers = {k: txt.count(k) for k in ["카카오톡 5초 가입", "ch_add", "cp_see", "cp_tap", "cp_ready", "cp_x", "f_more", "cpbar", "cpbox"]}
    res["index_markers"] = markers
    print("MARKERS:", markers)
    ok = ok and markers["카카오톡 5초 가입"] == 1 and markers["ch_add"] >= 1 and markers["cpbar"] >= 1
    res["at"] = time.strftime("%Y-%m-%d %H:%M:%S KST")
    res["result"] = "STAGE2_OK" if ok else "STAGE2_FAILED"
    (EV / "stage2_result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    c.close()
    if not ok:
        print("STAGE2_FAILED")
        sys.exit(1)
    print("STAGE2_OK")


if __name__ == "__main__":
    main()
