# -*- coding: utf-8 -*-
"""v18 전수 DOM 실측 (19,800원 질문 3개 · PDF 없이 화면 글) — answer.js bdb09cfd 사본.

usage: python3 dom_run.py --set=200|300 --out=dom200 [--workers=3] [--only=w01,w02] [--slice=0:60]
출력: out/<out>/{id}.json
"""
import json, pathlib, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

W = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
sys.path.insert(0, str(W / 'cs'))
from checkout import pdfgen, latpeed  # noqa
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(W / 'scripts'))

HTML = (W / 'build' / 'topic_maker_v2.v18.html').resolve()

ARGS = sys.argv[1:]
SET = '300'; OUTNAME = None; WORKERS = 1; ONLY = None; SLICE = None
for a in ARGS:
    if a.startswith('--set='): SET = a.split('=', 1)[1]
    if a.startswith('--out='): OUTNAME = a.split('=', 1)[1]
    if a.startswith('--workers='): WORKERS = int(a.split('=', 1)[1])
    if a.startswith('--only='): ONLY = set(a.split('=', 1)[1].split(','))
    if a.startswith('--slice='): SLICE = tuple(int(x) for x in a.split('=', 1)[1].split(':'))

if SET == '200':
    from items_200 import ITEMS, PEOPLE  # noqa
    OUTNAME = OUTNAME or 'dom200'
else:
    from items_300 import ITEMS, PEOPLE  # noqa
    OUTNAME = OUTNAME or 'dom300'
OUT = W / 'out' / OUTNAME
OUT.mkdir(parents=True, exist_ok=True)

JS_READ = r"""() => {
  const strip = document.getElementById('strip');
  const pgs = Array.from(strip.querySelectorAll(':scope > .pg'));
  const ans = [];
  for (let i = 0; i < pgs.length; i++) {
    const p = pgs[i];
    if (!p.hasAttribute('data-ans')) continue;
    const ld = p.querySelector('.ld'); const h2 = p.querySelector('h2');
    const q = p.querySelector('.ask');
    ans.push({ idx: i + 1, ask: p.getAttribute('data-ask') || (q ? q.innerText.replace(/[“”]/g, '').trim() : ''),
               h2: h2 ? h2.innerText.trim() : '', lead: ld ? ld.innerText.trim() : '',
               text: p.innerText.replace(/\s+/g, ' ').trim() });
  }
  const g = window.__DEEP_GUARD || null, trim = window.__DEEP_TRIM || null;
  return { pages: pgs.length, cardmd: (window.__CARDMD_PAGES === undefined ? null : window.__CARDMD_PAGES),
           ans: ans, guard: g, trim: trim, over: window.__DEEP_OVER || null, over_pages: window.__DEEP_OVER_PAGES || null,
           msg: (document.getElementById('msg') || {}).innerText || '', err: (document.getElementById('err') || {}).innerText || '',
           a1: (document.getElementById('a1') || {}).value || '', deepErr: window.__DEEP25_ERR || window.__ANSWER_ERR || null };
}"""


def fill_birth(page, P, topic):
    page.click(f'button[data-t="{topic}"]'); page.wait_for_timeout(120)
    page.fill('#nm', P['name']); page.fill('#yy', str(P['y'])); page.fill('#mm', str(P['m'])); page.fill('#dd', str(P['d']))
    page.fill('#tt', P['time'])
    try: page.select_option('#city', label=P['city'])
    except Exception: page.select_option('#city', index=0)
    if P['gender'] == 'male': page.check('#mal')
    else: page.check('#fem')


