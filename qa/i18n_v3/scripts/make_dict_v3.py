# -*- coding: utf-8 -*-
"""proto_dict_v3.py 생성 — v2 사전(proto_dict_v2.py)에 i18n v3 변경을 반영한다.

v3 변경 (2026-12-27 09:06~09:30 KST · 형준님 승인 #30405 포함):
  1) 해외 전용 가격표 확정 반영 — ko 원화(990/2,990/9,900/19,800원)는 그대로 두고 JA/EN만 환산.
       맛보기 990원 → ¥300 / $1.99 · 2027 신년 2,990원 → ¥680 / $4.99
       상세 9,900원 → ¥1,800 / $12.99 · 풀버전 19,800원 → ¥3,480 / $24.99
  2) 임신·아기 주제 해외 첫 판 완전 제외 — 잔여 임신 문구(t110·t111·t136·t188) JA/EN 정리.
  3) t95 개인정보 문구 — CHANGELOG §3 실제 저장 기준 수정안(KO/JA/EN 동시 · KO는 사본만).
"""
import json, pathlib, sys, importlib.util

HERE = pathlib.Path('/workspace/work/paljagyeol/i18n-v3-2026-12-27')
V2 = HERE / 'proto_dict_v2.py'
V3 = HERE / 'proto_dict_v3.py'

spec = importlib.util.spec_from_file_location('proto_dict_v2', str(V2))
v2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v2)

