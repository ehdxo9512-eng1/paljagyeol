# -*- coding: utf-8 -*-
"""설정·상품 카탈로그·결제수단 정의.

가격과 결제수단은 반드시 이 파일(서버)이 기준이다. 클라이언트가 보낸 금액·수단은
절대 신뢰하지 않는다.
"""
import os
import pathlib

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent      # .../work/paljagyeol/checkout-server
WORK_DIR = BASE_DIR.parent                                      # .../work/paljagyeol
DATA_DIR = pathlib.Path(os.environ.get("CHECKOUT_DATA_DIR", str(BASE_DIR / "data"))).resolve()

TOPIC_MAKER_PATH = pathlib.Path(
    os.environ.get("TOPIC_MAKER_PATH", str(WORK_DIR / "topic_maker_v2.html"))
).resolve()
SITE_INDEX_PATH = pathlib.Path(
    os.environ.get("SITE_INDEX_PATH", str(WORK_DIR / "pages-repo" / "index.html"))
).resolve()

# ---------------------------------------------------------------------------
# 상품 카탈로그 (2026-12-22 fix58: 990 / 9,900 / 19,800원 · 꿈해석 심화는 런칭 제외로 목록에서 삭제)
#   990원·2,990원 화면 상품(신년운세·갈래별 핵심 한 장) = **화면 제공 · PDF 없음**
#   9,900원·19,800원 = PDF 생성 (35~42쪽 / 43~50쪽 — 쪽수 표기는 아래 pages_label 한 곳에서만 정의 · 2026-12-31 base5)
# ---------------------------------------------------------------------------
PDF_PAGES_LABEL = {
    "topic_9900": "35~42쪽",
    "topic_19800": "43~50쪽",
}
PRODUCTS = {
    "newyear_990": {
        "id": "newyear_990",
        "name": "2027 신년운세 (화면으로 보기)",
        "price": 2990,          # 2026-12-25 ny2990: 990 → 2,990
        "kind": "newyear",
        "topic": "newyear",
        "questions": 0,          # 질문 없음 (생년월일만)
        "max_questions": 0,
        "deliverable": "screen",   # screen = 화면 열람 권한/데이터만, PDF 미생성
        "pdf": None,
        "description": "2027 정미년 한 해 총평 + 힘이 붙는 달 + 열두 달 전체 · 화면으로 보기 · PDF 없음",
    },
    "topic_990": {
        "id": "topic_990",
        "name": "핵심 한 장 (화면으로 보기)",
        "price": 990,
        "kind": "topic",
        "questions": 0,          # 질문 없음 (갈래 + 생년월일)
        "max_questions": 0,
        "deliverable": "screen",
        "pdf": None,
        "description": "고른 갈래의 핵심 풀이 1장 · 화면으로 보기 · PDF 없음",
    },
    "topic_9900": {
        "id": "topic_9900",
        "name": f"자세히 보기 (한 주제 · PDF {PDF_PAGES_LABEL['topic_9900']})",
        "price": 9900,
        "kind": "topic",
        "questions": 1,          # 질문 1개
        "max_questions": 1,
        "deliverable": "pdf",
        "pdf": "topic_9900",     # topic_maker_v2 결과에서 35~42쪽으로 정리
        "pages_label": PDF_PAGES_LABEL["topic_9900"],
        "description": f"핵심 한 장 포함 / 고민 1개 답 / 열두 달 흐름(연애·임신은 좋은 석 달) / 다섯 해 / PDF {PDF_PAGES_LABEL['topic_9900']}",
    },
    "topic_19800": {
        "id": "topic_19800",
        "name": f"한 주제 깊이 보기 (고민 3개 답 · PDF {PDF_PAGES_LABEL['topic_19800']})",
        "price": 19800,
        "kind": "topic",
        "questions": 3,          # 질문 3개
        "max_questions": 3,
        "deliverable": "pdf",
        "pdf": "topic_19800",    # topic_maker_v2 전체 (43~50쪽)
        "pages_label": PDF_PAGES_LABEL["topic_19800"],
        "description": f"자세히 보기 전부 / 고민 3개 답 / 앞으로 12개월 달력 / PDF {PDF_PAGES_LABEL['topic_19800']}",
    },
}

