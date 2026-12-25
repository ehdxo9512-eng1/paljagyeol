# deep_v26 r5 실서버 6권 관문 — 재물·인연·연애 × 9,900·19,800 (2026-12-26)

⚠️ **읽기 전용 스모크**. 라이브 `/opt/paljagyeol/*` · `index.html` · pages-repo main · ALLOW/HOLD/PJ_HOLD · 래피드 · `checkout.db` **무변경**. 산출물은 서버 `/tmp/v26r5smoke9900/`(9,900 3권, 08:40~08:41 KST)과 앞선 07:44~07:47 KST `/tmp/v26r5smoke/`(19,800 4권)뿐이며, 여기 `qa/deep_v26/server_r5_9900/`에 사본을 올림.

## 라이브 기준 (2026-12-26 08:40 KST · 스모크 전후 동일)
- `/opt/paljagyeol/topic_maker_v2.html` md5 **`00ef4f06f77805622b040247b944efe3`** (deep_v26 r5)
- `pdfgen.py` `543e8601f4bce5e7ceebfd91082e6cf8` · `latpeed.py` `e97e56e47a83d0cb0105332a6ea17e6d` · `app.py` `910ba5bd2e9c0a953c3540de71a28b21` · `/var/www/paljagyeol/index.html` `37d052074dad74aacdaca0344d3b5116`
- `HOLD_HIGH_TIER_AUTOSEND=1` · `ALLOW_HIGH_TIER_AUTOSEND_TOPICS=wealth,relation,love` · service active · `orders` 8|16 (스모크 전후 동일, DB 쓰기 0)
- 검사기: `gate.py` **`64e06625781447329d5cca677628a65c`** (6판)

## 6권 관문 결과 — **6/6 PASS (렌더 + gate.py 64e06625 합격 0건)**

### ① 9,900원 3권 — 실서버 라이브 경로 생성 (2026-12-26 08:40:24~08:41 KST)
`/opt/paljagyeol/venv/bin/python /tmp/v26r5smoke9900/srv_smoke9900_r5.py` → `pdfgen.render_topic(order, fn)` (`product_id=topic_9900`, 고민 1개) · 서버 `/tmp/v26r5smoke9900/pdf/`

| 파일 | 인물(생년·성별) | 쪽수 (기대=SCREEN_PAGES_9900) | over | trimmed over | phone_danger | /S /Luminosity | page_errors | md5 | gate.py 64e06625 | 로컬 r5 사본과 글자 |
|---|---|---|---:|---|---:|---:|---:|---|---|---|
| `wealth_9900_kangsubin.pdf` | 강수빈 (2000-03-21 17:45 인천 · 여 · 26세) | **38** (38) | `[]` | `[]` | 0 | 0 | 0 | `4d29587ff07c4f60d36c37ccad7fd7b6` | **합격 · 0건 · exit 0** | 38/38쪽 100% 일치 |
| `relation_9900_joyeunbyeol.pdf` | 조은별 (1996-05-19 시각모름 광주 · 여 · 30세) | **32** (32) | `[]` | `[]` | 0 | 0 | 0 | `f9beaff9110764620f914ea529326fd0` | **합격 · 0건 · exit 0** | 32/32쪽 100% 일치 |
| `love_9900_yundohyun.pdf` | 윤도현 (1979-12-05 04:20 광주 · 남 · 47세) | **33** (33) | `[]` | `[]` | 0 | 0 | 0 | `64710be976c4093d9e91f6b1364a1d28` | **합격 · 0건 · exit 0** | 33/33쪽 100% 일치 |

- 공통: `deep_guard.over []` · `trimmed over []` · `phone_danger 0` · `/S /Luminosity 0` · `page_errors 0` · `deep_err/bar_err null` · `pages == expected_pages == dom_pages` · PDF 글자 `연금·퇴직금·며느리·사위·까닭` 각 **0**
- 렌더 시간: 22.9초(재물) · 13.8초(인연) · 13.3초(연애) · 바이트 2,290,281 / 1,884,136 / 2,032,591
- 페이지 수는 `pdfgen.SCREEN_PAGES_9900` = `{love 33, wealth 38, relation 32}` 와 일치 (work 31·baby 37 은 이번 3주제 범위 밖)

