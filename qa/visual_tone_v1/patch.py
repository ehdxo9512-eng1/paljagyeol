# -*- coding: utf-8 -*-
"""팔자결 비주얼·톤 전수 개선 사본 패치 (2026-12-27 · 라이브 무변경)

입력(라이브 스냅샷 · 전체 무수정):
  - work/paljagyeol/v5-quick-pick-2026-12-27/inputs/index_v5_quick_pick.html  (md5 c3c5607f… = 라이브 index.html)
  - work/paljagyeol/pages-repo/reviews_section.css / reviews_section.js  (md5 18f7d2b0… / a1256d99… = 라이브와 동일)
  - work/paljagyeol/pages-repo/mongsil_library.css / mongsil_library.js  (md5 862265d6… / 0734b9f4… = 라이브와 동일)
산출:
  - index_tone_v1.html  (사본 · 라이브 아님 · 1차)
  - index_tone_v2.html  (사본 · 라이브 아님 · 클로드 육안 검수 수정 4건 반영)
  - reviews_section.css / reviews_section.js / mongsil_library.css / mongsil_library.js (사본용 오버라이드)
  - qa/patch_result.json (적용 건수·해시)
실행:  python3 work/paljagyeol/visual-tone-v1-2026-12-27/patch.py
"""
import hashlib
import json
import pathlib

ROOT = pathlib.Path('/workspace/work/paljagyeol')
BASE_HTML = ROOT / 'v5-quick-pick-2026-12-27/inputs/index_v5_quick_pick.html'
ASSET_DIR = ROOT / 'pages-repo'
OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')

MD5_EXPECT = {
    'index': ('c3c5607f9d6560d09bbc4926cd2477b6', 'index.html (v5)'),
    'reviews_section.css': ('18f7d2b02a78d25ba354f92bcdadf4d0', ''),
    'reviews_section.js': ('a1256d99469d8a4a9db191614bd1d804', ''),
    'mongsil_library.css': ('862265d65c2483551558b4dd3df4de22', ''),
    'mongsil_library.js': ('0734b9f4be973eb6d19def6fb9cace8b', ''),
}

result = {'edits': [], 'assets': {}}


def md5(b):
    return hashlib.md5(b).hexdigest()


def rep(html, old, new, n=1, label=''):
    """정확 일치 치환 + 개수 검증."""
    c = html.count(old)
    if c != n:
        raise SystemExit(f'[FAIL] {label}: expected {n} got {c} for {old[:80]!r}')
    result['edits'].append({'label': label, 'count': n, 'old': old[:120], 'new': new[:120]})
    return html.replace(old, new)


# ============================================================================
# 1) index.html 패치
# ============================================================================
html = BASE_HTML.read_text(encoding='utf-8')
assert md5(html.encode('utf-8')) == MD5_EXPECT['index'][0], 'base index md5 mismatch'

# ---- (1) 5쪽(내 안의 다섯 기운) — 시안 A(묵색·금박 세선 막대) 이식 + (참고) 제거 + '겉 글자만' 삭제 ----
OLD_P5X = (
    'me(ve("내 안의 다섯 기운","오행으로 보는 나")+`<p class="el-note">지장간까지 센 오행 · 합 ${(t.nh||t.n).reduce((a,b)=>a+b,0)}개</p>'
    '<div class="el">${p.ko.map((e,a)=>{var ev=(t.nh||t.n)[a];return `<div><b>${e}</b><span><i style="width:${ev?Math.max(3,ev/Math.max(...(t.nh||t.n))*100):0}%;background:var(--e${a})"></i></span><u>${ev}</u></div>`;}).join("")}</div>`+'
    '`<dl class="rw lw"><div><dt>힘의 세기</dt><dd>${["기운이 넉넉한 편","기운이 고른 편","기운이 섬세한 편"][t.str]} <small class="stx">${STX[t.str]}</small></dd></div>'
    '<div><dt>지금 균형을 보태면 좋은 기운</dt><dd>${p.ko[t.help]}(${MJ_ELH[t.help]}) <small style="opacity:.7">(참고)</small></dd></div></dl>'
    '<div class="ex"><p class="exh"><span>보탬 표시 = 지금 보태면 좋은 기운(참고)</span></p><div class="exl">${p.ko.map((e,a)=>`<p${a===t.help?\' class="on"\':\'\'} style="--c:${["#7fe0a8","#ff938a","#f4cd88","#e3e9f1","#8fb7ff"][a]}"><b>${e}(${MJ_ELH[a]})</b> ${a===t.help?\'<i>보탬</i> \':\'\'}${ELX[a]}</p>`).join("")}</div></div>'
    '<p class="sm">겉 글자만: ${p.ko.map((q,a)=>\'<span class="nw">\'+q+" "+(t.n[a])+\'</span>\').join(" · ")}</p>`,"me p5x")'
)
NEW_P5X = (
    'me(ve("내 안의 다섯 기운","오행으로 보는 나")+`<p class="el-note">지장간까지 센 오행 · 합 ${(t.nh||t.n).reduce((a,b)=>a+b,0)}개</p>'
    '<div class="oh5">${p.ko.map((e,a)=>{var ev=(t.nh||t.n)[a],M=Math.max(...(t.nh||t.n));return `<div class="oh-row"><span class="em" aria-hidden="true">${MJ_ELH[a]}</span><span class="nm"><b>${e}</b><em>${["목","화","토","금","수"][a]}</em></span><span class="bar" aria-hidden="true"><i style="width:${ev?Math.max(3,ev/M*100):0}%"></i></span><span class="num">${ev}</span></div>`;}).join("")}</div>`+'
    '`<div class="oh-sec"><p class="oh-l">힘의 세기</p><p class="oh-v">${["기운이 넉넉한 편","기운이 고른 편","기운이 섬세한 편"][t.str]}</p><p class="oh-d">${STX[t.str]}</p></div>'
    '<div class="oh-rule" aria-hidden="true"></div>'
    '<div class="oh-sec"><p class="oh-l">지금 균형을 보태면 좋은 기운</p><div class="oh-hi"><span class="em sm" aria-hidden="true" style="--tone:${[[127,179,160],[214,140,134],[212,176,112],[196,204,216],[138,159,208]][t.help].join(",")}">${MJ_ELH[t.help]}</span><b>${p.ko[t.help]}(${MJ_ELH[t.help]})</b></div></div>`+'
    '`<div class="ex"><p class="exh"><span>보탬 표시 = 지금 보태면 좋은 기운</span></p><div class="exl">${p.ko.map((e,a)=>`<p${a===t.help?\' class="on"\':\'\'} style="--c:${["#8fc4b2","#d59490","#d4b374","#d5dce5","#93a6cf"][a]}"><b>${e}(${MJ_ELH[a]})</b> ${a===t.help?\'<i>보탬</i> \':\'\'}${ELX[a]}</p>`).join("")}</div></div>`,"me p5x")'
)
html = rep(html, OLD_P5X, NEW_P5X, 1, 'p5x: 시안 A 마크업 + (참고)·겉 글자만 삭제')

