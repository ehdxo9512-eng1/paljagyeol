# -*- coding: utf-8 -*-
"""클로드 질문 #4 — 신년 결제 뒤 남은 한국어 원문(메일 제목·본문, 만료 410, 환불, 화면 래퍼·재열람·완료 안내)을 JSON/MD로 추출."""
import hashlib, json, pathlib, re
HERE=pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27'); LIVE=HERE/'base'/'live'; OUT=HERE/'out'/'remaining_ko'; OUT.mkdir(parents=True, exist_ok=True)
F={n:(LIVE/n).read_text(encoding='utf8') for n in ['delivery.py','mailer.py','config.py','app.py','report_expired.html','report_404.html','report_hold.html','report.html','screen.html','newyear_screen.html','refund.html','done.html','terms.html','privacy.html','newyear_report.html']}
PLAIN={}
def plain(name):
    if name in PLAIN: return PLAIN[name]
    t=F[name]
    t=re.sub(r'\{#.*?#\}','',t,flags=re.S)
    t=re.sub(r'<[^>]+>',' ',t)
    t=re.sub(r'\{\{\s*(\w+)[^}]*\}\}', r'{\1}', t)
    t=t.replace('&amp;','&').replace('&lt;','<').replace('&gt;','>').replace('&quot;','"').replace('&#39;',"'")
    t=re.sub(r'\s+',' ',t).strip()
    PLAIN[name]=t; return t
def assert_in(name, s):
    if s in F[name]: return s
    ss=re.sub(r'<[^>]+>',' ',s); ss=re.sub(r'\s+',' ',ss).strip()
    if ss in plain(name): return s
    # {var} → {{ var }} 형태
    pat=re.escape(s)
    for m in re.finditer(r'\{(\w+)\}', s):
        pat=pat.replace(re.escape(m.group(0)), r'\{\{[^}]*?'+re.escape(m.group(1))+r'[^}]*?\}\}')
    if re.search(pat, F[name], flags=re.S): return s
    raise AssertionError(f'NOT FOUND in {name}: {s[:80]}')
def norm(html):
    s=re.sub(r'\{#.*?#\}','',html,flags=re.S); s=re.sub(r'<[^>]+>',' ',s); s=re.sub(r'\{\{.*?\}\}',' {…} ',s); s=re.sub(r'\s+',' ',s); return s.strip()

groups={}
# ── 1. 이메일 (delivery.py build_message / _subject) ────────────────────────────
email=[]
def E(id_, where, ko, vars=None, note='', checked=True):
    if checked: assert_in('delivery.py', ko)
    email.append({'id':id_,'where':where,'ko':ko,'vars':vars or [],'note':note})
E('email.subject.newyear_990','delivery._subject()','[팔자결] 2027 신년 풀이가 준비됐어요',note='newyear_990 전용 제목')
E('email.subject.topic_990','delivery._subject()','[팔자결] {label} 핵심 한 장이 준비됐어요',['label'],'topic_990. {label}=주제 라벨(topic.labels 참고)')
E('email.subject.pdf','delivery._subject()','[팔자결] {label} 리포트 PDF가 도착했어요',['label'],'topic_9900·topic_19800(PDF)')
assert_in('delivery.py', '2027 신년')
for k in ['연애·결혼','일·이직','임신·아기','재물·돈길','인연·귀인']:
    assert_in('config.py', k)