### ② 19,800원 4권 — 07:44~07:47 KST 실서버 스모크(앞선 보고) 사본 `19800_live_smoke/`
| 파일(게이트용 이름) | 인물 | 쪽수 (기대) | over | phone_danger | /S /Luminosity | md5 | gate.py 64e06625 |
|---|---|---:|---|---:|---:|---|---|
| `wealth_19800_06.pdf` | 강수빈 (26세 여) | **45** (45) | `[]` | 0 | 0 | `c0f3cc6e8b645bec36bb0b3bb26aa921` | 합격 0건 (exit 0) |
| `wealth_19800_00.pdf` | 윤도현 (47세 남) | **44** (44) | `[]` | 0 | 0 | `8dac43389b7047e884fbcf1d35d9aa06` | 합격 0건 (exit 0) |
| `relation_19800_14.pdf` | 조은별 (30세 여) | **38** (38) | `[]` | 0 | 0 | `66929dda6e53e75036eba51e54136ef8` | 합격 0건 (exit 0) |
| `love_19800_00.pdf` | 윤도현 (47세 남) | **41** (41) | `[]` | 0 | 0 | `7ba9597dd02182d981c7f3b3a1045333` | 합격 0건 (exit 0) |

- `wealth_19800_06` p10 「수당과 복지까지」 · `relation_19800_14` p5 「어른들이 먼저 칭찬하는 인상」 확인 · 4부 모두 `page_errors 0` · `연금·퇴직금·며느리·사위·까닭` 0
- 실제 파일명은 게이트를 돌린 이름(예 `wealth_19800_06.pdf`) 그대로 둠 — 인물은 위 표 참고

## gate.py 실행 기록 (64e06625)
```
python3 gate.py --date 2026-12-26 --sex f --age 26 --asks 1 --expect 38 --graph graph_wealth_9900_kangsubin.json   --json gate_wealth_9900_kangsubin.json   wealth_9900_kangsubin.pdf    → 합격 0건 exit 0
python3 gate.py --date 2026-12-26 --sex f --age 30 --asks 1 --expect 32 --graph graph_relation_9900_joyeunbyeol.json --json gate_relation_9900_joyeunbyeol.json relation_9900_joyeunbyeol.pdf → 합격 0건 exit 0
python3 gate.py --date 2026-12-26 --sex m --partner m --age 47 --asks 1 --expect 33 --graph graph_love_9900_yundohyun.json --json gate_love_9900_yundohyun.json love_9900_yundohyun.pdf → 합격 0건 exit 0
```
- `--graph` 입력은 로컬 deep_v26 r5 180부 스윕의 같은 인물·주제·가격 그래프 값(`graph_*.json`)이다. 이유: **라이브 `pdfgen.py` `543e8601`은 `gate_graph`(window.__GATE_GRAPH)를 반환하지 않는다**(로컬 r5 `cs/pdfgen.py` `62ea4b74`에만 있음).
- 대신 실서버 PDF 글자가 로컬 r5 스윕 사본과 공백 정규화 후 **100% 일치**(9,900 38/38·32/32·33/33쪽, 19,800 4부도 앞선 보고에서 100% 일치) → 같은 책의 그래프 값으로 게이트 실행 가능.
- 19,800 4부는 `19800_live_smoke/gate_smoke_*.json` (파일 키는 `wealth_19800_00.pdf` 등), `19800_live_smoke/graph_*.json` 참고.

## 파일
- 9,900 3부: `wealth_9900_kangsubin.pdf` · `relation_9900_joyeunbyeol.pdf` · `love_9900_yundohyun.pdf`
- `gate_wealth_9900_kangsubin.json` · `gate_relation_9900_joyeunbyeol.json` · `gate_love_9900_yundohyun.json` — gate.py --json 결과 (전부 `[]`)
- `graph_*.json` — gate.py --graph 입력 3개
- `server_r5_9900_summary.json` — 9,900 3부 렌더·gate 요약 (렌더 체크 6/6·gate 3/3 PASS)
- `server_r5_9900_results_raw.json` — 실서버 `render_topic` 반환 원문(스모크 스크립트가 `/tmp/v26r5smoke9900/results.json`에 쓴 그대로; `issues`의 `gate_graph missing`는 라이브 pdfgen에 그 필드가 없어서 생긴 하네스 항목, 렌더 결함 아님)
- `md5.txt` — PDF·라이브 파일 md5
- `19800_live_smoke/` — 07:44~07:47 실서버 19,800 4부 PDF · gate 결과 · graph · smoke 결과 원문
