# -*- coding: utf-8 -*-
"""결과물 이메일 전달(래피드 즉시 발송 파이프라인).

- 결과물(PDF·화면)이 ready 가 된 주문의 email_to 로 리포트를 보낸다.
- email_status: none → queued → sending → sent | failed | not_configured
- 메일 키가 아직 없으면(not_configured) PDF는 정상 보관하고 email_status만 not_configured로 남긴다.
  키를 넣은 뒤 ops/resend_email.py 로 다시 보낼 수 있다.
- 로그·이벤트·알림에는 이메일·이름·생년월일 등 개인정보를 남기지 않는다.
"""
import html as html_mod
import json
import pathlib
import re
from datetime import datetime, timedelta, timezone

from . import alerts, config, db, mail_i18n, mailer

_EMAIL_LIKE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def _scrub(text: str, order: dict = None) -> str:
    s = str(text or "")
    try:
        to = (order or {}).get("email_to")
        if to:
            s = s.replace(to, "<email>")
    except Exception:
        pass
    s = _EMAIL_LIKE.sub("<email>", s)
    return s[:400]


def is_ready(order: dict) -> bool:
    if not order or order.get("status") != "paid" or order.get("purged_at"):
        return False
    deliverable = order.get("deliverable_type") or "pdf"
    if deliverable == "pdf":
        return order.get("pdf_status") == "ready" and bool(order.get("pdf_path"))
    return (order.get("screen_status") or "none") == "ready" and bool(order.get("screen_json"))


def _expired(order: dict) -> bool:
    """2026-12-27 overseas_server_v6 — app.is_expired 와 같은 30일 기준(db.retention_base_iso).

    first_delivered_at(처음 받은 때) → paid_at → created_at.
    """
    days = config.report_retention_days()
    if days <= 0:
        return False
    try:
        base = datetime.fromisoformat(db.retention_base_iso(order))
    except Exception:
        return False
    if base.tzinfo is None:
        base = base.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - base) >= timedelta(days=days)


def _topic_label(order: dict) -> str:
    topic = order.get("topic") or ""
    if order.get("product_id") == "newyear_990" or topic == "newyear":
        return "2027 신년"
    return (config.TOPICS.get(topic) or {}).get("label") or "사주"


def _subject(order: dict) -> str:
    pid = order.get("product_id")
    label = _topic_label(order)
    if pid == "newyear_990":
        return "[팔자결] 2027 신년 풀이가 준비됐어요"
    if pid == "topic_990":
        return f"[팔자결] {label} 핵심 한 장이 준비됐어요"
    return f"[팔자결] {label} 리포트 PDF가 도착했어요"


def _order_lang(order: dict) -> str:
    """주문 언어 — ko|ja|en 외 값·없음은 ko (기존 한국어 메일 회귀 0)."""
    lg = str((order or {}).get("lang") or "ko").strip().lower()
    return lg if lg in ("ja", "en") else "ko"


def _is_newyear(order: dict) -> bool:
    return (order.get("product_id") == "newyear_990") or ((order.get("topic") or "") == "newyear")


def _money_value(order: dict, lang: str) -> str:
    """해외 메일 {amount} 자리 숫자 — ja 「¥{amount}」· en 「${amount}」 템플릿 그대로.

    currency 기본값: ja=JPY · en=USD. JPY/KRW 는 정수 그대로(천 단위 쉼표), USD 는 최소단위(센트) 정수 → 소수 2자리.
    (확정 해외 가격표 i18n_v3: newyear_990 JPY 680 · USD 499 → ¥680 · $4.99)
    """
    amount = order.get("amount")
    if amount is None:
        amount = 0
    cur = str(order.get("currency") or ("JPY" if lang == "ja" else "USD" if lang == "en" else "KRW")).upper()
    if cur in ("JPY", "KRW"):
        try:
            return f"{int(amount):,}"
        except Exception:
            return str(amount)
    if cur == "USD":
        try:
            if isinstance(amount, int) or str(amount).strip().isdigit():
                return f"{int(amount) / 100:.2f}"
            return f"{float(amount):.2f}"
        except Exception:
            return str(amount)
    return str(amount)


def _money_display(order: dict, lang: str) -> str:
    """HTML 메일 금액 표시 — JSON 「email.text.amount」와 같은 통화 기호(¥ / $)를 쓴다."""
    v = _money_value(order, lang)
    return ("¥" + v) if lang == "ja" else ("$" + v)


