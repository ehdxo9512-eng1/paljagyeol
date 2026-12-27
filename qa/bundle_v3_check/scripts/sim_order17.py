# -*- coding: utf-8 -*-
"""#17과 같은 상태(지금은 혼자예요) 가상 인물 990원 연애 8쪽 화면 — 라이브 pdfgen.build_screen_data + screen.html 템플릿.
라이브/DB 무변경: 가짜 order dict 로만 화면 데이터 생성(저장 0, 결제 0)."""
import os, sys, json, hashlib, pathlib

B = pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27')
os.environ.setdefault('CHECKOUT_DATA_DIR', str(B / 'sim' / 'data'))
os.environ.setdefault('TOPIC_MAKER_PATH', str(B / 'sim' / 'topic' / 'topic_maker_v2.html'))
os.environ.setdefault('PUBLIC_BASE_URL', 'https://api.paljagyeol.com')
os.environ.setdefault('REPORT_RETENTION_DAYS', '30')
(B / 'sim' / 'data').mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(B / 'cs'))

from checkout import pdfgen, config  # noqa
from jinja2 import Environment, FileSystemLoader  # noqa

OUT = B / 'qa' / 'order17_sim'
OUT.mkdir(parents=True, exist_ok=True)

PERSONA = {
    'name': '하람', 'y': 1994, 'm': 7, 'd': 21, 'time': '09:10',
    'city': '서울', 'gender': 'female', 'status_label': '지금은 혼자예요',
}
birth = {'calendar': 'solar', 'y': PERSONA['y'], 'm': PERSONA['m'], 'd': PERSONA['d'],
         'time': PERSONA['time'], 'unknownTime': False, 'leap': False,
         'city': PERSONA['city'], 'gender': PERSONA['gender']}
order = {
    'product_id': 'topic_990', 'topic': 'love', 'birth_json': json.dumps(birth, ensure_ascii=False),
    'status_label': PERSONA['status_label'], 'customer_name': PERSONA['name'],
    'payment_id': 'SIM17QA01',
}

print('config TOPIC_MAKER_PATH', config.TOPIC_MAKER_PATH, 'md5',
      hashlib.md5(pathlib.Path(config.TOPIC_MAKER_PATH).read_bytes()).hexdigest()[:8], flush=True)
print('pdfgen', hashlib.md5(pathlib.Path(pdfgen.__file__).read_bytes()).hexdigest()[:8], flush=True)

sj = pdfgen.build_screen_data(order)
(OUT / 'screen_json.json').write_text(json.dumps(sj, ensure_ascii=False), encoding='utf-8')

env = Environment(loader=FileSystemLoader(str(B / 'cs' / 'checkout' / 'templates')), autoescape=True)
tpl = env.get_template('screen.html')
html = tpl.render(screen=sj, order={'productName': '핵심 한 장 (화면으로 보기)', 'reportUrl': 'https://paljagyeol.com/report/SIM17QA01'},
                  token='SIM17QA01', retention_days=30)
(OUT / 'order17_sim.html').write_text(html, encoding='utf-8')

meta = {
    'persona': PERSONA, 'status_label': PERSONA['status_label'],
    'product': 'topic_990', 'amount': 990, 'topic': 'love', 'deliverable': 'screen',
    'note': '가상 인물(솔로) · 990원 8쪽 화면 QA용. 실주문/실결제 아님.',
    'pages': len(sj.get('pages') or []),
    'heads': [((p.get('head') or ''), (p.get('cls') or '')) for p in (sj.get('pages') or [])],
    'hold': sj.get('hold'), 'layout': sj.get('layout'), 'notice': sj.get('notice'),
    'screen_json_md5': hashlib.md5((OUT / 'screen_json.json').read_bytes()).hexdigest(),
    'html_md5': hashlib.md5((OUT / 'order17_sim.html').read_bytes()).hexdigest(),
    'html_bytes': (OUT / 'order17_sim.html').stat().st_size,
    'via': 'live pdfgen.py 9b2fa001 + live topic_maker_v2.html 2d7b0c1e + live screen.html template (로컬 사본)',
}
(OUT / 'sim_meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
print('pages', meta['pages'], 'hold', meta['hold'])
for i, (h, c) in enumerate(meta['heads'], 1):
    print(i, c, '|', h)
print('html_bytes', meta['html_bytes'])
