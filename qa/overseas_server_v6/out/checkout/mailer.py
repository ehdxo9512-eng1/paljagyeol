# -*- coding: utf-8 -*-
"""이메일 발송기 (Resend API / SMTP / 로컬 sink).

환경변수(택1 — 없으면 발송하지 않고 reason="not_configured" 반환):
  EMAIL_PROVIDER = resend | smtp | sink | auto(기본) | none
  Resend : RESEND_API_KEY, MAIL_FROM (예: "팔자결 <report@paljagyeol.com>")
  SMTP   : SMTP_HOST, SMTP_PORT(기본 587), SMTP_USER, SMTP_PASSWORD,
           SMTP_STARTTLS(기본 true, 465면 SSL), MAIL_FROM
  sink   : EMAIL_SINK_DIR — 발송 대신 .eml 파일로 저장(테스트/dry-run 전용)
"""
import base64
import json
import pathlib
import smtplib
import ssl
import time
import urllib.error
import urllib.request
import uuid
from email.message import EmailMessage

from . import config

RESEND_ENDPOINT = "https://api.resend.com/emails"


def provider() -> str:
    p = (config.env("EMAIL_PROVIDER", "auto") or "auto").lower()
    if p in ("resend", "smtp", "sink", "none"):
        return p
    # auto
    if config.env("RESEND_API_KEY"):
        return "resend"
    if config.env("SMTP_HOST") and config.env("SMTP_USER"):
        return "smtp"
    if config.env("EMAIL_SINK_DIR"):
        return "sink"
    return "none"


def configured() -> bool:
    return provider() != "none"


def from_address() -> str:
    frm = config.env("MAIL_FROM") or config.env("SMTP_FROM")
    if frm:
        return frm
    if provider() == "resend":
        return "팔자결 <report@paljagyeol.com>"
    user = config.env("SMTP_USER") or "ehdxo9518@gmail.com"
    return f"팔자결 <{user}>"


def _read_attachment(a: dict) -> bytes:
    path = pathlib.Path(a["path"])
    return path.read_bytes()


def _send_resend(to: str, subject: str, text: str, html: str, attachments: list) -> dict:
    key = config.env("RESEND_API_KEY")
    if not key:
        return {"sent": False, "reason": "not_configured"}
    payload = {"from": from_address(), "to": [to], "subject": subject, "text": text}
    if html:
        payload["html"] = html
    if attachments:
        payload["attachments"] = [
            {"filename": a["filename"], "content": base64.b64encode(_read_attachment(a)).decode("ascii")}
            for a in attachments
        ]
    req = urllib.request.Request(
        config.env("RESEND_API_BASE", RESEND_ENDPOINT).rstrip("/"),
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        method="POST",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                 "User-Agent": "paljagyeol-checkout/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = json.loads(r.read().decode("utf-8") or "{}")
            return {"sent": True, "provider": "resend", "id": body.get("id")}
    except urllib.error.HTTPError as e:
        code = getattr(e, "code", "http_error")
        raise RuntimeError(f"resend_http_{code}")
    except Exception as e:
        raise RuntimeError(f"resend_{type(e).__name__}")


def _send_smtp(to: str, subject: str, text: str, html: str, attachments: list) -> dict:
    host = config.env("SMTP_HOST")
    if not host:
        return {"sent": False, "reason": "not_configured"}
    try:
        port = int(config.env("SMTP_PORT", "587") or "587")
    except ValueError:
        port = 587
    user = config.env("SMTP_USER")
    password = config.env("SMTP_PASSWORD")
    starttls = (config.env("SMTP_STARTTLS", "true") or "true").lower() not in ("0", "false", "no")

    msg = EmailMessage()
    msg["From"] = from_address()
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(text)
    if html:
        msg.add_alternative(html, subtype="html")
    for a in attachments:
        data = _read_attachment(a)
        msg.add_attachment(data, maintype="application", subtype="pdf", filename=a["filename"])

    ctx = ssl.create_default_context()
    if port == 465:
        server = smtplib.SMTP_SSL(host, port, timeout=25, context=ctx)
    else:
        server = smtplib.SMTP(host, port, timeout=25)
    try:
        server.ehlo()
        if port != 465 and starttls:
            server.starttls(context=ctx)
            server.ehlo()
        if user:
            server.login(user, password or "")
        server.send_message(msg, from_addr=_bare_address(from_address()), to_addrs=[to])
    finally:
        try:
            server.quit()
        except Exception:
            pass
    return {"sent": True, "provider": "smtp", "id": None}


def _bare_address(addr: str) -> str:
    s = (addr or "").strip()
    if "<" in s and ">" in s:
        return s[s.find("<") + 1:s.find(">")].strip()
    return s


def _send_sink(to: str, subject: str, text: str, html: str, attachments: list) -> dict:
    sink = config.env("EMAIL_SINK_DIR")
    if not sink:
        return {"sent": False, "reason": "not_configured"}
    outdir = pathlib.Path(sink)
    outdir.mkdir(parents=True, exist_ok=True)
    msg = EmailMessage()
    msg["From"] = from_address()
    msg["To"] = to
    msg["Subject"] = subject
    msg["Date"] = time.strftime("%a, %d %b %Y %H:%M:%S +0900")
    msg.set_content(text)
    if html:
        msg.add_alternative(html, subtype="html")
    for a in attachments:
        msg.add_attachment(_read_attachment(a), maintype="application", subtype="pdf", filename=a["filename"])
    name = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    (outdir / (name + ".eml")).write_bytes(msg.as_bytes())
    meta = {"to": to, "subject": subject, "attachments": [a["filename"] for a in attachments]}
    (outdir / (name + ".json")).write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    return {"sent": True, "provider": "sink", "id": name}


def send_email(to: str, subject: str, text: str, html: str = None, attachments: list = None) -> dict:
    """이메일 1통 발송. 반환 {"sent": bool, "provider": ..., "id": ..., "reason": ...}.

    attachments: [{"path": <파일 경로>, "filename": <표시 이름>}]
    """
    if not to:
        return {"sent": False, "reason": "no_recipient"}
    p = provider()
    if p == "none":
        return {"sent": False, "reason": "not_configured"}
    attachments = attachments or []
    if p == "resend":
        return _send_resend(to, subject, text, html, attachments)
    if p == "smtp":
        return _send_smtp(to, subject, text, html, attachments)
    if p == "sink":
        return _send_sink(to, subject, text, html, attachments)
    return {"sent": False, "reason": "not_configured"}
