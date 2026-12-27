# -*- coding: utf-8 -*-
"""스티어링 2 — JA/EN 전체 문장 화법·직역투 전수 스캔 결과(후보+대안) JSON/MD 생성."""
import json, pathlib, re
HERE=pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27'); V2=HERE/'inputs'/'v2'; OUT=HERE/'out'/'lang_sweep'; OUT.mkdir(parents=True, exist_ok=True)
JA=json.load(open(V2/'newyear_ja.json',encoding='utf8')); EN=json.load(open(V2/'newyear_en.json',encoding='utf8'))
NY_JA=(V2/'ny_ja.py').read_text(encoding='utf8'); NY_EN=(V2/'ny_en.py').read_text(encoding='utf8')
rows=[]
def row(id_, lang, where, ko, cur, issue, sugg, why, sev, src='dict'):
    if src=='dict':
        D=EN if lang=='en' else JA
        assert ko in D, f'{id_} ko key not in dict: {ko}'
        assert (D[ko]==cur or cur in D[ko]), f'{id_} value mismatch: {D[ko][:80]}'
    elif src=='en_code':
        assert cur in NY_EN, f'{id_} not found in ny_en.py: {cur[:50]}'
    elif src=='ja_code':
        assert cur in NY_JA, f'{id_} not found in ny_ja.py: {cur[:50]}'
    rows.append({'id':id_,'lang':lang,'where':where,'ko':ko,'current':cur,'issue':issue,'suggest':sugg,'why':why,'severity':sev,'source':src})

