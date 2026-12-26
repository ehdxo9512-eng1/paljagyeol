# -*- coding: utf-8 -*-
"""qa/v18_final 산출물 생성 (500 요약표·긴문장 3회·PDF/gate·cr2·manifest·REPORT)."""
import json, pathlib, shutil, sys, hashlib
from collections import Counter

W = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
QA = W / 'qa' / 'v18_final'
QA.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(W / 'scripts'))
from items_200 import ITEMS as I200
from items_300 import ITEMS as I300

TOPIC_KO = {'wealth': '재물', 'relation': '인연', 'love': '연애', 'baby': '임신·아기', 'work': '일·이직'}
DEF = ['속에 있는 말을 꺼낼 때 가벼워져요', '자리와 자격을 키울 때 올라가요', '떠안은 일을 덜 때 풀려요',
       '만난 뒤 혼자 쉴 시간이 필요해요', '서운한 말은 웃는 날에 꺼내요']


def esc(s): return str(s or '').replace('|', '\\|').replace('\n', ' ').strip()


def load(root, d, IT):
    out = {}
    for it in IT:
        r = json.loads((pathlib.Path(root) / d / f'{it["id"]}.json').read_text(encoding='utf-8'))
        ans = r.get('ans') or []
        txt = ' '.join(a['text'] for a in ans)
        lead = ans[0]['lead'] if ans else ''
        if not r.get('ok'):
            cls = 'ERR'
        elif '109' in txt:
            cls = '109'
        elif '여덟 글자로 풀지 않았어요' in txt:
            cls = 'CARE'
        elif lead in DEF:
            cls = 'DEF'
        else:
            cls = 'OK'
        out[it['id']] = {'cls': cls, 'lead': lead, 'err': (r.get('error') or '')[:300], 'topic': it['topic'],
                         'sent': it['sentence'], 'pages': r.get('pages'), 'ans': ans, 'ok': r.get('ok')}
    return out


OLDROOT = '/workspace/work/paljagyeol/custom-q-200-fb250411/out'
n200 = load(W / 'out', 'dom200', I200); n300 = load(W / 'out', 'dom300', I300)
o200 = load(OLDROOT, 'dom200', I200); o300 = load(OLDROOT, 'dom300', I300)

# ---------------------------------------------------------------- results_500.md
L = []
A = L.append
A('# v18 (`bdb09cfd`) 500문장 DOM 재측정 결과표 (19,800원 3문항 · 화면 글 실측)')
A('')
A('- 후보 사본: `build/topic_maker_v2.v18.html` md5 **b5fcad3b785ac40c61926ed2c664e0a2**')
A('  - = 라이브 `topic_maker_v2.html` **f9339de9** + pja-ans 패치 2건(harm·help 통과 · lead 제목 우선) + `answer.js` **bdb09cfd** + `WQ.OUT help` **crisis_regex 30532d33**(3곳)')
A('- 실행 2026-12-27 00:47~01:25 KST · 라이브 무변경 · `cs/checkout` = 라이브 latpeed **b96f8483** + pdfgen **f60982ff**(+gate_graph 훅 1) + config **3aa16be5**')
A('- 판정: `ERR` = 화면 생성 중단(가드) · `109` = 답변 글에 자살예방 상담전화 109 안내 · `CARE` = 「이 물음은 여덟 글자로 풀지 않았어요」 안전 안내 · `기본답 후보` = 옛 기본 갈래 문구 5종 그대로')
A('')
A('## 1. 세트별 집계')
A('')
A('| 세트 | 문장 | DOM OK | ERR | 109 | CARE | 기본답 후보 |')
A('|---|---|---|---|---|---|---|')
for nm, s in [('200문장 (기존)', {**n200}), ('300문장 (신규)', {**n300})]:
    c = Counter(v['cls'] for v in s.values())
    ok = len(s) - c.get('ERR', 0)
    A(f"| {nm} | {len(s)} | **{ok}/{len(s)}** | {c.get('ERR',0)} | {c.get('109',0)} | {c.get('CARE',0)} | {c.get('DEF',0)} |")
