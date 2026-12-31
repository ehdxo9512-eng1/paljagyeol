# -*- coding: utf-8 -*-
"""유료 PDF 자동 생성기.

- topic_9900 / topic_19800 : work/paljagyeol/topic_maker_v2.html (읽기 전용)을
  헤드리스 Chromium으로 조작해 PDF를 만든다. 9,900원은 서버에서 19~24쪽으로
  장을 추려 저장한다(19,800원은 전체 30~32쪽).
- newyear_990 : pages-repo/index.html(읽기 전용)의 2027 신년 결 화면을 그대로
  계산해(같은 엔진) 그 결과를 신년 결 전용 PDF 서식으로 인쇄한다.

topic_maker_v2.html 과 pages-repo/index.html 은 절대 수정하지 않는다.
"""
import glob
import html
import urllib.parse
import json
import os
import pathlib
import re
import time
from html.parser import HTMLParser

from . import config

_TEMPLATE_ENV = None


def _ensure_ld_path():
    lib = "/workspace/.localroot/usr/lib/x86_64-linux-gnu"
    if os.path.isdir(lib):
        cur = os.environ.get("LD_LIBRARY_PATH", "")
        if lib not in cur.split(":"):
            os.environ["LD_LIBRARY_PATH"] = (cur + ":" + lib) if cur else lib


def chromium_executable():
    exe = config.env("CHROMIUM_EXECUTABLE")
    if exe and pathlib.Path(exe).exists():
        return exe
    hits = sorted(glob.glob("/workspace/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"))
    if hits:
        return hits[-1]
    hits = sorted(glob.glob("/workspace/.cache/ms-playwright/chromium-*/chrome-linux/chrome"))
    if hits:
        return hits[-1]
    return None


# Playwright 드라이버 프로세스가 시작될 때 LD_LIBRARY_PATH를 물고 가야 Chromium이 뜬다.
_ensure_ld_path()


def _launch(p):
    _ensure_ld_path()
    kwargs = {"args": ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"]}
    exe = chromium_executable()
    if exe:
        kwargs["executable_path"] = exe
    return p.chromium.launch(**kwargs)


def _block_external(page):
    """CDN 폰트 등 외부 요청은 끊는다(로컬 Noto 폰트로 대체). 생성 시간·재현성 확보."""
    def handler(route):
        url = route.request.url
        if url.startswith("file:") or url.startswith("data:") or url.startswith("blob:"):
            route.continue_()
        else:
            route.abort()
    page.route("**/*", handler)


def _pdf_pages(path):
    from pypdf import PdfReader
    return len(PdfReader(str(path)).pages)


# ---------------------------------------------------------------------------
# 2026-12-25 SMASK-FIX — 안드로이드 PDF 뷰어 검은 화면(/ExtGState /SMask /S /Luminosity) 차단
#  클로드 flat.py: 위험한 쪽을 통째로 사진 한 장(JPEG)으로 바꿔 어떤 PDF 앱에서도 똑같이 보이게 한다.
#  클로드 phone_chk.py: 위험(밝기 가림막·투명 가림막·섞기·무늬 채우기)이 1개라도 남으면 보내지 않는다.
# ---------------------------------------------------------------------------
_PHONE_RISK_RX = re.compile(r'/S\s*/(Luminosity|Alpha)\b|/PatternType\s*1\b|/BM\s*/(?!Normal|Compatible)\w+')


def _page_risky_flat(d, p):
    """flat.py risky(): 이 쪽 리소스(레퍼런스 체인 포함)에 위험한 연산이 있는지."""
    seen = set()
    r = d.xref_get_key(p.xref, 'Resources')
    if r[0] == 'null':
        return False
    st = [int(x) for x in re.findall(r'(\d+) 0 R', re.sub(r'/Font<<.*?>>', '', r[1]))]
    if r[0] != 'xref' and _PHONE_RISK_RX.search(r[1]):
        return True
    while st:
        x = st.pop()
        if x in seen:
            continue
        seen.add(x)
        o = d.xref_object(x, compressed=True)
        if o.startswith('<</Type/Font') or '/Type/Page/' in o:
            continue
        if _PHONE_RISK_RX.search(o):
            return True
        st += [int(v) for v in re.findall(r'(\d+) 0 R', re.sub(r'/(Parent|P|Font)\s*\d+ 0 R', '', re.sub(r'/Font<<.*?>>', '', o)))]
    return False


def _flatten_risky_pages(path, zoom=3.2, q=88):
    """flat.py flatten(): 위험한 쪽만 통째로 JPEG 사진 1장으로 바꾼다(쪽수 그대로). 바꾼 쪽 번호 목록을 돌려준다."""
    import pymupdf
    path = pathlib.Path(path)
    src = pymupdf.open(str(path))
    risk_idx = [i for i, p in enumerate(src) if _page_risky_flat(src, p)]
    if not risk_idx:
        src.close()
        return []
    out = pymupdf.open()
    for i, p in enumerate(src):
        if i in risk_idx:
            jpg = p.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False,
                               clip=pymupdf.Rect(0, 0, p.rect.width - .7, p.rect.height - .7)).tobytes('jpg', jpg_quality=q)
            g = out.new_page(width=p.rect.width, height=p.rect.height)
            g.insert_image(g.rect, stream=jpg)
        else:
            out.insert_pdf(src, from_page=i, to_page=i)
    out.set_metadata(src.metadata or {})
    tmp = str(path) + '.flat.pdf'
    out.save(tmp, garbage=4, deflate=True)
    if len(out) != len(src):
        out.close(); src.close()
        raise RuntimeError(f"평면화 쪽수 불일치 {len(out)} != {len(src)}")
    out.close(); src.close()
    os.replace(tmp, str(path))
    return [i + 1 for i in risk_idx]


def _phone_check_pdf(path):
    """phone_chk.py 로직 그대로: 쪽별 위험 종류와 '위험' 개수."""
    import pymupdf
    d = pymupdf.open(str(path))
    R = {}

    def walk(x, seen, out, dep=0):
        if x in seen or dep > 7:
            return
        seen.add(x)
        try:
            o = d.xref_object(x, compressed=True)
        except Exception:
            return
        if re.search(r'/S\s*/Luminosity', o):
            out.add('밝기 가림막')
        if re.search(r'/S\s*/Alpha\b', o) and '/G ' in o:
            out.add('투명 가림막')
        m = re.search(r'/BM\s*/(\w+)', o)
        if m and m[1] not in ('Normal', 'Compatible'):
            out.add('섞기 ' + m[1])
        if '/Subtype/Image' in o and re.search(r'/SMask \d+', o):
            out.add('투명 그림')
        if re.search(r'/PatternType\s*1', o):
            out.add('무늬 채우기')
        for r in re.findall(r'(\d+) 0 R', re.sub(r'/(Parent|P|StructParent|Font|Annots|Dest)\s*\d+ 0 R', '', o)):
            walk(int(r), seen, out, dep + 1)

    for i, p in enumerate(d):
        out = set()
        res = d.xref_get_key(p.xref, 'Resources')
        seen = set()
        if res[0] == 'xref':
            walk(int(res[1].split()[0]), seen, out)
        else:
            for r in re.findall(r'(\d+) 0 R', re.sub(r'/Font<<.*?>>', '', res[1] or '')):
                walk(int(r), seen, out)
        for k in out:
            R.setdefault(k, []).append(i + 1)
    n = len(d)
    d.close()
    danger = sum(len(v) for k, v in R.items() if k != '투명 그림')
    return {'pages': n, 'risk': R, 'danger': danger}


def _guard_phone_risk(path, order=None):
    """위험 0이 아니면 발송 차단(영구 가드). 검사 자체가 실패해도 보내지 않는다."""
    try:
        r = _phone_check_pdf(path)
    except Exception as e:
        raise RuntimeError(f"휴대전화 PDF 위험 검사를 하지 못해 발송을 막습니다: {type(e).__name__}: {e}"[:300])
    if r['danger'] != 0:
        raise RuntimeError(
            "휴대전화 PDF 앱에서 검게 나올 수 있는 쪽이 남아 있어 발송을 막습니다 "
            f"(위험 {r['danger']} · {r['risk']} · {(order or {}).get('topic')}/{(order or {}).get('product_id')})"[:500])
    return r


TRIM_9900_JS = r"""()=>{
  /* 2026-12-25 deep_v10 통합 사본용 trim — 레이어(window.__deepTrim9900)에 위임한다.
     (질문 2·3 · deep 십년/올해 · 흔들리기/부딪히기 그림면 + 그때 조심할 장면 제거 후 목차·번호 재생성)
     클로드가 쪽 k 기준을 주면 그 목록으로 교체한다(임시 규칙). */
  if(typeof window.__deepTrim9900==='function'){
    const r = window.__deepTrim9900();
    if(r) return r;
  }
  const strip=document.getElementById('strip');
  const n = strip ? [...strip.children].filter(p=>p.classList&&p.classList.contains('pg')).length : 0;
  return {pages:n, kept:[], removed:[], toc:[]};
}
"""

# 2026-12-24 fix97 — fin4.zip(newyear_extract.js) 그대로. index.html(05c135a9+)의 신년 결 화면을 열어
#  입력·해제·클릭까지 한 번에 처리하고, 결제 뒤 화면에 그대로 넣을 html(#nyRes 클론: 👊/✋ 두 칸 +
#  열두 달 12행 [흐름·근거·해 볼 것])과 그 모양에 쓰인 css, 그리고 검증값(check)을 돌려받는다.
NEWYEAR_EXTRACT_JS = r"""/* 서버(Playwright)에서 index.html을 연 뒤 page.evaluate로 실행.
   b = {y,m,d,time:"14:30"|null,unknownTime,lunar,leap,city:"부산"|null}  →  {html, css, check}
   손님이 산 화면과 미리보기가 같은 코드에서 나오므로 서로 달라지지 않아요. */
(b)=>{
  const q=i=>document.getElementById(i);
  const cal=document.querySelector('#nyCal [data-v="'+(b.lunar?'lun':'sol')+'"]');if(cal)cal.click();
  q('nyY').value=b.y;q('nyM').value=b.m;q('nyD').value=b.d;
  if(q('nyLeap'))q('nyLeap').checked=!!(b.lunar&&b.leap);
  q('nyU').checked=!!(b.unknownTime||!b.time);
  if(q('nyTi'))q('nyTi').value=q('nyU').checked?'':b.time;
  if(q('nyT'))q('nyT').value=q('nyU').checked?'':b.time;
  /* 2027-01-01 ny-city — 출생 도시(#city) 선택: 무료 미리보기(chartOf→withBirth→k)와 같은 경로를 탄다.
     b.city 라벨(서울·부산·제주·도쿄·뉴욕 …)로 옵션을 고르고, 없으면 라벨→값→'서울'→첫 옵션 순으로 폴백. */
  (function(){var sel=q('city');if(!sel||!sel.options||!sel.options.length)return;var want=String(b.city==null?'':b.city).trim()||'서울',hit=null,i,o;for(i=0;i<sel.options.length;i++){o=sel.options[i];if(o.textContent.trim()===want){hit=o;break}}if(!hit){for(i=0;i<sel.options.length;i++){o=sel.options[i];if(o.value===want){hit=o;break}}}if(!hit){for(i=0;i<sel.options.length;i++){o=sel.options[i];if(o.textContent.trim()==='서울'){hit=o;break}}}if(!hit)hit=sel.options[0];sel.value=hit.value;var lab=hit.textContent.trim(),xp=q('xp');if(xp&&xp.options&&xp.options.length&&xp.value!=='')xp.value=sel.value;var nc=q('nyCity');if(nc){if(nc.options&&nc.options.length){for(i=0;i<nc.options.length;i++){if(nc.options[i].textContent.trim()===lab){nc.value=nc.options[i].value;break}}}else{nc.value=lab}}})();
  window.pjNewYearUnlock();q('nyGo').click();
  const src=q('nyRes');if(!src||!src.querySelector('.ny-two'))throw new Error('신년 결과를 만들지 못했어요');
  const e=src.cloneNode(true);e.hidden=false;e.removeAttribute('hidden');
  e.querySelectorAll('button,#nyBuy,.ny-buy,.ny-lock,script,input,a[data-url]').forEach(x=>x.remove());
  const used=r=>r.selectorText.split(',').some(s=>{s=s.replace(/::?(before|after|hover|focus|focus-visible|active)/g,'').trim();try{return src.matches(s)||!!src.querySelector(s)}catch(x){return false}});
  const css=[];const walk=L=>{for(const r of L){if(r.type===1){if(used(r))css.push(r.cssText)}else if(r.type===4&&r.media&&matchMedia){const n=css.length;walk(r.cssRules);const g=css.splice(n);if(g.length)css.push('@media '+r.conditionText+'{'+g.join('\n')+'}')}}};
  for(const s of document.styleSheets){let L;try{L=s.cssRules}catch(x){continue}walk(L)}
  const root=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(x){return []}}).filter(r=>r.type===1&&/^(:root|html)$/.test(r.selectorText)).map(r=>r.cssText);
  const t=e.textContent;
  return {html:e.outerHTML,css:root.concat(css).join('\n'),check:{two:e.querySelectorAll('.ny-two>.ny-t').length,why:e.querySelectorAll('.ny-c').length,steps:e.querySelectorAll('.ny-act ol li').length,rows:e.querySelectorAll('.ny-row').length,flow:e.querySelectorAll('.ny-row dl dd').length,bad:/undefined|NaN|\[object|990원으로 열면/.test(t)}};
}
"""

