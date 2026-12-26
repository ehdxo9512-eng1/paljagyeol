#!/usr/bin/env python3
"""팔자결 책 자동 검사 8판
사용: python3 gate.py [--date 2026-12-26] [--sex f|m] [--partner f|m] [--age 34] [--state early|mid|wait|care] [--expect 쪽수] [--graph 값.json] [--json 결과.json] 책.pdf ...
파일 이름에 주제_가격(love_9900 등)이 있으면 쪽수, 고민 수, 그림 수까지 봐요.
끝값: 0 합격 / 1 불합격(배포 멈춤) / 2 발송 멈춤(깨진 값, 빈 쪽, 검은 쪽, 쪽수 모자람, 금지말)"""
import sys,re,json,argparse,collections,datetime,difflib,warnings
warnings.filterwarnings('ignore')
import pymupdf as F
import numpy as np
PAGES={'love_9900':(33,33),'love_19800':(41,41),'wealth_9900':(38,38),'wealth_19800':(43,45),'relation_9900':(32,32),'relation_19800':(38,38),'work_9900':(31,32),'work_19800':(41,41),'baby_9900':(32,33),'baby_19800':(40,41)}
# 임신 상태별: early 12주 이하, mid 임신 중, wait 기다림, care 시술 (2026-12-25 실서버 쪽수)
BABY={'early':((15,15),(23,23)),'mid':((17,17),(25,25)),'wait':((32,33),(40,41)),'care':((32,33),(40,41))}
STOP={'검사 값 빠짐','깨진 값','빈 쪽','검은 쪽','쪽수','금지말','고민 답'}
R=[('깨진 값',r'undefined|NaN|\bnull\b|\[object|\{\{|\}\}|%s|備|�'),
('금지말',r'까닭|쓴소리|잠금|참고용|\(참고\)|좋아요에|좋은 날 세 번|심화 대운|30일 (뒤|후|이내).{0,6}삭제|—|→'),
('띄어 갈라짐',r'20 27년|20 26년|20 28년'),
('흔한 조언',r'하루에 하나씩|습관 하나를|1분 소개|지원할 곳 다섯|하루는 푹|최선을 다|긍정적|자신감을 가|스트레스를 관리|규칙적인 생활|마음가짐|꾸준히 노력|면접 전날|이력서를 자리마다|외운 말을 그대로'),
('단정',r'반드시|무조건|틀림없|100 ?%|\d+(\.\d+)? ?%|\d[\d,]* ?만 ?원|\d+ ?억|상위 \d|[SABC]등급|용신은|용신이|속궁합|당첨돼|합격해요|임신돼|이혼하게|죽|최고의|가장 좋은 사주'),
('겁주기',r'큰일 나|(?<![가-힣])망해|(?<![가-힣])망하|불행해|재앙|저주|액운|살이 끼'),
('다른 회사 말투',r'도사님|신령|부적|굿을')]
OKX=r'당첨은 맞힐 수|죽을 끓|풀죽|기죽|죽이 맞|1336|부동산'
GOD=r'비견|겁재|식신|상관|편재|정재|편관|정관|편인|정인|비겁|식상|재성|관성|인성|\([가-힣]\)'
NEED={'이에요':1,'예요':0,'이라':1,'은 ':1,'는 ':0,'을 ':1,'를 ':0,'과 ':1,'와 ':0,'으로':1}
MASC=r'우직|어깨가 넓|사나이|남자다운|듬직한 체격';FEM=r'여성스러운|아가씨|새색시'
def jong(c):return (ord(c)-44032)%28
N=lambda s:re.sub(r'[^가-힣0-9一-龥]','',s)
def img(pg):
    x=pg.get_pixmap(matrix=F.Matrix(.5,.5));return np.frombuffer(x.samples,np.uint8).reshape(x.height,x.width,x.n)[:,:,:3].astype(int)
