#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v33c KAKAO20 라이브 배포 — 1단계.

  0) 배포 직전 로컬 해시 대조 (1줄 기록 필수 · 불일치 1건이라도 있으면 즉시 중단)
  1) iwinv 라이브 사전 해시 대조 (기대한 '배포 전' 값과 다르면 중단 — 동시 작업 충돌 방지)
  2) 백업 /var/backups/paljagyeol/v33-20261231-<TS>/
  3) checkout-server 5파일 원자적 교체 + env COUPON_20_ENABLED=1 · FREE_TRIAL_ENABLED=0
     → systemctl restart paljagyeol-checkout → active 확인
  4) 즉시 API 검증
     · GET https://paljagyeol.com/api/kakao/coupon       → 200 {"state":"none"} (Cache-Control: no-store)
     · GET https://paljagyeol.com/api/kakao/free-trial   → 200 {"state":"off"}
     · 기존 무료 받은 분 재열람 엔드포인트 헬스 무오류 (DB 쓰기 0)
  5) 하나라도 실패 → 즉시 롤백
"""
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
EV.mkdir(parents=True, exist_ok=True)
REMOTE = "/root/v33c-deploy-20261231"
HERE = pathlib.Path(__file__).resolve().parent
REMOTE_SCRIPTS = HERE / "remote"

NEW = {
    "index.html": (ROOT / "src/v33c/index.html", "1000ce64a7e0ff7188c7904dea196cb3", 1198702),
    "privacy.html": (ROOT / "privacy.patched_v33b.html", "16eeab0a393fcac7337600c2e99c9867", 12512),
    "coupon_api.py": (ROOT / "isolated/checkout-server-patched/checkout/coupon_api.py", "057dbffa39b9819695c0728b19495754", 9746),
    "latpeed.py": (ROOT / "isolated/checkout-server-patched/checkout/latpeed.py", "594ba600246bf4bc4a7bc33e0c3ed009", 114538),
    "app.py": (ROOT / "isolated/checkout-server-patched/checkout/app.py", "c61c4b253af009e4d969f020da2d8020", 94644),
    "config.py": (ROOT / "isolated/checkout-server-patched/checkout/config.py", "1682f9a55b23dfadd892a7fb2bee3365", 17089),
    "kakao_schema.py": (ROOT / "isolated/checkout-server-patched/checkout/kakao_schema.py", "52297349f5c027080ca687812756edb1", 10242),
}

OLD_LIVE = {
    "/var/www/paljagyeol/index.html": "0f2e16baca61fe325b644ca9720064cc",
    "/var/www/paljagyeol/privacy.html": "2b52a166c57542a22d1b7e5fc8b73074",
    "/opt/paljagyeol/pages-repo/index.html": "0f2e16baca61fe325b644ca9720064cc",
    "/opt/paljagyeol/pages-repo/privacy.html": "2b52a166c57542a22d1b7e5fc8b73074",
    "/opt/paljagyeol/checkout-server/checkout/app.py": "93d8b84f68d971b2f3e159dc08637a90",
    "/opt/paljagyeol/checkout-server/checkout/config.py": "0242c2b47f0effa0bbda309ac778b468",
    "/opt/paljagyeol/checkout-server/checkout/kakao_schema.py": "8ffff2505721dac94be13421764fcfee",
    "/opt/paljagyeol/checkout-server/checkout/latpeed.py": "2cb644359f4c58106505b9d7603610c6",
}

NEW_LIVE_CHECK = {
    "/opt/paljagyeol/checkout-server/checkout/coupon_api.py": "057dbffa39b9819695c0728b19495754",
    "/opt/paljagyeol/checkout-server/checkout/latpeed.py": "594ba600246bf4bc4a7bc33e0c3ed009",
    "/opt/paljagyeol/checkout-server/checkout/app.py": "c61c4b253af009e4d969f020da2d8020",
    "/opt/paljagyeol/checkout-server/checkout/config.py": "1682f9a55b23dfadd892a7fb2bee3365",
    "/opt/paljagyeol/checkout-server/checkout/kakao_schema.py": "52297349f5c027080ca687812756edb1",
}

DB = "file:/var/lib/paljagyeol/data/checkout.db?mode=ro"
FREE_TOKEN = "<ORDER_TOKEN_REDACTED>"


def connect():
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, port=22, username="root",
              pkey=paramiko.Ed25519Key.from_private_key_file(KEY),
              timeout=25, allow_agent=False, look_for_keys=False)
    return c


def run(c, cmd, timeout=240):
    si, so, se = c.exec_command(cmd, timeout=timeout)
    return so.channel.recv_exit_status(), so.read().decode("utf-8", "replace"), se.read().decode("utf-8", "replace")


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read()


def db_snapshot(c):
    rc, out, err = run(
        c,
        "sqlite3 '%s' \"select name from sqlite_master where type='table' and name not like 'sqlite_%%' order by name\"" % DB,
    )
    tables = [t.strip() for t in out.splitlines() if t.strip()]
    q = []
    for t in tables:
        q.append("select 'T|%s|'||count(*) from \"%s\";" % (t, t))
    q.append("select 'ORD|'||count(*)||'|'||coalesce(max(updated_at),'')||'|'||coalesce(max(id),0)||'|'||coalesce(sum(amount),0) from orders;")
    q.append("select 'EVT|'||count(*)||'|'||coalesce(max(rowid),0) from events;")
    q.append("select 'FT|'||order_token||'|'||coalesce(first_opened_at,'')||'|'||coalesce(updated_at,'')||'|'||status||'|'||amount from orders where order_token='%s';" % FREE_TOKEN)
    sql = " ".join(q)
    rc, out, err = run(c, "sqlite3 '%s' %s" % (DB, json.dumps(sql, ensure_ascii=False)))
    if rc != 0 or err.strip():
        raise RuntimeError("db_snapshot failed: %s %s" % (out[:300], err[:300]))
    snap = {}
    for line in out.splitlines():
        p = line.split("|")
        if p[0] == "T":
            snap["table:" + p[1]] = int(p[2])
        else:
            snap[p[0]] = "|".join(p[1:])
    return snap


def predeploy_gate():
    ts = time.strftime("%Y-%m-%d %H:%M:%S KST")
    rows = []
    ok = True
    for name, (p, md5, size) in NEW.items():
        b = p.read_bytes()
        m = hashlib.md5(b).hexdigest()
        good = (m == md5 and len(b) == size)
        ok = ok and good
        rows.append({"name": name, "path": str(p), "md5": m, "size": len(b), "expect_md5": md5, "expect_size": size, "match": good})
        print(("MATCH " if good else "MISMATCH ") + name, m, len(b))
    line = (
        "[v33c 배포 직전 해시 대조 %s] %d/%d 일치 — "
        "index.html %s (%sB) · privacy.html %s (%sB) · "
        "coupon_api.py %s · latpeed.py %s · app.py %s · config.py %s · kakao_schema.py %s"
        % (
            ts, sum(1 for r in rows if r["match"]), len(rows),
            NEW["index.html"][1], format(NEW["index.html"][2], ","),
            NEW["privacy.html"][1], format(NEW["privacy.html"][2], ","),
            NEW["coupon_api.py"][1], NEW["latpeed.py"][1], NEW["app.py"][1],
            NEW["config.py"][1], NEW["kakao_schema.py"][1],
        )
    )
    (EV / "predeploy_hash_gate.txt").write_text(line + "\n", encoding="utf-8")
    (EV / "predeploy_hash_gate.json").write_text(
        json.dumps({"at": ts, "all_match": ok, "files": rows, "line": line}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    print(line)
    return ok, line


def precheck_live(c):
    paths = list(OLD_LIVE.keys())
    rc, out, err = run(c, "md5sum " + " ".join(paths) + " /opt/paljagyeol/checkout-server/checkout/coupon_api.py 2>&1 || true")
    print("LIVE PRECHECK md5:\n" + out.strip())
    cur = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) == 2 and p[0] != "ls:":
            cur[p[1]] = p[0]
    bad = {p: (cur.get(p), exp) for p, exp in OLD_LIVE.items() if cur.get(p) != exp}
    coupon_present = "/opt/paljagyeol/checkout-server/checkout/coupon_api.py" in cur
    if bad or coupon_present:
        raise RuntimeError("live precheck mismatch: %s coupon_api_present=%s" % (bad, coupon_present))
    rc, perms, err = run(c, "stat -c '%s %a %U:%G %n' " + " ".join(paths))
    print("LIVE PRECHECK perms:\n" + perms.strip())
    rc, d, err = run(c, "date '+%F %T %Z'")
    return {"md5": cur, "perms": perms.strip(), "date": d.strip()}


def upload_scripts(c):
    s = c.open_sftp()
    run(c, "mkdir -p %s/staged" % REMOTE)
    for sh in ("backup_v33c.sh", "apply_stage1.sh", "rollback_v33c.sh"):
        s.put(str(REMOTE_SCRIPTS / sh), "%s/%s" % (REMOTE, sh))
    s.close()


def apply_stage1(c):
    s = c.open_sftp()
    run(c, "mkdir -p %s/staged" % REMOTE)
    for name in ("index.html", "privacy.html", "coupon_api.py", "latpeed.py", "app.py", "config.py", "kakao_schema.py"):
        s.put(str(NEW[name][0]), "%s/staged/%s" % (REMOTE, name))
    s.close()
    rc, out, err = run(c, "cd %s/staged && md5sum index.html privacy.html coupon_api.py latpeed.py app.py config.py kakao_schema.py && stat -c '%%s %%n' index.html privacy.html coupon_api.py latpeed.py app.py config.py kakao_schema.py" % REMOTE)
    print("STAGED:\n" + out.strip())
    for name, (_, md5, size) in NEW.items():
        if "%s  %s" % (md5, name) not in out:
            raise RuntimeError("staged md5 mismatch: " + name)
    return out


def main():
    res = {"started_at": time.strftime("%Y-%m-%d %H:%M:%S KST")}
    ok, gate_line = predeploy_gate()
    if not ok:
        print("HASH GATE MISMATCH — 즉시 중단")
        sys.exit(2)

    c = connect()
    bkdir = None
    try:
        pre = precheck_live(c)
        res["precheck"] = pre
        snap_before_msgs = db_snapshot(c)
        res["db_before_stage1"] = snap_before_msgs
        print("DB BEFORE:", json.dumps(snap_before_msgs, ensure_ascii=False))

        upload_scripts(c)

        # backup
        rc, out, err = run(c, "bash %s/backup_v33c.sh" % REMOTE)
        print(out)
        if rc != 0:
            raise RuntimeError("backup failed: %s %s" % (out[-500:], err[-500:]))
        for line in out.splitlines():
            if line.startswith("BACKUP_DIR="):
                bkdir = line.split("=", 1)[1].strip()
        if not bkdir:
            raise RuntimeError("backup dir not found")
        res["backup_dir"] = bkdir
        (EV / "backup_v33c_out.txt").write_text(out, encoding="utf-8")

        # staged upload
        res["staged_verify"] = apply_stage1(c)

        # stage1 apply
        rc, out, err = run(c, "bash %s/apply_stage1.sh" % REMOTE, timeout=300)
        print(out)
        if err.strip():
            print("STDERR:", err[:800])
        (EV / "stage1_apply_out.txt").write_text(out + "\n---STDERR---\n" + err, encoding="utf-8")
        if rc != 0 or "STAGE1_DONE" not in out:
            raise RuntimeError("apply_stage1 failed rc=%s" % rc)

        # verify replaced files
        rc, md5_now, err = run(c, "md5sum " + " ".join(NEW_LIVE_CHECK.keys()))
        print("LIVE MD5 AFTER:\n" + md5_now.strip())
        for p, exp in NEW_LIVE_CHECK.items():
            if "%s  %s" % (exp, p) not in md5_now:
                raise RuntimeError("live md5 mismatch after: " + p)
        rc, flags, err = run(c, "grep -E '^(FREE_TRIAL_ENABLED|COUPON_20_ENABLED)=' /etc/paljagyeol/checkout-server.env")
        flags = flags.strip()
        print("ENV FLAGS:", flags)
        if "COUPON_20_ENABLED=1" not in flags or "FREE_TRIAL_ENABLED=0" not in flags:
            raise RuntimeError("env flags wrong: " + flags)
        res["env_flags"] = flags

        # give startup maintenance a moment, then DB snapshot A
        time.sleep(6)
        snapA = db_snapshot(c)

        # external API checks
        st, h, b = http_get("https://paljagyeol.com/api/kakao/coupon")
        j = json.loads(b.decode("utf-8"))
        cc = h.get("cache-control", "")
        print("COUPON:", st, j, "| Cache-Control:", cc)
        res["coupon"] = {"status": st, "json": j, "cache_control": cc}
        if st != 200 or j != {"state": "none"} or "no-store" not in cc:
            raise RuntimeError("coupon check failed")

        st, h, b = http_get("https://paljagyeol.com/api/kakao/free-trial")
        j2 = json.loads(b.decode("utf-8"))
        print("FREE-TRIAL:", st, j2)
        res["free_trial"] = {"status": st, "json": j2}
        if st != 200 or j2 != {"state": "off"}:
            raise RuntimeError("free-trial check failed")

        st, h, b = http_get("https://paljagyeol.com/healthz")
        print("HEALTHZ:", st, b[:80])
        res["healthz"] = {"status": st}
        if st != 200:
            raise RuntimeError("healthz failed")

        # existing free-trial re-view endpoints health (read-only)
        rv = {}
        st, h, b = http_get("https://paljagyeol.com/api/orders/%s/screen" % FREE_TOKEN)
        try:
            jj = json.loads(b.decode("utf-8"))
        except Exception:
            jj = {"raw": b[:200].decode("utf-8", "replace")}
        rv["api_order_screen"] = {"status": st, "orderToken_ok": jj.get("orderToken") == FREE_TOKEN, "has_screen": bool(jj.get("screen")), "keys": sorted(jj.keys())[:10]}
        print("REVIEW /api/orders/<token>/screen:", st, rv["api_order_screen"])

        st, h, b = http_get("https://paljagyeol.com/report/%s" % FREE_TOKEN)
        rv["report_page"] = {"status": st, "ctype": h.get("content-type", ""), "len": len(b)}
        print("REVIEW /report/<token>:", rv["report_page"])

        st, h, b = http_get("https://paljagyeol.com/report/%s/screen" % FREE_TOKEN)
        rv["report_screen"] = {"status": st, "ctype": h.get("content-type", ""), "len": len(b)}
        print("REVIEW /report/<token>/screen:", rv["report_screen"])

        st, h, b = http_get("https://paljagyeol.com/api/library")
        try:
            jj = json.loads(b.decode("utf-8"))
        except Exception:
            jj = {"raw": b[:200].decode("utf-8", "replace")}
        rv["api_library_noauth"] = {"status": st, "code": ((jj.get("error") or {}).get("code") if isinstance(jj, dict) else None)}
        print("REVIEW /api/library (no auth):", rv["api_library_noauth"])

        res["review_endpoints"] = rv

        ok_rv = (
            rv["api_order_screen"]["status"] == 200 and rv["api_order_screen"]["orderToken_ok"] and rv["api_order_screen"]["has_screen"]
            and rv["report_page"]["status"] == 200 and "text/html" in rv["report_page"]["ctype"]
            and rv["report_screen"]["status"] == 200 and "text/html" in rv["report_screen"]["ctype"]
            and rv["api_library_noauth"]["status"] == 401
        )
        if not ok_rv:
            raise RuntimeError("re-view endpoint health failed: " + json.dumps(rv, ensure_ascii=False))

        snapB = db_snapshot(c)
        res["db_after_review"] = snapB
        diff = {k: (snapA.get(k), snapB.get(k)) for k in set(snapA) | set(snapB) if snapA.get(k) != snapB.get(k)}
        print("DB DIFF around re-view:", json.dumps(diff, ensure_ascii=False))
        res["db_write_diff"] = diff
        if diff:
            raise RuntimeError("DB write detected during review checks: " + json.dumps(diff, ensure_ascii=False))
        res["db_write_zero"] = True

        # service + journal
        rc, svc, err = run(c, "systemctl is-active paljagyeol-checkout; systemctl show paljagyeol-checkout -p MainPID -p ActiveEnterTimestamp -p NRestarts; journalctl -u paljagyeol-checkout -n 25 --no-pager | tail -25")
        res["service_after"] = svc.strip()
        print("SERVICE AFTER:\n" + svc.strip())
        (EV / "stage1_journal.txt").write_text(svc, encoding="utf-8")

        rc, d, err = run(c, "date '+%F %T %Z'")
        res["finished_at"] = d.strip()
        res["result"] = "STAGE1_OK"
        (EV / "stage1_result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("STAGE1_OK · backup", bkdir)
    except Exception as e:  # noqa: BLE001
        print("STAGE1 FAILED:", repr(e)[:600])
        res["result"] = "STAGE1_FAILED"
        res["error"] = repr(e)[:1200]
        if bkdir:
            rc, out, err = run(c, "bash %s/rollback_v33c.sh %s" % (REMOTE, bkdir), timeout=300)
            print("ROLLBACK OUTPUT:\n" + out[-1500:])
            res["rollback_output"] = out[-2000:]
        else:
            print("no backup dir — rollback skipped (nothing changed)")
        (EV / "stage1_result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        c.close()
        sys.exit(1)
    c.close()


if __name__ == "__main__":
    main()