# ---- (2) 3쪽(초롱 카드) — '다섯 기운 균형' 가짜/불일치 막대 블록 삭제 (6쪽 하나만 유지) ----
lines = html.split('\n')
idx = [i for i, l in enumerate(lines) if '다섯 기운 균형</b>' in l]
assert len(idx) == 1, idx
barline = lines[idx[0]]
assert barline.startswith(" +'<div class=\"mc-sec\"><p class=\"mc-h\"><b>다섯 기운 균형</b>") and barline.endswith("</div>'"), barline[:80]
result['edits'].append({'label': 'stat: 「다섯 기운 균형」 막대 블록 삭제 (3쪽)', 'count': 1, 'old': barline[:120], 'new': ''})
del lines[idx[0]]
html = '\n'.join(lines)

# ---- (3) 참고 문구 전수 제거 ----
html = rep(html, '<span class="mc-gk">곁에 두면 좋은 기운(참고)</span>', '<span class="mc-gk">곁에 두면 좋은 기운</span>', 1, 'stat: 곁에 두면 좋은 기운(참고) → (참고) 제거')
html = rep(html, "' 보태는 쪽으로 참고해요.'", "' 보태는 쪽이 좋아요.'", 4, '용신 문장: 참고해요 → 좋아요')
html = rep(html, "' 함께 참고해요.'", "' 함께 보태면 좋아요.'", 1, '용신 문장: 함께 참고해요 → 함께 보태면 좋아요')
html = rep(html, "'조후 참고: ", "'계절로 보면: ", 4, 'johuLine: 조후 참고 → 계절로 보면')
html = rep(html, '참고돼요.', '좋아요.', 2, 'johuLine: 참고돼요 → 좋아요')
html = rep(html, '섬세한지 보는 참고예요. 좋고 나쁨은 아니에요.', '섬세한지 보는 말이에요. 좋고 나쁨은 아니에요.', 3, '용어 풀이: 보는 참고예요 → 보는 말이에요')
html = rep(html, '쪽이 참고가 돼요.', '쪽이 좋아요.', 1, '6쪽: 참고가 돼요 → 좋아요')
html = rep(html, '여덟 글자 오행 배치 · 다섯 기운 균형(지장간까지 센 오행 16개) · 곁에 두면 좋은 기운(참고)',
           '여덟 글자 오행 배치 · 곁에 두면 좋은 기운', 1, '샘플 캡션: (참고)·다섯 기운 균형 문구 정리')
html = rep(html, '단정이 아니라 참고예요.', '단정이 아니에요.', 1, '직업 약한 기운 문장: 참고예요 제거')
html = rep(html, '기운 참고로 고른 날 5일 달력', '기운에 맞춰 고른 날 5일 달력', 2, '임신 유료 목록: 기운 참고로 → 기운에 맞춰')
html = rep(html, "'곁에 두면 좋은 기운(참고)은?'", "'곁에 두면 좋은 기운은?'", 1, '질문 라벨: (참고) 제거')
html = rep(html, '"기운 참고로 고른 날"', '"기운에 맞춰 고른 날"', 1, '임신 리포트 목차: 기운 참고로 → 기운에 맞춰')
html = rep(html, 'var pre="곁에 두면 좋은 기운(참고)  "', 'var pre="곁에 두면 좋은 기운  "', 1, '초롱카드 저장 그림 라벨: (참고) 제거')
html = rep(html, '전통 해몽을 바탕으로 한 참고 풀이예요.', '전통 해몽을 바탕으로 한 풀이예요.', 1, '해몽 안내: 참고 풀이예요 → 풀이예요')

# ---- (4) 7쪽(만세력 명식표) — 전문 용어(월령 득령·투간·건록격 등) 한 번에 접기 + (참고) 제거 ----
OLD_MST = '\n'.join([
    ' h+=\'<div class="mxr mx-st"><b>\'+c.st.label+\' <small class="mxs-gap">참고</small></b><details class="mstd" open><summary><span class="ms-c">근거 보기</span><span class="ms-o">근거 접기</span></summary><p>\'+c.st.reason+\'<br>\'+c.st.short+(c.unknown?\' <span class="mx-note">시각을 알면 달라질 수 있어요.</span>\':\'\')+\'</p></details></div>\';',
    ' h+=\'<div class="mxr mx-y"><b>곁에 두면 좋은 기운</b> <small class="mxs-gap">참고</small><br>지금 균형을 보태면 좋은 기운은 \'+MJ_ELN(c.help)+\' 쪽으로, 함께 돕는 흐름은 \'+MJ_ELN(c.hui)+\', 지나치면 부담이 될 수 있는 흐름은 \'+MJ_ELN(c.gi)+\' 쪽으로 살펴봐요. \'+c.yongWhy+\'</div>\';',
    ' h+=\'<div class="mxr mx-jh"><b>조후 참고(한난조습)</b> \'+c.johuLine.replace("조후 참고: ","")+\'</div>\';',
    ' h+=\'<div class="mxr mx-gy"><details class="mstd" open><summary><span class="ms-c">태어난 달로 보는 타고난 틀</span><span class="ms-o">타고난 틀 접기</span></summary><p>\'+c.gyeok+\'</p></details></div>\';',
])
NEW_MST = '\n'.join([
    ' h+=\'<details class="fold mstfold"><summary><span class="fold-t">명식표 더 읽기 · 용어와 근거</span></summary><div class="mstfold-b">\';',
    ' h+=\'<div class="mxr mx-st"><b>\'+c.st.label+\'</b><p class="mxp">\'+c.st.reason+\'<br>\'+c.st.short+(c.unknown?\' <span class="mx-note">시각을 알면 달라질 수 있어요.</span>\':\'\')+\'</p></div>\';',
    ' h+=\'<div class="mxr mx-y"><b>곁에 두면 좋은 기운</b><p class="mxp">지금 균형을 보태면 좋은 기운은 \'+MJ_ELN(c.help)+\' 쪽으로, 함께 돕는 흐름은 \'+MJ_ELN(c.hui)+\', 지나치면 부담이 될 수 있는 흐름은 \'+MJ_ELN(c.gi)+\' 쪽으로 살펴봐요. \'+c.yongWhy+\'</p></div>\';',
    ' h+=\'<div class="mxr mx-jh"><b>계절로 보면(한난조습)</b> \'+c.johuLine.replace("계절로 보면: ","")+\'</div>\';',
    ' h+=\'<div class="mxr mx-gy"><b>태어난 달로 보는 타고난 틀</b><p class="mxp">\'+c.gyeok+\'</p></div>\';',
    ' h+=\'</div></details>\';',
])
html = rep(html, OLD_MST, NEW_MST, 1, 'mst: 전문 용어 4블록 → 접기 1개(기본 접힘) · (참고) 제거 · 조후 참고 → 계절로 보면')