def look(a):
    h,w=a.shape[:2];m=a[:,int(w*.08):int(w*.92)];r=(m.max(1)-m.min(1)).max(1)>45;i=np.where(r)[0]
    dark=(a.max(2)<14).mean()
    return (None if not len(i) else (i[0]/h,1-i[-1]/h)),dark
def graph(v,reason=''):
    """그래프 숫자 검사(책 만드는 단계에서 불러요). v=막대 값, reason=모두 같을 때 붙인 한 줄"""
    if not v or any(not isinstance(x,(int,float)) for x in v):return ['막대 값이 비었거나 숫자가 아니에요']
    if len(set(v))==1:return [] if reason else ['모두 같은 높이인데 이유 한 줄이 없어요']
    return [] if max(v)-min(v)>=.5 else ['차이가 거의 없는데 다르게 보여요']
def check(p,o):
    bad=[];d=F.open(p);n=len(d);T=[re.sub(r'\s+',' ',g.get_text()).strip() for g in d];nm=p.split('/')[-1]
    key=re.search(r'(love|wealth|relation|work|baby)_(9900|19800)',nm);key=key and key[0];S=[];nokey=not key
    add=lambda i,k,t:bad.append((i,k,t))
    if key:
        lo,hi=PAGES[key]
        if key.startswith('baby') and o.state:lo,hi=BABY[o.state]['19800' in key]
        elif key.startswith('baby'):add(0,'검사 값 빠짐','임신은 --state early|mid|wait|care 가 있어야 해요')
        if o.expect:lo=hi=o.expect
        if not lo<=n<=hi:add(0,'쪽수',f'{n}쪽, {lo}~{hi}쪽이어야 해요')
    if nokey:add(0,'검사 값 빠짐','파일 이름에 주제_가격(예: love_9900)이 없어서 쪽수와 고민 답을 못 봤어요')
    if not o.sex:add(0,'검사 값 빠짐','--sex 가 없어요')
    if not o.age:add(0,'검사 값 빠짐','--age 가 없어서 나이에 안 맞는 말을 못 봤어요')
    if key and key.startswith('love') and not o.partner:add(0,'검사 값 빠짐','--partner 가 없어서 성별에 안 맞는 말을 못 봤어요')
    notext=[]
    for i,t in enumerate(T,1):
        b,dark=look(img(d[i-1]))
        if b is None:add(i,'빈 쪽','아무것도 없어요')
        elif dark>.93:add(i,'검은 쪽','%d%%가 검어요'%(dark*100))
        elif 2<i<n:
            # 쪽을 거의 덮는 그림(어두운 하늘)은 위 30%까지 괜찮아요
            pic=any(F.Rect(x['bbox']).get_area()>d[i-1].rect.get_area()*.45 for x in d[i-1].get_image_info())
            if b[1]>(.18 if pic or len(t)<12 else .15):add(i,'아래 빈 곳','%d%%'%(b[1]*100))
            if b[0]>(.30 if pic or len(t)<12 else .15):add(i,'위 빈 곳','%d%%'%(b[0]*100))
        if len(t)<12:notext.append(i)
        for k,rx in R:
            for m in re.finditer(rx,t):
                c=t[max(0,m.start()-14):m.end()+14]
                if not re.search(OKX,c):add(i,k,c)
        for m in re.finditer('('+GOD+')('+'|'.join(NEED)+')',t):
            if bool(jong(m[1].strip('()')[-1]))!=bool(NEED[m[2]]):add(i,'받침',m[0])
        if o.partner=='f' and 'love' in (key or ''):
            for m in re.finditer(MASC,t):add(i,'성별에 안 맞는 말',m[0])
        if o.partner=='m' and 'love' in (key or ''):
            for m in re.finditer(FEM,t):add(i,'성별에 안 맞는 말',m[0])
        if o.sex=='f':
            for m in re.finditer(r'(당신|나|내)(은|는|가)? (우직한|듬직한) (남자|사나이)|사나이|남자답|형님 같',t):add(i,'성별에 안 맞는 말',m[0])
        if o.sex=='m':
            for m in re.finditer(r'여장부|현모양처|맏며느리|여성스러',t):add(i,'성별에 안 맞는 말',m[0])
        if o.age:
            rx='|'.join(([r'은퇴|퇴직금|손주|며느리|사위'] if o.age<45 else [])+([r'개강|수강 신청|수능|등굣길|기말고사|첫 아르바이트'] if o.age>=27 else []))
            for m in re.finditer(rx,t) if rx else []:add(i,'나이에 안 맞는 말',m[0])
        m=re.search(r'(?<!\d)(\d{1,2}) ?/ ?(\d{2})(?!\d)',t)
        if m and int(m[2])==n and int(m[1])!=i:add(i,'쪽번호',m[0])
        if 2<i<n and '용어 풀이' not in t[:12]:
            for s in re.split(r'(?<=[요다])[.!?] ?',t):
                s=s.strip()
                if len(N(s))>=9:S.append((i,s))
    # 같은 문장, 거의 같은 문장
    c=collections.defaultdict(set)
    for i,s in S:c[N(s)].add(i)
    for k,L in c.items():
        if k.startswith('시를뺀여섯글자') or '입장에서보면' in k:continue
        # 임신 책의 의료 안내는 답마다 있어야 해요
        if (key or '').startswith('baby') and re.search(r'의사|병원|의료|의학|진단|진료|산부인과',k):continue
        if len(L)>1 and len(k)>=14:add(min(L),'같은 문장',f'{sorted(L)} {k[:34]}')
        elif len(L)>2:add(min(L),'짧은 말 되풀이',f'{sorted(L)} {k[:34]}')
    ks=[k for k in c if len(k)>=20]
    for x in range(len(ks)):
        for y in range(x+1,len(ks)):
            a,b=ks[x],ks[y]
            if abs(len(a)-len(b))<=4 and a[:3]==b[:3] or a[-8:]==b[-8:] and abs(len(a)-len(b))<=4:
                q=difflib.SequenceMatcher(None,a,b)
                if q.quick_ratio()>.93 and q.ratio()>.93 and not re.search(r'까지|달이에요|편이에요',a+b):add(min(c[a]),'거의 같은 문장',f'{sorted(c[a]|c[b])} {a[:34]}')
    # 목차
    toc=[(a.strip(),int(b)) for a,b in re.findall(r'(?<!\d)\d\d (.+?) (\d{1,2})(?:~\d{1,2})? ?쪽',T[1])] if n>1 else []
    if n>1 and len(toc)<8:add(2,'목차','목차 줄을 읽지 못했어요')
    k=[b for a,b in toc]
    if k!=sorted(k):add(2,'목차 순서',str(k))
    for a,b in toc:
        if b>n:add(2,'목차',f'「{a}」 {b}쪽이 없어요')
        elif b not in notext and N(a)[:7] not in N(T[b-1]) and '달마다' not in a:add(2,'목차 제목',f'「{a}」이 {b}쪽에 없어요')
    # 고민 답
    if key:
        A=[(i,t) for i,t in enumerate(T,1) if re.match(r'(첫|두|세) 번째 고민|내 고민',t)];mx=1 if '9900' in key else 3
        if o.asks is None:add(0,'검사 값 빠짐','--asks(손님이 적은 고민 수)가 없어요')
        elif len(A)!=o.asks:add(0,'고민 답',f'손님 고민 {o.asks}개인데 답은 {len(A)}쪽이에요')
        if len(A)>mx:add(0,'고민 답',f'답이 {len(A)}쪽인데 이 상품은 {mx}개까지예요')
        for i,t in A:
            if len(N(t))<180:add(i,'고민 답','글이 너무 짧아요')
    # 날짜
    if o.date:
        t0=datetime.date.fromisoformat(o.date)
        for i,t in enumerate(T,1):
            for m in re.finditer(r'(20\d\d)년 (\d+)월 (\d+)일~(?:(20\d\d)년 )?(\d+)월 (\d+)일',t):
                y=int(m[1]);y2=int(m[4] or y);e=datetime.date(y2,int(m[5]),int(m[6]))
                if e<t0:add(i,'지난 날짜',m[0])
                elif e>t0+datetime.timedelta(days=400):add(i,'너무 먼 날짜',m[0])
            # 날짜 하나만 적힌 곳(태어난 날은 빼요)
            for m in re.finditer(r'(?<!~)(20[2-9]\d)년 (\d+)월 (\d+)일(?!~|까지)(.{0,8})',t):
                try:e=datetime.date(int(m[1]),int(m[2]),int(m[3]))
                except ValueError:add(i,'없는 날짜',m[0]);continue
                if e<t0 and '태어' not in m[4] and '출생' not in m[4]:add(i,'지난 날짜',m[0])
        # 열두 달: 개수, 오늘이 첫 달 안에 있는지, 앞 달 끝 다음 날이 다음 달 시작인지
        mp=[(i,t) for i,t in enumerate(T,1) if re.match(r'20\d\d년 \d+월 ·',t)];L=[]
        if mp and len(mp)!=12:add(0,'열두 달',f'달 쪽이 {len(mp)}개예요')
        for i,t in mp:
            m=re.search(r'(20\d\d)년 (\d+)월 (\d+)일~(?:(20\d\d)년 )?(\d+)월 (\d+)일',t)
            if m:L.append((i,datetime.date(int(m[1]),int(m[2]),int(m[3])),datetime.date(int(m[4] or m[1]),int(m[5]),int(m[6]))))
            else:add(i,'열두 달','날짜 범위가 없어요')
        if L and not L[0][1]<=t0<=L[0][2]:add(L[0][0],'열두 달',f'오늘이 첫 달 {L[0][1]}~{L[0][2]} 안에 없어요')
        for a,b in zip(L,L[1:]):
            if a[2]+datetime.timedelta(days=1)!=b[1]:add(b[0],'열두 달',f'{a[2]} 다음이 {b[1]}이에요')
    else:add(0,'검사 값 빠짐','--date 가 없어서 날짜를 못 봤어요')
    if o.graph:
        # 책 만드는 단계가 남긴 {"이름":{"v":[..],"why":".."}} 기록
        G=json.load(open(o.graph))
        for k in ('열두 달','다섯 해'):
            if k not in G:add(0,'그래프',f'「{k}」 값 기록이 없어요')
        for k,g in G.items():
            for x in graph((g or {}).get('v') or [],(g or {}).get('why','')):add(0,'그래프',f'{k}: {x}')
    else:add(0,'검사 값 빠짐','--graph 가 없어서 그래프를 못 봤어요')
    return n,sorted(set(bad)),notext
if __name__=='__main__':
    P=argparse.ArgumentParser();P.add_argument('f',nargs='+');P.add_argument('--date');P.add_argument('--sex',choices=['f','m']);P.add_argument('--partner',choices=['f','m']);P.add_argument('--age',type=int);P.add_argument('--asks',type=int);P.add_argument('--json');P.add_argument('--state',choices=list(BABY));P.add_argument('--expect',type=int);P.add_argument('--graph')
    o=P.parse_args();tot=0;stop=0;J={}
    for p in o.f:
        n,b,x=check(p,o);tot+=len(b);st=[z for z in b if z[1] in STOP];stop+=len(st);J[p]=b
        print('발송 멈춤' if st else '불합격' if b else '합격',p.split('/')[-1],f'{n}쪽',f'{len(b)}건',f'(글자를 못 읽는 그림 쪽 {x}: 사람이 봐요)' if x else '')
        for i,k,t in b:print(f'   {i}쪽 {k}: {t}')
    print('모두',len(o.f),'권, 걸린 것',tot)
    if o.json:json.dump(J,open(o.json,'w'),ensure_ascii=False,indent=1)
    sys.exit(2 if stop else 1 if tot else 0)