SCREEN_PRODUCT_IDS = tuple(p["id"] for p in PRODUCTS.values() if p["deliverable"] == "screen")
PDF_PRODUCT_IDS = tuple(p["id"] for p in PRODUCTS.values() if p["deliverable"] == "pdf")

TOPICS = {
    "love": {
        "id": "love", "label": "연애·결혼",
        "statuses": ["지금은 혼자예요", "썸이 있어요", "연애 중이에요", "결혼을 앞두고 있어요", "헤어진 사람이 생각나요", "기혼이에요"],
        "sample_question": "제 인연은 언제쯤 나타나나요?",
    },
    "work": {
        "id": "work", "label": "일·이직",
        "statuses": ["취업을 준비하고 있어요", "이직을 생각하고 있어요", "시험을 준비하고 있어요", "내 일을 시작하고 싶어요", "쉬면서 방향을 찾고 있어요"],
        "sample_question": "지금 회사를 옮겨도 될까요?",
    },
    "baby": {
        "id": "baby", "label": "임신·아기",
        "statuses": ["자연스럽게 기다리고 있어요", "시험관이나 인공수정을 준비해요", "지금 임신 중이에요", "언젠가 아이를 갖고 싶어요"],
        "sample_question": "아이 기운이 가장 강한 때는 언제인가요?",
    },
    "wealth": {
        "id": "wealth", "label": "재물·돈길",
        "statuses": ["직장에서 월급 받아요", "사업·가게를 해요", "프리랜서·부업 중이에요", "학생·취업 준비 중이에요"],
        "sample_question": "모으기 좋은 때가 궁금해요",
    },
    "relation": {
        "id": "relation", "label": "인연·귀인",
        "statuses": ["가족 사이가 고민이에요", "직장·동료 사이가 고민이에요", "친구 사이가 고민이에요", "모임·이웃 사이가 고민이에요"],
        "sample_question": "사람 사이의 내 결과 힘이 붙는 달이 궁금해요",
    },
}

# 문의 이메일 — 2026-12-22 fix58: 사이트(paljagyeol.com) 푸터·약관과 같은 주소로 전 화면 통일
CONTACT_EMAIL = "ehdxo9518@gmail.com"

# 노출 결제수단: 카드 + 카카오페이 + 토스페이 (3가지만). 네이버페이·휴대폰·가상계좌·계좌이체 없음.
PAY_METHODS = {
    "card": {
        "id": "card",
        "label": "카드",
        "portone": {"payMethod": "CARD"},
        "env_channel": "PORTONE_CHANNEL_KEY_CARD",
    },
    "kakaopay": {
        "id": "kakaopay",
        "label": "카카오페이",
        "portone": {"payMethod": "EASY_PAY", "easyPay": {"easyPayProvider": "KAKAOPAY"}},
        "env_channel": "PORTONE_CHANNEL_KEY_KAKAOPAY",
    },
    "tosspay": {
        "id": "tosspay",
        "label": "토스페이",
        "portone": {"payMethod": "EASY_PAY", "easyPay": {"easyPayProvider": "TOSSPAY"}},
        "env_channel": "PORTONE_CHANNEL_KEY_TOSSPAY",
    },
}
ALLOWED_PAY_METHODS = tuple(PAY_METHODS.keys())

# PortOne V2 결제 단건 조회 응답에서 허용하는 (method.type, easyPay.provider) 조합
VERIFIED_METHODS = {
    "card": [("PaymentMethodCard", None)],
    "kakaopay": [("PaymentMethodEasyPay", "KAKAOPAY")],
    "tosspay": [("PaymentMethodEasyPay", "TOSSPAY")],
}

ALLOWED_TOPICS = tuple(TOPICS.keys())


def env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def portone_mode() -> str:
    """mock(기본) | test | live.

    - mock: 로컬 내장 모의 PG. PortOne 계정 없이 전체 흐름을 검증.
    - test: PortOne 콘솔의 테스트 채널키 + V2 API Secret 사용.
    - live: 실 채널키 + 실결제. 테스트 채널 차단·서명 검증 필수.
    """
    m = env("PORTONE_MODE", "mock").lower()
    return m if m in ("mock", "test", "live") else "mock"