# ---- (5) 12쪽(열두 달 높낮이) — 가짜 회색 막대(NL_H) 제거 → 13·14쪽과 같은 가린 글 판(mzPane) ----
OLD_MZ13 = '\n'.join([
    '  var NL_H=[72,78,84,86,82,76,70,67,69,75,81,85];',
    '  var cols=NL_H.map(function(hh){',
    '   return \'<div class="mz-col nl" aria-hidden="true"><div class="mz-track"><i style="height:\'+hh+\'%"></i></div><span class="mz-mo">월</span></div>\';}).join("");',
    '  X+=\'<section class="pg dk me mz mz13"><div class="glow"></div><div class="mz-wrap"><header><h2>\'+P.p12[0]+\'</h2></header><p class="mz-line">\'+P.p12[1]+\'</p><div class="mz-chart" role="img" aria-label="앞으로 열두 달 월별 흐름 그래프 · 달 이름과 값은 가려 두었어요">\'+cols+lkCenter("9,900원에서 더 보기")+\'</div><p class="mz-leg">달 이름과 밝은 달은 유료 풀이에서 열려요</p></div></section>\';',
])
NEW_MZ13 = '  X+=\'<section class="pg dk me mz mz13"><div class="glow"></div><div class="mz-wrap"><header><h2>\'+P.p12[0]+\'</h2></header><p class="mz-line">\'+P.p12[1]+\'</p>\'+mzPane(4,8,"9,900원에서 더 보기")+\'</div></section>\';'
html = rep(html, OLD_MZ13, NEW_MZ13, 1, 'mz13: NL_H 가짜 막대 → mzPane 가린 글 판')

# ---- (6) 14쪽(달마다의 흐름과 할 일) — 고장처럼 보이는 스켈레톤 달 행 → 가린 글 판(mzPane) 통일 ----
OLD_MZ14 = '\n'.join([
    ' if((BABY&&!PB2)||"love"===n||"work"===n){',
    '  var rows="",sum="";',
    '  if(typeof pjY!=="undefined"&&pjY&&pjY.length===12){',
    '   var cnt={top:0,up:0,keep:0,rest:0};',
    '   rows=pjY.map(function(m,i){var V=pjVerdict(m);',
    '    if(V.rank===1)cnt.top++;else if(V.tone==="up")cnt.up++;else if(V.tone==="rest")cnt.rest++;else cnt.keep++;',
    '    var mo0=new Date(m.from).getUTCMonth()+1;',
    '    return \'<li class="mz-row nl"><div class="mz-rh"><b>\'+mo0+\'월</b><span class="mz-tb-sk" aria-hidden="true"></span></div><div class="mz-rb" aria-hidden="true"><i class="mz-sk" style="width:\'+(78+(i*7)%18)+\'%"></i></div></li>\';}).join("");',
    '   sum=\'<p class="mz-sum"><span class="mz-sg">힘이 붙는 달 \'+(cnt.top+cnt.up)+\'개</span> · <span class="mz-sg">이어 가기 좋은 달 \'+cnt.keep+\'개</span> · <span class="mz-sg">잠시 지키는 달 \'+cnt.rest+\'개</span></p>\';',
    '  }',
    '  X+=\'<section class="pg dk me mz mz14"><div class="glow"></div><div class="mz-wrap"><header><h2>\'+P.p14[0]+\'</h2></header><p class="mz-line">\'+P.p14[1]+\'</p>\'+sum+\'<ul class="mz-rows"><li class="lk-li" aria-hidden="true">\'+lkCenter("19,800원에서 더 보기")+\'</li>\'+rows+\'</ul><p class="mz-note">월운 간지가 원국과 맺는 관계로 본 달마다의 흐름이에요</p></div></section>\';',
    ' }else{',
    '  X+=\'<section class="pg dk me mz mz14"><div class="glow"></div><div class="mz-wrap"><header><h2>\'+P.p14[0]+\'</h2></header><p class="mz-line">\'+P.p14[1]+\'</p>\'+mzPane(3,9,"19,800원에서 더 보기")+\'</div></section>\';',
    ' }',
])
NEW_MZ14 = ' X+=\'<section class="pg dk me mz mz14"><div class="glow"></div><div class="mz-wrap"><header><h2>\'+P.p14[0]+\'</h2></header><p class="mz-line">\'+P.p14[1]+\'</p>\'+mzPane(3,9,"19,800원에서 더 보기")+\'</div></section>\';'
html = rep(html, OLD_MZ14, NEW_MZ14, 1, 'mz14: 스켈레톤 달 행 → mzPane 가린 글 판')

# ---- (7) 10쪽 그림(재물=금빛 초롱 thumb_wealth · 직업=일·이직 thumb_work) / 17쪽 그림(초롱 하늘 1장 통일) ----
html = rep(html, 'X+=he("guide_thread","<div class=\\"mz-wrap\\"><h2 class=\\"mz-t\\">"+P.p9[0]',
           'X+=he("wealth"===n?"mz9_wealth":"work"===n?"mz9_work":"guide_thread","<div class=\\"mz-wrap\\"><h2 class=\\"mz-t\\">"+P.p9[0]',
           1, 'mz9: 재물·직업 그림 교체 (thumb_wealth / thumb_work)')
html = rep(html, 'X+=he(("love"===n&&"m"===m("lik").value)?"veil_love_neutral":"veil_"+n,"<div class=\\"mz-wrap\\"><h2 class=\\"mz-t veil-t\\">"',
           'X+=he("veil_love_neutral","<div class=\\"mz-wrap\\"><h2 class=\\"mz-t veil-t\\">"',
           1, 'mz16: 뿌연 veil_* → 또렷한 초롱 하늘(veil_love_neutral) 1장 통일')
html = rep(html, 'se={guide_cover:"img/guide_cover.jpg",',
           'se={mz9_wealth:"img/thumb_wealth_350.webp",mz9_work:"img/thumb_work_350.webp",guide_cover:"img/guide_cover.jpg",',
           1, 'se: mz9_wealth / mz9_work 이미지 등록')
html = rep(html, '#strip>.pg[data-im="guide_thread"],#strip>.pg[data-im="guide_work"],#strip>.pg[data-im="guide_baby"]{width:390px',
           '#strip>.pg[data-im="guide_thread"],#strip>.pg[data-im="guide_work"],#strip>.pg[data-im="guide_baby"],#strip>.pg[data-im="mz9_wealth"],#strip>.pg[data-im="mz9_work"]{width:390px',
           1, 'desktop: 새 data-im 도 390 비율 유지 목록에 추가')

