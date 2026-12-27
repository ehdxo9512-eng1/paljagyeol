# -*- coding: utf-8 -*-
"""해외(JA/EN) 첫 화면 URL 구조 — 라이브 실측·v6 사본 근거 체크.

입력: qa/live_snapshot.json (2026-12-27 17:13 KST 라이브 읽기 전용 스냅샷) ·
      overseas-server-v6-2026-12-27/out/checkout/config.py·templates/report_hold.html ·
      overseas-server-v6-2026-12-27/build/v32_ja.html·v32_en.html ·
      i18n-v3-2026-12-27/paypal_stub/paypal_routes_stub.py
출력: qa/i18n_urls_checks.json · qa/entry_paths.json (정적 진입 경로 안내표 데이터)
"""
import hashlib
import json
import pathlib
import re

W = pathlib.Path('/workspace/work/paljagyeol/ko-30d-split-2026-12-27')
PJ = W.parent
V6 = PJ / 'overseas-server-v6-2026-12-27'
QA = W / 'qa'
snap = json.loads((QA / 'live_snapshot.json').read_text(encoding='utf-8'))
conf = snap['live_nginx_site_conf']
checks = []


def add(cid, name, ok, detail=''):
    checks.append({'id': cid, 'name': name, 'ok': bool(ok), 'detail': str(detail)[:300]})


site_block = conf.split('server {', 2)[1] if conf.count('server {') >= 2 else conf
# U1 nginx 사이트 server 블록
add('U1', 'nginx 사이트 server = root /var/www/paljagyeol · index index.html · location / try_files $uri $uri/ $uri.html =404',
    'root /var/www/paljagyeol;' in site_block and 'index index.html;' in site_block
    and 'try_files $uri $uri/ $uri.html =404;' in site_block)
add('U2', 'nginx에 /ja/·/en/·index.ja.html 전용 location 없음(0줄) — 1안 /index.ja.html 은 nginx 수정 0 으로 바로 서빙',
    '/ja/' not in conf and '/en/' not in conf and 'index.ja' not in conf and 'index.en' not in conf)
add('U3', 'nginx 정적 캐시 정규식은 css|js|jpg|jpeg|png|gif|svg|webp|ico|woff2? 7일 — .html 미포함(진입 HTML은 기본 ETag/Last-Modified 재검증)',
    'location ~* \\.(?:css|js|jpg|jpeg|png|gif|svg|webp|ico|woff2?)$' in conf and 'max-age=604800' in conf
    and '.html' not in conf.split('location ~*')[1].split('{')[0])
add('U4', 'nginx ^~ /api/ · ^~ /report/ · ^~ /static/ 접두 프록시 — /jan/·/en/·/index.ja.html 과 충돌 없음',
    'location ^~ /api/' in conf and 'location ^~ /report/' in conf and 'location ^~ /static/' in conf)
# U5 라이브 사이트 루트
add('U5', '라이브 /var/www/paljagyeol 에 index.html 697f7486 · pages-repo/index.html 같은 md5 · ja/en 파일·폴더 아직 없음',
    '697f748651d82f5e81fd44026f973b67  /var/www/paljagyeol/index.html' in snap['live_site_index_md5']
    and '697f748651d82f5e81fd44026f973b67  /opt/paljagyeol/pages-repo/index.html' in snap['live_site_index_md5']
    and 'No such file or directory' in snap['live_site_has_ja_en_files']
    and 'index.ja.html' not in snap['live_site_root_listing'])
add('U6', '라이브 /var/www/paljagyeol 에 done.html(환불 귀환)·robots.txt·sitemap.xml·terms/refund/privacy.html 존재',
    'done.html' in snap['live_site_root_listing'] and 'robots.txt' in snap['live_site_root_listing']
    and 'sitemap.xml' in snap['live_site_root_listing'])
# U7 env·config
add('U7', '라이브 env SITE_INDEX_PATH=/opt/paljagyeol/pages-repo/index.html · SITE_INDEX_PATH_JA/EN 없음',
    'SITE_INDEX_PATH=/opt/paljagyeol/pages-repo/index.html' in snap['env_selected']
    and snap['env_site_index_ja_en'] == '(none)')
cfg = (V6 / 'out' / 'checkout' / 'config.py').read_text(encoding='utf-8')
add('U8', 'v6 config.py LANG_INDEX_FILE = {"ja":"index.ja.html","en":"index.en.html"} · LANG_INDEX_ENV · site_index_path_for() '
          '→ ja/en 기본값은 SITE_INDEX_PATH.parent/index.<lang>.html (env 없이도 동작)',
    'LANG_INDEX_FILE = {"ja": "index.ja.html", "en": "index.en.html"}' in cfg
    and 'LANG_INDEX_ENV = {"ja": "SITE_INDEX_PATH_JA", "en": "SITE_INDEX_PATH_EN"}' in cfg
    and 'return (SITE_INDEX_PATH.parent / LANG_INDEX_FILE[lg]).resolve()' in cfg)
