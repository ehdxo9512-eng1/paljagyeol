# 글씨체 3종 비교 — 재물 19,800원 43쪽 (2026-12-25)

같은 쪽(재물 19,800원 43쪽 · 김서준 1965-07-28 15:40 호치민 남 · 내 질문 1 "로또 당첨될까요")을 글씨체 3종으로 로컬 렌더한 견본.
라이브 `/opt/paljagyeol/*` · `index.html` · `orders` · `ALLOW_HIGH_TIER_AUTOSEND_TOPICS` **무변경**(읽기 전용 + 로컬 렌더만).

## 파일
| 파일 | 내용 |
|---|---|
| `font_compare_wealth_p43_3ways.png` | 3종 나란히 비교 이미지 1장 (1254×935, 각 390px 폭) |
| `wealth_p43_v1_maruburi_gowundodum_390.png` / `_orig.png` | ① 제목 마루 부리 + 본문 고운돋움 (390px 폭 / 원본 3배 879×1560) |
| `wealth_p43_v2_gowunbatang_nanumsquareround_390.png` / `_orig.png` | ② 제목 고운바탕 + 본문 나눔스퀘어라운드 |
| `wealth_p43_v3_current_390.png` / `_orig.png` | ③ 지금 것 (Noto Serif CJK KR + Noto Sans CJK KR) |

## 라이선스 확인 (공식 출처)
| 글꼴 | 라이선스 | 저작권 / 예약 글꼴명 | 공식 출처 |
|---|---|---|---|
| 마루 부리 (MaruBuri) | **SIL OFL 1.1** | © 2010 NAVER Corp. (예약 글꼴명 `MaruBuri` 등) | 네이버 나눔글꼴 라이선스 안내 https://help.naver.com/service/30016/contents/18088 · 배포 https://hangeul.naver.com/font (zip: `hangeul.pstatic.net/0/hangeul/2022/zip_v2/maruburi.zip`) |
| 고운돋움 (Gowun Dodum) | **SIL OFL 1.1** | © 2021 The Gowun Dodum Project Authors (github.com/yangheeryu/Gowun-Dodum) | Google Fonts `ofl/gowundodum/OFL.txt` https://github.com/google/fonts/tree/main/ofl/gowundodum |
| 고운바탕 (Gowun Batang) | **SIL OFL 1.1** | © 2021 The Gowun Batang Project Authors (github.com/yangheeryu/Gowun-Batang) | Google Fonts `ofl/gowunbatang/OFL.txt` https://github.com/google/fonts/tree/main/ofl/gowunbatang |
| 나눔스퀘어라운드 (NanumSquareRound) | **SIL OFL 1.1** | © 2010 NAVER Corp. (예약 글꼴명 `NanumSquareRound`) | 같은 네이버 라이선스 안내 https://help.naver.com/service/30016/contents/18088 · 배포 https://hangeul.naver.com/font (zip: `hangeul.naver.com/hangeul_static/webfont/zips/nanum-square-round.zip`) |
| (참고) 현재: Noto Serif/Sans CJK KR | SIL OFL 1.1 | © Google / Adobe | Google Noto |

### PDF 상업 임베딩 — 허용 (4종 모두 OFL 1.1)
- OFL 1.1 전문: *"The OFL allows the licensed fonts to be used, studied, modified and redistributed freely as long as they are not sold by themselves. The fonts, including any derivative works, can be bundled, **embedded**, redistributed and/or sold with any software provided that any reserved names are not used by derivative works."*
- *"The requirement for fonts to remain under this license does not apply to any document created using the fonts or their derivatives."* → 이 글꼴로 만든 PDF(유료 판매 포함)에는 라이선스 전파 조건이 붙지 않음. 조건은 **글꼴 파일 자체를 따로 팔지 않기**, 수정본에 예약 글꼴명 쓰지 않기(우리는 원본 파일을 그대로 임베딩만 함).
- 네이버 안내 문구: "개인 및 기업 사용자를 포함한 모든 사용자에게 무료로 제공되며 글꼴 자체를 유료로 판매하는 것을 제외한 상업적인 사용이 가능합니다." · "라이선스 전문을 포함하기 어려울 경우 출처 표기를 권장합니다." · "네이버 글꼴을 사용한 인쇄물, 광고물(온라인 포함)의 이미지는 나눔글꼴 프로모션을 위해 활용될 수 있습니다(원치 않으면 요청 시 제외)."
- 결론: 4종 모두 무료 · 상업 이용 · PDF 임베딩·판매 가능. 유료 대가 없음.

## 렌더 방법
- 기준: 라이브 `topic_maker_v2.html` `536e18d2`(10:51, rv30 open-rel-love-fixbcd) 사본. 로컬 사본 CSS의 글꼴 이름만 3종으로 치환(`FC Title`/`FC Body` → `@font-face` 로컬 TTF), 서버 `pdfgen` `fe5de88a` 로 playwright 렌더.
- 3종 모두 **47쪽**, 오류 0, 43쪽 글자 동일. PDF md5: v1 `15d83bdf…` · v2 `cc442b80…` · v3 `f98beb03…`.
- ①은 고운돋움이 한 굵기(Regular)뿐이라 굵게는 합성(faux bold). ①은 글자가 넓어 자동 맞춤으로 43쪽 본문이 12.0→11.1px, 작은 이름 11.2→10.4px로 조금 작아짐. ②는 ③과 같은 크기.
- 한자(官·先 등)와 일부 기호는 새 글꼴에 없어 기존 Noto/대체 글꼴로 넘어감(정상).
