# -*- coding: utf-8 -*-
"""390×844 전/후 비교 캡처 — before(v5 라이브 스냅샷) / after(visual-tone-v1 사본).

전/후 같은 시나리오·같은 입력으로 구동:
  · 연애 결과: 1995-03-10 오후 2:30 서울 여성 · 설문 '솔로·썸'
  · 재물 결과: 1994-07-21 오전 9:10 서울 여성 · '직장에서 월급 받아요'
  · 직업 결과: 같은 입력 · '취업 준비 중이에요'  (v5 흐름: 상태 버튼 → 자동 2단계)
  · 임신 결과: 같은 입력 · '자연 기다림'
출력: captures/{before,after}/<name>_390.png (390×844) + <name>_full.png(요소 전체, 폭 390)
"""
import io
import json
import pathlib
import sys

from PIL import Image
from harness import serve, H, drive

OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
MODE = sys.argv[1] if len(sys.argv) > 1 else 'after'

if MODE == 'after':
    serve((OUT / 'index_tone_v1.html').read_bytes(), overrides={
        '/reviews_section.css': (OUT / 'reviews_section.css').read_bytes(),
        '/reviews_section.js': (OUT / 'reviews_section.js').read_bytes(),
        '/mongsil_library.css': (OUT / 'mongsil_library.css').read_bytes(),
        '/mongsil_library.js': (OUT / 'mongsil_library.js').read_bytes(),
    })
else:
    serve()

CAP = OUT / 'captures' / MODE
CAP.mkdir(parents=True, exist_ok=True)
meta = {}


def save_viewport(pg, name):
    png = pg.screenshot(type='png')
    im = Image.open(io.BytesIO(png)).convert('RGB')
    im = im.resize((390, 844), Image.LANCZOS)
    im.save(CAP / f'{name}_390.png')


def save_element(pg, sel, name, crop_top=True):
    el = pg.locator(sel).first
    el.scroll_into_view_if_needed()
    pg.wait_for_timeout(250)
    png = el.screenshot(type='png')
    im = Image.open(io.BytesIO(png)).convert('RGB')
    w = 390
    h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    im.save(CAP / f'{name}_full.png')
    if crop_top:
        im.crop((0, 0, 390, min(844, h))).save(CAP / f'{name}_390.png')
    return {'w': 390, 'h': h}


def page_shot(pg, n, name, topic_tag=''):
    """data-n 페이지를 뷰포트(390×844)로 + 요소 전체(_full)로."""
    sel = f'#strip > .pg[data-n="{n}"]'
    pg.evaluate("""(sel)=>{const e=document.querySelector(sel); if(e) e.scrollIntoView({block:'start'});}""", sel)
    pg.wait_for_timeout(350)
    save_viewport(pg, f'{topic_tag}{name}')
    info = save_element(pg, sel, f'{topic_tag}{name}')
    meta[f'{topic_tag}{name}'] = info


with H.sync_playwright() as pw:
    S = H.Session(pw)
    pg = S.page

    # ---------- 홈: 첫 화면 · 신년 작은 카드 · 후기 · 하단 푸터 ----------
    pg.goto(H.BASE, wait_until='load', timeout=60000)
    pg.wait_for_timeout(2500)
    save_viewport(pg, 'home_top')
    pg.evaluate("()=>window.scrollTo(0,700)"); pg.wait_for_timeout(500)
    save_viewport(pg, 'home_cards')
    el = pg.locator('#reviews'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(500)
    save_viewport(pg, 'home_reviews')
    save_element(pg, '#reviews', 'home_reviews')
    pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(500)
    save_viewport(pg, 'home_bottom')
    meta['home_tabbar'] = pg.evaluate("""()=>{const tb=document.getElementById('pjTabbar').getBoundingClientRect(); const f=document.querySelector('footer.foot').getBoundingClientRect(); return {tabTop:Math.round(tb.top), footBottom:Math.round(f.bottom), gap:Math.round(tb.top-f.bottom)};}""")

    # 신년 첫 화면(오버레이)
    pg.evaluate("()=>window.scrollTo(0,0)"); pg.wait_for_timeout(200)
    pg.evaluate("()=>document.querySelector('[data-ovl=\"newyear\"]').click()"); pg.wait_for_timeout(900)
    save_viewport(pg, 'newyear_first')
    pg.evaluate("()=>{var b=document.getElementById('ovBk'); if(b) b.click();}"); pg.wait_for_timeout(300)

    # ---------- 보관함(비로그인) ----------
    pg.goto(H.BASE + '?tab=library', wait_until='load', timeout=60000)
    pg.wait_for_timeout(2200)
    save_viewport(pg, 'library_top')
    pg.evaluate("()=>window.scrollTo(0,700)"); pg.wait_for_timeout(400)
    save_viewport(pg, 'library_form')
    pg.evaluate("()=>window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(400)
    save_viewport(pg, 'library_bottom')

    # ---------- 연애 결과 ----------
    drive(pg, S, 'love', 'solo', ('1997', '09', '05', '오후 2:30'))
    pg.wait_for_timeout(400)
    for n, name in [(2, 'pg02_stat'), (5, 'pg05_p5x'), (7, 'pg07_mst'), (9, 'pg09_guide'),
                    (12, 'pg12_month'), (13, 'pg13_pane'), (14, 'pg14_detail'), (16, 'pg16_veil')]:
        page_shot(pg, n, name, 'love_')
    meta['love_p5x_fold_open'] = pg.evaluate("()=>{var d=document.querySelector('#strip .pg.p5x .fold.exfold'); return d? d.open : null}")
    # 990원 카드
    pg.evaluate("""()=>{const c=document.querySelector('#prcards .pc[data-i=\"0\"]'); if(c) c.scrollIntoView({block:'center'});}""")
    pg.wait_for_timeout(400)
    save_viewport(pg, 'lock_990card')
    save_element(pg, '#prcards .pc[data-i="0"]', 'lock_990card_el')
    save_viewport(pg, 'lock_products')
    meta['lock_990_items_display'] = pg.evaluate("""()=>[...document.querySelectorAll('#prcards .pc[data-i=\"0\"] ul.pd li')].map(li=>{const r=li.getBoundingClientRect(); return {t:li.textContent.trim().slice(0,14), top:Math.round(r.top), w:Math.round(r.width)}})""")
    S.close()

    # ---------- 재물 · 직업 · 임신 ----------
    for topic, stk, tag in [('wealth', 'salary', 'wealth_'), ('work', 'prep', 'work_'), ('baby', 'wait', 'baby_')]:
        S = H.Session(pw); pg = S.page
        drive(pg, S, topic, stk, ('1994', '07', '21', '오전 9:10'))
        pg.wait_for_timeout(300)
        page_shot(pg, 9, 'pg09_guide', tag)
        page_shot(pg, 16, 'pg16_veil', tag)
        S.close()

json.dump(meta, open(OUT / 'qa' / f'capture_{MODE}.json', 'w'), ensure_ascii=False, indent=1)
print('captured', MODE, len(list(CAP.glob('*.png'))), 'png')
print(json.dumps(meta.get('home_tabbar'), ensure_ascii=False), 'fold_open', meta.get('love_p5x_fold_open'))
print('990 items', json.dumps(meta.get('lock_990_items_display'), ensure_ascii=False)[:400])
