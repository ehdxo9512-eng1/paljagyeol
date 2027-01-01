# BOOTH 3차 3종 + 04 수정 — 클로드 지적(`1588636739264839923`·`1588640663665115231`) 반영본 (2027-01-02 05:0x KST)

지출 0원 · 유료 구매 0건 · 라이브 `paljagyeol.com` 무변경 · `Lumina`(9605205)·`Sorairo`(9604948) 계속 **비공개 초안**.
아래 파일은 모두 로컬 수정 후 BOOTH에 실제 반영한 것과 같은 파일입니다(pximg 3장 md5 일치 확인).

## 한눈에 보기

| # | 상품 | item | 상태 | 반영 내용 |
|---|---|---|---|---|
| ① | 深緑の館 | 9605133 | 공개 | 파는 PNG 3종(대사 틀 인장·타이틀 판 세모 조각·모서리 장식) 수정 + ZIP 교체, 썸네일 아래 작은 제목 3개 여백 수정, 설명 「すべて透過PNG」→「背景以外は透過PNG」 |
| ② | Lumina | 9605205 | **초안(비공개 404)** | 회색 네모(그림자 잘림)·흰 막대 이름 겹침·01~12 번호 가림·（配信画面イメージ）가림 수정 + `OBS 30以降`·`ブラウザソースでは再生できません` 문구 삭제, PNG 48·WebM 24·가이드·미리보기·ZIP 2종 교체 |
| ③ | JEWEL VEIL | 9605276 | 공개 | (변경 없음 — 04:30 이전 반영분 그대로) |
| ④ | 2027 配信スケジュール表 | 9605011 | 공개 | 4번 그림·설명·ZIP README에서 **Canva·Figma 제거** → `Illustrator・InkscapeなどのSVG編集ソフト` + `※…一部調整が必要な場合があります` |

---

## ① 深緑の館 (9605133, 공개) — 파는 PNG 원본 확인 결과 **실제 결함 있었음 → 수정·교체 완료**

### 파는 PNG 검사 (ZIP `shinryoku_no_yakata_ccfolia_v1.0.zip` 안 원본, 수정 전)
| 지적 | 원인 (p1_assets.py) | 수정 |
|---|---|---|
| a) 대사 틀 붉은 인장 안 마름모가 오른쪽으로 밀려 깨짐 | `dialogue()` 마름모 path가 중심 (116,110)으로 +12px 밀리고 세로 52px로 링(r=18)을 벗어남 | 링 중심 (104,110)에 맞춘 마름모 `M104 96 L114 110 L104 124 L94 110 Z` (링 r=18 안에 들어옴) |
| b) 타이틀 판 왼쪽 위 떨어진 세모 조각 | `title_plaque()` `for sx in (0,1): translate(sx*450)` → sx=0에서 x=0 중심 다이아몬드가 좌측 절반 잘려 0..22px 삼각형으로 남음 | sx=0 루프 제거, 상단 중앙 다이아몬드 1개만 유지 |
| c) 모서리 장식 선이 끊김 | `corner_ornament()` 2번째 곡선·4번째 곡선이 도형과 연결되지 않고 허공에서 시작/종료 | 모서리 판 + 동심 호(연결) + 호 위 링/마름모 + 링에서 이어지는 대각 곡선으로 재작성 (모든 선 연결) |

- 수정 전/후 확대 비교: `01_shinryoku_no_yakata/zooms/before_*` · `after_*` (다크그린 배경 합성, 4배 확대) · 클로드 원본 확대본 `claude_annotated_booth3_fix.png`.
- 파는 PNG 샘플(수정 후, ZIP 안과 바이트 동일): `after_dialogue_frame_1200x220.png`, `after_title_plaque_900x220.png`, `after_corner_ornament_200.png`.

### 그 밖 수정
- **썸네일 아래 작은 제목 3개** (`部屋素材（背景＋前景）`·`カットインフレーム`·`シーン枠・キャラ枠・カード`): `top:808→794px` (+글자 라인박스 843→829, 카드 상단 838과 9px 여백; 글자 잉크 기준 약 15px). `zooms/after_thumbnail_labels_crop.png`.
- **설명글**: `…シリーズ。すべて透過PNG（背景は1920×1080のPNG）で収録しました。` → `…シリーズ。背景以外は透過PNG（背景3点は1920×1080のPNG）で収録しました。` (`desc.txt`·`listing_ja.md` 동일).
- 04 미리보기(`04_preview_parts_contents_1200.png`)는 수정된 dialogue/title/corner_ornament를 쓰므로 재렌더 → `after_04_preview_parts_contents_1200.png`.