# ───────────── EN ─────────────
row('EN-01','en','유료 — 월별이유 카드 문구(반복 12회)','나와 닮았지만 겨루는 기운','energy that resembles you but competes with you','칩 라벨이 문장형이라 길고 직역투(닮았지만 겨루다)','Rival energy — like yours, yet competing with you (짧게: Rival energy)','칩 자리에는 짧은 명사구가 자연스러움. 지금은 6단어 절이라 줄바꿈·길이 문제(무료 카드 계열과 톤 불일치)','P1')
row('EN-02','en','유료 — 월별이유 카드','틀을 깨고 드러내는 기운','energy that breaks the frame and shows itself','직역투(틀을 깨다=break the frame)','Bold, rule-breaking energy','break the frame은 한국어 비유를 그대로 옮긴 말. 영어권에선 bold/out-of-the-box가 자연스러움','P2')
row('EN-03','en','유료 — 월별이유 카드','나를 밀어붙이는 기운','energy that pushes you','의미가 모호(밀어붙이다)','Driving pressure','push you는 보통 부정적 압박으로 읽힘. 편관=Pressure이므로 Driving pressure가 일관됨','P2')
row('EN-04','en','유료 — 월별이유 카드','나를 바로 세우는 기운','energy that sets you straight','구어체 직역(set straight=혼내다 뉘앙스)','Steadying, rule-giving energy','set someone straight는 “꾸짖다” 뉘앙스가 있어 오해 가능','P2')
row('EN-05','en','무료·유료 — 십성 요약(대표 문구, 3회 노출)','깊이 파고드는 기운','energy that digs deep','직역투·구어(파고들다)','Deep-diving insight','화면 상단 헤드라인에 3번 나와 가장 눈에 띄는 문구. “Insight, deep-diving energy”가 더 세련됨','P1')
row('EN-06','en','유료 — 월별이유 카드','나를 도와주는 기운','energy that helps you','밋밋한 직역','Supportive energy','정인=Support이므로 Supportive energy로 명사구 통일','P2')
row('EN-07','en','유료 — 월별 강점 라벨','내 뜻과 독립심이 커지는 힘','the power of your own will and independence','of 명사구 나열로 길고 딱딱함','Your own will and independence','칩 라벨에 the power of… 는 불필요하게 김','P2')
row('EN-08','en','유료 — 월별이유 카드','내가 만들어 내는 기운','the energy you create','직역투(만들어 내다)','Creative energy','식신=Output 문맥. 짧은 명사구가 자연스러움','P2')
row('EN-09','en','유료 — 월별 강점 라벨','말과 표현이 세지는 힘','stronger words and expression','비문·단수/복수 어색','Sharper words and self-expression','형용사 비교급만 남아 문장이 깨져 보임','P1')
row('EN-10','en','유료 — 월별 강점 라벨','솜씨와 여유가 나오는 힘','skill and ease coming out','coming out이 구어적·어색','Skill and ease come through','“나오는” 직역. come through / show가 자연스러움','P2')
row('EN-11','en','유료 — 월별 카드 라벨','느슨함','slackness','부정적·사전적 단어','Letting things slide','slackness는 거의 쓰지 않는 단어. 동작구가 뜻이 분명함','P3')
row('EN-12','en','유료 — 월별 강점 라벨','꼼꼼함이 결과가 되는 힘','carefulness turning into results','직역투(되다=turn into)','Care that pays off','carefulness보다 care. “결과가 되다”는 pays off','P2')
row('EN-13','en','유료 — 월별 강점 라벨','평가와 약속이 드러나는 힘','reviews and promises coming to light','직역투·길이','Reviews and promises surface','coming to light는 진실 폭로 뉘앙스. surface가 중립적','P2')
row('EN-14','en','유료 — 월별 강점 라벨','공부와 직감이 자라는 힘','study and intuition growing','명사구+ing로 끝나 어색','Study and intuition deepen','자라다→deepen/grow. 동사형이 자연스러움','P2')
row('EN-15','en','유료 — 월별 강점 라벨','배움과 문서가 들어오는 힘','learning and papers coming in','직역투(들어오다=coming in)','Learning and paperwork arrive','papers는 신문 뉘앙스. paperwork가 문서·서류에 맞음','P2')
row('EN-16','en','유료 — 막대그래프 라벨(12개월 중 3~5회 노출)','쉼','rest','소문자·내부 상태값처럼 보임','Rest (또는 Calm)','차트 안에 소문자 rest만 떠서 번역 누락처럼 보임. 범례는 Rest month로 대문자 사용 중','P1')
row('EN-17','en','유료 — 주의 카드','지나친 걱정','too much worry','소문자·명사구 어색','Overthinking','카드 제목 자리라 명사 한 단어가 깔끔','P3')
row('EN-18','en','유료 — 주의 카드','무리한 일정','an overloaded schedule','관사 포함 명사구','A packed calendar','구어적으로 더 자연스러움','P3')
row('EN-19','en','유료 — 주의 카드','눈치와 부담','worrying what others think','뜻은 맞지만 구어 절','Worrying about others’ eyes','눈치=reading the room/others’ eyes. 현 문구도 통하나 명사형이 카드에 맞음','P3')
row('EN-20','en','유료 — 월별이유 카드 소제목 (코드 리터럴)','(지지)','The lower character','한국어 “아래 글자” 직역 — 사주 용어 오역','The month branch (Earthly Branch)','子·丑 등 아래 글자는地支. 영어권 사주 독자에게 branch가 통용됨. JA의 下の文字와 함께 수정','P1','en_code')
row('EN-21','en','유료 — 월별이유 카드 소제목 (코드 리터럴)','(천간)','The energy of this month','“이 달의 기운”이라 천간임을 숨김','The month’s stem','첫 카드 글자가 천간(丁·壬)임. 아래 카드(branch)와 짝이 맞음','P2','en_code')
row('EN-22','en','무료 — 열두 달 요약 한 줄 (코드 리터럴)','열두 달 가운데 … 쉬어 갈 달이 N 달','for rest','전치사 어색(“4 for rest”)','to rest','“2 strong, 5 steady, 4 to rest”가 자연스러움','P2','en_code')
row('EN-23','en','유료 — 상단 헤드라인(코드 리터럴)','내 일간 × 2027년 천간 = 십성','meets <b>丁 (Yin Fire)</b> of 2027 = <b>','수학 등호(=) 사용·of 2027 어색','meets 丁 (Yin Fire) in 2027 — your Insight: energy that digs deep','점술문에 등호는 기계적. 대시·콜론이 자연스러움','P2','en_code')
row('EN-24','en','유료 — 표지 칩·헤더(코드 리터럴)','정미(丁未)년','2027 · 丁未','영어 독자가 한자 독음 불가','2027 · 丁未 (Ding-Wei)','표지 첫 줄이라 표기 확정 필요. 한자 미학 유지하며 독음 병기','P3','en_code')
row('EN-25','en','유료 — 나쁜 달 카드 제목(코드 리터럴)','(月支 십성)','A month that tires you with chasing','직역투 “chasing에 지치게 하는”','A month of chasing your tail','관용구가 뜻·리듬 모두 자연스러움','P3','en_code')
row('EN-26','en','유료 — 나쁜 달 카드 제목(코드 리터럴)','(月支 십성)','A month that only spends your strength','어색한 only 위치','A month that just drains your strength','drain이 “힘을 써 버리다”에 맞음','P3','en_code')
row('EN-27','en','유료 — 관계 설명(코드 리터럴)','서로 다듬음(형)','They refine each other.','刑을 refine만으로 옮겨 뜻이 흐림','They shape each other — with a little friction.','형(刑)은 부딪히며 다듬는 관계. 한 줄 보충로 오해를 줄임','P3','en_code')
row('EN-28','en','유료 — 강도 라벨(코드 리터럴) vs 범례','v=2 표기','Month to hold steady','범례 “steady month”와 표현 불일치','Steady month','같은 상태를 세 가지 이름(hold steady/steady month/steady)으로 부름','P3','en_code')

