# -*- coding: utf-8 -*-
"""주기 정리 루틴 (만료 파기 · 1시간 초과 지연 알림 · 24시간 자동환불 · 일일 스냅샷 백업).

- REPORT_RETENTION_DAYS(기본 30일)가 지난 주문은 링크 410 + 저장된 입력값·PDF 파일을 실제 삭제.
  2026-12-27 overseas_server_v6 — 30일 기준은 **처음 받은 때(first_delivered_at · 메일 최초 발송)** → 없으면 paid_at → created_at.
  파기 대상 조회(db.list_purgeable)가 app.is_expired 와 같은 COALESCE(first_delivered_at, paid_at, created_at) 를 쓴다.
- 결제 후 ALERT_DELAY_HOURS(기본 1시간)가 지나도 전달되지 않은 주문(생성 중/미발송)은
  운영자 알림 delivery_delay_1h 1회(delay_alerted_at).
- 결제 후 REFUND_SLA_HOURS(기본 24시간)가 지나도 결과물이 failed 인 주문:
    · 1시간 초과 시점에 운영자 알림 1회(refund_sla_exceeded, sla_alerted_at)
    · AUTO_REFUND_ENABLED=false(기본) → 결제 취소 없음(알림만)
    · AUTO_REFUND_ENABLED=true          → 결제 취소·전액 환불 + 운영자 알림
- SQLite(WAL)은 일일 스냅샷(checkout-YYYYMMDD.db)을 sqlite3 backup API로 만든다.
  PDF는 입력값에서 다시 만들 수 있으므로 스냅샷에는 주문·상태만 담고, 파일 원본은 data/pdfs 에 둔다.
- 풀이 번호(draft_codes)는 만료(24시간 초과)·미결제 행을 자동 삭제한다(2026-12-23 fix84).
"""
import logging
import os
import pathlib
import shutil
import sqlite3
import threading
from datetime import datetime, timedelta, timezone

from . import alerts, config, db, portone

_LOG = logging.getLogger("checkout-maintenance")
KST = timezone(timedelta(hours=9))


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def _delete_pdf_files(order: dict) -> int:
    token = order["order_token"]
    candidates = []
    if order.get("pdf_path"):
        candidates.append(pathlib.Path(order["pdf_path"]))
    candidates.append(pathlib.Path(config.DATA_DIR) / "pdfs" / f"{token}.pdf")
    seen = set()
    deleted = 0
    for p in candidates:
        key = str(p)
        if key in seen:
            continue
        seen.add(key)
        try:
            if p.exists():
                p.unlink()
                deleted += 1
        except Exception as e:
            _LOG.warning("pdf delete failed %s: %s", p, e)
    return deleted


# ---------------------------------------------------------------------------
# 1) 보관 기간 만료 → 410 + 실제 파기
# ---------------------------------------------------------------------------
def purge_expired_orders(now: datetime = None) -> dict:
    days = config.report_retention_days()
    if days <= 0:
        return {"retentionDays": 0, "purged": 0, "pdfFilesDeleted": 0, "tokens": []}
    now = now or datetime.now(timezone.utc)
    cutoff = _iso(now - timedelta(days=days))
    # 2026-12-27 overseas_server_v6 — 파기 대상도 같은 30일 기준: db.list_purgeable 이
    #   COALESCE(first_delivered_at, paid_at, created_at) <= cutoff 로 고른다(처음 받은 때 → 결제 → 생성).
    rows = db.list_purgeable(cutoff)
    purged, pdf_deleted, tokens = 0, 0, []
    for o in rows:
        token = o["order_token"]
        deleted = _delete_pdf_files(o)
        db.mark_purged(token, db.now_iso(), "retention_expired")
        # payment_stats_log(개인정보 없는 통계 로그)는 이 30일 파기 대상이 아니다 — 그대로 보존한다.
        db.add_event(token, "report_purged", {
            "retentionDays": days, "pdfFilesDeleted": deleted, "deliverableType": o.get("deliverable_type") or "pdf",
        })
        purged += 1
        pdf_deleted += deleted
        tokens.append(token)
    if purged:
        _LOG.info("purged %d expired orders (%d pdf files) retentionDays=%d", purged, pdf_deleted, days)
    return {"retentionDays": days, "purged": purged, "pdfFilesDeleted": pdf_deleted, "tokens": tokens}