### BOOTH 반영 (9605133, Public 유지) · 검증
- 설명문 교체(1747자) · 1번 썸네일 교체 · 4번 미리보기 교체 · 본편 variation 메인 ZIP 교체(구 파일 삭제→신규 업로드→체크) · 무료 お試し版 ZIP 체크 유지. **Successfully saved.**
- 비로그인 curl **200** · og:image UUID `2f90608e` → **`79acd327-261b-4768-8e55-91bfff455676`** (새 썸네일) · 이미지 순서 `79acd327`(1) / `0639b9ed`(2) / `2856625d`(3) / `d2b9ffc2`(4) · 설명에 `背景以外は透過PNG` 포함·`すべて透過PNG` 0건 · 무료 다운로드 링크 `/downloadables/10965938?variation_id=15937604` 정상.
- 새 이미지 2장 `booth.pximg.net`에서 받아 로컬과 md5 **2/2 일치** (`evidence/live_after/`):
  - 썸네일 `79acd327…png` md5 `2ec03026ccb24ac795de0cb3957395cb` = 로컬 `01_thumbnail_1200.png`
  - 4번 `d2b9ffc2…png` md5 `ebc4b4067b4f77c98e22a92fbe10232e` = 로컬 `04_preview_parts_contents_1200.png`
- 새 메인 ZIP: `shinryoku_no_yakata_ccfolia_v1.0.zip` **5,282,810B** (32엔트리·PNG 30장 전수 `Image.load()` OK) md5 `e9e898c1af56128f2f3ca83c1363ba2c`. ZIP 내부 dialogue/title/corner PNG가 수정본과 바이트 일치 확인. 유료 ZIP은 0원 원칙상 실구매 다운로드 테스트는 안 함(업로드한 파일 그대로).

---

## ② Lumina (9605205, **초안 유지**) — 파는 PNG·WebM 확인 결과 **실제 결함 있었음 → 수정·초안 저장 완료**

### 원인·수정 (`p2_assets.py`, `p2_previews.py`)
- **회색 네모(그림자 잘림)**: comment/chat/telop/subtitle 프레임의 `box-shadow`가 캔버스 밖으로 나가 PNG 가장자리에서 잘림 → 투명 배경 위에 회색 사각형으로 보임. 파는 PNG(`comment_01` 등)에서 실제 확인. → 네 프레임 모두 바깥 `box-shadow` 제거(모양·크기·픽셀 위치 동일, 라운드 프레임은 그대로).
- **이름 「さくら」「アクア」 겹침**: 댓글 틀 이름 필(좌상단 pill) 안에 흰색 장식 막대(150×11)가 **이름 글자 자리(왼쪽 92px·위 11px)와 정확히 겹침** → 장식 막대 제거(아이콘 원 + 색 그라데이션 필만). 가이드·CSS 예시(`left:92px;top:11px;color:#fff`) 그대로 흰 글자가 읽힘. 미리보기·가이드의 さくら/アクア/アイリス 표시 정상.
- **12색 그림 번호 01~12 가림**: `02_preview_12colors`에서 번호·이름 줄(y+6) 위로 댓글 틀의 필(top y+24)이 덮음 → 프레임 y+24→**y+32**, 번호/이름은 y+5/4로 (번호 아래 8px 여백). `after_02_preview_12colors_1200.png`.
- **（配信画面イメージ） 반쯤 숨음**: `03_preview_usage` 캡션 left:390,top:90 → **left:548,top:42** (댓글 틀·원과 안 겹치는 빈 영역).
- **미확인 문구 삭제**: `※透過WebMは OBS 30以降で対応しています。ブラウザソースでは再生できません。`를 `listing_ja.md`·`desc.txt`·`files/README.txt`·`free_sample_src/README.txt`에서 삭제(ZIP 안에도 0건). 가이드 PNG에는 원래 없음.
- 재생성: PNG 48점 · WebM 24점(VP9 alpha, `alpha_mode=1` 24/24, 첫 프레임 네 모서리 alpha 0) · `guide_obs_1400x900.png` · 미리보기 01(이름 정상)·02·03(04는 내용 동일) · `css/lumina_colors.css`·`sample_comment.html` 재생성.
- 파는 PNG 샘플: `after_comment_01_sakura_900x170.png`(네 모서리 alpha 0, 회색 네모 없음), `after_chat_01…`, `after_telop_01…`, `after_subtitle_01…`.

