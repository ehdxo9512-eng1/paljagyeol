# 격리 풀이 5곳 패치 & 고친 쪽 + 4글자 이름 재촬영 (2026-12-31)

- 격리 사본 `topic_maker_v2.patched.html`에 **최소 diff 7줄(5건)** 패치 · 원본 `topic_maker_v2.orig.html` 보존 · **라이브 `/opt/paljagyeol/topic_maker_v2.html` 무변경** · 지출 0원.
- **패치 자동검증 `patch_checks.json` 20/20 PASS** · 격리 서버 e2e **75/77 PASS** (실패 2건: ① 재물 완성 창 문구 타이밍 흔들림(패치 무관) ② 황보민서 달력 6쪽 7px 넘침 — 클로드 보고 대상).
- 작업 폴더: `work/paljagyeol/topic-maker-patch-2026-12-31/`

## 0. 파일 · md5
```
653d60d87ded9257065967302c46adc6  topic_maker_v2.orig.html        8,259,254B  (라이브 사본 그대로)
4345501da022c85eb0a87d3955215422  topic_maker_v2.patched.html     8,259,337B  (+83B · 패치 5건 적용본)
7e0e77f0c43fa8a89f2405025faee22c  topic_maker_v2.patched-guardcapture.html  (★캡처 전용: 가드 반환 1줄만 제거 — 넘침 사진 촬영용, 패치본 아님)
```

## 1. 패치 5건 (원본 → 패치본 · 전체 diff는 `patch.diff`)
| # | 위치(원본 줄) | 원본 | 패치 | 쪽 |
|---|---|---|---|---|
| ① 십성 라벨+숫자 묶기 | 16546 `fin.js` 한판 hard | `g+' '+r.G[g]` | `g+'\u00a0'+r.G[g]` (NBSP) — 5쌍 모두 한 줄 유지 | 연애·일·재물·인연 2쪽 (+4글자 2쪽) |
| ② 고아어 「앉았어요.」 | 16645 `love.js` 자리 why | `J(db,'이','가')+' 앉았어요'` | `J(db,'이','가')+'\u00a0앉았어요'` | 연애 3쪽 (+4글자 3쪽) |
| ② 고아어 「앉았어요.」 | 16974 `work.js` 일터 why | `J(mb,'이','가')+' 앉았어요'` | `J(mb,'이','가')+'\u00a0앉았어요'` | 일 3쪽 |
| ② 고아어 「있어요.」 | 13346 baby 삼신 캡션 | `…안고 웃고 있어요.` | `…안고 웃고\u00a0있어요.` | 임신·아기 4쪽 |
| ③ 재물 8쪽 02 | 18125 `ending.js` wealth q[1] | `돈이 들어오는 길과 나에게 되는 돈` | `돈이 들어오는 길` (03 「나에게 되는 돈과 안 되는 돈」과 안 겹침) | 재물 8쪽 |
| ④ 재물 5쪽 문구 | 18511 `cap.js` 살림 sub | `올해의 달을 내 사주로 나눠 봤어요` | `앞으로 열두 달을 내 사주로 나눠 봤어요` | 재물 5쪽 |
| ⑤ 달력 근거 한 줄 | 18248 `days.js` make() why[] | (2줄) | 3번째 `앞으로 열두 달 가운데 기운이 잘 모이는 달에서 골랐어요` 추가 → 화면 `…골랐어요.` | 연애 6쪽·일 6쪽·임신·아기 5쪽 (+4글자 6쪽) |