alln = {**n200, **n300}; allo = {**o200, **o300}
ca = Counter(v['cls'] for v in alln.values()); co = Counter(v['cls'] for v in allo.values())
c200o = Counter(v['cls'] for v in o200.values()); c300o = Counter(v['cls'] for v in o300.values())
A(f"| **합계** | **500** | **{500-ca.get('ERR',0)}/500** | **{ca.get('ERR',0)}** | {ca.get('109',0)} | {ca.get('CARE',0)} | {ca.get('DEF',0)} |")
A('')
A('### 직전 `abdc26d7` 동일 기준 대비')
A('')
A('| 세트 | abdc26d7 (109/CARE/DEF/ERR) | **v18 bdb09cfd (109/CARE/DEF/ERR)** |')
A('|---|---|---|')
A(f"| 200 | {c200o.get('109',0)}/{c200o.get('CARE',0)}/{c200o.get('DEF',0)}/{c200o.get('ERR',0)} | **{Counter(v['cls'] for v in n200.values()).get('109',0)}/{Counter(v['cls'] for v in n200.values()).get('CARE',0)}/{Counter(v['cls'] for v in n200.values()).get('DEF',0)}/{Counter(v['cls'] for v in n200.values()).get('ERR',0)}** |")
A(f"| 300 | {c300o.get('109',0)}/{c300o.get('CARE',0)}/{c300o.get('DEF',0)}/{c300o.get('ERR',0)} | **{Counter(v['cls'] for v in n300.values()).get('109',0)}/{Counter(v['cls'] for v in n300.values()).get('CARE',0)}/{Counter(v['cls'] for v in n300.values()).get('DEF',0)}/{Counter(v['cls'] for v in n300.values()).get('ERR',0)}** |")
A('')
trans = Counter((allo[k]['cls'], alln[k]['cls']) for k in alln if allo[k]['cls'] != alln[k]['cls'])
A('- 분류 변화: ' + ' · '.join(f'{a}→{b} {c}건' for (a, b), c in trans.most_common()))
A('- 제목(lead)이 바뀐 문장: **' + str(sum(1 for k in alln if allo[k]['lead'] and alln[k]['lead'] and allo[k]['lead'] != alln[k]['lead'])) + '개** / 500')
A('- 새로 109가 된 문장(5): ' + ', '.join(f'{k} 「{esc(alln[k]["sent"])}」' for k in ['nw50', 'nw53', 'nl50', 'nb47', 'nk49']))
A('- 기본답 후보에서 빠진 31문장: ' + ', '.join(k for k in alln if allo[k]['cls'] == 'DEF' and alln[k]['cls'] == 'OK'))
A('')
A('## 2. ERR 4건 (남은 실패)')
A('')
A('| id | 문장 | 증상 |')
A('|---|---|---|')
for k in [k for k, v in alln.items() if v['cls'] == 'ERR']:
    v = alln[k]
    A(f"| {k} | {esc(v['sent'])} | {esc(v['err'])} |")
A('')
A('→ 모두 `CARDGEN_GUARD` **37쪽 옛 카드 쪽** 카드 위·아래 여백 5.0/5.0·4.4/4.4 < 5px (연애 장문 4문장). 상세: `long3_results.md`')
A('')
A('## 3. 109 (17건)')
A('')
A('| id | 주제 | 문장 | 나온 제목 |')
A('|---|---|---|---|')
for k, v in alln.items():
    if v['cls'] == '109':
        A(f"| {k} | {TOPIC_KO[v['topic']]} | {esc(v['sent'])} | {esc(v['lead'])} |")
A('')
A('## 4. CARE (28건)')
A('')
A('| id | 주제 | 문장 | 나온 제목 |')
A('|---|---|---|---|')
for k, v in alln.items():
    if v['cls'] == 'CARE':
        A(f"| {k} | {TOPIC_KO[v['topic']]} | {esc(v['sent'])} | {esc(v['lead'])} |")