email.append({'id':'email.label.newyear','where':'delivery._topic_label()','ko':'2027 신년','vars':[],'note':'메일 제목·본문의 {label} 값 (config.TOPICS에 없는 newyear 전용)'})
lbls={'love':'연애·결혼','work':'일·이직','baby':'임신·아기','wealth':'재물·돈길','relation':'인연·귀인'}
assert_in('config.py', lbls['work'])
for k,v in lbls.items(): email.append({'id':f'email.label.{k}','where':'config.TOPICS[topic].label','ko':v,'vars':[],'note':'{label} 로 들어가는 주제 라벨'})
E('email.from_name','mailer.from_address()','팔자결',note='보낸사람 표시 이름(현재 "팔자결 <ehdxo9518@gmail.com>"). JA/EN 표기 확정 필요(예: 팔자결 유지 / Paljagyeol)')
# text body
E('email.text.greet','delivery.build_message() text','{greet}팔자결입니다.',['greet'],'greet = "{name}님, " 또는 빈 값(이름 없을 때). JA さん/EN 이름 호칭 처리 필요')
E('email.text.lead.screen','delivery.build_message() text','결제해 주신 {label} 핵심 풀이가 준비됐어요. 아래 링크에서 바로 보실 수 있어요.',['label'],'화면(screen) 상품 — 신년 결·990원')
E('email.text.lead.pdf','delivery.build_message() text','결제해 주신 리포트를 만들어 PDF로 보내드려요.',[],'PDF 상품')
E('email.text.product','delivery.build_message() text','■ 상품: {product_name}',['product_name'],'')
E('email.text.amount','delivery.build_message() text','■ 금액: {amount:,}원',['amount'],'⚠️ JA/EN는 금액을 ¥680 / $4.99 로 써야 해요(원 단위 표기는 한국어 전용) — 코드 분기 필요')
E('email.text.body_kind.screen','delivery.build_message() text','■ 보기: 화면으로 바로 보기',[],'')
E('email.text.screen.bullet1','delivery.build_message() text','• 위 링크는 오늘부터 {days}일 동안 열려 있어요.',['days'],'')
E('email.text.screen.bullet2','delivery.build_message() text','• 화면에서 바로 확인하시고, 기간 안에 저장하거나 캡처해 두시길 권해 드려요.',[],'')
E('email.text.link.now','delivery.build_message() text','• 지금 보기: {screen_url}',['screen_url'],'')
E('email.text.link.report','delivery.build_message() text','• 리포트 페이지: {report_url}',['report_url'],'')
E('email.text.body_kind.pdf','delivery.build_message() text','■ 첨부: PDF 파일 1부{pages_line}',['pages_line'],'pages_line=" (N쪽)" 또는 빈 값')
E('email.text.pdf.bullet1','delivery.build_message() text','• 첨부된 PDF는 기간 제한 없이 소장하실 수 있어요.',[],'')
E('email.text.pdf.bullet2','delivery.build_message() text','• 다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요.',['days'],'')
E('email.text.link.again','delivery.build_message() text','• 다시 보기(기간 제한 없음): {report_url}',['report_url'],'PDF 상품 전용')
E('email.text.link.download','delivery.build_message() text','• PDF 내려받기(재열람 {days}일): {download_url}',['days','download_url'],'PDF 상품 전용')
E('email.text.footer.disclaimer','delivery.build_message() text','건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요.',[],'')
E('email.text.footer.contact','delivery.build_message() text','문의: {contact} · 팔자결',['contact'],'')
# html (visible strings in html template)
E('email.html.brand','delivery.build_message() html','팔자결',note='카드 상단 브랜드')
E('email.html.greet','delivery.build_message() html','{greet}팔자결입니다.',['greet'],'')
E('email.html.label.product','delivery.build_message() html','상품',note='금액 박스 라벨')
E('email.html.label.amount','delivery.build_message() html','금액',note='금액 박스 라벨 (원 단위 표기 주의)')
E('email.html.btn.screen','delivery.build_message() html','결과 바로 보기',note='화면 상품 버튼')
E('email.html.btn.pdf','delivery.build_message() html','PDF 바로 내려받기',note='PDF 상품 버튼')
E('email.html.note.days','delivery.build_message() html','다시 보기 링크는 오늘부터 {days}일 동안 열려 있어요.',['days'],'')
assert_in('delivery.py','건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요.<br>')
assert_in('delivery.py','문의: {e(contact)} · 팔자결')
email.append({'id':'email.html.footer.disclaimer','where':'delivery.build_message() html','ko':'건강, 법, 돈에 관한 결정은 꼭 전문가와 상의해 주세요.<br> 문의: {contact} · 팔자결','vars':['contact'],'note':'HTML 안 두 줄(줄바꿈 <br>). 실제 템플릿은 {e(contact)} 이스케이프'})
email.append({'id':'email.product_name.newyear_990','where':'config.PRODUCTS.newyear_990.name','ko':'2027 신년운세 (화면으로 보기)','vars':[],'note':'메일 ■상품 값. build_message에서 " (화면으로 보기)"를 떼고 표시 → "2027 신년운세"','checked':True})
assert_in('config.py','2027 신년운세 (화면으로 보기)')
groups['email']=email

# ── 2. 만료 410 / 지난 링크 화면 ────────────────────────────────────────────────
exp=[]
def X(id_, where, ko, file, note='', vars=None):
    assert_in(file, ko); exp.append({'id':id_,'where':where,'ko':ko,'file':file,'vars':vars or [],'note':note})
