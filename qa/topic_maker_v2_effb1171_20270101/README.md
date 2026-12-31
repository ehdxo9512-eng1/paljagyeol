# topic_maker_v2.html `effb1171` 라이브 원본 + 성별 그림 전수 조사 — 2027-01-01

- `topic_maker_v2.html` md5 **`effb11710f803cf7944b5942171749fa`** · **9,131,125B** · 19,894줄
  - iwinv `/opt/paljagyeol/topic_maker_v2.html` (2026-12-31 19:58:13 KST · 12-31 `v31` 배포 때 올라간 판)을 **읽기 전용**으로 받아 md5 일치 확인. 파일은 한 바이트도 고치지 않음.
- GitHub `main` 무변경: before/after **`e123c61bd6ebb334305f165ba0dac52370966cb5`** — 이 업로드는 `qa` 브랜치에만.
- 민감정보 스캔 0: 이메일 0 · IPv4 0 · 전화번호 0 · 주민번호 0 · `sk-`/`ghp_`/`xox`/JWT/디스코드 토큰 0 · `key=…` 할당 0. (`AIza…` 4건은 PIMG base64 안의 우연한 문자열 — 1978·19804줄 data URI 내부)

## ① 「일 14쪽」 성별 그림 오류 — 원인

**그림 선택에 성별(`cur.male`/`sex`)이 들어가는 곳은 이 파일 전체에서 단 한 곳(연애 상대 얼굴)뿐이다.** 「나」를 그리는 그림은 전부 성별과 무관하게 고정 자산이다.

- 「처음 만나는 자리의 나」 = `phInterview(c,x,t)` **L1996** → `phPhoto('interview', …)` → `PHSRC('interview')` = **`pdf_assets/interview.jpg`** (L1982: `const PHSRC=n=>'pdf_assets/'+n+'.jpg'`)
  - 성별 분기 없음. `interview.jpg` 는 **남성 1장뿐** (어두운 셔츠, 책상에 두 손 모은 20대 후반 남성).
  - 같은 주제 「일」 11쪽 「내가 빛나는 자리」도 같은 구조: `phWorkPhoto` **L1995** → `phPhoto('work_'+x.top, …)` → `work_0..4.jpg` — **5장 전부 남성** (`x.top` = 가장 두터운 십성 그룹 index, L2458 `top:MRP_GRP_PRI.indexOf(mrpGrpMax(c))`, L5881 `MRP_GRP_PRI=['비겁','식상','재성','관성','인성']`).
  - 같은 주제 40쪽 「그때 조심할 장면」 = `phWarn` **L1997** → `warn.jpg` — **남성** (어두운 문가로 나가는 남성). 문안도 1인칭(「내 방식만 고집하다 문을 닫고 나오는 장면」)이라 「나」 그림.
  - 「일」 표지 = `v2cover` **L5971–5972** → `PIMG[PKEY[t]]`, `PKEY` **L5970** `{love:'guide_thread', work:'guide_work', baby:'guide_baby'}` → `guide_work` (여성, 한복 입고 등불·두루마리) — 성별 분기 없음. 그래서 **여성 손님 「일」 PDF 안에서 표지=여성 → 11쪽=남성 → 14쪽=남성**으로 섞인다.

### 전수표 — 5개 주제의 인물 그림(라이브 `effb1171` 그대로 렌더 · 가상검수 1995-03-15·시각 모름·서울)

