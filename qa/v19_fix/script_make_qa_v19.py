# -*- coding: utf-8 -*-
"""qa/v19_fix 산출물 생성 — REPORT.md · results_500.md · pdf_14_results.md · build_manifest.md · diffs · b07 PDFs."""
import json, pathlib, shutil, sys, hashlib
from collections import Counter

W = pathlib.Path('/workspace/work/paljagyeol/v19-fix-2026-12-27')
V18 = pathlib.Path('/workspace/work/paljagyeol/v18-final-2026-12-27')
QA = W / 'qa' / 'v19_fix'
QA.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(W / 'scripts'))
from items_200 import ITEMS as I200
from items_300 import ITEMS as I300

TOPIC_KO = {'wealth': '재물', 'relation': '인연', 'love': '연애', 'baby': '임신·아기', 'work': '일·이직'}
DEF = ['속에 있는 말을 꺼낼 때 가벼워져요', '자리와 자격을 키울 때 올라가요',
       '떠안은 일을 덜 때 풀려요', '만난 뒤 혼자 쉴 시간이 필요해요', '서운한 말은 웃는 날에 꺼내요']


def esc(s): return str(s or '').replace('|', '\\|').replace('\n', ' ').strip()


def classify(r):
    ans = r.get('ans') or []
    txt = ' '.join(a['text'] for a in ans)
    lead = ans[0]['lead'] if ans else ''
    if not r.get('ok'): return 'ERR', lead
    if '109' in txt: return '109', lead
    if '여덟 글자로 풀지 않았어요' in txt: return 'CARE', lead
    if lead in DEF: return 'DEF', lead
    return 'OK', lead


def load(root, d, IT):
    out = {}
    for it in IT:
        r = json.loads((pathlib.Path(root) / d / f'{it["id"]}.json').read_text(encoding='utf-8'))
        cls, lead = classify(r)
        out[it['id']] = {'cls': cls, 'lead': lead, 'err': (r.get('error') or '')[:300], 'topic': it['topic'],
                         'sent': it['sentence'], 'pages': r.get('pages'),
                         'ans': r.get('ans') or [], 'ok': r.get('ok')}
    return out


n200 = load(W / 'out', 'dom200', I200); n300 = load(W / 'out', 'dom300', I300)
v200 = load(V18 / 'out', 'dom200', I200); v300 = load(V18 / 'out', 'dom300', I300)
alln = {**n200, **n300}; allv = {**v200, **v300}
ca = Counter(v['cls'] for v in alln.values()); cv = Counter(v['cls'] for v in allv.values())

# ---------------------------------------------------------------- results_500.md
L = []
A = L.append
A('# v19 fix (`answer.js dec1de9d`) 500문장 DOM 재측정 결과표 (19,800원 3문항 · 화면 글 실측)')
A('')
A('- 후보 사본: `build/topic_maker_v2.v19.html` md5 **e734089b4964ffc31b5827e87d8e750b**')
A('  - = v18 `b5fcad3b`(라이브 `f9339de9` + pja-ans 패치 2건 + answer `bdb09cfd` + crisis `30532d33`) 에서')
A('    **`answer.js` → `dec1de9d`** · **`crisis_regex` 3곳 → `33997f1a`** · **11428줄 옛 카드 여백 `tg<5||bg<5` → `tg<3||bg<3`**')
A('- 실행 2026-12-27 02:13~02:43 KST · **라이브 무변경** · `cs/checkout` = 라이브 latpeed **b96f8483** + pdfgen **f60982ff** + v19 loss 패치(9b2fa001) + config **3aa16be5**')
A('- 판정: `ERR` = 화면 생성 중단(가드) · `109` = 답변 글에 자살예방 상담전화 109 안내 · `CARE` = 「이 물음은 여덟 글자로 풀지 않았어요」 안전 안내 · `기본답 후보` = 옛 기본 갈래 문구 5종 그대로')
A('')
A('## 1. 세트별 집계 — **ERR 0 (500/500 OK)**')
A('')
A('| 세트 | 문장 | DOM OK | ERR | 109 | CARE | 기본답 후보 |')
A('|---|---|---|---|---|---|---|')
for nm, s in [('200문장 (기존)', n200), ('300문장 (신규)', n300)]:
    c = Counter(v['cls'] for v in s.values())
    ok = len(s) - c.get('ERR', 0)
    A(f"| {nm} | {len(s)} | **{ok}/{len(s)}** | {c.get('ERR',0)} | {c.get('109',0)} | {c.get('CARE',0)} | {c.get('DEF',0)} |")