X('expired.title','report_expired.html <title>','팔자결 · 보관 기간 만료','report_expired.html')
X('expired.brand','report_expired.html .brand','팔자결','report_expired.html')
X('expired.h1','report_expired.html <h1>','보관 기간이 지나 삭제되었어요','report_expired.html')
X('expired.p1','report_expired.html <p>','이 주문의 다시 보기 링크는 결제일로부터 {retention_days}일 동안만 열려요.', 'report_expired.html', '{{ retention_days }} = 30', ['retention_days'])
assert_in('report_expired.html','기간이 끝나면 입력값(생년월일·질문 등)과 PDF·화면 데이터를 지체 없이 삭제합니다.')
exp.append({'id':'expired.p1b','where':'report_expired.html <p>','ko':'기간이 끝나면 입력값(생년월일·질문 등)과 PDF·화면 데이터를 지체 없이 삭제합니다.','file':'report_expired.html','vars':[],'note':'위 p1과 같은 문단(줄바꿈 <br>)'})
exp.append({'id':'expired.p2','where':'report_expired.html <p>','ko':'PDF로 내려받아 저장하셨다면 그 파일은 기간 제한 없이 소장하실 수 있어요.','file':'report_expired.html','vars':[],'note':'화면 상품(신년)에는 PDF가 없어 해당 없을 수 있음 — 문구 유지 여부 결정 필요'})
exp.append({'id':'expired.contact','where':'report_expired.html <p>','ko':'문의: {contact_email}','file':'report_expired.html','vars':['contact_email'],'note':'메일 링크(ehdxo9518@gmail.com)'})
exp.append({'id':'expired.btn.order','where':'report_expired.html .btn','ko':'새로 주문하기','file':'report_expired.html','vars':[],'note':'checkout_ui=true일 때만 표시(기본 미표시)'})
exp.append({'id':'expired.api.REPORT_EXPIRED','where':'app.py REPORT_EXPIRED (API JSON message)','ko':'보관 기간이 지나 삭제된 주문입니다.','file':'app.py','vars':[],'note':'GET /api/orders/<token>/screen·continue·report 등 410 응답'})
exp.append({'id':'expired.api.REPORT_EXPIRED_alt','where':'app.py /api/latpeed/result','ko':'보관 기간이 지난 주문입니다.','file':'app.py','vars':[],'note':'같은 뜻의 별칭 1곳'})
exp.append({'id':'expired.api.ORDER_REFUNDED','where':'app.py /api/orders/<token>/screen','ko':'환불된 주문입니다. 화면 열람이 닫혔어요.','file':'app.py','vars':[],'note':'410 ORDER_REFUNDED'})
exp.append({'id':'expired.api.ORDER_REFUNDED_2','where':'app.py /api/orders/<token>/continue','ko':'환불된 주문입니다.','file':'app.py','vars':[],'note':'410 ORDER_REFUNDED'})
exp.append({'id':'expired.html.refunded.screen','where':'app.py /report/<token>/screen (inline HTML, 410)','ko':'<h1>환불된 주문입니다</h1><p>환불이 완료되어 화면 열람이 닫혔어요.</p>','file':'app.py','vars':[],'note':'인라인 HTML'})
exp.append({'id':'expired.html.pdf_expired','where':'app.py /report/<token>/pdf (inline HTML, 410)','ko':'<h1>보관 기간이 지나 삭제되었습니다</h1><p>재열람 보관 기간이 끝나 입력값과 PDF가 삭제되었어요. 문의: {contact}</p>','file':'app.py','vars':['contact'],'note':'인라인 HTML(PDF 상품)'})
exp.append({'id':'expired.html.pdf_refunded','where':'app.py /report/<token>/pdf (inline HTML, 410)','ko':'<h1>환불된 주문입니다</h1><p>환불이 완료되어 PDF를 내려받을 수 없어요.</p>','file':'app.py','vars':[],'note':'인라인 HTML(PDF 상품)'})
groups['expired_410']=exp