def public_config() -> dict:
    mode = portone_mode()
    return {
        "mode": mode,
        "currency": "KRW",
        "storeId": env("PORTONE_STORE_ID") or None,
        "channels": {k: (env(v["env_channel"]) or None) for k, v in PAY_METHODS.items()},
        "payMethods": [
            {"id": k, "label": v["label"], "portone": v["portone"]}
            for k, v in PAY_METHODS.items()
        ],
        "products": [
            {
                "id": p["id"], "name": p["name"], "price": p["price"], "kind": p["kind"],
                "topic": p.get("topic"), "questions": p["questions"], "description": p["description"],
                "deliverable": p["deliverable"], "pdfIncluded": p["deliverable"] == "pdf",
                "pages": p.get("pages_label"),
            }
            for p in PRODUCTS.values()
        ],
        "topics": [
            {"id": t["id"], "label": t["label"], "statuses": t["statuses"],
             "sampleQuestion": t["sample_question"]}
            for t in TOPICS.values()
        ],
        "paymentWindow": {
            "sdkUrl": "https://cdn.portone.io/v2/browser-sdk-develop.js",
        },
        "reportRetentionDays": report_retention_days(),
        "freeRegenerations": free_regenerations(),
        "refundSlaHours": refund_sla_hours(),
        "alertDelayHours": alert_delay_hours(),
        "autoRefundEnabled": auto_refund_enabled(),
    }


def report_retention_days() -> int:
    """재열람 링크·PDF(화면 데이터) 보관 기간(일). 0 = 무기한.

    2026-12-21 확정: 기본 30일. 기간이 지나면 링크 410 + 저장된 입력값·PDF 실제 삭제.
    """
    try:
        return max(0, int(env("REPORT_RETENTION_DAYS", "30") or "30"))
    except ValueError:
        return 30


def public_base_url() -> str:
    return env("PUBLIC_BASE_URL", "http://127.0.0.1:8787").rstrip("/")


def free_regenerations() -> int:
    """생일 오입력 등 입력 오류 시 무료 재생성 횟수 (정책: 1회)."""
    try:
        return max(0, int(env("FREE_REGENERATIONS", "1") or "1"))
    except ValueError:
        return 1


def regen_enabled() -> bool:
    """입력 오류 무료 재생성(1회) 허용 여부 — 2026-12-31 형준님 지시로 기본 끔(REGEN_ENABLED=0)."""
    return env("REGEN_ENABLED", "0").strip().lower() in ("1", "true", "yes", "on")


def refund_sla_hours() -> int:
    """PDF 생성 실패 시 전액 환불 기준 시간 (정책: 24시간)."""
    try:
        return max(1, int(env("REFUND_SLA_HOURS", "24") or "24"))
    except ValueError:
        return 24


def alert_delay_hours() -> int:
    """결제 후 '전달 지연·생성 실패' 운영자 알림 기준 시간 (기본 1시간).

    2026-12-23 형준님 지시로 24시간 → 1시간 단축. 자동 환불 기준(REFUND_SLA_HOURS=24)과
    별개로, 1시간이 지나도 결과물이 고객에게 가지 않았거나(생성 중·미발송) 생성 실패로
    남아 있으면 운영자 알림을 주문당 1회 보낸다.
    """
    try:
        return max(1, int(env("ALERT_DELAY_HOURS", "1") or "1"))
    except ValueError:
        return 1


def auto_refund_enabled() -> bool:
    """24시간 초과 미생성 주문 자동 취소·전액 환불 실행 스위치.

    돈이 움직이는 기능이라 기본 false. 형준님 승인 후 AUTO_REFUND_ENABLED=true 로 전환한다.
    false인 동안에도 초과 주문은 운영자 알림(로그/웹훅)과 slaAlertedAt 표시를 남긴다.
    """
    return env("AUTO_REFUND_ENABLED", "false").lower() in ("1", "true", "yes", "on")


HIGH_TIER_PRODUCT_IDS = ("topic_9900", "topic_19800")


def high_tier_autosend_allowed_topics() -> set:
    """2026-12-25: HOLD_HIGH_TIER_AUTOSEND=1 이어도 이 주제(쉼표 구분, 소문자)의 고가 상품은 자동 발송한다.
    예: ALLOW_HIGH_TIER_AUTOSEND_TOPICS=wealth → 재물만 자동 발송, 나머지 주제는 계속 pending_review 보류."""
    raw = env("ALLOW_HIGH_TIER_AUTOSEND_TOPICS", "")
    return {t.strip().lower() for t in str(raw or "").split(",") if t.strip()}


