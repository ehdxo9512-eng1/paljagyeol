# -*- coding: utf-8 -*-
"""visual-tone-v2 변경 4곳 캡처 (390×844 · 무결제) + v1|v2 나란히 비교.

출력: captures/v2/
  tone_v2_pg12.png / tone_v2_pg12_full.png        — 12/16 가린 판 위 14px 달 숫자
  tone_v2_pg02.png / tone_v2_pg02_full.png        — 2/16 맨 아래 문구 삭제
  tone_v2_popular_baby.png                         — 인기 부제 + 임신·아기 한 줄
  tone_v2_pg05_align.png (+ _zoom.png) / tone_v2_pg05.png — 5/16 강조 박스 원형 엠블럼 중앙
  v1_* (같은 시나리오 v1) · compare_*_v1_v2.png (좌 v1 · 우 v2)
"""
import io
import json
import pathlib

from PIL import Image
from harness import serve, H, drive

OUT = pathlib.Path('/workspace/work/paljagyeol/visual-tone-v1-2026-12-27')
CAP = OUT / 'captures' / 'v2'
CAP.mkdir(parents=True, exist_ok=True)
V2 = (OUT / 'index_tone_v2.html').read_bytes()
V1 = (OUT / 'index_tone_v1.html').read_bytes()
OV = {
    '/reviews_section.css': (OUT / 'reviews_section.css').read_bytes(),
    '/reviews_section.js': (OUT / 'reviews_section.js').read_bytes(),
    '/mongsil_library.css': (OUT / 'mongsil_library.css').read_bytes(),
    '/mongsil_library.js': (OUT / 'mongsil_library.js').read_bytes(),
}
serve(V2, overrides=OV)

meta = {}


def shot(pg, path):
    pg.screenshot(path=str(path))


def elem(pg, sel, path):
    el = pg.locator(sel).first
    el.scroll_into_view_if_needed()
    pg.wait_for_timeout(250)
    el.screenshot(path=str(path))
    return Image.open(path).convert('RGB')


def resize390(im):
    return im.resize((390, round(im.height * 390 / im.width)), Image.LANCZOS)