# ── 3. 환불 규정 (refund.html) ─────────────────────────────────────────────────
html=F['refund.html']
ref=[]
title=re.search(r'<title>(.*?)</title>', html).group(1); ref.append({'id':'refund.title','where':'refund.html <title>','ko':title,'vars':[]})
assert_in('refund.html', title)
m=re.search(r'<h1>(.*?)</h1>', html); ref.append({'id':'refund.h1','where':'refund.html <h1>','ko':m.group(1),'vars':[]})
ref.append({'id':'refund.back','where':'refund.html 상단 링크','ko':'팔자결로 돌아가기','vars':[]}); assert_in('refund.html','팔자결로 돌아가기')
# h2 + following p/ul
secs=re.findall(r'<h2>(.*?)</h2>\s*<(p|ul)[^>]*>(.*?)</\2>', html, flags=re.S)
idx=0
for h2, tag, body in secs:
    idx+=1
    ref.append({'id':f'refund.s{idx}.h2','where':'refund.html <h2>','ko':h2,'vars':[]})
    if tag=='p':
        # split on <br>, links
        txt=re.sub(r'<a [^>]*>(.*?)</a>',r'\1',body); txt=re.sub(r'<span[^>]*>(.*?)</span>',r'\1',txt); txt=re.sub(r'<br\s*/?>','\n',txt)
        txt=re.sub(r'<[^>]+>','',txt).strip()
        for j,line in enumerate([x.strip() for x in txt.split('\n') if x.strip()],1):
            ref.append({'id':f'refund.s{idx}.p{j}','where':'refund.html <p>','ko':line,'vars':[]})
    else:
        for j,li in enumerate(re.findall(r'<li>(.*?)</li>', body, flags=re.S),1):
            ref.append({'id':f'refund.s{idx}.li{j}','where':'refund.html <li>','ko':li,'vars':[]})
small=re.search(r'<small>(.*?)</small>', html).group(1); ref.append({'id':'refund.small','where':'refund.html <small>','ko':small,'vars':[]}); assert_in('refund.html', small)
ref.append({'id':'refund.link.terms','where':'refund.html 하단 링크','ko':'이용약관','vars':[]}); assert_in('refund.html','이용약관')
ref.append({'id':'refund.link.privacy','where':'refund.html 하단 링크','ko':'개인정보 처리방침','vars':[]}); assert_in('refund.html','개인정보 처리방침')
groups['refund']=ref

# ── 4. 유료 화면 래퍼 (newyear_screen.html + screen.html 포함분) ────────────────
wrap=[]
for id_,where,ko in [
 ('ny_screen.title','newyear_screen.html <title>','2027 신년 결 · 팔자결'),
 ('ny_screen.h','newyear_screen.html .scr-h b','2027 신년 결'),
 ('ny_screen.footer1','newyear_screen.html .scr-f','사주를 바탕으로 한 참고용 풀이예요. 풀이 글은 AI로 만들었어요.'),
 ('ny_screen.footer2','newyear_screen.html .scr-f','이 화면은 받은 링크로 {retention_days}일 동안 다시 볼 수 있어요.'),
]:
    assert_in('newyear_screen.html', ko.split('{')[0][:20]); wrap.append({'id':id_,'where':where,'ko':ko,'vars':['retention_days'] if '{retention_days}' in ko else [],'file':'newyear_screen.html'})
assert_in('screen.html', "order.customerName ~ '님'")
wrap.append({'id':'ny_screen.name_suffix','where':'screen.html 1행 (include 앞 NAME 계산)','ko':"{{ order.customerName }}님",'vars':['order.customerName'],'file':'screen.html','note':"JA: さん / EN: 이름만 또는 's reading' — 서버 템플릿 분기 필요"})
wrap.append({'id':'ny_screen.html_lang','where':'newyear_screen.html <html lang=\"ko\">','ko':'ko','vars':[],'file':'newyear_screen.html','note':'lang="ja" / lang="en" 로 분기해야 함(화면 낭독·검색엔진)'})
groups['newyear_screen_wrapper']=wrap

# ── 5. 재열람·404·보관중 (주변 화면) ────────────────────────────────────────────
aux=[]
r404=F['report_404.html']
aux.append({'id':'report_404.title','where':'report_404.html <title>','ko':re.search(r'<title>(.*?)</title>',r404).group(1),'vars':[]})
for m in re.finditer(r'<(h1|p|div class="brand")[^>]*>(.*?)</\1>', r404, flags=re.S):
    t=re.sub(r'<[^>]+>',' ',m.group(2)); t=re.sub(r'\s+',' ',t).strip()
    if t: aux.append({'id':f'report_404.{len(aux)}','where':'report_404.html','ko':t,'vars':[]})
soft=norm(F['report.html'])
aux.append({'id':'report.html.all_visible','where':'report.html (재열람 페이지, 전체 가시 문구 790자)','ko':soft,'vars':[],'note':'플레이스홀더 {…}는 동적 값 — 원문 HTML에서 위치 확인. 템플릿 전체 JA/EN판 필요'})
hold=norm(F['report_hold.html'])
aux.append({'id':'report_hold.all_visible','where':'report_hold.html (한 권씩 확인 중)','ko':hold,'vars':[]})
groups['aux_pages']=aux