def hold_high_tier_autosend_topic(topic) -> bool:
    """주제별 고가 자동 발송 잠금. ALLOW_HIGH_TIER_AUTOSEND_TOPICS 에 든 주제만 잠금에서 뺀다."""
    if not hold_high_tier_autosend():
        return False
    return str(topic or "").strip().lower() not in high_tier_autosend_allowed_topics()


def hold_high_tier_autosend() -> bool:
    """9,900·19,800원 자동 메일 발송 일시 잠금 (2026-12-24).

    HOLD_HIGH_TIER_AUTOSEND=1 이면 결제·PDF 생성은 그대로 하고, 고가 상품(topic_9900·topic_19800)의
    자동 메일 발송만 email_status='pending_review'로 멈춘 뒤 운영자 알림을 남긴다.
    990원·2,990원 화면 상품(newyear_990·topic_990)은 영향이 없다. 0/false 로 되돌리면 다시 발송된다.
    """
    return env("HOLD_HIGH_TIER_AUTOSEND", "0").lower() in ("1", "true", "yes", "on")


def mock_checkout_ui_enabled() -> bool:
    """손님용 체크아웃 화면(/ , /checkout, /static/checkout.html) 노출 스위치.

    2026-12-22 fix58 — 기본 false(닫힘). 실제 PG가 열리기 전에는 손님이 '테스트 체크아웃 · 검증용'
    페이지에 링크·직접 주소로 닿지 못하게 404로 막는다. 로컬/e2e 테스트는 ENABLE_MOCK_CHECKOUT_UI=true 로 연다.
    """
    return env("ENABLE_MOCK_CHECKOUT_UI", "false").lower() in ("1", "true", "yes", "on")


def free_trial_enabled() -> bool:
    """카카오 로그인 990원 무료 맛보기 스위치 (2026-12-31).

    기본 false(꺼짐) — 배포 직후나 문제 생길 때 FREE_TRIAL_ENABLED=1 을 빼면
    GET /api/kakao/free-trial 이 {"state":"off"} 를 주고 화면에는 아무것도 안 보인다.
    켜면 카카오 회원번호 1인 1회 · 일일 상한 없음 · 쿠폰 없음.
    """
    return env("FREE_TRIAL_ENABLED", "0").lower() in ("1", "true", "yes", "on")


def coupon_20_enabled() -> bool:
    """카카오 로그인 20% 할인 쿠폰(KAKAO20) 스위치 (2026-12-31 v33).

    기본 false(꺼짐) — COUPON_20_ENABLED=0 이면 GET /api/kakao/coupon 이 {"state":"off"}.
    화면(v33)은 off 를 받으면 쿠폰 안내를 모두 지우고 정가로 판다.
    켜려면 환경변수 COUPON_20_ENABLED=1 (서비스 재시작 필요).
    """
    return env("COUPON_20_ENABLED", "0").lower() in ("1", "true", "yes", "on")


def free_trial_hash_pepper() -> str:
    """무료 1회 중복 수령 방지용 일방향 해시 키 (2026-12-31 P0).

    FREE_TRIAL_HASH_PEPPER(전용 비밀) → 없으면 서버의 다른 비밀값 순서로 파생한다.
    값은 로그·응답에 남기지 않는다.
    """
    return (env("FREE_TRIAL_HASH_PEPPER", "") or env("KAKAO_ADMIN_KEY", "")
            or env("LATPEED_WEBHOOK_SECRET", "") or env("SESSION_SECRET", "")
            or "paljagyeol-free-trial-hash-fallback-v1")


def free_trial_hash_ttl_days() -> int:
    """무료 1회 재수령 차단 표시(free_trial_hashes) 보관 기간(일) — 기본 365일(1년).

    2026-12-31 보완 (privacy_1231b 안내문 「1년 동안 남기고 지워요」와 일치):
    보관 기간이 지난 해시는 조회할 때 지우고(만료 → 더 이상 차단하지 않음),
    정리 루틴(run_maintenance)에서도 주기적으로 지운다(db.purge_expired_free_trial_hashes).
    FREE_TRIAL_HASH_TTL_DAYS 로 조정할 수 있고, 잘못된 값·0 이하는 기본 365일로 본다.
    """
    try:
        v = int(env("FREE_TRIAL_HASH_TTL_DAYS", "365") or "365")
    except ValueError:
        v = 365
    return v if v > 0 else 365


