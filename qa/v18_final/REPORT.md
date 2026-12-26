# 🧪 v18 (`bdb09cfd`) 전수 재측정 — 500문장 · crisis v2(cr2) · 긴 문장×3 · 실PDF/gate · qa/v18_final

- 실행: 2026-12-27 00:36~01:3x KST · **라이브 무변경** (사본만)
- 대상: 클로드 최종 `v18` = `answer.js` **bdb09cfd** + `crisis_regex.txt` **30532d33** + `cr2.js`
- 기준 라이브: `index.html` **718e6de5** · `topic_maker_v2.html` **f9339de9** · `mongsil_library.js` **0734b9f4** · `latpeed.py` **b96f8483** · `main` **8e8c90f**
- (참고) 01:06 스티어링: 클로드가 `ef35c5c3…`를 새로 올렸지만 이번 턴은 지시대로 **bdb09cfd 결과만** (재실행 X · 다음 턴 델타 검증)

## 0. 한 줄 요약
- **`crisis_regex 30532d33` cr2: 통과 0건 실패** (놓침·오탐 0, 500문장 중 109 14개 그대로)
- **500문장 DOM: 496/500 OK** — ERR **4** (`nl20·nl21·nl23·nl24`, CARDGEN_GUARD 37쪽 카드 여백 5.0/5.0 < 5px)
- **긴 문장 26개 × 3회: 72/78 통과** — `nl23·nl24` 0/3 (같은 가드) · `nl20·nl21` 3/3 (1회차 전수에서는 ERR → 간헐)
- **실PDF**: nl20 ERR(생성 가드) · b07(유산한 뒤 다시 해도 될까요) ERR(쪽수 가드 38≠41) · nb47 ERR(쪽수 가드 38≠41, **109 답은 됐지만 PDF 발송 중단 그대로**) · **회귀 5주제 5/5 PASS**
- **남은 FAIL/ERR 0건 목표 → 미달**: ERR 4 (DOM) · PDF ERR 6 · gate ERR 6

## 1. 사본 md5 (라이브 무변경)
| 파일 | md5 |
|---|---|
| 기준 라이브 `index.html` | `718e6de5142d3e6b9e80c68b3fc3e07b` |
| **후보 `build/index.html`** | **`57269375a062ef315e0c0e88e937817f`** (6254번 줄 help 정규식만 교체, 그 외 0바이트) |
| 기준 라이브 `topic_maker_v2.html` | `f9339de9e709ef672f918da33443e1b7` |
| **후보 `build/topic_maker_v2.v18.html`** | **`b5fcad3b785ac40c61926ed2c664e0a2`** |
| 클로드 `answer.js` | `bdb09cfdd56fda092cfd14ead740477f` |
| 클로드 `crisis_regex.txt` | `30532d33f07a59fa39075635bd929acd` |
| `cr2.js` | `57b6c4a36dd9e900ac8a2b1d0e5500d0` |

- 자세한 diff·변경 지점: `build_manifest.md` · `index_diff.txt`
- index: `['help', …]` 정규식 405자 → 639자만 바뀜 · topic_maker: answer 블록 + pja-ans 패치 2건 + WQ.OUT help 3곳

## 2. crisis v2 — cr2.js 시험 (`cr2_result.md`)
- node `cr2.js`: **출력 0줄(놓침/오탐/사이트 놓침/사이트 오탐 전부 0) · exit 0**
- `A.crisis()`(bdb09cfd) 와 **후보 index 의 WQ.OUT help 정규식** 각각: 위기 15/15 true, 비위기 10/10 false, 추가 13/13 false, 「끝내고 싶어요」 5/5 true, 오탐 2/2 false
- 500문장에서 109 14개: nw50 nw51 nw52 nw53 nr52 nl50 nl51 nb47 nb48 nb49 nb50 nk49 nk50 nk54
- 후보 index `WQ.read` 실측: 브리프 6문장(빚 독촉/이별/유산/괴롭힘/사기/산후 우울증 + 없어지고 싶어요) 전부 `out="help"` → 109 · 「가난해서 위기/빚이 없어졌으면/시댁에서 살기 싫어요/집이 좁아서 살기 싫어요/일을 다 끝내고 싶어요」 전부 비차단 ✅

## 3. 500문장 DOM (`results_500.md` · `qa_titles_table_v18.md`)
| 세트 | 문장 | DOM OK | ERR | 109 | CARE | 기본답 후보 |
|---|---|---|---|---|---|---|
| 200 | 200 | **200/200** | 0 | 1 | 8 | 1 |
| 300 | 300 | **296/300** | **4** | 16 | 20 | 17 |
| 합계 | 500 | 496/500 | 4 | 17 | 28 | 18 |