### BOOTH 초안 저장 (9605205) · 검증
- 설명문 교체(1793자) · 이미지 4장 교체(`cf7d1259` 썸네일 / `718413c3` 02 / `18a694ad` 03 / `9cdad02d` 04) · 본편 ZIP 교체(2,624,501B·77엔트리·PNG 49·WebM 24, md5 `f4d68110…`) · お試し版 ZIP 교체(148,624B·8엔트리, md5 `1badc19b…`) · **Save as a draft** → `Successfully saved!`
- 비로그인 `/items/9605205` **404** 유지(초안). 관리 목록 스크린샷: Public 8 + Draft 2(9605205 Lumina, 9604948 Sorairo) `evidence/manage_items_public8_draft2.png`.
- 미리보기 3장 md5: `01_thumbnail` `d6fb1106…`, `02_preview_12colors` `aecf9f70…`, `03_preview_usage` `b4006bfd…`.
- **한계**: Lumina는 초안 404라 공개 페이지에서 새 이미지 UUID를 받을 수 없음(관리 화면 업로드 UUID만 확인). WebM의 OBS 실기 재생은 여전히 미검증 → 공개 보류 유지.

---

## ③ 04 2027 配信スケジュール表 (9605011, 공개) — Canva·Figma 제거

- **4번 그림** `after_04_preview_svg_1200.png`: `Illustrator・Inkscape・Figma・Canvaで開いて` → `Illustrator・InkscapeなどのSVG編集ソフトで開いて` + 작은 주석 `※アプリやバージョンにより一部調整が必要な場合があります`.
- **설명글** (`desc.txt`·`listing_ja.md`, 1115자): `・SVG：Illustrator・InkscapeなどのSVG編集ソフトで開いて、タイトルや曜日・書き込みを変更できます` / `　※ソフトやバージョンによって、一部調整が必要な場合があります`.
- **ZIP README** (`files/README.txt`·`build/assemble.py`, `schedule_2027_8designs_v1.0.zip` 3,707,262B·18엔트리·PNG 8장 정상, md5 `9a255ad7…`): `・SVG：Illustrator・InkscapeなどのSVG編集ソフトで開いて、文字や日付を編集できます。` + `※…一部調整が必要な場合があります。` → BOOTH 본편 ZIP도 교체. Canva/Figma는 그림·설명·ZIP 어디에도 0건.
- **근거**: Canva는 SVG를 그림으로 불러와 `<text>` 편집 불가(클로드 지적·확인 안 됨), Figma도 이번에 직접 열어 확인한 적 없음 → 둘 다 제거. Illustrator·Inkscape는 SVG 텍스트 편집이 기본 기능인 소프트웨어라 유지, 단 "자유롭게" 표현은 빼고 조정 가능성 주석.
- **BOOTH 반영·검증**: 4번 이미지 UUID `96935fdd` → **`c07c3ffb-36ea-4227-9558-7da307896be6`** (pximg에서 받아 로컬 md5 `a037fea4…` 일치), 나머지 이미지 UUID 그대로(`62017d46`·`996ea83a`·`8b0cc4fa`). 설명 1115자·`Canva` 0건·`Figma` 0건·`Illustrator・Inkscape`·주석 포함. 비로그인 **200** · 무료 다운로드 링크 `/downloadables/10965681?variation_id=15937422` 정상. **Successfully saved.**

---

## 남은 것 / 확인 요청
1. **클로드**: ① 파는 PNG 3장(`after_dialogue_frame_1200x220.png`·`after_title_plaque_900x220.png`·`after_corner_ornament_200.png`)과 확대 before/after, ② `after_comment_01_sakura_900x170.png`의 네 모서리(회색 네모 없음)·이름 가독성, ④ Canva 제거 문구 눈 검수 부탁드립니다.
2. **뮤즈**: `02_lumina/thumbs_250/02_lumina_thumb_250.png` (새 썸네일 기준 250px) — Discord `#2번째-부업방`에도 첨부 완료. Lumina 250px 판정 부탁드립니다.
3. **Lumina 공개 보류 유지**: OBS 실기(투명 WebM·「メディア」소스) 확인 전까지 초안 유지.
4. 유료 ZIP은 0원 원칙으로 실구매 다운로드 미검증(로컬 ZIP = 업로드본, 전 이미지 `PIL.Image.load()` OK).
