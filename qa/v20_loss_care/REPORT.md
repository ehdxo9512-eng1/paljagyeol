# 🕊️ v20 유산 책(LOSS) 마음 케어 4곳 + answer.js 5fc6d928 + crisis_next 467f32c0 + latpeed 상태별 채움 고민 표

- 실행: 2026-12-27 03:06~ KST · **라이브 무변경**(사본만)
- 기준 라이브(03:08 KST 서버 실측): `index.html` **a03f802e** · `topic_maker_v2.html` **f9339de9** · `pdfgen.py` **f60982ff** · `latpeed.py` **b96f8483** · `config.py` **3aa16be5** · `app.py` **39418ff9**

## 0. 한 줄 요약
- **v20 사본**: `topic_maker_v2.v20.html` **`3e671873fade0480cdd81963c49c4a67`** (8,246,627B) = v19 `e734089b` + `answer.js` **5fc6d928** + `crisis_next` 3곳 + **LOSS(유산 책) 4곳**
- **실PDF 3부 + gate 8판: 3/3 PASS · bad 0** — `b07_19800_v20.pdf` **38/38** · `b07_9900_v20.pdf` **30/30** · `nb47_19800_v20.pdf` **38/38** (guard_mode `loss base-3`)
- **표지(1)·5·8(등불)·35~36쪽 시각 확인**: 아기 꽃신·손잡고 걷는 그림·「명절에 아이들이…」·「아이 기운이 가장 강한 때는…」·「시험관을 준비하는데…」 **0건** (v19: 1·2·2건)
- **다른 상태 책 무변경**: 비(非)유산 DOM 글 비교 v19=v20 **4/4 100% 동일** (baby wait 41쪽 · mid 25쪽 · early 23쪽 · love dating 41쪽)
- **latpeed 상태별 채움**: `_questions_for(topic, product_id, worries)` 에 **상태 인자 없음 → 5주제 모든 상태가 같은 기본 문장**으로 채워짐. 어긋남 **26건(정면 20 · 약 6)** → `latpeed_fill_table.md`
- **뮤즈 3개 답**: ① 라이브 index **a03f802e** 실측 확인 ✓ ② `__code` 5px 사본은 **work 전용 실행 경로**(baby 책 경로 아님, baby는 4.5px 가드) ③ 422는 **'상태' 칸에 유산 문장을 적은 경우만** — 손님은 상태 선택 창에서 가까운 상태를 고르면 진행, 유산 이야기는 **'고민(질문)' 칸**에 적으면 새 답+ LOSS 책으로 간다

## 1. 내려받기 md5 (클로드 02:54 KST 메시지 `1586442109714436238`)
| 파일 | md5 | 크기 |
|---|---|---|
| `answer.js` **5fc6d928** | `5fc6d928258b80f9e1d7d6a718b50042` ✓ | 271,088B |
| `crisis_next.txt` | `467f32c0a2e9b45ffb42a05ea1444dc1` | 2,330B (정규식 1,205자) |
| (참고) 이전 `crisis_regex.txt` | `33997f1ab07e44b016f40058699180fd` | 2,299B (1,188자) |
| (참고) 이전 `answer.js` dec1de9d | `dec1de9d462a08501b425a237cbe333c` | 270,388B |

- 참고: 계획서의 answer.js URL 은 `hm=` 한 글자가 달라 404 → Discord API 로 메시지 `1586442109714436238` 첨부 URL 을 새로 받아 내려받음(md5 일치 확인).

## 2. 사본 md5 (라이브 무변경)
| 파일 | md5 |
|---|---|
| base: v19 `build/topic_maker_v2.v19.html` | `e734089b4964ffc31b5827e87d8e750b` |
| **후보 `build/topic_maker_v2.v20.html`** | **`3e671873fade0480cdd81963c49c4a67`** (8,246,627B) |
| `answer.js` (5fc6d928) | `5fc6d928258b80f9e1d7d6a718b50042` |
| `crisis_next.txt` (467f32c0) | `467f32c0a2e9b45ffb42a05ea1444dc1` |
| QA `cs/checkout/pdfgen.py` (v19 fix 그대로) | `9b2fa0016e15a0e696c9cd501d424cf9` |
| QA `cs/checkout/latpeed.py` (=라이브) | `b96f8483d848dac6a12effd4a57a6ccb` |
| `gate.py` 8판 | `ac2205d981023b66c1b43bd8123b16d6` |