def operator_alert_webhook() -> str:
    """운영자 알림 웹훅 URL(선택). 비어 있으면 로그만 남긴다."""
    return env("OPERATOR_ALERT_WEBHOOK")


def maintenance_interval_seconds() -> int:
    """정리(만료 파기·24시간 자동환불·일일 백업) 주기 실행 간격(초). 기본 3600."""
    try:
        return max(1, int(env("MAINTENANCE_INTERVAL_SECONDS", "3600") or "3600"))
    except ValueError:
        return 3600


def backup_dir() -> pathlib.Path:
    return pathlib.Path(env("CHECKOUT_BACKUP_DIR", str(DATA_DIR / "backups"))).resolve()


def latpeed_webhook_secret() -> str:
    """래피드 웹훅 비밀 토큰(?secret=). 비어 있으면 웹훅 엔드포인트는 503으로 거절한다."""
    return env("LATPEED_WEBHOOK_SECRET")


def draft_ttl_hours() -> int:
    """풀이 번호(POST /api/drafts) 임시 보관 시간 — 기본 24시간(2026-12-23 fix84)."""
    try:
        return max(1, int(env("DRAFT_CODE_TTL_HOURS", "24") or "24"))
    except ValueError:
        return 24


def draft_max_body_bytes() -> int:
    """POST /api/drafts 요청 크기 제한(기본 8KB) — 큰 본문을 조기에 거절한다."""
    try:
        return max(512, int(env("DRAFT_MAX_BODY_BYTES", "8192") or "8192"))
    except ValueError:
        return 8192


def lookup_rate_limit_per_min() -> int:
    """풀이 번호 결과 조회(POST /api/latpeed/lookup · GET /api/latpeed/result) IP당 분당 한도.

    2026-12-23 fix92 — 8자리 번호 무작위 대입 방지(기본 60회/60초). done.html 은 생성 중 3초마다
    최대 20회 확인하므로 정상 이용은 넉넉히 통과한다.
    """
    try:
        return max(1, int(env("LOOKUP_RATE_LIMIT_PER_MIN", "60") or "60"))
    except ValueError:
        return 60


def email_provider() -> str:
    """resend | smtp | sink | auto | none (checkout.mailer.provider 와 같은 규칙)."""
    p = env("EMAIL_PROVIDER", "auto").lower()
    if p in ("resend", "smtp", "sink", "none"):
        return p
    if env("RESEND_API_KEY"):
        return "resend"
    if env("SMTP_HOST") and env("SMTP_USER"):
        return "smtp"
    if env("EMAIL_SINK_DIR"):
        return "sink"
    return "none"


def _list_env(name: str) -> set:
    raw = env(name, "").replace(",", " ").replace(";", " ").split()
    return {t.strip().lower() for t in raw if t.strip()}


def internal_review_block_order_ids() -> set:
    """내부 시험 주문 후기 차단 목록 (2027-01-01 · 형준님 #50826 승인).

    checkout-server.env `INTERNAL_REVIEW_BLOCK_ORDER_IDS` — 쉼표/공백 구분.
    DB 주문 id · payment_id · order_token · draft_code · order_token_hash(16자) 중 하나와 정확히 일치하면
    화면(app._review_ctx)과 POST /api/reviews 두 곳에서 같이 막는다(reviews_api.is_internal_review_blocked).
    비어 있으면 아무것도 막지 않는다.
    """
    return _list_env("INTERNAL_REVIEW_BLOCK_ORDER_IDS")


def internal_test_emails() -> set:
    """내부 시험 주문으로 볼 이메일 목록 (2027-01-01) — checkout-server.env `INTERNAL_TEST_EMAILS`.

    orders.email_to(또는 로그인 사용자 이메일)와 소문자로 정확히 일치하면 후기 팝업·POST 를 막는다.
    비어 있으면 아무것도 막지 않는다.
    """
    return _list_env("INTERNAL_TEST_EMAILS")