# ---- (8) 빨간 하트 그림글자 ❤️ → 금빛 초롱 SVG (신년 작은 카드 + 신년 첫 화면) ----
LANTERN_SYMBOL = ('<symbol id="pj-ic-lantern" viewBox="0 0 24 24">'
                  '<path d="M12 1.6v1.9" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>'
                  '<path d="M8.7 3.5h6.6v1.9H8.7z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>'
                  '<path d="M8.1 5.4h7.8c.7 0 1.2.5 1.2 1.2l1 9.4c.1.8-.5 1.5-1.3 1.5H7.2c-.8 0-1.4-.7-1.3-1.5l1-9.4c0-.7.5-1.2 1.2-1.2z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>'
                  '<path d="M6.5 11.3h11M12 5.6v11" fill="none" stroke="currentColor" stroke-width="1.1" opacity=".7"/>'
                  '<path d="M9.4 17.5h5.2v1.7H9.4z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>'
                  '<path d="M12 19.2v2.2M10.4 19.4v2.6M13.6 19.4v2.6" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>'
                  '</symbol>')
assert html.count('<symbol id="pj-ic-kakao"') == 1
i_k = html.find('</symbol>', html.find('<symbol id="pj-ic-kakao"')) + len('</symbol>')
html = html[:i_k] + '\n    ' + LANTERN_SYMBOL + html[i_k:]
result['edits'].append({'label': 'svg: 금빛 초롱 심볼 pj-ic-lantern 추가', 'count': 1, 'old': '', 'new': 'pj-ic-lantern'})
html = rep(html, '<span class="gqs">커피 한 잔 값으로 보는 2027 나의 운세 ❤️</span>',
           '<span class="gqs">커피 한 잔 값으로 보는 2027 나의 운세<svg class="ny-lt" aria-hidden="true" focusable="false"><use href="#pj-ic-lantern"/></svg></span>',
           1, '신년 작은 카드: ❤️ → 금빛 초롱')
html = rep(html, '<p class="ov-sub">커피 한 잔 값으로 보는 2027 나의 운세 ❤️<br>',
           '<p class="ov-sub">커피 한 잔 값으로 보는 2027 나의 운세<svg class="ny-lt" aria-hidden="true" focusable="false"><use href="#pj-ic-lantern"/></svg><br>',
           1, '신년 첫 화면: ❤️ → 금빛 초롱')

# ---- (9) 보관함 정적 라벨: 필터 칩 '0' 기계 표기 제거 (JS 와 함께) ----
for lab in ['전체', '화면', 'PDF', '무료']:
    old = f'>{lab} 0</button>'
    html = rep(html, old, f'>{lab}</button>', 1, f'보관함 필터 칩 정적 라벨: {lab} 0 → {lab}')

