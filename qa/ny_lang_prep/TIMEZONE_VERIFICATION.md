# 🕐 출생 도시 타임존 실측 검증 — 클로드 질문 #2

> 질문: 「신년 입력칸에는 태어난 도시가 없어요. 뉴욕에서 태어난 분의 시각을 서울 시각으로 읽지 않는지 확인해 주세요. **적은 날짜와 시각을 그 자리 시각으로** 봐야 해요.」
> 기준: 라이브 `index.html` **`a03f802e`** (2026-12-27 10:55 KST 실측) · 빌드 사본 `index.v2_ja.html`/`index.v2_en.html` · Playwright 실측

## 결론 (3줄)

1. **브라우저 타임존은 전혀 쓰지 않음** — 계산은 `Date.UTC` + `Intl.DateTimeFormat(…,{timeZone:tz})` 로 명시된 tz만 사용. 브라우저를 서울/도쿄/뉴욕/런던으로 바꿔도 같은 생일에 같은 결과(실측 4/4 동일).
2. **그러나 신년 입력칸에 도시가 없어서, 지금은 뉴욕·도쿄 출생자도 서울(tz `Asia/Seoul`, 경도 126.98)로 읽힘** — 신년 코드는 숨은 메인 폼의 `#city` 값을 그대로 빌려 쓰는데, 기본값이 `0 = 서울`이기 때문. → **클로드 우려가 맞음 (수정 필요).**
3. 서버 유료 화면 생성(`pdfgen._newyear_birth_arg` → `NEWYEAR_EXTRACT_JS`)도 **`city`를 넘기지 않아** 똑같이 서울 기본으로 계산됨 → 클라이언트 입력·초안(`birth.city`)·서버 추출 3곳 모두 도시를 실어야 함.

---

## 1. 코드 경로 (라이브 `index.html` 실측)

| 단계 | 코드 | tz·경도 결정 |
|---|---|---|
| 신년 입력 → 계산 | `nyGo()` → `chartOf({y,m,d,t:normTime24(rawT),unknown,lunar,leap})` | 신년 오버레이 `renderNewYear()` HTML에 **도시 입력칸 0개** (`'city' in renderNewYear구간` = False) |
| 계산 입력 만들기 | `chartOf(o)` → `withBirth(o)` → 메인 폼 숨은 칸(`yy/mm/dd/tt/city/…`)을 잠깐 빌려 `k()` 호출 | `withBirth`: `var xp=m('xp'); if(xp&&xp.value!=='' ){m('city').value=xp.value;} return k();` → **`#city`(기본 0=서울) 또는 `#xp`(메인 폼 해외도시 검색값)** |
| 도시표 | `b=[[...]]` 73개 (서울 `Asia/Seoul,126.98` … 도쿄 `Asia/Tokyo,139.69` … 뉴욕 `America/New_York,-74` … 런던 `Europe/London,-0.13`) | 옵션 value는 **표 인덱스**(서울 0, 도쿄 8, 뉴욕 32) |
| 엔진 | `MJ_chart(p)`: `utc=MJ_toUTC(y,m,d,h,mi,tz)` (`Date.UTC` − `MJ_tz(tz, ms)`; `MJ_tz`는 `Intl.DateTimeFormat('en-US',{timeZone:tz,…}).formatToParts`), `loc=new Date(unknown?Date.UTC(y,m-1,d,12):utc+lon*24e4)` (경도 보정 평균태양시) | 브라우저 로컬 타임존 미사용. 시주=`loc.getUTCHours()`, 일주=`floor((loc+1h)/864e5)` 기반 |

- `todayParts()/todayChart()` 조차 `Intl…{timeZone:'Asia/Seoul'}` 고정 — 기기 타임존 무관.

## 2. 브라우저 타임존 실측 (같은 입력 → 같은 결과)

생일 **1990-06-15 14:30**, JA v2 사본, Playwright `timezone_id`만 변경:

| 브라우저 TZ | 무료 결과 글자수 | 유료 결과 글자수 | 머리말 |
|---|---:|---:|---|
| `Asia/Seoul` | 864 | 9502 | `2027年 新年の運勢 丁未の年・あなたの日干 辛（かのと）…` |
| `Asia/Tokyo` | 864 | 9502 | 동일 |
| `America/New_York` | 864 | 9502 | 동일 |
| `Europe/London` | 864 | 9502 | 동일 |

→ **브라우저 타임존 영향 0** (`qa/qa_ny_lang_result.json` `tz_matrix_v2_ja`).

## 3. 숨은 기본값 = 서울 (문제 지점)

