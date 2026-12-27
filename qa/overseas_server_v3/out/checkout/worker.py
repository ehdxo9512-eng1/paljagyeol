# -*- coding: utf-8 -*-
"""생성 백그라운드 워커 (단일 프로세스 내 스레드).

- PDF 상품(9,900·19,800): topic_maker_v2 결과를 PDF로 만든다.
- 화면 상품(990원 3종): PDF 없이 화면 열람 데이터(screen_json)만 만든다.
- 결제 완료(payment complete 또는 webhook) 즉시 큐에 넣고, 워커가 순서대로 생성한다.
- 서버가 재시작되면 queued/processing 주문을 다시 큐에 넣어 이어서 처리한다.
- 실패하면 failed로 기록 + 운영자 알림(로그·웹훅)을 남기고, 고객은 /report 페이지에서 재시도한다.
"""
import json
import pathlib
import queue
import threading
import time

from . import alerts, config, db, delivery, pdfgen

_TRANSIENT_MARKERS = ("Target crashed", "TargetClosedError", "Browser closed", "Browser has been closed")


class GenerationWorker:
    def __init__(self, pdf_dir=None):
        self.pdf_dir = pathlib.Path(pdf_dir or (config.DATA_DIR / "pdfs"))
        self.pdf_dir.mkdir(parents=True, exist_ok=True)
        self.q = queue.Queue()
        self._stop = threading.Event()
        self._thread = None
        self._pending = set()
        self._lock = threading.Lock()

    def start(self, app_logger=None):
        self.logger = app_logger
        self._recover()
        self._thread = threading.Thread(target=self._loop, name="generation-worker", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def _recover(self):
        for o in db.list_orders_by_pdf_status(["queued", "processing"]):
            token = o["order_token"]
            if o["status"] != "paid" or (o.get("deliverable_type") or "pdf") != "pdf":
                continue
            if o["pdf_status"] == "processing":
                db.update_order(token, pdf_status="queued")
            self.enqueue(token)
        for o in db.list_orders_by_screen_status(["queued", "processing"]):
            token = o["order_token"]
            if o["status"] != "paid":
                continue
            if o["screen_status"] == "processing":
                db.update_order(token, screen_status="queued")
            self.enqueue(token)
        # 결과물이 준비됐는데 이메일이 아직 안 나간 주문(래피드 즉시 발송)도 다시 큐에 넣는다
        for o in db.list_orders_by_email_status(["queued", "sending"]):
            token = o["order_token"]
            if o["status"] != "paid":
                continue
            if o["email_status"] == "sending":
                db.update_order(token, email_status="queued")
            self.enqueue(token)

    def enqueue(self, token: str):
        with self._lock:
            if token in self._pending:
                return
            self._pending.add(token)
        self.q.put(token)

    def _loop(self):
        while not self._stop.is_set():
            try:
                token = self.q.get(timeout=0.5)
            except queue.Empty:
                continue
            requeue = False
            try:
                requeue = bool(self.process(token))
            except Exception as e:  # 워커가 죽지 않도록
                self._log(f"[worker] unexpected error {token[:8]}: {e}")
            finally:
                with self._lock:
                    self._pending.discard(token)
                self.q.task_done()
            if requeue:
                self.enqueue(token)

    def _log(self, msg):
        lg = getattr(self, "logger", None)
        if lg:
            try:
                lg.info(msg)
            except Exception:
                pass

    def process(self, token: str):
        order = db.get_by_token(token)
        if not order or order["status"] != "paid":
            return
        if (order.get("deliverable_type") or "pdf") == "screen":
            requeue = self._process_screen(order)
        else:
            requeue = self._process_pdf(order)
        if not requeue:
            fresh = db.get_by_token(token)
            if fresh and fresh.get("email_to") and (fresh.get("email_status") == "queued") \
                    and delivery.is_ready(fresh):
                if config.hold_high_tier_autosend_topic(fresh.get("topic")) and fresh.get("product_id") in config.HIGH_TIER_PRODUCT_IDS:
                    # 2026-12-24: 9,900·19,800원 자동 메일 발송 일시 잠금 — 검수 통과 전까지 pending_review로 보류
                    db.update_order(token, email_status="pending_review")
                    db.add_event(token, "email_held_pending_review",
                                 {"reason": "HOLD_HIGH_TIER_AUTOSEND", "productId": fresh.get("product_id")})
                    alerts.notify_operator(
                        "high_tier_autosend_hold", fresh,
                        "고가 상품 자동 메일 발송 일시 잠금 — PDF 준비 완료, 검수 통과 전까지 pending_review로 보류",
                        {"emailStatus": "pending_review", "hold": "HOLD_HIGH_TIER_AUTOSEND"})
                    self._log(f"[worker] high-tier autosend held {token[:8]} product={fresh.get('product_id')}")
                else:
                    try:
                        delivery.deliver(token)
                    except Exception as e:  # 메일 실패가 워커를 멈추지 않게
                        self._log(f"[worker] delivery error {token[:8]}: {type(e).__name__}")
        return requeue

    # ------------------------------------------------------------------ PDF
    def _process_pdf(self, order):
        token = order["order_token"]
        if order["pdf_status"] != "queued":
            return
        if not db.claim_pdf_start(token):
            return
        order = db.get_by_token(token)
        attempt = order["pdf_attempts"]
        db.add_event(token, "pdf_started", {"attempt": attempt})
        t0 = time.perf_counter()
        try:
            # 테스트 전용 장애 주입 (운영 환경변수 없음)
            if db.consume_fault():
                raise RuntimeError("injected generation failure (CHECKOUT_TEST_FAIL_TIMES)")
            res = pdfgen.render_for_order(order, self.pdf_dir)
            elapsed = int((time.perf_counter() - t0) * 1000)
            ms = res.get("ms") or elapsed
            path = self.pdf_dir / f"{token}.pdf"
            okrow = db.complete_pdf(
                token, attempt,
                pdf_status="ready", pdf_path=str(path), pdf_bytes=res["bytes"],
                pdf_pages=res["pages"], pdf_gen_ms=ms, pdf_error=None,
                pdf_rendered_at=db.now_iso(),
            )
            if okrow:
                db.add_event(token, "pdf_ready", {
                    "attempt": attempt, "pages": res["pages"], "bytes": res["bytes"],
                    "ms": ms, "timings": res.get("timings"), "elapsed_ms": elapsed,
                    "page_errors": res.get("page_errors") or [],
                    "trimmed": ({"pages": res["trimmed"]["pages"],
                                 "kept": (res["trimmed"].get("kept") or [])[:40],
                                 "removed": (res["trimmed"].get("removed") or [])[:40]}
                                if isinstance(res.get("trimmed"), dict) else None),
                })
                # rv15: 여백 8~11px 경고는 만들고 보내되 운영 알림만 남긴다(예쁨 문제로 손님 리포트를 막지 않음)
                if res.get("warnings"):
                    try:
                        warn_txt = " | ".join(str(x) for x in res["warnings"])[:300]
                        self._log(f"[worker] pdf layout warning {token[:8]}: {warn_txt}")
                        db.add_event(token, "pdf_layout_warning", {"attempt": attempt, "warnings": warn_txt})
                        alerts.notify_operator(
                            "pdf_layout_warning", db.get_by_token(token),
                            f"PDF 여백 경고(생성·발송 정상): {warn_txt}",
                            {"attempt": attempt, "deliverableType": "pdf"},
                        )
                    except Exception:
                        pass
            else:
                db.add_event(token, "pdf_discarded", {"attempt": attempt, "reason": "stale attempt"})
        except Exception as e:
            msg = f"{type(e).__name__}: {e}"
            try:
                p = self.pdf_dir / f"{token}.pdf"
                if p.exists():
                    p.unlink()
            except Exception:
                pass
            okrow = db.fail_pdf(token, attempt, msg)
            if okrow:
                fresh = db.get_by_token(token)
                db.add_event(token, "pdf_failed", {"attempt": attempt, "error": msg[:500]})
                # 생성 실패 → 운영자 알림(로그·웹훅 훅)
                alerts.notify_operator("pdf_generation_failed", fresh,
                                       f"PDF 생성 실패(시도 {attempt}): {msg[:300]}",
                                       {"attempt": attempt, "deliverableType": "pdf"})
                # Chromium 일시적 크래시(메모리·프로세스 종료)는 1회 자동 재시도
                transient = any(s in msg for s in _TRANSIENT_MARKERS)
                if attempt == 1 and transient and db.enqueue_pdf(token, only_if_status="failed"):
                    db.add_event(token, "pdf_auto_retry", {"reason": msg[:200]})
                    return True
        return False

    # --------------------------------------------------------------- 화면(screen)
    def _process_screen(self, order):
        token = order["order_token"]
        if order["screen_status"] != "queued":
            return
        if not db.claim_screen_start(token):
            return
        order = db.get_by_token(token)
        attempt = order["screen_attempts"]
        db.add_event(token, "screen_started", {"attempt": attempt})
        t0 = time.perf_counter()
        try:
            if db.consume_fault():
                raise RuntimeError("injected generation failure (CHECKOUT_TEST_FAIL_TIMES)")
            data = pdfgen.build_screen_data(order)
            elapsed = int((time.perf_counter() - t0) * 1000)
            okrow = db.complete_screen(token, attempt, json.dumps(data, ensure_ascii=False))
            if okrow:
                db.add_event(token, "screen_ready", {
                    "attempt": attempt, "screenType": data.get("type"),
                    "sections": len(data.get("sections") or []), "elapsed_ms": elapsed,
                })
            else:
                db.add_event(token, "screen_discarded", {"attempt": attempt, "reason": "stale attempt"})
        except Exception as e:
            msg = f"{type(e).__name__}: {e}"
            okrow = db.fail_screen(token, attempt, msg)
            if okrow:
                fresh = db.get_by_token(token)
                db.add_event(token, "screen_failed", {"attempt": attempt, "error": msg[:500]})
                alerts.notify_operator("screen_generation_failed", fresh,
                                       f"화면 데이터 생성 실패(시도 {attempt}): {msg[:300]}",
                                       {"attempt": attempt, "deliverableType": "screen"})
                transient = any(s in msg for s in _TRANSIENT_MARKERS)
                if attempt == 1 and transient and db.enqueue_screen(token, only_if_status="failed"):
                    db.add_event(token, "screen_auto_retry", {"reason": msg[:200]})
                    return True
        return False
