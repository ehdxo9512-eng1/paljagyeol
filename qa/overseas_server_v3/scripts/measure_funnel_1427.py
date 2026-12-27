# -*- coding: utf-8 -*-
"""14:06 약속 실측 — 2026-12-27 14:27 KST iwinv nginx access.log + ev + checkout.db 스냅샷(읽기 전용).

- 대시보드 필터와 같은 기준(봇 UA · 팀/QA IP · SYN 클러스터 · 09:47 QA 클러스터 · 비실사용자 제외).
- love_talk_1227 캠페인 도착 → 가격(price) → 결제 클릭(pay_click) → 결제.
- 전체 오늘 클린 유입·익명 6단계 퍼널 요약.
결과: qa/funnel_1227_1427.json
"""
import collections
import json
import pathlib
import re
import sqlite3
from urllib.parse import parse_qs, urlparse

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v3-2026-12-27')
RAW = W / 'raw'
QA = W / 'qa'

PAT = re.compile(r'^(\S+) \S+ \S+ \[(\d{2}/\w{3}/\d{4}):(\d{2}):(\d{2}):(\d{2}) \+0900\] "(\S+) (\S+) [^"]*" (\d{3}) (\S+) "([^"]*)" "([^"]*)"')
BOT_KW = ['bot', 'Bot', 'crawl', 'Crawl', 'spider', 'Spider', 'curl', 'python', 'Headless', 'headless',
          'facebookexternalhit', 'Discordbot', 'Slackbot', 'TelegramBot', 'WhatsApp', 'Dalvik', 'Infrawatch',
          'WPSetsBot', 'Googlebot', 'GoogleOther', 'Google-Safety', 'okhttp', 'meta-webindexer', 'Censys',
          'CriminalIP', 'Palo Alto', 'PerplexityBot', 'InternetMeasurement', 'TrustedByPeople', 'PublicPageSurvey',
          'PetalBot', 'Bytespider', 'Scrapy', 'Go-http-client', 'axios', 'wget', 'Java/', 'libwww', 'Lighthouse',
          'visionheight', 'Claude-User', 'Yandex', 'Ahrefs', 'Semrush', 'DuckDuckBot', 'Applebot', 'CGrab',
          'LocalDB', 'moa-shop', 'ForestEngine', 'xdns', 'Blueno', 'Yeti']
EXCL = ('35.', '34.', '44.', '52.', '54.', '32.190.', '32.191.', '184.36.', '104.29.', '104.248.',
        '57.141.', '173.252.', '69.63.', '69.171.', '66.220.', '66.249.', '66.228.', '66.132.',
        '49.247.211.241', '39.117.94.102', '223.38.226.171', '146.70.', '161.120.', '205.169.', '205.210.', '43.', '170.106.',
        '113.31.', '45.148.10.', '45.74.', '80.94.95.', '77.90.185.', '91.92.', '209.38.', '162.216.',
        '103.215.', '195.206.', '2.29.', '46.138.250.165', '64.233.', '8.138.156.31', '18.97.',
        '172.232.', '152.32.', '3.129.', '165.227.', '27.0.', '134.199.', '168.144.', '185.180.',
        '146.190.', '138.68.', '165.154.', '118.194.', '117.50.', '172.236.', '172.104.', '62.210.',
        '134.122.', '20.99.', '47.84.', '143.13.', '151.245.', '185.247.', '216.25.', '45.79.', '35.89.',
        '54.165.', '119.28.', '4.43.', '43.134.', '104.152.', '104.253.')
QAB = '94.193.159.66'
SYN = {'210.112.162.76', '202.158.158.44', '122.99.163.34', '211.249.40.11'}
QA947 = {'107.173.95.67', '142.111.102.21', '142.111.100.165', '142.111.171.145', '84.32.153.90',
         '45.41.141.172', '107.173.173.71', '142.252.35.134', '45.41.143.182'}


def is_bot(ua):
    return ua == '-' or any(k in ua for k in BOT_KW)


def is_excl(ip):
    return ip.startswith(EXCL)


def is_real(r):
    ua = r['ua']
    if 'iPhone OS 13_2_3' in ua:
        return False
    return ('Android' in ua or 'iPhone' in ua or 'Mobile' in ua) or ('utm_' in r['raw'])