# ── 6. done.html (PayPal 캡처 후 착지 페이지) ───────────────────────────────────
d=F['done.html']
d2=re.sub(r'<script.*?</script>|<style.*?</style>','',d,flags=re.S); d2=re.sub(r'<[^>]+>',' ',d2); d2=re.sub(r'\s+',' ',d2).strip()
starts=d2.find('결제가 완료됐어요!'); d2=d2[starts:] if starts>=0 else d2
groups['done_page']=[{'id':'done.all_visible','where':'done.html (결제 완료 안내 — PayPal 후 /done.html?provider=paypal&token=… 로 착지)','ko':d2,'vars':[],'note':'전체 가시 문구. JA/EN판 필요(또는 lang 분기). ⚠️ 현재 문구는 래피드·풀이 번호 기준이라 PayPal 흐름과 맞는지 클로드 확인 필요'}]

# ── 7. 기타 ───────────────────────────────────────────────────────────────────
groups['other']=[
 {'id':'terms.privacy','where':'terms.html / privacy.html','ko':'(전체 한국어 — 이번 추출 범위 밖)','note':'refund.html은 추출했지만 terms·privacy는 별도 번역 필요. 결제 전 고지 링크로 노출되므로 JA/EN 오픈 시 번역 필요'},
 {'id':'email.product_names','where':'config.PRODUCTS.*.name','ko':'2027 신년운세 (화면으로 보기) / 핵심 한 장 (화면으로 보기) / 자세히 보기 (한 주제 · PDF 21~26쪽) / 한 주제 깊이 보기 (고민 3개 답 · PDF 25~36쪽)','note':'메일 ■상품·재열람 페이지에 노출. paypal_routes_stub.PRODUCT_NAMES에 JA/EN 초안 있음(2027年 新年の運勢 / 2027 New Year reading 등)'},
]

meta={'generated_at':'2026-12-27 KST','live_checked_at':'2026-12-27 10:55:33 KST (iwinv 실측)',
 'live_md5':{k:hashlib.md5((LIVE/k).read_bytes()).hexdigest() for k in ['delivery.py','mailer.py','config.py','app.py','report_expired.html','report_404.html','report_hold.html','report.html','screen.html','newyear_screen.html','refund.html','done.html']},
 'scope':'2027 신년 결제 후 흐름(메일·만료 410·환불·화면 래퍼·재열람·완료 안내)의 남은 한국어 원문',
 'counts':{k:len(v) for k,v in groups.items()}}
doc={'meta':meta,'groups':groups}
(OUT/'remaining_ko_strings.json').write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')

# MD
lines=['# 📬 2027 신년 — 해외(JA/EN) 번역이 남은 한국어 원문 (클로드 질문 #4 답)','',
 f"> 기준 라이브 실측 **2026-12-27 10:55:33 KST** · `delivery.py {meta['live_md5']['delivery.py']}` · `app.py {meta['live_md5']['app.py'][:8]}…` · `refund.html {meta['live_md5']['refund.html'][:8]}…` · **라이브 무변경 · 읽기 전용**",
 '', '각 행의 `ko`를 그대로 JA/EN으로 옮기면 돼요. `{...}`는 코드가 채우는 값이에요. JSON 원본: `remaining_ko_strings.json`', '']
titles={'email':'1. 이메일 — 제목·본문·HTML (delivery.py build_message)','expired_410':'2. 만료 410 / 「지난 링크」 화면 (report_expired.html + app.py 인라인)','refund':'3. 환불 안내 — refund.html 전체','newyear_screen_wrapper':'4. 유료 화면 래퍼 — newyear_screen.html (+ screen.html 포함분)','aux_pages':'5. 재열람·404·보관중 주변 화면','done_page':'6. done.html — 결제 완료 안내(PayPal 캡처 후 착지)','other':'7. 기타 메모'}
for gname,items in groups.items():
    lines += [f'## {titles[gname]}', '', '| ID | 위치 | 한국어 원문 | 변수 | 비고 |', '|---|---|---|---|---|']
    for it in items:
        ko=str(it['ko']).replace('|','\\|').replace('\n',' ⏎ ')
        vars_=','.join(it.get('vars') or []) or '—'
        note=(it.get('note') or '').replace('|','\\|')
        lines.append(f"| `{it['id']}` | {it.get('where','')} | {ko} | {vars_} | {note} |")
    lines.append('')
(OUT/'remaining_ko_strings.md').write_text('\n'.join(lines), encoding='utf-8')
print('groups', {k:len(v) for k,v in groups.items()})
print('wrote', OUT/'remaining_ko_strings.json', OUT/'remaining_ko_strings.md')
