# -*- coding: utf-8 -*-
"""990원 8쪽(하람 1994-07-21 09:10 서울·여 · 지금은 혼자예요 · 2026-12-27 구매) 「이날 약속 잡아요」 2027년 5월의 기준 —
라이브 topic_maker_v2.html(2d7b0c1e)을 그대로 열어 rc·ctx·months·days 를 그 손님 입력으로 계산한 값을 읽는다."""
import os, json, pathlib, threading, functools, http.server, socketserver
B=pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27')
os.environ.setdefault('LD_LIBRARY_PATH','/workspace/.localroot/usr/lib/x86_64-linux-gnu:'+os.environ.get('LD_LIBRARY_PATH',''))
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(Q,directory=str(B/'sim'/'topic')))
threading.Thread(target=srv.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{srv.server_address[1]}/topic_maker_v2.html'
out={}
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    ctx=b.new_context(viewport={'width':1200,'height':1600}, timezone_id='Asia/Seoul')
    pg=ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(f'http://127.0.0.1:{srv.server_address[1]}/') else r.abort())
    pg.goto(URL, wait_until='domcontentloaded', timeout=60000); pg.wait_for_timeout(400)
    pg.click('button[data-t="love"]'); pg.wait_for_timeout(150)
    pg.fill('#nm','하람'); pg.fill('#yy','1994'); pg.fill('#mm','07'); pg.fill('#dd','21'); pg.fill('#tt','09:10')
    pg.select_option('#city', label='서울'); pg.check('#fem')
    opts=pg.eval_on_selector_all('#sta option','els=>els.map(e=>[e.value,e.textContent])')
    chosen=[v for v,t in opts if t.strip()=='지금은 혼자예요'][0]
    pg.select_option('#sta', chosen)
    pg.fill('#q1','내 인연은 언제쯤 나타나나요?')
    pg.click('#dr'); pg.wait_for_timeout(450); pg.fill('#fn','SIM17QA01'); pg.click('#mk')
    pg.wait_for_selector('#pr:not([disabled])', timeout=90000); pg.wait_for_timeout(500)
    out['now_client']=pg.evaluate("()=>({tz:Intl.DateTimeFormat().resolvedOptions().timeZone, now:new Date().toString(), nowUTC:new Date().toISOString()})")
    out['chart']=pg.evaluate("""()=>{const c=chart({y:1994,m:7,d:21,h:9,mi:10,unknown:false,tz:'Asia/Seoul',lon:126.98,male:false,name:'하람'}); const x=ctx(c); const X='甲乙丙丁戊己庚辛壬癸', Z='子丑寅卯辰巳午未申酉戌亥';
      const kst=t=>new Date(t+9*3600e3).toISOString().slice(0,10);
      const M=months(x,'love');
      const mo=M.map(m=>({from:kst(m.from), to:kst(m.to), fromRaw:m.from, toRaw:m.to, s:X[m.s], b:Z[m.b], g:m.g, raw:m.raw, v:Math.round(m.v), r:m.r, why:m.why}));
      const ord=[...M].sort((a,b)=>b.raw-a.raw||a.from-b.from);
      const Bm=ord[0];
      const dd=days(x,'love',Bm.from,Bm.to,5);
      let mk=null; try{ const R=DAYS.make('love', {p:c.P.map(function(a){return [X[a[0]],Z[a[1]]];}), sex:'f'}, {from:kst(Bm.from), to:kst(Bm.to), today:'2026-12-27', st:''}); mk={days:R.days.map(o=>({d:new Date(o.t+9*3600e3).toISOString().slice(0,10), s:X[o.s], b:Z[o.b], v:o.v, g:o.g, why:o.why, head:o.head, go:o.go})), avoid:R.avoid.map(o=>new Date(o.t+9*3600e3).toISOString().slice(0,10)), why:R.why, av:R.av, seat:R.seat}; }catch(e){ mk='ERR '+e.message; }
      const _f=t=>new Intl.DateTimeFormat('ko-KR',{timeZone:'UTC',month:'long',day:'numeric'}).format(t); const spanTxt=_f(Bm.from)+'~'+_f(Bm.to);
      return {P:c.P, D:c.D, DB:c.DB, keys:Object.keys(c), spouse:x.spouse, peach:x.peach, hour:x.hour, duty:x.duty, wealth:x.wealth, child:x.child, help:c.help, sex:c.sex,
        months:mo, ord:ord.map(m=>({from:kst(m.from),to:kst(m.to),s:X[m.s],b:Z[m.b],raw:m.raw})), bmFrom:kst(Bm.from), bmTo:kst(Bm.to), bmRaw:Bm.raw, bmWhy:Bm.why, bmLabel:spanTxt,
        days:dd.map(o=>({d:kst(o.d), s:X[o.s], b:Z[o.b], v:o.v, why:o.why})), daysMake:mk};}""")
    out['errs']=errs
    b.close()
srv.shutdown()
(B/'qa'/'probe_990_may.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(out['now_client'],ensure_ascii=False))
c=out['chart']
print('P',c['P'],'D',c['D'],'DB',c['DB'],'spouse',c['spouse'],'peach',c['peach'],'help',c['help'])
print('months:')
for m in c['months']:
    print(' ', m['from'],'~',m['to'], m['s']+m['b'], 'raw',m['raw'],'v',m['v'],'r',m['r'], '|', ' / '.join(m['why']))
print('ord:', [(o['from'],o['raw']) for o in c['ord'][:5]])
print('Bm:', c['bmFrom'], '~', c['bmTo'], c['bmRaw'], c['bmLabel'], c['bmWhy'])
print('days:')
for o in c['days']: print(' ', o['d'], o['s']+o['b'], o['v'], o['why'], )
print('daysMake:', json.dumps(c['daysMake'],ensure_ascii=False)[:1500])

