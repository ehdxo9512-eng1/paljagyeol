#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v33 `latpeed.patched_v33.py` 단위 테스트 (격리 · 라이브 무변경).

검증:
  A. 정가 4종 통과 · 20% 할인가 4종(792/2392/7920/15840) 통과 · legacy 990(신년) 유지
  B. 그 외 변조 금액 전부 거부 (price_matches · draft_price_matches · resolve_product_id · normalize · inspect_payload · _order_from_draft)
  C. 상품 교차 불일치 거부 (예: topic_990 상품에 2392)
  D. normalize(): 정가 4·할인가 4 → product_id·topic·amount(실제 결제액) 확인
  E. 792 + '2027 신년' 갈래 → 거부 (2,990원 신년 상품 바꿔치기 방지)
  F. 풀이 번호(draft) 경로: 할인가 4종 통과 + 변조 거부 + inspect_payload.amountMatches
"""
import copy
import json
import os
import pathlib
import sys
import tempfile
import uuid

HERE = pathlib.Path(__file__).resolve().parent
WD = HERE.parent
TMP = pathlib.Path(tempfile.mkdtemp(prefix="v33-latpeed-test-"))
os.environ.update({
    "CHECKOUT_DATA_DIR": str(TMP / "data"),
    "CHECKOUT_BACKUP_DIR": str(TMP / "backups"),
    "EMAIL_PROVIDER": "sink",
    "EMAIL_SINK_DIR": str(TMP / "sink"),
    "PORTONE_MODE": "mock",
})
sys.path.insert(0, str(WD / "server" / "isolated"))
from checkout import config, db, latpeed  # noqa: E402

db.init_db(TMP / "data" / "checkout.db")

R = []


def check(name, cond, detail=""):
    ok = bool(cond)
    R.append({"name": name, "ok": ok, "detail": str(detail)[:240]})
    print(("  PASS " if ok else "  FAIL ") + name + ((" — " + str(detail)[:140]) if detail else ""))
    return ok


REGULAR = {"newyear_990": 2990, "topic_990": 990, "topic_9900": 9900, "topic_19800": 19800}
COUPON = {"newyear_990": 2392, "topic_990": 792, "topic_9900": 7920, "topic_19800": 15840}

# ---------- 설문 페이로드 헬퍼 (기존 tests/test_latpeed_webhook.py 모양) ----------
TOPIC_Q = "원하는 갈래 선택 (연애 / 일·이직 / 임신·아기 / 재물 / 인연·귀인 / 2027 신년 중 택1)"
WORRY_Q = "지금 가장 궁금한 고민 한 줄 (선택 · 최대 120자 · 없으면 '없음'이라고 적어 주세요)"
EMAIL_Q = "결과 받을 이메일 주소"
DRAFT_Q = "1. 풀이 번호 (방금 자동 복사됐어요! 아래 빈칸을 꾹 눌러 붙여넣기 하세요)"


def base_forms(topic_answer, worry="제 인연은 언제쯤 나타나나요?", email="v33-test@example.com"):
    return [
        ("이름 또는 닉네임", "테스트손님"),
        ("생년월일 및 양력/음력·윤달 여부 (예: 1997년 9월 5일 양력, 음력 윤달 아님)", "1990년 3월 15일 양력"),
        ("태어난 시각 (모름이면 '모름'이라고 적어 주세요)", "오후 2시 30분"),
        ("출생 도시 (예: 서울)", "서울특별시"),
        ("성별", "남성"),
        (TOPIC_Q, topic_answer),
        (WORRY_Q, worry),
        (EMAIL_Q, email),
    ]


def make_payload(amount, entries, product_name=None, status="SUCCESS", email="tes***@example.com"):
    payment = {
        "name": "테*트", "email": email, "phoneNumber": "010****0000",
        "forms": [{"question": q, "answer": a} for q, a in entries],
        "agreements": [{"title": "제작 시작 및 파일 발송 이후 청약철회(환불) 제한에 동의합니다", "agreed": True}],
        "amount": amount, "status": status, "date": "2026-12-31T22:00:00+09:00", "method": "CARD",
        "paymentId": "ltpay-" + uuid.uuid4().hex[:16],
    }
    if product_name:
        payment["productName"] = product_name
    return {"type": "NORMAL_PAYMENT", "payment": payment}


def norm(payload):
    raw = json.dumps(payload, ensure_ascii=False)
    return latpeed.normalize(payload, {}, raw)


def expect_perm_error(fn, code="PRODUCT_OR_AMOUNT_MISMATCH"):
    try:
        fn()
    except latpeed.PermanentError as e:
        return e.code == code, e.code
    except Exception as e:  # noqa: BLE001
        return False, type(e).__name__
    return False, "NO_ERROR"


# ===========================================================================
print("\n== A. 정가 4 · 할인가 4 · legacy ==")
for pid in REGULAR:
    check(f"A price_matches 정가 {pid} {REGULAR[pid]}", latpeed.price_matches(pid, REGULAR[pid]))
for pid in COUPON:
    check(f"A price_matches 할인가 {pid} {COUPON[pid]}", latpeed.price_matches(pid, COUPON[pid]))
    check(f"A draft_price_matches 할인가 {pid} {COUPON[pid]}", latpeed.draft_price_matches(pid, COUPON[pid]))
    check(f"A draft_price_matches 정가 {pid} {REGULAR[pid]}", latpeed.draft_price_matches(pid, REGULAR[pid]))
check("A legacy newyear_990 990 유지(웹훅 경로)", latpeed.price_matches("newyear_990", 990))
check("A legacy 990 은 풀이번호 경로에서 제외", latpeed.draft_price_matches("newyear_990", 990) is False)
check("A 모르는 상품 id 거부", latpeed.price_matches("topic_unknown", 792) is False and latpeed.coupon_price_matches(None, 792) is False)

# ===========================================================================
print("\n== B. 변조 금액 전수 거부 ==")
tampered = set()
for amt in list(REGULAR.values()) + list(COUPON.values()):
    tampered.update([amt - 1, amt + 1, amt * 2, max(0, amt - 198), amt + 198])
tampered.update([-1, 0, 1, 2, 99, 100, 198, 396, 500, 790, 791, 793, 794, 989, 991, 1584, 2376, 2384, 2390, 2391, 2393,
                 2979, 2989, 2991, 2980, 7890, 7919, 7921, 7930, 9899, 9901, 15839, 15841, 15800, 19799, 19801, 999999])
tampered -= (set(REGULAR.values()) | set(COUPON.values()) | {990})
bad_leak = []
for amt in sorted(tampered):
    for pid in REGULAR:
        if latpeed.price_matches(pid, amt) or latpeed.draft_price_matches(pid, amt):
            bad_leak.append((pid, amt))
check(f"B price_matches/draft_price_matches 변조 금액 {len(tampered)}종 × 4상품 전부 False", not bad_leak, bad_leak[:10])

bad_resolve = []
for amt in sorted(tampered):
    got = latpeed.resolve_product_id(amt, [], {}, False)
    if got is not None:
        bad_resolve.append((amt, got))
check(f"B resolve_product_id 변조 금액 {len(tampered)}종 전부 None", not bad_resolve, bad_resolve[:10])

bad_norm = []
for amt in sorted(tampered):
    for topic_answer in ("연애", "2027 신년"):
        p = make_payload(amt, base_forms(topic_answer))
        ok, code = expect_perm_error(lambda: norm(p))
        if not ok:
            bad_norm.append((amt, topic_answer, code))
check(f"B normalize 변조 금액 {len(tampered)}종 × 갈래 2 전부 거부", not bad_norm, bad_norm[:10])

bad_inspect = []
for amt in sorted(tampered):
    p = make_payload(amt, base_forms("연애"))
    ok, code = expect_perm_error(lambda: latpeed.inspect_payload(p))
    if not ok:
        bad_inspect.append((amt, code))
check(f"B inspect_payload 변조 금액 {len(tampered)}종 전부 거부", not bad_inspect, bad_inspect[:10])

# ===========================================================================
print("\n== C. 상품 교차 불일치 ==")
cross_leak = []
for pid, amt in COUPON.items():
    for pid2 in REGULAR:
        if pid2 == pid:
            continue
        if latpeed.price_matches(pid2, amt) or latpeed.draft_price_matches(pid2, amt):
            cross_leak.append((pid2, amt))
check("C 할인가 4종 — 다른 상품 id 로는 전부 False", not cross_leak, cross_leak)

# ===========================================================================
print("\n== D. normalize 정가 4 · 할인가 4 ==")
cases = [
    ("topic_990", 990, "연애", "love", "topic_990"),
    ("topic_990", 792, "연애", "love", "topic_990"),
    ("newyear_990", 2990, "2027 신년", "newyear", "newyear_990"),
    ("newyear_990", 2392, "2027 신년", "newyear", "newyear_990"),
    ("newyear_990", 2392, "연애", "newyear", "newyear_990"),   # 신년 상품은 갈래 답과 무관하게 newyear
    ("topic_9900", 9900, "재물", "wealth", "topic_9900"),
    ("topic_9900", 7920, "재물", "wealth", "topic_9900"),
    ("topic_19800", 19800, "재물", "wealth", "topic_19800"),
    ("topic_19800", 15840, "재물", "wealth", "topic_19800"),
    ("topic_9900", 7920, "연애", "love", "topic_9900"),
    ("topic_19800", 15840, "인연·귀인", "relation", "topic_19800"),
]
for pid, amt, ans, topic, exp_pid in cases:
    p = make_payload(amt, base_forms(ans), product_name="[팔자결] 테스트 상품")
    try:
        o = norm(p)
        ok = (o["product_id"] == exp_pid and o["topic"] == topic and o["amount"] == amt and o["status"] == "paid")
        check(f"D normalize {amt}원·{ans} → {exp_pid}/{topic}/amount={amt}", ok,
              {"product_id": o["product_id"], "topic": o["topic"], "amount": o["amount"]})
    except Exception as e:  # noqa: BLE001
        check(f"D normalize {amt}원·{ans} → {exp_pid}", False, f"{type(e).__name__}: {e}")

# legacy 990 신년 유지
o = norm(make_payload(990, base_forms("2027 신년")))
check("D legacy 990 + 2027 신년 → newyear_990 · amount 990 유지", o["product_id"] == "newyear_990" and o["amount"] == 990,
      (o["product_id"], o["amount"]))

# ===========================================================================
print("\n== E. 792 + '2027 신년' 바꿔치기 방지 ==")
p = make_payload(792, base_forms("2027 신년"))
ok, code = expect_perm_error(lambda: norm(p), "TOPIC_NOT_SUPPORTED_FOR_PDF")
check("E normalize 792 + 2027 신년 → TOPIC_NOT_SUPPORTED_FOR_PDF", ok, code)
try:
    r = latpeed.inspect_payload(p)
    check("E inspect_payload 792 + 2027 신년 → 경고 TOPIC_NOT_SUPPORTED_FOR_PDF",
          "TOPIC_NOT_SUPPORTED_FOR_PDF" in (r.get("warnings") or []), r.get("warnings"))
except Exception as e:  # noqa: BLE001
    check("E inspect_payload 792 + 2027 신년 경고", False, e)
p = make_payload(7920, base_forms("2027 신년"))
ok, code = expect_perm_error(lambda: norm(p), "TOPIC_NOT_SUPPORTED_FOR_PDF")
check("E normalize 7920 + 2027 신년 → 거부(기존 규칙 유지)", ok, code)

# ===========================================================================
print("\n== F. 풀이 번호(draft) 경로 ==")
draft_bodies = {
    "topic_990": {"productId": "topic_990", "name": "테스트손님", "birth": {"y": 1990, "m": 3, "d": 15},
                  "lunar": False, "leap": False, "time": "14:30", "unknownTime": False, "city": "서울",
                  "gender": "male", "topic": "연애", "worries": ["제 인연은 언제쯤 나타나나요?"]},
    "newyear_990": {"productId": "newyear_990", "name": "테스트손님", "birth": {"y": 1990, "m": 3, "d": 15},
                    "lunar": False, "leap": False, "time": None, "unknownTime": True, "city": "서울",
                    "gender": "female", "topic": "newyear", "worries": []},
    "topic_9900": {"productId": "topic_9900", "name": "테스트손님", "birth": {"y": 1990, "m": 3, "d": 15},
                   "lunar": False, "leap": False, "time": "14:30", "unknownTime": False, "city": "서울",
                   "gender": "male", "topic": "wealth", "worries": ["부업을 시작해도 될까요"]},
    "topic_19800": {"productId": "topic_19800", "name": "테스트손님", "birth": {"y": 1990, "m": 3, "d": 15},
                    "lunar": False, "leap": False, "time": "14:30", "unknownTime": False, "city": "서울",
                    "gender": "male", "topic": "relation", "worries": ["가까워질 사람이 궁금해요"]},
}
drafts = {}
for pid, body in draft_bodies.items():
    dpl = latpeed.parse_draft_input(body)
    cr = db.create_draft(dpl, dpl["productId"], ttl_hours=24, sensitive_consent_at=None)
    drafts[pid] = cr["code"]

for pid in REGULAR:
    for label, amt in (("정가", REGULAR[pid]), ("할인가", COUPON[pid])):
        code8 = drafts[pid]
        p = make_payload(amt, [(DRAFT_Q, code8)], product_name="[팔자결] 무관한 상품명", email="v33-draft@example.com")
        try:
            o = norm(p)
            ok = (o["product_id"] == pid and o["amount"] == amt and o.get("draft_code") == code8)
            check(f"F draft {pid} {label} {amt}원 → 통과 · amount={amt}", ok,
                  {"product_id": o["product_id"], "amount": o["amount"], "draft_code": o.get("draft_code")})
        except Exception as e:  # noqa: BLE001
            check(f"F draft {pid} {label} {amt}원 → 통과", False, f"{type(e).__name__}: {e}")

# draft + 변조 금액 거부 + 교차 금액 거부
bad_draft = []
for pid in COUPON:
    for amt in (COUPON[pid] - 1, COUPON[pid] + 1, REGULAR[pid] - 1, REGULAR[pid] + 1, 0, 1, -792):
        p = make_payload(amt, [(DRAFT_Q, drafts[pid])])
        ok, code = expect_perm_error(lambda: norm(p))
        if not ok:
            bad_draft.append((pid, amt, code))
    for pid2 in COUPON:
        if pid2 == pid:
            continue
        p = make_payload(COUPON[pid2], [(DRAFT_Q, drafts[pid])])
        ok, code = expect_perm_error(lambda: norm(p))
        if not ok:
            bad_draft.append((pid, "cross", COUPON[pid2], code))
check("F draft 변조·교차 금액 전부 거부", not bad_draft, bad_draft[:8])

# inspect_payload (dry_run) — 풀이 번호 경로 amountMatches
for pid in COUPON:
    r_ok = latpeed.inspect_payload(make_payload(COUPON[pid], [(DRAFT_Q, drafts[pid])]))
    r_reg = latpeed.inspect_payload(make_payload(REGULAR[pid], [(DRAFT_Q, drafts[pid])]))
    r_bad = latpeed.inspect_payload(make_payload(COUPON[pid] - 1, [(DRAFT_Q, drafts[pid])]))
    check(f"F inspect_payload draft {pid}: 할인가 amountMatches True · 정가 True · 변조 False",
          r_ok.get("amountMatches") is True and r_reg.get("amountMatches") is True and r_bad.get("amountMatches") is False
          and r_ok.get("productId") == pid,
          (r_ok.get("amountMatches"), r_reg.get("amountMatches"), r_bad.get("amountMatches"), r_ok.get("productId")))

# _order_from_draft 에서 'topic_990' 초안 + 792는 newyear 로 못 바꿈 (초안 topic 이 newyear 인 경우 이미 차단)
d_ny = latpeed.parse_draft_input(draft_bodies["newyear_990"])
ok, code = expect_perm_error(lambda: latpeed._order_from_draft(
    d_ny, "ABCD2345", {"payment": {"amount": 792, "method": "CARD", "id": "x1"}}, {}, "{}",
    latpeed._payload_meta({"payment": {"amount": 792, "method": "CARD"}}),
    {"amount": 792, "method": "CARD", "id": "x1"}, 792, "NORMAL_PAYMENT"), "PRODUCT_OR_AMOUNT_MISMATCH")
check("F _order_from_draft 신년 초안 + 792 → PRODUCT_OR_AMOUNT_MISMATCH", ok, code)

# ===========================================================================
print("\n== G. 풀이 번호 소비 + 주문 저장(격리 DB) — 할인가 4종 ==")
for pid in COUPON:
    dpl = latpeed.parse_draft_input(draft_bodies[pid])
    cr = db.create_draft(dpl, dpl["productId"], ttl_hours=24, sensitive_consent_at=None)
    p = make_payload(COUPON[pid], [(DRAFT_Q, cr["code"])], product_name="[팔자결] 무관한 상품명",
                     email="v33-order@example.com")
    o = norm(p)
    for k in [k for k in list(o.keys()) if k.startswith("_")]:
        o.pop(k)
    now = db.now_iso()
    fields = dict(o, created_at=now, updated_at=now, paid_at=now)
    st, row = db.create_order_from_draft(cr["code"], fields)
    st2, _ = db.create_order_from_draft(cr["code"], dict(fields, order_token=fields["order_token"] + "-2"))
    check(f"G {pid}: 주문 생성 ok · orders.amount={COUPON[pid]} · product={pid} · 번호 재사용 차단",
          st == "ok" and row is not None and row["amount"] == COUPON[pid] and row["product_id"] == pid and st2 == "used",
          (st, row["amount"] if row else None, row["product_id"] if row else None, st2))

# ===========================================================================
passed = sum(1 for r in R if r["ok"])
failed = [r for r in R if not r["ok"]]
out = {"total": len(R), "passed": passed, "failed": len(failed), "verdict": "PASS" if not failed else "FAIL",
       "patched_md5": __import__("hashlib").md5((WD / "latpeed.patched_v33.py").read_bytes()).hexdigest(),
       "tampered_amounts_tested": len(tampered), "results": R}
art = WD / "tests" / "artifacts"
art.mkdir(parents=True, exist_ok=True)
(art / "latpeed_v33_test_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\n==== {out['verdict']} — {passed}/{len(R)} PASS ====")
sys.exit(0 if not failed else 1)