# ---- (10) CSS 블록 주입 (head 끝) ----
TONE_CSS = r'''
<style id="tonev1">
/* ============================================================================
   2026-12-27 visual-tone-v1 — 상·중·하 비주얼·톤 전수 개선 (사본 전용 · 라이브 무변경)
   ① 5쪽 다섯 기운: 묵색·금박 세선 막대(시안 A) ② 7쪽 명식표: 접기·저채도 ③ 12·14쪽 가린 글 판
   ④ 전 화면 12px 이상 ⑤ 990원 카드 한 줄 하나 ⑥ 빨간 하트 → 금빛 초롱
   ============================================================================ */
/* ── 5쪽(내 안의 다섯 기운) — 시안 A: 묵색·금박 세선 막대 ── */
#strip .pg.p5x>header .eb2{display:flex;align-items:center;justify-content:center;gap:9px;letter-spacing:.22em}
#strip .pg.p5x>header .eb2::before,#strip .pg.p5x>header .eb2::after{content:"";display:block;width:40px;height:1px;background:linear-gradient(90deg,rgba(229,191,135,0),rgba(229,191,135,.62))}
#strip .pg.p5x>header .eb2::after{transform:scaleX(-1)}
#strip .pg.p5x>header h2{letter-spacing:.012em;text-shadow:0 1px 18px rgba(244,205,136,.10)}
#strip .pg.p5x>.el-note{display:flex;align-items:center;gap:10px;margin:14px 0 0;font-size:12px;line-height:1.4;color:#a99a92;letter-spacing:.02em}
#strip .pg.p5x>.el-note::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,rgba(229,191,135,.24),rgba(229,191,135,0))}
#strip .pg.p5x .oh5{display:grid;row-gap:13px;margin:20px 0 0}
#strip .pg.p5x .oh5 .oh-row{display:grid;grid-template-columns:30px 62px minmax(0,1fr) 22px;align-items:center;column-gap:10px;min-height:42px;padding:0}
#strip .pg.p5x .oh5 .oh-row:nth-child(1){--tone:127,179,160;--b1:#23524c;--b2:#5a9788;--b3:#8fc4b2}
#strip .pg.p5x .oh5 .oh-row:nth-child(2){--tone:214,140,134;--b1:#662833;--b2:#a85d63;--b3:#d59490}
#strip .pg.p5x .oh5 .oh-row:nth-child(3){--tone:212,176,112;--b1:#6b5124;--b2:#a98649;--b3:#d4b374}
#strip .pg.p5x .oh5 .oh-row:nth-child(4){--tone:196,204,216;--b1:#6b7380;--b2:#a3acb9;--b3:#d5dce5}
#strip .pg.p5x .oh5 .oh-row:nth-child(5){--tone:138,159,208;--b1:#263860;--b2:#566b9e;--b3:#93a6cf}
#strip .pg.p5x .em{flex:none;display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;font:600 13.5px/1 "Noto Serif KR","Noto Serif CJK KR",serif;font-style:normal;color:rgb(var(--tone,244,205,136));border:1px solid rgba(var(--tone,244,205,136),.52);background:radial-gradient(circle at 50% 30%,rgba(var(--tone,244,205,136),.20),rgba(var(--tone,244,205,136),.04) 62%,transparent 100%);box-shadow:inset 0 0 0 1px rgba(244,205,136,.05),0 0 12px rgba(var(--tone,244,205,136),.10)}
#strip .pg.p5x .em.sm{width:24px;height:24px;font-size:12px}
#strip .pg.p5x .oh5 .nm{display:flex;align-items:baseline;white-space:nowrap;font-size:14px;line-height:1.2}
#strip .pg.p5x .oh5 .nm b{font-weight:700;color:#f7ece4;letter-spacing:.01em}
#strip .pg.p5x .oh5 .nm em{font-style:normal;font-size:12px;font-weight:500;color:#b59d97;letter-spacing:.03em}
#strip .pg.p5x .oh5 .nm em::before{content:"·";margin:0 4px 0 3px;color:#8a7c74}
#strip .pg.p5x .oh5 .bar{position:relative;display:block;height:6px;border-radius:999px;background:rgba(255,255,255,.065);box-shadow:inset 0 0 0 1px rgba(229,191,135,.10)}
#strip .pg.p5x .oh5 .bar i{position:absolute;left:0;top:0;bottom:0;display:block;min-width:0;border-radius:999px;background:linear-gradient(90deg,var(--b1) 0%,var(--b2) 62%,var(--b3) 100%);box-shadow:0 0 10px rgba(var(--tone),.16)}
#strip .pg.p5x .oh5 .bar i::after{content:"";position:absolute;right:0;top:50%;width:4px;height:4px;transform:translate(50%,-50%) rotate(45deg);background:#f4cd88;border-radius:1px;box-shadow:0 0 7px rgba(244,205,136,.75)}
#strip .pg.p5x .oh5 .bar i[style*="width:0%"]::after{display:none}
#strip .pg.p5x .oh5 .bar i[style*="width:100%"]::after{transform:translate(-1px,-50%) rotate(45deg)}
#strip .pg.p5x .oh5 .num{font:700 18.5px/1 Hahmlet,serif;color:#f4cd88;text-align:right;font-variant-numeric:tabular-nums lining-nums;text-shadow:0 0 14px rgba(244,205,136,.28)}
#strip .pg.p5x .oh-sec{margin:22px 0 0;text-align:center}
#strip .pg.p5x .oh-l{display:flex;align-items:center;justify-content:center;gap:9px;margin:0;font-size:12px;font-weight:700;letter-spacing:.14em;line-height:1.4;color:#e5bf87}
#strip .pg.p5x .oh-l::before,#strip .pg.p5x .oh-l::after{content:"";width:22px;height:1px;background:rgba(229,191,135,.42)}
#strip .pg.p5x .oh-v{margin:6px 0 0;font:700 20px/1.4 Hahmlet,serif;color:#fff8f0;letter-spacing:.01em}
#strip .pg.p5x .oh-d{margin:6px auto 0;max-width:302px;font-size:13.5px;line-height:1.68;letter-spacing:-.01em;color:#e2cfc4;text-wrap:pretty}
#strip .pg.p5x .oh-rule{position:relative;height:1px;margin:20px 0 0;background:linear-gradient(90deg,rgba(229,191,135,0),rgba(229,191,135,.30) 18%,rgba(229,191,135,.30) 82%,rgba(229,191,135,0))}
#strip .pg.p5x .oh-rule::after{content:"";position:absolute;left:50%;top:50%;width:4px;height:4px;transform:translate(-50%,-50%) rotate(45deg);background:#f4cd88;opacity:.8;box-shadow:0 0 7px rgba(244,205,136,.55)}
#strip .pg.p5x .oh-hi{display:flex;align-items:center;justify-content:center;gap:9px;margin:11px auto 0;width:max-content;min-width:158px;padding:11px 20px 11px 16px;border:1px solid rgba(229,191,135,.50);border-radius:12px;background:linear-gradient(180deg,rgba(244,205,136,.10),rgba(244,205,136,.02) 70%,rgba(244,205,136,.05));box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 8px 22px rgba(0,0,0,.28)}
#strip .pg.p5x .oh-hi b{font:700 18.5px/1.2 Hahmlet,serif;color:#f4cd88;letter-spacing:.02em}
#strip .pg.p5x .fold.exfold{margin-top:22px;border-top:0;padding-top:0}
#strip .pg.p5x .exh span{font-size:12px;color:#b59d97}
#strip .pg.p5x .exl p i{font-size:12px;line-height:1.3;padding:1px 6px 2px}
/* ── 7쪽 명세표: 형광 연두·분홍 → 저채도 오방색(시안 A 톤) + 접기 내부 문단 ── */
#strip .pg.mst .mx-e0{color:#8fc4b2}
#strip .pg.mst .mx-e1{color:#d59490}
#strip .pg.mst .mx-e4{color:#93a6cf}
#strip .pg.mst .mstfold .mxr .mxp{margin:4px 0 0;font-size:12.5px;line-height:1.65;color:var(--bodyc)}
#strip .pg.mst .fold.mstfold{margin-top:14px}
#strip .pg.mst .mstfold-b{margin-top:2px}
/* ── 990원 카드 점 목록: 한 줄에 하나씩 ── */
#lock #prcards .pc>ul.pd{clip-path:none!important;-webkit-clip-path:none!important;margin:8px 0 0 0!important;padding:0!important}
#lock #prcards .pc>ul.pd>li{display:block!important;white-space:normal!important;padding:4px 0!important;font-size:14.5px!important;line-height:1.55!important;color:#efe3d6!important;letter-spacing:-.01em!important;text-align:left!important;word-break:keep-all!important}
/* ── 빨간 하트 → 금빛 초롱 ── */
.ny-lt{display:inline-block;width:1.08em;height:1.08em;margin-left:3px;vertical-align:-.2em;color:#f4cd88;filter:drop-shadow(0 0 5px rgba(244,205,136,.55))}
/* ── 12px 미만 금지 (전 화면) ── */
#strip .pg .st-eight{font-size:12px}
#strip .pg.stat .mc-h span{font-size:12px}
#strip .pg.stat .mc-cell i{font-size:12px}
#strip .pg.stat .mc-pil{font-size:12px}
#strip .pg.stat .mc-rl{font-size:12px}
#strip .pg.stat .mc-note{font-size:12px}
#strip .pg.stat .st-tag{font-size:12px}
#strip .pg.stat .st-date{font-size:12px}
#strip .pg.stat .mc-gk{font-size:12px}
#strip .pg.stat .mc-good p{font-size:12.5px}
#strip .pg.stat .mc-good p span{font-size:12px}
#strip .pg.stat .st-note{font-size:12px}
#strip .pg.stat .st-bound{font-size:12.5px}
#strip .pg.mst .mx-s i{font-size:12px!important;height:19px!important;line-height:19px!important}
#strip .pg.mst .mx-j i{font-size:12.5px!important}
#strip .pg.mst .mx-j span{font-size:12px!important}
#strip .pg.mst .mx-j u{font-size:12px!important}
#strip .pg.mst .mxr small{font-size:12px}
#strip .pg.p4 .cho-n{font-size:12px}
#lock .ptoc summary .ptoc-sub{font-size:12px!important}
#lock .ptoc3{font-size:12.5px}
#lock .pnote{font-size:12px}
#lock #prcards .pc[data-i="2"] .prec{font-size:12px!important}
/* ── 하단 탭바가 푸터 로고를 가리지 않게 안전 여백 (실측 390×844: 30px → 50px+) ── */
body.has-tabbar #app{padding-bottom:calc(120px + env(safe-area-inset-bottom))}
body.has-tabbar #app.landing #below{padding-bottom:calc(12px + env(safe-area-inset-bottom))}
/* ── 홈·공통 ── */
.hcopy .heyebrow{font-size:12px}
.gq .gqic,.gq.gqfree .gqnew .gqic,.gq.gqfree .gqtoday .gqic{font-size:12px}
.gdg label{font-size:12px}
p.gnote,.gnote,.gnote b,.gnote2{font-size:12.5px}
.reqdot{font-size:12px}
.samp-grid figcaption .s1,.samp-grid figure figcaption .s1,#sample .samp-grid figcaption .s1{font-size:12px!important}
.bexample small{font-size:12px}
.foot .foot-brand span{font-size:12px}
.bizinfo3 p,.foot .bizinfo3 p,.lockfoot .bizinfo3 p,.bizinfo3 a,.foot .bizinfo3 a,.lockfoot .bizinfo3 a,.bizinfo3 span,.bizinfo3 .tel,.bizinfo3 .nw,.bizinfo3 .host{font-size:12px!important}
.fcopy,.foot p.fcopy,#lock p.fcopy,.lockfoot p.fcopy,.fcopy .yr{font-size:12px}
.ov-eb,.ny-wrap .ov-eb{font-size:12px}
.ov-dg label,.ov-dg label span{font-size:12px}
.ov-gtime .ov-tlab{font-size:12px}
.clk-out,.clk-out.none{font-size:12px}
.clk-cap{font-size:12px}
.clk-n{font-size:12px}
.clk-n.clk-mn{font-size:12px}
</style>
'''
assert html.count('</body>') == 1
html = html.replace('</body>', TONE_CSS + '</body>')
result['edits'].append({'label': 'body 끝: <style id="tonev1"> 주입 (본문 뒤쪽 <style> 들보다 뒤 → 우선 적용)', 'count': 1, 'old': '</body>', 'new': '<style id="tonev1">…</style></body>'})