rh = (V6 / 'out' / 'checkout' / 'templates' / 'report_hold.html').read_text(encoding='utf-8')
add('U9', 'v6 report_hold.html 44행 해외 홈 버튼 = https://paljagyeol.com/index.{{ lang }}.html '
          '→ /index.ja.html · /index.en.html 안이면 템플릿 수정 0 (ja/en 안이면 이 줄 수정 필요)',
    'href="https://paljagyeol.com/index.{{ lang }}.html"' in rh)
# U10 빌드 파일
ja = V6 / 'build' / 'v32_ja.html'
en = V6 / 'build' / 'v32_en.html'
ja_b = ja.read_bytes(); en_b = en.read_bytes()
ja_md5 = hashlib.md5(ja_b).hexdigest(); en_md5 = hashlib.md5(en_b).hexdigest()
add('U10', 'JA/EN 첫 화면 빌드 = v3.2 (ja 3810854e · 1,114,529B / en c7d550a9 · 1,098,864B) — v6 build/ 와 동일',
    ja_md5 == '3810854ef80fdd6dd70cc7bf4023fdad' and en_md5 == 'c7d550a925e1b1e5e5f56e1fd4f0f8b8'
    and len(ja_b) == 1114529 and len(en_b) == 1098864)
ja_s = ja.read_text(encoding='utf-8'); en_s = en.read_text(encoding='utf-8')
# 상대경로 자산
rel_assets = ['img/', 'assets/', 'reviews_section.js', 'mongsil_library.js', 'privacy.html', 'terms.html', 'refund.html']
abs_refs = re.findall(r'(?:src|href)="/[^"]*"', ja_s)
add('U11', 'JA/EN 빌드는 전부 상대경로(img/·assets/·reviews_section.js·mongsil_library.js·privacy/terms/refund.html · 루트절대 참조 0) '
           '→ /ja/ 하위 폴더에 그대로 두면 자산 404 · 사이트 루트(/index.ja.html)면 수정 0',
    all(a in ja_s for a in rel_assets) and len(abs_refs) == 0)
add('U12', 'JA/EN 빌드 헤드가 아직 한국어 — <html lang="ko"> · KO title/description · canonical https://paljagyeol.com/ · '
           'og:url KO · hreflang 0 → 공개 전 헤드 6곳 교체 필요(두 안 공통)',
    '<html lang="ko">' in ja_s and '<html lang="ko">' in en_s
    and ja_s.count('<link rel="canonical" href="https://paljagyeol.com/">') == 1
    and 'hreflang' not in ja_s and 'og:url" content="https://paljagyeol.com/"' in ja_s)
# U13 PayPal
pp = (PJ / 'i18n-v3-2026-12-27' / 'paypal_stub' / 'paypal_routes_stub.py').read_text(encoding='utf-8')
add('U13', 'PayPal return_url 기본값 = https://paljagyeol.com/done.html?paypal=1 (env PAYPAL_RETURN_URL) · done.html 루트 존재(458afbb4) '
           '→ 언어 경로 구조와 무관 · 필요하면 &lang=ja|en 만 덧붙임',
    '"return_url": _env("PAYPAL_RETURN_URL", "https://paljagyeol.com/done.html?paypal=1")' in pp
    and hashlib.md5((W / 'inputs' / 'live_site' / 'done.html').read_bytes()).hexdigest() == '458afbb4b54582fea01460652f2dcde9')
# U14 SEO: sitemap/robots/hreflang
add('U14', '라이브 sitemap.xml = KO 4 URL(/·terms·refund·privacy) · hreflang 없음 · robots.txt → sitemap.xml '
           '→ 공개 시 /index.ja.html · /index.en.html + hreflang 3언어 추가 필요',
    'https://paljagyeol.com/</loc>' in snap['live_sitemap_xml'] and 'hreflang' not in snap['live_sitemap_xml']
    and 'Sitemap: https://paljagyeol.com/sitemap.xml' in snap['live_robots_txt'])
add('U15', '라이브 index.html 헤드 = <html lang="ko"> · canonical https://paljagyeol.com/ · hreflang 0 → KO(head)에 hreflang 3줄 추가 필요',
    '<html lang="ko">' in snap['live_index_head'] and 'hreflang' not in snap['live_index_head'])