# ---------------------------------------------------------------------------
# 2) 1시간 초과 생성 실패 → 운영자 알림(1회) / 24시간 초과 → 자동 취소·전액 환불(플래그)
#
#    2026-12-23 형준님 지시: 운영자 알림 기준을 24시간 → ALERT_DELAY_HOURS(기본 1시간)로 단축.
#    · 자동 환불 기준(REFUND_SLA_HOURS=24)과 AUTO_REFUND_ENABLED 스위치는 그대로 둔다.
#    · 래피드(lt-) 주문은 기존처럼 자동 환불 대상이 아니다(알림만).
#    · 알림 중복 방지: orders.sla_alerted_at (주문당 1회)
# ---------------------------------------------------------------------------
def process_overdue_refunds(now: datetime = None) -> dict:
    hours = config.refund_sla_hours()            # 자동 환불 기준 (기본 24시간) — 유지
    alert_hours = config.alert_delay_hours()     # 운영자 알림 기준 (기본 1시간)
    now = now or datetime.now(timezone.utc)
    cutoff = _iso(now - timedelta(hours=hours))
    alert_cutoff = _iso(now - timedelta(hours=alert_hours))
    rows = db.list_sla_exceeded(cutoff)
    alert_rows = db.list_sla_exceeded(alert_cutoff)
    enabled = config.auto_refund_enabled()
    out = {"slaHours": hours, "alertDelayHours": alert_hours, "autoRefundEnabled": enabled,
           "due": len(rows), "alertDue": len(alert_rows), "alerted": 0,
           "autoRefunded": 0, "autoRefundFailed": 0, "tokens": []}

    # (1) 지연 알림 기준 시간(기본 1시간)이 지난 생성 실패 주문 → 운영자 알림 1회
    #     (자동 환불 대상이 되는 24시간 경과 건은 아래 (2)의 auto_refunded 알림이 대신한다)
    refund_due = {o["order_token"] for o in rows}
    for o in alert_rows:
        if o.get("sla_alerted_at"):
            continue
        token = o["order_token"]
        latpeed_order = str(o.get("payment_id") or "").startswith("lt-")
        if enabled and not latpeed_order and token in refund_due:
            continue
        if latpeed_order:
            msg = f"래피드 주문 결과물 생성 실패 후 {alert_hours}시간 초과 — 래피드 관리자에서 직접 취소·환불 필요"
        elif not enabled:
            msg = f"결과물 생성 실패 후 {alert_hours}시간 초과 — AUTO_REFUND_ENABLED=false 라 자동 환불 보류(승인 대기)"
        else:
            msg = f"결과물 생성 실패 후 {alert_hours}시간 초과 — {hours}시간 경과 시 자동 환불 예정"
        extra = {"slaHours": hours, "alertDelayHours": alert_hours, "autoRefundEnabled": enabled}
        if latpeed_order:
            extra["channel"] = "latpeed"
        alerts.notify_operator("refund_sla_exceeded", o, msg, extra)
        db.update_order(token, sla_alerted_at=db.now_iso())
        db.add_event(token, "refund_sla_exceeded_alert",
                     {"hours": alert_hours, "alertDelayHours": alert_hours, "slaHours": hours,
                      "autoRefundEnabled": enabled, **({"channel": "latpeed"} if latpeed_order else {})})
        out["alerted"] += 1
        out["tokens"].append(token)

    # (2) 자동 환불 기준 시간(기본 24시간) 경과 + AUTO_REFUND_ENABLED=true → 취소·전액 환불
    if enabled:
        for o in rows:
            token = o["order_token"]
            # 래피드(lt-) 주문은 포트원 취소 API 대상이 아니다 — 자동 환불하지 않는다.
            if str(o.get("payment_id") or "").startswith("lt-"):
                continue
            reason = f"생성 실패 {hours}시간 초과 자동 취소·전액 환불"
            try:
                res = portone.cancel_payment(o["payment_id"], reason)
            except portone.PortOneError as e:
                alerts.notify_operator("auto_refund_failed", o, f"자동 환불 실패: {e.code} · {e.message}", {"code": e.code})
                db.add_event(token, "auto_refund_failed", {"code": e.code, "message": e.message})
                if not o.get("sla_alerted_at"):
                    db.update_order(token, sla_alerted_at=db.now_iso())
                out["autoRefundFailed"] += 1
                out["tokens"].append(token)
                continue
            cid = None
            if isinstance(res, dict):
                cid = res.get("id") or res.get("cancellationId")
                if not cid and isinstance(res.get("cancellations"), list) and res["cancellations"]:
                    cid = res["cancellations"][-1].get("id")
            now_s = db.now_iso()
            db.update_order(token, status="refunded", refunded_at=now_s, refund_reason=reason,
                            cancellation_id=cid, auto_refunded_at=now_s,
                            sla_alerted_at=o.get("sla_alerted_at") or now_s)
            db.record_payment_stat(token, "refunded")
            deleted = _delete_pdf_files(o)
            fresh = db.get_by_token(token)
            db.add_event(token, "auto_refunded", {
                "hours": hours, "cancellationId": cid, "reason": "generation_failed_over_sla", "pdfFilesDeleted": deleted,
            })
            alerts.notify_operator("auto_refunded", fresh, reason, {"slaHours": hours, "cancellationId": cid})
            out["autoRefunded"] += 1
            out["tokens"].append(token)
    if out["alerted"] or out["autoRefunded"] or out["autoRefundFailed"]:
        _LOG.warning("overdue refund run: %s", out)
    return out