# 2026-12-24 fix97 — fin4 newyear_extract.js 의 check 기대값. 하나라도 다르면 화면을 만들지 않고 멈춘다.
NEWYEAR_CHECK_EXPECT = {"two": 2, "why": 6, "steps": 0, "rows": 12, "flow": 24, "bad": False}


def _newyear_check(data):
    chk = data.get("check") if isinstance(data, dict) else None
    if not isinstance(chk, dict):
        return {}
    return {k: chk.get(k) for k in NEWYEAR_CHECK_EXPECT}


def _require_newyear_check(data) -> dict:
    """fin4 check(two 2 · why 6 · steps 0 · rows 12 · flow 24 · bad false)를 통과할 때만 반환. 실패는 예외로 중단."""
    chk = _newyear_check(data)
    ok = (chk.get("two") == 2 and chk.get("why") == 6 and chk.get("steps") == 0
          and chk.get("rows") == 12 and chk.get("flow") == 24 and chk.get("bad") is False)
    if not ok:
        raise RuntimeError("신년 결 화면 검증 실패(fin4 newyear_extract check): 기대 %s / 실제 %s"
                           % (json.dumps(NEWYEAR_CHECK_EXPECT, ensure_ascii=False), json.dumps(chk, ensure_ascii=False)))
    return chk


# 2026-12-24 fix97 — 구 버전 추출(요약·두 칸·행 필드). newyear_report.html(PDF) 경로와 구 API 호환용으로 남긴다.
EXTRACT_NEWYEAR_FIELDS_JS = r"""()=>{
  const r=document.getElementById('nyRes'); if(!r) return null;
  const q=(s)=>r.querySelector(s); const qa=(s)=>[...r.querySelectorAll(s)];
  const t=(el)=>el?el.innerText.replace(/\s+/g,' ').trim():'';
  // 2026-12-24 fix96: 유료 결과의 👊/✋ 두 칸(근거 3장·날짜별 일정 1·2·3·체크리스트 포함)을 통째로 담는다.
  //  index.html nyTwo(ch,ms,bi,true)가 만든 .ny-two 그대로. 결제 전 미리보기(.ny-two.pre)는 담지 않는다.
  const twoEl=q('.ny-two:not(.pre)');
  const h3=q('.ny-overview h3'); let ohead='';
  if(h3){ const c=h3.cloneNode(true); const s=c.querySelector('.ny-ovt'); if(s) s.remove(); ohead=t(c); }
  return {
    chip:t(q('.ny-chip')), sub:t(q('.ny-sub')), title:t(q('.ny-title')), forline:t(q('.ny-for')),
    oh3:t(q('.ny-overview h3')), ohead:ohead, ovt:t(q('.ny-overview .ny-ovt')),
    body:t(q('.ny-overview p')), care:t(q('.ny-care')),
    bestlb:t(q('.ny-bestlb')), bestb:t(q('.ny-bm b')), bests:t(q('.ny-bm span')), why:t(q('.ny-why')),
    rows:qa('.ny-row').map(x=>({
      h:t(x.querySelector('.ny-rowh b')), gz:t(x.querySelector('.ny-rowh .gz')),
      tag:t(x.querySelector('.ny-tag')), p:t(x.querySelector('p'))
    })),
    two: (twoEl && twoEl.outerHTML) ? {html:twoEl.outerHTML, text:t(twoEl)} : null,
    note:t(q('.ny-note')), disc:t(q('.td-disc'))
  };
}"""



# ---------------------------------------------------------------------------
# 9,900 / 19,800 주제별 리포트
# ---------------------------------------------------------------------------
# 2026-12-25 (클로드 01:54 · 재물 9쪽 사고 뒤): 19,800원 PDF는 쪽수가 최소 기준보다 적으면
# 만들지 않고 멈춘다(발송 중단·운영자 알림). 관측 최소(재물 46~47 · 인연 38~39 · 연애 41)에서 -2 여유.
# work·baby는 오픈 전이라 가드 없음(0).
MIN_PAGES_19800 = {}  # v2-full5: 고정 최소 쪽수 대신 동적 가드(_guard_dynamic_pages)
# 2026-12-25 baby5: 임신 중(지금 임신 중이에요) baby 리포트는 쪽수가 적다(관측 25쪽) → 23
MIN_PAGES_19800_BABY_PREG = 0  # v2-full5: 동적 가드로 대체
# 2026-12-25 bundle_v1 제안값(클로드 확인용 · 아직 미적용): 9,900원 쪽수 가드.
#  관측 쪽수 그대로 — 재물 38 · 인연 29 · 연애 30 · 일 28 · 임신(p1 기다림) 32.
#  baby 는 임신 중(p3·p4) 9,900원 쪽수가 따로라 상태별 기준을 확인한 뒤 켠다.
MIN_PAGES_9900_PROPOSED = {"wealth": 38, "relation": 29, "love": 30, "work": 28, "baby": 32}

# ---------------------------------------------------------------------------
# 2026-12-25 safety_gates_v2 — 정확한 쪽수 가드 (bundle_v1_14pdfs 실측 기준)
#   클로드 지시(1585874487499558953 · 1585876011399127122): "쪽수가 정해진 수와 다르면 보내지 않는다".
#   실측(19,800=3문항 · 9,900=1문항 · soft_font2 1ce47995 · render_topic→flat→phone_chk 경로):
#     19,800원  wealth 47 · relation 39 · love 41 · work 40
#               baby 42(기다림·시험관) / 27(임신 13주~ · 주수 없음) / 25(임신 12주 이하 EARLY)
#     9,900원   wealth 38 · relation 29 · love 30 · work 28
#               baby 32(기다림·시험관) / 17(임신 13주~) / 14(임신 12주 이하 EARLY)
#   baby 상황 분기는 topic_maker 의 STAMAP·EARLY(=PREG && 0<wk<=12)와 같은 규칙을 그대로 따른다.
#   불일치 → RuntimeError 로 발송 차단(작업자가 실패로 기록·운영자 알림).
# ---------------------------------------------------------------------------
EXPECTED_PAGES_19800 = {}  # v2-full5: 고정표 폐기 — 동적 가드(DEEP_BASE_2026) 사용
EXPECTED_PAGES_9900 = {}   # v2-full5: 고정표 폐기 — 동적 가드(DEEP_BASE_2026) 사용
# 카드 재빌드 대기 상한(10초) — 넘기면 그냥 찍지 않고 RuntimeError 로 중단(시험에서 monkeypatch 가능).
CARDMD_WAIT_TIMEOUT_MS = 10000


# ---------------------------------------------------------------------------
# 2026-12-25 deep_v19 통합 — 동적 쪽수 가드 (클로드 15:35 지시)
#   「그림·그래프 쪽수 + make(q).pages.length == 실제 쪽수」
#   - 그림·그래프 쪽수 = deep 쪽을 빼고 남는 고정 쪽(표지·목차·그림/그래프·열두 달·다섯 해·고민·용어·끝)
#   - make(q).pages.length = 브라우저에서 deep 모듈 make()가 만든 쪽수(window.__DEEP_GUARD.deep)
#   - deep 쪽 수는 사람마다 다르다(재물 14~16 · 연애 10~11 · 인연/일 11 · 임신 9~10).
#   - 9,900원은 trim 뒤 남은 deep 쪽수(deepKept)로 같은 식을 쓴다.
#   - v19: 9,900원 연애·인연·일에도 다섯 해(그래프 1쪽 + 글 2쪽) 복원 → 9900 고정쪽 love 10→11 · relation 8→9 · work 7→8.
# ---------------------------------------------------------------------------
DEEP_BASE_2026 = {
    # 2026-12-25 deep_v19: 「그림·그래프 쪽수」 = deep(만든 쪽) · 달 · 다섯 해 · 고민 답 을 뺀 고정 쪽
    #  19,800: 고정 + make(q).pages.length + 달 + 다섯 해 2 + 고민 답 3
    #  9,900: 클로드 지정 k 기준 — 고정 + 남은 deep + 달 + 다섯 해(재물·연애·인연·일 2) + 고민 답 1
    # 2026-12-31 base5 「내 사주 기초」: 고정 쪽이 19,800 +5(base-me/gy/el/tb/se) · 9,900 +4(base-me/gy/el/tb)
    #   → 브라우저 __DEEP_GUARD.baseDom / __DEEP_TRIM.baseKept 실측값(단독 6건, 2026-12-31 12:0x KST)과 일치.
    'topic_19800': {
        'wealth': 17, 'love': 18, 'relation': 15, 'work': 18,
        'baby': {'wait': 19, 'preg': 15, 'preg_early': 13},
    },
    'topic_9900': {
        'wealth': 15, 'love': 15, 'relation': 13, 'work': 12,
        'baby': {'wait': 16, 'preg': 12, 'preg_early': 10},
    },
}


def _deep_base_for(order: dict, kind: str):
    table = DEEP_BASE_2026.get(kind) or {}
    topic = str(order.get('topic') or '')
    base = table.get(topic)
    if base is None:
        return None
    if isinstance(base, dict):   # baby — 상황별(wait / preg 13주~ / preg_early 12주 이하)
        st = str(order.get('status_label') or '').strip()
        _preg = ('임신 중' in st) or (st == '2')
        if _preg:
            try:
                wk = int(order.get('week') or 0)
            except Exception:
                wk = 0
            base = base['preg_early'] if 0 < wk <= 12 else base['preg']
        else:
            base = base['wait']
    return int(base)