def run_batch(batch, wid):
    out = []
    with sync_playwright() as p:
        b = pdfgen._launch(p)
        ctx = b.new_context(viewport={'width': 1200, 'height': 1600}, device_scale_factor=1.0)
        page = ctx.new_page(); page.set_default_timeout(60000)
        perr = []; cerr = []
        page.on('pageerror', lambda e: perr.append(str(e)[:200]))
        page.on('console', lambda m: cerr.append(m.text[:200]) if m.type == 'error' else None)
        page.goto(HTML.as_uri(), wait_until='domcontentloaded'); page.wait_for_timeout(200)
        cur_topic = None
        for it in batch:
            iid, topic, s = it['id'], it['topic'], it['sentence']
            P = PEOPLE[topic]
            recf = OUT / f'{iid}.json'
            if recf.exists():
                try:
                    old = json.loads(recf.read_text(encoding='utf-8'))
                    if old.get('ok') and old.get('html') == str(HTML) and old.get('v18') is True:
                        out.append(old); continue
                except Exception:
                    pass
            t0 = time.time()
            rec = {'v18': True, 'id': iid, 'topic': topic, 'sentence': s, 'variant': '19800', 'html': str(HTML),
                   'intent': it.get('intent'), 'note': it.get('note'), 'week': it.get('week'), 'state': it.get('state')}
            try:
                if cur_topic != topic:
                    fill_birth(page, P, topic); cur_topic = topic
                raw = ('기타 · ' + s) if topic != 'baby' else s
                mapped = latpeed._status_label_for(topic, raw)
                rec['status_mapped'] = mapped
                rec['status_note'] = latpeed._status_note_for(topic, raw)
                opts = page.eval_on_selector_all('#sta option', 'els=>els.map(e=>e.textContent.trim())')
                chosen = None
                if mapped:
                    for i, o in enumerate(opts):
                        if o == mapped: chosen = str(i); break
                rec['sta_chosen'] = chosen
                rec['sta_label'] = opts[int(chosen)] if chosen is not None else (opts[0] if opts else None)
                page.select_option('#sta', index=(int(chosen) if chosen is not None else 0))
                if it.get('week') and page.query_selector('#wk'):
                    page.fill('#wk', str(int(it['week'])))
                qs = latpeed._questions_for(topic, 'topic_19800', [s])
                rec['questions'] = qs
                for i, q in enumerate(qs[:3], 1):
                    page.fill(f'#q{i}', q)
                page.click('#dr'); page.wait_for_timeout(450)
                page.fill('#fn', f'q200-{iid}')
                page.click('#mk')
                try:
                    page.wait_for_function("""() => { const pr=document.getElementById('pr'); if(pr && !pr.disabled) return true;
                        const er=document.getElementById('err'); if(er && !er.hidden && (er.textContent||'').trim()) return true;
                        const msg=document.getElementById('msg'); if(msg && /CARDGEN_GUARD|ANS_GUARD|CARDGEN_FATAL/.test(msg.textContent||'')) return true; return false; }""", timeout=60000)
                except Exception:
                    pass
                if page.get_attribute('#pr', 'disabled') is not None:
                    msg = (page.inner_text('#msg') or '').strip(); err = (page.inner_text('#err') or '').strip()
                    rec.update({'ok': False, 'error': (msg or err or 'disabled')[:400], 'secs': round(time.time() - t0, 1)})
                else:
                    try:
                        page.wait_for_function("() => { const n=document.querySelectorAll('#strip > .pg').length; return n>0 && n===window.__CARDMD_PAGES; }", timeout=15000)
                    except Exception:
                        pass
                    r = page.evaluate(JS_READ)
                    rec.update({'ok': True})
                    rec.update(r)
                    rec['page_errors'] = perr[-3:]; rec['console_errors'] = [c for c in cerr[-3:] if 'Failed to load resource' not in c]
                    rec['secs'] = round(time.time() - t0, 1)
            except Exception as e:
                rec.update({'ok': False, 'error': f'{type(e).__name__}: {e}'[:500], 'secs': round(time.time() - t0, 1)})
            recf.write_text(json.dumps(rec, ensure_ascii=False), encoding='utf-8')
            out.append(rec)
            print(f"[w{wid}] {'OK' if rec.get('ok') else 'ERR'} {iid} pages={rec.get('pages')} ans={len(rec.get('ans') or [])} "
                  f"st={rec.get('sta_label')} secs={rec.get('secs')} err={(rec.get('error') or '')[:120]}", flush=True)
        b.close()
    return out


def main():
    items = [it for it in ITEMS if (not ONLY or it['id'] in ONLY)]
    if SLICE:
        items = items[SLICE[0]:SLICE[1]]
    if WORKERS <= 1:
        batches = [items]
    else:
        n = len(items); k = (n + WORKERS - 1) // WORKERS
        batches = [items[i:i + k] for i in range(0, n, k)]
    print(f'DOM set={SET} out={OUTNAME} items={len(items)} workers={WORKERS} batches={[len(b) for b in batches]}', flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        futs = [ex.submit(run_batch, b, i) for i, b in enumerate(batches)]
        for f in as_completed(futs):
            f.result()
    print('DOM DONE', round(time.time() - t0, 1), 's')


if __name__ == '__main__':
    main()