(OUT / 'index_tone_v1.html').write_text(html, encoding='utf-8')
result['html'] = {'bytes': len(html.encode('utf-8')), 'md5': md5(html.encode('utf-8')), 'lines': html.count('\n') + 1}


# ============================================================================
# 1-B) visual-tone-v2 — 클로드(`1586706473004830823`) 육안 검수 수정 4건 (사본 전용)
#      index_tone_v1.html(e32422b0) 위에 반영 → index_tone_v2.html
# ============================================================================

# ---- (v2-1) 12/16(리스트 13쪽) 가린 판 위에 진짜 내 달 숫자 14px 되살리기 ----
#  v5 14/16에 있던 계산(힘이 붙는 달 = rank1 + tone up / 이어 가기 좋은 달 = keep / 잠시 지키는 달 = rest)을
#  mz13(열두 달) else 분기에서 같은 pjY·pjVerdict로 다시 계산한다. PB2(임신 중 '앞으로 다섯 해' 장)는 달 그래프가 아니므로 제외.
OLD_MZPANE_FN = '\n'.join([
    'function mzPane(n,lines,cap){',
    " var W=[86,72,92,60,78,54,88,66],h='';",
    " for(var i=0;i<lines;i++)h+='<i class=\"mz-sk\" style=\"width:'+W[(n+i)%W.length]+'%\"></i>';",
    " return '<div class=\"mz-pane\" aria-hidden=\"true\">'+'<i class=\"mz-pix\"></i>'+h+(cap?lkCenter(cap):'')+'</div>';",
    '}',
])
MZ_SUM13_FN = (
    'function mzSum13(){try{if(typeof pjY==="undefined"||!pjY||pjY.length!==12)return "";'
    'var c={up:0,keep:0,rest:0};'
    'pjY.forEach(function(m){var V=pjVerdict(m);if(V.rank===1||V.tone==="up")c.up++;else if(V.tone==="rest")c.rest++;else c.keep++;});'
    'if(c.up+c.keep+c.rest!==12)return "";'
    'return \'<p class="mz-sum mz-sum13"><span class="mz-sg">힘이 붙는 달 <b>\'+c.up+\'</b>개</span> <span class="mz-sg">· 이어 가기 좋은 달 <b>\'+c.keep+\'</b>개</span> <span class="mz-sg">· 잠시 지키는 달 <b>\'+c.rest+\'</b>개</span></p>\';'
    '}catch(e){return "";}}'
)
html = rep(html, OLD_MZPANE_FN, OLD_MZPANE_FN + '\n' + MZ_SUM13_FN, 1, 'v2-1: mzSum13() 함수 추가 (pjY·pjVerdict 로 12달 개수 계산)')
MZ13_LINE = ('  X+=\'<section class="pg dk me mz mz13"><div class="glow"></div><div class="mz-wrap"><header><h2>\'+P.p12[0]+\'</h2></header>'
             '<p class="mz-line">\'+P.p12[1]+\'</p>\'+mzPane(4,8,"9,900원에서 더 보기")+\'</div></section>\';')
OLD_MZ13_BLOCK = ' if(PB2){\n' + MZ13_LINE + '\n }else{\n' + MZ13_LINE + '\n }'
NEW_MZ13_LINE = MZ13_LINE.replace("'</p>'+mzPane(4,8", "'</p>'+mzSum13()+mzPane(4,8")
assert NEW_MZ13_LINE != MZ13_LINE
NEW_MZ13_BLOCK = ' if(PB2){\n' + MZ13_LINE + '\n }else{\n' + NEW_MZ13_LINE + '\n }'
html = rep(html, OLD_MZ13_BLOCK, NEW_MZ13_BLOCK, 1, 'v2-1: 12/16(열두 달) 가린 판 위에 mzSum13() 숫자 줄 삽입')

# ---- (v2-2) 2/16(리스트 3쪽) 맨 아래 문구 삭제 ----
html = rep(html, " +'<p class=\"st-note\">점수·퍼센트가 아닌 다섯 기운 개수와 균형만 보여 드려요</p>'\n", '', 1,
           'v2-2: 2/16 맨 아래 「점수·퍼센트가 아닌…」 st-note 줄 삭제')

# ---- (v2-3) 정직 문구 교체 2곳 ----
html = rep(html, '<p class="pj-sub">지금 가장 많이 찾는 풀이예요</p>',
           '<p class="pj-sub">요즘 이런 이야기를 풀어 드려요</p>', 1, 'v2-3a: 인기 화면 부제 교체')
html = rep(html, '<span class="pj-cb"><strong>임신·아기</strong><em>아이 기운이 가장 강한 때</em></span>',
           '<span class="pj-cb"><strong>임신·아기</strong><em>아이 소식이 가까워지는 때</em></span>', 1,
           'v2-3b: 임신·아기 타일 한 줄 교체')

