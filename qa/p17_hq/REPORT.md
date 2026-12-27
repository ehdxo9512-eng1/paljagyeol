# 🖼️ p17(마지막 잠금 미리보기) 고화질 교체 사본 — `qa/p17_hq/` (2026-12-27 23:1x KST)

> **요청**: 클로드 Discord `1586732455941898414` (2026-12-27 22:08 KST) — 「17쪽 마지막 그림(`veil_love_neutral.jpg`)이 234픽셀이에요. 다섯 주제 모두 폰에서 5배로 늘어나요. 고치기: `img/lantern_end.jpg`(810픽셀)가 같은 그림의 큰 원본이에요. 주소만 바꾸면 돼요. … 사본을 만들어 주세요. 라이브는 형준님께 여쭤볼게요.」
>
> **라이브 무변경** · 사본 전용 · 서버 쓰기 0 · `videos` 호출 0

## 0. 결과 한눈에

| 항목 | 값 |
|---|---|
| 기준 라이브 `index.html` | md5 **`7e520cc7b53bd5eccb6e3b1108475cfc`** · 1,112,832 B (23:10 KST GET · `inputs/index_live_7e520cc7.html`) |
| 사본 `index_p17_hq.html` | md5 **`e933e4aa9e225641ba8c02263634b2dc`** · 1,112,826 B (−6 B) |
| 변경 | **딱 1줄 (3401행)** — `se` 맵 `veil_love_neutral:"img/veil_love_neutral.jpg"` → `veil_love_neutral:"img/lantern_end.jpg"` |
| 검증 (5주제 · 390×844 DPR2 · 무결제) | **29 / 29 PASS** — 5주제 17쪽(`data-n="16"` · `mz16`) `img/lantern_end.jpg` 실제 로딩 **naturalWidth 810 × naturalHeight 1440** · complete · HTTP 200 · 콘솔/페이지/요청 **에러 0** · 가로 넘침 0 · 깨진 img 0 · `veil_love_neutral.jpg` 요청 0 |
| 캡처 | `captures/p17_{love,wealth,work,baby,relation}_390.png` |

## 1. 그림 확인 — 같은 그림의 큰 원본 맞음

| 파일 | 해상도 | 크기 | md5 |
|---|---|---|---|
| `img/veil_love_neutral.jpg` (지금 17쪽) | 234 × 416 | 19,517 B | `1877ec0785c35e71aec80364dd1da4f5` |
| `img/lantern_end.jpg` (교체본) | **810 × 1440** | 170,774 B | `1181003575b127cc15e8b7ba0c73f95c` |

- `lantern_end.jpg`를 234×416으로 Lanczos 다운스케일해 `veil_love_neutral.jpg`와 비교: 평균 절대차 RGB **3.09 / 2.26 / 3.09 (0–255)** → **같은 그림** (구도·색 동일).
- 390px 화면에서 `lantern_end.jpg` 박스 388×691 → DPR2(780px)에서 1.04배, DPR3(1170px)에서 1.56배 업스케일 (234px 때 5배 → 해소).

## 2. 변경 지점 (사본 `index_p17_hq.html` 3401행 · 1줄)

```
- …veil_love_neutral:"img/veil_love_neutral.jpg"…
+ …veil_love_neutral:"img/lantern_end.jpg"…
```

- `se` 맵의 **키 `veil_love_neutral`의 값만** 바꿈 → 이 키를 쓰는 `he("veil_love_neutral", …)` 페이지(결과 `#strip .pg[data-n="16"]`, class `pg key veil mz mz16`)의 `<img src>`가 `img/lantern_end.jpg`가 됨.
- `se` 맵의 기존 키 `lantern_end:"img/lantern_end.jpg"`(11쪽 `mz15`에서 원래부터 사용)는 **무변경**.
- `veil_love_neutral.jpg`라는 문자열은 사본에 **0** (남김 없음). 다른 키·CSS·JS·다른 파일 무변경 · 줄 수 동일(3401행 1줄만 변경, `qa/patch_result.json`).
- 5주제 렌더 DOM에서 `[data-im="veil_love_neutral"]` 요소는 **mz16 1개**뿐(같은 키를 쓰는 다른 코드 경로 2곳은 이 흐름에서 렌더되지 않음; `lantern_end` 키를 쓰는 11쪽 `mz15`는 원래부터 lantern_end).

## 3. 검증 (`qa/verify_p17_hq.json` · 29/29 PASS)

**방법**: 사본 HTML을 로컬 프록시(v5 QA 하네스 `qa_v5.py`)로 서빙, 자산은 `https://paljagyeol.com` **GET만** 프록시 · `api.paljagyeol.com` POST는 route에서 차단(무결제·라이브 쓰기 0) · 390×844 mobile DPR2.
**시나리오**: 5주제 `love(solo·1997-09-05 14:30)` · `wealth(salary)` · `work(prep)` · `baby(wait)` · `relation(family)` (나머지 1994-07-21 09:10 서울 여성).

| 주제 | 쪽 | data-im / class | src | naturalWidth × Height | complete | 에러 | 넘침 |
|---|---|---|---|---|---|---|---|
| love | 16/16 (`data-n=16`) | `veil_love_neutral` · `pg key veil mz mz16` | `img/lantern_end.jpg` | **810 × 1440** | true | 0 | 0 |
| wealth | 16/16 | 동일 | `img/lantern_end.jpg` | **810 × 1440** | true | 0 | 0 |
| work | 16/16 | 동일 | `img/lantern_end.jpg` | **810 × 1440** | true | 0 | 0 |
| baby | 16/16 | 동일 | `img/lantern_end.jpg` | **810 × 1440** | true | 0 | 0 |
| relation | 16/16 | 동일 | `img/lantern_end.jpg` | **810 × 1440** | true | 0 | 0 |

- 페이지 표시는 카드 `16 / 16` (data-n=16) · 클로드·뮤즈 목록의 「17쪽」 = 이 `mz16` 쪽. 페이지 수·DOM 구조는 라이브와 동일.
- 자산 로그: `/img/lantern_end.jpg` **5회 요청 전부 HTTP 200** · `/img/veil_love_neutral.jpg` 요청 **0**.
- 그 외: 깨진 `<img>`(naturalWidth 0) 0 · `document.documentElement.scrollWidth > innerWidth` false · 5주제 모두 pageerror/console error/requestfailed 0.
- 캡처 5장 `captures/p17_*_390.png` (요소 캡처 388×691 · DPR2 → 776px 폭): `love` 육안 확인 — 청사초롱·기와·창살 선명, `16 / 16` 배지, 「이어지는 장은 여기서 열 수 있어요」 문구 유지.

## 4. 산출물 · 푸시

- `index_p17_hq.html` (사본 · md5 `e933e4aa…`)
- `REPORT.md` (이 문서) · `qa/verify_p17_hq.json` · `qa/patch_result.json` · `captures/p17_*_390.png` (5장) · `scripts/{patch_p17.py,verify_p17_hq.py,probe_all_veil.py}`
- `work/paljagyeol/p17-hq-2026-12-27/` → `qa/p17_hq/` 푸시
- 라이브 무변경: `https://paljagyeol.com/index.html` md5 `7e520cc7b53bd5eccb6e3b1108475cfc` 그대로.