def _build_newyear_intl(order: dict, lang: str) -> dict:
    """2026-12-27 overseas_server_v2 — 신년(화면) 메일 ja/en.

    키는 checkout/i18n/mail_refund_ja_en.json 그대로 (email.*). 한국어 문구를 섞지 않는다.
    """
    base = config.public_base_url()
    token = order["order_token"]
    screen_url = f"{base}/report/{token}/screen"
    name = (order.get("customer_name") or "").strip()
    days = config.report_retention_days()
    contact = config.CONTACT_EMAIL
    label = mail_i18n.t(lang, "email.label.newyear", "") or ""
    product_name = mail_i18n.t(lang, "email.product_name.newyear_990", label) or label
    money = _money_value(order, lang)
    money_disp = _money_display(order, lang)
    greet = mail_i18n.fmt(lang, "email.text.greet", "", name=name) if name else mail_i18n.t(lang, "email.text.greet.noname", "")
    subject = mail_i18n.t(lang, "email.subject.newyear_990", "") or product_name
    lead = mail_i18n.fmt(lang, "email.text.lead.screen", "", label=label)
    product_line = mail_i18n.fmt(lang, "email.text.product", "", product_name=product_name)
    amount_line = mail_i18n.fmt(lang, "email.text.amount", "", amount=money)
    body_kind = mail_i18n.t(lang, "email.text.body_kind.screen", "")
    b1 = mail_i18n.fmt(lang, "email.text.screen.bullet1", "", days=days)
    b2 = mail_i18n.t(lang, "email.text.screen.bullet2", "")
    link_now = mail_i18n.fmt(lang, "email.text.link.now", "", screen_url=screen_url)
    disclaimer = mail_i18n.t(lang, "email.text.footer.disclaimer", "")
    contact_line = mail_i18n.fmt(lang, "email.text.footer.contact", "", contact=contact)
    lbl_product = mail_i18n.t(lang, "email.html.label.product", "")
    lbl_amount = mail_i18n.t(lang, "email.html.label.amount", "")
    btn_text = mail_i18n.t(lang, "email.html.btn.screen", "")
    note = mail_i18n.fmt(lang, "email.html.note.days", "", days=days)

    text = "\n".join([
        greet, "", lead, "",
        product_line, amount_line, body_kind, "",
        b1, b2, link_now, "",
        disclaimer, contact_line,
    ]) + "\n"

    e = html_mod.escape
    # 2026-12-27 overseas_server_v3 — 결과 화면과 같은 산세리프 폰트 스택(Noto Sans KR/JP + Google Fonts link).
    # 클라이언트가 body 스타일을 지워도 카드에서 이어받게 card 에도 같은 스택을 둔다.
    font_stack = "'Noto Sans KR','Noto Sans JP','Apple SD Gothic Neo',Arial,sans-serif"
    style_wrap = ("margin:0;padding:24px 12px;background:#0b1026;"
                  "font-family:" + font_stack + ";color:#f3ead7;")
    card = ("max-width:560px;margin:0 auto;background:#141c3d;border:1px solid rgba(231,198,128,.28);"
            "border-radius:16px;padding:28px 24px;font-family:" + font_stack + ";")
    btn = ("display:inline-block;padding:14px 22px;border-radius:12px;"
           "background:linear-gradient(135deg,#e7c680,#f4d58a);color:#1a1408;"
           "font-weight:800;text-decoration:none;font-size:16px;")
    font_link = ("<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?"
                 "family=Noto+Sans+JP:wght@400;600;700;800&family=Noto+Sans+KR:wght@400;600;700;800&display=swap\">")
    html = f"""<!DOCTYPE html>
<html lang="{e(lang)}"><head><meta charset="utf-8">{font_link}</head><body style="{style_wrap}">
<div style="{card}">
  <div style="font-size:22px;font-weight:800;color:#e7c680;letter-spacing:.04em;">{e(mail_i18n.brand(lang))}</div>
  <p style="margin:18px 0 6px;font-size:16px;line-height:1.7;">{e(greet)}</p>
  <p style="margin:0 0 18px;font-size:15px;line-height:1.7;color:#e2e6f4;">{e(lead)}</p>
  <div style="border:1px solid rgba(169,180,214,.22);border-radius:12px;padding:14px 16px;margin:0 0 18px;font-size:14px;line-height:1.8;color:#e2e6f4;">
    <div><b style="color:#f4d58a;">{e(lbl_product)}</b> &nbsp;{e(product_name)}</div>
    <div><b style="color:#f4d58a;">{e(lbl_amount)}</b> &nbsp;{e(money_disp)}</div>
  </div>
  <p style="margin:0 0 18px;"><a href="{e(screen_url)}" style="{btn}">{e(btn_text)}</a></p>
  <p style="margin:0 0 6px;font-size:13px;line-height:1.7;color:#a9b4d6;">{e(note)}</p>
  <hr style="border:0;border-top:1px solid rgba(169,180,214,.25);margin:20px 0;">
  <p style="margin:0;font-size:12px;line-height:1.7;color:#8d97b8;">
    {e(disclaimer)}<br>
    {e(contact_line)}
  </p>
</div>
</body></html>"""
    return {"subject": subject, "text": text, "html": html, "attachments": []}