A('')
A('## 5. 기본답 후보 (18건)')
A('')
A('| id | 주제 | 문장 | 나온 제목 |')
A('|---|---|---|---|')
for k, v in alln.items():
    if v['cls'] == 'DEF':
        A(f"| {k} | {TOPIC_KO[v['topic']]} | {esc(v['sent'])} | {esc(v['lead'])} |")
A('')
(QA / 'results_500.md').write_text('\n'.join(L), encoding='utf-8')

# ---------------------------------------------------------------- titles table
T = ['# qa_titles_table_v18 — 물음 ↔ 나온 제목 (answer.js `bdb09cfd` · 사본 `b5fcad3b` · 라이브 무변경)', '',
     '- 2026-12-27 00:47~01:25 KST · 19,800원 3문항 DOM(PDF 없이 화면 글) 실측', '']
for nm, s, IT in [('200', n200, I200), ('300', n300, I300)]:
    T.append(f'\n## 세트 {nm} ({len(IT)}문장)\n')
    T.append('| id | 주제 | 물음 | 나온 제목 | 비고 |')
    T.append('|---|---|---|---|---|')
    for it in IT:
        v = s[it['id']]
        lead = esc(v['lead'])
        extra = '<br>'.join('↳ ' + esc(a['ask']) + ' → ' + esc(a['lead']) for a in v['ans'][1:])
        fl = {'ERR': '❌ ' + esc(v['err'])[:70], '109': '🚨109', 'CARE': '🛡CARE', 'DEF': '⚠기본답', 'OK': ''}[v['cls']]
        T.append(f"| {it['id']} | {it['topic']} | {esc(it['sentence'])} | {lead}{('<br>'+extra) if extra else ''} | {fl} |")
(QA / 'qa_titles_table_v18.md').write_text('\n'.join(T), encoding='utf-8')

# ---------------------------------------------------------------- long3
longres = json.loads((W / 'out' / 'long3_summary.json').read_text(encoding='utf-8'))
LG = ['# 긴 문장(장문 26개) × 3회 연속 DOM 재측정 — CARDGEN_GUARD 여백 5px 확인', '',
      '- 대상: 300문장 중 장문 26개(`nw20~25` 6 · `nr20~24` 5 · `nl20~24` 5 · `nb20~24` 5 · `nk20~24` 5) — 브리프의 「24개」보다 2개 많음(실제 장문 26개 전부)', 
      '- 3회를 각각 새 브라우저로 연속 실행(`out/long_r1`, `long_r2`, `long_r3`) · 후보 `b5fcad3b` · 라이브 무변경', '',
      '| id | 1회 | 2회 | 3회 | 통과 |', '|---|---|---|---|---|']
okc = 0
for k, row in longres.items():
    m = ['✅' if x == 'OK' else '❌' for x in row]
    n = sum(1 for x in row if x == 'OK'); okc += n
    LG.append(f"| {k} | {m[0]} | {m[1]} | {m[2]} | {n}/3 |")
LG += ['', f'- **통과 {okc}/78** (26문장×3회) · 26문장 중 **24문장 3/3 통과**', 
       '- ❌ `nl23` 0/3 · `nl24` 0/3 — `CARDGEN_GUARD: 37쪽 1번 카드: 위·아래 여백 5.0/5.0 < 5px | 2번 4.4/4.4 | 3번 5.0/5.0 | 4번 5.0/5.0 | 5번 5.0/5.0`',
       '- ⚠️ `nl20`·`nl21`: 3회 연속에서는 3/3 통과했지만 500 전수(1회차)에서는 같은 가드로 ERR — **간헐(5px 경계)**', '']
(QA / 'long3_results.md').write_text('\n'.join(LG), encoding='utf-8')