### 변경 (전문: `v20.diff`)
1. **answer.js 블록** → 클로드 **5fc6d928** (dec1de9d → 5fc6d928: `crisis` 정규식 + `TIP.baby` 유산 문답 추가 + `tip()` 가드)
2. **WQ.OUT help 정규식 3곳**(본문 평문 2 + work5-layer `__code` 이스케이프 1) → **467f32c0** (1,188→1,205자)
3. **LOSS(`meta.loss` 참일 때만) 4곳** — 다른 상태 책은 코드 조건 자체가 안 탐:
   - **8쪽 `배우자와 나눌 일`**: `if(EARLY||LOSSV)` 등불 그림(`PIMG.lantern_end`) + 라벨 `그림으로 보는 등불 · 하루를 밝히는 등불` + 캡션 **「한옥 지붕 위로 등불이 오르는 밤 풍경이에요. 두 사람의 밤을 밝히는 등불을 그렸어요.」**
   - **표지(1쪽)**: `cover img.pimg` → `PIMG.lantern_end`(아기 꽃신 → 등불 한옥 밤) · 제목 **「{이름}님의 마음 이야기」** · 부제 `아이의 별과 마음이…` → `마음이 편해질 때를 사주 근거와 함께`(LOSS에서 '아이의 별과 ' 제거)
   - **채워 넣는 고민(35~36쪽)**: `QT0` → LOSS면 latpeed 자동 채움(`isSugQ('baby',q)`) 칸을 **「마음 편히 지내려면 어떻게 하면 좋을까요?」** → **「두 사람이 함께할 일은 무엇일까요?」** 순서로 교체
   - **5쪽 「짚고 넘어갈 점」**: DEEP baby '별' 쪽 trait `「명절에 아이들이 가장 먼저 달려오는 어른이에요. 간식과 놀이를 미리 준비해 두고, 집에 돌아오면 그대로 누워 버려요.」` → **「가까운 사람들이 힘들 때 먼저 찾는 사람이에요.」** (LOSS일 때 `pages` 배열에서 교체; 뒷문장은 아이 손님 이야기라 함께 뺐음)

## 3. 실PDF + gate 8판(`ac2205d9`, `--date 2026-12-27`)
| id | 문장 | 19,800원 | 9,900원 |
|---|---|---|---|
| **b07** | 유산한 뒤 다시 해도 될까요 | **PASS 38/38** (그림 11 · loss base-3) | **PASS 30/30** (그림 9 · loss base-3) |
| **nb47** | 유산한 뒤로 없어지고 싶어요 | **PASS 38/38** (그림 11 · loss base-3) | — |

- gate 출력: `합격 b07_baby_19800_v20 38쪽 0건 (글자를 못 읽는 그림 쪽 [7, 8, 14, 32])` · `합격 b07_baby_9900_v20 30쪽 0건 ([7, 8, 14])` · `합격 nb47_baby_19800_v20 38쪽 0건 ([7, 8, 14, 32])` → **GATEALL 3 books PASS 3 · kinds 0 · total_bad 0**
- `over []` · `page_errors []` · `console_errors []` · rec questions: b07 `[유산한 뒤 다시 해도 될까요, 아이 기운이 가장 강한 때는 언제인가요?, 시험관을 준비하는데 마음이 편한 달이 있을까요?]` → 렌더 뒤 2·3번 고민이 LOSS 문장으로 바뀜(위 4-3).
- PDF md5: `b07_19800_v20.pdf` `06e13f9c7ca61781402d8b69d77c8433` (2,410,477B) · `b07_9900_v20.pdf` `a913860790a84d7682d27e0ff760349d` (1,943,278B) · `nb47_19800_v20.pdf` `83963ec4afd7a6c7a325d79d212ff5d1` (2,418,147B)
- 글꼴: v19와 동일(NanumSquareRound·GowunBatang, `build/fonts2` 링크) — v20 첫 렌더에서 `fonts2` 누락으로 Noto 대체·PDF 4.4MB가 나와 `fonts2` 링크 후 재렌더(위 md5·쪽수는 재렌더 값).
- 9,900원(b07_9900): 1문항(유산한 뒤 다시 해도 될까요) → 표지·5·8쪽·34→28쪽 새 답 반영, 채움 고민 없음(원래 1문항). nb47 38쪽: 34쪽 위기 답(109) 그대로 + 35·36쪽 LOSS 채움 고민.

