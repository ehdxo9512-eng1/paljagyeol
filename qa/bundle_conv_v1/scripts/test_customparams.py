# -*- coding: utf-8 -*-
"""가짜 웹훅 4경우 단위 테스트 — customParams.draft 안전 로그 · 폴백 (임시 DB, 라이브 무변경).
실행: python3 scripts/test_customparams.py
"""
import os, sys, json, shutil, tempfile, logging, pathlib, hashlib

B = pathlib.Path('/workspace/work/paljagyeol/bundle-conv-v1-2026-12-27')
TMP = B / 'out' / 'test_cp'
if TMP.exists():
    shutil.rmtree(TMP)
TMP.mkdir(parents=True)
os.environ['CHECKOUT_DATA_DIR'] = str(TMP)
sys.path.insert(0, str(B / 'cs'))

from checkout import db, latpeed, config  # noqa

db.init_db()
print('temp db:', db.db_path(), '| latpeed md5', hashlib.md5((B / 'cs' / 'checkout' / 'latpeed.py').read_bytes()).hexdigest())

BASE_BODY = {
    'productId': 'topic_990', 'topic': 'love', 'name': '가상손님',
    'birth': {'y': 1994, 'm': 7, 'd': 21}, 'lunar': False, 'leap': False,
    'time': '09:10', 'unknownTime': False, 'city': '서울', 'gender': 'female',
    'babyStatus': None, 'statusLabel': '솔로·썸', 'worries': [],
}


def new_draft(tag):
    body = dict(BASE_BODY)
    payload = latpeed.parse_draft_input(body)
    r = db.create_draft(payload, 'topic_990')
    print('  draft', tag, '→', r['code'])
    return r['code']


def webhook(payment_id, code_in_form=None, custom=None, with_form=True, nested='payment'):
    payment = {'paymentId': payment_id, 'name': '가상', 'email': 'guest@example.com',
               'amount': 990, 'status': 'SUCCESS', 'method': 'NAVERPAY',
               'productName': '[팔자결] 핵심 한 장'}
    forms = []
    if with_form:
        forms = [{'question': '풀이 번호 (방금 자동 복사됐어요! 아래 빈칸을 꾹 눌러 붙여넣기 하세요)',
                  'answer': code_in_form if code_in_form is not None else ''}]
    if nested == 'payment':
        payment['forms'] = forms
        if custom is not None:
            payment['customParams'] = custom
        return {'type': 'NORMAL_PAYMENT', 'payment': payment}
    # 최상위 customParams 변형도 같은 결과인지(②-b)
    payload = {'type': 'NORMAL_PAYMENT', 'payment': payment, 'forms': forms}
    if custom is not None:
        payload['customParams'] = custom
    return payload


class Cap(logging.Handler):
    def __init__(self):
        super().__init__(); self.lines = []
    def emit(self, rec):
        self.lines.append(rec.getMessage())


cap = Cap()
lg = logging.getLogger('latpeed-webhook'); lg.addHandler(cap); lg.setLevel(logging.INFO)

results = []


def run_case(name, payload, expect_ok, expect_code=None, expect_err=None):
    raw = json.dumps(payload, ensure_ascii=False)
    cap.lines.clear()
    rec = {'case': name}
    try:
        res = latpeed.create_order_from_payload(payload, {}, raw)
        order = res['order']
        ev = db.list_events(order['order_token'])
        rec.update({'ok': True, 'created': res['created'], 'orderId': order['id'],
                    'draft_code': order['draft_code'], 'topic': order['topic'],
                    'amount': order['amount'], 'status_label': order['status_label'],
                    'product_id': order['product_id']})
        rcv = [e for e in ev if e['type'] == 'latpeed_webhook_received']
        if rcv:
            det = rcv[0]['detail'] or {}
            rawdet = json.dumps(det, ensure_ascii=False)
            rec['event_detail'] = {k: det.get(k) for k in ('hasCustomParams', 'hasDraftKey', 'draftCode', 'formsCount', 'amount', 'productId')}
            rec['event_detail_raw_keys'] = sorted(det.keys())
            rec['detail_has_code_or_pii'] = any(x and x in rawdet for x in (expect_code, '가상손님', 'guest@example.com', '가상'))
        rec['log_lines'] = list(cap.lines)
        rec['pass'] = bool(res['created'] and (expect_code is None or order['draft_code'] == expect_code))
    except latpeed.PermanentError as e:
        rec.update({'ok': False, 'error': e.code, 'http': e.http_status})
        rec['log_lines'] = list(cap.lines)
        rec['pass'] = (expect_err is None or e.code == expect_err) if expect_err != '__ANY__' else True
    except Exception as e:  # noqa
        rec.update({'ok': False, 'exception': f'{type(e).__name__}: {e}'[:300]})
        rec['log_lines'] = list(cap.lines)
        rec['pass'] = False
    results.append(rec)
    print(('PASS' if rec['pass'] else 'FAIL'), name, '|', {k: v for k, v in rec.items() if k not in ('log_lines', 'event_detail_raw_keys')})
    return rec