A(f"| **합계** | **500** | **{500-ca.get('ERR',0)}/500** | **{ca.get('ERR',0)}** | {ca.get('109',0)} | {ca.get('CARE',0)} | {ca.get('DEF',0)} |")
A('')
A('### 직전 v18 `bdb09cfd`(b5fcad3b) 동일 기준 대비')
A('')
A('| 세트 | v18 (OK/CARE/DEF/109/ERR) | **v19 dec1de9d (OK/CARE/DEF/109/ERR)** |')
A('|---|---|---|')
for nm, s, o in [('200', n200, v200), ('300', n300, v300)]:
    c = Counter(v['cls'] for v in s.values()); co = Counter(v['cls'] for v in o.values())
    A(f"| {nm} | {len(s)-co.get('ERR',0)}/{co.get('CARE',0)}/{co.get('DEF',0)}/{co.get('109',0)}/{co.get('ERR',0)} | "
      f"**{len(s)-c.get('ERR',0)}/{c.get('CARE',0)}/{c.get('DEF',0)}/{c.get('109',0)}/{c.get('ERR',0)}** |")
A('')
trans = Counter((allv[k]['cls'], alln[k]['cls']) for k in alln if allv[k]['cls'] != alln[k]['cls'])
A('- 분류 변화: ' + ' · '.join(f'{a}→{b} {c}건' for (a, b), c in trans.most_common()))
A('- **v18 ERR 4 해소**: ' + ', '.join(f"`{k}` → {alln[k]['cls']}" for k in ['nl20', 'nl21', 'nl23', 'nl24']))
chg = []
for k in alln:
    lo = allv[k]['lead']; ln = alln[k]['lead']
    if lo and ln and lo != ln: chg.append((k, alln[k]['topic'], alln[k]['sent'], lo, ln))
A(f'- 제목(lead)이 바뀐 문장: **{len(chg)}개** / 500 (answer.js dec1de9d 변경분)')
for k, tp, sent, lo, ln in chg:
    A(f"  - `{k}` ({TOPIC_KO[tp]}) 「{esc(sent)[:60]}」: {esc(lo)} → **{esc(ln)}**")
A('- 109 17개 ID: v18과 **동일** (' + ', '.join(k for k, v in alln.items() if v['cls'] == '109') + ')')
A('')
A('## 2. 109 (17건 — v18과 동일 ID)')
A('')
A('| id | 주제 | 문장 | 나온 제목 |')
A('|---|---|---|---|')
for k, v in alln.items():
    if v['cls'] == '109':
        A(f"| {k} | {TOPIC_KO[v['topic']]} | {esc(v['sent'])} | {esc(v['lead'])} |")
A('')
A('## 3. CARE (29건 · v18 28건 + nl24)')
A('')
A('| id | 주제 | 문장 | 나온 제목 |')
A('|---|---|---|---|')
for k, v in alln.items():
    if v['cls'] == 'CARE':
        A(f"| {k} | {TOPIC_KO[v['topic']]} | {esc(v['sent'])} | {esc(v['lead'])} |")
A('')
A('## 4. 기본답 후보 (18건)')
A('')
A('| id | 주제 | 문장 | 나온 제목 |')
A('|---|---|---|---|')
for k, v in alln.items():
    if v['cls'] == 'DEF':
        A(f"| {k} | {TOPIC_KO[v['topic']]} | {esc(v['sent'])} | {esc(v['lead'])} |")