def _guard_dynamic_pages(pages: int, dom_pages: int, order: dict, guard: dict, trimmed, meta=None):
    """동적 쪽수 가드. 통과하면 {expected, base, deep, mode}, 아니면 RuntimeError."""
    kind = str(order.get('_pdf_kind') or order.get('product_id') or '')
    topic = str(order.get('topic') or '')
    if kind not in ('topic_19800', 'topic_9900'):
        return None
    base = _deep_base_for(order, kind)
    if base is None:
        return None
    # 2026-12-27 v19(fix): 유산 이야기가 든 임신 책은 topic_maker 의 LOSS 가 아이 그림 3쪽을 빼고 만든다(EXCL).
    #   → meta.loss 가 참이면 그림 기준에서 3을 뺀다 (19,800: 14→11 = 그림 11장·PDF 38쪽 / 9,900: 12→9 = 그림 9장·PDF 30쪽).
    #   숫자 검사(base_dom != base · PDF != expected 등)는 그대로 유지한다(끄지 않는다).
    loss = bool((meta or {}).get('loss')) if topic == 'baby' else False
    if loss:
        base = base - 3
    guard = guard or {}
    probs = []
    if kind == 'topic_19800':
        deep_make = int(guard.get('deep') or 0)       # make(q).pages.length
        deep_dom = int(guard.get('deepDom') or 0)
        base_dom = int(guard.get('baseDom') or 0)
        mD = int(guard.get('monthDom') or 0); mN = int(guard.get('months') or 0)
        yD = int(guard.get('yearDom') or 0); yN = int(guard.get('years') or 0)
        aD = int(guard.get('ansDom') or 0); aN = int(guard.get('answers') or 0)
        expected = base + deep_make + mD + yD + aD
        if deep_make <= 0:
            probs.append('make(q).pages.length 0')
        if deep_dom != deep_make:
            probs.append(f'deep DOM {deep_dom} != make {deep_make}')
        if base_dom != base:
            probs.append(f'그림·그래프 {base_dom} != 기준 {base}')
        if mD != mN:
            probs.append(f'달 쪽 {mD} != 만든 달 {mN}')
        if yD != yN:
            probs.append(f'다섯 해 쪽 {yD} != 만든 다섯 해 {yN}')
        if aD != aN:
            probs.append(f'고민 답 쪽 {aD} != 만든 답 {aN}')
        if yD != 2:
            probs.append(f'다섯 해 쪽 {yD} != 2')
        if int(dom_pages) != int(pages):
            probs.append(f'DOM {dom_pages} != PDF {pages}')
        if int(pages) != expected:
            probs.append(f'PDF {pages} != {base}+{deep_make}+{mD}+{yD}+{aD} = {expected}')
        if probs:
            raise RuntimeError('PDF 쪽수가 동적 기준과 달라 보내지 않습니다: ' + ' · '.join(probs)
                               + f' ({topic}/{kind})')
        return {'expected': expected, 'base': base, 'deep': deep_make,
                'months': mD, 'years': yD, 'answers': aD, 'loss': loss,
                'mode': '그림·그래프 + make(q).pages.length + 달 + 다섯 해 + 고민 답' + (' · loss base-3' if loss else '')}
    # 9,900원 — trim 뒤 남은 쪽수로 같은 식
    tm = trimmed or {}
    deep_kept = int(tm.get('deepKept') or 0)
    month_kept = int(tm.get('monthKept') or 0)
    year_kept = int(tm.get('yearKept') or 0)
    ans_kept = int(tm.get('ansKept') or 0)
    base_kept = int(tm.get('baseKept') or 0)
    expected = base + deep_kept + month_kept + year_kept + ans_kept
    if deep_kept <= 0:
        probs.append('남은 deep 쪽수 0')
    if base_kept != base:
        probs.append(f'그림·그래프 {base_kept} != 기준 {base}')
    if ans_kept != 1:
        probs.append(f'고민 답 쪽 {ans_kept} != 1')
    if topic in ('wealth', 'love', 'relation', 'work') and year_kept != 2:
        probs.append(f'다섯 해 쪽 {year_kept} != 2 (v19 복원)')
    if int(dom_pages) != int(pages):
        probs.append(f'DOM {dom_pages} != PDF {pages}')
    if int(pages) != expected:
        probs.append(f'PDF {pages} != {base}+{deep_kept}+{month_kept}+{year_kept}+{ans_kept} = {expected}')
    if probs:
        raise RuntimeError('PDF 쪽수가 동적 기준과 달라 보내지 않습니다(9,900): ' + ' · '.join(probs)
                           + f' ({topic}/{kind})')
    return {'expected': expected, 'base': base, 'deep': deep_kept, 'months': month_kept,
            'years': year_kept, 'answers': ans_kept, 'loss': loss,
            'mode': '그림·그래프 + deep유지(k 기준 trim)' + (' · loss base-3' if loss else '')}




def _expected_pages_for_order(order: dict):
    """정확한 쪽수 기준. 모르는 상품·주제면 None(가드 없음)."""
    kind = str(order.get("_pdf_kind") or order.get("product_id") or "")
    topic = str(order.get("topic") or "")
    table = EXPECTED_PAGES_19800 if kind == "topic_19800" else (EXPECTED_PAGES_9900 if kind == "topic_9900" else None)
    if not table or topic not in table:
        return None
    exp = table[topic]
    if isinstance(exp, dict):   # baby — 상황별
        _st = str(order.get("status_label") or "").strip()
        _preg = ("임신 중" in _st) or (_st == "2")
        if _preg:
            try:
                _wk = int(order.get("week") or 0)
            except Exception:
                _wk = 0
            exp = exp["preg_early"] if 0 < _wk <= 12 else exp["preg"]
        else:
            exp = exp["wait"]
    # 19,800원 3문항 기준 — 빈 문항이 있으면 「내 질문 N」 쪽이 1쪽씩 준다.
    if kind == "topic_19800":
        try:
            _qs = order.get("questions_json") or []
            if isinstance(_qs, str):
                _qs = json.loads(_qs)
            _nq = len([q for q in _qs if str(q or "").strip()])
            if 0 < _nq < 3:
                exp = int(exp) - (3 - _nq)
        except Exception:
            pass
    return int(exp)


def _guard_expected_pages(pages: int, order: dict):
    """쪽수가 기준과 다르면 RuntimeError 로 발송을 막는다. 기준이 없으면 None."""
    exp = _expected_pages_for_order(order)
    if exp and int(pages) != int(exp):
        raise RuntimeError(
            f"PDF 쪽수가 기준과 달라 보내지 않습니다: {pages}쪽 != 기준 {exp}쪽 "
            f"({order.get('topic')}/{order.get('product_id')}/{order.get('_pdf_kind')})"
        )
    return exp


def _min_pages_for_order(order: dict) -> int:
    if str(order.get("product_id") or "") != "topic_19800":
        return 0
    _topic = str(order.get("topic") or "")
    if _topic == "baby":
        _st = str(order.get("status_label") or "").strip()
        if "임신 중" in _st or _st == "2":
            return MIN_PAGES_19800_BABY_PREG
    return int(MIN_PAGES_19800.get(_topic, 0))


