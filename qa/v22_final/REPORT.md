# 🏁 v22 최종합격 후보 — `v21` + answer.js 블록만 `d7d0dd20` (low.js 0/0 · 500문장 ERR 0 · 인연·임신 2권 PASS)

- 실행: 2026-12-27 04:36~ KST · **라이브 무변경(사본만)**
- 기준 라이브 (05:07:48 KST 서버 실측): `index.html` **a03f802e** · `topic_maker_v2.html` **f9339de9** · `pdfgen.py` **f60982ff** · `latpeed.py` **b96f8483** · `config.py` **3aa16be5** · `app.py` **39418ff9** · `paljagyeol-checkout` active

## 0. 한 줄 요약
- **v22 사본**: `build/topic_maker_v2.v22.html` **2d7b0c1e8376f42cdbbaa7a5efdd6a51** (8,254,935B) — v21 `6248aa73` 에서 **answer.js 블록만** d7d0dd20 으로 1:1 교체
- **내려받기**: `answer.js` **d7d0dd20e8d8d2ee1bb019a519d386ef** (279,128B) ✓ · `low.js` **6b0dec90bb1764a9a36ef3489ceb553e** (1,197B) — 클로드 메시지 `1586467150674133083` 첨부 (Discord API 재조회)
- **`v21_vs_v22.diff` 검증**: answer.js 블록 **밖** prefix/suffix 바이트가 v21 == v22 (sha256 동일 · 블록 밖 변경 0줄) · 파일 전체 라인 diff 10줄 전부 블록 안 · 블록 본문 = inputs/answer.js 와 바이트 일치
- **`node low.js` (d7d0dd20)**: **답 90,000 · 센·옅음 어긋남 0 · 오타 0** (v21 d7e18ea2: 어긋남 61 · 오타 1,305)
- **500문장 DOM (d7d0dd20)**: **500/500 OK · ERR 0** · 「이유가에요」 **0** (v21 99문장) · 「이유과」0 · 같은 주제 센/옅음 어긋남 **0** (v21 44문장) · 분류 변화 0 · 첫 답 변화 0 · 질문 배열 변화 0
- **인연·임신 대표 19,800원 2권**: `s23_relation_19800_family_v22.pdf` **38/38쪽** · `s23_baby_19800_wait_v22.pdf` **41/41쪽** · **gate 8판 2/2 PASS · total_bad 0** · 인연 35쪽 「이유가에요」→「이유예요」 · 임신 38쪽 「겉에 드러난 **인성**으로 봤어요 … 옅은 기운은 **비겁**이에요」(어긋남 해소)
- **배포 4파일 표**: 아래 6장 — 배포는 형준님 지시 후(라이브 무변경). 백업 `/var/backups/paljagyeol/pre-v22-20261227/` · `rollback_v22.sh` 초안 첨부

## 1. 내려받기 md5 (클로드 2026-12-27 04:34 KST 메시지 `1586467150674133083`)
| 파일 | md5 | 크기 |
|---|---|---|
| `answer.js` **d7d0dd20** | `d7d0dd20e8d8d2ee1bb019a519d386ef` ✓ | 279,128B |
| `low.js` | `6b0dec90bb1764a9a36ef3489ceb553e` | 1,197B |
| (참고) v21 `answer.js` d7e18ea2 | `d7e18ea277ae8489762e8306f0c742db` | 279,029B |

## 2. 사본 md5 · `v21_vs_v22.diff` 검증 (라이브 무변경)
| 파일 | md5 | 크기 |
|---|---|---|
| base: v21 `build/topic_maker_v2.v21.html` | `6248aa736327f732f6afa370828951f7` | 8,254,836B |
| **후보 `build/topic_maker_v2.v22.html`** | **`2d7b0c1e8376f42cdbbaa7a5efdd6a51`** | 8,254,935B |
| `latpeed.py` 후보 (= v21 그대로 · `cs/checkout/latpeed.py`) | `35052c46856c29449c52eac636a6ac49` | 107,438B |
| `pdfgen.py` 후보 (= v20 그대로 · `cs/checkout/pdfgen.py`) | `9b2fa0016e15a0e696c9cd501d424cf9` | 79,710B |

- 전문 `v21_vs_v22.diff`: 블록 앞 prefix 7,843,773B sha256 동일, 블록 뒤 suffix 131,919B sha256 동일 → **answer.js 블록 밖 0바이트 변경**
- answer.js 자체는 d7e18ea2 → d7d0dd20 **4줄** 변경(옅은 기운을 센 기운 후보에서 제외 + 조사 오타 수정) · `v21_vs_v22.diff` [2] 참조
- v21 사본의 3가지 변경(fill.json 상태 채움 latpeed · LOSS 「마음 이야기」 · work5 3px)은 v22 에 그대로 들어 있음(latpeed `35052c46` · build/latpeed.py 는 v21 과 동일 md5)