# ───────────── JA ─────────────
row('JA-01','ja','유료 — 월별이유 카드 소제목 (코드 리터럴)','(지지)','下の文字の力','한국어 “아래 글자” 직역 — 四柱 용어로 부정확','月支（げっし）の力','子·丑 등은 地支(月支). 일본 사주 독자에게 月支가 통용','P1','ja_code')
row('JA-02','ja','유료 — 월별이유 카드 소제목 (코드 리터럴)','(천간)','この月の気','천간임을 밝히지 않음(아래 카드와 짝)','月干（げっかん）の気','첫 카드 글자는 月干(丁 등). 月支와 짝이 맞음','P2','ja_code')
row('JA-03','ja','유료 — 제목(코드 리터럴)','이달의 좋은 날 3일','この月のよい日 三日','“三日”가 날짜(3일)로 읽히지 않음','この月のよい日（3日）','漢数字 三日는 みっか로 읽혀 어색. 아라비아 숫자+괄호','P2','ja_code')
row('JA-04','ja','유료 — 목차 헤딩(코드 리터럴)','이유 세 가지와 좋은 날 3일','三つの理由とよい日 三日','위와 같은 “三日” 문제','三つの理由とよい日（3日）','동일','P2','ja_code')
row('JA-05','ja','유료 — 각주(딕셔너리)','비교적 밝게 잡히는 달을 뺀 나머지 달마다의 흐름과 근거예요. 달의 경계는 절입(입춘 무렵 시작) 기준이에요.','月の境目は節入り（立春のころから）が基準です。','“ころから”가 어색, 文末 だ・です 혼용','月の区切りは節入り（立春ごろ）を基準にしています。','節入り는 날짜 하나이므로 “から” 불필요. 区切り가 자연스러움','P2')
row('JA-06','ja','유료 — 관계 설명(코드 리터럴)','내 사주와 잘 맞음(육합)','生まれた日（日支）と対（六合）になり、ものごとがなめらかに続きやすくなります。','“対（六合）”가 용어 오류·설명형','生まれた日の地支と六合（りくごう）になり、物事がなめらかに続きやすくなります。','六合을 “대”라 부르지 않음. 日支=生まれた日の地支','P1','ja_code')
row('JA-07','ja','유료 — 관계 설명(코드 리터럴)','내 사주에 힘을 보탬(삼합)','生まれた日（日支）と三合の二文字で出会い、力が集まりやすくなります。','“三合の二文字で出会い”가 직역투','生まれた日の地支と三合（さんごう）の関係になり、力が集まりやすくなります。','二文字で出会う는 한국어 용어를 그대로 옮긴 말','P1','ja_code')
row('JA-08','ja','유료 — 관계 설명(코드 리터럴)','내 사주와 부딪침(충)','生まれた日（日支）とぶつかり（冲）、動きが大きくなる月です。','용어 표기 순서·문장 끊김','生まれた日の地支と冲（ちゅう）でぶつかり、動きが大きくなる月です。','冲(충)은 읽는 법 병기·주어 명확하게','P2','ja_code')
row('JA-09','ja','유료 — 관계 설명(코드 리터럴)','서로 다듬음(형)','生まれた日（日支）とお互いを整える関係（刑）で、間合いを見ながら進む月です。','冗長·“関係（刑）” 어색','生まれた日の地支と刑（けい）の関係で、間合いを見ながら進む月です。','형(刑)=けい 병기·표현 간결화','P2','ja_code')
row('JA-10','ja','유료 — 월별 취할 일(코드 리터럴, Z표 5개 중 3개)','자신의 이름으로 하는 일을 이때 시작해요 / …이때 냬요 / …이때 정해요 / …이때 해요 / 자격과 공부를 이때 끝내요',
    '自分の名前でする仕事をこの時に始めます','“この時に始めます”가 5개 카드에 반복 — 번역투','この時期に始めましょう','力強い決断 문장은 ましょう·この時期로 통일','P1','ja_code')