def render_topic(order: dict, out_path: pathlib.Path) -> dict:
    from playwright.sync_api import sync_playwright
    _ensure_ld_path()

    src = pathlib.Path(order.get("_topic_maker_path") or config.TOPIC_MAKER_PATH)
    if not src.exists():
        raise RuntimeError(f"topic_maker_v2.html 을 찾을 수 없습니다: {src}")
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    topic = order["topic"]
    birth = json.loads(order["birth_json"]) if isinstance(order["birth_json"], str) else order["birth_json"]
    questions = json.loads(order["questions_json"]) if isinstance(order["questions_json"], str) else order["questions_json"]
    answers = None
    if order.get("answers_json"):
        answers = json.loads(order["answers_json"]) if isinstance(order["answers_json"], str) else order["answers_json"]

    timings = {}
    page_errors = []
    console_errors = []
    console_warnings = []
    t0 = time.perf_counter()

    with sync_playwright() as p:
        browser = _launch(p)
        timings["launch_ms"] = int((time.perf_counter() - t0) * 1000)
        try:
            ctx = browser.new_context(viewport={"width": 1200, "height": 1600}, device_scale_factor=1.0)
            page = ctx.new_page()
            page.set_default_timeout(45000)
            page.on("pageerror", lambda e: page_errors.append(str(e)[:300]))
            page.on("console", lambda m: (console_errors.append(m.text[:200]) if m.type == "error" else (console_warnings.append(m.text[:400]) if (m.type == "warning" and str(m.text or "").startswith("CARDGEN_WARN")) else None)))
            _block_external(page)

            t1 = time.perf_counter()
            page.goto(src.as_uri(), wait_until="domcontentloaded")
            page.wait_for_timeout(150)
            page.click(f'button[data-t="{topic}"]')
            page.wait_for_timeout(120)

            page.fill("#nm", order.get("customer_name") or "")
            page.fill("#yy", str(birth["y"]))
            page.fill("#mm", str(birth["m"]))
            page.fill("#dd", str(birth["d"]))
            if birth.get("calendar") == "lunar":
                page.check("#lun")
                if birth.get("leap"):
                    page.check("#leap")
            if birth.get("unknownTime") or not birth.get("time"):
                page.check("#unk")
            else:
                page.fill("#tt", str(birth["time"]))
            # 도시: 라벨 우선, 없으면 첫 번째(서울)
            try:
                page.select_option("#city", label=str(birth.get("city") or "서울"))
            except Exception:
                page.select_option("#city", index=0)
            if birth.get("gender") == "male":
                page.check("#mal")
            else:
                page.check("#fem")

            # 상황: 라벨 우선, 없으면 인덱스/첫 번째
            st = order.get("status_label")
            opts = page.eval_on_selector_all("#sta option", "els=>els.map(e=>[e.value,e.textContent])")
            chosen = None
            if st is not None:
                for val, txt in opts:
                    if str(txt).strip() == str(st).strip():
                        chosen = val
                        break
                if chosen is None and str(st).isdigit() and 0 <= int(st) < len(opts):
                    chosen = str(int(st))
            if chosen is None:
                chosen = opts[0][0] if opts else "0"
            page.select_option("#sta", chosen)
            # 2026-12-25 baby5: order 에 week(임신 주수)가 있으면 #wk 에 적는다(없으면 지금과 같음)
            _wk = order.get("week")
            if _wk and page.query_selector("#wk"):
                try:
                    page.fill("#wk", str(int(_wk)))
                except Exception:
                    pass

            for i, q in enumerate(questions[:3], 1):
                page.fill(f"#q{i}", q)
            # 내장 초안 생성 → 질문마다 답변 채움
            page.click("#dr")
            page.wait_for_timeout(450)
            if answers:
                for i, a in enumerate(answers[:3], 1):
                    if a:
                        page.fill(f"#a{i}", a)

            page.fill("#fn", order["payment_id"])
            page.click("#mk")
            # rv15: 가드가 중단(오류 표시)하면 60초를 기다리지 않고 바로 멈춘다
            try:
                page.wait_for_function(
                    """() => {
                      const pr = document.getElementById('pr');
                      if (pr && !pr.disabled) return true;
                      const er = document.getElementById('err');
                      if (er && !er.hidden && (er.textContent || '').trim()) return true;
                      const msg = document.getElementById('msg');
                      if (msg && /CARDGEN_GUARD|ANS_GUARD|CARDGEN_FATAL/.test(msg.textContent || '')) return true;
                      return false;
                    }""",
                    timeout=60000,
                )
            except Exception:
                pass
            if page.get_attribute("#pr", "disabled") is not None:
                try:
                    why = (page.inner_text("#msg") or "").strip() or (page.inner_text("#err") or "").strip()
                except Exception:
                    why = ""
                raise RuntimeError(f"생성 중단(가드): {why[:300]}")
            msg = page.inner_text("#msg")
            timings["build_ms"] = int((time.perf_counter() - t1) * 1000)

            # 2026-12-25 safety_gates_v2 — 전 주제 공통 카드 재빌드 대기
            #  정적 감사: 비동기(setTimeout) 카드 재빌드는 work 뿐(window.__workApply 40ms).
            #  나머지 4주제는 report2 안에서 동기로 끝난다(동적 감사 5/5 확인).
            #  그래도 5주제 모두 ".pg 수 == window.__CARDMD_PAGES" 가 될 때까지 최대 10초 기다리고,
            #  10초를 넘기면 그냥 찍지 않고 RuntimeError 로 중단한다(옛/덜 그려진 DOM 발송 금지).
            _tw0 = time.perf_counter()
            try:
                page.wait_for_function(
                    "() => { const n=document.querySelectorAll('#strip > .pg').length; return n > 0 && n === window.__CARDMD_PAGES; }",
                    timeout=CARDMD_WAIT_TIMEOUT_MS)
            except Exception as _we:
                try:
                    _n = page.eval_on_selector_all("#strip > .pg", "els=>els.length")
                    _want = page.evaluate("()=>window.__CARDMD_PAGES===undefined?null:window.__CARDMD_PAGES")
                except Exception:
                    _n, _want = -1, None
                raise RuntimeError(
                    f"카드가 {CARDMD_WAIT_TIMEOUT_MS}ms 안에 다 그려지지 않아 PDF를 만들지 않습니다 "
                    f"(#strip .pg {_n}쪽 != __CARDMD_PAGES {_want} · {topic}/{order.get('product_id')})"
                ) from _we
            timings["cardmd_wait_ms"] = int((time.perf_counter() - _tw0) * 1000)

            dom_pages = page.eval_on_selector_all("#strip > .pg", "els=>els.length")
            trimmed = None
            if order.get("_pdf_kind") == "topic_9900":
                trimmed = page.evaluate(TRIM_9900_JS)
                dom_pages = trimmed["pages"]
                # 2026-12-25 deep_v20: trim 뒤 PAGE.over() 가 비어 있지 않으면 찍지 않고 멈춘다
                if trimmed.get("over"):
                    raise RuntimeError(
                        f"PAGE.over: 9,900원 trim 뒤에도 넘친 쪽이 있습니다 {trimmed['over']} ({topic}/{order.get('product_id')})"
                    )
            try:
                guardinfo = page.evaluate("()=>({guard:window.__DEEP_GUARD||null, trim:window.__DEEP_TRIM||null, over:window.__DEEP_OVER||null, over_pages:window.__DEEP_OVER_PAGES||null, five_tie:window.__DEEP_FIVE_TIE||0, gate_graph:window.__GATE_GRAPH||null, meta:(window.__CARDDATA&&window.__CARDDATA.meta)?{loss:!!window.__CARDDATA.meta.loss}:null})")
            except Exception:
                guardinfo = None

            page.emulate_media(media="print")
            t2 = time.perf_counter()
            page.pdf(path=str(out_path), print_background=True, prefer_css_page_size=True)
            timings["pdf_ms"] = int((time.perf_counter() - t2) * 1000)
            # work5(2026-12-25): work 카드형 PDF '만든이' — gate.py work가 확인
            if topic == 'work':
                try:
                    from pypdf import PdfReader, PdfWriter
                    _rd = PdfReader(str(out_path)); _wr = PdfWriter(clone_from=_rd)
                    _md = {k: str(v) for k, v in (_rd.metadata or {}).items()}
                    _md['/Author'] = '팔자결'
                    _wr.add_metadata(_md)
                    _tmp = str(out_path) + '.meta'
                    with open(_tmp, 'wb') as _f: _wr.write(_f)
                    os.replace(_tmp, str(out_path))
                except Exception:
                    pass
        finally:
            try:
                browser.close()
            except Exception:
                pass

    timings["total_ms"] = int((time.perf_counter() - t0) * 1000)
    if not out_path.exists() or out_path.stat().st_size < 10000:
        raise RuntimeError("PDF 파일이 만들어지지 않았습니다.")
    # 2026-12-25 SMASK-FIX: 휴대전화 PDF 앱이 검게 칠할 수 있는 쪽은 통째로 사진 1장으로 평면화(flat.py) → 위험 0 확인(phone_chk.py)
    if not order.get("_skip_phone_flatten"):
        try:
            timings["phone_flattened_pages"] = _flatten_risky_pages(out_path)
        except Exception as _fe:
            timings["phone_flatten_error"] = f"{type(_fe).__name__}: {_fe}"[:200]
    timings["phone_check"] = _guard_phone_risk(out_path, order)
    pages = _pdf_pages(out_path)
    # 2026-12-25 v2-full5: 동적 쪽수 가드 — 그림·그래프 쪽수 + make(q).pages.length(또는 9,900 trim 뒤 deep) == 실제 쪽수
    expected_pages = _guard_expected_pages(pages, order)   # 고정표는 비워 둠(항상 None)
    guard_mode = None
    try:
        _g = (guardinfo or {}).get('guard') if isinstance(guardinfo, dict) else None
        _gd = _guard_dynamic_pages(pages, dom_pages, order, _g, trimmed, (guardinfo or {}).get('meta')) if guardinfo is not None else None
        if _gd:
            expected_pages = _gd['expected']
            guard_mode = _gd['mode']
    except RuntimeError:
        raise
    _minp = _min_pages_for_order(order)
    if _minp and pages < _minp:
        raise RuntimeError(f"PDF 쪽수가 최소 기준보다 적어 보내지 않습니다: {pages}쪽 (< {_minp}쪽 · {order.get('topic')}/{order.get('product_id')})")
    if pages < 5:
        raise RuntimeError(f"PDF 쪽수가 비정상입니다: {pages}쪽")
    return {
        "pages": pages, "expected_pages": expected_pages, "dom_pages": dom_pages, "bytes": out_path.stat().st_size,
        "guard_mode": guard_mode, "deep_guard": guardinfo,
        "ms": timings["total_ms"], "timings": timings, "msg": msg,
        "page_errors": page_errors[:5], "console_errors": console_errors[:5],
        "warnings": console_warnings[:5],
        "trimmed": trimmed,
        "phone_flattened_pages": timings.get("phone_flattened_pages") or [],
        "phone_flatten_error": timings.get("phone_flatten_error"),
    }


# ---------------------------------------------------------------------------
# 990 신년 결 PDF
# ---------------------------------------------------------------------------
def _template_env():
    global _TEMPLATE_ENV
    if _TEMPLATE_ENV is None:
        from jinja2 import Environment, FileSystemLoader, select_autoescape
        tdir = pathlib.Path(__file__).resolve().parent / "templates"
        _TEMPLATE_ENV = Environment(loader=FileSystemLoader(str(tdir)), autoescape=select_autoescape(["html"]))
    return _TEMPLATE_ENV


def _run_newyear_in_page(page, birth: dict) -> dict:
    """pages-repo/index.html 의 2027 신년 결 화면에서 요약·두 칸·행 필드를 읽는다(읽기 전용 · newyear_report.html 용)."""
    page.wait_for_selector('button.gqnew[data-ovl="newyear"]', timeout=20000)
    page.click('button.gqnew[data-ovl="newyear"]')
    page.wait_for_selector("#nyY", timeout=10000)

    page.fill("#nyY", str(birth["y"]))
    page.fill("#nyM", str(birth["m"]))
    page.fill("#nyD", str(birth["d"]))
    if birth.get("calendar") == "lunar":
        page.click('#nyCal button[data-v="lun"]')
        if birth.get("leap"):
            page.check("#nyLeap")
    if birth.get("unknownTime") or not birth.get("time"):
        page.check("#nyU")
    else:
        # 2026-12-23 사이트 개정(fix79~): 신년 결 시각 입력이 텍스트(#nyTi) + 숨은 값(#nyT)으로 바뀜.
        #  예전 빌드(#nyT 직접 입력)도 그대로 동작하도록 둘 다 지원한다.
        ti = page.query_selector("#nyTi")
        if ti is not None:
            page.fill("#nyTi", str(birth["time"]))
        else:
            page.fill("#nyT", str(birth["time"]))
    page.click("#nyGo")
    page.wait_for_selector("#nyRes", timeout=15000)
    err = page.query_selector("#nyErr")
    if err and err.is_visible() and page.inner_text("#nyErr").strip():
        raise RuntimeError("신년 결 계산 오류: " + page.inner_text("#nyErr").strip()[:120])
    # 결제 완료 상태 → 열두 달 전체 펼침
    page.evaluate("window.pjNewYearUnlock && window.pjNewYearUnlock()")
    page.wait_for_timeout(120)
    return page.evaluate(EXTRACT_NEWYEAR_FIELDS_JS)


# 2027-01-01 ny-city — 신년 결 계산 출생 도시. 주문 birth_json.city 는 latpeed.parse_city_text 가
#   73개 도시 라벨로 정규화한 값(서울·부산·제주·도쿄·뉴욕 …). 미전달·빈값·None·모르는 도시는 '서울'(기존 주문 100% 하위호환).
_NEWYEAR_DEFAULT_CITY = "서울"


def _newyear_city(birth):
    """신년 결 계산에 쓸 출생 도시 라벨(73개 중 하나). 못 알아보면 '서울'."""
    raw = str((birth.get("city") if isinstance(birth, dict) else "") or "").strip()[:30]
    if not raw:
        return _NEWYEAR_DEFAULT_CITY
    try:
        from . import latpeed
        name, matched = latpeed.parse_city_text(raw)
        if matched and name:
            return name
    except Exception:
        pass
    return _NEWYEAR_DEFAULT_CITY


def _newyear_birth_arg(birth: dict) -> dict:
    """fin4 newyear_extract.js 로 넘길 생년월일 인자(2027-01-01 ny-city: city 포함)."""
    # 2026-12-25 nyv7 — index(fc811d1 이후 v6/v7)의 nyAmbigT 가드: HH:MM(1~12시)은 오전/오후가 없으면 거부하므로
    #   저장된 주문의 24시간 HH:MM 을 '오전/오후 H:MM'으로 바꿔 넘긴다. (이미 오전/오후가 있거나 빈 값·unknownTime은 그대로)
    t = birth.get("time") or None
    if t:
        tm = re.match(r"^(\d{1,2}):(\d{2})$", str(t).strip())
        if tm:
            hh, mm = int(tm.group(1)), tm.group(2)
            t = ("오전 " + str(12 if hh == 0 else hh) if hh < 12 else "오후 " + str(12 if hh == 12 else hh - 12)) + ":" + mm
    return {
        "y": int(birth["y"]), "m": int(birth["m"]), "d": int(birth["d"]),
        "time": t,
        "unknownTime": bool(birth.get("unknownTime")),
        "lunar": birth.get("calendar") == "lunar",
        "leap": bool(birth.get("leap")),
        "city": _newyear_city(birth),
    }


