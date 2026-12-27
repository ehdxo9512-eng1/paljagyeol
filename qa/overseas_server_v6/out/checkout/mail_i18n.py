# -*- coding: utf-8 -*-
"""해외(JA/EN) 메일·환불·만료·404·신년 화면 위아래 글 — 2026-12-27 overseas_server_v1.

입력: 클로드 `mail_refund_ja_en.json` (Discord 1586585982944149595, md5 814d1ab5d9bc3e3646cf678bb0648568)
     → checkout/i18n/mail_refund_ja_en.json 에 그대로 둔다(평탄한 dotted key 사전 × ja/en 두 벌).

2026-12-27 overseas_server_v4 — 재열람 `report.html` · 멈춤 `report_hold.html` 글 사전 `report_hold_ja_en.json`
(클로드 Discord 1586629146623352943, md5 58a3a3d708887b0c828d2b902455db71)을 같은 조회에 합쳐 읽는다.
두 파일의 키는 겹치지 않는다(mail_refund 59키 × report_hold 77키/언어). `t(lang, key, default)` 그대로 쓴다.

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
import html as _html
import json
import pathlib
import re

_PATH = pathlib.Path(__file__).resolve().parent / "i18n" / "mail_refund_ja_en.json"
_PATH_REPORT_HOLD = pathlib.Path(__file__).resolve().parent / "i18n" / "report_hold_ja_en.json"
_LANGS = ("ja", "en")
_CACHE = None
_PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")
# 제목만 있고 본문 키가 없는 항목(연결 필요) — 리포트 표와 코드가 같은 기준을 쓰도록 상수로 둔다.
REFUND_TITLE_ONLY_KEYS = ("refund.s9.h2", "refund.s10.h2")
REFUND_CONTACT_KEY = "refund.s9.h2"
REFUND_BUSINESS_KEY = "refund.s10.h2"
NY_SCREEN_OPTIONAL_EMPTY_KEYS = ("ny_screen.footer1",)
# 2026-12-27 overseas_server_v2 — 브랜드 표기(임시 — 클로드 JSON 값에서 그대로: ja 「八字結」 / en `Paljagyeol`).
#   형준님이 표기를 정하면 이 두 값과 JSON 을 한 번에 바꾼다.
BRANDS = {"ja": "八字結", "en": "Paljagyeol"}
# 2026-12-27 overseas_server_v2 — 환불 안내 s10 (refund.s10) 사업자 정보.
#   이름표(라벨)만 클로드 지시 그대로 옮기고, 값은 한국어 refund.html 의 기존 값 그대로 연결.
#   ※ 상호·대표자의 영·일 표기는 형준님 확정 대기: 상호만 임시 BRANDS(八字結/Paljagyeol),
#     대표자·등록번호·주소·통신판매업·호스팅은 한국어 페이지 값 그대로(한글 값 유지 — 확정 전 임시).
REFUND_BUSINESS_LABELS = {
    "ja": ("事業者名", "代表者", "事業者登録番号", "所在地", "通信販売業届出番号", "ホスティング"),
    "en": ("Business name", "Representative", "Business registration no.", "Address",
           "Mail-order business report no.", "Hosting"),
}
REFUND_BUSINESS_VALUES = (
    "{brand}",                                    # 상호 — 임시 八字結 / Paljagyeol
    "인형준",                                    # 대표자 (표기 확정 대기)
    "244-05-03811",                              # 사업자등록번호
    "경기도 용인시 기흥구 기흥역로58번길 56, 306동 3704호(구갈동, 기흥역 파크푸르지오)",
    "제2026-용인기흥-02112호",                  # 통신판매업 신고번호
    "iwinv(스마일서브)",                        # 호스팅
)
# refund.s9 문의처 — 이메일 주소만(전화 번호 없음 — 형준님 확인 대기, 2026-12-27 클로드 1586602479179796582).
REFUND_CONTACT_EMAIL_ONLY_NOTE = "s9: email only (phone pending 형준님 확인)"


def _read_dict(path: pathlib.Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    return data if isinstance(data, dict) else {}


def _load() -> dict:
    global _CACHE
    if _CACHE is None:
        merged = {lang: {} for lang in _LANGS}
        for path in (_PATH, _PATH_REPORT_HOLD):
            data = _read_dict(path)
            for lang in _LANGS:
                for k, v in (data.get(lang) or {}).items():
                    merged[lang][str(k)] = str(v)
        _CACHE = merged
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


def brand(lang) -> str:
    """브랜드 표기 — ja 八字結 · en Paljagyeol (ko 는 이 파일 범위 밖 = 팔자결)."""
    lg = str(lang or "").strip().lower()
    return BRANDS.get(lg, "팔자결")


def refund_business_rows(lang) -> list:
    """refund.s10 사업자 정보 (라벨, 값) 6행 — 라벨은 ja/en, 값은 한국어 refund.html 값 그대로(상호만 임시)."""
    lg = str(lang or "").strip().lower()
    labels = REFUND_BUSINESS_LABELS.get(lg)
    if not labels:
        return []
    return [(labels[i], (v.replace("{brand}", brand(lg)) if "{brand}" in v else v))
            for i, v in enumerate(REFUND_BUSINESS_VALUES)]


_HANGUL_RE = re.compile(r"[가-힣]")


def business_rows_no_hangul(lang) -> list:
    """report_hold.html 하단 사업자 정보 — 환불 화면 s10 과 같은 이름표(refund_business_rows) 중
    값에 한글이 없는 행만 돌려준다(2026-12-27 overseas_server_v5 · 해외 멈춤 화면 한글 0 기준).

    값이 한국어인 행(대표자·주소·통신판매업 신고번호·호스팅)은 형준님이 영/일 표기를 정할 때까지 뺀다.
    """
    return [(lbl, val) for lbl, val in refund_business_rows(lang) if not _HANGUL_RE.search(val)]


def contact_html(lang, key, default, contact, placeholder="contact") -> str:
    """{contact}/{contact_email} 자리를 mailto 링크로 바꾼 HTML 조각(나머지는 escape).

    화면 템플릿(report_expired · report_404)용 — 연락처는 config.CONTACT_EMAIL 하나뿐(전화 없음).
    """
    contact = str(contact or "")
    raw = fmt(lang, key, default, contact=contact, contact_email=contact)
    if raw is None:
        return _html.escape(default or "")
    esc = _html.escape(str(raw))
    if not contact:
        return esc
    c_esc = _html.escape(contact)
    anchor = '<a href="mailto:%s" style="color:#f4d58a">%s</a>' % (c_esc, c_esc)
    return esc.replace(c_esc, anchor, 1)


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
