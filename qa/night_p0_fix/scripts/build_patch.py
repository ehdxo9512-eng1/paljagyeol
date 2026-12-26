# -*- coding: utf-8 -*-
"""야간 통합 P0/P1 사본 패치 빌더 (라이브 무변경 · inputs → patched).

① index.html (기준 라이브 737d672d443228020aad9b1f5feb32ce)
   - pj_back_v1: 결과 상태에 스크롤 위치(sc) 저장 + openR/openNy 가 보던 자리로 스크롤 복원
   - 로그인 복귀 자동 복원 훅 window.__pjAutoRestore (mongsil_library.js handleLoginPending 이 호출)
   - #pjback 이 하단 탭바에 덮이지 않게 탭바 위로 올림(fitBar · bottom 여백 확보)
   - 상태 미선택/기타 미인식 → 결제 전 '지금 상황에 가까운 것을 하나만 골라 주세요' 창(#pjstat)
   - WQ.OUT help 정규식에 '없어지고 싶어요' 등 변형 추가 → 109 안내 즉시 노출
② mongsil_library.js (기준 라이브 9047f30f…)
   - #paydock 첫 등장 자동 로그인 시트 OFF (손님이 '보관함에 담기'·로그인 버튼을 누를 때만)
   - handleLoginPending: 로그인 성공·취소 모두 __pjAutoRestore() 호출 (묻지 않고 바로 복원)
③ latpeed.py (기준 qa/status_map v3 129b9999…)
   - baby v4 가드: 준비|안 돼|안 생|미루|무서워서 + 임신 중 없음 → '지금 임신 중이에요' 금지
   - POST /api/drafts 단계에서 기타 미인식 · baby 상태 미선택 → 422 + 안내 (DraftInputError http_status)
④ app.py: 변경 없음 (DraftInputError.http_status 를 그대로 _error(e.code,e.message,e.http_status) 로 반환)
"""
import hashlib
import pathlib
import shutil
import sys

W = pathlib.Path('/workspace/work/paljagyeol/night-p0-fix-v2-2026-12-26')
IN = W / 'inputs'
OUT = W / 'patched'
OUT.mkdir(parents=True, exist_ok=True)

BASE_V3 = pathlib.Path('/workspace/work/paljagyeol/status-map-v3-2026-12-26/patched/latpeed.py')


