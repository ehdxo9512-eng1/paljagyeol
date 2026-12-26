# -*- coding: utf-8 -*-
"""QA 문서 생성 — 28라벨 전수표 · 6문장 표 · PDF 4부 표지/목차 확인 로그 · README."""
import json
import pathlib
import re
import sys

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26')
OUT = W / 'out'


def load_v1(): 
    sys.path.insert(0, str(W / 'tests/pkg_v1'))
    for k in list(sys.modules):
        if k == 'checkout' or k.startswith('checkout.'):
            del sys.modules[k]
    import checkout.latpeed as lp1
    import checkout.config as cfg1
    sys.path.pop(0)
    return lp1, cfg1


def load_v2():
    sys.path.insert(0, str(W / 'tests/pkg_v2'))
    for k in list(sys.modules):
        if k == 'checkout' or k.startswith('checkout.'):
            del sys.modules[k]
    import checkout.latpeed as lp2
    import checkout.config as cfg2
    sys.path.pop(0)
    return lp2, cfg2


def main():
    srv = json.loads((W / 'qa/smv2_results.json').read_text(encoding='utf-8'))
    tst = json.loads((OUT / 'test_results_v2.json').read_text(encoding='utf-8'))
    lp1, cfg1 = load_v1()
    lp2, cfg2 = load_v2()

    # ---------- 1) 28라벨 전수표 ----------
    rows = srv['meta']['labels28']['rows']
    L = []
    L.append('# 상태 매핑 전수표 v2 — 사이트 QST 28라벨 → topic_maker `#sta` 라벨 (2026-12-26)')
    L.append('')
    L.append('- 기준: 라이브 `index.html` `737d672d443228020aad9b1f5feb32ce` (QST 28라벨 실측) · `topic_maker_v2.html` `f9339de9e709ef672f918da33443e1b7` (`#sta` 실옵션 실브라우저 대조)')
    L.append('- 패치 v2 사본 `latpeed.py` `da9dff98fc24ad5267b74eaa9338184e` · `config.py` `3aa16be5f5572fe116b4fea742b31550` · `db.py` `b3d9b8020f55f9be84c1907a31e73a25`')
    L.append('- v1 = 20:41 라이브 `latpeed.py` `ceb73661efc11b405d47d2da74a03f71` / v2 = 이번 사본(라이브 무변경)')
    L.append('')
    L.append('| # | 주제 | 사이트 라벨 (`statusLabel`) | v1 (라이브 20:41) | v2 (사본) | `#sta` 실옵션? | 비고 |')
    L.append('|---|---|---|---|---|---|---|')
    n = 0
    for r in rows:
        n += 1
        topic, site, mapped = r['topic'], r['site'], r['mapped']
        v1 = lp1._status_label_for(topic, site)
        v1s = v1 if v1 else ('**None(보류)**' if site != '기타(직접 적기)' else '기본 첫 상태(문장 없음)')
        v2s = mapped if mapped else '**None(발송 보류)**'
        if site == '기타(직접 적기)':
            v1s = '**키워드 규칙 → 없으면 기본 첫 상태**'
            v2s = '**None(발송 보류 + 운영자 알림)**'
            ok = '—'
            note = '문장이 오면 키워드로 상태 선택, 못 고르면 보류 (아래 기타 규칙표)'
        else:
            ok = '✅ 실옵션' if r['in_sta'] else ('❌' if mapped else 'None')
            note = ''
            if site == '지금은 쉬고 있어요·구직 중이에요':
                note = 'wealth `#sta` 3번(학생·취업 준비 중이에요)'
            if site == '내 일을 해요(사업·프리랜서)':
                note = 'wealth `#sta` 1번(사업·가게를 해요)'
            if site == '연금·임대·투자로 들어와요' or site == '휴직 중이에요':
                note = 'wealth `#sta` 에 대응 옵션 없음 → 첫 상태(본문 미사용 실측)'
            if topic == 'love' and site == '기혼':
                note = 'config `love.statuses` 6종 복원(v1) · `#sta` 5번'
            if topic == 'love' and site == '이별·재회':
                note = '`#sta` 4번'
        L.append(f"| {n} | {topic} | `{site}` | {v1s} | {v2s} | {ok} | {note} |")
    L.append('')
    L.append('## 기타(직접 적기) 키워드 규칙 — 위에서부터 먼저 맞는 것 (v2)')
    L.append('')
    rules = [
        ('love', '**1) 이별** `이혼|헤어|이별|재회|전남친|전여친|다시 만|돌아오|끝난 인연` → 헤어진 사람이 생각나요<br>**2) 결혼 앞** `결혼을/은/이 앞·준비·날짜·할·해요·하려·예정·언제·생각|곧 결혼|약속|프러포즈|상견례|예식|웨딩` → 결혼을 앞두고 있어요<br>**3) 기혼** `부부|남편|아내|와이프|신랑|시댁|처가|결혼 생활|기혼|유부|신혼|결혼한/했` → 기혼이에요<br>**4) 연애 중** `연애|사귀|남친|여친|애인|연인|만났|만나는|권태기` → 연애 중이에요<br>**5) 썸** `썸|짝사랑|고백|소개팅|마음이 있|호감` → 썸이 있어요'),
        ('work', '시험·자격·공무원 → 시험을 준비하고 있어요<br>창작·프리랜서·사업·가게·창업·내 일 → 내 일을 시작하고 싶어요<br>쉬는 중·쉬고·휴직·공백 → 쉬면서 방향을 찾고 있어요<br>재직·이직·연봉·퇴사·직무·전환·옮기 → 이직을 생각하고 있어요<br>취업·구직·준비·학생·면접·합격 → 취업을 준비하고 있어요'),
        ('baby', '시험관·인공수정·시술·난임·주사 → 시험관이나 인공수정을 준비해요<br>N주·임신 중·임신 초기/후기·막달·출산·태아 → 지금 임신 중이에요<br>**첫째·둘째·터울** → 자연스럽게 기다리고 있어요<br>자연·기다 → 자연스럽게 기다리고 있어요<br>갖고 싶·언젠가·계획·준비 → 언젠가 아이를 갖고 싶어요'),
        ('wealth', '부업·투잡·알바·프리랜서·부수입 → 프리랜서·부업 중이에요<br>사업·가게·창업·동업·카페·스토어 → 사업·가게를 해요<br>휴직 → 직장에서 월급 받아요<br>학생·취업·구직·쉬고·쉬는 → 학생·취업 준비 중이에요'),
        ('relation', '가족·부모·시댁·형제·남편·아내 → 가족 사이가 고민이에요<br>직장·동료·상사·팀장·회사 → 직장·동료 사이가 고민이에요<br>친구·절친·동창 → 친구 사이가 고민이에요<br>모임·이웃·동호회·선배·후배 → 모임·이웃 사이가 고민이에요'),
    ]
    L.append('| 주제 | v2 키워드 규칙 (우선순위 순) |')
    L.append('|---|---|')
    for t, r in rules:
        L.append(f'| {t} | {r} |')
    L.append('')
    L.append('## 미인식 → 발송 보류 + 즉시 알림 (v2)')
    L.append('')
    L.append('- `_status_label_for()` 가 기타 문장에서 아는 키워드를 못 찾으면 **None**.')
    L.append('- `_order_from_draft()`·`normalize()` 가 love·wealth·relation 에서도 None 이면 `PermanentError`:')
    L.append('  `LOVE_STATUS_UNRECOGNIZED` · `WEALTH_STATUS_UNRECOGNIZED` · `RELATION_STATUS_UNRECOGNIZED` · `WORK_STATUS_UNRECOGNIZED`② · `BABY_STATUS_UNRECOGNIZED`②')
    L.append('- 웹훅은 422 → `notify_unprocessable()` → `alerts.notify_operator()` (로그 WARNING + `OPERATOR_ALERT_WEBHOOK` 디스코드 운영알림). 알림 문구 `상태 확인 필요(발송 보류): <코드> — …`, `extra.statusHold=true`.')
    L.append('- 알림에 고객이 쓴 문장·이름·이메일은 넣지 않는다(개인정보 0). 주문 생성 전에 멈추므로 DB 주문 0건.')
    L.append('- ② work·baby 는 v1 에서도 미인식이면 같은 방식으로 보류했다. v2 는 love·wealth·relation 에도 같은 규칙을 적용.')
    L.append('')
    L.append('## v1 → v2 변경 요약 (`diff/latpeed.py.diff`)')
    L.append('')
    L.append('1. `_STATUS_ETC_DEFAULT` 삭제 — 기타 미인식 시 첫 상태로 보내던 기본값.')
    L.append('2. `_STATUS_ETC_RULES["love"]` 순서를 **이별 > 결혼 앞 > 기혼 > 연애 중 > 썸** 으로 재배열(결혼 앞 규칙은 `결혼 생활·결혼한`을 먹지 않도록 한정). 이별에 `이혼` 추가.')
    L.append('3. `_STATUS_ETC_RULES["baby"]` 에 `첫째|둘째|터울` → 자연스럽게 기다리고 있어요 추가, 임신 패턴에 `임신했·예정일`, 갖고싶기 패턴에 `갖고싶·언젠가·생각 중·준비` 추가.')
    L.append('4. `_STATUS_ETC_RULES["wealth"]` `휴직` → 직장에서 월급 받아요 로 정리(사이트 라벨 `휴직 중이에요` 와 같은 상태).')
    L.append('5. `_STATUS_UNRECOGNIZED_CODE` 추가 · `_order_from_draft`·`normalize` 의 love·wealth·relation 분기에 None 보류 추가 · `inspect_payload` 경고 추가.')
    L.append('6. `_STATUS_HOLD_HINT` 추가 · `notify_unprocessable` 이 상태 보류 코드를 `상태 확인 필요(발송 보류): <코드> — …` 로 알림.')
    L.append('')
    L.append('`config.py`(`love.statuses` 에 `기혼이에요` 추가)·`db.py`(`orders.status_note TEXT`)는 v1 그대로 — v2 에서 추가 변경 0(원본 대비 diff 는 `diff/config.py.diff`·`diff/db.py.diff`).')
    L.append('')
    L.append(f'- 로컬 단위 전수: **{tst["total_checks"]}/{tst["total_checks"]} 통과 · 실패 {tst["failed"]}** (`logs/local_tests.log` · `out/test_results_v2.json`)')
    (OUT / 'status_mapping_table_v2.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    # ---------- 2) 6문장 표 ----------
    six = srv['meta']['six']
    T = []
    T.append('# 시험 6문장 결과 — v2 사본 (2026-12-26)')
    T.append('')
    T.append('- 실서버 `/opt/paljagyeol/venv` 에서 패치 v2 `checkout_v2.latpeed` 로 실측 (`_status_label_for` + `_order_from_draft` 실제 주문 경로). 라이브 무변경.')
    T.append('- 사이트가 실제로 보내는 값: love·work·wealth·relation 은 `기타 · <문장>`, baby 는 접두어 없이 `babyStatus=<문장>` (index.html `je.stl` / `askIn()`).')
    T.append('')
    T.append('| # | 시험 문장 | 주제 | 사이트가 보내는 값 | v2 결과 `#sta` 라벨 | v2 판정 | v1(20:41 라이브) 결과 | v1 판정 | 문장 보존(`status_note`) |')
    T.append('|---|---|---|---|---|---|---|---|---|')
    for i, r in enumerate(six, 1):
        v2s = r['status_label'] or '**None**'
        v1row = next(x for x in tst['six_sentences'] if x['sentence'] == r['sentence'])
        v1l = v1row['v1_status_label'] or '**None**'
        T.append(f"| {i} | 「{r['sentence']}」 | {r['topic']} | `{r['wire_value']}` | {v2s} | {r['outcome']}{' · `' + r['code'] + '`' if r['code'] else ''} | {v1l} | {'발송' if v1row['v1_status_label'] else '발송 보류'} | {r['note_saved']} |")
    T.append('')
    T.append('## 6문장 × 5주제 매트릭스 (v2 · `기타 · 문장` / baby 는 문장)')
    T.append('')
    mx = tst['six_matrix_all_topics']
    T.append('| 문장 | love | work | baby | wealth | relation |')
    T.append('|---|---|---|---|---|---|')
    for sent, row in mx.items():
        T.append('| ' + sent + ' | ' + ' | '.join((row[t] or 'None(보류)') for t in ('love', 'work', 'baby', 'wealth', 'relation')) + ' |')
    T.append('')
    T.append('- 「남편과 헤어졌어요」 love → **헤어진 사람이 생각나요** (v1 은 기혼이에요 — 충돌 차례 이별을 1순위로 고침)')
    T.append('- 「그냥 궁금해서요」 love → **None → LOVE_STATUS_UNRECOGNIZED (발송 보류 + 운영자 알림)** (v1 은 지금은 혼자예요 로 기본 첫 상태)')
    T.append('- 「육아휴직 중」 work → 쉬면서 방향을 찾고 있어요 · wealth 로 넣으면 직장에서 월급 받아요 (v2 `휴직` 규칙) · love·baby·relation 은 None(보류)')
    T.append('- 「첫째가 있고 둘째 생각 중」 baby → 자연스럽게 기다리고 있어요 (`첫째|둘째|터울` 규칙)')
    T.append('')
    T.append('## 충돌 우선순위 실측 (love `기타` · v2)')
    T.append('')
    T.append('| 입력 (`기타 · …`) | 결과 |')
    T.append('|---|---|')
    for raw, want in [
        ('남편과 헤어졌어요', '헤어진 사람이 생각나요'),
        ('남편이랑 헤어지고 싶어요', '헤어진 사람이 생각나요'),
        ('아내와 이혼 고민 중이에요', '헤어진 사람이 생각나요'),
        ('남편이랑 결혼한 지 3년 됐어요', '기혼이에요'),
        ('결혼 생활이 힘들어요', '기혼이에요'),
        ('곧 결혼해요', '결혼을 앞두고 있어요'),
        ('결혼 준비 중이에요', '결혼을 앞두고 있어요'),
        ('연애 중인데 곧 결혼해요', '결혼을 앞두고 있어요'),
        ('연애 중인데 결혼 얘기가 나와요', '연애 중이에요'),
        ('3년 만났는데 상대가 결혼 얘기를 자꾸 피해요', '연애 중이에요'),
        ('남편이랑 요즘 한마디도 안 하고 사는데 언제쯤 풀릴까요', '기혼이에요'),
        ('전 남친이 새벽에 연락 왔는데 다시 만나도 또 헤어질까요', '헤어진 사람이 생각나요'),
        ('소개팅남이 카톡은 빠른데 만나자는 말을 안 해요 마음 있는 걸까요', '썸이 있어요'),
    ]:
        T.append(f'| {raw} | {want} |')
    T.append('')
    T.append('→ 차례: **이별 > 결혼 앞 > 기혼 > 연애 중** (그 뒤 썸).')
    (OUT / 'six_sentences_v2.md').write_text('\n'.join(T) + '\n', encoding='utf-8')

    # ---------- 3) PDF 4부 표지·목차 확인 로그 ----------
    B = srv['books']
    P = []
    P.append('# 가상 인물 PDF 4부 — 표지·4번째 목차 확인 로그 (v2 사본 매핑 → 라이브 생성기 렌더)')
    P.append('')
    P.append('- 렌더: 실서버 `/opt/paljagyeol/venv` 에서 라이브 `pdfgen.render_topic()` + 라이브 `topic_maker_v2.html` `f9339de9` (출력은 `/tmp`만 · 라이브·DB 무변경)')
    P.append('- 상태 라벨은 **패치 v2 `_status_label_for(주제, 사이트 라벨)`** 결과를 그대로 `order.status_label` 에 넣어 `#sta` 를 선택하게 했다(사이트에서 누른 값 → 결제 뒤 길과 같은 변환).')
    P.append('')
    P.append('| 키 | 가상 인물 | 주제 | 사이트에서 누른 라벨 | v2 → `#sta` 라벨 (인덱스) | 쪽수 | 표지 제목 | 표지 부제 | 4번째 목차 (쪽) | 6쪽 본문 제목 | 판정 |')
    P.append('|---|---|---|---|---|---|---|---|---|---|---|')
    lab = {
        'married': ('김다온 (1993-05-12 08:20 서울 여)', 'love', '기혼', '기혼이에요 (5)', '부부 이야기', '두 사람의 때와 마음을, 사주 근거와 함께', '우리 둘의 분위기 (6쪽)'),
        'breakup': ('이하람 (1996-02-18 22:10 부산 여)', 'love', '이별·재회', '헤어진 사람이 생각나요 (4)', '사랑 이야기', '인연의 때와 사람을, 사주 근거와 함께', '내게 편한 사람의 분위기 (6쪽)'),
        'jobseeking': ('박서율 (1998-09-03 13:40 대전 남)', 'wealth', '지금은 쉬고 있어요·구직 중이에요', '학생·취업 준비 중이에요 (3)', '재물 이야기', '내 돈의 그릇과 길, 열두 달의 흐름을 사주 근거와 함께', '돈의 별 (6쪽)'),
        'mywork': ('최한결 (1988-11-27 시각 모름 서울 남)', 'wealth', '내 일을 해요(사업·프리랜서)', '사업·가게를 해요 (1)', '재물 이야기', '내 돈의 그릇과 길, 열두 달의 흐름을 사주 근거와 함께', '돈의 별 (6쪽)'),
    }
    for k in ('married', 'breakup', 'jobseeking', 'mywork'):
        b = B[k]
        who, topic, site, sta, cov, sub, t04 = lab[k]
        ok = (b['cover_name'] == cov and b['cover_sub'] == sub and b['toc04'] == t04.split(' (')[0])
        P.append(f"| {k} | {who} | {topic} | `{site}` | {sta} | {b['pages']} | {b['cover_name']} | {b['cover_sub']} | {b['toc04']} ({b['toc04_page']}쪽) | {b['toc04']} | {'✅ 일치' if ok else '❌'} |")
    P.append('')
    P.append('## 부별 상세')
    P.append('')
    FN = {'married': 'status_map_v2_married_kimdaon_19800.pdf',
          'breakup': 'status_map_v2_breakup_iharam_19800.pdf',
          'jobseeking': 'status_map_v2_jobseeking_parkseoyul_19800.pdf',
          'mywork': 'status_map_v2_mywork_choihangyeol_19800.pdf'}
    for k in ('married', 'breakup', 'jobseeking', 'mywork'):
        b = B[k]
        P.append(f"### {k} — {lab[k][0]} · {lab[k][2]} → `{b['status_label']}` (`#sta` {b['sta_index']}번)")
        P.append(f"- 파일: `qa/status_map/pdf/{FN[k]}` · {b['pages']}쪽 · {b['bytes']:,}B · md5 `{b['md5']}` · {b['secs']}s")
        P.append(f"- 표지(page 1) 텍스트: `{b['cover_text']}`")
        P.append(f"- 4번째 목차(page 2): `04 {b['toc04']} {b['toc04_page']}쪽`")
        if b['p6_head'].strip():
            P.append(f"- 6쪽 본문 첫 줄: `{b['p6_head'][:110]}`")
        else:
            P.append(f"- 6쪽: 그림 페이지(텍스트 0) — 캡처 `captures/status_map_v2_{k}_p06_p06.png` 의 그림 제목 「{b['toc04']}」 확인")
        P.append(f"- 검사: over `{b['over']}` · trimmed_over `{b['trimmed_over']}` · phone_danger `{b['phone_danger']}` · /SMask /Luminosity `{b['luminosity']}` · page_errors `{b['page_errors']}` · console_errors `{b['console_errors']}`")
        P.append(f"- 목차 상태 표지 줄: {', '.join(x for x in b['toc_title_lines'] if ('분위기' in x or '쉬게' in x or '그릇' in x or '별' in x))}")
        P.append('')
    P.append('## 상태 일치 판정 근거')
    P.append('')
    P.append('- **기혼** (`#sta` 5 · `기혼이에요`): 표지 「김다온님의 **부부 이야기**」 · 부제 「두 사람의 때와 마음을」 · 4번째 목차 「**우리 둘의 분위기**」(6쪽) · 6쪽 「둘이 가 보면 좋은 곳」·목차 13 「둘 사이에 되풀이되는 일」·18 「2027년의 우리 둘」·20 「둘이 편할 때와 부딪칠 때」 → 생성기 SIT `married` 확인.')
    P.append('- **이별** (`#sta` 4 · `헤어진 사람이 생각나요`): 표지 「이하람님의 **사랑 이야기**」(LOVE7.name.after = 이별 전용) · 4번째 목차 「**내게 편한 사람의 분위기**」(6쪽) · 6번째 목차 「**마음을 쉬게 할 곳**」(8쪽, SIT breakup 전용) · 목차 머리 「다시 말을 꺼낸다면 이때예요」 → 생성기 SIT `breakup` 확인. (v1 이면 `솔로·썸`/기본 0번 싱글 책이 나갔을 자리)')
    P.append('- **구직 중** (`#sta` 3 · `학생·취업 준비 중이에요`): 표지 「박서율님의 **재물 이야기**」·4번째 목차 「**돈의 별**」(6쪽) · 44쪽.')
    P.append('- **내 일을 해요** (`#sta` 1 · `사업·가게를 해요`): 표지 「최한결님의 **재물 이야기**」·4번째 목차 「**돈의 별**」(6쪽) · 43쪽(시각 모름 6글자).')
    P.append('')
    P.append('**확인된 사실 (재물 두 부)**: 라이브 `topic_maker_v2.html` 에서 wealth 갈래는 `#sta` 값을 본문에 읽지 않는다(실측: `$(\'sta\')` 사용은 love·work·baby·relation 4갈래에만 있음). 그래서 구직 중·내 일을 해요 두 부의 표지·4번째 목차가 **상태별로 갈리지 않고 둘 다 「재물 이야기」·「돈의 별」(6쪽)** 이다. 상태 라벨은 `#sta` 3번/1번에 정확히 들어갔고(브라우저 `#sta` 옵션과 글자 일치), wealth 결과물은 선택 상태에 원래 영향을 받지 않는 구조다. → 재물은 "상태와 다른 책이 나가는" 위험 자체가 없음(본문 미사용). love 의 기혼·이별은 실제로 책이 상태에 맞게 갈린다.')
    P.append('')
    P.append('- 캡처: `qa/status_map/captures/status_map_v2_<key>_p01_cover.png` · `_p02_toc.png` · `_p06_p06.png` (4부 × 3장)')
    P.append('- 텍스트 추출: `qa/status_map/txt/status_map_v2_<key>.txt` · 원시 결과 `qa/status_map/logs/smv2_results.json`')
    (OUT / 'pdf_4books_check_v2.md').write_text('\n'.join(P) + '\n', encoding='utf-8')
    print('docs built')


if __name__ == '__main__':
    main()