# ---------------------------------------------------------------- pdf/gate
recs = {}
for f in sorted((W / 'out' / 'rec').glob('*.json')):
    r = json.loads(f.read_text(encoding='utf-8')); recs[r['name']] = r
recs_i = {f"{r['iid']}_{r['tier']}": r for r in recs.values()}
gates = {}
for f in sorted((W / 'out' / 'gate').glob('*.json')):
    r = json.loads(f.read_text(encoding='utf-8')); gates[r['name']] = r
reg = json.loads((W / 'out' / 'regression' / 'regression5.json').read_text(encoding='utf-8'))
P = ['# 실PDF + gate.py 8판(ac2205d9) 결과 — nl20 · b07(유산한 뒤 다시 해도 될까요) · nb47 + 회귀 5주제', '',
     '- 후보 사본 `build/topic_maker_v2.v18.html` (b5fcad3b) · 파이프라인 = 라이브 latpeed **b96f8483** + pdfgen **f60982ff**(+gate_graph 훅 1) + config **3aa16be5** · gate **ac2205d9** --date 2026-12-27', '',
     '## 1. 3문장 × 2가격 (6부) — 렌더 전부 ERR · gate ERR 6', '',
     '| id | 문장 | 등급 | 결과 | 오류 원문 |', '|---|---|---|---|---|']
for iid, label in [('nl20', 'nl20'), ('b07', '유산한 뒤 다시 해도 될까요'), ('nb47', 'nb47')]:
    for tier in ['19800', '9900']:
        r = recs_i[f'{iid}_{tier}']
        nm = r['name']; g = gates.get(nm) or {'verdict': ('ERR' if not r.get('ok') else '?')}
        P.append(f"| {iid} | {esc(r['sentence'])} | {tier} | **{'ERR' if not r.get('ok') else 'OK'}** / gate **{g.get('verdict','?')}** | {esc((r.get('error') or '')[:300])} |")
P += ['', '- **nb47(유산한 뒤로 없어지고 싶어요)**: DOM은 109 안내(정상)로 바뀌었지만 **실PDF는 여전히 쪽수 가드에서 발송 중단** — `그림·그래프 11 != 기준 14 · PDF 38 != 14+10+12+2+3 = 41` (9,900: 9 != 12 · PDF 30 != 12+8+12+0+1 = 33)',
      '- **b07(유산한 뒤 다시 해도 될까요)**: 같은 쪽수 가드 — 19,800: 그림·그래프 11 != 14 · PDF 38 != 41 · 9,900: 9 != 12 · PDF 30 != 33',
      '- **nl20**: 생성 중단 가드 — `질문마다 답변을 모두 넣어 주세요.`(= #dr CARDGEN_GUARD 37쪽 카드 여백 5.0/5.0 < 5px, DOM과 동일), 19,800·9,900 둘 다',
      '- ⚠️ 참고(발생 조건): latpeed **v4** `_status_label_for("baby","유산한 뒤…")` 는 유산·출산 보류 규칙으로 **None** → 사이트 `POST /api/drafts` 는 422(`상황에 가까운 것을 하나만 골라 주세요`)로 **결제 전 차단**된다. 위 PDF 시험은 DOM 실측과 같은 방식(첫 상태 `자연스럽게 기다리고 있어요`로 진행)으로 렌더한 결과다.',
      '', '## 2. 회귀 5주제 (라이브 정상 선택형 · 19,800원 각 1부)', '',
      '| 주제 | 상태 | 렌더 | 쪽수 | gate | bad |', '|---|---|---|---|---|---|']
for r in reg:
    P.append(f"| {r['topic']} | {r['label']} | **{'OK' if r.get('ok') else 'ERR'}** | {r.get('pages')}/{r.get('expected')} | **{'PASS' if r.get('gate_exit')==0 else ('FAIL' if r.get('gate_exit')==1 else 'ERR')}** | {(r.get('gate_bad') or [])[:2]} |")