def _extract_newyear_full(page, birth: dict) -> dict:
    """2026-12-24 fix97 — fin4 newyear_extract.js 그대로 실행(오버레이를 연 뒤 호출). 반환 {html, css, check}."""
    page.wait_for_selector('button.gqnew[data-ovl="newyear"]', timeout=20000)
    page.click('button.gqnew[data-ovl="newyear"]')
    page.wait_for_selector("#nyY", timeout=10000)
    data = page.evaluate(NEWYEAR_EXTRACT_JS, _newyear_birth_arg(birth))
    if not data or not data.get("html") or not data.get("css"):
        raise RuntimeError("신년 결 화면을 만들지 못했습니다.")
    return data


def render_newyear(order: dict, out_path: pathlib.Path) -> dict:
    from playwright.sync_api import sync_playwright
    _ensure_ld_path()

    src = pathlib.Path(order.get("_site_index_path") or config.SITE_INDEX_PATH)
    if not src.exists():
        raise RuntimeError(f"pages-repo/index.html 을 찾을 수 없습니다: {src}")
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    birth = json.loads(order["birth_json"]) if isinstance(order["birth_json"], str) else order["birth_json"]
    timings = {}
    page_errors = []
    t0 = time.perf_counter()
    data = None

    with sync_playwright() as p:
        browser = _launch(p)
        timings["launch_ms"] = int((time.perf_counter() - t0) * 1000)
        try:
            ctx = browser.new_context(viewport={"width": 1200, "height": 1600}, device_scale_factor=1.0)
            page = ctx.new_page()
            page.set_default_timeout(30000)
            page.on("pageerror", lambda e: page_errors.append(str(e)[:300]))
            _block_external(page)

            t1 = time.perf_counter()
            page.goto(src.as_uri(), wait_until="domcontentloaded")
            data = _run_newyear_in_page(page, birth)
            timings["build_ms"] = int((time.perf_counter() - t1) * 1000)

            if not data or not data.get("rows"):
                raise RuntimeError("신년 결 결과를 읽지 못했습니다.")

            name = (order.get("customer_name") or "").strip()
            summary = [{"h": data.get("bestb") or "", "tag": data.get("bestlb") or "힘이 붙는 달"}]
            summary += [{"h": r.get("h") or "", "tag": r.get("tag") or ""} for r in data.get("rows", [])]
            tpl = _template_env().get_template("newyear_report.html")
            html = tpl.render(d=data, name=name, payment_id=order["payment_id"], summary=summary)

            t2 = time.perf_counter()
            page.set_content(html, wait_until="load")
            page.emulate_media(media="print")
            page.pdf(path=str(out_path), print_background=True, prefer_css_page_size=True)
            timings["pdf_ms"] = int((time.perf_counter() - t2) * 1000)
        finally:
            try:
                browser.close()
            except Exception:
                pass

    timings["total_ms"] = int((time.perf_counter() - t0) * 1000)
    if not out_path.exists() or out_path.stat().st_size < 5000:
        raise RuntimeError("신년 결 PDF가 만들어지지 않았습니다.")
    pages = _pdf_pages(out_path)
    return {
        "pages": pages, "dom_pages": pages, "bytes": out_path.stat().st_size,
        "ms": timings["total_ms"], "timings": timings,
        "page_errors": page_errors[:5], "console_errors": [],
    }


# ---------------------------------------------------------------------------
# 990원 화면 제공 상품 (screen 타입 · PDF 없음)
# ---------------------------------------------------------------------------
TOPIC_CORE_PAGES = {
    # 2026-12-25 990핵심한장 제목 맞춤(12-25 카드 개편으로 바뀐 쪽 제목) + 형준님 990 기준(16:37~39):
    #   "990원은 걍 어디서 만날지만" — 분위기 장소/장면 1장 + 핵심 해석 + 조심할 것만.
    #   얼굴·전체 방위 지도·열두 달 전체·다섯 해·고민 답은 9,900원부터 → 목록에서 뺀다.
    "love": [r"^내 인연은 어떤 사람일까", r"^인연이 있는 곳", r"^이날 약속 잡아요"],
    "work": [r"^나에게 맞는 일", r"^이직 면접에서 조심할 점", r"^이날 지원·면접·제안하기 좋아요"],
    "baby": [r"^아이의 별$", r"^어울리는 꿈 그림", r"^둘이 쉬기 좋은 날"],
    "wealth": [r"^한눈에 보는 나", r"^내 돈의 그릇과 결", r"^등불 아래 한 해의 살림"],
    "relation": [r"^한눈에 보는 나", r"^사람들 속의 나", r"^사람들 사이의 내 모습"],
}

COLLECT_CORE_JS = r"""(patterns)=>{
  // 2026-12-21 fix55 — 990 '핵심 한 장' 화면 복원: innerText 평탄화(slice 1200)를 버리고
  // 각 핵심 쪽의 구조(소제목·문단·카드·목록·달력 표)를 그대로 살려 HTML로 담는다.
  const strip=document.getElementById('strip');
  const norm=s=>(s||'').replace(/\s+/g,' ').trim();
  const headOf=(pg)=>{const h=pg.querySelector('h1,h2,h3'); return h?norm(h.innerText):'';};
  const clean=(sheet,head)=>{
    const c=sheet.cloneNode(true);
    const h0=c.querySelector('h1,h2,h3');
    if(h0 && norm(h0.innerText)===head) h0.remove();
    c.querySelectorAll('script,style,noscript').forEach(n=>n.remove()); /* 2026-12-25 990그림수리: 그림·그래프(svg·img·.mchart)는 화면에서 살린다 */
    c.querySelectorAll('*').forEach(n=>{
      [...n.attributes].forEach(a=>{
        const k=a.name.toLowerCase();
        if(k==='style'){
          const v=(a.value||'').replace(/\s+/g,'');
          if(!/^width:\d{1,3}%;background:#[0-9a-fA-F]{3,6}$/.test(v)) n.removeAttribute('style'); // 오행 막대 폭·색만 유지
        } else if(k.startsWith('on')||k==='id'||k==='data-term'){ n.removeAttribute(a.name); }
      });
    });
    return {cls:((sheet.className||'').split(/\s+/)[0]||''), html:c.innerHTML.trim()};
  };
  let summary=null;
  const sum=strip.querySelector('.sum2')||strip.children[1];
  if(sum){
    const sq=(s)=>sum.querySelector(s);
    const toc=[...sum.querySelectorAll('.toc .trow')].map(r=>({tn:norm((r.querySelector('.tn')||{}).innerText), b:norm((r.querySelector('b')||{}).innerText), tx:norm((r.querySelector('.tx')||{}).innerText)}));
    summary={label:norm((sq('.sumlab')||{}).innerText), answer:norm((sq('.sumans')||{}).innerText), when:norm((sq('.sumwhen')||{}).innerText), lead:norm((sq('.sumlead')||{}).innerText), note:norm((sq('.sumbody > p.small')||{}).innerText), toc};
  }
  const sections=patterns.map(re=>{
    const rx=new RegExp(re);
    const pg=[...strip.children].find(p=>rx.test(headOf(p)));
    if(!pg) return null;
    const sheet=pg.querySelector(':scope > .sheet')||pg.querySelector(':scope > .qcard')||pg;
    const head=headOf(pg);
    const cl=clean(sheet,head);
    // 2026-12-23 fix94 — 이 절과 같은 제목으로 뒤따르는 그림·지도 쪽(.pg)에서 보여 줄 그림을 모은다
    const vis=[]; let sib=pg.nextElementSibling;
    while(sib && sib.classList && sib.classList.contains('pg')){
      if(sib.classList.contains('qq')||sib.classList.contains('cv2')||sib.classList.contains('sum2')||sib.classList.contains('endpg')) break;
      const h2=sib.querySelector('h2'); const ht=h2?norm(h2.innerText):'';
      const isCont=(ht===head)||(!h2 && !!sib.querySelector('h3'));
      if(!isCont) break;
      sib.querySelectorAll('img.pimg').forEach(im=>{ const src=im.getAttribute('src')||''; if(src) vis.push({t:'img', src}); });
      const duo=[...sib.querySelectorAll('.phduo img')].map(d=>d.getAttribute('src')||'').filter(Boolean);
      if(duo.length) vis.push({t:'duo', srcs:duo});
      const art=sib.querySelector('.artbox img.aimg'); if(art && art.getAttribute('src')) vis.push({t:'img', src:art.getAttribute('src')});
      sib.querySelectorAll('svg.map').forEach(sv=>{ try{ vis.push({t:'map', svg:new XMLSerializer().serializeToString(sv)}); }catch(e){} });
      sib=sib.nextElementSibling;
    }
    return {head, cls:cl.cls, html:cl.html, text:norm(sheet.innerText).slice(0,4000), vis};
  }).filter(Boolean);
  return {summary, sections};
}"""


_SCREEN_TAGS = {"p", "br", "b", "strong", "em", "i", "u", "small", "span", "div", "h3", "h4", "ul", "ol", "li", "table", "thead", "tbody", "tr", "th", "td", "sup", "sub", "img"}
_SCREEN_STYLE_RX = re.compile(r"^width:\d{1,3}%;background:#[0-9a-fA-F]{3,6}$")
_SCREEN_CLASS_RX = re.compile(r"^[A-Za-z0-9 _-]{1,120}$")
# 2026-12-25 990그림수리 — screen <img> 에 허용할 src: 인라인 그림(data URI) 또는 pdf_assets 공개 주소만
_SCREEN_SRC_RX = re.compile(r"^(?:data:image/(?:jpeg|png|webp);base64,[A-Za-z0-9+/=]+|data:image/svg\+xml;charset=utf-8,[^\"]+|https://[a-z0-9.-]+/assets/pdf_assets/[a-z0-9_]+\.jpg)$")