- 모든 변경은 `\u00a0`(NBSP)·문자열 추가뿐 — CSS·구조 변경 없음. 전체 unified diff: `patch.diff` (7줄 변경). 쪽 본문 텍스트 전/후(`text_diff.json`, 공백 정규화): 재물5(`올해의`→`앞으로 열두`), 재물8(`과 나에게 되는 돈` 삭제), 연애6·일6·baby5·love4 6(새 한 줄 삽입) 외 변화 0.
- **⑤ baby 도 같은 방식 확인**: `report2()`의 `const ord=[...M].sort((a,b)=>b.raw-a.raw||a.from-b.from), best=ord.slice(0,3), Bm=ord[0]` → `v2cal(c,x,t,Bm)` 를 **love·work·baby 세 갈래 모두** 호출(소스 3곳 확인, P5-b PASS). `months(x,t)` 는 오늘부터 `a.slice(i,i+12)` **앞으로 12개월**, 달 점수는 주제별 `score(x,s,b,t)` 의 raw → 세 주제 모두 '앞으로 열두 달 raw 최고점 달'이라 baby 5쪽에도 넣었습니다.
- ④ 문맥: 재물 5쪽 「등불 아래 한 해의 살림」 그림 아래 캡션. 바로 위 목록이 「힘이 붙는 달 3월, 6월, 11월 / 쉬는 달 4월, 10월」이라는 **앞으로 열두 달** 기준이라 '올해의 달'을 교체.

## 2. ⚠️ 넘침 발견 — 4글자 이름 황보민서(1995-08-19 15:20 · 서울 · 여 · 솔로·썸) 달력 6쪽
- 패치본으로 이 사주를 생성하면 `CARDGEN_GUARD: PAGE.over: 1쪽 넘침 (10)` — 「이날 약속 잡아요」 `.dp.dpg.dy` 가 **703px / 693px(빌더, +10px)** 로 넘쳐 빌더가 `#pr`을 열지 않고 **990 화면 생성 자체가 실패**(worker `screen_status=failed`, 재시도 3회 실패).
- **원본 빌더에서는 같은 사주가 넘침 0** → 이번에 추가한 근거 한 줄(12.2px×1.45 ≈ 17.7px) 때문.
- 지시대로 **숨기거나 줄이지 않고** 넘친 모습 그대로 촬영: 가드 반환 한 줄만 뺀 캡처 전용 사본(`topic_maker_v2.patched-guardcapture.html`, md5 `7e0e77f0…`)으로 8쪽을 생성해 촬영. 스크린에서는 `pageFit`이 글자 클래스를 `u`로 내려 **700px / 693px(+7px)** — 하단 「피할 날」 박스 바닥이 7px 잘립니다 → `shots/real_love4_p6_이날약속잡아요.png`.
- **여유 실측**(`.dp.dy .bd` 남는 높이, 빌더 · `cal_height_*.json`):

| 인물 | 패치 전 여유 | 패치 후 여유 | 패치 후 over (sh/ch) |
|---|---|---|---|
| 김서윤 (love) | 28px | 10px | 0px (693/693) |
| 박도현 (work) | 28px | 11px | 0px (693/693) |
| 정하은 (baby) | 47px | 29px | 0px (693/693) |
| 황보민서 (love) | 10px | 2px | 10px (703/693) |

- → 표준 3명은 넘침 0이지만 패치 후 여유가 **10/11/29px**뿐(추가 전 28/28/47px). **다른 사주에서도 종종 넘칠 수 있어** 이 한 줄을 줄이거나(더 짧은 문장) `.wy` 여백·행간 조정이 필요해 보입니다 — 클로드 판단 부탁.
- (참고) 황보민서 새 사주 5쪽(월 쪽, **이번 패치 대상 아님**) 본문에 「늦어요.」가 한 줄 단독으로 떨어집니다 — 내용·CSS 그대로인 쪽.

## 3. 재촬영 (390 뷰포트 쪽별 PNG · 780×1388 · dsf2) — `shots/`
고친 쪽 12장 (+ 같은 쪽 패치 전 `before/` 12장):
- 연애 2쪽 `real_love_p2_내사주한판.png`
- 일 2쪽 `real_work_p2_내일사주한판.png`
- 재물 2쪽 `real_wealth_p2_내재물사주한판.png`
- 인연 2쪽 `real_relation_p2_내사람사주한판.png`
- 연애 3쪽 `real_love_p3_내배우자자리.png`
- 일 3쪽 `real_work_p3_타고난일터자리.png`
- 재물 5쪽 `real_wealth_p5_등불아래한해의살림.png`
- 재물 8쪽 `real_wealth_p8_돈을지키는자리는아직남아있어.png`
- 임신·아기 4쪽 `real_baby_p4_삼신할머니의한마디.png`
- 임신·아기 5쪽 `real_baby_p5_둘이쉬기좋은날.png`
- 연애 6쪽 `real_love_p6_이날약속잡아요.png`
- 일 6쪽 `real_work_p6_이날지원하고제안하기좋아요.png`

