# v20 정식 ON — 재물·인연 9,900·19,800 자동 발송 + 990원 「9,900원으로 이어서 보기」 버튼 + 홈페이지 재물 43~45쪽 (2026-12-25 19:37~20:05 KST)

> 클로드 19:30 `"켜요!"` + 형준님 피드백(19:36·19:43) 반영. **실제 결제 0건 · 주문 DB 무변경(6건 / max id 14)**.
> 샌드박스 = 임시 DB + 라이브 배포 코드 그대로(`/opt/paljagyeol/checkout-server`).

## 1. 자동 발송 ON (`wealth,relation`만)

`/etc/paljagyeol/checkout-server.env` (백업 `.before-v20-on-20261225`)

```
HOLD_HIGH_TIER_AUTOSEND=1
ALLOW_HIGH_TIER_AUTOSEND_TOPICS=wealth,relation
```
- `systemctl restart paljagyeol-checkout` → **active** · `internal healthz 200` · `api healthz 200`
- `checkout.config.hold_high_tier_autosend_topic()` 실측: **wealth False · relation False · love True · work True · baby True**
- 주문 DB 무변경: `select count(*), max(id) from orders` = `6|14` (배포 전후 동일)

## 2. 990원 재물·인연 8/8 — hold 해제 + 메탈릭 골드 버튼 ON + 클릭 이어짐

| 파일 | before → after md5 | 변경 |
|---|---|---|
| `checkout/pdfgen.py` | `b6f803d5…` → **`4013990f…`** | `SCREEN_HOLD_TOPICS = {"love","work","baby"}` (재물·인연만 hold 해제) |
| `checkout/templates/screen.html` | `9f9ca790…` → **`54c794dd…`** | 8/8 `.t990cta` → `https://paljagyeol.com/?from990=<token>` 클릭·키보드 링크 |
| `checkout/app.py` | `2a044032…` → **`96c275c7…`** | **신규** `GET /api/orders/<token>/continue` — 그 주문의 사주(생년월일·시각·도시·성별)와 주제를 돌려줌 (paid·`topic_990`·wealth/relation만 · 그 외 409 · 없음 404 · CORS `https://paljagyeol.com` · no-store) |
| `/var/www/paljagyeol/index.html` + `/opt/paljagyeol/pages-repo/index.html` | `c725d454…` → **`423b23de…`** | `?from990=<token>` → 같은 사주·주제·상황(상태)으로 결과 화면 이어 열기 (아래 3) |

- 불변 확인: `latpeed.py e97e56e4…` · `topic_maker_v2.html fd653427…` (무변경)
- `py_compile` OK → restart active → healthz 200

### 8/8 화면 실측 (실서버 `/report/<token>/screen`, 샌드박스 가상 인물)

| 주제 | 쪽 | hold 안내 | 「9,900원으로 이어서 보기」 | 8/8 제목 | 잠금 3칸 | 요약 | 넘침 | .pn | 그림 |
|---|---:|---|---|---|---|---|---:|---:|---:|
| 재물 `t990_wealth_08_on.png` | 8 | 없음 | **ON** (`role=link`) | 돈을 지키는 자리는 아직 남아 있어요 | 내 돈의 그릇 그림과 담기는 크기 · 돈이 들어오는 길과 나에게 되는 돈 · 나에게 되는 돈과 안 되는 돈 | 재물 9,900원 · 약 **38**쪽 | [] | 0 | 2/2 |
| 인연 `t990_relation_08_on.png` | 8 | 없음 | **ON** (`role=link`) | 곁에 남을 사람은 아직 남아 있어요 | 사람들 사이의 내 모습 그림 · 나를 돕는 귀인을 알아보는 표시 · 열두 달 하나하나의 사람 이야기 | 인연 9,900원 · 약 **32**쪽 | [] | 0 | 2/2 |
| 연애 / 일 / 임신·아기 | 8 / 8 / 7 | **유지** | 없음 (`t990holdline` 유지) | – | – | 33 / 31 / 37쪽 | – | 0 | – |

### 버튼 클릭 → 사주·주제 이어짐 E2E (`continue_e2e.json`)

Playwright가 8/8 `.t990cta`를 **실제로 클릭** → `https://paljagyeol.com/?from990=<token>` (사이트 = 배포된 `index.html` 그대로) → `GET /api/orders/<token>/continue` **200** → 같은 사주·주제로 결과 화면 → **9,900원** 카드 선택 → `결제하기` → 고민 1개 작성 → `POST /api/drafts` **200** → 풀이 번호 발급. **래피드 결제창은 열지 않음(실제 결제 0원).**