rows = []
for ln in open(RAW / 'access_1227.log', encoding='utf-8', errors='replace'):
    m = PAT.match(ln.rstrip('\n'))
    if not m:
        continue
    ip, d, hh, mm, ss, meth, raw, st, sz, ref, ua = m.groups()
    rows.append(dict(ip=ip, hh=hh, t=f'{hh}:{mm}:{ss}', method=meth, path=raw.split('?')[0], raw=raw,
                     status=st, ref=ref, ua=ua))

cut = max(r['t'] for r in rows)
land_all = [r for r in rows if r['method'] == 'GET' and r['path'] in ('/', '/index.html') and r['status'] == '200']
bot = [r for r in land_all if is_bot(r['ua'])]
team = [r for r in land_all if not is_bot(r['ua']) and (is_excl(r['ip']) or r['ip'] == QAB)]
rest = [r for r in land_all if not is_bot(r['ua']) and not (is_excl(r['ip']) or r['ip'] == QAB)]
syn = [r for r in rest if (r['ip'] in SYN or 'Ads-Naver' in r['ua'])]
qa947 = [r for r in rest if r['ip'] in QA947]
rest2 = [r for r in rest if r not in syn and r not in qa947]
real = [r for r in rest2 if is_real(r)]
other = [r for r in rest2 if not is_real(r)]


def qp(r):
    q = parse_qs(urlparse(r['raw']).query)
    return ((q.get('utm_source', [''])[0] or '').lower(), (q.get('utm_medium', [''])[0] or '').lower(),
            q.get('utm_campaign', [''])[0] or '')


uv = {}
for r in real:
    uv.setdefault(r['ip'], r)


def bucket(r):
    s, m, c = qp(r)
    if c.startswith('120253'):
        return 'A_형준Meta'
    if c.startswith('ny_2027') and s == 'meta':
        return 'B_클로드Meta'
    if c == 'love_talk_1227':
        return 'L_love_talk_1227'
    if (s, m) == ('ig', 'paid') or m == 'threads_ad':
        return 'X_기타유료'
    return 'O_오가닉'


buckets = collections.defaultdict(lambda: [0, set()])
for r in real:
    buckets[bucket(r)][0] += 1
    buckets[bucket(r)][1].add(r['ip'])
buckets_first = collections.Counter(bucket(r) for r in uv.values())
hourly = collections.defaultdict(lambda: [0, set()])
for r in real:
    hourly[r['hh']][0] += 1
    hourly[r['hh']][1].add(r['ip'])
utm = collections.defaultdict(lambda: [0, set()])
for r in real:
    s, m, c = qp(r)
    utm[(s or '-', m or '-', c or '-')][0] += 1
    utm[(s or '-', m or '-', c or '-')][1].add(r['ip'])

# ---- ev (익명 6단계) ----
STEPS = ['arrive', 'hq', 'hqr', 'price', 'pay_click']
ev = []
for r in rows:
    if not r['path'] == '/ev':
        continue
    q = dict(x.split('=', 1) for x in r['raw'].split('?', 1)[1].split('&') if '=' in x) if '?' in r['raw'] else {}
    if 's' not in q:
        continue
    ev.append(dict(ip=r['ip'], t=r['t'], hh=r['hh'], q=q, ref=r['ref'], ua=r['ua']))


def camp_of_ref(ref):
    if not ref:
        return '', ''
    q = parse_qs(urlparse(ref).query)
    return ((q.get('utm_source', [''])[0] or '').lower(), (q.get('utm_campaign', [''])[0] or ''))


def ev_clean(rs):
    return [r for r in rs if not is_bot(r['ua']) and not is_excl(r['ip']) and r['ip'] not in QA947
            and r['ip'] != QAB and r['ip'] not in SYN and 'Ads-Naver' not in r['ua']]


evc = ev_clean(ev)
byip = collections.defaultdict(list)
for r in evc:
    byip[r['ip']].append(r)
for v in byip.values():
    v.sort(key=lambda x: x['t'])


def ev_group(ip):
    v = byip[ip]
    s, c = camp_of_ref(v[0]['ref'])
    if c.startswith('120253'):
        return 'A_형준Meta'
    if c.startswith('ny_2027'):
        return 'B_클로드Meta'
    if c == 'love_talk_1227':
        return 'L_love_talk_1227'
    if c.startswith('120251'):
        return 'X_유료'
    return 'O_오가닉'