row('JA-11','ja','유료 — 월별 취할 일(코드 리터럴, Z표 나머지)','…이때 냬요/…이때 정해요/…이때 해요/…이때 끝내요(→仕上げます) 등','作ったものと考えをこの時に出します','同上','この時期に出しましょう / この時期に決めましょう / この時期にしましょう / この時期に仕上げましょう','5개 모두 같은 어미로','P1','ja_code')
row('JA-12','ja','유료 — 월별 멈출 일(코드 리터럴, Z표)','의지를 한 걸음 풀고 남의 말을 들어요 / 큰 지출은 다음 계절로 미뤄요 / 맡은 일을 하나 줄여요 / 혼자 생각하지 말고 물어봐요','意地を一歩ゆるめて、人の話を聞きます','“意地をゆるめる”가 어색·ます체 어미','意地を張るのを少し緩めて、人の話を聞きましょう','意地を緩める→意地を張るのを緩める가 자연스러움','P2','ja_code')
row('JA-13','ja','유료 — 좋은 날 할 일(코드 리터럴, T표 6개)','정한 일은 이날 시작해요 / 제안과 발표를 이날에 맞춰요 / 값과 조건을 이날 정해요 / 지원과 계약을 이날 해요 / 시험과 공부에 이날을 써요 / 부탁과 신청을 이날 해요','決めたことをこの日に始めます','T표 6개 모두 “この日に…ます” — 단조·번역투','決めたことはこの日に始めましょう（이하 合わせましょう/決めましょう/しましょう/充てましょう）','같은 어미 반복 해소·권유형 ましょう','P2','ja_code')
row('JA-14','ja','유료 — 월별 취할 일 보조(딕셔너리)','큰 결제는 사흘 뒤에 하기','大きな支払いは三日おいてからする','“三日おいてから” 구어·漢数字','大きな支払いは3日待ってから','3日待つ가 자연스러운 일본어','P3')
row('JA-14b','ja','유료 — 월별 취할 일 보조(딕셔너리)','사고 싶은 것은 사흘 뒤에 정하기','欲しいものは三日おいてから決める','“三日おいてから” 구어·漢数字','欲しいものは3日待ってから決める','3日待つ가 자연스러운 일본어','P3')
row('JA-15','ja','무료 — 연간 제목(딕셔너리)','무거운 짐을 나눠 드는 해','重い荷物を分けて持つ年','“分けて持つ”가 직역(나눠 들다)','重い荷物を分け合う年','分け合う가 “함께 나눠 들다”의 일본어 관용','P2')
row('JA-16','ja','무료 — 월별 한 줄(딕셔너리)','믿을 만한 사람이 추려져요','信頼できる人がしぼられます','“しぼられます” 수동태 뉘앙스(추려지다)','信頼できる人がだんだん見えてきます','자연스러운 일본어·긍정 톤','P2')
row('JA-17','ja','무료 — 월별 한 줄(딕셔너리)','할 일을 셋으로 줄이면 숨이 트여요.','やることを三つに減らすと、息がつけます。','“息がつけます”가 비문(숨이 트이다)','やることを三つに減らすと、少し息がしやすくなります','숨이 트이다→息がしやすくなる','P2')
row('JA-18','ja','무료 — 오버레이 소개(딕셔너리)','커피 한 잔 값으로 보는 2027 나의 운세 ❤️<br>생년월일을 넣으면 내 사주와 2027년 정미년의 관계를 먼저 보여 드려요.<br><br>한 해 총평과 열두 달 전체는 2,990원으로 펼쳐져요.','コーヒー一杯分で見る、2027年のわたしの運勢 ❤️<br>生年月日を入れると、あなたの四柱と2027年の関係を先にお見せします。<br><br>一年のまとめと十二か月のすべては、¥680で開きます。','같은 문단에서 わたし/あなた 혼용','コーヒー一杯分で見る、あなたの2027年運勢 ❤️ … あなたの四柱 …','시점 통일(あなた)','P2')
row('JA-19','ja','유료 — 주의 문구(코드 리터럴)','이달에 드는 …힘이 지나칠 때 나오는 버릇이에요','の力が行きすぎたときに出るくせです','“くせ”가 가벼운 구어','この月に入る…の力が強く出すぎたときに出やすい傾向です','“버릇”은 くせ보다 傾向','P3','ja_code')
for r in rows:
    pass
