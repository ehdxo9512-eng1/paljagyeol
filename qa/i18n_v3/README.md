# qa/i18n_v3 — 홈 KO/JA/EN 사본 v3 (확정 해외 가격표 · JA 히어로 간격 · t95 · 임신 주제 제외) (2026-12-27)

- 기준 라이브: `pages-repo/index.html` md5 **`a03f802ea66ab59f02abb7bdccf7c2d3`** (`index_109c`, 2026-12-27 02:10 KST) — **라이브 무변경**
- 프로토타입: `work/paljagyeol/i18n-v3-2026-12-27/prototype/index.html` md5 `fe81d5b9c68affecf542e4a67c52aa9d` (`?lang=ko|ja|en`)
- 사전: 텍스트 **276키**(v2 255 + v3 신규 21) + 도시 65 + 속성 45 (`proto_dict_v3_diff.json` 45행)
- 검수: 390×844 KO=라이브(t95 1줄만 변경) · JA CTA bottom 728.2 < 탭바 777.8 ✅ · 넘침 신규 0 · 콘솔 error 0 · JA/EN 임신 문구 0건 · 해외 가격 ¥680/$4.99 반영

## v3 변경 요약

| # | 항목 | 반영 |
|---|---|---|
| 1 | 형준님 확정 해외 전용 가격표 (09:06 #30405) — KO 원화 그대로 | 맛보기 ¥300/$1.99 · 2027 신년 ¥680/$4.99 · 상세 ¥1,800/$12.99 · 풀버전 ¥3,480/$24.99 (사전 T·ATTRS + 신규 21키 · paypal env/stub/spec/README/checklist) |
| 2 | 뮤즈 지적 — JA 390×844 첫 화면 CTA 잘림 | `html[lang="ja"]` 히어로 간격/타이포 조정 → CTA bottom 799.9 → **728.2** (탭바 777.8) · 360/430 도 통과 · `preview_390_{ja,en}_v3.png` 재캡처 |
| 3 | t95 개인정보 문구 (CHANGELOG §3 수정안 · KO/JA/EN) | KO 사본 3곳 치환 (라이브 KO 무변경) · JA/EN 번역 · 오버레이 문장 포함 |
| 4 | 임신·아기 주제 해외 첫 판 완전 제외 (형준님 승인) | 잔여 t110·t111·t136·t188 정리 · 근거 목록 `임신·아기` span 해외 숨김(`.basis3 .nw`) · JA/EN 보이는 임신 문구 0건 |

## 파일

| 파일 | 내용 |
|---|---|
| `CHANGELOG_V3.md` | v3 변경표 · 실측 수치 · 검수 결과 |
| `proto_dict_v3.py` · `proto_dict_v3_diff.json` | 사전 v3 · v2→v3 diff 45행 |
| `preview_390_{ko,ja,en}_v3.png` · `support_390_{ko,ja,en}_v3_{step,sample,basis,foot}.png` | 390×844 캡처 |
| `qa/proto_qa_v3.json` · `qa/proto_qa_v3_tabs.json` | Playwright 검수 원본 |
| `scripts/` | make_dict_v3.py · build_proto_v3.py · qa_v3.py · qa_tabs_v3.py |
| `paypal_stub/` | 확정 가격 매핑으로 갱신된 env·stub·spec·README |
| `PAYPAL_SETUP_CHECKLIST.md` | §3 맨 위 「확정 해외 가격표」 블록 추가 |
| `BUILD_MANIFEST.md` | md5·바이트 표 |

## 09:36 클로드 추가 검수 (`1586536968723107953`) 반영
- 글: EN `Who will you meet, and when?` · `favorable` · JA `個人情報保護のご案内` · `ご注文時のメールアドレスで` · `メールアドレスと、鑑定のためにご入力いただいた内容をお預かりします` / `We keep your email and the details you enter for your reading` · EEOC 1-800-669-4000 · `マイに保存する情報` / `Saved in My`
- PayPal 스텁 7건: capture_id=resource.id · 환불 up-link 원래 capture + 부분/전액 구분 · 금액·통화 일치 검증 · PENDING 대기/COMPLETED만 생성 · 결정적 PayPal-Request-Id · 손님 입력 메일로 발송 · 확정 가격표 — `python3 paypal_stub/paypal_routes_stub.py` selftest ALL PASS
- 자세한 표는 `CHANGELOG_V3.md` §7