def build_message(order: dict) -> dict:
    base = config.public_base_url()
    token = order["order_token"]
    report_url = f"{base}/report/{token}"
    deliverable = order.get("deliverable_type") or "pdf"
    is_pdf = deliverable == "pdf" and order.get("pdf_status") == "ready" and order.get("pdf_path")
    screen_url = f"{base}/report/{token}/screen"
    download_url = f"{base}/report/{token}/pdf"
    if _order_lang(order) in ("ja", "en") and _is_newyear(order) and not is_pdf:
        # 2026-12-27 overseas_server_v2 — 신년 화면 메일 ja/en (ko·기타 상품·PDF 는 기존 한국어 그대로)
        return _build_newyear_intl(order, _order_lang(order))
    name = (order.get("customer_name") or "").strip()
    greet = f"{name}님, " if name else ""
    label = _topic_label(order)
    product_name = (order.get("product_name") or "팔자결 리포트").replace(" (화면으로 보기)", "").strip()
    amount = int(order.get("amount") or 0)
    contact = config.CONTACT_EMAIL
    days = config.report_retention_days()

    if is_pdf:
        pages = order.get("pdf_pages")
        pages_line = f" ({pages}쪽)" if pages else ""
        link_line = f"• 다시 보기(기간 제한 없음): {report_url}\n• PDF 내려받기(재열람 {days}일): {download_url}"
        body_kind = f"■ 첨부: PDF 파일 1부{pages_line}\n\n• 첨부된 PDF는 기간 제한 없이 소장하실 수 있어요.\n• 다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요."
        lead = f"결제해 주신 리포트를 만들어 PDF로 보내드려요."
        btn_url, btn_text = download_url, "PDF 바로 내려받기"
        attachments = [{
            "path": order["pdf_path"],
            "filename": f"paljagyeol_{order.get('product_id', 'report')}_{token[:8]}.pdf",
        }]
    else:
        link_line = f"• 지금 보기: {screen_url}\n• 리포트 페이지: {report_url}"
        body_kind = (f"■ 보기: 화면으로 바로 보기\n\n"
                     f"• 위 링크는 오늘부터 {days}일 동안 열려 있어요.\n"
                     f"• 화면에서 바로 확인하시고, 기간 안에 저장하거나 캡처해 두시길 권해 드려요.")
        lead = f"결제해 주신 {label} 핵심 풀이가 준비됐어요. 아래 링크에서 바로 보실 수 있어요."
        btn_url, btn_text = screen_url, "결과 바로 보기"
        attachments = []

    text = (
        f"{greet}팔자결입니다.\n\n"
        f"{lead}\n\n"
        f"■ 상품: {product_name}\n"
        f"■ 금액: {amount:,}원\n"
        f"{body_kind}\n\n"
        f"{link_line}\n\n"
        f"건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요.\n"
        f"문의: {contact} · 팔자결\n"
    )

    e = html_mod.escape
    style_wrap = ("margin:0;padding:24px 12px;background:#0b1026;"
                  "font-family:'Apple SD Gothic Neo','Noto Sans KR',Arial,sans-serif;color:#f3ead7;")
    card = ("max-width:560px;margin:0 auto;background:#141c3d;border:1px solid rgba(231,198,128,.28);"
            "border-radius:16px;padding:28px 24px;")
    btn = ("display:inline-block;padding:14px 22px;border-radius:12px;"
           "background:linear-gradient(135deg,#e7c680,#f4d58a);color:#1a1408;"
           "font-weight:800;text-decoration:none;font-size:16px;")
    html = f"""<!DOCTYPE html>
<html lang="ko"><body style="{style_wrap}">
<div style="{card}">
  <div style="font-size:22px;font-weight:800;color:#e7c680;letter-spacing:.04em;">팔자결</div>
  <p style="margin:18px 0 6px;font-size:16px;line-height:1.7;">{e(greet)}팔자결입니다.</p>
  <p style="margin:0 0 18px;font-size:15px;line-height:1.7;color:#e2e6f4;">{e(lead)}</p>
  <div style="border:1px solid rgba(169,180,214,.22);border-radius:12px;padding:14px 16px;margin:0 0 18px;font-size:14px;line-height:1.8;color:#e2e6f4;">
    <div><b style="color:#f4d58a;">상품</b> &nbsp;{e(product_name)}</div>
    <div><b style="color:#f4d58a;">금액</b> &nbsp;{amount:,}원</div>
  </div>
  <p style="margin:0 0 18px;"><a href="{e(btn_url)}" style="{btn}">{e(btn_text)}</a></p>
  <p style="margin:0 0 6px;font-size:13px;line-height:1.7;color:#a9b4d6;">다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요.</p>
  <hr style="border:0;border-top:1px solid rgba(169,180,214,.25);margin:20px 0;">
  <p style="margin:0;font-size:12px;line-height:1.7;color:#8d97b8;">
    건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요.<br>
    문의: {e(contact)} · 팔자결
  </p>
</div>
</body></html>"""
    return {"subject": _subject(order), "text": text, "html": html, "attachments": attachments}