grp = {ip: ev_group(ip) for ip in byip}


def funnel(ips):
    d = {}
    for s in STEPS:
        rr = [r for r in evc if r['ip'] in ips and r['q'].get('s') == s]
        d[s] = {'pv': len(rr), 'uv': len({r['ip'] for r in rr}),
                'first': min((r['t'] for r in rr), default=None), 'last': max((r['t'] for r in rr), default=None)}
    return d


love_ips = {ip for ip in byip if grp[ip] == 'L_love_talk_1227'}
love_ev = [r for r in evc if r['ip'] in love_ips]
love_first_seen = min((byip[ip][0]['t'] for ip in love_ips), default=None)

# love_talk_1227 도착(랜딩) — nginx 기준
love_land = [r for r in real if qp(r)[2] == 'love_talk_1227']
love_land_uv = {r['ip'] for r in love_land}

# ---- 결제 (checkout.db 스냅샷) ----
con = sqlite3.connect(str(RAW / 'checkout_snapshot_1427.db'))
orders_today = [dict(zip(['id', 'product_id', 'amount', 'status', 'paid_at', 'utm_source', 'utm_campaign', 'entry_channel'], r))
                for r in con.execute("select id, product_id, amount, status, paid_at, utm_source, utm_campaign, entry_channel "
                                     "from orders where paid_at >= '2026-12-26T15:00:00' order by id")]
drafts = [dict(zip(['code', 'product_id', 'created_at', 'expires_at', 'used', 'payload_len'], r))
          for r in con.execute("select code, product_id, created_at, expires_at, used_at is not null, length(payload_json) "
                               "from draft_codes order by created_at")]
con.close()

out = {
    'generated_at': '2026-12-27 14:28 KST (access.log 마지막 줄 ' + cut + ')',
    'source': 'iwinv nginx /var/log/nginx/access.log + /var/lib/paljagyeol/data/checkout.db 스냅샷 14:27 (읽기 전용)',
    'landing': {'total_200': len(land_all), 'bot': len(bot), 'team_qa_ip': len(team), 'syn': len(syn),
                'qa947_cluster': len(qa947), 'other_desktop_no_utm': len(other),
                'clean_pv': len(real), 'clean_uv': len(uv)},
    'buckets': {k: {'pv': v[0], 'uv': len(v[1])} for k, v in sorted(buckets.items())},
    'buckets_first_uv': dict(buckets_first),
    'hourly': {h: {'pv': v[0], 'uv': len(v[1])} for h, v in sorted(hourly.items())},
    'utm_top': [{'utm': list(k), 'pv': v[0], 'uv': len(v[1])} for k, v in sorted(utm.items(), key=lambda x: -x[1][0])[:12]],
    'love_talk_1227': {
        'landing_pv': len(love_land), 'landing_uv': len(love_land_uv),
        'landing_first': min((r['t'] for r in love_land), default=None),
        'landing_last': max((r['t'] for r in love_land), default=None),
        'ev_uv': len(love_ips), 'ev_first': love_first_seen,
        'funnel': funnel(love_ips),
        'paid_today': 0,
        'note': 'ev 의 ref 로 첫 캠페인을 판정(대시보드와 같은 방식). 결제 0건 — 오늘 결제 #17 은 120253044291820190(형준님 Meta) 유력 추정.',
    },
    'funnel_today': {'ev_clean_ips': len(byip), 'ev_clean_events': len(evc), 'steps': funnel(set(byip))},
    'funnel_by_group': {g: funnel({ip for ip in byip if grp[ip] == g}) for g in sorted(set(grp.values()))},
    'orders_today': orders_today,
    'drafts_now': drafts,
    'paid_today_count': len(orders_today),
}
(QA / 'funnel_1227_1427.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: out[k] for k in ('generated_at', 'landing', 'buckets', 'buckets_first_uv', 'hourly')}, ensure_ascii=False, indent=1))
print('LOVE:', json.dumps(out['love_talk_1227'], ensure_ascii=False, indent=1))
print('TODAY FUNNEL:', json.dumps(out['funnel_today'], ensure_ascii=False))
print('BY GROUP:', json.dumps(out['funnel_by_group'], ensure_ascii=False)[:1200])
print('orders today', orders_today)