# ── 기존 키 값 수정 (ko 문자열로 찾는다) ────────────────────────────────────
# (ko, field 'ja'|'en', new, reason)
EDITS = [
    # 1) 해외 전용 가격표
    ('2,990원', 'ja', '¥680', '형준님 확정 해외 가격표 — 2027 신년 2,990원 → ¥680'),
    ('2,990원', 'en', '$4.99', '형준님 확정 해외 가격표 — 2027 신년 2,990원 → $4.99'),
    ('9,900원·19,800원 프리미엄 리포트에 수록', 'ja', '¥1,800・¥3,480のプレミアムレポートに収録',
     '형준님 확정 해외 가격표 — 9,900원 → ¥1,800 · 19,800원 → ¥3,480'),
    ('9,900원·19,800원 프리미엄 리포트에 수록', 'en', 'Included in the $12.99 and $24.99 premium reports',
     '형준님 확정 해외 가격표 — 9,900원 → $12.99 · 19,800원 → $24.99'),
    ('2027 신년 결 · 2,990원', 'ja', '2027 新年の運勢・¥680', '형준님 확정 해외 가격표 — 2027 신년 ¥680'),
    ('2027 신년 결 · 2,990원', 'en', '2027 New Year reading · $4.99', '형준님 확정 해외 가격표 — 2027 신년 $4.99'),
    # 2) 임신·아기 주제 해외 첫 판 완전 제외 — 잔여 문구 정리
    ('연애·결혼, 일·이직, 재물·돈길, 인연·귀인,', 'ja', '恋愛・結婚、仕事・転職、財運・お金の道、ご縁・貴人',
     '형준님 승인 #30405 — 근거 3항목 목록에서 임신·아기 span을 해외에서 숨김 → 뒤따르는 。와 이어지게 쉼표 제거'),
    ('연애·결혼, 일·이직, 재물·돈길, 인연·귀인,', 'en', 'Love & marriage, work & career, wealth, connections',
     '형준님 승인 #30405 — 근거 3항목 목록에서 임신·아기 span을 해외에서 숨김 → 뒤따르는 — 와 이어지게 쉼표 제거'),
    ('인연과 아이 상상화', 'ja', 'ご縁の想像画', '형준님 승인 #30405 — 임신·아기 주제 해외 첫 판 완전 제외 (t110 아이 문구 제거)'),
    ('인연과 아이 상상화', 'en', 'The person from your reading', '형준님 승인 #30405 — 임신·아기 주제 해외 첫 판 완전 제외 (t110 아이 문구 제거)'),
    ('연애 풀이의 인연 그림 · 임신·아기 풀이의 아이 그림 · 사주 기운으로 그린 상상화', 'ja',
     '恋愛鑑定のご縁の絵・四柱の気から描いた想像画', '형준님 승인 #30405 — t111 임신·아기 풀이 문구 제거'),
    ('연애 풀이의 인연 그림 · 임신·아기 풀이의 아이 그림 · 사주 기운으로 그린 상상화', 'en',
     "The person from your love reading · illustrations drawn from your chart's energy",
     '형준님 승인 #30405 — t111 임신·아기 풀이 문구 제거'),
    ('임신·태몽 풀이는 의학적 진단이나', 'ja', 'この鑑定は医学的診断ではなく', '형준님 승인 #30405 — t136 임신·태몽 문구 제거 (1/3)'),
    ('임신·태몽 풀이는 의학적 진단이나', 'en', 'This reading is not a medical diagnosis', '형준님 승인 #30405 — t136 임신·태몽 문구 제거 (1/3)'),
    ('성별 확인이 아니며', 'ja', '、専門家の診断の代わりにはなりません', '형준님 승인 #30405 — t136 성별 확인 문구 제거 (2/3)'),
    ('성별 확인이 아니며', 'en', 'and is not a substitute for', '형준님 승인 #30405 — t136 성별 확인 문구 제거 (2/3)'),
    ('병원 검사·진료를 대신하지 않아요.', 'ja', '。', '형준님 승인 #30405 — t136 문장 마무리 (3/3)'),
    ('병원 검사·진료를 대신하지 않아요.', 'en', 'a hospital test or care.', '형준님 승인 #30405 — t136 문장 마무리 (3/3)'),
    ('한 번 저장하면 재물·인연·연애·일·임신·신년 풀이에서 생년월일·시간·성별·지역을 자동으로 채워 드려요.', 'ja',
     '一度保存すると、財運・ご縁・恋愛・仕事・新年の鑑定で、生年月日・時刻・性別・地域を自動で入力します。',
     '형준님 승인 #30405 — t188 임신 문구 제거'),
    ('한 번 저장하면 재물·인연·연애·일·임신·신년 풀이에서 생년월일·시간·성별·지역을 자동으로 채워 드려요.', 'en',
     "Save once and we'll fill in your birth date, time, gender and city for wealth, connections, love, work and New Year readings.",
     '형준님 승인 #30405 — t188 임신 문구 제거'),
    # 3) t95 개인정보 문구 — CHANGELOG §3 수정안 (JA/EN)
    ('무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요.', 'ja',
     '無料の鑑定はこの端末の中で計算し、ご入力の内容は鑑定番号を作るときだけ使います。画面を閉じると表示は消えますが、保管庫に入れた鑑定はこの端末に残ります。',
     'CHANGELOG §3 실제 저장 기준 수정안 — 형준님 승인 (t95 JA)'),
    ('무료 풀이는 이 기기 안에서만 계산하고, 창을 닫으면 지워져요.', 'en',
     'The free reading is calculated on this device, and what you enter is used only to create your reading number. Closing the window clears the screen, but readings you kept in your library stay on this device.',
     'CHANGELOG §3 실제 저장 기준 수정안 — 형준님 승인 (t95 EN)'),
    # ── 09:36 클로드 추가 검수(1586536968723107953) 반영 ──
    ('달 안의 흐름과 힘이 실리기 쉬운 날 · 대처법 · 질문 답', 'en', 'Month-by-month flow · favorable days · how to respond · answers to your questions', '클로드 검수 — EN favourable → favorable (미국식 통일)'),
    ('언제, 어떤 사람을', 'en', 'Who will you meet, ', '클로드 검수 — EN "When and who you\'ll meet?" (틀린 문장) → "Who will you meet, and when?" (앞조각)'),
    ('만날까?', 'en', 'and when?', '클로드 검수 — EN "When and who you\'ll meet?" → "Who will you meet, and when?" (뒷조각)'),
    ('마이에 직접 저장하는 정보', 'ja', 'マイに保存する情報', '클로드 검수(225) — 서버 계정 저장 기준으로 정정'),
    ('마이에 직접 저장하는 정보', 'en', 'Saved in My', '클로드 검수(225) — 서버 계정 저장 기준으로 정정'),
    ('회원번호와 닉네임만 받아요. 프로필 사진·카카오 비밀번호·전화번호·결제 정보·주소·친구 목록은 받지 않아요.', 'ja',
     'メールアドレスと、鑑定のためにご入力いただいた内容をお預かりします。プロフィール写真・パスワード・電話番号・決済情報・ご住所・連絡先リストは受け取りません。',
     '클로드 검수(224) — 「メールアドレスのみ」는 사실 아님(이름·생년월일도 받음) → 실제 저장 기준으로'),
    ('회원번호와 닉네임만 받아요. 프로필 사진·카카오 비밀번호·전화번호·결제 정보·주소·친구 목록은 받지 않아요.', 'en',
     'We keep your email and the details you enter for your reading — no profile photo, password, phone number, payment details, address or contacts.',
     '클로드 검수(224) — "only the email"는 사실 아님 → 실제 저장 기준으로'),
    ('카카오에서 받는 건 회원번호·닉네임뿐이에요.', 'ja', 'メールアドレスと、鑑定のためにご入力いただいた内容をお預かりします。',
     '클로드 검수(234) — 「メールアドレスのみ」 정정'),
    ('카카오에서 받는 건 회원번호·닉네임뿐이에요.', 'en', 'We keep your email and the details you enter for your reading.',
     '클로드 검수(234) — "only the email" 정정'),
    ('회원번호·닉네임만 받아요. 프로필 사진·비밀번호·전화번호·결제 정보는 받지 않아요.', 'ja',
     'メールアドレスと、鑑定のためにご入力いただいた内容をお預かりします。プロフィール写真・パスワード・電話番号・決済情報は受け取りません。',
     '클로드 검수(243) — 「メールアドレスのみ」 정정'),
    ('회원번호·닉네임만 받아요. 프로필 사진·비밀번호·전화번호·결제 정보는 받지 않아요.', 'en',
     'We keep your email and the details you enter for your reading — no profile photo, password, phone number or payment details.',
     '클로드 검수(243) — "only the email" 정정'),
    ('팔자결 보호 안내', 'ja', '個人情報保護のご案内', '클로드 검수(242) — 「Paljagyeol 保護のご案内」 → 「個人情報保護のご案内」'),
    ('결제한 주문 기록과 PDF는 전자상거래법에 따라 5년간 보관돼요. 풀이 번호나 결제 이메일로 계속 열어 볼 수 있어요.', 'ja',
     '決済済みのご注文記録とPDFは、電子商取引法に基づき5年間保管されます。鑑定番号やご注文時のメールアドレスで引き続き開けます。',
     '클로드 검수(252) — 「決済メールで」 → 「ご注文時のメールアドレスで」'),
    ('혼자 견디지 않으셨으면 해요. 위급하면 112, 가정이나 연인 사이의 일은 여성긴급전화 1366, 직장 안의 일은 고용노동부 1350에서 이야기를 들어 줘요.', 'en',
     "You don't have to carry this alone. In an emergency call 911 (U.S.) or 110 (Japan). For domestic or relationship violence: 1-800-799-7233 (U.S. National DV Hotline) or #8008 (Japan). For workplace issues: 1-800-669-4000 (EEOC, U.S.) or 0120-811-610 (Japan).",
     '클로드 검수 — 미국 직장 괴롭힘 OSHA(작업안전) → EEOC 1-800-669-4000 (eeoc.gov 공식 확인: 1-800-669-4000)'),
]

