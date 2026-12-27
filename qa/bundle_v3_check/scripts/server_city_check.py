# -*- coding: utf-8 -*-
"""라이브 서버(latpeed.py) 도시 처리 확인 — 읽기 전용 사본(base/live/checkout, iwinv 12:13 실측 md5 일치)을 그대로 불러서
   v3.1 이 보내는 도시 이름(새 도시=영어 이름 / 기존 도시=한국어 이름)·숫자(73..141)가 어떻게 저장되는지 실측."""
import sys, json, pathlib, re, hashlib
B=pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27')
sys.path.insert(0, str(B/'base'/'live'))
print('latpeed md5', hashlib.md5((B/'base'/'live'/'checkout'/'latpeed.py').read_bytes()).hexdigest())
from checkout import latpeed  # noqa
out={}
print('CITY_NAMES len', len(latpeed.CITY_NAMES), '| last', latpeed.CITY_NAMES[-3:])
# 1) 기존 42개 한국 이름 (v3.1 data-c)
old_ko='서울 인천 대전 광주 대구 부산 강릉 제주 도쿄 베이징 상하이 홍콩 타이베이 하노이 호찌민 방콕 마닐라 싱가포르 자카르타 뭄바이 델리 두바이 모스크바 이스탄불 베를린 파리 마드리드 런던 라고스 요하네스버그 상파울루 멕시코시티 뉴욕 토론토 시카고 댈러스 덴버 로스앤젤레스 밴쿠버 호놀룰루 시드니 오클랜드'.split()
res_old=[(n,)+latpeed.parse_city_text(n) for n in old_ko]
print('old 42 names: matched', sum(1 for _,c,m in res_old if m and c==_), '/', len(old_ko), '| mismatched', [(n,c) for n,c,m in res_old if not(m and c==n)][:5])
# 2) v3.1 새 도시 69개 영어 이름 (data-c)
v31=open(B/'build'/'v31_ja.html',encoding='utf-8').read()
import html as H
pairs=re.findall(r'data-c=\\"([^"\\]+)\\"', v31)
# simpler: parse from inputs newyear list
sys.path.insert(0, str(B/'inputs'/'lang_v3_1'/'ny'))
import importlib.util
spec=importlib.util.spec_from_file_location('ny_v3_31', B/'inputs'/'lang_v3_1'/'ny'/'ny_v3.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
NEW=m.NEW
print('NEW len', len(NEW), 'first', NEW[0][1], 'last', NEW[-1][1])
new_names=[x[1] for x in NEW]
r_new=[(n,)+latpeed.parse_city_text(n) for n in new_names]
matched=[(n,c) for n,c,ok in r_new if ok]
fallback=[n for n,c,ok in r_new if not ok]
print('new 69 names: matched(True)', len(matched), '/', len(new_names), '| fallback 서울(False)', len(fallback))
print(' matched→', matched[:20])
print(' fallback sample', fallback[:20])
# 3) 숫자 73..141
r_num=[('73',)+latpeed.parse_city_text('73'), ('86',)+latpeed.parse_city_text('86'), ('141',)+latpeed.parse_city_text('141')]
print('numeric strings:', r_num)
# 4) parse_draft_input 실물 — v3.1 신년 본문 그대로 (city Osaka, lang ja, time 02:30)
body={"productId":"newyear_990","topic":"newyear","name":"","birth":{"y":1995,"m":9,"d":5},"lunar":False,"leap":False,"time":"02:30","unknownTime":False,"city":"Osaka","lang":"ja","gender":"female","babyStatus":None,"worries":[]}
p=latpeed.parse_draft_input(dict(body))
print('parse_draft_input(Osaka,lang=ja) → city=', p['city'], '| lang in payload?', 'lang' in p, '| keys', sorted(p.keys()))
p2=latpeed.parse_draft_input(dict(body, city='Washington, D.C.'))
print('parse_draft_input(Washington, D.C.) → city=', p2['city'])
p3=latpeed.parse_draft_input(dict(body, city='도쿄'))
print('parse_draft_input(도쿄) → city=', p3['city'])
p4=latpeed.parse_draft_input(dict(body, city='73'))
print('parse_draft_input("73") → city=', p4['city'])
# 5) 새 도시 이름 → 저장되는 도시 전체 표
tbl=[{'sent':n,'server_city':c,'matched':ok} for n,c,ok in r_new]
out={'city_names_len':len(latpeed.CITY_NAMES),'old42_all_ok':all(ok and c==n for n,c,ok in res_old),
     'new69_matched_true':len(matched),'new69_fallback_seoul':len(fallback),'new69_matched_map':matched,'new69_fallback':fallback,
     'numeric_73_86_141':[list(x) for x in r_num],'draft_osaka':{k:p[k] for k in ('city','time')},'draft_osaka_has_lang':'lang' in p,
     'draft_washington':p2['city'],'draft_tokyo_ko':p3['city'],'draft_73':p4['city'],'new69_table':tbl}
(B/'qa'/'server_city_check.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8')
print('saved')