# ---------------------------------------------------------------------------
# 2-b) 1시간 초과 전달 지연 → 운영자 알림 1회 (2026-12-23)
#
#    결제 후 ALERT_DELAY_HOURS(기본 1시간)가 지나도 고객에게 가지 않은 주문:
#    · 생성 지연: pdf/screen_status 가 none·queued·processing
#    · 발송 지연: 결과물 ready 인데 email_status 가 sent 가 아님(미발송·발송 실패·미설정)
#    자동 환불 기준(REFUND_SLA_HOURS=24)과는 무관하다. 중복 방지: orders.delay_alerted_at
# ---------------------------------------------------------------------------
def process_delay_alerts(now: datetime = None) -> dict:
    hours = config.alert_delay_hours()
    now = now or datetime.now(timezone.utc)
    cutoff = _iso(now - timedelta(hours=hours))
    rows = db.list_delay_exceeded(cutoff)
    out = {"alertDelayHours": hours, "due": len(rows), "alerted": 0, "tokens": []}
    for o in rows:
        token = o["order_token"]
        deliverable = o.get("deliverable_type") or "pdf"
        status = o.get("pdf_status") if deliverable == "pdf" else (o.get("screen_status") or "none")
        email_status = o.get("email_status") or "none"
        if status == "ready" and email_status == "pending_review":
            continue  # 2026-12-24: HOLD_HIGH_TIER_AUTOSEND 로 일부러 보류한 주문 — 지연 알림 제외
        if status == "ready":
            msg = f"결과물 준비(ready) 후 {hours}시간 초과 — 이메일 미발송(email_status={email_status})"
        else:
            msg = f"결제 후 {hours}시간 초과 — 결과물 생성 미완료({deliverable}_status={status})"
        alerts.notify_operator(
            "delivery_delay_1h", o, msg,
            {"alertDelayHours": hours, "deliverableStatus": status, "emailStatus": email_status},
        )
        db.update_order(token, delay_alerted_at=db.now_iso())
        db.add_event(token, "delivery_delay_1h_alert",
                     {"hours": hours, "deliverableStatus": status, "emailStatus": email_status})
        out["alerted"] += 1
        out["tokens"].append(token)
    if out["alerted"]:
        _LOG.warning("delay alert run: %s", out)
    return out