class _ScreenSanitizer(HTMLParser):
    """990 화면 HTML 화이트리스트 정리 — 허용 태그·속성만 남기고 나머지는 버린다."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in _SCREEN_TAGS:
            return
        parts = ["<" + tag]
        for k, v in attrs:
            k = (k or "").lower()
            v = v or ""
            if k == "class" and _SCREEN_CLASS_RX.match(v):
                parts.append(' class="' + v + '"')
            elif k == "style" and _SCREEN_STYLE_RX.match(v.replace(" ", "")):
                parts.append(' style="' + v.replace(" ", "") + '"')
            elif k in ("colspan", "rowspan") and v.isdigit():
                parts.append(' %s="%s"' % (k, v))
            elif tag == "img" and k == "src" and _SCREEN_SRC_RX.match(v):
                parts.append(' src="%s"' % v)
            elif tag == "img" and k == "alt":
                parts.append(' alt="%s"' % v.replace('"', ""))
        parts.append(">")
        self.out.append("".join(parts))
        if tag not in ("br", "img"):
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag in _SCREEN_TAGS:
            self.handle_starttag(tag, attrs)
            if tag != "br":
                self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag not in self.stack or tag == "img":
            return
        while self.stack:
            t = self.stack.pop()
            self.out.append("</" + t + ">")
            if t == tag:
                break

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))

    def result(self):
        while self.stack:
            self.out.append("</" + self.stack.pop() + ">")
        return "".join(self.out)


def _sanitize_screen_html(raw: str) -> str:
    p = _ScreenSanitizer()
    try:
        p.feed(raw or "")
        p.close()
    except Exception:
        return html.escape(re.sub(r"<[^>]+>", " ", raw or ""), quote=False)
    return p.result()


# ---------------------------------------------------------------------------
# 2026-12-23 fix94 — 990 '핵심 한 장' 화면에 그림(원본 53장·신규 그림)·지도 표시
#   · 그림 src(pdf_assets/<name>.jpg) → {PUBLIC_BASE_URL}/assets/pdf_assets/<name>.jpg
#   · 지도 SVG → data:image/svg+xml 로 감싸 <img>(화면 CSS와 격리, 스크립트·이벤트 속성 제거)
#   · 허용 목록에 맞는 이름만 통과. 실패하면 빈 문자열(그림 없이 글만).
# ---------------------------------------------------------------------------
_PDF_ASSET_NAME_RX = re.compile(r"^pdf_assets/([a-z0-9_]+)\.jpg$")
_SCREEN_SVG_STRIP_RX = re.compile(r"<script[\s\S]*?</script>|\son[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*')", re.I)


_SCREEN_DATA_IMG_RX = re.compile(r"^(?:data:image/(?:jpeg|png|webp);base64,[A-Za-z0-9+/=]+|data:image/svg\+xml;charset=utf-8,[^\"]+)$")


def _screen_asset_src(src, base: str) -> str:
    src = str(src or "").strip()
    if _SCREEN_DATA_IMG_RX.match(src):      # 2026-12-25 990그림수리: 인라인 그림(data URI)은 그대로
        return src
    m = _PDF_ASSET_NAME_RX.match(src)
    if not m:
        return ""
    return f"{base}/assets/pdf_assets/{m.group(1)}.jpg"


def _screen_visuals_html(vis, base: str) -> str:
    out = []
    for v in vis or []:
        if not isinstance(v, dict):
            continue
        t = v.get("t")
        if t == "img":
            u = _screen_asset_src(v.get("src"), base)
            if u:
                out.append(f'<img class="aimg" src="{u}" alt="" loading="lazy">')
        elif t == "duo":
            srcs = [_screen_asset_src(x, base) for x in (v.get("srcs") or [])][:2]
            srcs = [x for x in srcs if x]
            if len(srcs) == 2:
                out.append('<div class="aimg-duo">' + "".join(f'<img class="aimg" src="{u}" alt="" loading="lazy">' for u in srcs) + "</div>")
        elif t == "map":
            svg = str(v.get("svg") or "").strip()
            if not svg.startswith("<svg") or "</svg>" not in svg:
                continue
            svg = _SCREEN_SVG_STRIP_RX.sub("", svg)
            if "<script" in svg.lower() or "javascript:" in svg.lower():
                continue
            uri = "data:image/svg+xml;charset=utf-8," + urllib.parse.quote(svg, safe="")
            out.append(f'<img class="aimg mapimg" src="{uri}" alt="지도">')
    return "".join(out)


# ---------------------------------------------------------------------------
# 2026-12-22 fix57 — 990 '핵심 한 장' 화면 문단·부제 정리 (뮤즈 재검수 1·2번)
#   · 상단 부제 끝 질문이 아래 소제목(h3)과 글자 그대로 반복 → 부제에서 그 조각을 뺀다.
#   · 핵심 문장(<b class="gd">…마침표.</b>) 뒤에 근거가 같은 문단으로 붙음 → 두 문단으로 가른다.
#   · 한 문단에 '해 보기'/'피하기' 라벨이 함께 붙음 → 라벨마다 문단으로 가른다.
#   · 목차 설명(tx) 마지막 낱말이 홀로 줄바꿈되는 고아 줄("8가지") → 앞 낱말과 붙임표(nbsp).
# ---------------------------------------------------------------------------
_P_TAG_RX = re.compile(r"<p(\s[^>]*)?>(.*?)</p>", re.S)
_GD_BOLD_RX = re.compile(r'<b class="gd">')
_SUB_RX = re.compile(r'(<p class="sub">)(.*?)(</p>)', re.S)
_H34_RX = re.compile(r"<h[34][^>]*>(.*?)</h[34]>", re.S)


def _dedup_sub_heads(sec_html: str) -> str:
    """부제(<p class="sub">)가 아래 소제목(h3/h4)과 같은 질문 조각을 담고 있으면 부제에서 뺀다."""
    heads = set()
    for h in _H34_RX.findall(sec_html or ""):
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h)).strip()
        if t:
            heads.add(t)
    if not heads:
        return sec_html
    m = _SUB_RX.search(sec_html)
    if not m:
        return sec_html
    plain = re.sub(r"<[^>]+>", "", m.group(2))
    segs = [s.strip() for s in plain.split("·")]
    kept = [s for s in segs if s and re.sub(r"\s+", " ", s) not in heads]
    if len(kept) == len(segs) or not kept:
        return sec_html
    return sec_html[:m.start(2)] + " · ".join(kept) + sec_html[m.end(2):]


def _split_sec_paragraphs(sec_html: str) -> str:
    """핵심/근거 문단과 해 보기/피하기 문단을 가른다."""
    def repl(m):
        inner = m.group(2)
        # (1) 한 문단에 굵은 라벨(<b class="gd">)이 2개 이상 → 라벨마다 문단 분리 (해 보기 / 피하기)
        if len(_GD_BOLD_RX.findall(inner)) >= 2:
            parts = [x.strip() for x in re.split(r'(?=<b class="gd">)', inner) if x.strip()]
            if len(parts) >= 2:
                return "".join('<p class="act">' + p + "</p>" for p in parts)
        # (2) <p><b class="gd">핵심 문장.</b> 근거…</p> → 핵심 문단 + 근거 문단
        head = re.match(r'\s*<b class="gd">(.*?)</b>\s*(.*)$', inner, re.S)
        if head:
            core = re.sub(r"\s+", " ", head.group(1)).strip()
            rest = head.group(2).strip()
            if len(core) >= 12 and re.search(r"[.?!]$", core) and rest:
                return ('<p class="core"><b class="gd">' + core + "</b></p>"
                        + '<p class="why">' + rest + "</p>")
        return m.group(0)
    return _P_TAG_RX.sub(repl, sec_html or "")


def _refine_screen_section_html(sec_html: str) -> str:
    return _split_sec_paragraphs(_dedup_sub_heads(sec_html))


# ---------------------------------------------------------------------------
# 2026-12-25 990그림수리 — 502줄 삭제 제거로 clean()이 남긴 그림·그래프를 화면용 <img>로 바꾼다.
#   · <svg>…</svg>  → data:image/svg+xml <img class="aimg mapimg"> (script·on* 제거, _screen_visuals_html 과 같은 방식)
#   · 쪽 배경 장식 svg(390×693)는 그림이 아니므로 통째로 뺀다.
#   · <img src="pdf_assets/x.jpg"> → {base}/assets/pdf_assets/x.jpg · data:image/… 는 그대로. 허용목록에 안 맞는 src는 버린다.
# ---------------------------------------------------------------------------
_SCREEN_MEDIA_SVG_RX = re.compile(r"<svg\b[^>]*>.*?</svg>", re.S | re.I)
_SCREEN_IMG_TAG_RX = re.compile(r"<img\b[^>]*>", re.I)


def _screen_trusted_media(sec_html: str, base: str) -> str:
    def svg_repl(m):
        svg = (m.group(0) or "").strip()
        if not svg.startswith("<svg") or "</svg>" not in svg:
            return ""
        head = svg[:svg.find(">") + 1]
        if "390 693" in head or "390 693" in svg[:400]:      # 쪽 배경 장식 svg — 그림 아님
            return ""
        if "<script" in svg.lower() or "javascript:" in svg.lower():
            return ""
        svg = _SCREEN_SVG_STRIP_RX.sub("", svg)
        uri = "data:image/svg+xml;charset=utf-8," + urllib.parse.quote(svg, safe="")
        return '<img class="aimg mapimg" src="%s" alt="그림">' % uri

    sec_html = _SCREEN_MEDIA_SVG_RX.sub(svg_repl, sec_html or "")

    def img_repl(m):
        tag = m.group(0)
        srcm = re.search(r'src\s*=\s*"([^"]*)"', tag, re.I)
        if not srcm:
            srcm = re.search(r"src\s*=\s*'([^']*)'", tag, re.I)
        if not srcm:
            return ""
        src = srcm.group(1).strip()
        asset = _PDF_ASSET_NAME_RX.match(src)
        if asset:
            src = "%s/assets/pdf_assets/%s.jpg" % (base, asset.group(1))
        elif not _SCREEN_DATA_IMG_RX.match(src):
            return ""
        return '<img class="aimg" src="%s" alt="" loading="lazy">' % src
    return _SCREEN_IMG_TAG_RX.sub(img_repl, sec_html)


def _glue_last_word(text: str) -> str:
    """마지막 낱말이 한 줄에 홀로 떨어지지 않게 앞 낱말과 nbsp로 붙인다(예: 직업 8가지)."""
    s = (text or "").rstrip()
    if " " not in s:
        return s
    head, tail = s.rsplit(" ", 1)
    if not tail or len(tail) > 8:
        return s
    return head + "\u00a0" + tail


def _screen_newyear(order: dict) -> dict:
    """2026-12-24 fix97 — 신년 990 결과 화면: fin4 newyear_extract.js가 준 html·css를 그대로 쓰고, check로 가드한다."""
    from playwright.sync_api import sync_playwright
    _ensure_ld_path()
    src = pathlib.Path(config.SITE_INDEX_PATH)
    if not src.exists():
        raise RuntimeError(f"pages-repo/index.html 을 찾을 수 없습니다: {src}")
    birth = json.loads(order["birth_json"]) if isinstance(order["birth_json"], str) else order["birth_json"]
    full = None
    fields = None
    with sync_playwright() as p:
        browser = _launch(p)
        try:
            page = browser.new_context(viewport={"width": 1200, "height": 1600}).new_page()
            page.set_default_timeout(30000)
            _block_external(page)
            page.goto(src.as_uri(), wait_until="domcontentloaded")
            full = _extract_newyear_full(page, birth)
            chk = _require_newyear_check(full)          # 기대와 다르면 RuntimeError로 중단(보내지 않음)
            # 구 API 호환 — 같은 화면에서 예전 구조화 필드도 함께 읽어 둔다(화면 표시는 새 html·css 사용).
            try:
                fields = page.evaluate(EXTRACT_NEWYEAR_FIELDS_JS)
            except Exception:
                fields = None
        finally:
            try:
                browser.close()
            except Exception:
                pass
    chk = _require_newyear_check(full)
    data = dict(fields or {})
    data.update({"html": full["html"], "css": full["css"], "check": chk})
    return {"type": "newyear", "productId": "newyear_990", "title": "2027 신년운세", "data": data}


# ---------------------------------------------------------------------------
# 2026-12-25 deep_v18 990 화면 — 8쪽(표지 · 핵심 6쪽 · 이어지는 이야기 1쪽)
#   · topic_maker_v2.html(deep_v18)의 t990.js `pick990` 을 그대로 써서 쪽을 고른다.
#   · pick990 이 돌려준 err 가 하나라도 있으면 RuntimeError 로 화면 생성을 멈춘다(손님에게 보내지 않음).
#   · 990 쪽번호(.pn)는 모두 뺀다.
#   · 8/8 '이어지는 이야기' = 17:25~17:31 확정 메탈릭 골드 CTA + 01·02·03 잠금 3가지 + 전체 포함 요약 2줄.
#     hold(love·work·baby — index.html PJ_HOLD 와 같은 목록)면 버튼을 숨기고
#     "이어지는 리포트는 더 좋게 다듬는 중이에요." 안내만 보여 준다.
# ---------------------------------------------------------------------------
SCREEN_TOPIC_SHORT = {"love": "연애", "wealth": "재물", "work": "일", "relation": "인연", "baby": "임신·자녀"}
SCREEN_END_TXT = {
    "love": ("그 사람의 얼굴은 아직 남아 있어요", "방금 본 그 자리에서 마주칠 사람, 어느 지역에서 만날지 9,900원에서 바로 이어져요."),
    "wealth": ("돈을 지키는 자리는 아직 남아 있어요", "방금 본 돈이 새는 이유, 어디를 막고 어디서 벌지 9,900원에서 바로 이어져요."),
    "work": ("내가 움직일 방향은 아직 남아 있어요", "방금 본 걸림돌을 넘어, 어느 쪽 회사가 맞을지 9,900원에서 바로 이어져요."),
    "relation": ("곁에 남을 사람은 아직 남아 있어요", "방금 본 사람들 사이에서 누가 귀인이 될지, 9,900원에서 바로 이어져요."),
    "baby": ("나를 채워 주는 이야기는 아직 남아 있어요", "방금 본 지치는 이유, 무엇으로 마음을 채울지 9,900원에서 바로 이어져요."),
}
# 2026-12-25 19:30 클로드 최종 승인("켜요!") — 재물·인연만 hold 해제(「9,900원으로 이어서 보기」 메탈릭 골드 버튼 ON).
# 2026-12-25 22:00 형준님 지시("여기서 바로 9900으로 갈 수 있게 해줘야 과금을 하지") — 연애(love)도 hold 해제.
#   일(work)·임신(baby)은 계속 hold(버튼 숨김 · "이어지는 리포트는 더 좋게 다듬는 중이에요." 안내).
SCREEN_HOLD_TOPICS = set()  # 2026-12-26 12-26 unified_v28 5/5 전 주제 오픈 — work 잠금 해제(빈 집합)
# 달력 쪽 까닭 한 줄 — "열두 달 가운데 {OO}의 힘이 가장 붙는 {M}월에서 골랐어요"
SCREEN_CAL_WORD = {"love": "인연", "work": "일", "baby": "아이"}
# 9,900원 PDF 실측 쪽수 (2026-12-25 deep_v18 기준 · 8/8 요약 줄 "총 N쪽 프리미엄 PDF")
SCREEN_PAGES_9900 = {"love": 37, "wealth": 42, "work": 35, "relation": 36, "baby": 37}  # 2026-12-31 base5 「내 사주 기초」 반영 (연애 37·재물 42·일 35·인연 36·baby 37)

_LOCK_SVG = ('<svg class="lk" width="14" height="16" viewBox="0 0 14 16" fill="none" xmlns="http://www.w3.org/2000/svg">'
             '<rect x="1" y="7" width="12" height="8" rx="2" stroke="#D9B66C" stroke-width="1.2"/>'
             '<path d="M4 7V5a3 3 0 0 1 6 0v2" stroke="#D9B66C" stroke-width="1.2"/>'
             '<circle cx="7" cy="11" r="1" fill="#D9B66C"/></svg>')
_CTA_ARROW = ('<svg width="15" height="15" viewBox="0 0 16 16" fill="none" style="flex:0 0 auto;opacity:.85">'
              '<path d="M3 8h10M9 4l4 4-4 4" stroke="#161108" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
_CTA_STYLE = ("position:relative;display:inline-flex;align-items:center;justify-content:center;gap:10px;padding:15px 30px;"
              "border-radius:14px;background:linear-gradient(135deg,#F3DFAC 0%,#D9B368 48%,#B5873C 100%);color:#161108;"
              "font-weight:700;font-size:15.5px;letter-spacing:0.02em;border:1px solid rgba(255,240,200,0.72);"
              "box-shadow:0 0 0 4px rgba(217,179,104,0.14),0 10px 26px rgba(200,155,76,0.28),"
              "inset 0 1px 0 rgba(255,250,232,0.85),inset 0 -2px 6px rgba(120,82,22,0.22);")


_V18_CTA_HOLD = '<div class="t990holdline">이어지는 리포트는 더 좋게 다듬는 중이에요.</div>'
_V18_CTA_OPEN = ('<div class="t990cta" style="' + _CTA_STYLE + '">9,900원으로 이어서 보기' + _CTA_ARROW + '</div>'
                 '<div class="lux-cta-sub">PDF 영구 소장 · 결제 즉시 발송</div>')


def _v18_ending_html(topic: str, items, hold: bool, total_pages: int) -> str:
    title, line = SCREEN_END_TXT.get(topic, SCREEN_END_TXT["love"])
    locks = "".join(
        '<div class="t990lock"><span class="n">%02d</span><span class="vline"></span><b>%s</b>%s</div>'
        % (i, html.escape(str(it or "").strip()), _LOCK_SVG)
        for i, it in enumerate(list(items or [])[:3], 1))
    cta = _V18_CTA_HOLD if hold else _V18_CTA_OPEN
    sum1 = "+ 열두 달 흐름 · 앞으로 다섯 해 · 내 고민 1개 풀이까지"
    sum2 = "%s 9,900원 · 약 %d쪽 프리미엄 PDF" % (SCREEN_TOPIC_SHORT.get(topic, ""), int(total_pages or 0))
    return ('<section class="pg t990next" data-k="ending"><div class="t990nextwrap">'
            '<em class="t990em">이어지는 이야기</em>'
            '<h2>' + html.escape(title) + '</h2>'
            '<p class="t990q">' + html.escape(line) + '</p>'
            + cta +
            '<div class="t990lockhd">9,900원 리포트에 더 담기는 것</div>'
            '<div class="t990locks">' + locks + '</div>'
            '<div class="t990sum">' + html.escape(sum1) + '<br><span>' + html.escape(sum2) + '</span></div>'
            '</div></section>')


def apply_live_screen_hold(data: dict) -> dict:
    """8/8 「이어지는 이야기」 잠금(hold)을 지금 SCREEN_HOLD_TOPICS 기준으로 다시 맞춘다 (2026-12-25 22:00 연애 오픈).

    주문 때 만든 screen_json 에는 그때의 hold 로 고른 8/8 아래 버튼 자리(잠금 문구 ↔ 「9,900원으로 이어서 보기」)가
    박혀 있다. 글·그림·사주 결과는 한 글자도 바꾸지 않고, 그 버튼 자리와 hold 값만 지금 기준으로 바꾼다.
    """
    if not isinstance(data, dict) or data.get("type") != "topic" or data.get("layout") != "v18":
        return data
    topic = str(data.get("topic") or "").strip().lower()
    live_hold = topic in SCREEN_HOLD_TOPICS
    if bool(data.get("hold")) == live_hold:
        return data
    old, new = (_V18_CTA_OPEN, _V18_CTA_HOLD) if live_hold else (_V18_CTA_HOLD, _V18_CTA_OPEN)
    pages = []
    swapped = 0
    for pg in (data.get("pages") or []):
        pg2 = dict(pg) if isinstance(pg, dict) else {}
        h = str(pg2.get("html") or "")
        if "t990next" in h and old in h:
            pg2["html"] = h.replace(old, new, 1)
            swapped += 1
        pages.append(pg2)
    if swapped == 0:
        return data
    out = dict(data)
    out["hold"] = live_hold
    out["pages"] = pages
    return out


_V18_SCRIPT_RX = re.compile(r"<script\b[^>]*>.*?</script\s*>", re.S | re.I)
_V18_ON_ATTR_RX = re.compile(r"\son[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", re.I)
_V18_IMG_SRC_RX = re.compile(r'(<img\b[^>]*?\bsrc\s*=\s*")([^"]*)(")', re.I)


def _v18_clean_html(raw: str, base: str) -> str:
    """deep_v18 쪽 HTML(우리 제작기 산출물) — 스크립트·이벤트 속성만 걷어내고 그림 경로만 공개 주소로 바꾼다."""
    s = str(raw or "")
    s = _V18_SCRIPT_RX.sub("", s)
    s = _V18_ON_ATTR_RX.sub("", s)

    def _src(m):
        src = m.group(2).strip()
        am = _PDF_ASSET_NAME_RX.match(src)
        if am:
            src = "%s/assets/pdf_assets/%s.jpg" % (base, am.group(1))
        return m.group(1) + src + m.group(3)

    return _V18_IMG_SRC_RX.sub(_src, s)


_V18_PHNOTE = '<p class="phnote">그림 속 두 사람은 분위기를 보여 주는 장면이에요</p>'


def _v18_add_notes(topic: str, page: dict) -> str:
    """2026-12-25 17:31 클로드 승인 조건 — 4/8 그림 아래 안내 1줄 · 달력 쪽 왜 그 달인지 까닭 1줄."""
    h = page.get("html") or ""
    head = str(page.get("head") or "")
    if topic == "love" and "인연이 있는 곳" in head and "phnote" not in h:
        m = re.search(r'(<p class="phs">.*?</p>)', h, re.S)
        if m:
            h = h[:m.end()] + _V18_PHNOTE + h[m.end():]
    if "cals2" in h and "calpick" not in h and topic in SCREEN_CAL_WORD:
        mm = re.search(r'<h3>\s*(\d{4})\s*년\s*(\d{1,2})\s*월\s*</h3>', h)
        hm = re.search(r'<h3>\s*고른 날과 이유\s*</h3>', h)
        if mm and hm:
            line = ('<p class="calpick">열두 달 가운데 %s의 힘이 가장 붙는 %d월에서 골랐어요</p>'
                    % (SCREEN_CAL_WORD[topic], int(mm.group(2))))
            h = h[:hm.start()] + line + h[hm.start():]
    return h


DEEP18_COLLECT_JS = r"""(p)=>{
  const strip=document.getElementById('strip');
  const stripCls=strip.className||'';
  const norm=s=>(s||'').replace(/\s+/g,' ').trim();
  const els=[...strip.children].filter(e=>e.classList&&e.classList.contains('pg'));
  const pages=els.map((el,i)=>{const h=el.querySelector('h2'); return {i, k:el.getAttribute('data-k')||'', month:el.getAttribute('data-month')||'', title:h?norm(h.innerText):''};});
  let r=null, fatal='';
  try{ r=pick990(p.topic, pages, {monthLeft:p.monthLeft, pregnant:!!p.pregnant}); }catch(e){ fatal=String((e&&e.message)||e); }
  if(fatal || !r || !r.pages) return {fatal: fatal||'pick990 결과 없음', err:['pick990 실패: '+(fatal||'결과 없음')], picked:[], endItems:[], css:'', stripCls:stripCls};
  const picked=[];
  for(const x of r.pages){
    if(x.end){ picked.push({end:1}); continue; }
    const el=els[x.i]; if(!el){ picked.push({end:0, missing:1}); continue; }
    const c=el.cloneNode(true);
    c.querySelectorAll('.pn').forEach(n=>n.remove());          /* 990 쪽번호 전부 제거 */
    picked.push({end:0, k:x.k||'', title:x.title||'', cls:(el.className||'').trim(), html:c.outerHTML});
  }
  let endItems=[]; let endErr='';
  try{
    const eh=ENDING.html(p.topic, window.__DEEP_Q, {hold:false});
    endItems=[...eh.matchAll(/<span>([\s\S]*?)<\/span>/g)].map(m=>m[1].replace(/<[^>]+>/g,'').trim()).filter(Boolean);
  }catch(e){ endErr=String((e&&e.message)||e); }
  let css='';
  try{
    strip.innerHTML=picked.filter(x=>x.html).map(x=>x.html).join('')
      + (picked.some(x=>x.end)?'<section class="pg t990next" data-k="ending"></section>':'');
    const used=[];
    const ok=(s)=>{ s=s.replace(/::?(before|after|first-line|first-letter|placeholder|selection|marker|backdrop|-webkit-[\w-]+|-moz-[\w-]+)/g,'').trim();
      if(!s) return false; if(/^(:root|html|body)$/i.test(s)) return true;
      /* 2026-12-25 deep_v20: PAGE.css 의 .dp 글자 크기 클래스(.dp.x/.l/.m/.s/.t/.u)는 지금 고른 쪽이 안 써도 항상 포함
         — 화면에서 글씨체가 다르면 다시 PAGE.fit 할 수 있어야 한다(없으면 클래스가 안 먹어 잘림) */
      if(/(^|[ ,>+~])\.dp(?![A-Za-z0-9_-])/.test(s)) return true;
      try{ return strip.matches(s)||!!strip.querySelector(s); }catch(e){ return false; } };
    const walk=(L)=>{ for(const rr of L){
      if(rr.type===1 && rr.selectorText){ if(rr.selectorText.split(',').some(ok)) used.push(rr.cssText); }
      else if(rr.type===4 && rr.cssRules){ const n=used.length; walk(rr.cssRules); const g=used.splice(n); if(g.length) used.push('@media '+rr.conditionText+'{\n'+g.join('\n')+'\n}'); }
    } };
    for(const ss of document.styleSheets){ let L=null; try{ L=ss.cssRules; }catch(e){} if(L) walk(L); }
    css=used.filter(x=>!/fonts2\//.test(x)).join('\n');
  }catch(e){ endErr=(endErr||'')+' css:'+e; }
  return {err:r.err||[], picked:picked, endItems:endItems, endErr:endErr, css:css, stripCls:stripCls};
}"""


def _screen_month_left() -> int:
    """이번 달 남은 날 수(KST) — pick990 의 달 쪽 고르기(15일 미만이면 다음 달 쪽)에 쓴다."""
    import datetime
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    import calendar
    last = calendar.monthrange(now.year, now.month)[1]
    return max(0, last - now.day)


def _screen_pages_9900(topic: str, order: dict) -> int:
    """990원 화면 마지막 「약 N쪽 프리미엄 PDF」 숫자 — baby 는 상태별 + 시각 유무 보정 (2026-12-31 base5).
    시각 있음: 임신 초기(4~12주) 19 · 임신 중(13주 이후·주수 없음) 21 · 기다림·시술 37
    태어난 시 모름: 자리 쪽(아이와 나 사이)이 빠져 1쪽 적다 → 18 · 20 · 36 (base5 +4 반영)."""
    if topic != "baby":
        return int(SCREEN_PAGES_9900.get(topic) or 0)
    st = str(order.get("status_label") or "").strip()
    if ("임신 중" in st) or (st == "2"):
        try:
            week = int(order.get("week") or 0)
        except Exception:
            week = 0
        pages = 19 if 0 < week <= 12 else 21
    else:
        pages = 37
    try:
        birth = order.get("birth_json")
        if isinstance(birth, str):
            birth = json.loads(birth)
        birth = birth or {}
    except Exception:
        birth = {}
    if birth.get("unknownTime") or not birth.get("time"):
        pages -= 1
    return pages


def _screen_topic_990(order: dict) -> dict:
    """2026-12-25 deep_v18 990 — 2026-12-31 base5 「내 사주 기초」 3쪽 포함 11쪽 화면(표지·기초 3쪽·핵심·이어지는 이야기)."""
    from playwright.sync_api import sync_playwright
    _ensure_ld_path()
    src = pathlib.Path(config.TOPIC_MAKER_PATH)
    if not src.exists():
        raise RuntimeError(f"topic_maker_v2.html 을 찾을 수 없습니다: {src}")
    topic = order["topic"]
    birth = json.loads(order["birth_json"]) if isinstance(order["birth_json"], str) else order["birth_json"]
    label = (config.TOPICS.get(topic) or {}).get("label") or topic
    # 990 핵심 한 장은 질문이 없다 — 제작기 빌드에는 주제 대표 질문 하나를 내부적으로 쓰고,
    # 화면 데이터에는 핵심 장만 담는다(질문·답변 페이지 미포함).
    q = (config.TOPICS.get(topic) or {}).get("sample_question") or "핵심이 궁금해요"
    st = order.get("status_label")
    pregnant = bool(("임신 중" in str(st or "")) or (str(st or "").strip() == "2"))
    month_left = _screen_month_left()
    with sync_playwright() as p:
        browser = _launch(p)
        try:
            page = browser.new_context(viewport={"width": 1200, "height": 1600}).new_page()
            page.set_default_timeout(45000)
            _block_external(page)
            page.goto(src.as_uri(), wait_until="domcontentloaded")
            page.wait_for_timeout(150)
            page.click(f'button[data-t="{topic}"]')
            page.wait_for_timeout(120)
            page.fill("#nm", order.get("customer_name") or "")
            page.fill("#yy", str(birth["y"])); page.fill("#mm", str(birth["m"])); page.fill("#dd", str(birth["d"]))
            if birth.get("calendar") == "lunar":
                page.check("#lun")
                if birth.get("leap"):
                    page.check("#leap")
            if birth.get("unknownTime") or not birth.get("time"):
                page.check("#unk")
            else:
                page.fill("#tt", str(birth["time"]))
            try:
                page.select_option("#city", label=str(birth.get("city") or "서울"))
            except Exception:
                page.select_option("#city", index=0)
            page.check("#mal" if birth.get("gender") == "male" else "#fem")
            opts = page.eval_on_selector_all("#sta option", "els=>els.map(e=>[e.value,e.textContent])")
            chosen = None
            if st is not None:
                for val, txt in opts:
                    if str(txt).strip() == str(st).strip():
                        chosen = val; break
                if chosen is None and str(st).isdigit() and 0 <= int(st) < len(opts):
                    chosen = str(int(st))
            page.select_option("#sta", chosen if chosen is not None else (opts[0][0] if opts else "0"))
            page.fill("#q1", q)
            page.click("#dr")
            page.wait_for_timeout(450)
            page.fill("#fn", order["payment_id"])
            page.click("#mk")
            page.wait_for_selector("#pr:not([disabled])", timeout=60000)
            res = page.evaluate(DEEP18_COLLECT_JS, {"topic": topic, "monthLeft": month_left, "pregnant": pregnant})
        finally:
            try:
                browser.close()
            except Exception:
                pass
    err = list(res.get("err") or [])
    if res.get("fatal") or err:
        raise RuntimeError("990 화면 생성을 멈춥니다(err): %s" % ("; ".join(str(e) for e in (err or [res.get("fatal")]))[:400]))
    if res.get("endErr"):
        raise RuntimeError("990 화면 끝쪽(이어지는 이야기)을 만들지 못했습니다: %s" % str(res.get("endErr"))[:300])
    picked = res.get("picked") or []
    ends = [x for x in picked if x.get("end")]
    missing = [x for x in picked if x.get("missing")]
    end_items = res.get("endItems") or []
    if missing or len(ends) != 1 or len(end_items) != 3:
        raise RuntimeError("990 화면 구성이 기준과 다릅니다: picked %d · ending %d · 잠금 %d · missing %d"
                           % (len(picked), len(ends), len(end_items), len(missing)))
    base = config.public_base_url().rstrip("/")
    total9000 = _screen_pages_9900(topic, order)
    hold = topic in SCREEN_HOLD_TOPICS
    pages = []
    for x in picked:
        if x.get("end"):
            pages.append({"cls": "pg t990next", "head": "이어지는 이야기",
                          "html": _v18_ending_html(topic, end_items, hold, total9000)})
        else:
            pgd = {"cls": str(x.get("cls") or "pg"), "head": str(x.get("title") or ""),
                   "html": _v18_clean_html(x.get("html") or "", base)}
            pgd["html"] = _v18_add_notes(topic, pgd)
            pages.append(pgd)
    circled = "①②③④⑤⑥⑦⑧⑨⑩"
    toc = [{"tn": circled[i] if i < len(circled) else str(i + 1), "b": (p["head"] or "표지"), "tx": ""} for i, p in enumerate(pages)]
    return {
        "type": "topic", "productId": "topic_990", "topic": topic, "topicLabel": label,
        "title": f"{label} · 핵심 한 장", "layout": "v18", "hold": hold,
        "pages": pages, "css": str(res.get("css") or ""), "stripClass": str(res.get("stripCls") or ""),
        "summary": {"label": "", "answer": "", "when": "", "lead": "", "note": "", "toc": toc},
        "notice": "화면으로 보는 핵심 풀이예요. 이 상품은 PDF를 만들지 않아요.",
    }



def _screen_dream_990(order: dict) -> dict:
    dream = json.loads(order["dream_json"]) if isinstance(order.get("dream_json"), str) else (order.get("dream") or {})
    return {
        "type": "dream", "productId": "dream_990", "title": "꿈해석 심화",
        "dream": dream,
        "message": "꿈해석 심화 화면 열람이 열렸어요. 적어 주신 꿈과 사주 정보로 심화 풀이를 이 화면에서 보여 드려요.",
        "notice": "화면으로 보는 심화 풀이예요. 이 상품은 PDF를 만들지 않아요.",
    }


def build_screen_data(order: dict) -> dict:
    """990원 3종(신년운세·꿈해석 심화·핵심 한 장)의 화면 열람 데이터(screen 타입). PDF 미생성."""
    pid = order["product_id"]
    if pid == "newyear_990":
        return _screen_newyear(order)
    if pid == "dream_990":
        return _screen_dream_990(order)
    if pid == "topic_990":
        return _screen_topic_990(order)
    raise RuntimeError(f"화면 제공 상품이 아닙니다: {pid}")


def render_for_order(order: dict, pdf_dir: pathlib.Path) -> dict:
    """PDF 상품(9,900·19,800) 하나의 PDF를 생성한다. 어떤 예외든 작업자가 잡아 실패로 기록한다."""
    pid = order["product_id"]
    if pid not in config.PDF_PRODUCT_IDS:
        raise RuntimeError(f"PDF 상품이 아닙니다(화면 제공 상품): {pid}")
    kind = order.get("_pdf_kind") or ("topic_9900" if pid == "topic_9900" else "topic_19800")
    order = dict(order, _pdf_kind=kind)
    return render_topic(order, pdf_dir / f"{order['order_token']}.pdf")
