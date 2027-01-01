# CHECKLIST — v43 `f34f1044` (90/90 PASS)

## 파일

- [x] `v43.zip` md5 `6766e10a53b843a6ae96ef2c6edcc8be` · 1,948,594B (Discord 1588384938573430878)
- [x] `index.html` md5 **`f34f104402de1f46e3a62a57975ef473`** · 1,224,835B (제출값 일치)
- [x] `img/bkp_*` 24장: WEBP · 12쌍(360×640 / 1000×1778) — love 36·40·43 / wealth 20·41·45 / work 14·17·43 / relation 17·37·40
- [x] 브라우저 `new Image()` 로 24장 전부 로드(390·320) — 실패 0

## 2월 30일 (390·320)

- [x] `#xy=1997`, `#xm=02`, `#xd=30` → `#xd` 값 `""` (비움)
- [x] 안내문 `2월은 28일까지 있어요. 일을 다시 적어 주세요` · `role=status` · 보임 · `aria-invalid=true`
- [x] before(`66bc26a0`): `#xd=3` 잔존 + `2월은 28일까지 있어요` 만 — 30 재입력해도 3 잔존
- [x] v43: `#xd=28` 다시 적으면 안내 hidden·빈 값, 결과 도달

## 태어난 도시 선택 (390·320)

- [x] `#xpcity label.glb` = `태어난 도시 선택` (small.opt 보임)
- [x] `#xbirth .glb small.opt` 보임 4곳 = 시각·이름·도시·인연
- [x] before는 `태어난 도시` (선택 없음)

## 19,800원 견본 (390 love·work·relation / 320 wealth)

- [x] `19,800원 책은 더 깊이 들어가요` 문구
- [x] 주제별 `figure.bk2[data-bk^=bkp_]` 정확히 3쪽 · 라벨·aria `… 크게 보기` 일치
- [x] `img/bkp_{주제}_{쪽}_360.webp` loading=lazy → 스크롤 후 360×640 로드 3/3
- [x] `가상 인물로 만든 실제 책이에요` 문구
- [x] 카드 3쪽 모두 뷰포트 안(320 폭 84.7px) · 문서 가로 넘침 0
- [x] 클릭 → `.samp-lb.pjbk-lb` 라이트박스 · `img/bkp_{주제}_{쪽}_1000.webp` 1000×1778 로드 · 가로 넘침 0 · 닫기 정상
- [x] `pjBkRow('preg')` 는 빈 값 — 임신 주제 견본 없음 유지
- [x] before: `bkp` 0장 · `19,800원 책은` 문구 없음 (9,900원 5쪽만)

## 회귀

- [x] 결과 도달(질문 2단계 → `#result`·`#lock`) 4/4 케이스
- [x] pageerror 0 · JS 콘솔 오류 0 · POST 0 · `/ev` 차단
- [x] 라이브 md5 검수 전후 `66bc26a0…` 동일 (교체 0)