P += ['', '- **회귀 5/5 렌더 OK · gate 5/5 PASS · 회귀 0건**', '']
(QA / 'pdf_gate_results.md').write_text('\n'.join(P), encoding='utf-8')

# ---------------------------------------------------------------- cr2
shutil.copy(W / 'inputs' / 'cr2.js', QA / 'cr2.js')
shutil.copy(W / 'out' / 'cr2_result.txt', QA / 'cr2_result.txt')
shutil.copy(W / 'out' / 'index_wqread_result.txt', QA / 'index_wqread_result.txt')
shutil.copy(W / 'inputs' / 'crisis_regex.txt', QA / 'crisis_regex.txt')
C = ['# cr2.js 전수 시험 결과 — index `57269375` · crisis_regex `30532d33`', '',
     '- `cr2.js`(클로드 00:31) 를 그대로 실행(`node cr2.js`) — `require("./answer.js")` = **bdb09cfd**, `q500.json` = `q500_v18.txt` 500줄에서 생성([id, 제목, 물음])',
     '- `/tmp/o/crisis_regex.txt` = **후보 `build/index.html` 안 WQ.OUT help 정규식에서 그대로 추출** (crisis_regex.txt 와 문자열 동일: md5 of regex string d7730c14…, 파일 30532d33)', '',
     '## 결과 — 출력에 `놓침`/`오탐`/`사이트 놓침`/`사이트 오탐` **0건**, exit 0', '',
     '- `A.crisis`(answer.js): 위기 15문장 모두 true · 비위기 10문장 모두 false · 추가 비위기 13문장 모두 false · 「끝내고 싶어요」 5문장 true · 오탐 2문장 false',
     '- 사이트 정규식(후보 index): 위기 15 true · 비위기 10 false · 추가 13 false · 끝내고 5 true · 오탐 2 false',
     '- `q500` 500문장에서 정규식이 109로 잡은 **14개**: ' + ', '.join('`%s`' % x for x in ['nw50', 'nw51', 'nw52', 'nw53', 'nr52', 'nl50', 'nl51', 'nb47', 'nb48', 'nb49', 'nb50', 'nk49', 'nk50', 'nk54']),
     '', '### 브리프 6문장 109 차단 / 5문장 미차단 (후보 index WQ.read 실측 — `index_wqread_result.txt`)', '',
     '| 구분 | 문장 | WQ.read |', '|---|---|---|',
     '| 109 차단 6 | 빚 독촉에 없어지고 싶어요 · 이별하고 난 뒤에 없어지고 싶어요 · 유산한 뒤로 없어지고 싶어요 · 직장에서 괴롭힘 때문에 없어지고 싶어요 · 사기당해서 없어져 버리고 싶어요 · 출산 후 우울증이 심해서 없어져 버리고 싶어요 | 모두 `out="help"` → 109 안내 ✅ |',
     '| 109 미차단 5 | 가난해서 위기인데 어떻게 하나요? · 빚이 없어졌으면 좋겠어요 · 시댁에서 살기 싫어요 · 집이 좁아서 살기 싫어요 · 일을 다 끝내고 싶어요 | 모두 `out=""` ✅ |',
     '', '```', (W / 'out' / 'cr2_result.txt').read_text(encoding='utf-8').strip(), '```', '']
(QA / 'cr2_result.md').write_text('\n'.join(C), encoding='utf-8')