- 페이지 로드 직후: `#city` value **`"0"` (텍스트 `서울`)**, `#xp` value `""` → 신년은 **모든 해외 방문자를 서울 시각으로 계산**.
- 실측 대조 (같은 생일·같은 입력, `#xp`만 바꿔 도시 지정):

| 케이스 (생일·시각) | 기본(서울 = 현재 신년 동작) | 뉴욕 지정 | 도쿄 지정 | 차이 |
|---|---|---|---|---|
| 1990-06-15 14:30 (평범) | JA free 845 / paid 9219 | 같음 | 같음 | 이 시각은 우연히 같은 시지(미시)·일주 → 차이 없음 |
| **1990-02-04 00:30 (입춘 경계)** | JA paid **9298** · EN **20116** | JA **9278** · EN **20026** | 같음 | **절입 경계에서 결과 달라짐** (뉴욕은 UTC −5h → 立春 전후 판정 달라짐) |
| **1990-06-15 23:30 (심야)** | JA free 845 / paid 9219 · EN 1553 / 19649 | 같음 | JA free **853** / paid **9359** · EN **1573 / 20054** | **도쿄는 같은 +9 타임존이라도 경도 +12.7° → 태양시 +51분 → 일주 辛→壬으로 바뀜** |

→ 뉴욕·도쿄 등 해외 출생자는 **시주·일주·절입 경계**가 틀어질 수 있음. 특히 도쿄는 타임존이 같아도 경도 보정 때문에 23시대 출생에서 일주가 바뀜(실측).

## 4. 서버 자동 화면 생성 쪽도 같은 구멍

- `pdfgen._newyear_birth_arg(birth)` 반환: `{y,m,d,time,unknownTime,lunar,leap}` — **`city` 없음** (`birth_json.city` 는 저장되지만 버려짐).
- `NEWYEAR_EXTRACT_JS(b)`: `nyY/nyM/nyD/nyU/nyTi/nyT` 만 세팅, `#xp`/`#city` 안 건드림 → 서버 Playwright는 항상 서울 기본으로 `#nyRes` 생성.
- 참고: 서버는 `birth.time "14:30"` → `"오후 2:30"`(한국어)로 넣는데, JA/EN 사본에서도 `normTime24`(공용·비번역)가 한국어 `오전/오후`를 파싱해 정상 동작 — JA/EN v2 사본에서 `NEWYEAR_EXTRACT_JS` 시뮬레이션 **check PASS · 한국어 0 · 오류 없음** (`qa_ny_lang_result.json` `server_extract_sim`).

## 5. 고칠 곳 (권장 순서)

1. **신년 오버레이에 「태어난 도시」 추가** (`renderNewYear()` HTML) — 메인 폼과 같은 73개 도시표(검색 `#xpq` + 선택 `#xp`, 또는 단순 select). JA/EN은 기본값을 정하지 말고 **선택 필수**(또는 언어별 기본 도쿄/뉴욕을 명시 표기). 최소한 "도시를 안 고르면 서울 기준"임을 화면에 적어야 함.
2. `nyGo()` → `chartOf({…, city: cityVal})` → `withBirth(o)`가 `o.city`를 `#xp`(표 인덱스)/`#city`에 반영하도록 확장 (현재 `withBirth`는 `#xp` 값만 읽음 — 인자로 받는 경로 추가).
3. `/api/drafts` body의 `city`(이미 `latpeed.parse_draft_input`이 받아 `birth_json.city`에 저장)를 JA/EN 결제창에서 **필수 전송**.
4. `pdfgen._newyear_birth_arg(birth)`에 `"city": birth.get("city")` 추가 + `NEWYEAR_EXTRACT_JS`에서 `b.city`로 `#xp` 옵션 선택(텍스트 매칭/인덱스) 후 `change` 디스패치. 도시를 못 찾으면 조용히 서울로 계산하지 말고 `RuntimeError`로 멈추길 권장.
5. 도시표에 없는 도시(기타 해외) 입력 정책: 가장 가까운 도시 고르기 안내(현재 표 73개에 도쿄·베이징·상하이·홍콩·타이베이·하노이·호찌민·방콕·마닐라·싱가포르·자카르타·뭄바이·델리·두바이·모스크바·이스탄불·베를린·파리·마드리드·런던·라고스·요하네스버그·상파울루·멕시코시티·**뉴욕·토론토·시카고·댈러스·덴버·로스앤젤레스·밴쿠버·호놀룰루·시드니·오클랜드** 포함 — 주요 영/일권 도시는 다 있음).

## 6. 재현 방법

- 스크립트: `scripts/qa_ny_lang.py` (타임존 매트릭스 `tz_matrix`) · `scripts/qa_ny_paid_shots.py` (`city_tests`) · 결과 `qa/qa_ny_lang_result.json`·`qa/qa_ny_paid_shots.json`