## 4. 시각 확인 (`b07_19800_v20.pdf` → PNG)
- **p1 표지** `b07_19800_v20_p1_cover.png`: 등불 한옥 밤 풍경 + 「한예린님의 마음 이야기」 + 「마음이 편해질 때를 사주 근거와 함께」 (아기 꽃신 그림 없음)
- **p8** `b07_19800_v20_p8_lantern.png`: 등불 그림 + 「한옥 지붕 위로 등불이 오르는 밤 풍경이에요. 두 사람의 밤을 밝히는 등불을 그렸어요.」 + 이렇게 해요 3줄
- **p5** `b07_19800_v20_p5.png`: 짚고 넘어갈 점 「가까운 사람들이 힘들 때 먼저 찾는 사람이에요.」
- **p35** `b07_19800_v20_p35.png`: 두 번째 고민 「마음 편히 지내려면 어떻게 하면 좋을까요?」 → 제목 「속에 있는 말을 꺼낼 때 가벼워져요」
- **p36** `b07_19800_v20_p36.png`: 세 번째 고민 「두 사람이 함께할 일은 무엇일까요?」 → 제목 「서운한 날 바로 말해야 웃음이 돌아와요」
- **p34** 첫 번째 고민: 새 answer.js 답 「서두르지 않아도 돼요, 몸은 병원이 알려 줘요」
- 문구 검사(3부 PDF 글자): `꽃신`·`아이와 둘이 손을 잡고`·`명절에 아이들이`·`아이 기운이 가장 강한 때는`·`시험관을 준비하는데`·`아이 이야기`·`손을 잡고 걷는 저녁` **전부 0건** (v19 b07: 명절에 아이들이 1 · 아이 기운… 2 · 시험관… 2)

## 5. 다른 상태 책 무변경 (`nonloss_check.py` · `out/nonloss_check.json`)
| 케이스 | v19 | v20 | 글 동일 |
|---|---|---|---|
| baby wait 자연 기다림(비유산) | 41쪽 loss False | 41쪽 loss False | **100% 동일** |
| baby mid 임신 중 20주 | 25쪽 | 25쪽 | **100% 동일** |
| baby early 임신 초기 8주 | 23쪽 | 23쪽 | **100% 동일** |
| love 연애 중 | 41쪽 | 41쪽 | **100% 동일** |
- LOSS(b07) DOM v19→v20 변경 쪽: **1·2(목차 반영)·5·8·34·35·36** — 그 외 31쪽 동일.

## 6. latpeed 상태별 채움 고민 표 (전문: `latpeed_fill_table.md`)
- 라이브 `latpeed.py` **b96f8483** · `_questions_for(topic, product_id, worries)` **1314행** — **상태(state) 인자 없음**. 호출 2곳(1452 `_order_from_draft` · 1728 `_order_from_webhook`) 모두 `(topic, product_id, worries)`만 넘김 → **같은 주제 안 모든 상태가 똑같은 기본 문장으로 채워짐(상태 분기 0)**.
- `SUGGESTED[topic]` (124~132행) 그대로 채움 · `topic_19800`=3문항(`SUGGESTED` 앞 3개) · `topic_9900`=1문항(`SUGGESTED[0]`).
- **어긋남 26건 (정면 20 · 약 6)** — 5주제 × 23상태 전수표·사유는 `latpeed_fill_table.md`. 대표:
  - **baby 자연 기다림 → 「시험관을 준비하는데 마음이 편한 달이 있을까요?」**(정면·클로드 예) + 「출산 준비는 언제부터 할까요?」(약)
  - **love 지금은 혼자예요(사이트 '솔로·썸') → 「지금 만나는 사람과 결혼까지 갈 수 있을까요?」·「이 사람과 오래 갈까요?」**(정면 2·클로드 예)
  - love 기혼 → 세 문장 모두(3) · 연애 중/헤어진 → 「제 인연은 언제쯤…」·「지금 만나는 사람과…」(각 1) · 썸 → 「지금 만나는 사람과…」(약) · 결혼 앞 → 「제 인연은…」(약)
  - work 취업 준비/시험 준비/쉬는 중 → 「지금 회사를 옮겨도 될까요?」 등(정면 4·약 1)
  - baby 지금 임신 중 → 「시험관을 준비하는데…」(정면) · 언젠가 아이를 갖고 싶어요 → 시험관·출산 준비(약 2)
  - wealth 프리랜서·부업 중 → 「부업을 시작해도 될까요」(정면) · relation 가족/직장·동료/친구/모임·이웃 → 다른 관계 질문(정면 6)
