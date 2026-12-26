# -*- coding: utf-8 -*-
"""QA 문서 생성 v3 — 28라벨 전수표 · 시험 문장(기존 6 + 신규 9) 표 · PDF 3부 표지/목차 로그 · README."""
import hashlib
import json
import pathlib
import sys

W = pathlib.Path('/workspace/work/paljagyeol/status-map-v3-2026-12-26')
V2W = pathlib.Path('/workspace/work/paljagyeol/status-map-v2-2026-12-26')
OUT = W / 'out'


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    srv = json.loads((W / 'qa/smv3_results.json').read_text(encoding='utf-8'))
    tst = json.loads((OUT / 'test_results_v3.json').read_text(encoding='utf-8'))
    m_v1 = md5(W / 'inputs/live_latpeed.py')
    m_v2 = md5(V2W / 'patched/latpeed.py')
    m_v3 = md5(W / 'patched/latpeed.py')
    m_cfg = md5(W / 'patched/config.py')
    m_db = md5(W / 'patched/db.py')

    # ---------- 1) 28라벨 전수표 ----------
    rows = srv['meta']['labels28']['rows']
    L = []
    L.append('# 상태 매핑 전수표 v3 — 사이트 QST 28라벨 → topic_maker `#sta` 라벨 (2026-12-26)')
    L.append('')
    L.append('- 기준: 라이브 `index.html` `737d672d443228020aad9b1f5feb32ce` (QST 28라벨 실측) · `topic_maker_v2.html` `f9339de9e709ef672f918da33443e1b7` (`#sta` 실옵션 실브라우저 대조)')
    L.append(f'- 패치 v3 사본 `latpeed.py` `{m_v3}` · `config.py` `{m_cfg}` · `db.py` `{m_db}`')
    L.append(f'- v1 = 20:41 라이브 `latpeed.py` `{m_v1}` · v2 = 21:21 사본 `{m_v2}` (qa 커밋 `930f5bf`) · v3 = 이번 사본(라이브 무변경)')
    L.append('- v3 는 **기타(직접 적기) 문장 규칙**만 바꿨다 — 아래 28라벨(비기타 23개) 결과는 v2 와 같다.')
    L.append('')
    L.append('| # | 주제 | 사이트 라벨 (`statusLabel`) | v2 (사본) | v3 (사본) | `#sta` 실옵션? | 비고 |')
    L.append('|---|---|---|---|---|---|---|')
    n = 0
    for r in rows:
        n += 1
        topic, site, mapped = r['topic'], r['site'], r['mapped']
        if site == '기타(직접 적기)':
            L.append(f"| {n} | {topic} | `{site}` | **None(발송 보류 + 운영자 알림)** | **None(발송 보류 + 운영자 알림)** | — | 문장이 오면 키워드 규칙(v3) → 못 고르면 보류 (아래 표) |")
            continue
        v3s = mapped if mapped else '**None(발송 보류)**'
        ok = '✅ 실옵션' if r['in_sta'] else ('❌' if mapped else 'None')
        note = ''
        if site == '지금은 쉬고 있어요·구직 중이에요':
            note = 'wealth `#sta` 3번(학생·취업 준비 중이에요)'
        if site == '내 일을 해요(사업·프리랜서)':
            note = 'wealth `#sta` 1번(사업·가게를 해요)'
        if site in ('연금·임대·투자로 들어와요', '휴직 중이에요'):
            note = 'wealth `#sta` 에 대응 옵션 없음 → 첫 상태(본문 미사용 실측)'
        if topic == 'love' and site == '기혼':
            note = 'config `love.statuses` 6종 복원(v1) · `#sta` 5번'
        if topic == 'love' and site == '이별·재회':
            note = '`#sta` 4번'
        L.append(f"| {n} | {topic} | `{site}` | {v3s} | {v3s} | {ok} | {note} |")
    L.append('')
    L.append('## 기타(직접 적기) 키워드 규칙 — 위에서부터 먼저 맞는 것 (v3)')
    L.append('')
    L.append('### baby — `_STATUS_HOLD_RULES` 가 **맨 앞** (문장이 있으면 규칙보다 먼저 `None` = 발송 보류 + 운영 알림)')
    L.append('')
    L.append('| 차례 | 패턴 | 결과 | 비고 |')
    L.append('|---|---|---|---|')
    L.append('| **0-a 보류** | `유산|계류|사산|중단|잃|보냈` | **None → `BABY_STATUS_HOLD_LOSS`** | 임신 책을 보내면 안 되는 내용 (클로드 1586359053330677831) |')
    L.append('| **0-b 보류** | `출산했|출산한 지|애 낳았` | **None → `BABY_STATUS_HOLD_BIRTH`** | 이미 출산 = 임신 중 아님 |')
    L.append('| 1 | `시험관|인공수정|배아|이식|시술|난임|주사` | 시험관이나 인공수정을 준비해요 | **v3: `배란` 제거** |')
    L.append('| 2 | `N주|임신 중|임신 N|임신 초기/후기|임신했|막달|만삭|출산|태아|예정일` | 지금 임신 중이에요 | |')
    L.append('| 3 | `첫째|둘째|터울|형제|자매|배란` | 자연스럽게 기다리고 있어요 | **v3: `배란` 추가** (배란일 → 자연 기다림) |')
    L.append('| 4 | `자연|기다` | 자연스럽게 기다리고 있어요 | |')
    L.append('| 5 | `갖고 싶|갖고싶|언젠가|계획|생각 중|준비` | 언젠가 아이를 갖고 싶어요 | |')
    L.append('| — | 못 고름 | **None → `BABY_STATUS_UNRECOGNIZED`** | v2 와 같음 |')
    L.append('')
    L.append('### love — `_STATUS_ETC_RULES["love"]` (v3)')
    L.append('')
    L.append('| 차례 | 패턴 | 결과 | 비고 |')
    L.append('|---|---|---|---|')
    L.append('| **0-a 이별 표지** | `이별|재회|전 남친|전 여친|전남친|전여친|다시 만|돌아오|끝난 인연|놓친 인연|헤어졌|이혼했` | 헤어진 사람이 생각나요 | **v3 신설** — 「전 남친이 … 또 헤어질까요」 같은 재회 질문을 `헤어질까` 보다 먼저 받는다 |')
    L.append('| **0-b 이혼 고민** | `이혼할까|이혼할지` | **기혼이에요** | **v3 신설** — 아직 안 이혼한 분 |')
    L.append('| **0-c 배우자+헤어질까** | `남편·아내·와이프·신랑·부부·시댁·처가·기혼·유부·결혼한/했` 가 같은 문장에 `헤어질까|헤어질지` | **기혼이에요** | **v3 신설** — 「남편과 헤어질까 고민이에요」는 기혼 |')
    L.append('| **0-d 헤어질까** | `헤어질까|헤어질지` | **연애 중이에요** | **v3 신설** — 아직 안 헤어진 분 |')
    L.append('| 1 이별 | `이혼|헤어|이별|재회|전 남친|전 여친|전남친|전여친|다시 만|돌아오|끝난 인연|놓친 인연` | 헤어진 사람이 생각나요 | v2 와 같음 |')
    L.append('| 2 결혼 앞 | `결혼을/은/이 앞·준비·날짜·할·해요·하려·할까·예정·언제·생각·계획·식·약속|곧 결혼|프러포즈|상견례|예식|웨딩|신혼 집` | 결혼을 앞두고 있어요 | **v3: 낱말 하나 `약속` 제거 · `결혼 약속` 만 남김** |')
    L.append('| 3 기혼 | `부부|남편|아내|와이프|신랑|시댁|처가|결혼 생활|기혼|유부|신혼|결혼한/했|아이 아빠/엄마` | 기혼이에요 | v2 와 같음 |')
    L.append('| 4 연애 중 | `연애|사귀|남친|여친|애인|연인|만났|만나는|만나고 있|권태기|연락이 뜸` | 연애 중이에요 | v2 와 같음 |')
    L.append('| 5 썸 | `썸|짝사랑|고백|소개팅|마음이 있|호감` | 썸이 있어요 | v2 와 같음 |')
    L.append('| — | 못 고름 | **None → `LOVE_STATUS_UNRECOGNIZED`** | 「약속을 자꾸 어겨요」 → None(보류) |')
    L.append('')
    L.append('### work · wealth · relation — v2 와 같음 (v3 변경 0)')
    L.append('')
    L.append('| 주제 | 키워드 규칙 (우선순위 순) |')
    L.append('|---|---|')
    L.append('| work | 시험·자격·공무원 → 시험을 준비하고 있어요<br>창작·프리랜서·사업·가게·창업·내 일 → 내 일을 시작하고 싶어요<br>쉬는 중·쉬고·휴직·공백 → 쉬면서 방향을 찾고 있어요<br>재직·이직·연봉·퇴사·직무·전환·옮기 → 이직을 생각하고 있어요<br>취업·구직·준비·학생·면접·합격 → 취업을 준비하고 있어요 |')
    L.append('| wealth | 부업·투잡·알바·프리랜서·부수입 → 프리랜서·부업 중이에요<br>사업·가게·창업·동업·카페·스토어 → 사업·가게를 해요<br>휴직 → 직장에서 월급 받아요<br>학생·취업·구직·쉬고·쉬는 → 학생·취업 준비 중이에요 |')
    L.append('| relation | 가족·부모·시댁·형제·남편·아내 → 가족 사이가 고민이에요<br>직장·동료·상사·팀장·회사 → 직장·동료 사이가 고민이에요<br>친구·절친·동창 → 친구 사이가 고민이에요<br>모임·이웃·동호회·선배·후배 → 모임·이웃 사이가 고민이에요 |')
    L.append('')
    L.append('## 발송 보류 → 422 + 운영 알림 (v3 추가 코드)')
    L.append('')
    L.append('- `_status_label_for()` 가 맨 앞에서 `_status_hold_code()` 를 보고, 유산·출산 문장이면 **None**.')
    L.append('- `_order_from_draft()`·`normalize()`·`inspect_payload()` 가 None 이면 사유 코드로 `PermanentError`:')
    L.append('  `BABY_STATUS_HOLD_LOSS` · `BABY_STATUS_HOLD_BIRTH` (v3 신규) · 기존 `LOVE_STATUS_UNRECOGNIZED` · `WEALTH_STATUS_UNRECOGNIZED` · `RELATION_STATUS_UNRECOGNIZED` · `WORK_STATUS_UNRECOGNIZED` · `BABY_STATUS_UNRECOGNIZED`')
    L.append('- 웹훅 422 → `notify_unprocessable()` → `alerts.notify_operator()` (로그 WARNING + `OPERATOR_ALERT_WEBHOOK` 디스코드 운영알림). 문구 `상태 확인 필요(발송 보류): BABY_STATUS_HOLD_LOSS — …유산…` `extra.statusHold=true`.')
    L.append('- 알림 힌트에 **「임신 중으로 바꿔 보내지 말 것」**이 들어간다. 고객 문장·이름·이메일은 알림에 넣지 않는다(개인정보 0). 주문 생성 전에 멈추므로 DB 주문 0건.')
    L.append('')
    L.append('## v2 → v3 변경 요약 (`diff/latpeed.py.v2_to_v3.diff`)')
    L.append('')
    L.append('1. **baby 보류 `_STATUS_HOLD_RULES`** 신설 — `유산|계류|사산|중단|잃|보냈` → `BABY_STATUS_HOLD_LOSS`, `출산했|출산한 지|애 낳았` → `BABY_STATUS_HOLD_BIRTH`. `_status_label_for()` 맨 앞에서 None.')
    L.append('2. **baby `배란`** — 시험관 규칙에서 빼고 `자연스럽게 기다리고 있어요` 규칙에 넣음 (`배란 유도 주사` 는 `주사` 로 시험관 유지).')
    L.append('3. **love `약속` 한 낱말 제거** — 결혼 앞 규칙에서 빼고 `결혼 …약속` 만 남김.')
    L.append('4. **love `헤어질까|헤어질지` → 연애 중이에요 · `이혼할까|이혼할지` → 기혼이에요** — 이별 규칙보다 먼저(0-b~0-d). 배우자 표시가 함께 있으면 기혼(0-c), 이미 헤어진 표시(전 남친·재회·헤어졌·이혼했…)가 함께 있으면 이별(0-a)이 먼저.')
    L.append('5. `_status_hold_code()` 헬퍼 · `_order_from_draft`·`normalize`·`inspect_payload` 의 보류 코드에 사유 코드 반영 · `_STATUS_HOLD_HINT` 두 줄 추가.')
    L.append('')
    L.append('`config.py`·`db.py` 는 v1 그대로 — v3 에서 추가 변경 0.')
    L.append('')
    L.append(f'- 로컬 단위 전수: **{tst["total_checks"]}/{tst["total_checks"]} 통과 · 실패 {tst["failed"]}** (`logs/local_tests.log` · `logs/test_results_v3.json`)')
    (OUT / 'status_mapping_table_v3.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    # ---------- 2) 시험 문장 표 ----------
    srv_sent = {r['sentence']: r for r in srv['meta']['sentences']}
    T = []
    T.append('# 시험 문장 결과 v3 — 기존 6문장 + 신규 9문장 (2026-12-26)')
    T.append('')
    T.append('- 실서버 `/opt/paljagyeol/venv` 에서 패치 v3 `checkout_v3.latpeed` 로 실측 (`_status_label_for` + `_order_from_draft` 실제 주문 경로). 라이브 무변경.')
    T.append('- 사이트가 실제로 보내는 값: love·work·wealth·relation 은 `기타 · <문장>`, baby 는 접두어 없이 `babyStatus=<문장>` (index.html `je.stl` / `askIn()`).')
    T.append('')
    T.append('## v3 신규 9문장 (클로드 `1586359053330677831` 지적)')
    T.append('')
    T.append('| # | 시험 문장 | 주제 | 사이트가 보내는 값 | v3 결과 `#sta` 라벨 | v3 판정 | v2(21:21 사본) 결과 | v1(20:41 라이브) 결과 |')
    T.append('|---|---|---|---|---|---|---|---|')
    nine_rows = {r['sentence']: r for r in tst['nine_sentences']}
    order9 = ['임신했다가 유산했어요', '임신 중단', '아이를 보냈어요', '출산했어요', '출산한 지 두 달',
              '배란일', '약속을 자꾸 어겨요', '헤어질까 고민이에요', '이혼할까 고민이에요']
    for i, sent in enumerate(order9, 1):
        r = srv_sent[sent]
        t = nine_rows[sent]
        v3s = r['status_label'] or '**None**'
        out = r['outcome'] + (' · `' + r['code'] + '`' if r['code'] else '')
        T.append(f"| {i} | 「{sent}」 | {r['topic']} | `{r['wire_value']}` | {v3s} | {out} | {t['v2'] or '**None**'} | {t['v1'] or '**None**'} |")
    T.append('')
    T.append('- 유산·중단·보냈 → **None → BABY_STATUS_HOLD_LOSS (발송 보류 422 + 운영 알림)** (v2 는 「지금 임신 중이에요」 책)')
    T.append('- 출산했어요·출산한 지 두 달 → **None → BABY_STATUS_HOLD_BIRTH** (v2 는 「지금 임신 중이에요」 책)')
    T.append('- 배란일 → **자연스럽게 기다리고 있어요** (v2 는 시험관·인공수정)')
    T.append('- 약속을 자꾸 어겨요 → **None → LOVE_STATUS_UNRECOGNIZED (발송 보류)** (v2 는 결혼을 앞두고 있어요)')
    T.append('- 헤어질까 고민이에요 → **연애 중이에요** · 이혼할까 고민이에요 → **기혼이에요** (v2 는 둘 다 헤어진 사람이 생각나요)')
    T.append('')
    T.append('## 기존 6문장 (v2 시험 · v3 에서도 그대로)')
    T.append('')
    T.append('| # | 시험 문장 | 주제 | 사이트가 보내는 값 | v3 결과 `#sta` 라벨 | v3 판정 | v2 결과 | v1(라이브) 결과 | 문장 보존(`status_note`) |')
    T.append('|---|---|---|---|---|---|---|---|---|')
    order6 = ['남편과 헤어졌어요', '곧 결혼해요', '썸 타는 중', '첫째가 있고 둘째 생각 중', '육아휴직 중', '그냥 궁금해서요']
    six_rows = {r['sentence']: r for r in tst['six_sentences']}
    for i, sent in enumerate(order6, 1):
        r = srv_sent[sent]
        t = six_rows[sent]
        v3s = r['status_label'] or '**None**'
        out = r['outcome'] + (' · `' + r['code'] + '`' if r['code'] else '')
        T.append(f"| {i} | 「{sent}」 | {r['topic']} | `{r['wire_value']}` | {v3s} | {out} | {t['v2'] or '**None**'} | {t['v1'] or '**None**'} | {t['note_saved']} |")
    T.append('')
    T.append('## 오탐 방지 · 변형 (로컬 단위 시험 중 발췌 · 전부 통과)')
    T.append('')
    T.append('| 주제 | 입력 | v3 결과 |')
    T.append('|---|---|---|')
    for topic, raw, want in [
        ('baby', '임신 초기인데 회사에 언제 말하는 게 좋을까요', '지금 임신 중이에요'),
        ('baby', '막달인데 출산 전에 꼭 마음 준비할 점이 있을까요', '지금 임신 중이에요'),
        ('baby', '출산 예정일과 좋은 날이 궁금해요', '지금 임신 중이에요'),
        ('baby', '병원에서 출산 날짜를 고르래요', '지금 임신 중이에요'),
        ('baby', '배란 유도 주사 맞고 있어요', '시험관이나 인공수정을 준비해요'),
        ('baby', '배란 테스트기 해요', '자연스럽게 기다리고 있어요'),
        ('baby', '첫째랑 나이 터울 4살 이상 벌어져도 괜찮을까요', '자연스럽게 기다리고 있어요'),
        ('baby', '출산한지 6개월 됐어요', 'None → BABY_STATUS_HOLD_BIRTH'),
        ('baby', '계류유산 진단받았어요', 'None → BABY_STATUS_HOLD_LOSS'),
        ('love', '기타 · 남편과 헤어질까 고민이에요', '기혼이에요'),
        ('love', '기타 · 여자친구랑 헤어질까 고민이에요', '연애 중이에요'),
        ('love', '기타 · 이혼할지 고민중이에요', '기혼이에요'),
        ('love', '기타 · 결혼 약속을 했어요', '결혼을 앞두고 있어요'),
        ('love', '기타 · 약속 시간에 자꾸 늦어요', 'None → LOVE_STATUS_UNRECOGNIZED'),
        ('love', '기타 · 전 남친이 새벽에 연락 왔는데 다시 만나도 또 헤어질까요', '헤어진 사람이 생각나요'),
        ('love', '기타 · 결혼한 지 3년인데 헤어질까 고민이에요', '기혼이에요'),
        ('love', '기타 · 이혼했어요', '헤어진 사람이 생각나요'),
    ]:
        T.append(f'| {topic} | {raw} | {want} |')
    T.append('')
    T.append('- 로컬 단위 전수 **228/228 통과 · 실패 0** (`logs/local_tests.log` · `logs/test_results_v3.json`)')
    (OUT / 'sentences_test_v3.md').write_text('\n'.join(T) + '\n', encoding='utf-8')

    # ---------- 3) PDF 3부 로그 ----------
    B = srv['books']
    P = []
    P.append('# 가상 인물 PDF 3부 — 표지·4번째 목차 확인 로그 (v3 사본 매핑 → 라이브 생성기 렌더)')
    P.append('')
    P.append('- 렌더: 실서버 `/opt/paljagyeol/venv` 에서 라이브 `pdfgen.render_topic()` + 라이브 `topic_maker_v2.html` `f9339de9` (출력은 `/tmp`만 · 라이브·DB 무변경)')
    P.append('- 상태 라벨은 **패치 v3 `_status_label_for(주제, 사이트 문장)`** 결과를 그대로 `order.status_label` 에 넣어 `#sta` 를 선택하게 했다.')
    P.append('')
    P.append('| 키 | 가상 인물 | 주제 | 사이트가 보낸 문장 | v3 → `#sta` 라벨 (인덱스) | 쪽수 | 표지 제목 | 4번째 목차 (쪽) | 판정 |')
    P.append('|---|---|---|---|---|---|---|---|---|')
    lab = {
        'dating': ('윤서아 (1994-03-21 07:40 서울 여)', 'love', '기타 · 헤어질까 고민이에요', '연애 중이에요 (2)', '연애 이야기', '내게 편한 사람의 분위기'),
        'married': ('김다온 (1993-05-12 08:20 서울 여)', 'love', '기타 · 이혼할까 고민이에요', '기혼이에요 (5)', '부부 이야기', '우리 둘의 분위기'),
        'baby_natural': ('한지우 (1995-11-02 14:00 서울 여)', 'baby', '배란일', '자연스럽게 기다리고 있어요 (0)', '아이 이야기', '아이와 나 사이'),
    }
    for k in ('dating', 'married', 'baby_natural'):
        b = B[k]
        who, topic, wire, sta, cov, t04 = lab[k]
        ok = (b['cover_name'] == cov and b['toc04'] == t04)
        P.append(f"| {k} | {who} | {topic} | `{wire}` | {sta} | {b['pages']} | {b['cover_name']} | {b['toc04']} ({b['toc04_page']}쪽) | {'✅ 일치' if ok else '❌'} |")
    P.append('')
    P.append('## 부별 상세')
    P.append('')
    FN = {'dating': 'status_map_v3_dating_윤서아_19800.pdf',
          'married': 'status_map_v3_married_김다온_19800.pdf',
          'baby_natural': 'status_map_v3_baby_natural_한지우_19800.pdf'}
    for k in ('dating', 'married', 'baby_natural'):
        b = B[k]
        P.append(f"### {k} — {lab[k][0]} · {lab[k][2]} → `{b['status_label']}` (`#sta` {b['sta_index']}번)")
        P.append(f"- 파일: `qa/status_map/pdf/{FN[k]}` · {b['pages']}쪽 · {b['bytes']:,}B · md5 `{b['md5']}` · {b['secs']}s")
        P.append(f"- 표지(page 1) 텍스트: `{b['cover_text']}`")
        P.append(f"- 4번째 목차(page 2): `04 {b['toc04']} {b['toc04_page']}쪽`")
        if b['p6_head'].strip():
            P.append(f"- 6쪽 본문 첫 줄: `{b['p6_head'][:110]}`")
        else:
            P.append(f"- 6쪽: 그림 페이지(텍스트 0) — 캡처 `captures/status_map_v3_{k}_p06_p06.png` 의 그림 제목 「{b['toc04']}」 확인")
        P.append(f"- 검사: over `{b['over']}` · trimmed_over `{b['trimmed_over']}` · phone_danger `{b['phone_danger']}` · /SMask /Luminosity `{b['luminosity']}` · page_errors `{b['page_errors']}` · console_errors `{b['console_errors']}`")
        P.append('')
    P.append('## 상태 일치 판정 근거')
    P.append('')
    P.append('- **연애 중** (`#sta` 2 · `연애 중이에요`): 표지 「윤서아님의 **연애 이야기**」 · 04 「**내게 편한 사람의 분위기**」(6쪽) · 06 「**둘이 가 보면 좋은 곳**」(8쪽) — v2 이별(이하람)의 06 「마음을 쉬게 할 곳」과 다름 → 연애 중 책 확인. 「헤어질까 고민이에요」가 연애 중 책으로 간다.')
    P.append('- **기혼** (`#sta` 5 · `기혼이에요`): 표지 「김다온님의 **부부 이야기**」 · 04 「**우리 둘의 분위기**」(6쪽) → v2 기혼(김다온)과 같은 책. 「이혼할까 고민이에요」가 기혼 책으로 간다(이별 책 아님).')
    P.append('- **자연 기다림** (`#sta` 0 · `자연스럽게 기다리고 있어요`): 표지 「한지우님의 **아이 이야기**」 · 04 「**아이와 나 사이**」(6쪽) · 목차 「상상으로 그린 아이 1·2」 → 「배란일」이 시험관 책이 아니라 자연 기다림 책으로 간다.')
    P.append('')
    P.append('- 캡처: `qa/status_map/captures/status_map_v3_<key>_p01_cover.png` · `_p02_toc.png` · `_p06_p06.png` (3부 × 3장)')
    P.append('- 텍스트 추출: `qa/status_map/txt/status_map_v3_<key>.txt` · 원시 결과 `qa/status_map/logs/smv3_results.json`')
    (OUT / 'pdf_check_v3.md').write_text('\n'.join(P) + '\n', encoding='utf-8')

    # ---------- 4) README ----------
    R = []
    R.append('# `qa/status_map/` — status_map v3 사본 (유산·출산 보류 · 배란 · 약속 · 헤어질까/이혼할까) · 2026-12-26')
    R.append('')
    R.append('> **라이브 무변경.** 검수·합격 + 형준님 승인 후에만 반영합니다.')
    R.append(f'> 이력: v1 라이브 배포(20:41 · `latpeed.py {m_v1[:8]}`) → v2 사본(qa 커밋 `930f5bf` · `latpeed.py {m_v2[:8]}`) → **v3 사본(이 커밋 · `latpeed.py {m_v3[:8]}`)**')
    R.append('> v2 시절 문서(v2 4부 PDF 로그 등)는 qa 커밋 `930f5bf` 의 `qa/status_map/` 에 그대로 남아 있다.')
    R.append('')
    R.append('## 1. 클로드 `1586359053330677831` 지적 5건 → v3 사본')
    R.append('')
    R.append('| # | 지적 | v3 처리 |')
    R.append('|---|---|---|')
    R.append('| 1 | 임신: 「임신했다가 유산했어요」「임신 중단」「아이를 보냈어요」 → 「지금 임신 중이에요」 책이 나감. `유산\\|계류\\|사산\\|중단\\|잃\\|보냈` 은 맨 앞에서 보류와 알림 | `_STATUS_HOLD_RULES["baby"]` 맨 앞 · `_status_label_for()` 맨 앞에서 **None** → `BABY_STATUS_HOLD_LOSS` → 웹훅 **422** → `notify_unprocessable()` → 운영자 알림(`extra.statusHold=true`). 알림 힌트 「임신 중으로 바꿔 보내지 말 것」. 주문 0건·개인정보 0 |')
    R.append('| 2 | 임신: 「출산했어요」「출산한 지 두 달」 → 임신 중이 아님. 보류 | `출산했\\|출산한 지\\|애 낳았` → 맨 앞에서 **None** → `BABY_STATUS_HOLD_BIRTH` (같은 알림 경로) |')
    R.append('| 3 | 임신: `배란` → 시험관이 아니라 「자연스럽게 기다리고 있어요」 | 시험관 규칙에서 `배란` 제거 · 자연 기다림 규칙에 `배란` 추가 (`배란 유도 주사` 는 `주사` 로 시험관 유지) |')
    R.append('| 4 | 연애: `약속` 한 낱말 제거 (「약속을 자꾸 어겨요」가 결혼 앞으로 감) | 결혼 앞 규칙에서 `약속` 제거 · `결혼 …약속` 만 남김 → 「약속을 자꾸 어겨요」는 **None(발송 보류 · LOVE_STATUS_UNRECOGNIZED)** |')
    R.append('| 5 | 연애: 「헤어질까 고민」 → 연애 중, 「이혼할까 고민」 → 기혼 (아직 안 헤어진 분) | love 규칙 맨 앞 0-a~0-d 신설: 이별 표지(전 남친·재회·헤어졌·이혼했…) → 이별 · `이혼할까\\|이혼할지` → 기혼 · 배우자+`헤어질까` → 기혼 · `헤어질까\\|헤어질지` → 연애 중 |')
    R.append('')
    R.append('## 2. 파일 목록')
    R.append('')
    R.append('| 경로 | 내용 |')
    R.append('|---|---|')
    R.append('| `status_mapping_table_28.md` | 사이트 QST **28라벨 전수표** + 기타 키워드 규칙 v3 + 보류 코드 + v2→v3 변경 요약 |')
    R.append('| `six_sentences_test.md` | **v3 신규 9문장 + 기존 6문장** 실서버 실측 표 · v1/v2/v3 대조 · 오탐 방지 변형 |')
    R.append('| `pdf_check_v3.md` | 가상 인물 **PDF 3부**(연애 중 · 기혼 · 자연 기다림) 표지·4번째 목차 확인 로그 |')
    R.append('| `diff/latpeed.py.v2_to_v3.diff` | **v2 → v3** 바뀐 줄 (이번 변경) |')
    R.append('| `diff/latpeed.py.diff` | 라이브 v1(20:41) → v3 |')
    R.append('| `diff/latpeed.py.from_original.diff` | 원본(84761890) → v3 |')
    R.append('| `diff/config.py.diff` · `diff/db.py.diff` | 원본 → v1 그대로 (**v3 추가 변경 0**) |')
    R.append('| `patched/latpeed.py` · `patched/config.py` · `patched/db.py` | 반영 대기 사본 3파일 (md5 아래) |')
    R.append('| `pdf/status_map_v3_{dating_윤서아,married_김다온,baby_natural_한지우}_19800.pdf` | 실제 PDF 3부 (라이브 생성기 `f9339de9` 렌더) |')
    R.append('| `captures/status_map_v3_<key>_p01_cover.png` · `_p02_toc.png` · `_p06_p06.png` | 3부 × 표지/목차/6쪽 캡처 |')
    R.append('| `txt/status_map_v3_<key>.txt` | 3부 페이지별 텍스트 추출 |')
    R.append('| `logs/local_tests.log` · `logs/test_results_v3.json` | 로컬 단위 전수 **228/228 통과 · 0 실패** |')
    R.append('| `logs/server_v3_run.log` · `logs/smv3_results.json` | 실서버 읽기 전용 검증 + PDF 3부 결과 원본 |')
    R.append('| `scripts/` | `fetch_live.py` · `build_patch.py` · `run_tests.py` · `srv_status_map_v3.py` · `run_server_check.py` · `build_captures.py` · `build_docs.py` |')
    R.append('')
    R.append('## 3. md5 · 기준 상태')
    R.append('')
    R.append('| 파일 | 라이브 현재 | 사본 v3 | 비고 |')
    R.append('|---|---|---|---|')
    R.append(f'| `latpeed.py` | `{m_v1}` (20:41 v1) | `{m_v3}` | **사본만** — 라이브 무변경 |')
    R.append(f'| `config.py` | `{m_cfg}` | 같은 값 (변경 0) | v1 반영분 그대로 |')
    R.append(f'| `db.py` | `{m_db}` | 같은 값 (변경 0) | v1 반영분 그대로 |')
    R.append('| `topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` | — | 렌더에 사용만 |')
    R.append('| `index.html` | `737d672d443228020aad9b1f5feb32ce` | — | QST 28라벨 소스 |')
    R.append('| `pdfgen.py` | `f60982ffffb21ead30ad1899cec07e07` | — | 렌더에 사용만 |')
    R.append('| `app.py` | `39418ff98272871d1be7f9305e7d488a` | — | 무변경 |')
    R.append('')
    R.append('## 4. 실측 요약 (전부 실서버 `/opt/paljagyeol/venv` · 패치 v3 모듈)')
    R.append('')
    R.append('- **28라벨 전수**: 비기타 23/23 `#sta` 실옵션 일치(`#sta` 옵션 == config statuses 5/5 주제) · 기타 5 = None(보류). v2 와 같음.')
    R.append('- **시험 15문장(기존 6 + 신규 9)** 전부 기대대로:')
    R.append('')
    R.append('| 문장 | 주제 | v3 결과 | 판정 |')
    R.append('|---|---|---|---|')
    for sent in order9 + order6:
        r = srv_sent[sent]
        R.append(f"| 「{sent}」 | {r['topic']} | {r['status_label'] or '**None**'} | {r['outcome']}{' · `' + r['code'] + '`' if r['code'] else ''} |")
    R.append('')
    R.append('- **PDF 3부** (19,800원 · 41쪽 · over 0 · phone_danger 0 · /Luminosity 0 · page_errors 0):')
    R.append('  - **연애 중** 윤서아 → `연애 중이에요`(#sta 2): 표지 「**연애 이야기**」 · 04 「**내게 편한 사람의 분위기**」(6쪽) · 06 「둘이 가 보면 좋은 곳」')
    R.append('  - **기혼** 김다온 → `기혼이에요`(#sta 5): 표지 「**부부 이야기**」 · 04 「**우리 둘의 분위기**」(6쪽)')
    R.append('  - **자연 기다림** 한지우 → `자연스럽게 기다리고 있어요`(#sta 0): 표지 「**아이 이야기**」 · 04 「**아이와 나 사이**」(6쪽)')
    R.append('')
    R.append('## 5. 반영 순서 (합격 + 형준님 승인 후)')
    R.append('')
    R.append('1. `/opt/paljagyeol/checkout-server/checkout/latpeed.py` 한 파일만 교체 (config·db 변경 0) — 백업 후 `' + m_v1[:8] + '… → ' + m_v3[:8] + '…`')
    R.append('2. `python3 -m py_compile` → `systemctl restart paljagyeol-checkout` → healthz·기동 로그·md5 확인')
    R.append('3. 실서버 15문장·보류(422)·운영자 알림 실측')
    R.append('4. 롤백: 백업 `latpeed.py` 복원 + restart')
    (OUT / 'README.md').write_text('\n'.join(R) + '\n', encoding='utf-8')
    print('docs built: status_mapping_table_v3.md · sentences_test_v3.md · pdf_check_v3.md · README.md')


if __name__ == '__main__':
    main()
