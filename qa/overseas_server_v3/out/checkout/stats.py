# -*- coding: utf-8 -*-
"""결제 통계 로그용 유입경로 판정·정제 헬퍼 (개인정보 0).

- utm_source / utm_campaign : 64자 이하, 영숫자·하이픈·언더스코어만 남긴다.
- referrer_host : 호스트명만 남긴다(경로·쿼리스트링·프래그먼트 제거, 128자 이하).
- 개인정보(이름·생년월일·질문·답변·꿈·IP·이메일·전화번호)는 이 모듈에서 다루지 않는다.

유입경로 판정 순서(classify_entry):
  1) utm_source / utm_medium / utm_campaign 또는 클릭 ID(gclid·fbclid·ttclid·kclid) → ad
  2) referrer_host가 검색엔진(naver.com·google.*·daum.net·bing.com·nate.com·zum.com·duckduckgo.com 등) → search
  3) referrer_host가 비어 있거나 자사 도메인(paljagyeol.com) → direct
  4) 그 외 외부 호스트 → 전달받은 entry_channel 화이트리스트(ad|search|direct|unknown), 없으면 unknown
"""
import re
from urllib.parse import urlsplit

SITE_DOMAIN = "paljagyeol.com"
ENTRY_CHANNELS = ("ad", "search", "direct", "unknown")

_UTM_RE = re.compile(r"[^a-z0-9_-]+")
_HOST_RE = re.compile(r"^[a-z0-9.-]+$")
_ENGINE_SUFFIXES = ("naver.com", "daum.net", "bing.com", "nate.com", "zum.com",
                    "duckduckgo.com", "yahoo.com", "yandex.com")


def sanitize_entry_channel(value):
    s = str(value or "").strip().lower()
    return s if s in ENTRY_CHANNELS else None


def sanitize_utm(value):
    """utm_source/utm_campaign 정제: 소문자, 영숫자·하이픈·언더스코어만, 64자 이하."""
    if value is None:
        return None
    s = _UTM_RE.sub("", str(value).strip().lower())[:64]
    return s or None


def sanitize_referrer_host(value):
    """referrer_host 정제: 호스트명만(경로/쿼리스트링 제거), 소문자, 128자 이하."""
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    if "://" not in s:
        s = "//" + s
    try:
        host = urlsplit(s).hostname or ""
    except Exception:
        host = ""
    host = host.strip().lower().rstrip(".")
    if not host or len(host) > 128 or not _HOST_RE.match(host):
        return None
    if "." not in host and host != "localhost":
        return None
    return host


def is_search_engine(host):
    if not host:
        return False
    h = str(host).strip().lower()
    if h == "google.com" or h.startswith("google.") or ".google." in h:
        return True
    return any(h == s or h.endswith("." + s) for s in _ENGINE_SUFFIXES)


def classify_entry(entry_channel=None, utm_source=None, utm_medium=None, utm_campaign=None,
                   referrer_host=None, click_ids=None):
    """주문 유입경로를 ad|search|direct|unknown 중 하나로 판정한다."""
    utm_source = sanitize_utm(utm_source)
    utm_medium = sanitize_utm(utm_medium)
    utm_campaign = sanitize_utm(utm_campaign)
    clicks = [str(c).strip() for c in (click_ids or ()) if c is not None and str(c).strip()]
    if utm_source or utm_medium or utm_campaign or clicks:
        return "ad"
    host = sanitize_referrer_host(referrer_host)
    if host:
        if is_search_engine(host):
            return "search"
        if host == SITE_DOMAIN or host.endswith("." + SITE_DOMAIN):
            return "direct"
        ec = sanitize_entry_channel(entry_channel)
        return ec or "unknown"
    return "direct"