이름 4글자 황보민서 — 연애 8쪽:
- `real_love4_p1_표지.png`
- `real_love4_p2_내사주한판.png`
- `real_love4_p3_내배우자자리.png`
- `real_love4_p4_인연이있는곳.png`
- `real_love4_p5_2027년1월힘은붙고흔들림.png`
- `real_love4_p6_이날약속잡아요.png` ← **+7px 넘침(바닥 잘림)**
- `real_love4_p7_연애에서되풀이되는일.png`
- `real_love4_p8_그사람의얼굴은아직남아있어요.png`

- 매 쪽 DOM 검사(`audit_text_*.json` · `linecheck_text_*.json`): 표준 5주제 전부 넘침/잘림/깨진 그림/가운데정렬 이탈 0 · 폰트 `loaded`(Gowun Batang·Noto Serif KR·Pretendard true); 황보민서는 6쪽만 clips=1, 나머지 7쪽 0.

## 4. 검증 (`patch_checks.json` 20/20 PASS)
| 검증 | 결과 |
|---|---|
| P1 2쪽 십성 라벨+숫자 묶임 — love | PASS |
| P1 2쪽 십성 라벨+숫자 묶임 — work | PASS |
| P1 2쪽 십성 라벨+숫자 묶임 — wealth | PASS |
| P1 2쪽 십성 라벨+숫자 묶임 — relation | PASS |
| P1 2쪽 십성 라벨+숫자 묶임 — love4 | PASS |
| P2 3쪽 「앉았어요.」 고아어 없음 — love | PASS |
| P2 3쪽 「앉았어요.」 고아어 없음 — work | PASS |
| P2 3쪽 「앉았어요.」 고아어 없음 — love4 | PASS |
| P2 baby 4쪽 「있어요.」 고아어 없음 | PASS |
| P3 재물 8쪽 02 「돈이 들어오는 길」 (03과 겹침 없음) | PASS |
| P4 재물 5쪽 「앞으로 열두 달을 내 사주로 나눠 봤어요」 | PASS |
| P5 달력 쪽 근거 끝에 한 줄 — love 6쪽 | PASS |
| P5 달력 쪽 근거 끝에 한 줄 — work 6쪽 | PASS |
| P5 달력 쪽 근거 끝에 한 줄 — baby 5쪽 | PASS |
| P5 달력 쪽 근거 끝에 한 줄 — love4 6쪽 | PASS |
| P5-b baby 도 같은 방식 — 앞으로 열두 달(raw 최고점) 달을 v2cal 에 넘김 | PASS |
| 4글자 이름 황보민서 — 표지에 「황보민서님의 연애 이야기」 | PASS |
| 표준 5주제(김서윤·박도현·이지아·최민서·정하은) 레이아웃 전부 PASS — 넘침·잘림·깨진 그림·가운데정렬 이탈 0 | PASS |
| 4글자 인물(황보민서) 레이아웃 — 달력 6쪽만 7px 넘침(그대로 촬영), 다른 7쪽 정상 | PASS |
| 고친 쪽 12장 + 4글자 인물 8장 = 20장 촬영 존재 | PASS |