# ── v3 신규 키 (해외 가격표 · t95·임신 문구의 나머지 자리) ────────────────────
NEW_T = [
    # 해외 전용 가격표 — 결제 화면·잠금 안내 가격 (ko는 라이브 그대로)
    ('990원', '¥300', '$1.99', '형준님 확정 해외 가격표 — 맛보기 ¥300 / $1.99'),
    ('9,900원', '¥1,800', '$12.99', '형준님 확정 해외 가격표 — 상세 ¥1,800 / $12.99'),
    ('19,800원', '¥3,480', '$24.99', '형준님 확정 해외 가격표 — 풀버전 ¥3,480 / $24.99'),
    ('990원 맛보기', '¥300 お試し', '$1.99 Taster', '형준님 확정 해외 가격표 — 맛보기 카드'),
    ('9,900원 고민 1개 리포트', '¥1,800 お悩み1つレポート', '$12.99 one-question report', '형준님 확정 해외 가격표 — 상세 카드'),
    ('19,800원 고민 3개 리포트', '¥3,480 お悩み3つレポート', '$24.99 three-question report', '형준님 확정 해외 가격표 — 풀버전 카드'),
    ('990원에서 더 보기', '¥300で続きを読む', 'See more for $1.99', '형준님 확정 해외 가격표 — 잠금 안내'),
    ('990원으로 이어 보기', '¥300で続きを読む', 'Continue for $1.99', '형준님 확정 해외 가격표 — 잠금 안내'),
    ('9,900원에서 더 보기', '¥1,800で続きを読む', 'See more for $12.99', '형준님 확정 해외 가격표 — 잠금 안내'),
    ('19,800원에서 더 보기', '¥3,480で続きを読む', 'See more for $24.99', '형준님 확정 해외 가격표 — 잠금 안내'),
    ('9,900원으로 이어서 보기', '¥1,800で続きを読む', 'Continue for $12.99', '형준님 확정 해외 가격표 — 이어 보기'),
    ('990원 · 맛보기', '¥300・お試し', '$1.99 · Taster', '형준님 확정 해외 가격표 — 목차 가격'),
    ('9,900원·19,800원 프리미엄 리포트 예시', '¥1,800・¥3,480のプレミアムレポート例', '$12.99 · $24.99 premium report examples', '형준님 확정 해외 가격표 — 리포트 예시'),
    ('2027 신년운세 2,990원 보기', '2027年新年運勢 ¥680 を見る', 'See the 2027 New Year reading — $4.99', '형준님 확정 해외 가격표 — 신년 버튼'),
    ('2,990원으로 열두 달 펼쳐 보기', '¥680で十二か月を開く', 'Open all twelve months for $4.99', '형준님 확정 해외 가격표 — 신년 버튼'),
    ('9,900원부터는 PDF로 받아 계속 볼 수 있어요', '¥1,800からはPDFで受け取って続けて読めます', 'From $12.99 you can receive it as a PDF and keep reading', '형준님 확정 해외 가격표 — 안내'),
    ('예시로 고른 상상화예요. 9,900원과 19,800원 리포트에 내 풀이에 맞는 그림으로 들어가요.',
     '例として選んだ想像画です。¥1,800と¥3,480のレポートには、あなたの鑑定に合わせた絵が入ります。',
     'This is a sample illustration. The $12.99 and $24.99 reports include artwork made for your reading.', '형준님 확정 해외 가격표 — 예시 안내'),
    ('금색 줄은 19,800원에만 있는 내용이에요', '金色の行は¥3,480のお悩み3つレポートだけの内容です', 'The gold lines are only in the $24.99 report', '형준님 확정 해외 가격표 — 가격 안내'),
    ('한 해 총평과 열두 달 전체는 2,990원으로 펼쳐져요.', '一年の総評と十二か月すべては¥680で開けます。', 'The year overview and all twelve months open for $4.99.', '형준님 확정 해외 가격표 — 신년 안내'),
    # t95 — KO 수정안을 사전 키로도 등록(엔진이 JA/EN로 바꿀 때 사용)
    ('무료 풀이는 이 기기에서 계산하고, 적어 주신 내용은 풀이 번호를 만들 때만 써요. 창을 닫으면 화면은 사라지지만, 보관함에 담은 풀이는 이 기기에 남아요.',
     '無料の鑑定はこの端末の中で計算し、ご入力の内容は鑑定番号を作るときだけ使います。画面を閉じると表示は消えますが、保管庫に入れた鑑定はこの端末に残ります。',
     'The free reading is calculated on this device, and what you enter is used only to create your reading number. Closing the window clears the screen, but readings you kept in your library stay on this device.',
     'CHANGELOG §3 t95 수정안 — KO 수정안 → JA/EN'),
    ('적어 주신 정보는 사주를 읽는 데만 써요. 무료 풀이는 이 기기에서 계산하고, 적어 주신 내용은 풀이 번호를 만들 때만 써요. 창을 닫으면 화면은 사라지지만, 보관함에 담은 풀이는 이 기기에 남아요.',
     'ご入力いただいた情報は四柱を読むためだけに使います。無料の鑑定はこの端末の中で計算し、ご入力の内容は鑑定番号を作るときだけ使います。画面を閉じると表示は消えますが、保管庫に入れた鑑定はこの端末に残ります。',
     'What you enter is used only to read your chart. The free reading is calculated on this device, and what you enter is used only to create your reading number. Closing the window clears the screen, but readings you kept in your library stay on this device.',
     'CHANGELOG §3 t95 수정안 — 오늘의 운세·신년 오버레이 안내(같은 문장) JA/EN'),
]


