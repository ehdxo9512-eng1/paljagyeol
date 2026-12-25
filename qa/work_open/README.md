# qa/work_open — 라이브 `cardgenGuard` · `latpeed._status_label_for` 원문 (2026-12-26 08:44 KST)

클로드 요청(디스코드 `1586161228403712111`, 08:18) ③: B2·B3 수정용으로 라이브 함수 두 개를 글자 그대로 올림.
**라이브 무변경.** 비밀값·열쇠·주소·전화번호·이메일 0건(정규식 스캔: URL 0 · 이메일 0 · key/token/secret/password 대입 0 · 전화번호형 0).

## 출처 (모두 라이브와 md5 일치하는 참조본)
| 대상 | 출처 | md5 |
|---|---|---|
| `topic_maker_v2.html` | `/opt/paljagyeol/topic_maker_v2.html` = `deep-v26-r5-2026-12-26/build/topic_maker_v2.v26r5.html` (7,952,831B) | `00ef4f06f77805622b040247b944efe3` |
| `latpeed.py` | `/opt/paljagyeol/checkout-server/checkout/latpeed.py` = `baby-work-fasttrack-2026-12-26/live_ref/latpeed.py` (71,089B) | `e97e56e47a83d0cb0105332a6ea17e6d` |
| `config.py` (참고용) | `/opt/paljagyeol/checkout-server/checkout/config.py` = `live_ref/config.py` (14,643B) | `988c6bd71f2b9e23c289a47105ec5420` |

## 파일
### 1. `topic_maker_v2.cardgenGuard.work.js` — **일·이직(work) 라이브 `cardgenGuard` 함수 전체 (79줄 · 7,474자 · md5 `20763a2af956572a1d3abcb0802a06e6`)**
- 위치: 라이브 HTML **14925번째 줄** `var __code="(function(){\n..."` JS 문자열 안. 그 문자열을 디코드한 코드의 **1756–1834번째 줄**이 이 함수다. 끝 줄 1834에서 바로 `window.__workCardgenGuard=cardgenGuard;` 로 이름이 걸린다(디코드 코드 기준 1835줄 `})();` 다음, 1836줄 `function workTocBuild(){`).
- B2 원인 줄(디코드 코드 1830줄 = 함수 안 75번째 줄):
  ```js
  if((sitK==='own'||sitK==='rest'||sitK==='job') && /면접/.test(norm(strip.textContent||''))) errs.push('상태('+sitK+')에 안 맞는 면접 문구');
  ```
- 라이브 HTML의 `__code` 문자열은 줄바꿈이 `\n` 두 글자로 들어 있는 JS 문자열 리터럴(큰따옴표로 감쌈). 이 파일은 그 리터럴을 디코드해 실제 줄바꿈이 있는 함수 원문 그대로다. HTML 14925줄에 되돌려 넣을 때는 줄바꿈을 `\n`으로, 큰따옴표만 `\"`로 이스케이프하면 된다(작은따옴표는 그대로).
- 이 함수에는 `sitK`(상태) 금지어 표 `FORB`, 면접 오탐 1줄, `참고용`·`단정` 검사가 들어 있다. 앞선 B2 패치 요약(r5 14925줄 1줄 교체 `00ef4f06 → 365e062d`)과 같은 함수다.

### 2. `latpeed._status_label_for.py` — **`_status_label_for` 함수 전체 (라이브 `latpeed.py` 1003–1026줄 · 24줄 · 818자 · md5 `0121ad0d4a65c3ad4ac1637d19239f7a`)**
- 라이브 `latpeed.py`에서 이 함수만 그대로 잘라낸 것(위치·들여쓰기 그대로). 바로 다음 줄부터 `def _questions_for(` 가 시작한다.
- `work`의 경우 `config.TOPICS['work']['statuses']` = `["취업을 준비하고 있어요", "이직을 생각하고 있어요", "시험을 준비하고 있어요", "내 일을 시작하고 싶어요", "쉬면서 방향을 찾아요"]` → 사이트 설문 상태(`seek/job/own/rest/student/…`)와 맞지 않아 `None`. B3 대상.

### 참고(요청 외, 있으면 편하라고)
- `topic_maker_v2.cardgenGuard.blocks_reference.json` — 라이브 HTML에 따로 박혀 있는 **주제별 최상위 `cardgenGuard` 4부**(7767·9265·11383·13117줄: 재물·인연·연애·임신). work용(`__code` 안)과 몇 줄씩 다르다(각자 조금씩 다른 규칙). work 수정과는 무관하지만 라이브에 존재하는 다른 사본이라 참고로 같이 둠.
- `config_TOPICS_statuses_reference.json` — 라이브 `config.py`의 `TOPICS[*].statuses` 5주제 라벨 원문(비밀값 아님).
- `work_open_meta.json` — 위 md5·줄번호·글자 수·비밀값 스캔 결과.

## 뽑은 방법
1. 로컬 참조본 md5가 라이브 md5와 같은지 확인(`topic_maker_v2.html 00ef4f06…` · `latpeed.py e97e56e4…`).
2. HTML 14925줄 `var __code="…";` 리터럴을 JSON 문자열로 해독 → 디코드 코드에서 `function cardgenGuard(strip){` 줄부터 다음 `}` 단독 줄까지 그대로.
3. `latpeed.py`에서 `def _status_label_for(` 부터 다음 `def ` 전까지 그대로.
4. 두 조각 URL·이메일·키/토큰/비밀번호 대입·전화번호 패턴 0건 확인 → 비밀값 제거할 것 없음.
