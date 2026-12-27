# -*- coding: utf-8 -*-
"""화면(v31_ja/en)의 CITY 표(b) + #nyC 선택지 + new_cities_69.json → checkout/cities.py 생성.

- 142행(0~141): (id, name[화면 data-c], en_label, ja_label, tz, lon)
- 0~41 + 73~141 의 en/ja 표시 이름은 v31_en/v31_ja 의 #nyC <option> 라벨 그대로.
- 42~72 (한국 추가 31곳) 은 #nyC 에 없으므로 en/ja = name(한국어 이름).
- 검증: b 표 == 두 빌드 동일 · 69곳 send/tz/lon == new_cities_69.json · data-c == #nyC option data-c.
"""
import json, pathlib, re

W = pathlib.Path('/workspace/work/paljagyeol/overseas-server-v1-2026-12-27')
BUILD = W / 'build'
OUT = W / 'out' / 'checkout' / 'cities.py'


def extract_table(path):
    s = pathlib.Path(path).read_text(encoding='utf-8')
    i = s.find('b=[["서울","Seoul"')
    assert i >= 0, path
    seg = s[i + 2:s.find(',m=e=>', i)]
    # JS 숫자 리터럴 -.13 → -0.13
    seg = re.sub(r'(?<=[\[,])-\.', '-0.', seg)
    return s, json.loads(seg)


def extract_opts(s):
    i = s.find('<select id=\\\\"nyC\\\\"')
    if i < 0:
        i = s.find('nyC')
    j = s.find('<\\\\/select>', i)
    if j < 0:
        j = s.find('</select>', i)
    seg = s[i:j].replace('\\', '')
    out = {}
    for m in re.finditer(r'<option value="(\d+)" data-c="([^"]*)"[^>]*>([^<]*)</option>', seg):
        out[int(m.group(1))] = (m.group(2), m.group(3))
    return out


sja, tja = extract_table(BUILD / 'v31_ja.html')
sen, ten = extract_table(BUILD / 'v31_en.html')
assert tja == ten, 'ja/en CITY table differ'
assert len(tja) == 142
oja, oen = extract_opts(sja), extract_opts(sen)
assert sorted(oja) == sorted(oen) and len(oja) == 111

new69 = json.loads((W / 'inputs' / 'new_cities_69.json').read_text(encoding='utf-8'))
ncd = {x['id']: x for x in new69}
assert sorted(ncd) == list(range(73, 142))

rows = []
for i in range(142):
    name, en_b, tz, lon = tja[i]
    if i in ncd:
        x = ncd[i]
        assert name == x['send'] and tz == x['tz'] and abs(float(lon) - float(x['lon'])) < 1e-9, (i, tja[i], x)
        assert oja[i] == (x['send'], x['ja']), (i, oja[i], x)
    if i in oja:
        assert oja[i][0] == name and oen[i][0] == name, (i, oja[i], oen[i], name)
        en_lab = oen[i][1]
        ja_lab = oja[i][1]
    else:
        en_lab = ja_lab = name
    rows.append((i, name, en_lab, ja_lab, tz, float(lon)))

# 별칭 사전(한국어 통용 이름 → 정본 name) — 69곳 새 도시 중 사람이 한국어로 적을 만한 것
KO_ALIASES = {
    # 일본 28곳 (73~100)
    '삿포로': 'Sapporo', '아키타': 'Akita', '센다이': 'Sendai', '니가타': 'Niigata',
    '우쓰노미야': 'Utsunomiya', '사이타마': 'Saitama', '지바': 'Chiba', '요코하마': 'Yokohama',
    '나가노': 'Nagano', '시즈오카': 'Shizuoka', '나고야': 'Nagoya', '가나자와': 'Kanazawa',
    '교토': 'Kyoto', '오사카': 'Osaka', '고베': 'Kobe', '오카야마': 'Okayama',
    '히로시마': 'Hiroshima', '마쓰에': 'Matsue', '다카마쓰': 'Takamatsu', '마쓰야마': 'Matsuyama',
    '고치': 'Kochi', '후쿠오카': 'Fukuoka', '나가사키': 'Nagasaki', '구마모토': 'Kumamoto',
    '오이타': 'Oita', '미야자키': 'Miyazaki', '가고시마': 'Kagoshima', '나하': 'Naha', '오키나와': 'Naha',
    # 미국·캐나다
    '보스턴': 'Boston', '워싱턴': 'Washington, D.C.', '워싱턴DC': 'Washington, D.C.', '필라델피아': 'Philadelphia',
    '애틀랜타': 'Atlanta', '마이애미': 'Miami', '디트로이트': 'Detroit', '휴스턴': 'Houston',
    '미니애폴리스': 'Minneapolis', '뉴올리언스': 'New Orleans', '피닉스': 'Phoenix',
    '솔트레이크시티': 'Salt Lake City', '시애틀': 'Seattle', '샌프란시스코': 'San Francisco',
    '샌디에이고': 'San Diego', '라스베이거스': 'Las Vegas', '앵커리지': 'Anchorage',
    '몬트리올': 'Montreal', '캘거리': 'Calgary', '위니펙': 'Winnipeg', '핼리팩스': 'Halifax',
    # 유럽·오세아니아·아시아·아프리카·남미
    '맨체스터': 'Manchester', '에든버러': 'Edinburgh', '더블린': 'Dublin', '암스테르담': 'Amsterdam',
    '로마': 'Rome', '스톡홀름': 'Stockholm', '아테네': 'Athens', '멜버른': 'Melbourne',
    '브리즈번': 'Brisbane', '애들레이드': 'Adelaide', '퍼스': 'Perth', '쿠알라룸푸르': 'Kuala Lumpur',
    '다카': 'Dhaka', '카라치': 'Karachi', '카이로': 'Cairo', '나이로비': 'Nairobi',
    '케이프타운': 'Cape Town', '부에노스아이레스': 'Buenos Aires', '산티아고': 'Santiago',
    '리마': 'Lima', '보고타': 'Bogota',
}
names = {r[1] for r in rows}
for k, v in KO_ALIASES.items():
    assert v in names, (k, v)

