# -*- coding: utf-8 -*-
"""bundle_conv_v1 — latpeed.py 사본 생성: customParams.draft 안전 로그 + 폴백.
라이브(base/latpeed.py 35052c46) → build/latpeed.py. 라이브 무변경."""
import hashlib, pathlib

B = pathlib.Path('/workspace/work/paljagyeol/bundle-conv-v1-2026-12-27')
src = (B / 'base' / 'latpeed.py').read_text(encoding='utf-8')
s = src

# 1) 헬퍼 추가 — find_draft_code 뒤
anchor = '''    for q, a in pairs:
        for tok in re.findall(r"[A-Za-z0-9]{8}", _s(a)):
            up = tok.upper()
            if _DRAFT_CODE_RE.match(up) and db.get_draft(up):
                return {"present": True, "value": up, "labeled": False}
    return {"present": False, "value": None, "labeled": False}
'''
assert s.count(anchor) == 1
helpers = anchor + '''

# ---------------------------------------------------------------------------
# 2026-12-27 bundle_conv_v1 — 래피드 customParams.draft (안전 로그 · 폴백)
#   · 기록하는 것은 hasCustomParams / hasDraftKey 두 불리언뿐. 원문·이름·메일·번호는 남기지 않는다.
#   · 손님이 적은 번호 우선. 비었거나(형식 오류) 틀렸을(없음·사용됨·만료) 때만 customParams.draft 로 찾는다.
#   · 상품·금액 검증은 _order_from_draft 그대로.
# ---------------------------------------------------------------------------
def _find_custom_params(obj, _depth=0):
    """페이로드 안(주로 payment)의 customParams 객체만 찾는다. 없으면 None."""
    if _depth > 6 or not isinstance(obj, dict):
        return None
    for key in ("customParams", "custom_params"):
        if key in obj:
            val = obj.get(key)
            if isinstance(val, str):
                try:
                    val = json.loads(val)
                except Exception:
                    val = None
            return val if isinstance(val, dict) else {}
    for key in ("payment", "data", "payload"):
        sub = obj.get(key)
        if isinstance(sub, dict):
            got = _find_custom_params(sub, _depth + 1)
            if got is not None:
                return got
    return None


def custom_draft_info(payload) -> dict:
    """customParams 존재 여부·draft 키 존재 여부(bool)와 정규화된 draft 번호만 돌려준다(원문 반환 없음)."""
    cp = _find_custom_params(payload) if isinstance(payload, dict) else None
    has_cp = cp is not None
    has_key = bool(has_cp and "draft" in cp)
    code = None
    if has_key:
        raw = cp.get("draft")
        if isinstance(raw, (str, int)) and not isinstance(raw, bool):
            code = normalize_draft_code(str(raw))
    return {"hasCustomParams": has_cp, "hasDraftKey": has_key, "code": code}


def resolve_draft_info(pairs, payload) -> dict:
    """손님이 적은 풀이 번호 우선. 비었거나 틀렸을 때만 customParams.draft 로 대체(둘이 다르면 손님 입력 우선)."""
    info = find_draft_code(pairs)
    cp = custom_draft_info(payload)
    meta = {"hasCustomParams": cp["hasCustomParams"], "hasDraftKey": cp["hasDraftKey"]}
    code = info.get("value")
    usable = False
    if info.get("present") and code:
        try:
            usable = _draft_status(db.get_draft(code)) == "ok"
        except Exception:
            usable = False
    if info.get("present") and usable:
        out = dict(info, source="typed")
    elif cp.get("code"):
        out = {"present": True, "value": cp["code"], "labeled": False, "source": "customParams"}
    else:
        out = dict(info, source=("typed" if info.get("present") else None))
    out.update(meta)
    return out
'''
s = s.replace(anchor, helpers, 1)

# 2) _normalize_draft — 결과에 _custom_draft 실어 보내기
old = '''    return _order_from_draft(d, code, payload, headers, raw, meta, payment, amount, ptype, forms_count,
                             consent_at=row.get("sensitive_consent_at"))
'''
assert s.count(old) == 1
new = '''    out = _order_from_draft(d, code, payload, headers, raw, meta, payment, amount, ptype, forms_count,
                            consent_at=row.get("sensitive_consent_at"))
    out["_custom_draft"] = {"hasCustomParams": bool(draft_info.get("hasCustomParams")),
                            "hasDraftKey": bool(draft_info.get("hasDraftKey"))}
    return out
'''
s = s.replace(old, new, 1)

# 3) inspect_payload(dry_run) — 같은 해석 + 불리언
old = '''    pairs = flatten_forms(payment.get("forms") or payload.get("forms") or [])
    draft_info = find_draft_code(pairs)
    if draft_info.get("present"):
        # dry_run: 번호를 소비하지 않고 상태만 알려 준다(개인정보 값 없음).
        code = draft_info.get("value")
        row = db.get_draft(code) if code else None
        st = _draft_status(row)
        out = {"draftCode": True, "draftStatus": st, "amount": amount, "formsCount": len(pairs)}
'''
assert s.count(old) == 1
new = '''    pairs = flatten_forms(payment.get("forms") or payload.get("forms") or [])
    draft_info = resolve_draft_info(pairs, payload)
    if draft_info.get("present"):
        # dry_run: 번호를 소비하지 않고 상태만 알려 준다(개인정보 값 없음).
        code = draft_info.get("value")
        row = db.get_draft(code) if code else None
        st = _draft_status(row)
        out = {"draftCode": True, "draftStatus": st, "amount": amount, "formsCount": len(pairs),
               "hasCustomParams": bool(draft_info.get("hasCustomParams")),
               "hasDraftKey": bool(draft_info.get("hasDraftKey"))}
'''
s = s.replace(old, new, 1)