def deliver(token: str) -> dict:
    """결과물이 준비된 주문의 이메일을 1회 보낸다(claim 기반이라 중복 발송 안 됨)."""
    o = db.get_by_token(token)
    if not o or not o.get("email_to"):
        return {"sent": False, "reason": "no_email"}
    if o.get("email_status") == "sent":
        return {"sent": True, "already": True}
    if config.hold_high_tier_autosend_topic(o.get("topic")) and o.get("product_id") in config.HIGH_TIER_PRODUCT_IDS:
        # 2026-12-24: 고가 상품(9,900·19,800원) 자동 발송 잠금 — 수동 재발송 경로까지 막는 2차 가드
        return {"sent": False, "reason": "pending_review"}
    if not is_ready(o) or _expired(o):
        return {"sent": False, "reason": "not_ready"}
    if not db.claim_email_start(token):
        return {"sent": False, "reason": "not_queued"}
    o = db.get_by_token(token)
    attempt = int(o.get("email_attempts") or 0)
    email = o.get("email_to")
    try:
        msg = build_message(o)
        res = mailer.send_email(to=email, subject=msg["subject"], text=msg["text"],
                                html=msg["html"], attachments=msg["attachments"])
    except Exception as e:
        err = _scrub(f"{type(e).__name__}: {e}", o)
        db.fail_email(token, attempt, "failed", err)
        db.add_event(token, "email_failed", {"attempt": attempt, "error": err[:300]})
        alerts.notify_operator("email_send_failed", o, f"이메일 발송 실패(시도 {attempt}): {type(e).__name__}",
                               {"attempt": attempt, "provider": mailer.provider()})
        return {"sent": False, "reason": "failed"}
    if res.get("sent"):
        db.complete_email(token, attempt, res.get("provider") or "", res.get("id"))
        db.add_event(token, "email_sent", {
            "attempt": attempt, "provider": res.get("provider"),
            "attachment": bool(msg.get("attachments")),
        })
        return {"sent": True, "provider": res.get("provider")}
    reason = str(res.get("reason") or "not_configured")
    status = "not_configured" if reason == "not_configured" else "failed"
    db.fail_email(token, attempt, status, _scrub(reason, o))
    db.add_event(token, "email_not_configured" if status == "not_configured" else "email_failed",
                 {"attempt": attempt, "reason": reason[:120]})
    return {"sent": False, "reason": reason}