| 주제 | 쪽 | 제목 | 그림 자산 | 코드 | 그림 속 인물 | 성별 분기 |
|---|---|---|---|---|---|---|
| **일** | 1 | 표지 「가상검수님의 일 이야기」 | `PIMG.guide_work` (내장 base64, L1978) | `v2cover` L5971 · `PKEY` L5970 | **여성** 1명 | 없음 |
| **일** | 11 | 「내가 빛나는 자리」 | `work_0.jpg` … `work_4.jpg` (x.top 0~4) | `phWorkPhoto` **L1995** | **남성** (0 강의 남 / 1 책상 남 / 2 남+여 악수 / 3 법원 계단 남 / 4 필기 남) — 5장 모두 남성 | 없음 |
| **일** | 14 | **「처음 만나는 자리의 나」** | **`interview.jpg`** | `phInterview` **L1996** | **남성** 1명 | 없음 |
| **일** | 40 | 「그때 조심할 장면」 | `warn.jpg` | `phWarn` **L1997** | **남성** 1명 | 없음 |
| **연애** | 1 | 표지 | `PIMG.guide_thread` | `v2cover` L5971 | **여성** 1명 | 없음 |
| **연애** | 11 | 「내 인연의 분위기」 | `man_<일지>.jpg` / `woman_<일지>.jpg` 12+12장 | `phLoveFace` **L1989–1994** | **상대(인연) 얼굴** — `#lik`(그려 볼 인연의 모습) 값으로 `man_`/`woman_` 선택 | 있음(상대 성별 = `lik`) |
| **연애** | 13 | 「인연이 있는 곳」 | `place_<book\|stage\|shop\|gym\|river>.jpg` | `phLovePlacePhoto` **L1986–1988** | 장소(사람 부분은 남/여 섞임) | 없음(오행 spouse) |
| **연애** | 40 | 「그때 조심할 장면」 | `warn.jpg` | `phWarn` L1997 | **남성** | 없음 |
| **재물** | 1 | 표지 | `PIMG.guide_wealth` | `mrpCover` **L4959** | 인물 없음(등불) | 없음 |
| **재물** | 8 | 「한눈에 보는 나」 | `PIMG.ilgan_0..9` (10간 물상) | `mrpGlance` L4977 · `v2glance` L5993 | 인물 없음(풍경) | 없음 |
| **재물** | 13 | 「내 돈의 그릇을 그림으로」 | `ARTIMG.wealth_1` | `phMoneyVessel` L2005 | 인물 없음(항아리) | 없음 |
| **재물** | 35 | 「등불 아래 한 해의 살림」 | `ARTIMG.wealth_4` | `phMoneyFlow` L2006 | **여성** 1명(한복, 등불·책상) | 없음 |
| **인연** | 1 | 표지 | `PIMG.guide_relation` | `mrpCover` L4959 | **여성(청년) + 할머니** | 없음 |
| **인연** | 11 | 「사람들 사이의 내 모습」 | `relation_1.jpg` | `phRelationFirst` **L2007** | **남성 + 여성** (마주 앉아 차) | 없음 |
| **인연** | 15 | 「귀인 그림」 | `relation_2.jpg` | `phRelationGuide` **L2008** | 젊은 사람 + 노인 남성 (벚꽃길 등불) | 없음 |
| **아이** | 1 | 표지 | `PIMG.guide_baby` | `v2cover` L5971 | **여성** 1명 | 없음 |
| **아이** | 11 | 「상상으로 그린 아이 1」 | `girl_<아이별>.jpg` | `phKid` **L1998–2000** | 여자아이 상상화 | 없음(오행) — 같은 쪽에 `boy_` 도 함께 |
| **아이** | 12 | 「상상으로 그린 아이 2」 | `boy_<아이별>.jpg` | `phKid` L1998–2000 | 남자아이 상상화 | 없음(오행) — 문안 「생김새나 성별을 맞히지 않아요」 |
| **아이** | 13 | 「삼신할머니의 한마디」 | `samsin.jpg` | `phSamsin` L2003 | **할머니** 1명 | 없음 |
| **아이** | 14 | 「어울리는 꿈 그림」 | `dream_<아이별>.jpg` | `phDream` L2001 | 인물 없음(태몽 풍경) | 없음 |
| **아이** | 15 | 「배우자와 나눌 일」 | `parent.jpg` | `phParent` L2002 | **여성 + 남성 + 아이** (강가 뒷모습) | 없음 |