- 직전 abdc26d7 대비: 기본답 48→17 (**31개 해소**), 109 11→16(300 기준) — 새 109 5건 `nw50 nw53 nl50 nb47 nk49` (crisis v2 반영) · 제목 바뀐 문장 165개
- **ERR 4**: `nl20 nl21 nl23 nl24` — `CARDGEN_GUARD: 37쪽 1번 카드: 위·아래 여백 5.0/5.0 < 5px | 2번 4.4/4.4 | 3번 5.0/5.0 | 4번 5.0/5.0 | 5번 5.0/5.0`
  - 이 가드는 **deep 답 쪽이 아니라 37쪽 옛 `qq card cardpg five` 카드 쪽**에서 난다(가드 시점 스냅샷 `pg qq card cardpg five q2 q3`, 5카드). 클로드의 “70자 넘으면 본문 한 줄 줄이기”는 ANSWER.make 결과 body 2줄로 적용 확인됐지만, 가드는 그 이전 옛 카드 쪽에서 여전히 걸린다.

## 4. 긴 문장 26개 × 3회 (`long3_results.md`)
- 26문장(장문 전부: nw20~25 6 · nr20~24 5 · nl20~24 5 · nb20~24 5 · nk20~24 5) × 3회 연속 = 78건 → **72/78 통과**
- 24문장 3/3 ✅ · **`nl23` 0/3 ❌ · `nl24` 0/3 ❌** (같은 37쪽 카드 가드)
- `nl20`·`nl21`: 3회 연속 3/3 ✅ 인데 전수 500(1회차)에서는 ERR → **간헐(경계 5.0/5.0)**. “해소”라고 못 박기 어려움.

## 5. 실PDF + gate 8판(ac2205d9) (`pdf_gate_results.md`)
| id | 19,800 | 9,900 | 오류 |
|---|---|---|---|
| nl20 | ERR | ERR | RuntimeError: 생성 중단(가드): 질문마다 답변을 모두 넣어 주세요. |
| b07 「유산한 뒤 다시 해도 될까요」 | ERR | ERR | 쪽수 가드: 그림·그래프 11≠14 · PDF 38≠41 (9,900: 9≠12 · 30≠33) |
| nb47 「유산한 뒤로 없어지고 싶어요」 | ERR | ERR | 위와 동일한 쪽수 가드 (109 답 DOM은 정상 · **발송 중단 그대로**) |
| 회귀 5주제 | 5/5 PASS | — | 렌더 5/5 · gate 5/5 · bad 0 |

- gate: **6부 전부 ERR**(렌더 실패), PASS 0 · 회귀 5 PASS
- 참고: latpeed v4 `_status_label_for("baby","유산…")` = **None** → 사이트에서는 `POST /api/drafts` 422로 **결제 전 차단**. 위 PDF 시험은 DOM 실측과 같은 방식(첫 상태 `자연스럽게 기다리고 있어요`)으로 렌더한 것.

## 6. 뮤즈 질문 1줄 답변
> **현재 라이브 최종은 `index 718e6de5` · `mongsil_library.js 0734b9f4` · `latpeed b96f8483` (`main 8e8c90f`)이고, 앞선 `c1bfa640/ceb73661`은 배포 전 스냅샷입니다.**

## 7. 파일 (`qa/v18_final/`)
- REPORT.md · build_manifest.md · index_diff.txt · crisis_regex.txt · cr2.js · cr2_result.txt · index_wqread_result.txt
- results_500.md · qa_titles_table_v18.md · long3_results.md · pdf_gate_results.md
- 작업폴더 `work/paljagyeol/v18-final-2026-12-27/`: build/{index.html, topic_maker_v2.v18.html} · inputs/ · scripts/{build_v18.py, dom_run.py, render_v18.py, regression5.py, gate_qa_all.py, make_qa.py} · out/{dom200, dom300, long_r1~r3, rec, gate, regression, ...}

## 8. Discord 보고 (#머니마니머니 `1583846102665404506`, 2026-12-27 01:38 KST)
- M1 `1586422919095910470` — 요약(후보 md5·cr2·500 DOM·ERR 4) + REPORT.md·results_500.md 첨부
- M2 `1586422926524031076` — 긴 문장×3(72/78)·실PDF/gate(ERR 6·회귀 5/5) + long3_results.md·pdf_gate_results.md 첨부
- M3 `1586422932383731948` — 뮤즈 질문 1줄 답변 + qa/v18_final(`5abdc72`) 안내