| 항목 | 재물 (김서준 1965-07-28 15:40 서울 남 · 직장에서 월급 받아요) | 인연 (이은서 1995-03-08 시 모름 대구 여 · 직장·동료 사이가 고민이에요) |
|---|---|---|
| continue 응답 | `ok:true · topic wealth · birth 1965-7-28 · 15:40 · 서울 · male · statusLabel 직장에서 월급 받아요` | `ok:true · topic relation · birth 1995-3-8 · unknownTime true · 대구 · female · statusLabel 직장·동료 사이가 고민이에요` |
| 이어 열린 결과 | `태어난 날 1965년 7월 28일` · `김서준님의 돈 이야기` · 상태 `직장에서 월급 받아요` · 사주 乙巳 癸未 癸未 庚申 | `태어난 날 1995년 3월 8일` · `이은서님의 인연·귀인 이야기` · 상태 `직장·동료 사이가 고민이에요` · 여섯 글자(시각 미입력) |
| 결제 버튼 | `9,900원 결제하기` → `https://www.latpeed.com/products/gm68X` | 같음 |
| `/api/drafts` payload | `productId topic_9900 · topic wealth · birth {1965,7,28} · time 15:40 · unknownTime false · city 서울 · gender male · statusLabel 직장에서 월급 받아요` | `productId topic_9900 · topic relation · birth {1995,3,8} · time null · unknownTime true · city 대구 · gender female · statusLabel 직장·동료 사이가 고민이에요` |
| 대조 | **일치 ✓** | **일치 ✓** |
| 페이지 오류 | 0 | 0 |

- 컨트롤: 연애 주문 `continue` → **409 NOT_CONTINUABLE** · 없는 토큰 → **404 ORDER_NOT_FOUND** · 응답 헤더 `Access-Control-Allow-Origin: https://paljagyeol.com`
- 캡처: `from990_wealth_390_result.png` · `from990_relation_390_result.png`

## 3. 홈페이지 (`pages-repo main` `fc811d1`, index `423b23de…`)

- **재물 19,800원 쪽수**: `PCNT.wealth.p19800 "46~47"` → **`"43~45"`** → 라이브 카드 실측 `PDF 약 43~45쪽, 내려받아 계속 볼 수 있어요` (360·390 모두, `46~47` 0건)
  - 캡처: `live_wealth_19800_card_360.png` · `live_wealth_19800_card_390.png` · `live_wealth_19800_area_390.png`
- **2027 신년 결 무료 미리보기(!nyPaid) 고급화** (형준님 19:36·19:43 피드백):
  - 총평: 제목·부제 + **본문 첫 1문장만 선명** / 나머지 본문·조심할 것은 흐림용 자리표시 문장 `filter:blur(5px); user-select:none; pointer-events:none` 모자이크 + 금빛 자물쇠 1줄 「총평 본문과 조심할 것은 아래 잠금에서 열려요」
  - 비교적 밝게 잡히는 달: 「몇 월일까요?」·「2,990원에서 바로 공개돼요」 삭제 → 흐린 유리 블러 배지 `2027년 ●월` + 「내 사주에 가장 힘이 실리는 달과 이유」
  - 👊/✋ 두 카드: 「몇 월일까요?」 삭제 → 1.2px 금빛 자물쇠 「잠금」 태그 + 1줄 요약(까닭 세 가지와 날짜별로 할 일 / 피할 것과 대신 할 일)
  - 「2,990원」 문구는 맨 아래 잠금 결제 버튼에만 (미리보기 안 반복 0건; 결과 상단 칩 `2027 신년 결 · 2,990원`은 제품 표기로 유지, 입구 카드·안내 3줄 문단은 19:30 확정본 그대로)
  - **`nyPaid === true`(결제 후)** 원복 실측: `blur` 0 · `ny-blurmo` 0 · 총평 3문장 + 조심할 것 선명 노출
  - 캡처: `live_newyear_390_top.png` · `live_newyear_390_two.png` · `live_newyear_390_lock.png` · `live_newyear_360_top.png`
  - 실측(라이브 360/390): 가로 넘침 0 · JS 오류 0 · 「몇 월일까요」 0건 · 신년 결과 추출 검증 `two 2 · why 6 · steps 3 · rows 12 · flow 36 · bad false` (`newyear_extract_check.json`)
- 유지 확인: 2027 신년 2,990원 · 신년 3줄 문단 · 신년 무료 티저 잠금 · 도시칸 2줄 · `제2026-용인기흥-02112호`
- GitHub `main` `fc811d1` push · `https://paljagyeol.com/` **200** · raw md5 = `423b23de…` 일치

## 파일 목록

| 파일 | 내용 |
|---|---|
| `t990_wealth_08_on.png` · `t990_relation_08_on.png` | ① ② 990원 8/8 버튼 ON (390 · 2x) |
| `live_wealth_19800_card_360.png` · `live_wealth_19800_card_390.png` · `live_wealth_19800_area_390.png` | ③ 라이브 재물 19,800원 카드 「PDF 약 43~45쪽」 |
| `from990_wealth_390_result.png` · `from990_relation_390_result.png` | ④ 버튼 클릭 후 같은 사주·주제로 이어 열린 결과 화면 |
| `continue_e2e.json` | ④ 이어짐 증빙(8/8 실측 · continue API · payload 대조 · hold 4주제) |
| `live_home_check.json` | 라이브 360/390 실측(43~45쪽 · 신년 미리보기 블러 실측) |
| `newyear_extract_check.json` | 결제 후 신년 화면 추출 검증 |
| `live_newyear_*.png` | 2027 신년 결 무료 미리보기 고급화 캡처(390 top/two/lock · 360 top) |