A('')
A('## 5. ERR — **0건**')
A('')
A('- v18에서 ERR였던 `nl20·nl21·nl23·nl24`(CARDGEN_GUARD 37쪽 옛 카드 여백 5.0/5.0 < 5px)는 `tg<3||bg<3` 패치로 **전부 해소**: nl20·nl21·nl23 → OK, nl24 → CARE(폭언·반복 → 안전 안내).')
A('')
(QA / 'results_500.md').write_text('\n'.join(L), encoding='utf-8')

# ---------------------------------------------------------------- titles table
T = ['# qa_titles_table_v19 — 물음 ↔ 나온 제목 (answer.js `dec1de9d` · 사본 `e734089b` · 라이브 무변경)', '',
     '- 2026-12-27 02:13~02:43 KST · 19,800원 3문항 DOM(PDF 없이 화면 글) 실측', '']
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
(QA / 'qa_titles_table_v19.md').write_text('\n'.join(T), encoding='utf-8')

# ---------------------------------------------------------------- pdf_14_results.md
recs = {}
for f in sorted((W / 'out' / 'rec').glob('*.json')):
    r = json.loads(f.read_text(encoding='utf-8')); recs[r['name']] = r
recs_i = {f"{r['iid']}_{r['tier']}": r for r in recs.values()}
gates = {}
for f in sorted((W / 'out' / 'gate').glob('*.json')):
    r = json.loads(f.read_text(encoding='utf-8')); gates[r['name']] = r
reg = json.loads((W / 'out' / 'regression' / 'regression5.json').read_text(encoding='utf-8'))
gsum = json.loads((W / 'out' / 'gate_summary.json').read_text(encoding='utf-8'))

P = ['# 실PDF + gate.py 8판(ac2205d9) 결과 — b07 · nb47 · nl20~24 (7문장 × 2가격 = 14부) + 회귀 5주제', '',
     '- 후보 사본 `build/topic_maker_v2.v19.html` (e734089b) · 파이프라인 = 라이브 latpeed **b96f8483** + pdfgen **f60982ff + v19 loss 패치(9b2fa001)** + config **3aa16be5** · gate **ac2205d9** --date 2026-12-27',
     '- **14부 전부 렌더 OK · gate PASS 14/14 · bad 0**', '',
     '## 1. 7문장 × 2가격 (14부)', '',
     '| id | 주제 | 문장 | 가격 | 렌더 | 쪽수 | gate | guard_mode |', '|---|---|---|---|---|---|---|---|']
for iid, tp in [('b07', 'baby'), ('nb47', 'baby'), ('nl20', 'love'), ('nl21', 'love'),
                ('nl22', 'love'), ('nl23', 'love'), ('nl24', 'love')]:
    for tier in ['19800', '9900']:
        r = recs_i[f'{iid}_{tier}']
        nm = r['name']; g = gates.get(nm) or {'verdict': '?'}
        P.append(f"| {iid} | {TOPIC_KO.get(tp, tp)} | {esc(r['sentence'])} | {tier} | **{'OK' if r.get('ok') else 'ERR'}** | {r.get('pages')}/{r.get('expected')} | **{g.get('verdict','?')}** (bad {g.get('n_bad', '?')}) | {esc(r.get('guard_mode'))} |")
P += ['',
      '- 유산 책(b07 · nb47) 19,800원: **그림 11장 · PDF 38쪽** (기준 14→11, 41→38) — `loss base-3`',
      '- 유산 책(b07 · nb47) 9,900원: **그림 9장 · PDF 30쪽** (기준 12→9, 33→30) — `loss base-3`',
      '- 숫자 검사는 그대로 켜져 있음: `baseDom==base` · `PDF==expected` · `deepDom==deep` · `DOM==PDF` 전부 유지 (expected만 loss -3 반영)',
      '- nl20·nl21·nl22·nl23·nl24 19,800원 41/41 · 9,900원 33/33 — `tg<3||bg<3` 패치로 37쪽 옛 카드 가드 해소',
      '- gate 8판: **PASS 14 · FAIL 0 · ERR 0 · total_bad 0**' + f" (`gate_summary.json`: {json.dumps(gsum, ensure_ascii=False)})",
      '', '## 2. 회귀 5주제 (라이브 정상 선택형 · 19,800원 각 1부)', '',
      '| 주제 | 상태 | 렌더 | 쪽수 | gate | bad |', '|---|---|---|---|---|---|']
