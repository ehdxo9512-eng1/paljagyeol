# -*- coding: utf-8 -*-
"""v3 프로토타입 탭(인기·보관함·마이) + 로그인 시트 번역 잔여 검수 (390×844)."""
import os, json, pathlib

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.localroot/usr/lib/x86_64-linux-gnu")
from playwright.sync_api import sync_playwright
from scripts import qa_v3 as Q

HERE = pathlib.Path('/workspace/work/paljagyeol/i18n-v3-2026-12-27')
QA = HERE / 'qa'

ALLOWED_KO = ('팔자결', '사업자등록번호', '통신판매업', 'All rights reserved', '인형준')


def ko_left_filtered(lst):
    return [x for x in lst if not any(a in x for a in ALLOWED_KO)]


def main():
    srv, port = Q.start_server()
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=Q.ARGS)
        for lang in ['ja', 'en']:
            ctx = b.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page()
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            pg.goto(f'http://127.0.0.1:{port}/index.html?lang={lang}', wait_until='load', timeout=60000); pg.wait_for_timeout(2000)
            pg.evaluate("()=>{try{sessionStorage.setItem('pjg_gate','1')}catch(e){};const g=document.getElementById('gate'); if(g){g.hidden=true;g.style.display='none'}}")
            r = {}
            for tab in ['popular', 'library', 'my']:
                pg.click(f'a[data-pjtab="{tab}"]'); pg.wait_for_timeout(800)
                r[tab] = {'ko_left': ko_left_filtered(pg.evaluate(Q.JS_KO_LEFT))}
            r['popular']['baby_tile_display'] = pg.evaluate("(()=>{const b=document.querySelector('button.pj-poptile[data-pjtopic=\"baby\"]'); return b?getComputedStyle(b).display:null})()")
            # login sheet
            pg.click('a[data-pjtab="library"]'); pg.wait_for_timeout(400)
            pg.click('#pjLibLoginBtn'); pg.wait_for_timeout(800)
            r['login_sheet'] = {'ko_left': ko_left_filtered(pg.evaluate(Q.JS_KO_LEFT)),
                                'text': pg.evaluate("document.getElementById('loginSheet').innerText.replace(/\\n+/g,' | ').slice(0,900)")}
            pg.click('#pjSheetClose'); pg.wait_for_timeout(500)
            # privacy sheet from login sheet is closed → verify via my tab key labels
            pg.click('a[data-pjtab="my"]'); pg.wait_for_timeout(500)
            r['my']['key_texts'] = pg.evaluate("""()=>{const t=document.getElementById('pjMyView').innerText; return ['メールでお預かりする情報','この端末に保存する情報','安全に守ります','お問い合わせメール','No sign-in','What we keep from your email','Contact email','ログインは不要です'].filter(k=>t.includes(k));}""")
            r['library_key'] = pg.evaluate("""()=>{const t=document.getElementById('pjLibView').innerText; return ['メールで受け取る','メールアドレスで紐づける','Get it by email','Link by email'].filter(k=>t.includes(k));}""")
            r['errs'] = errs
            out[lang] = r
            print('==', lang, json.dumps({k: (v.get('ko_left') if isinstance(v, dict) else v) for k, v in r.items() if k in ('popular','library','my','login_sheet')}, ensure_ascii=False)[:1200])
            print('   errs', r['errs'])
            ctx.close()
        b.close()
    srv.shutdown()
    (QA / 'proto_qa_v3_tabs.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', QA / 'proto_qa_v3_tabs.json')


if __name__ == '__main__':
    main()