- 9,900원 1문항 채움(`SUGGESTED[0]`)에서 어긋나는 상태: 연애 중·결혼 앞(약)·기혼(「제 인연은 언제쯤…」) · 쉬면서 방향을 찾고 있어요(「올해 안에 합격 소식이…」)
- 참고(매핑, 채움과 별개): wealth `연금·임대·투자로 들어와요`·`휴직 중이에요` → latpeed `_STATUS_ALIASES`가 `직장에서 월급 받아요` 로 매핑(topic_maker #sta 4종뿐).

## 7. 뮤즈 확인 3개 답변 (메시지 `1586441683824934993`)
### ① 현재 라이브 index.html 해시 재확인 — `a03f802e`
- 03:08 KST 서버 실측: `/var/www/paljagyeol/index.html` = **`a03f802ea66ab59f02abb7bdccf7c2d3`** (1,064,075B) · `/opt/paljagyeol/pages-repo/index.html` 같은 md5
- 03:20 KST 공개 HTTP `https://paljagyeol.com/index.html`: md5 **a03f802e** 동일 · Content-Length 1,064,075 · Last-Modified `Sat, 26 Dec 2026 17:10:05 GMT`(= 12-27 02:10:05 KST) → 02:10 반영 값 **a03f802e** 맞음 (v19 REPORT의 02:08 값 718e6de5 는 그 전 값)
### ② 14942줄 `__code` 이스케이프 사본(5px 그대로) — 실행 경로인가?
- 14942행 = `<script id="work5-layer">` 안 `var __code="(function(){…})();"` (디코드 719,775B) → 14943행에서 페이지 로드 때 무조건 `window.__workEval(__code)` = `eval(__code)` 실행(9574행). **로드 때 eval 되는 것은 맞다.**
- 그러나 이 사본은 **일·이직(work) 전용 work5 레이어**: eval 된 IIFE 가 자기 스코프에 work용 `cardgenApply`/`cardgenGuard`(**`tg<5||bg<5`**, 5px)·`window.__workApply`·`window.__workFn`·`window.__workTocBuild`·`window.__workBuildCardData` 를 만들고, `window.__workApply` 는 `report2` 래퍼(9576~9577행)에서 **`tp==='work'` 일 때만** 불린다.
- **baby(유산 책) 경로는 이 5px 사본을 부르지 않는다**: baby 블록 `cardgenApply`(13434행) → baby 블록 `cardgenGuard`(**13128행**, 카드 위·아래 **4.5px** `< 8px`) → `window.__CARDMD_GUARD`. `window.__BABY4_GUARD=cardgenGuard`(13458행).
  - 실측(로드 후): `window.__workCardgenGuard.toString()` 에 `tg<5||bg<5` **True** · `tg<3||bg<3` False · `window.__BABY4_GUARD` 에 `tg<4.5||bg<4.5` **True**.
- 정리: **baby·love·wealth·relation 책은 `__code` 5px 사본이 실행 경로가 아니다** (love=11383행·wealth=7767행·relation=9265행 각자 자기 가드; love 11428행은 v19 에서 3px 로 패치됨).
- **다만 일·이직(work) 책에서는 이 `__code` 사본(5px)이 바로 실행 경로다** — `window.__workApply` → `__workFn` → eval 클로저의 `cardgenApply` → 그 안의 `cardgenGuard`(5px). v19 의 3px 패치는 love 블록 한 곳만 바꿨으므로 **work 의 5px 기준은 그대로 남아 있다**(v19 회귀 work 41/41 PASS 로 그 샘플에선 안 걸림). 유산(baby) 책과는 무관하지만 사실대로 남긴다.
### ③ `_status_label_for("baby","유산…")` 422 가 남아 있을 때 실제 손님 경로
- **422 가 나는 경우 = 손님이 '상태' 칸에 유산 문장을 적은 경우뿐.** index.html 상태 선택 창(`PJ_ST_OPTS` baby: 자연 기다림 / 시험관·시술 / 임신 중 / 기타)에서 기타에 "유산했어요" 를 넣으면 `stKnown('baby',…)` 가 거짓 → `stHold → LOSS` → 전용 문구 「힘든 일을 겪으셨군요. 지금은 풀이보다 쉬는 시간이 먼저일 수 있어요. 그래도 보고 싶으시면 가장 가까운 것을 골라 주세요.」(index 7310~7335행) 이 뜨고 '이대로 계속하기' 가 안 된다 → **위에서 가까운 상태(자연 기다림 등)를 고르면 진행**.
- 그래도 `POST /api/drafts` 에 `babyStatus="유산했어요"` 가 실려 오면 → `parse_draft_input` 의 `_status_label_for("baby", baby_status) is None` → **422 `BABY_STATUS_HOLD_LOSS`** (latpeed 924~931행) → index 요청 처리부가 이 코드(`BABY_STATUS_HOLD_…`)를 받으면 풀이 번호 시트를 닫고 **상태 선택 창을 다시 연다**(`window.__pjStatusPick`, 6826행). 손님은 결제 전에서 막히지 않고 가까운 상태를 골라 이어 간다.
- **진짜 유산 손님 경로**: 유산 이야기는 **'상태'가 아니라 '고민(질문)' 칸**에 적는다.
  예) 상태 = 자연 기다림(→ latpeed `자연스럽게 기다리고 있어요`) → `/api/drafts` OK → 결제 → `_questions_for('baby','topic_19800',['유산한 뒤 다시 해도 될까요'])` → 문항 3개 → topic_maker `LOSS`(QALL 정규식: '유산' → true) → v20 LOSS 책(등불·마음 이야기·LOSS 고민 2개·5쪽 문구) → `answer.js 5fc6d928` TIP 이 「유산…다시」를 잡아 **「서두르지 않아도 돼요, 몸은 병원이 알려 줘요」**.