lines = []
lines.append('# -*- coding: utf-8 -*-')
lines.append('"""도시 표(0~141) — 2026-12-27 overseas_server_v1 (해외 신년 v3.1 서버 호환 사본).')
lines.append('')
lines.append('화면(`v31_ja.html` / `v31_en.html`)의 CITY 표 `b`(0~141, 142행)와 #nyC 선택지(111곳: 0~41 + 73~141)')
lines.append('그리고 클로드 `new_cities_69.json`(id 73~141: send/ja/tz/lon)을 그대로 옮긴 표다.')
lines.append('각 행: (id, name, en_label, ja_label, tz, lon)')
lines.append('  · name = 화면이 보내는 이름(data-c). 0~41 은 한국어 이름, 73~141 은 영어 send 이름.')
lines.append('  · 42~72 (한국 73곳 중 나머지 31곳)은 #nyC 에 없으므로 en/ja 이름은 한국어 이름 그대로.')
lines.append('  · tz·lon 은 화면 계산(chartOf)이 쓰는 값과 같다.')
lines.append('"""')
lines.append('import re')
lines.append('import unicodedata')
lines.append('')
lines.append('CITY_TABLE = [')
for r in rows:
    lines.append('    (%d, %s, %s, %s, %s, %s),' % (
        r[0], json.dumps(r[1], ensure_ascii=False), json.dumps(r[2], ensure_ascii=False),
        json.dumps(r[3], ensure_ascii=False), json.dumps(r[4]), json.dumps(r[5])))
lines.append(']')
lines.append('')
lines.append('CITY_NAMES = [c[1] for c in CITY_TABLE]          # 142개 (id 순)')
lines.append('CITY_TZ = [c[4] for c in CITY_TABLE]')
lines.append('CITY_LON = [c[5] for c in CITY_TABLE]')
lines.append('CITY_BY_ID = {c[0]: c for c in CITY_TABLE}')
lines.append('CITY_BY_NAME = {c[1]: c for c in CITY_TABLE}')
lines.append('NYC_IDS = tuple(list(range(0, 42)) + list(range(73, 142)))   # 화면 #nyC 111곳')
lines.append('')
lines.append('_PUNCT_RE = re.compile(r"[\\s\\-.,\'’·・_/()（）]+")')
lines.append('')
lines.append('')
lines.append('def city_key(text):')
lines.append('    """도시 이름 비교용 키 — NFKC·소문자·공백과 구두점(쉼표·마침표 등) 제거.')
lines.append('')
lines.append('    Washington, D.C. → washingtondc / Washington DC → washingtondc (같은 키).')
lines.append('    쉼표가 들어 있어도 쪼개지 않고 그대로 매칭한다."""')
lines.append('    s = unicodedata.normalize("NFKC", str(text or "")).lower()')
lines.append('    return _PUNCT_RE.sub("", s)')
lines.append('')
lines.append('')
lines.append('def _build_aliases():')
lines.append('    """화면 표시 이름(en·ja) + 한국어 통용 이름 → 정본 name (키는 city_key 값)."""')
lines.append('    alias = {}')
lines.append('    for c in CITY_TABLE:')
lines.append('        name, en, ja = c[1], c[2], c[3]')
lines.append('        for lab in (en, ja):')
lines.append('            if lab and lab != name:')
lines.append('                alias.setdefault(city_key(lab), name)')
lines.append('    for ko, canon in KO_ALIASES.items():')
lines.append('        alias.setdefault(city_key(ko), canon)')
lines.append('    return alias')
lines.append('')
lines.append('')
lines.append('KO_ALIASES = {')
for k, v in KO_ALIASES.items():
    lines.append('    %s: %s,' % (json.dumps(k, ensure_ascii=False), json.dumps(v, ensure_ascii=False)))
lines.append('}')
lines.append('')
lines.append('CITY_ALIASES_BY_KEY = _build_aliases()')
lines.append('')
OUT.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('wrote', OUT, OUT.stat().st_size, 'bytes; rows', len(rows), 'aliases', len(KO_ALIASES))
