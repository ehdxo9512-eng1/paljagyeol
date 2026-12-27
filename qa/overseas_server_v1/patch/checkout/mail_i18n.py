# -*- coding: utf-8 -*-
"""해외(JA/EN) 메일·환불·만료·404·신년 화면 위아래 글 — 2026-12-27 overseas_server_v1.

입력: 클로드 `mail_refund_ja_en.json` (Discord 1586585982944149595, md5 814d1ab5d9bc3e3646cf678bb0648568)
     → checkout/i18n/mail_refund_ja_en.json 에 그대로 둔다(평탄한 dotted key 사전 × ja/en 두 벌).

규칙
  · ko 는 기존 한국어 코드·템플릿 문구를 그대로 쓴다. 이 파일에 ko 는 없다 → t("ko", key) 는 default(=None/"").
  · ja/en 에 키가 없으면 KeyError 가 아니라 default 로 안전하게 넘어간다.
  · **`ny_screen.footer1` 은 클로드가 일부러 비워 둔 키다(참고용 AI 문장은 이용약관에만 둔다) — 키 자체가 없다.**
    → `ny_screen_footer1(lang)` 은 `.get("footer1", "")` 로 빈 문자열을 돌려준다(한국어 문구로 메우지 않는다 = 한국어 누출 0).
  · `refund.s9` / `refund.s10` 은 제목(`*.h2`)만 있고 본문 키가 없다:
      s9 「お問い合わせ / Contact」 → 연락처(이메일·전화)를 서버 설정(config.CONTACT_EMAIL 등)에서 붙인다.
      s10 「事業者情報 / Business information」 → 사업자 정보(상호·대표·등록번호·주소·통신판매업·호스팅)는
          번역 JSON 에 없다. 한국어 refund.html 의 값을 그대로 붙이거나(로마자/현지 표기는 형준님 확인 후) 별도 번역 키가 필요하다.
"""
import json
import pathlib
import re

_PATH = pathlib.Path(__file__).resolve().parent / "i18n" / "mail_refund_ja_en.json"
_LANGS = ("ja", "en")
_CACHE = None
_PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")
# 제목만 있고 본문 키가 없는 항목(연결 필요) — 리포트 표와 코드가 같은 기준을 쓰도록 상수로 둔다.
REFUND_TITLE_ONLY_KEYS = ("refund.s9.h2", "refund.s10.h2")
REFUND_CONTACT_KEY = "refund.s9.h2"
REFUND_BUSINESS_KEY = "refund.s10.h2"
NY_SCREEN_OPTIONAL_EMPTY_KEYS = ("ny_screen.footer1",)


def _load() -> dict:
    global _CACHE
    if _CACHE is None:
        try:
            data = json.loads(_PATH.read_text(encoding="utf-8"))
        except Exception:
            data = {}
        if not isinstance(data, dict):
            data = {}
        _CACHE = {lang: {str(k): str(v) for k, v in (data.get(lang) or {}).items()} for lang in _LANGS}
    return _CACHE


def reload():
    """파일을 다시 읽는다(테스트용)."""
    global _CACHE
    _CACHE = None
    return _load()


def langs():
    return _LANGS


def supports(lang) -> bool:
    return str(lang or "").strip().lower() in _LANGS


def string_map(lang) -> dict:
    return dict(_load().get(str(lang or "").strip().lower(), {}))


def has(lang, key) -> bool:
    return key in _load().get(str(lang or "").strip().lower(), {})


def t(lang, key, default=None):
    """dotted key 문자열. ja/en 에 없으면 default(KeyError 없음). ko 는 항상 default."""
    lg = str(lang or "").strip().lower()
    if lg not in _LANGS:
        return default
    return _load()[lg].get(key, default)


def fmt(lang, key, default=None, **values) -> str:
    """{name} 자리표시자를 채운 문자열. 모르는 자리표시자는 그대로 둔다(KeyError 없음)."""
    s = t(lang, key, default)
    if s is None:
        return None
    s = str(s)

    def repl(m):
        name = m.group(1)
        if name in values and values[name] is not None:
            return str(values[name])
        return m.group(0)

    return _PLACEHOLDER_RE.sub(repl, s)


def ny_screen_footer1(lang) -> str:
    """ny_screen.footer1 — 키 자체가 없는 자리(일부러 비움). `.get("footer1", "")` 로 빈 문자열.

    한국어 문구로 메우지 않는다(한국어 누출 0). 화면은 footer2 만 그리고, footer1 은 빈 문자열이면 아예 출력하지 않는다.
    """
    lg = str(lang or "").strip().lower()
    if lg not in _LANGS:
        return ""
    return _load()[lg].get("ny_screen.footer1", "")


def placeholders(text) -> set:
    return set(_PLACEHOLDER_RE.findall(str(text or "")))


def korean_leaks(lang) -> list:
    """값에 한글([가-힣])이 남아 있는 키 목록 — 해외 화면·메일 한국어 누출 검사용."""
    lg = str(lang or "").strip().lower()
    if lg not in _LANGS:
        return []
    ko = re.compile(r"[가-힣]")
    return sorted(k for k, v in _load()[lg].items() if ko.search(v))


def title_only_keys(lang) -> list:
    """본문(p1 등) 없이 제목(h2)만 있는 refund 항목 키 — 연락처·사업자 정보 연결 필요."""
    lg = str(lang or "").strip().lower()
    if lg not in _LANGS:
        return []
    m = _load()[lg]
    out = []
    for sect in ("refund.s9", "refund.s10"):
        if (sect + ".h2") in m and not any(k.startswith(sect + ".p") for k in m):
            out.append(sect + ".h2")
    return out