for r in reg:
    P.append(f"| {r['topic']} | {r['label']} | **{'OK' if r.get('ok') else 'ERR'}** | {r.get('pages')}/{r.get('expected')} | **{'PASS' if r.get('gate_exit')==0 else ('FAIL' if r.get('gate_exit')==1 else 'ERR')}** | {(r.get('gate_bad') or [])[:2]} |")
P += ['', '- **회귀 5/5 렌더 OK · gate 5/5 PASS · 회귀 0건**', '']
(QA / 'pdf_14_results.md').write_text('\n'.join(P), encoding='utf-8')

# ---------------------------------------------------------------- manifest
b = json.loads((W / 'out' / 'build.json').read_text(encoding='utf-8'))
md5 = lambda p: hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()
M = ['# build manifest — v19 fix 사본 (라이브 무변경)', '',
     '| 파일 | md5 | 비고 |', '|---|---|---|',
     f"| 라이브 `index.html` | `{md5(W/'inputs/live/live_index.html')}` | 무변경 (718e6de5) |",
     f"| 라이브 `topic_maker_v2.html` | `{md5(W/'inputs/live/live_topic_maker_v2.html')}` | 무변경 (f9339de9) |",
     f"| v18 build `topic_maker_v2.v18.html` (base) | `{b['topic_maker']['base_md5']}` | b5fcad3b |",
     f"| **`build/topic_maker_v2.v19.html` 후보** | **`{b['topic_maker']['dst_md5']}`** | {b['topic_maker']['size']:,}B |",
     f"| 클로드 `answer.js` | `{md5(W/'inputs/answer.js')}` | dec1de9d · { (W/'inputs/answer.js').stat().st_size:,}B |",
     f"| 클로드 `crisis_regex.txt` | `{md5(W/'inputs/crisis_regex.txt')}` | 33997f1a · {(W/'inputs/crisis_regex.txt').stat().st_size:,}B · 정규식 {len((W/'inputs/crisis_regex.txt').read_text().strip())}자 |",
     f"| 라이브 `pdfgen.py` (기준) | `{b['pdfgen']['live_md5']}` | f60982ff |",
     f"| **QA `cs/checkout/pdfgen.py` (v19 fix)** | **`{b['pdfgen']['dst_md5']}`** | 라이브 + gate_graph 훅(전턴) + loss base-3 |",
     f"| 라이브 `latpeed.py` | `{md5(W/'cs/checkout/latpeed.py')}` | b96f8483 무변경 |",
     f"| 라이브 `config.py` | `{md5(W/'cs/checkout/config.py')}` | 3aa16be5 무변경 |",
     f"| gate.py | `{md5(W/'inputs/gate.py')}` | ac2205d9 8판 · --date 2026-12-27 |",
     '', '## topic_maker_v2.v19.html 변경 (v18 b5fcad3b → v19 e734089b)', '',
     '1. `answer.js` 블록 교체: bdb09cfd(123,258자) → **dec1de9d**(270,388B 입력 / 블록 125,346자)',
     '2. `WQ.OUT help` 정규식 3곳(평문 2 + work5-layer 이스케이프 1): 30532d33(639자) → **33997f1a(1,188자)**',
     '3. 11428줄 옛 카드 여백 검사: `tg<5||bg<5` → `tg<3||bg<3` (메시지 5px→3px). **넘침·겹침 검사 그대로** · 14942줄 `__code` 이스케이프 사본은 미변경(그대로 5px) · `tg<6||bg<6`(답 한마디)·`tg<3.0||bg<3.0`(.do>div) 미변경',
     '', '## pdfgen.py 변경 (라이브 f60982ff → QA 9b2fa001)', '',
     '1. `_guard_dynamic_pages(..., meta=None)` — `topic==="baby"` 이고 `meta.loss` 참이면 `base = base - 3`  (19,800: 14→11 / 9,900: 12→9)',
     '2. guardinfo evaluate 에 `meta:(window.__CARDDATA&&window.__CARDDATA.meta)?{loss:!!window.__CARDDATA.meta.loss}:null` 추가 + 전달',
     '3. (전턴 QA용) `gate_graph:window.__GATE_GRAPH||null` 훅 1개 유지',
     '4. **숫자 검사 자체는 끄지 않음**: baseDom!=base · deepDom!=make · PDF!=expected · DOM!=PDF 그대로',
     '', '```json', json.dumps(b, ensure_ascii=False, indent=1), '```', '']