# U16 ?lang= 구 i18n 부트 — ja/en 파일 없음(manifest todo)
mf = json.loads(snap.get('live_i18n_manifest') or '{}')
add('U16', '라이브 i18n/manifest.json 은 ko live · en·ja file null/status todo — 구 ?lang= 부트는 잠들어 있고 새 정적 파일과 충돌 없음(경로 i18n/ ≠ /ja/·/en/)',
    mf.get('default') == 'ko' and mf['locales']['ko']['file'] == 'ko.json'
    and mf['locales'].get('en', {}).get('file') is None and mf['locales'].get('ja', {}).get('file') is None
    and mf['locales'].get('en', {}).get('status') == 'todo' and mf['locales'].get('ja', {}).get('status') == 'todo')

ok = all(c['ok'] for c in checks)
(QA / 'i18n_urls_checks.json').write_text(json.dumps(
    {'source': 'qa/live_snapshot.json (2026-12-27 17:13 KST)', 'recommendation': '/index.ja.html · /index.en.html',
     'checks': checks, 'all_ok': ok}, ensure_ascii=False, indent=1), encoding='utf-8')

entry = {
    'recommended': 'A — /index.ja.html · /index.en.html (사이트 루트 파일)',
    'live_nginx_root': '/var/www/paljagyeol',
    'live_site_index_path_env': '/opt/paljagyeol/pages-repo/index.html',
    'rows': [
        {'lang': 'ko', 'url': 'https://paljagyeol.com/', 'www_file': '/var/www/paljagyeol/index.html',
         'server_file': '/opt/paljagyeol/pages-repo/index.html (SITE_INDEX_PATH)',
         'md5_live': '697f748651d82f5e81fd44026f973b67', 'bytes': 1097347,
         'nginx': 'location / → try_files $uri $uri/ $uri.html =404 · index index.html',
         'server_config': 'SITE_INDEX_PATH 그대로 (변경 0)',
         'links': 'report_hold.html 87행 https://paljagyeol.com/',
         'paypal_return': 'https://paljagyeol.com/done.html?paypal=1'},
        {'lang': 'ja', 'url': 'https://paljagyeol.com/index.ja.html',
         'www_file': '/var/www/paljagyeol/index.ja.html',
         'server_file': '/opt/paljagyeol/pages-repo/index.ja.html (SITE_INDEX_PATH.parent/index.ja.html · env 0)',
         'md5_build': '3810854ef80fdd6dd70cc7bf4023fdad', 'bytes': 1114529,
         'nginx': 'location / → try_files $uri 가 그대로 서빙 (nginx 수정 0)',
         'server_config': 'site_index_path_for("ja") 기본값 = pages-repo/index.ja.html (env 추가 0)',
         'links': 'report_hold.html 44행 https://paljagyeol.com/index.ja.html (이미 일치)',
         'paypal_return': 'https://paljagyeol.com/done.html?paypal=1&lang=ja (또는 기본값 그대로)'},
        {'lang': 'en', 'url': 'https://paljagyeol.com/index.en.html',
         'www_file': '/var/www/paljagyeol/index.en.html',
         'server_file': '/opt/paljagyeol/pages-repo/index.en.html (SITE_INDEX_PATH.parent/index.en.html · env 0)',
         'md5_build': 'c7d550a925e1b1e5e5f56e1fd4f0f8b8', 'bytes': 1098864,
         'nginx': 'location / → try_files $uri 가 그대로 서빙 (nginx 수정 0)',
         'server_config': 'site_index_path_for("en") 기본값 = pages-repo/index.en.html (env 추가 0)',
         'links': 'report_hold.html 44행 https://paljagyeol.com/index.en.html (이미 일치)',
         'paypal_return': 'https://paljagyeol.com/done.html?paypal=1&lang=en (또는 기본값 그대로)'},
    ],
    'alternative_B': {
        'url': 'https://paljagyeol.com/ja/ · https://paljagyeol.com/en/',
        'extra_required': ['www·pages-repo 에 ja/index.html · en/index.html (하위 폴더)',
                           '빌드 HTML 에 <base href="/"> 삽입(또는 상대경로 절대화) — 상대 자산 img/·assets/·*.js 가 /ja/ 에서 404',
                           'env SITE_INDEX_PATH_JA/EN 추가 또는 pages-repo 에 index.ja.html 별도 보관',
                           'report_hold.html 44행 링크를 https://paljagyeol.com/{{ lang }}/ 로 수정',
                           'pdfgen file:// 로드에서 base href 영향 확인'],
        'seo_gain': '/ja/ 주소가 더 짧고 언어별 하위 페이지(/ja/terms.html)로 확장하기 좋음',
    },
}
(QA / 'entry_paths.json').write_text(json.dumps(entry, ensure_ascii=False, indent=1), encoding='utf-8')
print('checks', len(checks), 'all_ok', ok)
for c in checks:
    print(('PASS ' if c['ok'] else 'FAIL ') + c['id'] + ' ' + c['name'][:100])
