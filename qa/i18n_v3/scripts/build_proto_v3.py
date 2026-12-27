# -*- coding: utf-8 -*-
"""live index.html (a03f802e) 사본에 언어 선택기(팔자결 로고 바로 아래 줄) + JA/EN 번역 엔진 v3 를 주입해
work/paljagyeol/i18n-v3-2026-12-27/prototype/index.html 을 만든다. (v3: 해외 가격표 · JA 히어로 간격 · t95 KO 수정안 · 임신 문구 정리)
라이브 파일(pages-repo/index.html)은 절대 수정하지 않는다."""
import json, os, hashlib, pathlib, sys, shutil

HERE = pathlib.Path('/workspace/work/paljagyeol/i18n-v3-2026-12-27')
sys.path.insert(0, str(HERE))
from proto_dict_v3 import T, CITIES, ATTRS

BASE = HERE / 'base' / 'index.a03f802e.html'
OUT = HERE / 'prototype' / 'index.html'
REPO = pathlib.Path('/workspace/work/paljagyeol/pages-repo')
BASE_MD5 = 'a03f802ea66ab59f02abb7bdccf7c2d3'

# 일본 特定商取引法 표시 초안 (JA 프로토타입 푸터에만 · lang=ja 일 때 표시). 초안이며 공개 전 법무·세무 확인 필요.
TOKUSHOHO_JA = '''<section id="pjTokushoho" hidden lang="ja">
<h2>特定商取引法に基づく表記（草案）</h2>
<dl>
<dt>販売事業者</dt><dd>Paljagyeol（팔자결）／代表 인형준（インヒョンジュン）</dd>
<dt>所在地</dt><dd>大韓民国 京畿道 龍仁市 器興区 器興駅路58番ギル 56, 306棟 3704号（駆駕洞、器興駅パークプルジオ）</dd>
<dt>連絡先</dt><dd>メール ehdxo9518@gmail.com ／ 電話 +82-508-4804-5681</dd>
<dt>販売価格</dt><dd>各商品ページに表示する価格（税込）</dd>
<dt>お支払い方法</dt><dd>PayPal（クレジットカード・PayPal残高）</dd>
<dt>引渡し時期</dt><dd>ご決済の確認後、速やかにご入力のメールアドレスへPDFをお送りします。</dd>
<dt>返品・キャンセル</dt><dd>デジタルコンテンツの性質上、ダウンロード・閲覧開始後の返金はいたしかねます。破損・未着・内容の重大な不備がある場合は、返金ポリシーに基づき全額返金いたします。</dd>
<dt>事業者登録</dt><dd>事業者登録番号 244-05-03811 ／ 通信販売業届出番号 第2026-龍仁器興-02112号</dd>
</dl>
<p class="pj-tk-note">※ 草案：公開前に法務・税務の確認と、表示内容の最終確定が必要です。</p>
</section>
'''