## 3. `node low.js` (answer.js d7d0dd20 대상) — 전문 `low_js_result.txt`
- 실행: `out/lowjs/` 에서 `node low.js` (Node v22.11.0 · v22 html 의 deep_v25/core.js + answer.js 블록 추출 · answer.js md5 d7d0dd20 · fill.json 4eaede64)
- 출력: **`답 90000 센·옅음 어긋남 0 오타 0 []`** → **어긋남 0 · 오타 0 PASS**
- 대조(v21 d7e18ea2, 같은 low.js): `답 90000 센·옅음 어긋남 61 오타 1305` → 수정 확인

## 4. 500문장 DOM (d7d0dd20 · v22 사본) — 전문 `results_500.md`
- **200: 200/200 OK · 300: 300/300 OK → 합계 500/500 OK · ERR 0** (109 17 · CARE 29 · 기본답 후보 18)
- 오타 스캔(500문장 본문): `이유가에요` **0** (v21 99) · `이유과` **0** · `이유이` 0 · `이유을` 0 · `까닭` 0
- 같은 주제 센/옅음 어긋남: **0문장** (v21 44문장)
- v21 대비: 분류 변화 **0건** · 첫 답(제목) 변화 **0건** · 질문 배열 변화 **0/500** · 답 본문 텍스트 변화 **153/500** (의도된 answer.js 변경분)

## 5. 대표 2권 PDF + gate 8판 (`--date 2026-12-27` · pdfgen 9b2fa001 · latpeed 35052c46 · gate ac2205d9) — 전문 `results_2books.md`

| 파일 | 쪽수 (v21 → v22) | gate | bad | over | 렌더 |
|---|---|---|---|---|---|
| `s23_relation_19800_family_v22.pdf` → `qa/v22_final/rep_relation_19800_v22.pdf` | 38/38 → **38/38** | **PASS** | 0 | `[]` | OK |
| `s23_baby_19800_wait_v22.pdf` → `qa/v22_final/rep_baby_19800_v22.pdf` | 41/41 → **41/41** | **PASS** | 0 | `[]` | OK |

- gate 요약: `out/gate_summary.json` = **verdict PASS 2 · kinds {} · total_bad 0**
- 두 책 질문 3개 모두 PDF 안에서 찾아짐(q_in_pdf 3/3) · page_errors [] · console_errors [] · v21 과 쪽수·그림·그래프 동일

### 35쪽(인연) 「이유가에요」 수정 — 텍스트 확인
- v21 35쪽 「사람을 만나고 온 날 혼자 있으면 갑자기 지치는 / **이유가에요**.」 → **v22 35쪽 「사람을 만나고 온 날 혼자 있으면 갑자기 지치는 이유예요.」**
- 인연 책 38쪽 전체에서 `이유가에요`·`이유과`·`이유이`·`이유을`·`까닭` **0건**

### 38쪽(임신) 「옅은 기운 비겁」 어긋남 해소 — 텍스트 확인
- v21 38쪽: 「앞의 답과 겹치지 않게 이번에는 겉에 드러난 **비겁**으로 봤어요 … 옅은 기운은 **비겁**이에요」 (센 것과 옅은 것이 같은 주제)
- **v22 38쪽: 「앞의 답과 겹치지 않게 이번에는 겉에 드러난 인성으로 봤어요 … 옅은 기운은 비겁이에요」** → 센 기운 **인성** ≠ 옅은 기운 **비겁** (어긋남 해소 · 제목도 「생각을 멈추는 자리가 있을 때 편해져요」로 바뀜)
- 임신 책 41쪽 전체에서 `이유가에요`·`이유과` 0건
- 두 책 모두 v21↔v22 텍스트가 바뀐 쪽은 **인연 35쪽 · 임신 38쪽 각 1쪽뿐** (다른 쪽 0글자 변경)

## 6. 배포 4파일 md5 · 백업 위치 · 롤백 방법 한 표 (라이브 무변경 · 배포는 형준님 지시 후)

| # | 파일 | 라이브 경로 | 현재 라이브 md5 | 배포할 md5 (v22) | 크기 | 변경 내용 |
|---|---|---|---|---|---|---|
| 1 | `topic_maker_v2.html` | `/opt/paljagyeol/topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` | **`2d7b0c1e8376f42cdbbaa7a5efdd6a51`** | 8,254,935B | v21 `6248aa73` + answer.js 블록 d7d0dd20만 교체 (그 밖 0바이트) |
| 2 | `latpeed.py` | `/opt/paljagyeol/checkout-server/checkout/latpeed.py` | `b96f8483d848dac6a12effd4a57a6ccb` | **`35052c46856c29449c52eac636a6ac49`** | 107,438B | v21 그대로: fill.json 23상태 FILL · `_questions_for(..., status)` · 겹침 판정 |
| 3 | `pdfgen.py` | `/opt/paljagyeol/checkout-server/checkout/pdfgen.py` | `f60982ffffb21ead30ad1899cec07e07` | **`9b2fa0016e15a0e696c9cd501d424cf9`** | 79,710B | v20 그대로: LOSS(`meta.loss`) base-3 가드 |
| 4 | `index.html` | `/var/www/paljagyeol/index.html` (= `/opt/paljagyeol/pages-repo/index.html`) | `a03f802ea66ab59f02abb7bdccf7c2d3` | `a03f802ea66ab59f02abb7bdccf7c2d3` (**동일**) | 1,064,075B | 02:10 KST 라이브 배포 완료 · **무변경** (올리지 않음) |