def q(s):
    return json.dumps(s, ensure_ascii=False)


def main():
    T = [list(x) for x in v2.T]
    C = [list(x) for x in v2.CITIES]
    A = [list(x) for x in v2.ATTRS]
    diff = []

    index = {}
    for i, row in enumerate(T):
        index.setdefault(row[0], i)
    aindex = {}
    for i, row in enumerate(A):
        aindex.setdefault(row[0], i)

    for ko, fld, new, why in EDITS:
        col = 1 if fld == 'ja' else 2
        done = False
        if ko in index:
            i = index[ko]; before = T[i][col]; T[i][col] = new
            diff.append({'ko': ko, 'field': fld, 'before': before, 'after': new, 'reason': why}); done = True
        if ko in aindex:
            i = aindex[ko]; before = A[i][col]; A[i][col] = new
            diff.append({'ko': ko, 'field': fld, 'where': 'ATTRS', 'before': before, 'after': new, 'reason': why}); done = True
        if not done:
            raise SystemExit('없는 키: ' + ko)

    for item in NEW_T:
        if len(item) == 4:
            ko, ja, en, why = item
        else:  # ('...', 'ja', '...', why) — 텍스트 표기 없이 ja만 있는 경우 방지
            raise SystemExit('형식 오류: ' + repr(item[:1]))
        if ko in index:
            i = index[ko]
            for col, val in ((1, ja), (2, en)):
                if T[i][col] != val:
                    diff.append({'ko': ko, 'field': 'ja' if col == 1 else 'en', 'before': T[i][col], 'after': val, 'reason': why})
                    T[i][col] = val
        else:
            T.append([ko, ja, en]); index[ko] = len(T) - 1
            diff.append({'ko': ko, 'field': 'ja/en', 'before': None, 'after': [ja, en], 'reason': why})

    out = ['# -*- coding: utf-8 -*-',
           '"""팔자결 홈·공통 UI JA/EN 번역 사전 v3 (2026-12-27) — 라이브 index.html a03f802e 기준.', '',
           'v2(work/paljagyeol/i18n-v2-2026-12-27/proto_dict_v2.py) 대비 변경:',
           '  · 형준님 확정 해외 전용 가격표 (¥300/$1.99 · ¥680/$4.99 · ¥1,800/$12.99 · ¥3,480/$24.99 · ko 원화 그대로)',
           '  · 임신·아기 주제 해외 첫 판 완전 제외 — 잔여 문구 정리 (형준님 승인 #30405)',
           '  · t95 개인정보 문구 — CHANGELOG §3 실제 저장 기준 수정안 (KO/JA/EN)',
           '  변경 항목별 전/후는 proto_dict_v3_diff.json · CHANGELOG_V3.md 참조.',
           '키 = 라이브 index.html(a03f802e) 렌더 DOM의 한국어 텍스트(공백 정규화 후 정확히 일치).',
           '값 = [日本語, English].', '"""', '', 'T = [']
    for ko, ja, en in T:
        out.append('    (%s, %s,\n     %s),' % (q(ko), q(ja), q(en)))
    out.append(']')
    out.append('')
    out.append('CITIES = [')
    for i in range(0, len(C), 2):
        line = '    ' + ' '.join('(%s, %s, %s),' % (q(a), q(b), q(c)) for a, b, c in C[i:i + 2])
        out.append(line)
    out.append(']')
    out.append('')
    out.append('ATTRS = [')
    for ko, ja, en in A:
        out.append('    (%s, %s, %s),' % (q(ko), q(ja), q(en)))
    out.append(']')
    out.append('')
    out.append('# v2 대비 변경 요약')
    out.append('CHANGES_V3 = ' + repr(diff))
    out.append('')
    V3.write_text('\n'.join(out) + '\n', encoding='utf-8')
    (HERE / 'proto_dict_v3_diff.json').write_text(json.dumps(diff, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', V3, 'T', len(T), 'CITIES', len(C), 'ATTRS', len(A), 'changes', len(diff))


if __name__ == '__main__':
    main()