def main():
    html = BASE.read_text(encoding='utf-8')
    assert hashlib.md5(BASE.read_bytes()).hexdigest() == BASE_MD5, hashlib.md5(BASE.read_bytes()).hexdigest()

    # ── t95 개인정보 문구 — CHANGELOG §3 실제 저장 기준 수정안 (KO 사본 · JA/EN 사전 동시) ──
    #   라이브 KO는 무변경. 이 프로토타입(KO·JA·EN)에만 반영한다.
    T95_OLD = '무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요.'
    T95_NEW = '무료 풀이는 이 기기에서 계산하고, 적어 주신 내용은 풀이 번호를 만들 때만 써요. 창을 닫으면 화면은 사라지지만, 보관함에 담은 풀이는 이 기기에 남아요.'
    assert html.count(T95_OLD) == 3, html.count(T95_OLD)
    html = html.replace(T95_OLD, T95_NEW)

    # ── 사전 (텍스트 + 도시 + 속성) ──
    dicts = {'ja': {}, 'en': {}}
    for ko, ja, en in list(T) + list(CITIES):
        assert ko not in dicts['ja'] or dicts['ja'][ko] == ja, ko
        dicts['ja'][ko] = ja
        dicts['en'][ko] = en
    attrs = {'ja': {}, 'en': {}}
    for ko, ja, en in ATTRS:
        attrs['ja'][ko] = ja
        attrs['en'][ko] = en

    # ── 언어 선택기: '팔자결' 로고 바로 아래 줄 (형준님 08:03 추가 지시 #29951) ──
    fl = lambda c: '<img class="pj-fl" src="flags/%s.png" alt="" width="18" height="12" aria-hidden="true">' % c
    sel = ('<nav id="pjLang" class="pj-lang" aria-label="Language">'
           '<button type="button" data-pl="ko" lang="ko" aria-pressed="true">' + fl('kr') + '한국어</button>'
           '<span class="pj-lang-sep" aria-hidden="true">|</span>'
           '<button type="button" data-pl="ja" lang="ja" aria-pressed="false">' + fl('jp') + '日本語</button>'
           '<span class="pj-lang-sep" aria-hidden="true">|</span>'
           '<button type="button" data-pl="en" lang="en" aria-pressed="false">' + fl('us') + 'English</button>'
           '</nav>')
    anchor = '<div class="htop"><b>팔자결</b><button type="button" id="heroGo">무료로 보기</button></div>'
    assert html.count(anchor) == 1, html.count(anchor)
    wrapped = '<div class="pj-langwrap">' + anchor + '\n' + sel + '</div>'
    html = html.replace(anchor, wrapped, 1)

    # ── 일본 特定商取引法 표시 초안을 푸터에 주입(JA 전용, 초안) ──
    fcopy_anchor = ('<nav class="flinks2" aria-label="이용약관 및 정책"><a href="terms.html">이용약관</a>'
                    '<a href="privacy.html">개인정보 처리방침</a><a href="refund.html">환불 규정</a></nav>\n'
                    '<p class="fcopy">© <span class="yr">2026</span> 팔자결. All rights reserved.</p>')
    assert html.count(fcopy_anchor) == 1, html.count(fcopy_anchor)
    html = html.replace(fcopy_anchor, fcopy_anchor.replace('\n<p class="fcopy">', '\n' + TOKUSHOHO_JA + '<p class="fcopy">'), 1)

    # ── head 주입: 폰트·선택기 CSS(로고 아래 흐름 배치)·언어별 타이포 ──
    head_css = """
<style id="pj-i18n-proto-style">
@font-face{font-family:'Noto Sans JP';src:url('fonts/Noto_Sans_JP_wght@400.ttf') format('truetype');font-weight:400;font-display:swap}
@font-face{font-family:'Noto Sans JP';src:url('fonts/Noto_Sans_JP_wght@500.ttf') format('truetype');font-weight:500;font-display:swap}
@font-face{font-family:'Noto Sans JP';src:url('fonts/Noto_Sans_JP_wght@700.ttf') format('truetype');font-weight:700;font-display:swap}
@font-face{font-family:'Noto Serif JP';src:url('fonts/Noto_Serif_JP_wght@700.ttf') format('truetype');font-weight:700;font-display:swap}
@font-face{font-family:'Cormorant Garamond';src:url('fonts/CormorantGaramond-600.woff2') format('woff2');font-weight:400 700;font-display:swap}
@font-face{font-family:'Inter';src:url('fonts/Inter-400.woff2') format('woff2');font-weight:400 700;font-display:swap}
/* 형준님 08:03 #29951: 언어 선택기를 '팔자결' 로고 바로 아래 줄로 — 절대배치(가운데) 폐기, 흐름 배치(왼쪽 정렬) */
.pj-langwrap{display:flex;flex-direction:column;align-items:stretch;width:100%;gap:12px}
.pj-langwrap .htop{width:100%}
#pjLang.pj-lang{display:inline-flex;align-items:center;gap:1px;width:max-content;max-width:100%;margin:0;padding:3px 7px;border-radius:999px;background:rgba(7,10,20,.62);border:1px solid rgba(244,205,136,.38);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);box-shadow:0 4px 18px rgba(0,0,0,.35);white-space:nowrap;font-family:'NanumSquareRound',sans-serif;position:relative;z-index:6;align-self:flex-start}
#pjLang button{appearance:none;-webkit-appearance:none;border:0;background:transparent;color:#eadfc8;font:600 12px/1.2 'NanumSquareRound',sans-serif;letter-spacing:.01em;padding:4px 6px;border-radius:999px;opacity:.72;cursor:pointer;white-space:nowrap}
#pjLang button[aria-pressed="true"]{color:#f4cd88;opacity:1;font-weight:700;background:rgba(244,205,136,.13)}
#pjLang .pj-lang-sep{color:rgba(244,205,136,.32);font-size:11px;line-height:1}
#pjLang .pj-fl{display:inline-block;width:16px;height:11px;object-fit:cover;border-radius:2px;vertical-align:-1px;margin-right:4px;box-shadow:0 0 0 1px rgba(255,255,255,.14)}
/* 로고/선택기/아래 히어로 사이 여백 — 360·390·430 어디도 안 닿게 */
#hero .pj-langwrap{margin-bottom:10px}
/* JA 캡션 '3ページ・生まれ持ったわたし' 가 390px 카드(97px)에서 5px 넘침 → 살짝 조임 */
html[lang="ja"] #sample .samp-grid figcaption b{font-size:11px!important;letter-spacing:-.02em}
/* 해외 첫 판: 임신 주제 카드·인기 타일 숨김 (클로드 00:26 권고, 형준님 최종 결정 전 프로토타입 기본값) */
html[data-pj-overseas] #xtp button[data-t="baby"],
html[data-pj-overseas] #picks button[data-t="baby"],
html[data-pj-overseas] button.pj-poptile[data-pjtopic="baby"]{display:none!important}
/* v3(형준님 승인 #30405): 근거 3항목 목록의 '임신·아기' span도 해외에서는 숨김 (임신·아기 주제 완전 제외) */
html[data-pj-overseas] .basis3 .nw{display:none!important}
/* 일본 特定商取引法 표시 초안 (JA에서만 표시) */
#pjTokushoho{margin:18px 0 6px;padding:14px 14px 10px;border:1px solid rgba(244,205,136,.28);border-radius:12px;background:rgba(7,10,20,.45);font-size:12px;line-height:1.65;color:#d9cdbd;text-align:left}
#pjTokushoho h2{font-size:13px;color:#f4cd88;margin:0 0 8px;font-weight:700;letter-spacing:.02em}
#pjTokushoho dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:4px 10px}
#pjTokushoho dt{color:#f4cd88;white-space:nowrap;font-weight:600}
#pjTokushoho dd{margin:0;word-break:keep-all;overflow-wrap:break-word}
#pjTokushoho .pj-tk-note{margin:8px 0 0;font-size:11px;color:#b9a9a1}
/* 日本語 */
html[lang="ja"] body,html[lang="ja"] body *{font-family:'Noto Sans JP','NanumSquareRound',sans-serif !important}
html[lang="ja"] .htop b,html[lang="ja"] .hcopy h1,html[lang="ja"] .hcopy .heyebrow,html[lang="ja"] .sec-h,html[lang="ja"] .sec-eb,html[lang="ja"] .ghead .gtitle,html[lang="ja"] .foot-brand,html[lang="ja"] .pj-h1,html[lang="ja"] .rv-h,html[lang="ja"] .basis3 h3{font-family:'Noto Serif JP','Gowun Batang',serif !important}
html[lang="ja"] .hcopy h1{font-size:24px;line-height:1.31;letter-spacing:.005em}
html[lang="ja"] .hcopy .heyebrow{letter-spacing:.05em;margin-bottom:5px}
html[lang="ja"] .hcopy .hsub{margin-top:6px}
html[lang="ja"] .hcopy .hval{margin-top:8px;gap:3px}
html[lang="ja"] .hcopy .hcta{margin-top:10px}
html[lang="ja"] .htop b,html[lang="ja"] .foot-brand{font-family:'Gowun Batang','Noto Serif JP',serif !important}
/* v3 뮤즈 지적(09:06): JA 390×844 첫 화면에서 CTA 버튼 하단이 하단 탭바(top 778)에 가려짐 → JA 히어로 간격/타이포 미세 조정 */
html[lang="ja"] .hcopy{margin-top:calc(min(52vh,430px) - 96px)}
html[lang="ja"] .hcopy h1{font-size:22px;line-height:1.25}
html[lang="ja"] .hcopy .heyebrow{margin-bottom:4px}
html[lang="ja"] .hcopy .hsub{margin-top:5px}
html[lang="ja"] .hcopy .hval{margin-top:6px}
html[lang="ja"] .hcopy .hval li{line-height:1.4}
html[lang="ja"] .hcopy .hcta{margin-top:8px}
/* English */
html[lang="en"] body,html[lang="en"] body *{font-family:'Inter','Liberation Sans',sans-serif !important}
html[lang="en"] .htop b,html[lang="en"] .hcopy h1,html[lang="en"] .hcopy .heyebrow,html[lang="en"] .sec-h,html[lang="en"] .sec-eb,html[lang="en"] .ghead .gtitle,html[lang="en"] .foot-brand,html[lang="en"] .pj-h1,html[lang="en"] .rv-h,html[lang="en"] .basis3 h3{font-family:'Cormorant Garamond',Georgia,serif !important}
html[lang="en"] .hcopy h1{font-size:29px;line-height:1.14;letter-spacing:-.005em}
html[lang="en"] .hcopy .heyebrow{letter-spacing:.06em;font-size:11px;margin-bottom:5px}
html[lang="en"] .hcopy .hsub{margin-top:6px}
html[lang="en"] .hcopy .hval{margin-top:8px;gap:3px}
html[lang="en"] .hcopy .hcta{margin-top:10px}
html[lang="en"] .htop b,html[lang="en"] .foot-brand{font-family:'Cormorant Garamond','Gowun Batang',serif !important;font-size:24px}
html[lang="en"] .ghead .gtitle{letter-spacing:.005em}
html[lang="en"] .hcta{letter-spacing:.01em}
</style>
"""
    html = html.replace('</head>', head_css + '</head>', 1)

    # ── 번역 엔진 스크립트 (body 끝) ──
    script = r"""
<script id="pj-i18n-proto-engine">
(function(){
  'use strict';
  var D = __DICT__;
  var A = __ATTRS__;
  var allow = ['ko','ja','en'], lang = 'ko';
  try {
    var q = new URLSearchParams(location.search).get('lang');
    if (q && allow.indexOf(q.toLowerCase()) >= 0) lang = q.toLowerCase();
  } catch(e){}
  var SKIP = {SCRIPT:1, STYLE:1, NOSCRIPT:1, CODE:1, PRE:1};
  function norm(s){ return String(s).replace(/\s+/g,' ').trim(); }
  function dyn(core, L){
    var m;
    if (L === 'ja') {
      if ((m = /^(\d+)시$/.exec(core))) return m[1] + '時';
      if ((m = /^(\d+)분$/.exec(core))) return m[1] + '分';
    } else {
      if ((m = /^(\d+)시$/.exec(core))) return 'Hour ' + m[1];
      if ((m = /^(\d+)분$/.exec(core))) return 'Minute ' + m[1];
    }
    return null;
  }
  function inLangNav(n){
    var p = n.parentElement;
    while (p) { if (p.id === 'pjLang') return true; p = p.parentElement; }
    return false;
  }
  function visitText(node){
    var cur = node.nodeValue; if (!cur) return;
    var st = node.__pj;
    if (!st || st.shown !== cur) { st = node.__pj = { orig: cur, shown: cur }; }
    var orig = st.orig;
    var core = norm(orig);
    if (!core) return;
    var target = orig;
    if (lang !== 'ko' && D[lang]) {
      var lead = orig.match(/^\s*/)[0], trail = orig.match(/\s*$/)[0];
      var v = null;
      if (Object.prototype.hasOwnProperty.call(D[lang], core)) v = D[lang][core];
      else v = dyn(core, lang);
      if (v !== null && v !== undefined) target = lead + v + trail;
    }
    if (node.nodeValue !== target) node.nodeValue = target;
    st.shown = target;
  }
  function visitAttr(el, name){
    var cur = el.getAttribute(name); if (!cur) return;
    if (!el.__pjA) el.__pjA = {};
    var st = el.__pjA[name];
    if (!st || st.shown !== cur) { st = el.__pjA[name] = { orig: cur, shown: cur }; }
    var core = norm(st.orig), target = st.orig;
    if (lang !== 'ko' && A[lang]) {
      var v = null;
      if (Object.prototype.hasOwnProperty.call(A[lang], core)) v = A[lang][core];
      else v = dyn(core, lang);
      if (v !== null && v !== undefined) target = v;
    }
    if (el.getAttribute(name) !== target) el.setAttribute(name, target);
    st.shown = target;
  }
  var TT = {orig: document.title, shown: document.title};
  var DT = null;
  if (DT === null) { var md = document.querySelector('meta[name="description"]'); if (md) DT = {orig: md.getAttribute('content'), shown: md.getAttribute('content')}; }
  function visitDocMeta(){
    if (lang === 'ko') { document.title = TT.orig; if (DT) { var md = document.querySelector('meta[name="description"]'); if (md) md.setAttribute('content', DT.orig); } return; }
    var t = lang === 'ja' ? 'Paljagyeol（팔자결）｜八つの文字で読む四柱推命' : 'Paljagyeol — Four Pillars (BaZi) readings in your own words';
    if (document.title !== t) document.title = t;
    if (DT) { var md2 = document.querySelector('meta[name="description"]'); if (md2) md2.setAttribute('content', lang === 'ja' ? '今日の運勢は無料。2027年、運が開ける月はいつ？' : 'Today\'s fortune is free. When does your luck open in 2027?'); }
  }
  function walk(root){
    if (!root) return;
    if (root.nodeType === 3) { var pe = root.parentElement; if (pe && !SKIP[pe.tagName] && !inLangNav(root)) visitText(root); return; }
    if (root.nodeType !== 1) return;
    if (SKIP[root.tagName] || root.id === 'pjLang') return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    var n;
    while ((n = w.nextNode())) {
      var p = n.parentElement; if (!p || SKIP[p.tagName] || inLangNav(n)) continue;
      visitText(n);
    }
    var els = root.querySelectorAll('[placeholder],[aria-label],[title],[alt]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i]; if (el.closest && el.closest('#pjLang')) continue;
      for (var k = 0; k < 4; k++) { var an = ['placeholder','aria-label','title','alt'][k]; if (el.hasAttribute(an)) visitAttr(el, an); }
    }
    if (root === document.body) visitDocMeta();
  }
  var pending = false;
  function schedule(){
    if (pending) return; pending = true;
    setTimeout(function(){ pending = false; if (lang !== 'ko') walk(document.body); }, 40);
  }
  function applyMode(L){
    var o = document.documentElement;
    if (L === 'ko') o.removeAttribute('data-pj-overseas'); else o.setAttribute('data-pj-overseas', L);
    var tk = document.getElementById('pjTokushoho'); if (tk) tk.hidden = (L !== 'ja');
  }
  function setLang(L, push){
    if (allow.indexOf(L) < 0) L = 'ko';
    lang = L;
    document.documentElement.setAttribute('lang', L);
    document.documentElement.setAttribute('data-pj-lang', L);
    try { localStorage.setItem('pj_lang', L); } catch(e){}
    var btns = document.querySelectorAll('#pjLang button');
    for (var i = 0; i < btns.length; i++) btns[i].setAttribute('aria-pressed', btns[i].getAttribute('data-pl') === L ? 'true' : 'false');
    applyMode(L);
    walk(document.body);
    if (push !== false) {
      try { var u = new URL(location.href); if (L === 'ko') u.searchParams.delete('lang'); else u.searchParams.set('lang', L); history.replaceState(null, '', u.toString()); } catch(e){}
    }
    try { document.dispatchEvent(new CustomEvent('pj:proto-lang', {detail:{lang:L}})); } catch(e){}
  }
  function boot(){
    var nav = document.getElementById('pjLang');
    if (nav) nav.addEventListener('click', function(ev){ var b = ev.target.closest('button[data-pl]'); if (b) setLang(b.getAttribute('data-pl')); });
    document.documentElement.setAttribute('data-pj-proto', '2');
    setLang(lang, false);
    try { new MutationObserver(function(){ if (lang !== 'ko') schedule(); }).observe(document.body, {childList:true, subtree:true, characterData:true}); } catch(e){}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
  window.PJ_PROTO = { setLang: setLang, getLang: function(){ return lang; }, dict: D, attrs: A };
})();
</script>
"""
    script = script.replace('__DICT__', json.dumps(dicts, ensure_ascii=False, separators=(',', ':')))
    script = script.replace('__ATTRS__', json.dumps(attrs, ensure_ascii=False, separators=(',', ':')))
    assert html.count('</body>') == 1
    html = html.replace('</body>', script + '</body>', 1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding='utf-8')
    print('wrote', OUT, len(html), 'md5', hashlib.md5(OUT.read_bytes()).hexdigest())


