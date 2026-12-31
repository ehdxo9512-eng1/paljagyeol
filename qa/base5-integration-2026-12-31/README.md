# base5 「내 사주 기초」 격리 통합 · 500건 스트레스 · 쪽수 전수 표 (2026-12-31)

- 작업: `work/paljagyeol/base5-integration-2026-12-31/` · **라이브 무변경(읽기만)** · 배포 0 · 지출 0원
- 원본 `topic_maker_v2.orig.html` md5 `3e799dc1f5c6841a9f9e732886bec7df` (라이브 `3e799dc1…`) → 통합 격리본 `topic_maker_v2.base5.html` md5 `a4726260b353e01cb9356b74410fa474`
- 입력 `base5.zip`(Discord `1588006483503743197`) `tx.js`·`base.js`(BASE.css 포함) + `mj.js`(확인용) 그대로 통합

## 1. 500건 스트레스 — **500/500 PASS · 실패 0 · PAGE.over 0**
- 5주제×100건(상태 전부·시각 모름 115·4글자 이름 104 포함, 황보민서 고정 회귀 포함) / 각 건 19,800 빌드 → 990 pick → 9,900 trim 한 번에 측정
- 성공 **500/500** · 실패 **0** · `PAGE.over` **0건** · `.dp` 넘침 **0건** · trim `over` **0건** · trim `.dp` 넘침 **0건** · `undefined/NaN` **0건** · `__BASE5_ERR` **0건**
- **힘의 세기 3중 일치(유료 `__DEEP_STR` = 무료 `MJ_chart().str` = 기초 쪽 `BASE5.str`) 500/500** · 책 안 문장 충돌 **0건** (단일 판정과 다른 말 0건)
- 참고: `.pg` 래퍼 `scrollHeight` 차이 21건은 wealth 「돈이 새는 길과 막는 법」 카드 쪽의 **기존** 특성(orig에서도 동일 11쪽 확인, `PAGE.over`·`.dp` 넘침 0) — base5 때문 아님
- 만세력표 `.bg` 클래스가 앱 전역 `.bg{position:absolute;inset:0;…}` 와 충돌(표 행이 쪽 크기로 붕괴) → 통합본에서 표 행 클래스를 **`bgr`** 로 바꿔 수정 · **만세력표 500건 별도 재검증 0건 넘침**(`tb_fit_500.json`)

### 쪽수 목표 100% 일치
| 상품 | 전 → 후 | 실측 |
|---|---|---|
| 990원 | 8 → **11쪽** (표지→㉮㉯㉰→한판…, ㉱ 없음) | 482건 11쪽 · 18건 10쪽(임신 중, 원래 7→10) · 불일치 0 |
| 9,900원 | 연애 33→**37**·일 31→**35**·재물 38→**42**·인연 32→**36** | 500/500 일치 · 임신: 기다림 37/36 · 임신중 21/20 |
| 19,800원 | +5쪽, ㉲ 포함 | 연애 45~46 · 일 46 · 재물 48~50 · 인연 43 · 임신 기다림 45~46/임신중 29~30 · 전건 base 5쪽 |
- 9,900 trim 후 `base-se` 0건 · `base-me/gy/el/tb` 전건 유지 · 목차 기초 4줄 자동 · 쪽번호 `N / M` 전건 자동

## 2. `r.str` 통일 (유료 DEEP.read → 무료 MJ_strengthIdx)
- 유료 `DEEP.read().str` 을 `MJ_strengthIdx`(무료 `MJ_chart().str` 과 같은 가중: 월지 숨은 글자 2.5배·[.3,.5,1])로 통일. `MJ_strength` 에 `whyShort` 추가(기초 쪽 문장).
- **통일 전 500건**: 강 172 · 중 122 · 약 206 (34.4% / 24.4% / 41.2%)
- **통일 후 500건**: 강 133 · 중 192 · 약 175 (26.6% / 38.4% / 35.0%)
- 바뀐 사람 **123/500 (24.6%)**: 강→중 48 · 약→중 48 · 중→약 18 · 중→강 8 · 약→강 1
- **경계 사례**: ① id 2 연애(시각모름·누리) 옛 53.33%%→강 / MJ 54.95%%→**중** ② id 108 일(서민서) 옛 31.58%%→약 / MJ 40.08%%→**중** ③ id 361 인연(함지호) 옛 52.63%%→강 / MJ 54.88%%→**중** — 500건 스트레스에서 세 건 모두 책 문장 판정 = 중 단일(충돌 0)
- **본문에서 바뀐 문장(예: id 2 강→중)**: 「내 사주 한 판」 lead 「깊이 생각하느라 늦는 사랑이에요」→「조용히 헤아리는 사랑이에요」 / 「사랑할 때의 나」 근거 「나를 받쳐 주는 힘이 센 편이에요」→「…알맞은 편이에요」 + 본문 「…힘까지 세서 이 모습이 더 짙어요…」→「힘이 한쪽으로 치우치지 않아서…」 / 「첫 번째 고민」 「…센 편이에요」→「…고른 편이에요」 + 「나를 받치는 힘이 세서 정하면 밀고 가요…」→「기운이 한쪽으로 기울지 않아…」 / 목차에 기초 4~5줄 추가. (유료 본문의 r.str 분기 문장 전체가 대상 — 5주제 21개 강/중/약 문장 세트)
- `sentence_diff_norm.json`: id 2·64 실제 문장 diff / `str_dist_500.json`: 500건 전후 분포·전이·경계값

## 3. 기존 구매자 재열람 구조 (읽기 전용 확인)
- `/opt/paljagyeol/checkout-server/checkout/app.py` `report_screen()`(1576행): `data = json.loads(o["screen_json"])` → `pdfgen.apply_live_screen_hold(data)`(버튼 hold만 교체) → `render_template("screen.html", screen=data…)`.
- **확정: 주문 때 저장한 `screen_json`(HTML)을 그대로 열람 — `topic_maker_v2.html` 로 다시 만들지 않는다.** 기존 990 구매자는 8쪽 그대로, 새 구매자만 base5 11쪽.

## 4. 쪽수·「쪽」 문구 전수 표
- `page_count_and_copy_table.md` 참조 (config·pdfgen·library_api·index PCNT/lk-cnt·스마트스토어·크몽·블로그/인스타/카톡 교체 전→후)
- 요지: config `PDF_PAGES_LABEL` 31~38→**35~42** / 38~43→**43~50**, index `PCNT` 5주제 +4/+5, `lk-cnt` 8→11(문맥 확인), `library_api.py` 표 +4/+5, `pdfgen SCREEN_PAGES_9900` +4. 라이브는 무변경.

## 5. 캡처 (390×693 CSS · 780×1386 PNG)
- `shots/990_love_01~11.png` (990 연애 11쪽 전부) · `shots/9900_love_01~06.png` (9,900 앞 표지~6쪽) · `shots/19800_hwangbo_01~07.png` (19,800 황보민서 표지~기초5) · `shots/tb_unknown_06.png` (시각 모름 만세력표) · `shots/19800_unknown_01.png`

## 6. 파일
- `topic_maker_v2.base5.html` (통합 격리본) · `topic_maker_v2.orig.html` · 스크립트 `build_base5.py`·`stress_worker.py`·`stress_reuse.py`·`str_dist.py`·`sentence_diff.py`·`capture.py`·`tb_fit_500.py`
- 증적: `stress_500_summary.json` · `str_dist_500.json` · `sentence_diff_norm.json` · `tb_fit_500.json` · `page_count_and_copy_table.md` · `capture_log.json`