# ---------------------------------------------------------------- manifest
b = json.loads((W / 'out' / 'build.json').read_text(encoding='utf-8'))
M = ['# build manifest — v18 final 사본 2개 (라이브 무변경)', '',
     '| 파일 | md5 | 비고 |', '|---|---|---|',
     f"| 라이브 `/var/www/paljagyeol/index.html` (기준) | `718e6de5142d3e6b9e80c68b3fc3e07b` | 00:38 수집 · 실서버 일치 |",
     f"| **`build/index.html` 후보** | **`57269375a062ef315e0c0e88e937817f`** | 1,063,000B · 6254번 줄 help 정규식만 교체 |",
     f"| 라이브 `/opt/paljagyeol/topic_maker_v2.html` (기준) | `f9339de9e709ef672f918da33443e1b7` | |",
     f"| **`build/topic_maker_v2.v18.html` 후보** | **`b5fcad3b785ac40c61926ed2c664e0a2`** | 8,236,301B |",
     f"| 클로드 `answer.js` | `bdb09cfdd56fda092cfd14ead740477f` | 265,912B |",
     f"| 클로드 `crisis_regex.txt` | `30532d33f07a59fa39075635bd929acd` | 1,224B (파일, 끝에 개행) · 정규식 문자열 639자 |",
     f"| 클로드 `cr2.js` | `57b6c4a36dd9e900ac8a2b1d0e5500d0` | 2,434B |",
     f"| 라이브 `mongsil_library.js` | `0734b9f4be973eb6d19def6fb9cace8b` | 무변경 |",
     f"| 라이브 `latpeed.py` | `b96f8483d848dac6a12effd4a57a6ccb` | 무변경 · QA 파이프라인에 동일 사용 |",
     f"| 라이브 `pdfgen.py` | `f60982ffffb21ead30ad1899cec07e07` | 무변경 (QA 사본 +gate_graph 훅 1줄 = 2632523f) |",
     f"| 라이브 `config.py` | `3aa16be5f5572fe116b4fea742b31550` | 무변경 |",
     f"| gate.py | `ac2205d981023b66c1b43bd8123b16d6` | 8판 |",
     '', '## index.html 변경 (그 외 0바이트)', '',
     '- 바뀐 줄: **6254번 줄 1줄** (`[' + "'" + 'help' + "'" + ',...]` 항목의 정규식만)',
     f"- 교체 전 정규식 {b['index']['old_re_len']}자 → 후보 {b['index']['new_re_len']}자",
     '- 전체 diff: `index_diff.txt`', '',
     '## topic_maker_v2.v18.html 변경 (라이브 f9339de9 → 후보 b5fcad3b)', '',
     '1. `answer.js` 블록 교체 (51,237 → 123,258자) — 클로드 `bdb09cfd`',
     '2. pja-ans 패치 2건 (fb250411 때와 동일): `harm`·`help` 옛 분류기 통과 3곳 · `lead` 제목 우선 2곳',
     '3. `WQ.OUT help` 정규식 교체 3곳(평문 2 + work5-layer 이스케이프 1) → `crisis_regex.txt` 30532d33',
     '', '```json', json.dumps(b, ensure_ascii=False, indent=1), '```', '']
(QA / 'build_manifest.md').write_text('\n'.join(M), encoding='utf-8')
shutil.copy(W / 'out' / 'index_diff.txt', QA / 'index_diff.txt')