def link_assets():
    """prototype/ 에 pages-repo 자산을 상대경로로 쓸 수 있게 링크한다(사본은 prototype/ 만)."""
    proto = HERE / 'prototype'
    for name in ['assets', 'img', 'i18n', 'qa-img']:
        dst = proto / name
        if not dst.exists(): os.symlink(REPO / name, dst)
    for name in ['done.html', 'mongsil_library.css', 'mongsil_library.js', 'privacy.html', 'refund.html',
                 'terms.html', 'reviews_section.css', 'reviews_section.js', 'robots.txt', 'sitemap.xml']:
        src = REPO / name; dst = proto / name
        if src.exists() and not dst.exists(): os.symlink(src, dst)
    fdir = proto / 'fonts'
    fdir.mkdir(exist_ok=True)
    for f in (REPO / 'fonts').glob('*'):
        dst = fdir / f.name
        if not dst.exists(): os.symlink(f, dst)
    # JA/EN 웹폰트 (v1 프로토타입에서 받아 둔 파일 그대로 복사)
    src_fonts = pathlib.Path('/workspace/work/paljagyeol/i18n-plan-2026-12-27/prototype/fonts')
    for name in ['CormorantGaramond-600.woff2', 'CormorantGaramond-700.woff2', 'Inter-400.woff2', 'Inter-600.woff2',
                 'Inter-700.woff2', 'Noto_Sans_JP_wght@400.ttf', 'Noto_Sans_JP_wght@500.ttf',
                 'Noto_Sans_JP_wght@700.ttf', 'Noto_Serif_JP_wght@700.ttf']:
        dst = fdir / name
        if not dst.exists() and (src_fonts / name).exists():
            shutil.copyfile(src_fonts / name, dst)
    # 국기 아이콘 — v1 프로토타입 flags 복사(자가 제작 18x12 PNG)
    src_flags = pathlib.Path('/workspace/work/paljagyeol/i18n-plan-2026-12-27/prototype/flags')
    dst_flags = proto / 'flags'
    if not dst_flags.exists():
        dst_flags.mkdir()
        for f in src_flags.glob('*.png'):
            (dst_flags / f.name).write_bytes(f.read_bytes())


if __name__ == '__main__':
    main(); link_assets()