def run(tag, is_v2):
    """tag: 'v1' | 'tone_v2' — 같은 입력·같은 시나리오."""
    H.V5_BYTES = V2 if is_v2 else V1
    pre = 'tone_v2_' if is_v2 else 'v1_'
    with H.sync_playwright() as pw:
        S = H.Session(pw); pg = S.page
        drive(pg, S, 'love', 'solo', ('1997', '09', '05', '오후 2:30'))
        pg.wait_for_timeout(500)
        # ① 12/16
        p12 = '#strip .pg[data-n="12"]'
        pg.evaluate("""(s)=>{const e=document.querySelector(s); e.scrollIntoView({block:'start'}); window.scrollBy(0,-8);}""", p12)
        pg.wait_for_timeout(450)
        shot(pg, CAP / f'{pre}pg12.png')
        im12 = Image.open(CAP / f'{pre}pg12.png').convert('RGB').resize((390, 844), Image.LANCZOS)
        im12.save(CAP / f'{pre}pg12.png')
        full12 = elem(pg, p12, CAP / f'{pre}pg12_full_raw.png')
        resize390(full12).save(CAP / f'{pre}pg12_full.png')
        (CAP / f'{pre}pg12_full_raw.png').unlink()

        # ② 2/16 — 맨 아래(예전 st-note 자리 = 버튼 아래 여백)
        p2 = '#strip .pg[data-n="2"]'
        pg.evaluate("""(s)=>{const p=document.querySelector(s); const b=p.querySelector('.st-acts'); (b||p).scrollIntoView({block:'center'});}""", p2)
        pg.wait_for_timeout(450)
        shot(pg, CAP / f'{pre}pg02.png')
        im02 = Image.open(CAP / f'{pre}pg02.png').convert('RGB').resize((390, 844), Image.LANCZOS)
        im02.save(CAP / f'{pre}pg02.png')
        full02 = elem(pg, p2, CAP / f'{pre}pg02_full_raw.png')
        resize390(full02).save(CAP / f'{pre}pg02_full.png')
        (CAP / f'{pre}pg02_full_raw.png').unlink()

        # ④ 5/16 강조 박스 — 원형 엠블럼 중앙
        pg.evaluate("""(s)=>{const p=document.querySelector(s); const h=p.querySelector('.oh-hi'); h.scrollIntoView({block:'center'});}""", '#strip .pg.p5x')
        pg.wait_for_timeout(450)
        shot(pg, CAP / f'{pre}pg05.png')
        Image.open(CAP / f'{pre}pg05.png').convert('RGB').resize((390, 844), Image.LANCZOS).save(CAP / f'{pre}pg05.png')
        imhi = elem(pg, '#strip .pg.p5x .oh-hi', CAP / f'{pre}pg05_align.png')
        meta[pre + 'ohhi'] = {'w': imhi.width, 'h': imhi.height,
                               'cy': pg.evaluate("""()=>{const e=document.querySelector('#strip .pg.p5x .oh-hi .em'); const r=e.getBoundingClientRect(); const b=document.querySelector('#strip .pg.p5x .oh-hi b').getBoundingClientRect(); return {em:+ (r.y+r.height/2).toFixed(2), b:+(b.y+b.height/2).toFixed(2), marginTop:getComputedStyle(e).marginTop}}""")}
        # 3x 확대
        imhi.resize((imhi.width * 3, imhi.height * 3), Image.LANCZOS).save(CAP / f'{pre}pg05_align_zoom.png')
        meta[pre + 'sum13'] = pg.evaluate("""()=>{const s=document.querySelector('#strip .pg[data-n="12"] .mz-sum13'); return s?{t:s.innerText.trim(), fs:getComputedStyle(s).fontSize}:null}""")
        meta[pre + 'stNote'] = pg.evaluate("""()=>document.querySelectorAll('#strip .pg[data-n="2"] .st-note').length""")
        S.close()

        # ③ 인기 화면
        S = H.Session(pw); pg = S.page
        pg.goto(H.BASE + '?tab=popular', wait_until='load', timeout=60000); pg.wait_for_timeout(2200)
        shot(pg, CAP / f'{pre}popular_baby.png')
        Image.open(CAP / f'{pre}popular_baby.png').convert('RGB').resize((390, 844), Image.LANCZOS).save(CAP / f'{pre}popular_baby.png')
        meta[pre + 'popular'] = pg.evaluate("""()=>{const v=document.getElementById('pjPopularView'); const b=[...v.querySelectorAll('.pj-poptile')].find(t=>(t.querySelector('strong')||{}).textContent==='임신·아기'); return {sub:v.querySelector('.pj-sub').textContent.trim(), baby:b?b.querySelector('em').textContent:null}}""")
        S.close()


run('v1', False)
run('tone_v2', True)


def side(a, b, path, w=390, h=844):
    A = Image.open(a).convert('RGB'); B = Image.open(b).convert('RGB')
    A = A.resize((w, h), Image.LANCZOS) if A.size != (w, h) else A
    B = B.resize((w, h), Image.LANCZOS) if B.size != (w, h) else B
    C = Image.new('RGB', (w * 2 + 8, h), (20, 20, 26))
    C.paste(A, (0, 0)); C.paste(B, (w + 8, 0)); C.save(path)


def side_fit(a, b, path, gap=12):
    A = Image.open(a).convert('RGB'); B = Image.open(b).convert('RGB')
    Hh = max(A.height, B.height)
    C = Image.new('RGB', (A.width + gap + B.width, Hh), (20, 20, 26))
    C.paste(A, (0, 0)); C.paste(B, (A.width + gap, 0)); C.save(path)


side(CAP / 'v1_pg12.png', CAP / 'tone_v2_pg12.png', CAP / 'compare_pg12_v1_v2.png')
side(CAP / 'v1_pg02.png', CAP / 'tone_v2_pg02.png', CAP / 'compare_pg02_v1_v2.png')
side(CAP / 'v1_popular_baby.png', CAP / 'tone_v2_popular_baby.png', CAP / 'compare_popular_baby_v1_v2.png')
side_fit(CAP / 'v1_pg05_align_zoom.png', CAP / 'tone_v2_pg05_align_zoom.png', CAP / 'compare_pg05_align_v1_v2.png')

(CAP / 'capture_v2.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(meta, ensure_ascii=False, indent=1))
print('files', len(list(CAP.glob('*.png'))))