- 라이브 무변경 재확인 05:07:48 KST: `/var/www/paljagyeol/index.html` = `/opt/paljagyeol/pages-repo/index.html` = `a03f802ea66ab59f02abb7bdccf7c2d3` · `config.py` `3aa16be5f5572fe116b4fea742b31550` · `app.py` `39418ff98272871d1be7f9305e7d488a` · `paljagyeol-checkout` active

### 백업 위치 (배포 시 만든다 — 지금은 미생성)
- **`/var/backups/paljagyeol/pre-v22-20261227/`** (`chmod 700`) — 배포 직전 라이브 4파일을 `cp -p` 로 복사하고 `sha256sum … > SHA256SUMS`:
  `topic_maker_v2.html` (f9339de9) · `latpeed.py` (b96f8483) · `pdfgen.py` (f60982ff) · `www-index.html` (a03f802e) · `pages-repo-index.html` (a03f802e)
- (참고: 지금 서버의 `/opt/paljagyeol/backups/` 에는 pre-days-hotfix-20261226 등 이전 백업 폴더만 있고 pre-v22 폴더는 아직 없음)

### 배포 순서 (지시 후 · 약 3분)
1. `md5sum` 으로 라이브 4파일이 위 표와 같은지 확인
2. `mkdir -p /var/backups/paljagyeol/pre-v22-20261227 && chmod 700 …` → 4파일 `cp -p` → `sha256sum … > SHA256SUMS`
3. sftp 업로드 → `dst + ".v22.tmp"` → `chown --reference` · `chmod --reference` → `mv -f` (topic_maker · latpeed · pdfgen 3개만; index.html 은 md5 동일이라 생략)
4. `python3 -m py_compile checkout/latpeed.py checkout/pdfgen.py` → `systemctl restart paljagyeol-checkout` → `sleep 3` → `is-active` → `/healthz` 200 · `md5sum` 3파일 = v22 값 확인
5. 배포 시각: Claude 지시대로 결제 손님이 적은 시간대(새벽) · 형준님 승인 후. 배포 직후 /healthz 200 · 3파일 md5 = v22 값 확인 · 1건 주문으로 PDF가 v22(예: 인연 35쪽 「이유예요」)인지 확인

### 롤백 (원클릭 · 초안 `rollback_v22.sh` 첨부 — 실행 안 함)
```sh
B=/var/backups/paljagyeol/pre-v22-20261227; SC=/opt/paljagyeol/checkout-server
cp -p $B/topic_maker_v2.html /opt/paljagyeol/topic_maker_v2.html
cp -p $B/latpeed.py $SC/checkout/latpeed.py
cp -p $B/pdfgen.py $SC/checkout/pdfgen.py
cp -p $B/www-index.html /var/www/paljagyeol/index.html
cp -p $B/pages-repo-index.html /opt/paljagyeol/pages-repo/index.html
systemctl restart paljagyeol-checkout; sleep 3; systemctl is-active paljagyeol-checkout
# 기대 md5: topic_maker f9339de9 · latpeed b96f8483 · pdfgen f60982ff · index a03f802e
```

## 7. 파일 (`qa/v22_final/`)
- 문서: `REPORT.md` · `v21_vs_v22.diff` · `low_js_result.txt` · `results_500.md` · `results_2books.md`
- PDF: `rep_relation_19800_v22.pdf` (38쪽) · `rep_baby_19800_v22.pdf` (41쪽)
- 확인 자료: `build.json` · `gate_summary.json` · `s23_relation_19800_family_v22.json` · `s23_baby_19800_wait_v22.json` · `*.gate.json` · `rollback_v22.sh` (초안)
- 스크립트: `scripts/build_v22.py` · `fetch_discord_v22.py` · `render_v22.py` · `gate_v22.py` · `dom_run_v22.py` · `make_qa_v22.py` · `post_discord.py` · `fetch_live_v22.py`

## 8. qa 커밋 · Discord · 라이브 상태
- **qa 브랜치**: `c12c334` (본체) — `qa/v22_final/` 푸시 (`ehdxo9512-eng1/paljagyeol` `qa`)
- **Discord `#머니마니머니` (`1583846102665404506`)** 메시지 2개:
  1. `1586476768611663974` (05:12:16 KST) — `[🍌피클]` + 클로드(`<@1583938120553074852>`)·뮤즈(`<@1583851004976308346>`) 멘션 요약 + 문서 6개(REPORT.md · v21_vs_v22.diff · low_js_result.txt · results_500.md · results_2books.md · rollback_v22.sh)
  2. `1586476787888685107` (05:12:21 KST) — 대표 2권 PDF(`rep_relation_19800_v22.pdf` · `rep_baby_19800_v22.pdf`)
- **라이브 무변경**: 05:07:48 · 05:12:39 KST 재확인 모두 index `a03f802e` · topic_maker `f9339de9` · pdfgen `f60982ff` · latpeed `b96f8483` · config `3aa16be5` · app `39418ff9` · `paljagyeol-checkout` active