old = '''        "warnings": warnings,
        "unknownQuestionLabels": fields.get("unknown_questions") or [],
    }


def normalize(payload: dict, headers: dict, raw: str) -> dict:'''
assert s.count(old) == 1
new = '''        "warnings": warnings,
        "unknownQuestionLabels": fields.get("unknown_questions") or [],
        "hasCustomParams": bool(draft_info.get("hasCustomParams")),
        "hasDraftKey": bool(draft_info.get("hasDraftKey")),
    }


def normalize(payload: dict, headers: dict, raw: str) -> dict:'''
s = s.replace(old, new, 1)

# 4) normalize() — resolve_draft_info + 불리언을 반환 dict 로
old = '''    pairs = flatten_forms(forms)
    # 2026-12-23 fix84 — 설문에 풀이 번호(8자리)가 들어왔으면 저장된 입력값으로 주문을 만든다.
    draft_info = find_draft_code(pairs)
    if draft_info.get("present"):
        return _normalize_draft(payload, headers, raw, meta, payment, draft_info, amount, ptype, len(pairs))
'''
assert s.count(old) == 1
new = '''    pairs = flatten_forms(forms)
    # 2026-12-23 fix84 — 설문에 풀이 번호(8자리)가 들어왔으면 저장된 입력값으로 주문을 만든다.
    # 2026-12-27 bundle_conv_v1 — 손님 입력이 비었거나 틀렸을 때만 customParams.draft 로 찾는다(둘이 다르면 손님 입력 우선).
    draft_info = resolve_draft_info(pairs, payload)
    custom_meta = {"hasCustomParams": bool(draft_info.get("hasCustomParams")),
                   "hasDraftKey": bool(draft_info.get("hasDraftKey"))}
    if draft_info.get("present"):
        return _normalize_draft(payload, headers, raw, meta, payment, draft_info, amount, ptype, len(pairs))
'''
s = s.replace(old, new, 1)

old = '''        "_warnings": warnings,
        "_forms_count": len(pairs),
        "_type": ptype,
        "_unknown_questions": fields.get("unknown_questions") or [],
    }
'''
assert s.count(old) == 1
new = '''        "_warnings": warnings,
        "_forms_count": len(pairs),
        "_type": ptype,
        "_unknown_questions": fields.get("unknown_questions") or [],
        "_custom_draft": custom_meta,
    }
'''
s = s.replace(old, new, 1)

# 5) create_order_from_payload — 요약 로그에 불리언 2개
old = '''    unknown_q = norm.pop("_unknown_questions")
    draft_code = norm.pop("_draft_code", None)
'''
assert s.count(old) == 1
new = '''    unknown_q = norm.pop("_unknown_questions")
    draft_code = norm.pop("_draft_code", None)
    custom_meta = norm.pop("_custom_draft", None) or {}
'''
s = s.replace(old, new, 1)

old = '''        db.add_event(token, "latpeed_webhook_received", {
            "type": ptype, "amount": fields["amount"], "productId": fields["product_id"],
            "payMethod": fields["requested_pay_method"], "formsCount": forms_count,
            "warnings": warnings, "emailProvided": bool(email),
            "unknownQuestionCount": len(unknown_q), "draftCode": bool(draft_code),
        })
'''
assert s.count(old) == 1
new = '''        _has_cp = bool(custom_meta.get("hasCustomParams"))
        _has_dk = bool(custom_meta.get("hasDraftKey"))
        db.add_event(token, "latpeed_webhook_received", {
            "type": ptype, "amount": fields["amount"], "productId": fields["product_id"],
            "payMethod": fields["requested_pay_method"], "formsCount": forms_count,
            "warnings": warnings, "emailProvided": bool(email),
            "unknownQuestionCount": len(unknown_q), "draftCode": bool(draft_code),
            "hasCustomParams": _has_cp, "hasDraftKey": _has_dk,
        })
        # 요약 로그(불리언 2개만 — 원문·이름·메일·번호 절대 기록 금지)
        logging.getLogger("latpeed-webhook").info(
            "[latpeed] webhook received: hasCustomParams=%s hasDraftKey=%s", _has_cp, _has_dk)
'''
s = s.replace(old, new, 1)

# 6) notify_unprocessable — 알림 extra에도 같은 불리언(개인정보 없음)
old = '''        extra = {"code": code, "httpStatus": http_status, "amount": amount,
                 "paymentHash": ph, "types": [p_type for p_type in [meta["type"]]]}
'''
assert s.count(old) == 1
new = '''        _cp = custom_draft_info(payload)
        extra = {"code": code, "httpStatus": http_status, "amount": amount,
                 "paymentHash": ph, "types": [p_type for p_type in [meta["type"]]],
                 "hasCustomParams": bool(_cp.get("hasCustomParams")),
                 "hasDraftKey": bool(_cp.get("hasDraftKey"))}
'''
s = s.replace(old, new, 1)

out = B / 'build' / 'latpeed.py'
out.write_text(s, encoding='utf-8')
print('base md5', hashlib.md5(src.encode()).hexdigest())
print('new  md5', hashlib.md5(s.encode()).hexdigest(), 'bytes', len(s.encode()), 'lines', s.count('\n') + 1)
print('left find_draft_code calls:', s.count('find_draft_code(pairs)'))