- 두 성별 대조 렌더(같은 생일·같은 입력, `#fem` vs `#mal`): **일 0쪽 · 재물 0쪽** 이미지 차이 없음 → 같은 그림. 연애 4쪽 · 인연 2쪽 · 아이 9쪽 차이는 `man_↔woman_`(연애 11쪽 · 상대 얼굴 lik)와 사주 계산(대운 방향 → 아이 별·인연 자리)에 따른 자산·문안 차이이지 「나」 성별 분기가 아니다.
- 연애 「내 인연의 얼굴」은 성별 분기가 **의도대로** 작동: `sexy()` **L2495** `$('lik').value=$('mal').checked?'f':'m'` — 여성을 고르면 lik `m`(남성) → `man_<일지>.jpg`, 남성을 고르면 lik `f` → `woman_<일지>.jpg`; 사용자가 `#lik` 을 직접 바꾸면 바꾼 대로.

## 수정 제안 (클로드가 ②③④와 함께 판단해 반영)

1. **이미지 자산 추가(성별 분기)**가 근본 해결 — 지금 남성 자산으로 고정된 「나」 그림 7장에 `_f` 여성판을 새로 만들어 `phPhoto` 이름에 성별 접미사를 붙인다:
   - `interview_f.jpg` → `phInterview(c,x,t)` L1996: `phPhoto((cur.male?'interview':'interview_f'), …)` **← 14쪽 직접 수정**
   - `work_0_f.jpg` … `work_4_f.jpg` → `phWorkPhoto` L1995: `phPhoto('work_'+x.top+(cur.male?'':'_f'), …)` **← 11쪽**
   - `warn_f.jpg` → `phWarn` L1997: `phPhoto(cur.male?'warn':'warn_f', …)` **← 40쪽**
   - (권장) `wealth_4_m.jpg` → `phMoneyFlow` L2006 (`cur.male` 이면 `wealth_4_m`) — 남성 손님 재물 35쪽 문제
   - (권장) 표지 `guide_thread_m`·`guide_work_m`·`guide_baby_m`·`guide_relation_m` — 지금 `PIMG` base64 내장이라 표지용 남성판 4장을 `pdf_assets` 로 옮기거나 PIMG 에 추가해야 함(현재는 남성 손님도 4개 주제 표지가 전부 여성).
2. **빠른 임시 조치(그림 생성 전)**: 성별 분기 전까지 「처음 만나는 자리의 나」·「내가 빛나는 자리」의 `.phlab` / 그림을 성별중립 자산으로 두거나, 최소한 제목·문안에서 「나」 단정을 거두는 방법 — 단, 그림 퀄리티가 팔자결 기준이므로 **자산 추가가 정석**. 자산이 없는 채 코드만 바꾸면 `pdf_assets/…_f.jpg` 404(깨진 이미지)이므로 **이미지 업로드와 코드 반영을 같은 배포에서**.
3. `pdf_assets` 이름 규칙은 `PHSRC = 'pdf_assets/'+n+'.jpg'` 하나뿐 — 새 파일도 `/opt/paljagyeol/pdf_assets/` 에 두면 코드 수정이 이름 분기 한 줄로 끝난다.
4. 그림·자산은 라이브 `/opt/paljagyeol/pdf_assets/` 58장 그대로(읽기 전용 확인) — 이번 조사에서는 서버·DB·main 무변경.

## 이 폴더

- `topic_maker_v2.html` — 라이브 `effb1171…` 원본 그대로(무수정)
- `README.md` — 이 문서
- `shots/` — 같은 라이브 사본을 로컬 렌더한 확인용 캡처 4장: `work_f_p14.png`(문제 쪽) · `work_f_p11.png` · `work_f_p01.png`(표지=여성) · `love_f_p11.png`(상대 얼굴은 정상)