print('\n=== ① 번호만 있음 (손님이 적은 번호만 · customParams 없음)')
A = new_draft('A')
r1 = run_case('1_typed_only', webhook('PAY-1', code_in_form=A), True, expect_code=A)

print('\n=== ② draft만 있음 (forms 번호 칸 비어 있음 · customParams.draft)')
Bcode = new_draft('B')
r2 = run_case('2_custom_only', webhook('PAY-2', code_in_form='', custom={'draft': Bcode}), True, expect_code=Bcode)
B2 = new_draft('B2')
r2b = run_case('2b_custom_only_top_level', webhook('PAY-2B', with_form=False, custom={'draft': B2}, nested='top'), True, expect_code=B2)

print('\n=== ③ 둘이 다름 (손님이 적은 번호 우선 · customParams.draft는 안 씀)')
C = new_draft('C'); D = new_draft('D')
r3 = run_case('3_both_differ', webhook('PAY-3', code_in_form=C, custom={'draft': D}), True, expect_code=C)
d_row = db.get_draft(D)
print('   D 미사용 확인: used_at =', d_row['used_at'], '| C used_at =', db.get_draft(C)['used_at'] is not None)
r3['other_draft_still_unused'] = d_row['used_at'] is None
r3['pass'] = r3['pass'] and d_row['used_at'] is None

print('\n=== ③-보충: 손님이 적은 번호가 비었거나 틀렸을 때만 customParams.draft로')
E = new_draft('E'); F = new_draft('F'); G2 = new_draft('G')
r3c = run_case('3c_typed_blank_custom', webhook('PAY-3C', code_in_form='   ', custom={'draft': E}), True, expect_code=E)
r3d = run_case('3d_typed_wrong_custom', webhook('PAY-3D', code_in_form='ZZZZZZZZ', custom={'draft': F}), True, expect_code=F)
# 손님 번호가 이미 사용된 번호(used)면 틀린 것 → customParams.draft 로
pre = latpeed.create_order_from_payload(webhook('PAY-PRE', code_in_form=G2), {}, json.dumps(webhook('PAY-PRE', code_in_form=G2), ensure_ascii=False))
print('   G2 선사용(중복 방지용) → order', pre['order']['id'], 'draft', pre['order']['draft_code'])
G3 = new_draft('G3')
r3e = run_case('3e_typed_used_custom', webhook('PAY-3E', code_in_form=G2, custom={'draft': G3}), True, expect_code=G3)

print('\n=== ④ 둘 다 없음 (번호 칸 비고 customParams 없음)')
r4 = run_case('4a_labeled_blank_no_custom', webhook('PAY-4', code_in_form=''), False, expect_err='DRAFT_CODE_INVALID')
r4b = run_case('4b_no_form_no_custom', webhook('PAY-4B', with_form=False), False, expect_err='__ANY__')

print('\n=== ⑤ 숫자 아닌 customParams.draft (형식 오류) → 번호 없음과 같이 처리')
r5 = run_case('5_custom_bad_format', webhook('PAY-5', code_in_form='', custom={'draft': '!!'}), False, expect_err='DRAFT_CODE_INVALID')

print('\n=== ⑥ 금액 검증 유지 (customParams.draft 유효 · 금액 9,900 → PRODUCT_OR_AMOUNT_MISMATCH)')
H = new_draft('H')
w6 = webhook('PAY-6', code_in_form='', custom={'draft': H})
w6['payment']['amount'] = 9900
r6 = run_case('6_amount_mismatch', w6, False, expect_err='PRODUCT_OR_AMOUNT_MISMATCH')
print('   H 미사용 확인:', db.get_draft(H)['used_at'] is None)

summary = {'total': len(results), 'pass': sum(1 for r in results if r['pass']),
           'core4': [results[0]['pass'], results[1]['pass'], results[3]['pass'], r4['pass']],
           'results': results}
(B / 'out' / 'test_customparams.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
print('\n=== SUMMARY:', summary['pass'], '/', summary['total'], '| core 4:', summary['core4'])