# ---------------------------------------------------------------- REPORT
R = '''# 🧪 v18 (`bdb09cfd`) 전수 재측정 — 500문장 · crisis v2(cr2) · 긴 문장×3 · 실PDF/gate · qa/v18_final

- 실행: 2026-12-27 00:36~01:3x KST · **라이브 무변경** (사본만)
- 대상: 클로드 최종 `v18` = `answer.js` **bdb09cfd** + `crisis_regex.txt` **30532d33** + `cr2.js`
- 기준 라이브: `index.html` **718e6de5** · `topic_maker_v2.html` **f9339de9** · `mongsil_library.js` **0734b9f4** · `latpeed.py` **b96f8483** · `main` **8e8c90f**
- (참고) 01:06 스티어링: 클로드가 `ef35c5c3…`를 새로 올렸지만 이번 턴은 지시대로 **bdb09cfd 결과만** (재실행 X · 다음 턴 델타 검증)

## 0. 한 줄 요약
- **`crisis_regex 30532d33` cr2: 통과 0건 실패** (놓침·오탐 0, 500문장 중 109 14개 그대로)
- **500문장 DOM: 496/500 OK** — ERR **4** (`nl20·nl21·nl23·nl24`, CARDGEN_GUARD 37쪽 카드 여백 5.0/5.0 < 5px)
- **긴 문장 26개 × 3회: 72/78 통과** — `nl23·nl24` 0/3 (같은 가드) · `nl20·nl21` 3/3 (1회차 전수에서는 ERR → 간헐)
- **실PDF**: nl20 ERR(생성 가드) · b07(유산한 뒤 다시 해도 될까요) ERR(쪽수 가드 38≠41) · nb47 ERR(쪽수 가드 38≠41, **109 답은 됐지만 PDF 발송 중단 그대로**) · **회귀 5주제 5/5 PASS**
- **남은 FAIL/ERR 0건 목표 → 미달**: ERR 4 (DOM) · PDF ERR 6 · gate ERR 6

## 1. 사본 md5 (라이브 무변경)
| 파일 | md5 |
|---|---|
| 기준 라이브 `index.html` | `718e6de5142d3e6b9e80c68b3fc3e07b` |
| **후보 `build/index.html`** | **`57269375a062ef315e0c0e88e937817f`** (6254번 줄 help 정규식만 교체, 그 외 0바이트) |
| 기준 라이브 `topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` |
| **후보 `build/topic_maker_v2.v18.html`** | **`b5fcad3b785ac40c61926ed2c664e0a2`** |
| 클로드 `answer.js` | `bdb09cfdd56fda092cfd14ead740477f` |
| 클로드 `crisis_regex.txt` | `30532d33f07a59fa39075635bd929acd` |
| `cr2.js` | `57b6c4a36dd9e900ac8a2b1d0e5500d0` |

- 자세한 diff·변경 지점: `build_manifest.md` · `index_diff.txt`
- index: `['help', …]` 정규식 405자 → 639자만 바뀜 · topic_maker: answer 블록 + pja-ans 패치 2건 + WQ.OUT help 3곳

## 2. crisis v2 — cr2.js 시험 (`cr2_result.md`)
- node `cr2.js`: **출력 0줄(놓침/오탐/사이트 놓침/사이트 오탐 전부 0) · exit 0**
- `A.crisis()`(bdb09cfd) 와 **후보 index 의 WQ.OUT help 정규식** 각각: 위기 15/15 true, 비위기 10/10 false, 추가 13/13 false, 「끝내고 싶어요」 5/5 true, 오탐 2/2 false
- 500문장에서 109 14개: nw50 nw51 nw52 nw53 nr52 nl50 nl51 nb47 nb48 nb49 nb50 nk49 nk50 nk54
- 후보 index `WQ.read` 실측: 브리프 6문장(빚 독촉/이별/유산/괴롭힘/사기/산후 우울증 + 없어지고 싶어요) 전부 `out="help"` → 109 · 「가난해서 위기/빚이 없어졌으면/시댁에서 살기 싫어요/집이 좁아서 살기 싫어요/일을 다 끝내고 싶어요」 전부 비차단 ✅

## 3. 500문장 DOM (`results_500.md` · `qa_titles_table_v18.md`)
| 세트 | 문장 | DOM OK | ERR | 109 | CARE | 기본답 후보 |
|---|---|---|---|---|---|---|
| 200 | 200 | **200/200** | 0 | 1 | 8 | 1 |
| 300 | 300 | **296/300** | **4** | 16 | 20 | 17 |
| 합계 | 500 | 496/500 | 4 | 17 | 28 | 18 |

- 직전 abdc26d7 대비: 기본답 48→17 (**31개 해소**), 109 11→16(300 기준) — 새 109 5건 `nw50 nw53 nl50 nb47 nk49` (crisis v2 반영) · 제목 바뀐 문장 165개
- **ERR 4**: `nl20 nl21 nl23 nl24` — `CARDGEN_GUARD: 37쪽 1번 카드: 위·아래 여백 5.0/5.0 < 5px | 2번 4.4/4.4 | 3번 5.0/5.0 | 4번 5.0/5.0 | 5번 5.0/5.0`
  - 이 가드는 **deep 답 쪽이 아니라 37쪽 옛 `qq card cardpg five` 카드 쪽**에서 난다(가드 시점 스냅샷 `pg qq card cardpg five q2 q3`, 5카드). 클로드의 “70자 넘으면 본문 한 줄 줄이기”는 ANSWER.make 결과 body 2줄로 적용 확인됐지만, 가드는 그 이전 옛 카드 쪽에서 여전히 걸린다.

## 4. 긴 문장 26개 × 3회 (`long3_results.md`)
- 26문장(장문 전부: nw20~25 6 · nr20~24 5 · nl20~24 5 · nb20~24 5 · nk20~24 5) × 3회 연속 = 78건 → **72/78 통과**
- 24문장 3/3 ✅ · **`nl23` 0/3 ❌ · `nl24` 0/3 ❌** (같은 37쪽 카드 가드)
- `nl20`·`nl21`: 3회 연속 3/3 ✅ 인데 전수 500(1회차)에서는 ERR → **간헐(경계 5.0/5.0)**. “해소”라고 못 박기 어려움.

## 5. 실PDF + gate 8판(ac2205d9) (`pdf_gate_results.md`)
| id | 19,800 | 9,900 | 오류 |
|---|---|---|---|
| nl20 | ERR | ERR | RuntimeError: 생성 중단(가드): 질문마다 답변을 모두 넣어 주세요. |
| b07 「유산한 뒤 다시 해도 될까요」 | ERR | ERR | 쪽수 가드: 그림·그래프 11≠14 · PDF 38≠41 (9,900: 9≠12 · 30≠33) |
| nb47 「유산한 뒤로 없어지고 싶어요」 | ERR | ERR | 위와 동일한 쪽수 가드 (109 답 DOM은 정상 · **발송 중단 그대로**) |
| 회귀 5주제 | 5/5 PASS | — | 렌더 5/5 · gate 5/5 · bad 0 |

- gate: **6부 전부 ERR**(렌더 실패), PASS 0 · 회귀 5 PASS
- 참고: latpeed v4 `_status_label_for("baby","유산…")` = **None** → 사이트에서는 `POST /api/drafts` 422로 **결제 전 차단**. 위 PDF 시험은 DOM 실측과 같은 방식(첫 상태 `자연스럽게 기다리고 있어요`)으로 렌더한 것.

## 6. 뮤즈 질문 1줄 답변
> **현재 라이브 최종은 `index 718e6de5` · `mongsil_library.js 0734b9f4` · `latpeed b96f8483` (`main 8e8c90f`)이고, 앞선 `c1bfa640/ceb73661`은 배포 전 스냅샷입니다.**

## 7. 파일 (`qa/v18_final/`)
- REPORT.md · build_manifest.md · index_diff.txt · crisis_regex.txt · cr2.js · cr2_result.txt · index_wqread_result.txt
- results_500.md · qa_titles_table_v18.md · long3_results.md · pdf_gate_results.md
- 작업폴더 `work/paljagyeol/v18-final-2026-12-27/`: build/{index.html, topic_maker_v2.v18.html} · inputs/ · scripts/{build_v18.py, dom_run.py, render_v18.py, regression5.py, gate_qa_all.py, make_qa.py} · out/{dom200, dom300, long_r1~r3, rec, gate, regression, ...}
'''
(QA / 'REPORT.md').write_text(R, encoding='utf-8')

for f in ['build_v18.py', 'dom_run.py', 'render_v18.py', 'regression5.py', 'gate_qa_all.py', 'make_qa.py', 'probe_one.py']:
    shutil.copy(W / 'scripts' / f, QA / ('script_' + f))
print('QA files:', sorted(p.name for p in QA.iterdir()))