# ---------------------------------------------------------------------------
# 3) 일일 SQLite 스냅샷 백업 (WAL-safe sqlite3 backup API)
# ---------------------------------------------------------------------------
def run_backup(force: bool = False) -> dict:
    bdir = config.backup_dir()
    bdir.mkdir(parents=True, exist_ok=True)
    today = datetime.now(KST).strftime("%Y%m%d")
    dest = bdir / f"checkout-{today}.db"
    if dest.exists() and not force and db.meta_get("last_backup_date") == today:
        return {"ran": False, "skipped": "already_backed_up_today", "path": str(dest), "date": today}
    src_path = db.db_path()
    tmp = dest.with_suffix(".db.tmp")
    src = sqlite3.connect(src_path, timeout=30)
    dst = sqlite3.connect(str(tmp))
    try:
        src.backup(dst)          # WAL 내용까지 일관된 스냅샷
    finally:
        dst.close()
        src.close()
    os.replace(tmp, dest)
    chk = sqlite3.connect(str(dest))
    try:
        integrity = chk.execute("PRAGMA integrity_check").fetchone()[0]
        orders = chk.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    finally:
        chk.close()
    db.meta_set("last_backup_date", today)
    db.meta_set("last_backup_path", str(dest))
    db.meta_set("last_backup_at", db.now_iso())
    # 최근 14개 스냅샷만 보관
    files = sorted(bdir.glob("checkout-*.db"))
    for old in files[:-14]:
        try:
            old.unlink()
        except Exception:
            pass
    _LOG.info("sqlite snapshot %s (%d bytes, orders=%d, integrity=%s)", dest.name, dest.stat().st_size, orders, integrity)
    return {"ran": True, "path": str(dest), "bytes": dest.stat().st_size, "orders": orders,
            "integrity": integrity, "date": today}


def purge_expired_drafts(now: datetime = None) -> dict:
    """만료(24시간 초과)·미결제 풀이 번호 자동 삭제 — 결제 전 임시 보관한 입력값을 남기지 않는다."""
    now = now or datetime.now(timezone.utc)
    deleted = db.purge_expired_drafts(now)
    if deleted:
        _LOG.info("purged %d expired draft codes", deleted)
    return {"deleted": deleted}


def run_maintenance(now: datetime = None, force_backup: bool = False) -> dict:
    out = {"ranAt": db.now_iso()}
    try:
        out["purge"] = purge_expired_orders(now)
    except Exception as e:  # 한 단계 실패가 다른 정리를 막지 않게
        _LOG.exception("purge failed: %s", e)
        out["purge"] = {"error": str(e)}
    try:
        out["drafts"] = purge_expired_drafts(now)
    except Exception as e:
        _LOG.exception("draft purge failed: %s", e)
        out["drafts"] = {"error": str(e)}
    try:
        out["refund"] = process_overdue_refunds(now)
    except Exception as e:
        _LOG.exception("overdue refund failed: %s", e)
        out["refund"] = {"error": str(e)}
    try:
        out["delay"] = process_delay_alerts(now)
    except Exception as e:
        _LOG.exception("delay alert failed: %s", e)
        out["delay"] = {"error": str(e)}
    try:
        out["backup"] = run_backup(force=force_backup)
    except Exception as e:
        _LOG.exception("backup failed: %s", e)
        out["backup"] = {"error": str(e)}
    return out


class MaintenanceWorker:
    """주기 정리 스레드. 서버가 켜져 있는 동안 interval 마다 run_maintenance()."""

    def __init__(self, interval_seconds: int = None):
        self.interval = int(interval_seconds or config.maintenance_interval_seconds())
        self._stop = threading.Event()
        self._thread = None
        self.last_result = None

    def start(self):
        try:
            self.last_result = run_maintenance()
        except Exception as e:
            _LOG.warning("initial maintenance failed: %s", e)
        self._thread = threading.Thread(target=self._loop, name="maintenance", daemon=True)
        self._thread.start()

    def _loop(self):
        while not self._stop.wait(max(1, self.interval)):
            try:
                self.last_result = run_maintenance()
            except Exception as e:
                _LOG.warning("maintenance tick failed: %s", e)

    def stop(self):
        self._stop.set()