# ---- (v2-4) 5/16 하단 강조 박스 한자 원형 엠블럼 세로 중앙 + mz13 숫자 줄 CSS ----
TONE_V2_CSS = r'''
<style id="tonev2">
/* ============================================================================
   2026-12-27 visual-tone-v2 — 클로드 육안 검수 수정 4건 (사본 전용 · 라이브 무변경)
   ① 12/16 가린 판 위 진짜 내 달 숫자 14px ② 2/16 맨 아래 문구 삭제 ③ 인기·임신 문구 교체
   ④ 5/16 「나무(木)」 강조 박스 원형 엠블럼 세로 중앙
   ============================================================================ */
/* ④ 5/16 하단 강조 박스(.oh-hi) — v5의 옛 `.sm` 규칙(margin-top:14px)이 `.em.sm` 에 걸려 원이 7px 아래로 내려가 있던 것 제거 */
#strip .pg.p5x .oh-hi .em.sm{display:inline-flex;align-items:center;justify-content:center;margin:0;padding:0;line-height:1;text-align:center;color:rgb(var(--tone,244,205,136));flex:none;transform:translateY(1.4px)}
#strip .pg.p5x .oh-hi b{display:block;line-height:1.2}
/* ① 12/16 가린 글 판 위 — 진짜 내 달 숫자(14px) */
#strip .pg.mz.mz13 .mz-sum.mz-sum13{display:block;margin:14px 0 0;padding:0;border:0;border-radius:0;background:none;font-size:14px;line-height:1.55;font-weight:600;color:#eedcc8;text-align:center;word-break:keep-all;letter-spacing:.005em;text-shadow:0 1px 6px rgba(5,7,15,.8)}
#strip .pg.mz.mz13 .mz-sum13 .mz-sg{display:inline-block;white-space:nowrap}
#strip .pg.mz.mz13 .mz-sum13 b{font:800 15px/1 Hahmlet,serif;color:#f4cd88;margin:0 1px;text-shadow:0 0 10px rgba(244,205,136,.28)}
</style>
'''
assert html.count('</body>') == 1
html_v2 = html.replace('</body>', TONE_V2_CSS + '</body>')
result['edits'].append({'label': 'v2-4: body 끝 <style id="tonev2"> 주입 (oh-hi 엠블럼 중앙 · mz-sum13 14px)', 'count': 1, 'old': '</body>', 'new': '<style id="tonev2">…</style></body>'})

(OUT / 'index_tone_v2.html').write_text(html_v2, encoding='utf-8')
result['html_v2'] = {'bytes': len(html_v2.encode('utf-8')), 'md5': md5(html_v2.encode('utf-8')), 'lines': html_v2.count('\n') + 1}
result['v2_fixes'] = ['v2-1 mz13 가린 판 위 14px 달 숫자(mzSum13)', 'v2-2 stat st-note 삭제',
                      'v2-3 인기 부제·임신 아기 한 줄', 'v2-4 oh-hi .em.sm 중앙 정렬']


# ============================================================================
# 2) reviews_section.css / .js — 후기 '모양'만 (글·별점·날짜 데이터 무변경)
# ============================================================================
rv_css = (ASSET_DIR / 'reviews_section.css').read_text(encoding='utf-8')
assert md5(rv_css.encode('utf-8')) == MD5_EXPECT['reviews_section.css'][0]
RV_CSS_ADD = r'''
/* ============================================================================
   2026-12-27 visual-tone-v1 — 후기 '모양'만 개선 (글·별점·날짜 데이터 무변경)
   ① 아바타: 회색 ✦ → 먹색 원 + 금박 이니셜 ② 날짜·별점 하단 메타 행 분리(날짜 명도↑)
   ③ '후기 3 개' → '후기 3개' 금박 소제목 ④ 짧은 후기 높이 축소 · 본문 크기/행간↑ ⑤ 12px 바닥
   ============================================================================ */
.rv-sum.rv-sum-only{display:inline-block;margin:6px 0 0;font:700 16px/1.45 "Hahmlet","PjGowun","Noto Serif KR",serif;color:#f4cd88;letter-spacing:.02em;text-shadow:0 0 12px rgba(242,207,126,.22)}
.rv-sum-only b{color:#ffe1a0;font-weight:800;font-size:17px;margin:0;font-variant-numeric:tabular-nums}
.rv-ava{background:radial-gradient(circle at 50% 30%,#232b44 0%,#0a0d18 76%);color:#f4cd88;border:1px solid rgba(244,205,136,.62);font:700 19px/1 "Hahmlet","PjGowun","Noto Serif KR",serif;letter-spacing:0;text-shadow:0 0 10px rgba(244,205,136,.35);box-shadow:inset 0 0 0 1px rgba(244,205,136,.12),0 0 14px rgba(244,205,136,.16),0 0 0 3px rgba(244,205,136,.07)}
.rv-meta{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:10px 0 0;padding-top:9px;border-top:1px solid rgba(242,207,126,.16)}
.rv-meta .rv-date{font-size:12.5px;color:#cdbfb4;letter-spacing:.02em}
.rv-meta .rv-score{font-size:14.5px}
.rv-list{gap:12px}
.rv-card{padding:16px 17px 14px}
.rv-text{margin:11px 0 0;font-size:15.5px;line-height:1.72;color:#f3e9e1}
.rv-name{font-size:16px}
.rv-chip{font-size:12px}
.rv-date{font-size:12.5px}
.rv-hint,.rv-len,.rv-opt,.rv-eyebrow{font-size:12px}
.rv-err{font-size:12.5px}
.rv-empty-ic{font-size:16px}
'''
rv_css = rv_css.rstrip('\n') + '\n' + RV_CSS_ADD
(OUT / 'reviews_section.css').write_text(rv_css, encoding='utf-8')
result['assets']['reviews_section.css'] = {'md5': md5(rv_css.encode('utf-8')), 'bytes': len(rv_css.encode('utf-8'))}

rv_js = (ASSET_DIR / 'reviews_section.js').read_text(encoding='utf-8')
assert md5(rv_js.encode('utf-8')) == MD5_EXPECT['reviews_section.js'][0]
old_ava = "    // 단색 별 아이콘 아바타 — 20:06 검수: 띠 아바타·띠 이름 제거(개인 특정 방지)\n    var ava = el('span', 'rv-ava', AVI);\n    ava.setAttribute('aria-hidden', 'true');"
new_ava = "    // visual-tone-v1: 먹색 원 + 금박 이니셜 (닉네임 첫 글자 · 회색 ✦ 플레이스홀더 제거)\n    var ava = el('span', 'rv-ava', (String(r.nickname || '').trim().charAt(0) || '結'));\n    ava.setAttribute('aria-hidden', 'true');"
rv_js = rep(rv_js, old_ava, new_ava, 1, 'reviews.js: 아바타 → 금박 이니셜')

old_card = """    var rate = el('div', 'rv-rate');
    var score = el('span', 'rv-score');
    score.setAttribute('role', 'img');
    var rating = Number(r.rating || 0);
    score.setAttribute('aria-label', '별점 ' + rating.toFixed(1) + '점');
    score.appendChild(el('i', 'rv-st', '★'));
    score.appendChild(document.createTextNode(rating.toFixed(1)));
    rate.appendChild(score);
    rate.appendChild(el('span', 'rv-date', r.date || ''));

    head.appendChild(ava);
    head.appendChild(who);
    head.appendChild(rate);
    li.appendChild(head);
    li.appendChild(el('p', 'rv-text', r.body || ''));
    return li;"""