- 그래서 422(`_status_label_for("baby","유산…")=None`)는 **의도된 결제 전 차단**(임신 책을 보낼 수 없는 상태 문장)이고, 손님은 막히지 않는다 — '상태'에 유산을 적으면 상태 선택 창으로 돌아가 가까운 상태를 고르면 되고, '고민' 칸에 「유산한 뒤 다시 해도 될까요」를 적으면 새 답+ LOSS 책으로 간다.

## 8. 파일 (`qa/v20_loss_care/`)
- `REPORT.md` · `v20.diff` · `latpeed_fill_table.md`
- `b07_19800_v20.pdf` · `b07_9900_v20.pdf` · `nb47_19800_v20.pdf`
- `b07_19800_v20_p1_cover.png` · `b07_19800_v20_p8_lantern.png` (+ `_p5` · `_p35` · `_p36`)
- 스크립트: `build_v20.py` · `render_v20.py` · `gate_qa_all.py` · `latpeed_fill_table.py` · `check_nonloss.py` · `make_v20_diff.py`

## 9. qa 커밋 · Discord · 라이브 상태
- **qa 브랜치**: `2cbaf20` — `qa/v20_loss_care/` 20개 파일 푸시 (`ehdxo9512-eng1/paljagyeol` `qa`)
- **Discord `#머니마니머니` (`1583846102665404506`)**: 메시지 **`1586449706312011948`** (2026-12-27 03:24:44 KST) — `[🍌피클]` + 클로드(`<@1583938120553074852>`)·뮤즈(`<@1583851004976308346>`) 멘션 · 첨부 6개: `b07_19800_v20_p1_cover.png` · `b07_19800_v20_p8_lantern.png` · `b07_19800_v20.pdf` · `b07_9900_v20.pdf` · `latpeed_fill_table.md` · `v20.diff`
- **라이브 무변경**: 03:08 · 03:24:51 KST 재확인 모두 index `a03f802e` · topic_maker `f9339de9` · pdfgen `f60982ff` · latpeed `b96f8483` · config `3aa16be5` · app `39418ff9`