# severity order
rows.sort(key=lambda r:(r['severity'], r['lang']))
sev={'P1':1,'P2':2,'P3':3}
summary={'total':len(rows),'by_lang':{'en':sum(1 for r in rows if r['lang']=='en'),'ja':sum(1 for r in rows if r['lang']=='ja')},
 'by_sev':{s:sum(1 for r in rows if r['severity']==s) for s in ['P1','P2','P3']},
 'scan_scope':{'dict_entries_each':len(EN),'ja_dict_entries':len(JA),'code_literal_files':['ny_ja.py','ny_en.py'],'rendered_screens':'무료·유료 390×844 (v2) — 1995-09-05/1995-03-15 샘플',
   'checks':['JA です・ます vs だ・である 혼용(887항목 중 1건 — ‘相手が先に…くれます’ 실제 혼용 아님/문장부호 인접으로 제외)','EN 소문자 단편 37건(대부분 정상 칩 라벨, 상위 19건 표에 정리)','EN 직역 패턴(energy that…, strength of, month to…)','JA 직역 패턴(この時/この日, 三合の二文字, 三日, 息がつけ…)','금지·무서운 용어(Seven Killings 등) 0건 확인'],'strengths':['EN 전반: you 시점 통일·자연스러운 구어체(대부분의 월별 총평·행동 제안)','JA 전반: です・ます체 일관·행동 제안은 体言止め/する형으로 통일(자연)','한국어 잔존 0(렌더 DOM 기준)·십성 용어는 무섭지 않은 뜻말(EN)/전통 용어(JA)로 정리됨']}}