def md5(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def rep(s: str, old: str, new: str, n: int = 1, tag: str = '') -> str:
    c = s.count(old)
    if c != n:
        raise SystemExit(f'[{tag}] expected {n} match(es), got {c}')
    return s.replace(old, new, n)


# ============================================================================
# 1) latpeed.py v4
# ============================================================================
def build_latpeed():
    s = BASE_V3.read_text(encoding='utf-8')
    assert md5(s.encode('utf-8')) == '129b9999f6d557530f92feb6c896933c', 'v3 baseline md5 mismatch'

    s = rep(s,
        '''class DraftInputError(ValueError):
    """POST /api/drafts 입력 오류(400). message에는 개인정보를 넣지 않는다."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = 400
''',
        '''class DraftInputError(ValueError):
    """POST /api/drafts 입력 오류(기본 400 · 상태 미확인은 422). message에는 개인정보를 넣지 않는다."""

    def __init__(self, code: str, message: str, http_status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status
''', tag='DraftInputError')

    s = rep(s,
        '''_STATUS_HOLD_RULES = {
    "baby": [
        (r"유산|계류|사산|중단|잃|보냈", "BABY_STATUS_HOLD_LOSS"),
        (r"출산했|출산한\\s*지|애\\s*낳았", "BABY_STATUS_HOLD_BIRTH"),
    ],
}
''',
        '''_STATUS_HOLD_RULES = {
    "baby": [
        (r"유산|계류|사산|중단|잃|보냈", "BABY_STATUS_HOLD_LOSS"),
        (r"출산했|출산한\\s*지|애\\s*낳았", "BABY_STATUS_HOLD_BIRTH"),
    ],
}

# 2026-12-26 v4 (클로드 지적) — '준비|안 돼|안 생|미루|무서워서' 가 있고 '임신 중' 이 없으면
#   숫자+주·출산 같은 낱말 때문에 '지금 임신 중이에요' 책으로 보내지 않는다.
#   (「임신 준비 3주째예요」 · 「출산이 무서워서 미뤄요」 · 「임신이 안 돼요」)
#   · 다만 임신 중임이 분명한 표지(임신 중 · 임신 12주 · 임신 초기/후기 · 막달 · 만삭 · 태아 · 예정일 · 임신했)가
#     함께 있으면 가드하지 않는다(예: 「임신 20주인데 출산이 무서워요」 → 지금 임신 중이에요).
_STATUS_BABY_NOT_PREG = r"준비|안\\s*돼|안\\s*생|미루|무서워서"
_STATUS_BABY_PREG_CLEAR = r"임신\\s*중|임신\\s*\\d+\\s*주|임신\\s*(?:초기|후기)|막달|만삭|태아|예정일|임신했"

# 2026-12-26 v4 — 결제 전(POST /api/drafts) 상태 확인 안내(고객 문장·개인정보 없음)
_STATUS_PICK_MESSAGE = "지금 상황에 가까운 것을 하나만 골라 주세요."
_STATUS_PICK_ETC_MESSAGE = "지금 상황에 가까운 것을 하나만 골라 주세요. 직접 적어 주신 상황은 알아듣지 못했어요."
''', tag='v4 constants')

    s = rep(s,
        '''    if note is not None:
        for pat, label in _STATUS_ETC_RULES.get(topic, []):
            if re.search(pat, note):
                return label
        return None
''',
        '''    if note is not None:
        # v4: 임신 준비·미루·안 돼·무서워서 + 임신 중 표지 없음 → '지금 임신 중이에요' 규칙 건너뜀
        _baby_guard = (topic == "baby" and re.search(_STATUS_BABY_NOT_PREG, note)
                       and not re.search(_STATUS_BABY_PREG_CLEAR, note))
        for pat, label in _STATUS_ETC_RULES.get(topic, []):
            if re.search(pat, note):
                if _baby_guard and label == "지금 임신 중이에요":
                    continue
                return label
        return None
''', tag='v4 guard')

    s = rep(s,
        '''    if topic == "baby" and not baby_status:
        raise DraftInputError("BABY_STATUS_MISSING", "임신·아기 상황을 골라 주세요.")
''',
        '''    if topic == "baby" and not baby_status:
        # v4: 결제 전 확인 — 상태를 안 고르면 422 + 안내(임의 기본값 금지)
        raise DraftInputError("BABY_STATUS_MISSING", _STATUS_PICK_MESSAGE, http_status=422)
''', tag='baby missing 422')

    s = rep(s,
        '''    status_label_raw = _s(body.get("statusLabel") if "statusLabel" in body else body.get("status")) or None
    return {
''',
        '''    status_label_raw = _s(body.get("statusLabel") if "statusLabel" in body else body.get("status")) or None

    # 2026-12-26 v4 (클로드 지적) — 보류는 돈을 받기 전에. POST /api/drafts 단계에서
    #   '기타' 상태를 못 알아보거나 baby 상태가 비어 있으면 422 + 안내로 거른다(임의 기본값 금지).
    if topic == "baby":
        if _status_label_for("baby", baby_status) is None:
            _code = _status_hold_code("baby", baby_status) or "BABY_STATUS_UNRECOGNIZED"
            raise DraftInputError(
                _code,
                _STATUS_PICK_MESSAGE if _code.startswith("BABY_STATUS_HOLD_") else _STATUS_PICK_ETC_MESSAGE,
                http_status=422,
            )
    elif topic in ("love", "work", "wealth", "relation"):
        if not status_label_raw:
            if topic == "work":
                # work 는 웹훅 단계(_order_from_draft)에서 상태가 없으면 WORK_STATUS_MISSING 으로 보류된다.
                #   돈을 받기 전에 같은 이유로 미리 거른다.
                raise DraftInputError("WORK_STATUS_MISSING", _STATUS_PICK_MESSAGE, http_status=422)
        elif _status_label_for(topic, status_label_raw) is None:
            raise DraftInputError(
                _status_hold_code(topic, status_label_raw) or _STATUS_UNRECOGNIZED_CODE[topic],
                _STATUS_PICK_ETC_MESSAGE,
                http_status=422,
            )
    return {
''', tag='draft status validation')

    # 헤더 주석 v4 표시
    s = rep(s,
        '''#     · love: 헤어질까·헤어질지 → 연애 중이에요 · 이혼할까·이혼할지 → 기혼이에요 (아직 안 헤어진 분 · 이별 규칙보다 먼저)
# ---------------------------------------------------------------------------
''',
        '''#     · love: 헤어질까·헤어질지 → 연애 중이에요 · 이혼할까·이혼할지 → 기혼이에요 (아직 안 헤어진 분 · 이별 규칙보다 먼저)
#   2026-12-26 v4 (클로드 지적) —
#     · baby: '준비|안 돼|안 생|미루|무서워서' + '임신 중' 표지 없음 → '지금 임신 중이에요' 규칙 건너뜀
#     · POST /api/drafts: 기타 미인식 · baby 상태 미선택/미인식 → 422 + '지금 상황에 가까운 것을 하나만 골라 주세요'
# ---------------------------------------------------------------------------
''', tag='v4 header comment')

    (OUT / 'latpeed.py').write_text(s, encoding='utf-8')
    print('patched/latpeed.py', md5(s.encode('utf-8')), len(s))


# ============================================================================
# 2) mongsil_library.js
# ============================================================================
def build_mongsil():
    s = (IN / 'live_mongsil_library.js').read_text(encoding='utf-8')
    assert md5(s.encode('utf-8')) == '9047f30fa413b55fcc741341658e576f', 'live mongsil md5 mismatch'

    s = rep(s,
        '''        var po = new MutationObserver(function () {
          if (pd.classList.contains('on') && !state.me && !state.paySheetShown && sheetCooldownOver()) {
            state.paySheetShown = true;
            openSheet('pay');
          }
        });
''',
        '''        var po = new MutationObserver(function () {
          /* 2026-12-26 night P0: 결제 막대 첫 등장 시 로그인 시트 자동 오픈 OFF
             — 결제는 로그인 없이 되므로 손님이 '보관함에 담기'·로그인 버튼을 직접 누를 때만 연다 */
          if (pd.classList.contains('on') && !state.me && !state.paySheetShown) {
            state.paySheetShown = true;
          }
        });
''', tag='paydock auto sheet off')

    s = rep(s,
        '''  function handleLoginPending() {
    try {
      if (sessionStorage.getItem('pj_login_pending') === '1') {
        sessionStorage.removeItem('pj_login_pending');
        if (state.me) toast('카카오로 로그인했어요 · ' + (state.me.nickname || '') + '님');
      }
    } catch (e) { }
    return Promise.resolve();
  }
''',
        '''  function handleLoginPending() {
    var pending = false;
    try {
      if (sessionStorage.getItem('pj_login_pending') === '1') {
        sessionStorage.removeItem('pj_login_pending');
        pending = true;
      }
    } catch (e) { }
    if (pending) {
      if (state.me) toast('카카오로 로그인했어요 · ' + (state.me.nickname || '') + '님');
      else toast('로그인하지 않아도 보던 풀이는 그대로 볼 수 있어요.');
      /* 2026-12-26 night P0: 로그인 복귀(성공·취소·뒤로 가기 모두) → 묻지 않고 보던 결과를 바로 펴고 보던 자리로 */
      try { if (typeof window.__pjAutoRestore === 'function') window.__pjAutoRestore(); } catch (e) { }
    }
    return Promise.resolve(!!state.me);
  }
''', tag='handleLoginPending auto restore')

    s = rep(s,
        '''    refreshMe().then(function (me) {
      renderWho();
      if (!me) { ensureSaveProfileCheckbox(); renderMy(); renderLibrary(); return; }
      return handleLoginPending()
''',
        '''    refreshMe().then(function (me) {
      renderWho();
      if (!me) {
        handleLoginPending();   /* 2026-12-26 night P0: 로그인 취소·뒤로 가기 복귀도 보던 결과를 바로 복원 */
        ensureSaveProfileCheckbox(); renderMy(); renderLibrary(); return;
      }
      return handleLoginPending()
''', tag='boot handleLoginPending for cancel')

    (OUT / 'mongsil_library.js').write_text(s, encoding='utf-8')
    print('patched/mongsil_library.js', md5(s.encode('utf-8')), len(s))


# ============================================================================
# 3) index.html
# ============================================================================
STATUS_PICK_BLOCK = r'''<!-- 2026-12-26 night P0/P1: 결제 전 상태 확인 창 — 임신 상태 미선택 · '기타' 미인식이면 결제를 막고 선택 후 바로 이어 간다 (임의 기본값 금지) -->
<style>
#pjstat{position:fixed;inset:0;z-index:9995;display:flex;align-items:center;justify-content:center;padding:16px;background:#05080fd9}
#pjstat[hidden]{display:none}
#pjstat>div{width:100%;max-width:400px;max-height:86dvh;overflow-y:auto;padding:24px 18px 18px;border:1px solid #f4cd8866;border-radius:20px;background:#121a35;color:#fff;box-shadow:0 20px 60px #000c}
#pjstat h2{margin:0 0 8px;font:700 20px/1.4 Hahmlet,serif;text-align:center;word-break:keep-all}
#pjstat .st-sub{margin:0 0 14px;font-size:14px;line-height:1.55;color:#e6d9d0;text-align:center;word-break:keep-all}
#pjstat .st-opts{display:flex;flex-direction:column;gap:8px}
#pjstat .st-opt{min-height:48px;padding:10px 14px;border:1px solid #f4cd8855;border-radius:12px;background:#ffffff0a;color:#f7ece4;font:inherit;font-size:15.5px;font-weight:600;text-align:left;cursor:pointer}
#pjstat .st-opt[aria-pressed="true"]{border-color:#f4cd88;background:#f4cd8822;color:#f4cd88}
#pjstat .st-etc{display:flex;gap:8px;margin-top:8px}
#pjstat .st-etc[hidden]{display:none}
#pjstat .st-etc input{flex:1;min-width:0;min-height:48px;padding:0 12px;border:1px solid #f4cd8866;border-radius:12px;background:#0b1024;color:#fffaf2;font:inherit;font-size:16px}
#pjstat .st-err{min-height:18px;margin:10px 0 0;font-size:13.5px;line-height:1.5;color:#ffc9bb;word-break:keep-all}
#pjstat .st-go{display:block;width:100%;min-height:50px;margin-top:12px;border:0;border-radius:14px;font:inherit;font-size:16px;font-weight:700;cursor:pointer;background:linear-gradient(180deg,#f7d99b,#e9b96a);color:#1a1408}
#pjstat .st-go:disabled{background:#2a3152;color:#a8a2ab;cursor:default}
#pjstat .st-go[hidden]{display:none}
#pjstat .st-x{margin-top:8px;width:100%;min-height:44px;border:0;background:transparent;color:#cbbbb1;font:inherit;font-size:15px;cursor:pointer}
#pjstat .st-opt:focus-visible,#pjstat .st-go:focus-visible,#pjstat .st-x:focus-visible{outline:2px solid #fff;outline-offset:2px}
</style>
<div id="pjstat" hidden role="dialog" aria-modal="true" aria-labelledby="pjsT">
 <div>
  <h2 id="pjsT">지금 상황에 가까운 것을<br>하나만 골라 주세요</h2>
  <p class="st-sub" id="pjsSub">고르면 바로 이어서 진행할게요.</p>
  <div class="st-opts" id="pjsOpts" role="group" aria-label="지금 상황 선택"></div>
  <div class="st-etc" id="pjsEtc" hidden><input id="pjsEtcIn" maxlength="60" autocomplete="off" aria-label="지금 상황 직접 적기" placeholder="한 줄로 적어 주세요"></div>
  <p class="st-err" id="pjsErr" role="status" aria-live="polite"></p>
  <button type="button" class="st-go" id="pjsGo" disabled hidden>이대로 계속하기</button>
  <button type="button" class="st-x" id="pjsClose">닫기</button>
 </div>
</div>
<script>
/* 2026-12-26 night P0/P1 — #buy 클릭을 window 캡처 단계에서 먼저 받아(동의 창보다 먼저)
   상태가 비어 있거나 '기타' 문장을 알아듣지 못하면 결제 전에 상태 선택 창을 띄운다. */
(function(){
 var $=function(i){return document.getElementById(i)};
 var EL=$("pjstat"); if(!EL) return;
 var OPTS=$("pjsOpts"),ETC=$("pjsEtc"),ETCI=$("pjsEtcIn"),ERR=$("pjsErr"),GO=$("pjsGo"),X=$("pjsClose");
 var cb=null,curTopic="",curOpts=[],pickKey="";
 /* QST(상황 칩)는 index.html 안쪽 스코프라 여기에 같은 목록(QST[topic].st 사본)을 둔다 */
 var PJ_ST_OPTS={
  love:[{k:"solo",t:"솔로·썸",i:0},{k:"date",t:"연애 중",i:2},{k:"back",t:"이별·재회",i:3},{k:"wed",t:"결혼 앞",i:4},{k:"married",t:"기혼",i:7},{k:"etc",t:"기타(직접 적기)",i:6}],
  work:[{k:"prep",t:"취업 준비",i:0},{k:"move",t:"재직·이직",i:1},{k:"free",t:"창작·프리랜서",i:5},{k:"student",t:"학생",i:8},{k:"biz",t:"사업",i:8},{k:"rest",t:"쉬는 중",i:8},{k:"etc",t:"기타(직접 적기)",i:7}],
  baby:[{k:"wait",t:"자연 기다림",i:0},{k:"ivf",t:"시험관·시술",i:1},{k:"preg",t:"임신 중",i:3},{k:"etc",t:"기타(직접 적기)",i:9}],
  wealth:[{k:"salary",t:"직장에서 월급 받아요",i:0},{k:"side",t:"월급에 부업도 해요",i:2},{k:"biz",t:"내 일을 해요(사업·프리랜서)",i:1},{k:"asset",t:"연금·임대·투자로 들어와요",i:4},{k:"leave",t:"휴직 중이에요",i:3},{k:"rest",t:"지금은 쉬고 있어요·구직 중이에요",i:4},{k:"etc",t:"기타(직접 적기)",i:4}],
  relation:[{k:"family",t:"가족 사이가 고민이에요",i:0},{k:"work",t:"직장·동료 사이가 고민이에요",i:1},{k:"friend",t:"친구 사이가 고민이에요",i:2},{k:"group",t:"모임·이웃 사이가 고민이에요",i:3},{k:"etc",t:"기타(직접 적기)",i:4}]
 };
 /* 서버 latpeed.py v4 _STATUS_ETC_RULES 와 같은 규칙(알아듣기 여부만 판정) */
 var R={
  love:[
   {re:/이별|재회|전\s*남친|전\s*여친|전남친|전여친|다시\s*만|돌아오|끝난\s*인연|놓친\s*인연|헤어졌|이혼했/},
   {re:/이혼할까|이혼할지/},
   {re:/(?:남편|아내|와이프|신랑|부부|시댁|처가|기혼|유부|결혼\s*(?:한|했)).*(?:헤어질까|헤어질지)|(?:헤어질까|헤어질지).*(?:남편|아내|와이프|신랑|부부|시댁|처가|기혼|유부|결혼\s*(?:한|했))/},
   {re:/헤어질까|헤어질지/},
   {re:/이혼|헤어|이별|재회|전\s*남친|전\s*여친|전남친|전여친|다시\s*만|돌아오|끝난\s*인연|놓친\s*인연/},
   {re:/결혼[을은이도]?\s*(?:앞|준비|날짜|할|해요|하려|할까|예정|언제|생각|계획|식|약속)|곧\s*결혼|프러포즈|상견례|예식|웨딩|신혼\s*집/},
   {re:/부부|남편|아내|와이프|신랑|시댁|처가|시아버지|장모|결혼\s*생활|기혼|유부|신혼|결혼\s*(?:한|했)|아이\s*(?:아빠|엄마)/},
   {re:/연애|사귀|남친|여친|애인|연인|만났|만나는|만나고\s*있|권태기|연락이\s*뜸/},
   {re:/썸|짝사랑|고백|소개팅|마음이\s*있|호감/}
  ],
  work:[
   {re:/시험|자격|공무원/},
   {re:/창작|프리랜서|사업|가게|창업|내\s*일|자영업|스토어|블로그/},
   {re:/쉬는\s*중|쉬고|쉬었|휴직|공백|백수|경력\s*단절/},
   {re:/재직|이직|승진|연봉|협상|퇴사|사직|직장|계약직|전환|직무|바꿔|바꿀|옮기|그만두|늦지|늦을까|다른\s*일/},
   {re:/취업|구직|준비|학생|신입|졸업|지원|면접|합격/}
  ],
  baby:[
   {re:/시험관|인공수정|배아|이식|시술|난임|주사/},
   {re:/\d+\s*주|임신\s*중|임신\s*\d|임신\s*초기|임신\s*후기|임신했|막달|만삭|출산|태아|예정일/,preg:true},
   {re:/첫째|둘째|터울|형제|자매|배란/},
   {re:/자연|기다/},
   {re:/갖고\s*싶|갖고싶|언젠가|계획|생각\s*중|준비/}
  ],
  wealth:[
   {re:/부업|투잡|N잡|알바|프리랜서|부수입|겸업/},
   {re:/사업|가게|창업|동업|자영업|매장|카페|스토어|쇼핑몰/},
   {re:/휴직/},
   {re:/학생|취업|구직|쉬고|쉬는|백수|공백/}
  ],
  relation:[
   {re:/가족|부모|어머니|아버지|엄마|아빠|시댁|처가|형제|자매|남편|아내|자식|아이/},
   {re:/직장|동료|상사|팀장|회사|거래처|고객/},
   {re:/친구|절친|동창/},
   {re:/모임|이웃|동호회|선배|후배/}
  ]
 };
 function stEtcText(t){return String(t||"").replace(/^기타(?:\(직접 적기\)|\(직접적기\)|,\s*직접 적을게요)?/,"").replace(/^[\s·:.\-\/,]+/,"").trim()}
 function stKnown(topic,raw){
  var t=String(raw==null?"":raw).trim(); if(!t) return false;
  var st=PJ_ST_OPTS[topic]||[];
  for(var i=0;i<st.length;i++){ if(st[i].k!=="etc"&&st[i].t===t) return true; }
  var note;
  if(t.indexOf("기타")===0){ note=stEtcText(t); if(!note) return false; }
  else if(topic==="baby"){ note=t; }
  else { return false; }
  if(topic==="baby"){
   if(/유산|계류|사산|중단|잃|보냈/.test(note)) return false;
   if(/출산했|출산한\s*지|애\s*낳았/.test(note)) return false;
  }
  var rules=R[topic]||[];
  var guard=(topic==="baby")&&/준비|안\s*돼|안\s*생|미루|무서워서/.test(note)&&!/임신\s*중|임신\s*\d+\s*주|임신\s*(?:초기|후기)|막달|만삭|태아|예정일|임신했/.test(note);
  for(var j=0;j<rules.length;j++){
   if(rules[j].re.test(note)){
    if(guard&&rules[j].preg) continue;
    return true;
   }
  }
  return false;
 }
 /* 2026-12-26 night v2 (클로드 22:52) — 유산/출산으로 마음 아픈 분께는 '알아듣지 못했어요' 대신 이 경우만 전용 위로 안내 */
 var HOLD_MSG={
  LOSS:"힘든 일을 겪으셨군요. 지금은 풀이보다 쉬는 시간이 먼저일 수 있어요. 그래도 보고 싶으시면 가장 가까운 것을 골라 주세요.",
  BIRTH:"아기를 만나셨군요. 지금 책은 임신을 준비하거나 임신 중인 분께 맞춘 글이에요."
 };
 function stHold(topic,note){
  if(topic!=="baby") return "";
  var t=String(note==null?"":note);
  if(/유산|계류|사산|중단|잃|보냈/.test(t)) return "LOSS";
  if(/출산했|출산한\s*지|애\s*낳았/.test(t)) return "BIRTH";
  return "";
 }
 function holdMsg(topic,note){var h=stHold(topic,note);return h?HOLD_MSG[h]:"";}
 function needsPick(){
  var S=window.__pjState||{},topic=S.topic||"";
  if(!topic||!PJ_ST_OPTS[topic]) return false;
  var stk=S.stk||"",stl=S.stl||"",etc=String(S.etc||"").trim();
  if(topic==="baby"){
   if(stk==="etc"&&etc) return !stKnown("baby",etc);
   if(!stl) return true;
   return !stKnown("baby",stl);
  }
  if(topic==="work"&&!stk&&!stl) return true;
  if(stk==="etc"){ var tx=etc||stEtcText(stl); return !stKnown(topic,tx); }
  return false;
 }
 function applyPick(o,etcText){
  var S=window.__pjState=window.__pjState||{};
  var stl=o.k==="etc"?("기타 · "+(etcText||"")):o.t;
  try{
   var P=window.__pj;
   var je=P&&P.je?P.je():null;
   if(je){je.s=1;je.stk=o.k;je.stl=stl;je.sti=o.i;if(o.k==="etc")je.etc=(etcText||"");}
  }catch(e){}
  S.stk=o.k;S.stl=stl;S.sti=o.i;if(o.k==="etc")S.etc=(etcText||"");else S.etc="";
  var sta=$("sta"); if(sta) sta.value=String(o.i);
  [].forEach.call(document.querySelectorAll("#xa .hopt"),function(b){b.setAttribute("aria-pressed",b.dataset.k===o.k?"true":"false")});
  var xw=$("xetcwrap"); if(xw) xw.hidden=o.k!=="etc";
  var xe=$("xetc"); if(xe&&o.k==="etc") xe.value=etcText||"";
  var qb=$("qbaby"); if(qb) qb.hidden=!(S.topic==="baby"&&o.k==="preg");
 }
 function cont(){ var f=cb; EL.hidden=true; cb=null; if(typeof f==="function"){ setTimeout(function(){try{f()}catch(e){}},30); } }
 function render(topic){
  curTopic=topic; curOpts=(PJ_ST_OPTS[topic]||[]); OPTS.textContent="";
  curOpts.forEach(function(o){
   var b=document.createElement("button"); b.type="button"; b.className="st-opt"; b.dataset.k=o.k; b.textContent=o.t; b.setAttribute("aria-pressed","false");
   b.onclick=function(){
    ERR.textContent="";
    if(o.k!=="etc"){
     [].forEach.call(OPTS.children,function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});
     applyPick(o,""); cont(); return;
    }
    pickKey="etc";
    [].forEach.call(OPTS.children,function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});
    ETC.hidden=false; GO.hidden=false; GO.disabled=!ETCI.value.trim(); var hv=holdMsg(curTopic,ETCI.value); if(hv) ERR.textContent=hv; try{ETCI.focus({preventScroll:true})}catch(e){}
   };
   OPTS.appendChild(b);
  });
 }
 function open(callback){
  var S=window.__pjState||{},topic=S.topic||"";
  if(!topic||!PJ_ST_OPTS[topic]) return false;
  cb=callback||null; pickKey=""; ERR.textContent=""; ETC.hidden=true; GO.disabled=true; GO.hidden=true;
  ETCI.value=String(S.etc||"").trim();
  render(topic); EL.hidden=false;
  var ht=ETCI.value||(S.stk==="etc"?stEtcText(S.stl||""):""); var hv=holdMsg(topic,ht); if(hv) ERR.textContent=hv;
  var first=OPTS.querySelector("button");
  if(first){try{first.focus({preventScroll:true})}catch(e){}}
  return true;
 }
 GO.onclick=function(){
  if(pickKey!=="etc") return;
  var v=ETCI.value.trim();
  if(!v){ ERR.textContent="지금 상황을 한 줄로 적어 주세요."; return; }
  if(!stKnown(curTopic,v)){ var hv=holdMsg(curTopic,v); ERR.textContent=hv||"이 문장은 지금 상황으로 알아듣지 못했어요. 위에서 가까운 것을 하나 골라 주세요."; return; }
  var o=curOpts.filter(function(x){return x.k==="etc"})[0]||{k:"etc",t:"기타(직접 적기)",i:4};
  applyPick(o,v); cont();
 };
 ETCI.oninput=function(){ if(pickKey==="etc"){ GO.disabled=!ETCI.value.trim(); var hv=holdMsg(curTopic,ETCI.value); ERR.textContent=hv||""; } };
 X.onclick=function(){ EL.hidden=true; cb=null; };
 EL.addEventListener("keydown",function(e){ if(e.key==="Escape"){ EL.hidden=true; cb=null; } });
 window.__pjStatusPick=open;
 window.__pjStatusNeedsPick=needsPick;
 /* #buy 클릭을 window 캡처에서 먼저 받는다 — 아래 pjcons(동의 창)보다 먼저 등록되어야 한다 */
 window.addEventListener("click",function(e){
  var t=e.target&&e.target.closest?e.target.closest("#buy"):null;
  if(!t||t.disabled) return;
  window.__pjLastBuy=t;
  if(!needsPick()) return;
  e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
  open(function(){ var b=window.__pjLastBuy; if(b&&b.isConnected) b.click(); });
 },true);
})();
</script>
'''

PBACK_CSS_OLD = '#pjback{margin:0 0 14px;padding:13px 14px;border:1px solid #f4cd8873;border-radius:14px;background:#f4cd8814;text-align:left}'
PBACK_CSS_NEW = '#pjback{margin:0 0 14px;padding:13px 14px;border:1px solid #f4cd8873;border-radius:14px;background:#f4cd8814;text-align:left}\n/* 2026-12-26 night P0: 하단 탭바에 이어보기 상자가 덮이면 JS(fitBar)가 그만큼 페이지를 살짝 내려 상자를 탭바 위로 올린다(탭바와 8px 여백) */\n#pjback.tbfit{position:relative;z-index:61}'


def build_index():
    s = (IN / 'live_index.html').read_text(encoding='utf-8')
    assert md5(s.encode('utf-8')) == 'c1bfa640253beadd9ee6ef7092dad840', 'live index md5 mismatch'

    # (1) WQ.OUT help — 클로드 22:52 `crisis_regex.txt` 그대로 교체 (사이트 = answer.js 와 같은 식)
    crisis = (IN / 'crisis_regex.txt').read_text(encoding='utf-8').strip()
    assert crisis.startswith('/') and crisis.endswith('/') and '\n' not in crisis, 'crisis_regex.txt 형식'
    s = rep(s,
        "['help',/죽고\\s*싶|자살|자해|살기\\s*싫|사라지고\\s*싶|목숨|생을\\s*마감/,",
        "['help'," + crisis + ",",
        tag='WQ help regex -> crisis_regex.txt')

    # (2) #pjback CSS
    s = rep(s, PBACK_CSS_OLD, PBACK_CSS_NEW, tag='pjback css')

    # (3) pj_back_v1: 결과 저장에 스크롤 위치(sc) 추가
    s = rep(s,
        '''  if(shown($("result"))&&T[P.g()]&&$("sta").value!==""){
   var s={v:grab(),je:plain(P.je()),pb:plain(window.__prevBirth),ps:plain(window.__pjState)},g=P.g(),k=g+JSON.stringify(s);
   if(k!==last){last=k;delete o.r[g];o.r[g]=s;o.d=null;save(o)}
   return}''',
        '''  if(shown($("result"))&&T[P.g()]&&$("sta").value!==""){
   var s={v:grab(),je:plain(P.je()),pb:plain(window.__prevBirth),ps:plain(window.__pjState),sc:Math.round(scrollY||0)},g=P.g(),k=g+JSON.stringify(s);
   if(k!==last){last=k;delete o.r[g];o.r[g]=s;o.d=null;save(o)}
   return}''', tag='tick save scroll')

    s = rep(s,
        '''  if(shown($("nyRes"))&&shown($("ov"))){
   var c=document.querySelector('#nyCal [aria-pressed="true"]'),y={cal:c?c.dataset.v:"sol",y:$("nyY").value,m:$("nyM").value,d:$("nyD").value,t:$("nyTi").value,u:$("nyU").checked,l:$("nyLeap").checked},h="ny"+JSON.stringify(y);
   if(h!==last){last=h;delete o.r.ny;o.r.ny=y;save(o)}
   return}''',
        '''  if(shown($("nyRes"))&&shown($("ov"))){
   var c=document.querySelector('#nyCal [aria-pressed="true"]'),y={cal:c?c.dataset.v:"sol",y:$("nyY").value,m:$("nyM").value,d:$("nyD").value,t:$("nyTi").value,u:$("nyU").checked,l:$("nyLeap").checked,sc:Math.round((($("ovBody")||{}).scrollTop)||0)},h="ny"+JSON.stringify(y);
   if(h!==last){last=h;delete o.r.ny;o.r.ny=y;save(o)}
   return}''', tag='tick ny scroll')

    # (4) openNy / openR 스크롤 복원 + __pjAutoRestore
    s = rep(s,
        ''' function openNy(){
  var y=load().r.ny,b=document.querySelector('[data-ovl="newyear"]');if(!y||!b)return;busy=true;b.click();
  setTimeout(function(){try{
   var c=document.querySelector('#nyCal [data-v="'+y.cal+'"]');if(c)c.click();
   $("nyY").value=y.y;$("nyM").value=y.m;$("nyD").value=y.d;$("nyTi").value=y.t;$("nyLeap").checked=y.l;
   if(y.u&&!$("nyU").checked)$("nyU").click();$("nyGo").click()}catch(e){}busy=false;var f=$("pjfly");if(f)f.hidden=true},120)
 }
 function openR(k){
  var s=load().r[k];if(!s)return;busy=true;drop();
  try{
   P.rst();P.ae(k);
   Object.keys(s.v).forEach(function(i){var e=$(i);if(!e)return;if(typeof s.v[i]==="boolean")e.checked=s.v[i];else e.value=s.v[i]});
   var q=P.je();Object.keys(q).forEach(function(i){delete q[i]});Object.assign(q,s.je||{});
   window.__prevBirth=s.pb;window.__pjState=s.ps;window.__afterBirthToResult=false;
   P.open()
  }catch(e){}
  setTimeout(function(){busy=false},3200)
 }''',
        ''' /* 2026-12-26 night P0: 보던 자리(스크롤) 복원 — 결과 렌더가 끝난 뒤 내려 준다 */
 var rsGen=0,rsUser=false;
 function rsFlag(){rsUser=true}
 function scrollResultTo(y){
  if(typeof y!=="number"||isNaN(y)||y<0)return;
  var g=++rsGen;rsUser=false;
  addEventListener("wheel",rsFlag,{passive:true,once:true});addEventListener("touchstart",rsFlag,{passive:true,once:true});addEventListener("keydown",rsFlag,{once:true});
  var n=0,t=setInterval(function(){
   if(g!==rsGen){clearInterval(t);return}
   n++;var r=$("result"),lk=$("lock"),ready=!!(r&&!r.hidden&&r.getClientRects().length&&lk&&lk.querySelector(".pc"));
   if(!ready&&n<120)return;
   clearInterval(t);
   function put(){if(g!==rsGen||rsUser)return;try{scrollTo(0,y)}catch(e){}}
   setTimeout(put,60);setTimeout(put,700);setTimeout(put,1600);
  },100);
 }
 function scrollOvTo(y){
  if(typeof y!=="number"||isNaN(y)||y<0)return;
  var n=0,t=setInterval(function(){
   n++;var nr=$("nyRes"),ob=$("ovBody");
   if((nr&&nr.getClientRects().length&&ob)||n>80){clearInterval(t);
    setTimeout(function(){try{if(ob)ob.scrollTop=y}catch(e){}},80);
    setTimeout(function(){try{if(ob)ob.scrollTop=y}catch(e){}},600);}
  },100);
 }
 function openNy(){
  var y=load().r.ny,b=document.querySelector('[data-ovl="newyear"]');if(!y||!b)return;busy=true;b.click();
  setTimeout(function(){try{
   var c=document.querySelector('#nyCal [data-v="'+y.cal+'"]');if(c)c.click();
   $("nyY").value=y.y;$("nyM").value=y.m;$("nyD").value=y.d;$("nyTi").value=y.t;$("nyLeap").checked=y.l;
   if(y.u&&!$("nyU").checked)$("nyU").click();$("nyGo").click()}catch(e){}busy=false;var f=$("pjfly");if(f)f.hidden=true;scrollOvTo(y.sc)},120)
 }
 function openR(k){
  var s=load().r[k];if(!s)return;busy=true;drop();
  try{
   P.rst();P.ae(k);
   Object.keys(s.v).forEach(function(i){var e=$(i);if(!e)return;if(typeof s.v[i]==="boolean")e.checked=s.v[i];else e.value=s.v[i]});
   var q=P.je();Object.keys(q).forEach(function(i){delete q[i]});Object.assign(q,s.je||{});
   window.__prevBirth=s.pb;window.__pjState=s.ps;window.__afterBirthToResult=false;
   P.open()
  }catch(e){}
  setTimeout(function(){busy=false},3200);
  scrollResultTo(s.sc)
 }
 /* 로그인 복귀(성공·취소) 때 mongsil_library.js 가 호출 — 묻지 않고 마지막 결과를 바로 연다 */
 function autoRestore(){
  var o=load(),ks=Object.keys(o.r).filter(function(k){return T[k]});
  if(!ks.length)return false;
  var k=ks[ks.length-1];
  if(k==="ny")openNy();else openR(k);
  return true;
 }
 window.__pjAutoRestore=autoRestore;''', tag='openR/openNy scroll+autoRestore')

    # (5) #pjback 탭바 위로 — fitBar 추가, card()/pos() 에서 호출
    s = rep(s,
        ''' function pos(){var f=$("pjfly"),a=$("pjback");if(f)f.hidden=!(a&&shown(a)&&a.getBoundingClientRect().top>innerHeight-60&&scrollY<260)}''',
        ''' /* 2026-12-26 night P0: 하단 탭바가 이어보기 상자를 덮으면 탭바에 안 덮이는 높이까지 페이지만 살짝 내려 상자를 탭바 위로 올린다 (CTA·글을 가리지 않게 레이아웃은 그대로)
    — 상자를 새로 그릴 때(card) 한 번만 맞춘다(스크롤할 때마다 되돌리지 않음) */
 function fitBar(){
  var a=$("pjback"),tb=document.getElementById("pjTabbar");if(!a)return;
  a.classList.remove("tbfit");
  if(!tb||tb.hidden)return;
  try{if(getComputedStyle(tb).display==="none")return}catch(e){return}
  var r=a.getBoundingClientRect(),t=tb.getBoundingClientRect(),over=Math.ceil(r.bottom-(t.top-8));
  if(over>0){a.classList.add("tbfit");try{window.scrollBy(0,over)}catch(e){}}
 }
 function pos(){var f=$("pjfly"),a=$("pjback");if(f)f.hidden=!(a&&shown(a)&&a.getBoundingClientRect().top>innerHeight-60&&scrollY<260)}''',
        tag='fitBar')

    s = rep(s,
        '''  if(!a||a.dataset.s!==sig){if(a)a.remove();a=box("pjback",ks);a.dataset.s=sig;var h=$("step").querySelector(".glass")||$("step");h.insertBefore(a,h.firstChild)}
  if(!f||f.dataset.s!==sig){if(f)f.remove();f=box("pjfly",ks);f.dataset.s=sig;document.body.appendChild(f)}
  pos()''',
        '''  if(!a||a.dataset.s!==sig){if(a)a.remove();a=box("pjback",ks);a.dataset.s=sig;var h=$("step").querySelector(".glass")||$("step");h.insertBefore(a,h.firstChild)}
  if(!f||f.dataset.s!==sig){if(f)f.remove();f=box("pjfly",ks);f.dataset.s=sig;document.body.appendChild(f)}
  if(!a.dataset.fit){a.dataset.fit="1";fitBar()}
  pos()''',
        tag='card fitBar call')

    # (6) fix84: 422 상태 미확인 응답 → 상태 선택 창으로
    s = rep(s,
        '''   }else{
    failMsg("지금 풀이 번호를 만들지 못했어요. 잠시 뒤 다시 시도해 주세요.");
   }''',
        '''   }else if(res.j&&res.j.error&&/^(?:BABY|LOVE|WORK|WEALTH|RELATION)_STATUS_(?:UNRECOGNIZED|MISSING)$|^BABY_STATUS_HOLD_(?:LOSS|BIRTH)$/.test(res.j.error.code)&&typeof window.__pjStatusPick==="function"){
    close();
    window.__pjStatusPick(function(){var b=window.__pjLastBuy;if(b&&b.isConnected)b.click();});
   }else{
    failMsg("지금 풀이 번호를 만들지 못했어요. 잠시 뒤 다시 시도해 주세요.");
   }''', tag='422 status pick')

    s = rep(s,
        '''  if(!payload){
   ERR.textContent="입력한 정보를 찾지 못했어요. 처음 화면에서 한 번만 다시 적어 주세요.";
   setView("bad");
  }else if(payload.productId==="topic_9900"||payload.productId==="topic_19800"){''',
        '''  if(!payload){
   if(typeof window.__pjStatusPick==="function"&&window.__pjStatusNeedsPick&&window.__pjStatusNeedsPick()){
    M.hidden=true;window.__pjStatusPick(function(){var b=window.__pjLastBuy;if(b&&b.isConnected)b.click();});return;
   }
   ERR.textContent="입력한 정보를 찾지 못했어요. 처음 화면에서 한 번만 다시 적어 주세요.";
   setView("bad");
  }else if(payload.productId==="topic_9900"||payload.productId==="topic_19800"){''', tag='null payload status pick')

    # (7) 상태 선택 창 블록 — pjcons 스크립트(동의 창)보다 먼저
    s = rep(s,
        '<!-- fix90: 임신·아기만 결제 전에 동의 한 칸 -->',
        STATUS_PICK_BLOCK + '\n<!-- fix90: 임신·아기만 결제 전에 동의 한 칸 -->', tag='insert status pick block')

    (OUT / 'index.html').write_text(s, encoding='utf-8')
    print('patched/index.html', md5(s.encode('utf-8')), len(s))


def main():
    build_latpeed()
    build_mongsil()
    build_index()
    # app.py 는 변경 없음 확인용으로 복사본만 둔다
    shutil.copyfile(IN / 'live_app.py', OUT / 'app.py')
    print('patched/app.py', md5((OUT / 'app.py').read_bytes()), '(변경 없음)')


if __name__ == '__main__':
    main()