new_card = """    // visual-tone-v1: 날짜·별점은 하단 메타 행으로 분리 (값 자체는 그대로)
    var score = el('span', 'rv-score');
    score.setAttribute('role', 'img');
    var rating = Number(r.rating || 0);
    score.setAttribute('aria-label', '별점 ' + rating.toFixed(1) + '점');
    score.appendChild(el('i', 'rv-st', '★'));
    score.appendChild(document.createTextNode(rating.toFixed(1)));

    head.appendChild(ava);
    head.appendChild(who);
    li.appendChild(head);
    li.appendChild(el('p', 'rv-text', r.body || ''));
    var meta = el('div', 'rv-meta');
    meta.appendChild(el('span', 'rv-date', r.date || ''));
    meta.appendChild(score);
    li.appendChild(meta);
    return li;"""
rv_js = rep(rv_js, old_card, new_card, 1, 'reviews.js: 상단 몰림 → 하단 메타 행(날짜·별점) 분리')
(OUT / 'reviews_section.js').write_text(rv_js, encoding='utf-8')
result['assets']['reviews_section.js'] = {'md5': md5(rv_js.encode('utf-8')), 'bytes': len(rv_js.encode('utf-8'))}


# ============================================================================
# 3) mongsil_library.css / .js — 보관함 비로그인 화면
# ============================================================================
ml_css = (ASSET_DIR / 'mongsil_library.css').read_text(encoding='utf-8')
assert md5(ml_css.encode('utf-8')) == MD5_EXPECT['mongsil_library.css'][0]
ML_CSS_ADD = r'''
/* ============================================================================
   2026-12-27 visual-tone-v1 — 보관함(비로그인) 비주얼·톤
   · 카카오 「카카오로 시작하기」 노랑(#FEE500)은 브랜드 규정상 그대로 둔다.
   · 금박 톤으로 분리한 것은 「무료로 내 사주 보기」(.pj-freebtn) 하나.
   ============================================================================ */
.pj-who{border:1px solid #ffffff1f;background:#ffffff08;color:#cbbdb2;font-size:12px;letter-spacing:.02em;padding:5px 10px}
.pj-chips button{font-size:13px;color:#d3c5bb;border-color:#ffffff24;background:#ffffff0a}
.pj-chips button[aria-pressed="true"]{color:#1a1408;border-color:#f4cd88c4}
.pj-sub{color:#d2c4ba;font-size:13.5px}
.pj-seclabel{color:#d6c8be;font-size:12.5px}
.pj-seclabel i{color:#c3b5ab;font-size:12.5px}
.pj-emptyhint{color:#c9bbb1;font-size:12.5px}
.pj-loginbar span{color:#cfc1b7;font-size:12.5px}
.pj-keep{font-size:12.5px;color:#e2d5cc}
.pj-empty{padding:13px 14px 15px}
.pj-empty p{margin:0 0 10px;font-size:13.5px;line-height:1.55;color:#cdbfb5}
.pj-freebtn{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;padding:0 20px;border:1px solid #f4cd8899;border-radius:12px;background:linear-gradient(180deg,#f7d99b 0%,#dfb968 100%);color:#1c1402;font-family:"PjRound",sans-serif;font-size:14.5px;font-weight:800;letter-spacing:-.01em;cursor:pointer;box-shadow:0 8px 20px #0006,inset 0 1px 0 #ffffff66;-webkit-tap-highlight-color:transparent}
.pj-nextcard{border:1px solid #f4cd8866;background:linear-gradient(180deg,#f4cd8814,#f4cd8808)}
.pj-nextcard .pj-tg{font-size:12px;color:#f4cd88}
.pj-nextcard strong{font-size:15px}
.pj-go{font-size:13.5px;color:#ffe3a6;gap:3px}
.pj-go svg{width:16px;height:16px}
.pj-tg{font-size:12px}
.pj-cb em{font-size:12.5px}
.pj-claim{padding:14px 14px 15px;background:#0b1224;border-color:#e5bf8740}
.pj-claim .pj-cdesc{font-size:12.5px;line-height:1.6;color:#cdbfb5}
.pj-claim label{font-size:12.5px;color:#e2d5cb}
.pj-claim input{background:#0e1528;border-color:#e5bf8738;color:#fff8f0}
.pj-claim input::placeholder{color:#9f95a8}
.pj-claim input:focus{border-color:#f4cd8899;outline:none}
.pj-claim .pj-cbtn{background:#141c36;border-color:#e5bf8755;color:#f4cd88}
.pj-claim .pj-cbtn:disabled{opacity:1;background:#121a32;border-color:#e5bf8840;color:#d6bf8d}
.pj-claim .pj-cmsg{font-size:12.5px;color:#c4b6ac}
.pj-claim .pj-or{font-size:12.5px;color:#b6a79d}
#pjTabbar a{font-size:12px}
'''
ml_css = ml_css.rstrip('\n') + '\n' + ML_CSS_ADD
(OUT / 'mongsil_library.css').write_text(ml_css, encoding='utf-8')
result['assets']['mongsil_library.css'] = {'md5': md5(ml_css.encode('utf-8')), 'bytes': len(ml_css.encode('utf-8'))}

ml_js = (ASSET_DIR / 'mongsil_library.js').read_text(encoding='utf-8')
assert md5(ml_js.encode('utf-8')) == MD5_EXPECT['mongsil_library.js'][0]
ml_js = rep(ml_js, "        btns[i].textContent = (f === 'all' ? '전체' : f === 'screen' ? '화면' : f === 'pdf' ? 'PDF' : '무료') + ' ' + (counts[f] || 0);",
            "        var cN = counts[f] || 0;\n        btns[i].textContent = (f === 'all' ? '전체' : f === 'screen' ? '화면' : f === 'pdf' ? 'PDF' : '무료') + (cN > 0 ? ' ' + cN : '');",
            1, 'library.js: 필터 칩 0 기계 표기 제거(0 이면 숫자 없이)')
ml_js = rep(ml_js, "        var go = el('button', 'pj-kakao sm', '무료로 내 사주 보기');",
            "        var go = el('button', 'pj-freebtn', '무료로 내 사주 보기');",
            1, 'library.js: 무료로 내 사주 보기 → 금박 버튼(.pj-freebtn), 카카오 노랑은 유지')
(OUT / 'mongsil_library.js').write_text(ml_js, encoding='utf-8')
result['assets']['mongsil_library.js'] = {'md5': md5(ml_js.encode('utf-8')), 'bytes': len(ml_js.encode('utf-8'))}

(OUT / 'qa').mkdir(exist_ok=True)
(OUT / 'qa' / 'patch_result.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
print('OK  edits=%d' % len(result['edits']))
print('index_tone_v1.html', result['html'])
print('index_tone_v2.html', result['html_v2'])
for k, v in result['assets'].items():
    print(' ', k, v['md5'], v['bytes'])