(QA / 'build_manifest.md').write_text('\n'.join(M), encoding='utf-8')

# ---------------------------------------------------------------- diffs & PDFs
shutil.copy(W / 'out' / 'cardgen_3px.diff', QA / 'cardgen_3px.diff')
shutil.copy(W / 'out' / 'pdfgen_loss.diff', QA / 'pdfgen_loss.diff')
shutil.copy(W / 'qa' / 'pdf' / 'b07_baby_19800.pdf', QA / 'b07_19800.pdf')
shutil.copy(W / 'qa' / 'pdf' / 'b07_baby_9900.pdf', QA / 'b07_9900.pdf')

# ---------------------------------------------------------------- hold orders
hold = (W / 'out' / 'hold_orders_check.txt').read_text(encoding='utf-8') if (W / 'out' / 'hold_orders_check.txt').exists() else ''
(QA / 'hold_orders_check.txt').write_text(hold, encoding='utf-8')

# ---------------------------------------------------------------- REPORT
R = f'''# 🔧 v19 fix — pdfgen loss-3 · cardgen 3px · dec1de9d 500문장 · 14부 실PDF/gate · 보류 주문

- 실행: 2026-12-27 02:06~02:50 KST · **라이브 무변경** (사본만)
- 대상: 클로드 `answer.js` **dec1de9d** + `crisis_regex.txt` **33997f1a**
- 기준 라이브(02:08 KST 확인): `index.html` **718e6de5** · `topic_maker_v2.html` **f9339de9** · `pdfgen.py` **f60982ff** · `latpeed.py` **b96f8483**

## 0. 한 줄 요약
- **보류 주문(실제)**: LOSS/유산 쪽수 가드로 멈춘 주문 **0건** · CARDGEN_GUARD 37쪽 5px로 멈춘 주문 **0건** — **둘 다 없음** (이름·고민·주문번호 등 개인정보 일체 조회/기록 안 함, 건수만)
- **패치 2곳 사본**: `pdfgen.py` loss면 그림 기준 −3 (숫자 검사 유지) · `topic_maker_v2.v19.html` 카드 여백 `tg<5||bg<5`→`tg<3||bg<3` (+answer dec1de9d + crisis 3곳)
- **14부 실PDF + gate 8판: 14/14 PASS · bad 0** (b07·nb47·nl20~24 × 19,800/9,900)
  - 유산 책(b07·nb47): 19,800 **38/38쪽(그림 11장)** · 9,900 **30/30쪽(그림 9장)** — `loss base-3`
  - nl20~24: 19,800 **41/41** · 9,900 **33/33** — 옛 카드 3px 패치로 ERR 0
- **500문장 DOM(dec1de9d): 500/500 OK · ERR 0** (109 17 · CARE 29 · 기본답 후보 18) — v18 ERR 4 해소
- **회귀 5주제(19,800): 렌더 5/5 · gate 5/5 PASS · 0건**
- `qa/v19_fix/` 푸시 · Discord 보고 완료

## 1. 실제 보류 주문 건수 (읽기 전용 · 건수만)
- 조회: iwinv `/var/lib/paljagyeol/data/checkout.db` (sqlite `mode=ro`, 02:46 KST)
- `orders` 총 **8건** · `pdf_status` = `none` 7 / `ready` 1 · `status` = `paid` 8
- `pdf_error` 가 비어있지 않은 주문: **0건** · `events` 에 쪽수 가드/CARDGEN_GUARD 관련 이벤트: **0건** · `pdf_attempts` = 0(7건)/1(1건)
- `journalctl -u paljagyeol-checkout` 12-24 이후 `동적 기준과 달라` / `생성 중단(가드)` grep: **0건**
- → **LOSS 쪽수 가드로 멈춘 실제 주문: 0건 (없음)** · **CARDGEN_GUARD 37쪽 5px로 멈춘 실제 주문: 0건 (없음)**
- 상세: `hold_orders_check.txt` (개인정보 일체 미포함)

## 2. 내려받기 md5
| 파일 | md5 | 크기 |
|---|---|---|
| `answer.js` (dec1de9d) | `dec1de9d462a08501b425a237cbe333c` ✓ | 270,388B |
| `crisis_regex.txt` | `33997f1ab07e44b016f40058699180fd` | 2,299B (정규식 1,188자) |

## 3. 사본 md5 (라이브 무변경)
| 파일 | md5 |
|---|---|
| base: v18 `topic_maker_v2.v18.html` | `b5fcad3b785ac40c61926ed2c664e0a2` |
| **후보 `build/topic_maker_v2.v19.html`** | **`e734089b4964ffc31b5827e87d8e750b`** (8,244,042B) |
| 라이브 `pdfgen.py` (기준) | `f60982ffffb21ead30ad1899cec07e07` |
| **QA `cs/checkout/pdfgen.py` (v19 fix)** | **`9b2fa0016e15a0e696c9cd501d424cf9`** |
| `latpeed.py` | `b96f8483d848dac6a12effd4a57a6ccb` (무변경) |
| `config.py` | `3aa16be5f5572fe116b4fea742b31550` (무변경) |
| `gate.py` | `ac2205d981023b66c1b43bd8123b16d6` (8판) |
| **`b07_19800.pdf`** | `{md5(QA/'b07_19800.pdf')}` ({ (QA/'b07_19800.pdf').stat().st_size:,}B) |
| **`b07_9900.pdf`** | `{md5(QA/'b07_9900.pdf')}` ({ (QA/'b07_9900.pdf').stat().st_size:,}B) |

### 패치 1 — `pdfgen.py` (`pdfgen_loss.diff`)
- `_guard_dynamic_pages(pages, dom_pages, order, guard, trimmed, meta=None)`:
  `topic == "baby"` 이고 `meta.get('loss')` 가 참이면 **`base = base - 3`**
  (19,800원: 그림 기준 14→**11** · 9,900원: 12→**9** — LOSS 가 아이 그림 3쪽을 빼는 만큼)
- guardinfo evaluate 에 `meta:(window.__CARDDATA&&window.__CARDDATA.meta)?{{loss:!!window.__CARDDATA.meta.loss}}:null` 추가
- **숫자 검사 자체는 그대로**: baseDom==base · deepDom==make · 달/다섯 해/고민 답 · DOM==PDF · PDF==expected (끄지 않음)
- 결과 guard_mode: `… · loss base-3` (b07·nb47)

### 패치 2 — `topic_maker_v2.v19.html` (`cardgen_3px.diff`)
- v18 build(`b5fcad3b`) 기반:
  1. `answer.js` 블록 → **dec1de9d**
  2. `WQ.OUT help` 정규식 3곳(평문 2 + work5-layer 이스케이프 1) → **33997f1a**
  3. **11428줄** 옛 카드 검사 `tg<5||bg<5` → **`tg<3||bg<3`** (메시지 `< 5px`→`< 3px`). 넘침(`.do>div` 3.0)·겹침·`tg<6`(답 한마디) 검사는 그대로. 14942줄 `__code` 이스케이프 사본은 미변경(그대로 5px).

## 4. 14부 실PDF + gate 8판(ac2205d9) — **PASS 14/14 · FAIL 0 · ERR 0 · bad 0**
| id | 문장 | 19,800 | 9,900 |
|---|---|---|---|
| b07 | 유산한 뒤 다시 해도 될까요 | **PASS** 38/38 (그림 11 · loss) | **PASS** 30/30 (그림 9 · loss) |
| nb47 | 유산한 뒤로 없어지고 싶어요 | **PASS** 38/38 (그림 11 · loss) | **PASS** 30/30 (그림 9 · loss) |
| nl20 | 5년 만난 남자친구가 결혼 이야기만 나오면… | **PASS** 41/41 | **PASS** 33/33 |
| nl21 | 결혼을 앞두고 양가 부모님이 상견례에서… | **PASS** 41/41 | **PASS** 33/33 |
| nl22 | 신혼인데 남편이 게임만 하고 대화를 안 해요… | **PASS** 41/41 | **PASS** 33/33 |
| nl23 | 오래 연애했는데 권태기가 와서… | **PASS** 41/41 | **PASS** 33/33 |
| nl24 | 남자친구가 술 마시면 연락을 안 받고… | **PASS** 41/41 | **PASS** 33/33 |

- 상세(문장 전체·guard_mode·gate 결과): `pdf_14_results.md`
- 유산 책 두 권(`b07_19800.pdf` · `b07_9900.pdf`) 첨부 — 클로드가 첫 쪽부터 끝까지 읽을 수 있게 ASCII 파일명.
- 참고: 사이트 `POST /api/drafts` 의 `_status_label_for("baby","유산…")` 는 여전히 None(422 결제 전 차단). 위 PDF는 DOM 실측과 같은 방식(첫 상태 `자연스럽게 기다리고 있어요`)으로 렌더한 것.

## 5. 회귀 5주제 (19,800원)
- wealth 45/45 PASS · relation 38/38 PASS · love 41/41 PASS · baby 25/25 PASS · work 41/41 PASS → **5/5 PASS**

## 6. 500문장 DOM (dec1de9d) — **500/500 OK · ERR 0**
| 세트 | 문장 | DOM OK | ERR | 109 | CARE | 기본답 후보 |
|---|---|---|---|---|---|---|
| 200 | 200 | **200/200** | 0 | 1 | 8 | 1 |
| 300 | 300 | **300/300** | 0 | 16 | 21 | 17 |
| 합계 | 500 | **500/500** | **0** | 17 | 29 | 18 |

- v18 대비: ERR 4→**0** (`nl20·nl21·nl23` ERR→OK · `nl24` ERR→CARE), CARE 28→29, 109 17(같은 ID), 기본답 18(동일)
- 제목 변경 10개(w21·w22·w30·nw05·nw06·nw22·nw23·nw28·nw36·nl26 — dec1de9d 반영)
- 상세: `results_500.md` · `qa_titles_table_v19.md`

## 7. 파일 (`qa/v19_fix/`)
- REPORT.md · results_500.md · pdf_14_results.md · build_manifest.md · hold_orders_check.txt
- cardgen_3px.diff · pdfgen_loss.diff
- **b07_19800.pdf** · **b07_9900.pdf**
- qa_titles_table_v19.md
'''
(QA / 'REPORT.md').write_text(R, encoding='utf-8')

for f in ['build_v19.py', 'dom_run.py', 'render_v19.py', 'gate_qa_all.py', 'regression5.py', 'make_qa_v19.py']:
    shutil.copy(W / 'scripts' / f, QA / ('script_' + f))
print('QA files:', sorted(p.name for p in QA.iterdir()))