## 5. e2e 결과 (격리 서버 127.0.0.1:8788 — 이웃 작업과 포트 충돌 피해 8788/8801 사용)
- checks **75/77 PASS** · 6명(표준 5 + love4) 모두 8/8쪽 · 링크 동일성 6/6(4경로 hash 동일) · DB `amount=0/status=paid/screen_status=ready`.
- worker 생성 시간: love 7.33s · work 6.47s · wealth 10.41s · relation 8.77s · baby 9.06s · love4 8.47s → 평균 8.42s(최소 6.47·최대 10.41)
- 실패 2건:
  1. `T-wealth 완성 창 …「메일로도 보내 드렸어요」 표시` — 완성 창이 ready 직후(4ms) 떠 kfP가 「보관함에서…」만 읽힘. 메일 발송(`email_status=sent`)·링크 동일성은 PASS. **패치 무관 UI 타이밍**(같은 체크 love·work·relation·baby·love4 PASS).
  2. `T-love4 레이아웃` — 위 ⚠️ 넘침(황보민서 6쪽 7px). 가드 우회 캡처 사본으로 촬영했기에 남은 예상된 실패.

## 6. 라이브 무변경 · 지출 0원
```
라이브 무변경 확인 — 2026-12-31 (KST) 격리 패치·재촬영 후 (읽기 전용)

[HTTP GET — 읽기 전용]
https://paljagyeol.com/ → HTTP 200 · 1138637B · md5 1347eead4ae320fa5047d97e32eb3cc4
https://paljagyeol.com/privacy.html → HTTP 200 · 9294B · md5 df0ccbc42b931fd8b3636056cab4dc75
https://api.paljagyeol.com/api/kakao/free-trial → HTTP 404 (라이브에는 무료 맛보기 API 없음)

[SSH 읽기 전용 md5 — /opt/paljagyeol (변경 0)]
653d60d87ded9257065967302c46adc6  /opt/paljagyeol/topic_maker_v2.html
1347eead4ae320fa5047d97e32eb3cc4  /opt/paljagyeol/pages-repo/index.html
df0ccbc42b931fd8b3636056cab4dc75  /opt/paljagyeol/pages-repo/privacy.html
34c2fbeeac8b5781f70eca2d4f74196c  /opt/paljagyeol/checkout-server/checkout/app.py
a44cca80a1aebafcfedb622eb9de6d8f  /opt/paljagyeol/checkout-server/checkout/config.py
40b4f8c6fa3b0f4b84985b9c1fe2fccb  /opt/paljagyeol/checkout-server/checkout/db.py
547d52a959815152167dc510a6d5f305  /opt/paljagyeol/checkout-server/checkout/delivery.py
35a96003f47d403a8c71b72fde766db9  /opt/paljagyeol/checkout-server/checkout/kakao_auth.py
c71b53790da1f0d7fd09df593684b02d  /opt/paljagyeol/checkout-server/checkout/kakao_schema.py
e9fcb3fc52e5e22cb6b9e4cda276de59  /opt/paljagyeol/checkout-server/checkout/worker.py
74d0556fb741bf5b0b350a4bceed2261  /opt/paljagyeol/checkout-server/checkout/templates/report.html
---
/opt/paljagyeol/topic_maker_v2.html 8259254 2026-12-29 12:37:59.362032856 +0900
/opt/paljagyeol/pages-repo/index.html 1138637 2026-12-30 20:35:16.814545456 +0900
---
live_healthz=200
---
-rw-r----- 1 root paljagyeol 8259254 Dec 29 12:37 /opt/paljagyeol/topic_maker_v2.html
```
- 라이브 서버 파일은 **읽기만** 함(HTTP GET · SSH md5sum/stat) · 쓰기·배포·재시작 0 · 라이브 DB 변경 0 · 지출 0원.

## 7. 파일 목록
- `patch.diff` · `patch_checks.json` · `e2e_real_result.json` · `text_diff.json` · `cal_height_patched.json` · `cal_height_orig.json` · `live_nochange.txt` · `md5.txt`
- `shots/` — 고친 쪽 12장 + love4 8장 (20장) · `before/` — 같은 12쪽 패치 전 (12장)
- 재현: `work/paljagyeol/topic-maker-patch-2026-12-31/scripts/` (`e2e_patch_verify.py` · `verify_patch.py` · `measure_cal_height.py` · `live_check.py`)

