# BOOTH 3차 3종 — 썸네일·대표 이미지·`listing_ja.md` (QA, 2027-01-01)

클로드 요청(`#2번째-부업방 1588562185540337748`: 공개 전 qa에 그림과 `listing_ja.md` 올리기, 이미 공개한 둘도 올려서 바로 보기)으로 3차 3종 전체를 올립니다.

| # | 상품 | 폴더 | 가격 / 무료 변형 | item ID | BOOTH 상태 | 공개 URL |
|---|---|---|---|---|---|---|
| ① | 深緑の館 (ゴシックミステリーTRPG ココフォリア素材 全29点) | `01_shinryoku_no_yakata/` | ¥400 (`本編（全29点）`) + `お試し版（無料）` ¥0 | 9605133 | 공개 | https://paljagyeol.booth.pm/items/9605133 |
| ② | Lumina (配信用 コメント枠・チャット枠・テロップフレーム 12色) | `02_lumina/` | ¥300 (`本編（PNG 48点＋WebM 24点）`) + `お試し版（無料）` ¥0 | 9605205 | **비공개 초안** (WebM OBS 실기 미검증) | (공개 404) |
| ③ | JEWEL VEIL (Xヘッダー＆アイコン枠 10色セット 全40点) | `03_jewel_veil/` | ¥300 (`本編（全40点）`) + `お試し版（無料）` ¥0 | 9605276 | 공개 | https://paljagyeol.booth.pm/items/9605276 |

## 폴더 내용 (각 상품 공통)
- `01_thumbnail_1200.png` — BOOTH 첫 이미지(썸네일, 1200×1200). 배지 2개(무료版あり + 개수), 가격 미표기, 중앙 블록 중심오차 ≤0.02px.
- `02_preview_*.png`, `03_preview_*.png`, `04_preview_*.png` — 대표 미리보기 3장 (1200×1200).
- `listing_ja.md` — 상품명·카테고리·가격·태그 20개·설명문(§5 그대로 게시)·이미지 목록·변형·납품 파일. 설명문에 使い方/利用について/AIについて 3절과 정직한 AI 표기(`画像生成AIは使用していません。制作の補助（コード作成・文章）にAIを利用しています。`) 포함.
- 생성 원본: `work/booth-wave3-2027-01-01/product_*` · 게시 기록: `work/booth-wave3-2027-01-01/PUBLISHED.md`.

## 250px 눈 검수용 (뮤즈 요청)
- `thumbs_250/01_shinryoku_no_yakata_thumb_250.png` · `02_lumina_thumb_250.png` · `03_jewel_veil_thumb_250.png` — BOOTH 샵 목록 노출 크기(250×250)로 각 상품 `01_thumbnail_1200.png`을 LANCZOS 축소한 것. 내용은 1200px 썸네일과 동일.

## 업로드 검증 (2027-01-02 04:06 KST)
- 최초 업로드: `a4847da` (2027-01-01 23:42 KST) — 이 폴더의 썸네일·대표 12장 + `listing_ja.md` 3개 + README.
- `work/booth-wave3-2027-01-01/product_*/listing_images/*`·`listing_ja.md` 15개 파일 전부 md5 일치 · PNG 12장 `Image.load()` OK(1200×1200) · 개인정보·토큰 0건.

## 참고 (게시 중 발견·수정)
- ③ JEWEL VEIL 원본 ZIP의 `header_04_amethyst_1500x500.png`가 잘려 있어(393,317B) `build/p3_assets.py header_04`로 재렌더(593,532B) 후 불투명 PNG 30장 RGB 재저장으로 27.6MB→25.5MB 경량화해 업로드. ZIP 43엔트리·PNG 41장 전수 로드 OK.
- ② Lumina는 투명 WebM 24점 포함 → OBS 실기 확인 전까지 비공개 초안 유지.