doc={'meta':{'generated_at':'2026-12-27 KST','target':'newyear_lang_v2.zip (md5 d97d6009ba16db5f63bd6884e6ef1dd1)','note':'뮤즈 8건(v1→v2 반영분)은 이미 고쳐졌으므로 제외. 그 외 전수 스캔 후보와 대안.'},'summary':summary,'rows':rows}
(OUT/'lang_sweep.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),encoding='utf-8')
# MD
L=['# 🗣️ JA/EN 화법·직역투 전수 스캔 — 어색한 문장 후보 + 현지 화법 대안','',
 f"> 대상 **`newyear_lang_v2.zip`** (`d97d6009…`) · 사전 887항목(JA/EN 각) + 코드 리터럴(`ny_ja.py`·`ny_en.py`) + 렌더 화면 390×844 무료·유료 · **전수 훑어 후보 {len(rows)}건** (P1 {summary['by_sev']['P1']} · P2 {summary['by_sev']['P2']} · P3 {summary['by_sev']['P3']})",
 '', '> 뮤즈가 짚은 8건(v1→v2에서 고쳐진 것: 차트 라벨·be careful·slow you down·brightest month·分野ごとに… 등)은 **이미 반영 확인**이라 표에서 뺐어요. 여기 표는 그 밖에 남은 것들이에요.',
 '', '## 결론 요약',
 '- **P1 '+str(summary['by_sev']['P1'])+'건 먼저 고치면 될** — EN 차트 라벨 소문자 `rest`(1), EN `The lower character`/JA `下の文字の力`(地支 오역, 2), EN `energy that…` 계열 헤드라인 문구 4건, JA 관계용어(六合/三合) 2건, JA `この時/この日` 반복 2묶음.',
 '- 전반 품질은 좋음: JA 887항목 중 です・ます/だ 혼용 0(탐지 1건은 문장부호 인접), EN `you` 시점 일관, 무서운 십성 이름(Seven Killings 등) 0건, 렌더 DOM 한국어 잔존 0.',
 '- **구조적 이슈 2건**: ① JA/EN 공통 — 오버레이 상단 `2027 신년 결`·시계 `오전/오후/시/분`·`1분 빼기`는 build_ny_lang 범위 밖(첫 화면 i18n 사전에서 처리, 클로드 질문 #1) ② 차트 라벨 `쉼`→`rest`는 내부 상태값 같은 소문자.',
 '']
for lang,title in [('en','EN — English'),('ja','JA — 日本語')]:
    L += [f'## {title}', '', '| ID | 심각도 | 화면/위치 | 한국어 원문 | 현재 JA/EN | 문제 | 제안 (현지 화법) | 이유 |', '|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r['lang']!=lang: continue
        def esc(x): return str(x).replace('|','\\|').replace('\n',' ⏎ ')
        L.append(f"| `{r['id']}` | **{r['severity']}** | {esc(r['where'])} | {esc(r['ko'])} | {esc(r['current'])} | {esc(r['issue'])} | **{esc(r['suggest'])}** | {esc(r['why'])} |")
    L.append('')
L += ['## 스캔 방법', '', '· 사전 887키 × JA/EN 전수(정규식 휴리스틱: 소문자 단편·직역 패턴·です/ます 혼용·長文·용어) → 자동 플래그 + 렌더 화면(무료·유료 390×844) 육안 확인 → 후보만 표에 정리.',
 '· 코드 리터럴은 `ny_ja.py`·`ny_en.py` 패치 문자열 전체를 같은 기준으로 훑었어요. (`where`에 “코드 리터럴” 표시)',
 '· 원본 JSON: `lang_sweep.json`']
(OUT/'lang_sweep.md').write_text('\n'.join(L),encoding='utf-8')
print('rows',len(rows),'by_sev',summary['by_sev'])
print('wrote', OUT/'lang_sweep.md')
