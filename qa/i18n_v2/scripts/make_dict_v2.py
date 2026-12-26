# -*- coding: utf-8 -*-
"""proto_dict_v2.py 생성 — v1(proto_dict.py)에 클로드·뮤즈 번역 지적 수정을 반영하고
수정 전/후 diff 요약을 proto_dict_v2_diff.json 으로 남긴다. (원본 v1 파일은 무변경)"""
import json, pathlib, re, sys, importlib.util

HERE = pathlib.Path('/workspace/work/paljagyeol/i18n-v2-2026-12-27')
V1 = pathlib.Path('/workspace/work/paljagyeol/i18n-plan-2026-12-27/proto_dict.py')
V2 = HERE / 'proto_dict_v2.py'

spec = importlib.util.spec_from_file_location('proto_dict_v1', str(V1))
v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)

# ── (t번호 = T 0-based, 클로드 메시지의 t 번호와 동일) 수정 목록 ─────────────
# (t_idx, field 'ja'|'en', old, new, 사유/근거)
EDITS = [
    (6, 'en', 'moment', 'timing', '뮤즈 00:51 — H1 "your moment is written" → timing 용어 통일'),
    (46, 'ja', 'ご縁・恩人', 'ご縁・貴人', '클로드 00:26 — t46 일본어 恩人 → 四柱推命 용어 貴人 (t158도)'),
    (47, 'en', 'Near you, ', 'Keep close,', '클로드 00:26 — t48 "or far away" 뜻 오역 → 주제 카드 한 줄 폭(390: 192px·nowrap)에 맞게 "Keep close, / or keep away" (클로드 원안 "Who to keep close, / who to keep at a distance"는 284px로 넘침)'),
    (48, 'en', 'or far away', 'or keep away', '클로드 00:26 — t48 뜻 오역 수정 (카드 폭 제한으로 짧게: Keep close, or keep away = 162px ≤ 192px)'),
    (93, 'ja', '生まれた場所を選ぶと、その土地の時刻に合わせます', '生まれた場所を選ぶと、その土地の時刻（当時の夏時間を含む）に合わせます', '클로드 00:53 — 출생 도시·그때의 서머타임 안내'),
    (93, 'en', "Pick your birthplace and we'll adjust the time to that place", "Pick your birthplace and we'll adjust the time to that place, including the daylight saving in effect then", '클로드 00:53 — 출생 도시·그때의 서머타임 안내'),
    (101, 'ja', '2頁・灯籠カード', '2ページ・灯籠カード', '클로드 00:26 — 頁/ページ 혼용 → ページ 통일'),
    (103, 'ja', '八文字の五行配置・五つの気のバランス（蔵干まで数えた五行16個）・そばに置くとよい気（参考）', '八文字の五行配置・五つの気のバランス（蔵干まで数えた五行16個）・そばに置くとよい気', '클로드 00:26 — t103 KO 원문 「(참고)」 잔여 → JA 번역에서 제거 (KO 원문은 라이브 무변경·별도 수정 제안)'),
    (103, 'en', 'Five-element layout of the eight characters · balance of the five energies (16, counting hidden stems) · helpful energies to keep close (reference)', 'Five-element layout of the eight characters · balance of the five energies (16, counting hidden stems) · helpful energies to keep close', '클로드 00:26 — t103 KO 원문 「(참고)」 잔여 → EN 번역에서 제거'),
    (106, 'ja', '3頁・生まれ持った私', '3ページ・生まれ持ったわたし', '클로드 00:26 — 頁→ページ·私→わたし 통일'),
    (114, 'ja', 'Paljagyeolが「時」を読む三つのステップ', 'Paljagyeolが「時（時期・タイミング）」を読む三つのステップ', '뮤즈 00:51 — JA 「時」는 시각으로 읽힘 → 본문에 時期·タイミング 병기'),
    (122, 'ja', '恋愛・結婚、仕事・転職、財運・お金の道、ご縁・恩人、', '恋愛・結婚、仕事・転職、財運・お金の道、ご縁・貴人、', '클로드 00:26 — 恩人→貴人 (t122)'),
    (123, 'ja', '、テーマごとに生まれ持った質・流れ・時期・やるべきこと／見送ることを続けて読み解きます。点数や断定ではなく、質で語ります。', '。テーマごとに生まれ持った質・流れ・時期・やるべきこと／見送ることを続けて読み解きます。点数や断定ではなく、質で語ります。', '클로드 00:26 — t122와 t123을 이으면 일본어 쉼표가 두 번 (、テーマ) → 문장 시작을 。로'),
    (123, 'en', 'in texture rather than scores or absolutes.', 'in plain words, not scores or verdicts.', '클로드 00:26 — t123 EN "in texture" 뜻 통하지 않음 → "in plain words, not scores or verdicts"'),
    (131, 'en', 'If you have an order number for a reading, you can leave a review.', 'If you have your reading number, you can leave a review.', '클로드 00:26 — t131 EN order number → reading number'),
    (133, 'ja', '八つの文字で、あなたの「時」を読み解きます', '八つの文字で、あなたの「時（時期・タイミング）」を読み解きます', '뮤즈 00:51 — JA 「時」 병기 권장 (본문)'),
    (133, 'en', 'Eight characters, and the timing of your life', 'Your timing, read in eight characters.', '뮤즈 00:51 — EN 문장 조각 느낌 → "Your timing, read in eight characters."'),
    (158, 'ja', '人との間にある自分の質、恩人が来る道', '人との間にある自分の質、貴人が来る道', '클로드 00:26 — t158 恩人→貴人'),
    (187, 'ja', '生まれた情報（自動入力用）', '出生情報（自動入力用）', '클로드 00:26 — 生まれた情報/出生情報 혼용 → 出生情報 통일 (t191과 맞춤)'),
    # ── 해외 첫 판: 카카오 로그인 → 로그인 없이 메일로 받기 (클로드 00:26) ──
    (164, 'ja', 'ログインすれば、どこでも続きが見られます', 'ログインなしで、メールでお届けします', '클로드 00:26 — t165~t186 카카오 로그인 대신 메일 안내 (해외 첫 판)'),
    (164, 'en', 'Sign in and pick up where you left off, anywhere', 'No sign-in — your reading arrives by email', '클로드 00:26 — 카카오 대신 메일 안내'),
    (165, 'ja', 'Kakaoで始めると、あなたの鑑定がついてきます', 'ご入力のメールアドレスに、鑑定をお届けします', '클로드 00:26 — 카카오 대신 메일 안내'),
    (165, 'en', 'Start with Kakao and your readings follow you', 'We send your reading to the email you enter', '클로드 00:26 — 카카오 대신 메일 안내'),
    (166, 'ja', 'Kakaoで始める', 'メールで受け取る', '클로드 00:26 — 카카오 대신 메일 안내'),
    (166, 'en', 'Start with Kakao', 'Get it by email', '클로드 00:26 — 카카오 대신 메일 안내'),
    (167, 'ja', '鑑定は30日間開けます。Kakaoでログインすると、別の端末からも見られます。', '鑑定は30日間開けます。メールに届いたリンクから、いつでも開けます。', '클로드 00:26 — 카카오 대신 메일 안내'),
    (167, 'en', 'Readings stay open for 30 days. Sign in with Kakao to view them on other devices.', 'Readings stay open for 30 days — open them anytime from the link in your email.', '클로드 00:26 — 카카오 대신 메일 안내'),
    (179, 'ja', 'Kakaoでログインしたあと、以前の注文を結びつけられます。', '以前のご注文は、ご注文時のメールアドレスでお探しいただけます。', '클로드 00:26 — 카카오 대신 메일 안내'),
    (179, 'en', 'Sign in with Kakao to link an earlier order.', 'Find an earlier order with the email address you used at checkout.', '클로드 00:26 — 카카오 대신 메일 안내'),
    (181, 'ja', 'まだログインしていません', 'ログインは不要です', '클로드 00:26 — 카카오 대신 메일 안내'),
    (181, 'en', "You're not signed in yet", 'No sign-in needed', '클로드 00:26 — 카카오 대신 메일 안내'),
    (182, 'ja', 'Kakaoでログインすると、無料鑑定からPDFまでひとつにまとまります。', 'ご購入の鑑定は、ご入力のメールアドレス宛にお届けします。', '클로드 00:26 — 카카오 대신 메일 안내'),
    (182, 'en', 'Sign in with Kakao to keep free readings and PDFs in one place.', 'Your readings — free or PDF — arrive at the email address you enter.', '클로드 00:26 — 카카오 대신 메일 안내'),
    (186, 'ja', 'Kakaoでログイン中・鑑定が端末をまたいで続きます', 'メールでお届けします・鑑定は端末をまたいで開けます', '클로드 00:26 — 카카오 대신 메일 안내'),
    (186, 'en', 'Signed in with Kakao · your readings follow you across devices', 'Delivered by email · open your readings on any device', '클로드 00:26 — 카카오 대신 메일 안내'),
]

# 클로드 00:26 이 지목한 카카오 로그인 시트 문구 (T·ATTRS 에 없던 것 = v2 신규 추가)
NEW_T = [
    # 위기 안내 — 나라별 상담 번호 (클로드 00:53: 109·112·1366은 한국 번호 → 해외에선 현지 번호)
    ('지금 많이 힘드시군요. 풀이보다 먼저 이야기를 나눌 사람이 필요해 보여요. 자살예방 상담전화 109는 언제든 전화할 수 있어요.',
     '今、とてもつらい思いをされているのですね。鑑定より先に、話を聞いてくれる人が必要なように見えます。日本では いのちの電話 0120-783-556／#いのちSOS 0120-061-338、緊急時は 110（警察）・119（救急）へ。',
     "It sounds like you're carrying a lot right now. Before any reading, it seems you need someone to talk to. In the U.S., call or text 988 (Suicide & Crisis Lifeline); in Japan, 0120-783-556 (Inochi no Denwa) or 0120-061-338 (#InochiSOS). In an emergency, call 911 (U.S.) or 110/119 (Japan)."),
    ('혼자 견디지 않으셨으면 해요. 위급하면 112, 가정이나 연인 사이의 일은 여성긴급전화 1366, 직장 안의 일은 고용노동부 1350에서 이야기를 들어 줘요.',
     'ひとりで抱え込まないでください。緊急時は 110（警察）・119（救急）。家庭や恋人のことは DV相談ナビ #8008、職場のことは 労働条件相談ほっとライン 0120-811-610 に相談できます。',
     "You don't have to carry this alone. In an emergency call 911 (U.S.) or 110 (Japan). For domestic or relationship violence: 1-800-799-7233 (U.S. National DV Hotline) or #8008 (Japan). For workplace issues: 1-800-321-6742 (OSHA, U.S.) or 0120-811-610 (Japan)."),
    ('마음이 많이 아프셨겠어요. 이 일은 사주로 풀지 않을게요. 곁에 계신 분이나 상담 선생님과 천천히 이야기를 나눠 보세요.',
     '心がとても痛まれたでしょう。このことは四柱で読み解きません。そばにいる方や、専門の相談員とゆっくりお話ししてみてください。',
     "I'm so sorry — this is a lot to carry. We won't read this through your chart. Please talk it over slowly with someone close to you or a counselor."),
]

# v1 사전에 없던 보관함·마이·로그인 시트·해제 모달의 한국어 잔여 문구 (해외 첫 판 = 로그인 없이 메일 기준으로 번역)
NEW_T2 = [
    ('로그인 전', 'ログイン前', 'Not signed in'),
    ('예전에 비로그인으로 본 풀이가 있나요?', '以前、ログインなしで見た鑑定はありますか？', 'Viewed a reading before without signing in?'),
    ('풀이 번호(8자리)나 주문번호로 찾거나, 주문 때 적은 이메일·이름·생년월일로 찾아 지금 계정에 담을 수 있어요. 다른 사람의 풀이를 담지 못하도록 번호로 연결할 때도 결제할 때 적은 이메일을 꼭 확인해요.',
     '鑑定番号（8桁）やご注文番号で探すか、ご注文時のメールアドレス・お名前・生年月日で探して、いまの保管庫にまとめられます。他の方の鑑定を紛れ込ませないため、番号で紐づけるときもご注文時のメールアドレスを確認します。',
     'Find it with the reading number (8 characters) or order number, or with the email, name and birth date from your order, and keep it in your library. To make sure nobody else’s reading is added, we also check the checkout email when you link by number.'),
    ('결제할 때 적은 이메일 (번호로 연결할 때도 필요해요)', 'ご注文時のメールアドレス（番号で紐づけるときも必要です）', 'Email used at checkout (needed when linking by number too)'),
    ('풀이 번호 또는 주문번호', '鑑定番号またはご注文番号', 'Reading number or order number'),
    ('번호로 연결하기', '番号で紐づける', 'Link by number'),
    ('또는 이메일·이름·생년월일로 찾기', 'またはメールアドレス・お名前・生年月日で探す', 'Or find it by email, name and birth date'),
    ('주문 때 적은 이름', 'ご注文時の名義', 'Name used at checkout'),
    ('이메일로 연결하기', 'メールアドレスで紐づける', 'Link by email'),
    ('내 계정에 저장해 두고 다음엔 자동 입력하기', 'アカウントに保存して、次回から自動入力する', 'Save to my account and fill in automatically next time'),
    ('카카오에서 받는 정보', 'メールでお預かりする情報', 'What we keep from your email'),
    ('회원번호와 닉네임만 받아요. 프로필 사진·카카오 비밀번호·전화번호·결제 정보·주소·친구 목록은 받지 않아요.',
     'メールアドレスのみをお預かりします。プロフィール写真・パスワード・電話番号・決済情報・ご住所・連絡先リストは受け取りません。',
     'We keep only the email address you enter — no profile photo, password, phone number, payment details, address or contacts.'),
    ('마이에 직접 저장하는 정보', 'この端末に保存する情報', 'Saved on this device'),
    ('마이에서 ‘저장하기’를 직접 누른 경우에만 이름(선택)·생년월일·태어난 시각(선택)·성별·출생 도시를 자동 입력용으로 저장해요. 마이에서 언제든 바로 지울 수 있고, 맨 아래 ‘카카오 연동 해제’를 누르면 즉시 삭제돼요.',
     '「保存する」を押したときだけ、お名前（任意）・生年月日・生まれた時刻（任意）・性別・出生都市を自動入力用に保存します。マイからいつでもすぐに消せます。',
     'Only when you press Save do we store your name (optional), birth date, birth time (optional), gender and birth city for autofill. You can delete it anytime in My.'),
    ('안전하게 지켜요', '安全に守ります', 'Kept safe'),
    ('팔자결은 암호화된 주소(https)로만 열려요. 로그인 상태를 기억하는 작은 표는 다른 프로그램이 읽지 못하게 막아 두고, 서버에는 원래 값을 되돌릴 수 없게 바꾼 형태로만 저장해요. 비회원 풀이는 30일이 지나면 만료돼요.',
     'Paljagyeolは暗号化された通信（https）でのみ開けます。ログイン状態を覚える小さな印は他のプログラムが読めないようにし、サーバーには元の値に戻せない形でのみ保存します。ログインなしで見た鑑定は30日で期限が切れます。',
     'Paljagyeol opens only over an encrypted connection (https). The small token that remembers your session is blocked from other programs, and the server stores it only in a form that cannot be turned back. Readings viewed without signing in expire after 30 days.'),
    ('풀이에만 써요', '鑑定のためだけに使います', 'Used only for your reading'),
    ('광고 발송이나 글 게시 권한은 없어요. 사주 풀이 생성과 보관함 재열람에만 써요. 결제는 래피드, 메일은 구글을 거쳐요.',
     '広告の送信や投稿の権限はありません。四柱鑑定の作成と保管庫での再表示にだけ使います。決済はPayPal、メールはGoogleを経由します。',
     'No permission to send ads or post. We use it only to create your reading and to reopen it in your library. Payments go through PayPal, email through Google.'),
    ('문의 메일', 'お問い合わせメール', 'Contact email'),
    ('문의 전화', 'お問い合わせ電話', 'Contact phone'),
    ('로그인은 선택이에요. 로그인하지 않아도 무료 풀이와 990·2,990·9,900·19,800원 결제는 지금처럼 이용할 수 있어요. 로그인하면 보관함에 모아 두고 다른 기기에서도 이어 볼 수 있어요. 카카오로 받는 정보는 회원번호와 닉네임뿐이에요.',
     'ログインは不要です。無料の鑑定もお支払いも、これまでどおりご利用いただけます。ご購入の鑑定は、ご入力のメールアドレス宛にお届けします。',
     'No sign-in needed. Free readings and paid readings work just as before. Your purchased readings arrive at the email address you enter.'),
    ('카카오에서 받는 건 회원번호·닉네임뿐이에요.', 'お預かりするのはメールアドレスだけです。', 'We only keep the email address you enter.'),
    ('프로필 사진·비밀번호·전화번호·결제 정보는 받지 않아요.', 'プロフィール写真・パスワード・電話番号・決済情報は受け取りません。', 'No profile photo, password, phone number or payment details.'),
    ('출생 정보는 마이에서 직접 저장을 고른 경우에만 저장해요.', '出生情報は、マイで「保存する」を選んだときだけ保存します。', 'Birth details are saved only when you choose Save in My.'),
    ('광고나 글 게시 권한은 없어요.', '広告配信や投稿の権限はありません。', 'No permission to send ads or post.'),
    ('시작하면', '始めると', 'By starting, you agree to our'),
    ('과', 'と', ' and'),
    ('에 동의하게 돼요. 만 14세 이상만 이용할 수 있어요.', 'に同意したものとみなされます。14歳以上の方のみご利用いただけます。', '. You must be 14 or older to use Paljagyeol.'),
    ('개인정보처리방침', 'プライバシーポリシー', 'Privacy Policy'),
    ('팔자결 보호 안내', 'Paljagyeol 保護のご案内', 'Paljagyeol privacy notes'),
    ('회원번호·닉네임만 받아요. 프로필 사진·비밀번호·전화번호·결제 정보는 받지 않아요.',
     'メールアドレスのみをお預かりします。プロフィール写真・パスワード・電話番号・決済情報は受け取りません。',
     'We keep only the email address you enter — no profile photo, password, phone number or payment details.'),
    ('이름(선택)·생년월일·태어난 시각(선택)·성별·출생 도시. 마이에서 저장을 고른 경우에만 자동 입력용으로 저장하고, 언제든 바로 지우거나 카카오 연동 해제 때 즉시 삭제돼요.',
     'お名前（任意）・生年月日・生まれた時刻（任意）・性別・出生都市。「保存する」を選んだときだけ自動入力用に保存し、いつでもすぐ消せます。',
     'Name (optional), birth date, birth time (optional), gender, birth city. Saved for autofill only when you choose Save, and you can delete it anytime.'),
    ('암호화된 주소로만 오가고, 로그인 상태는 다른 프로그램이 읽지 못하게 막아 두며, 서버에는 되돌릴 수 없게 바뀐 형태로만 저장해요.',
     '暗号化された通信でのみやり取りし、ログイン状態は他のプログラムが読めないようにし、サーバーには元に戻せない形でのみ保存します。',
     'Sent only over an encrypted connection, the session token is blocked from other programs, and the server stores it only in a form that cannot be turned back.'),
    ('닫기', '閉じる', 'Close'),
    ('카카오 연동을 해제할까요?', '連携を解除しますか？', 'Disconnect your account?'),
    ('연동을 해제하면 팔자결 계정이 바로 삭제되고, 되돌릴 수 없어요.', '連携を解除するとPaljagyeolアカウントはすぐに削除され、元に戻せません。', 'Disconnecting deletes your Paljagyeol account right away and cannot be undone.'),
    ('지금 바로 삭제돼요', 'すぐに削除されます', 'Deleted right away'),
    ('회원번호·닉네임, 저장한 출생 정보, 보관함의 풀이 목록(무료 풀이 포함)', '会員番号・ニックネーム、保存した出生情報、保管庫の鑑定一覧（無料鑑定を含む）', 'Account number and nickname, saved birth details, your library list (including free readings)'),
    ('그대로 남아 있어요', 'そのまま残ります', 'Kept as is'),
    ('결제한 주문 기록과 PDF는 전자상거래법에 따라 5년간 보관돼요. 풀이 번호나 결제 이메일로 계속 열어 볼 수 있어요.',
     '決済済みのご注文記録とPDFは、電子商取引法に基づき5年間保管されます。鑑定番号や決済メールで引き続き開けます。',
     'Paid order records and PDFs are kept for five years under e-commerce law. You can keep opening them with your reading number or checkout email.'),
    ('취소', 'キャンセル', 'Cancel'),
    ('연동 해제하기', '連携を解除する', 'Disconnect'),
]

NEW_ATTRS = [
    ('예: ABCD2345 또는 주문번호', '例：ABCD2345 またはご注文番号', 'e.g. ABCD2345 or order number'),
    ('홍길동', '例：山田太郎', 'e.g. Jane Doe'),
]


def main():
    src = V2.read_text(encoding='utf-8')
    T = [list(x) for x in v1.T]; C = [list(x) for x in v1.CITIES]; A = [list(x) for x in v1.ATTRS]
    diff = []
    for idx, fld, old, new, why in EDITS:
        col = 1 if fld == 'ja' else 2
        cur = T[idx][col]
        if cur == old:
            nxt = new
        else:
            assert old in cur, (idx, fld, repr(cur), repr(old))
            nxt = cur.replace(old, new, 1)
        T[idx][col] = nxt
        diff.append({'t': idx, 'field': fld, 'ko': T[idx][0], 'before': old, 'after': new, 'reason': why})
    assert len(NEW_T) == 3
    for ko, ja, en in NEW_T:
        assert ko not in T, ko
        diff.append({'t': 'NEW', 'field': 'ja/en', 'ko': ko, 'before': None, 'after': [ja, en],
                     'reason': '클로드 00:53 — 나라별 상담 번호 (한국 번호 109·112·1366·1350 → 현지 번호)'})
    T = T + [list(x) for x in NEW_T]
    for ko, ja, en in NEW_T2:
        if ko in [x[0] for x in T]:
            continue
        T.append([ko, ja, en])
        diff.append({'t': 'NEW2', 'field': 'ja/en', 'ko': ko, 'before': None, 'after': [ja, en],
                     'reason': 'v1 사전에 없던 보관함·마이·로그인 시트·해제 모달 한국어 잔여 → JA/EN 번역 추가'})
    for ko, ja, en in NEW_ATTRS:
        if ko in [x[0] for x in A]:
            continue
        A.append([ko, ja, en])
        diff.append({'t': 'NEW_ATTR', 'field': 'ja/en', 'ko': ko, 'before': None, 'after': [ja, en],
                     'reason': '보관함 연결 폼 placeholder 한국어 잔여 → JA/EN 번역 추가'})

    def q(s):
        return json.dumps(s, ensure_ascii=False)

    out = ['# -*- coding: utf-8 -*-',
           '"""팔자결 홈·공통 UI JA/EN 번역 사전 v2 (2026-12-27) — 라이브 index.html a03f802e 기준.',
           '',
           'v1(work/paljagyeol/i18n-plan-2026-12-27/proto_dict.py) 대비 변경:',
           '  클로드 00:26·00:53 번역 검수 지적(318개 전수) + 뮤즈 00:51 톤 의견 반영.',
           '  변경 항목별 전/후는 proto_dict_v2_diff.json · CHANGELOG_CLAUDE_FIXES.md 참조.',
           '키 = 라이브 index.html(a03f802e) 렌더 DOM의 한국어 텍스트(공백 정규화 후 정확히 일치).',
           '값 = [日本語, English]. 번역 톤: JA です/ます・四柱推命 용어, EN Four Pillars (BaZi) 자연스러운 문장.',
           '"""',
           '',
           'T = [']
    for ko, ja, en in T:
        out.append('    (%s, %s,\n     %s),' % (q(ko), q(ja), q(en)))
    out.append(']')
    out.append('')
    out.append('# 도시 목록 (OPTION 텍스트) — 프로토타입 홈 폼의 검색 목록')
    out.append('CITIES = [')
    for i in range(0, len(C), 2):
        group = C[i:i+2]
        line = '    ' + ' '.join('(%s, %s, %s),' % (q(a), q(b), q(c)) for a, b, c in group)
        out.append(line)
    out.append(']')
    out.append('')
    out.append('# 속성(placeholder / aria-label / title / alt) 번역')
    out.append('ATTRS = [')
    for ko, ja, en in A:
        out.append('    (%s, %s, %s),' % (q(ko), q(ja), q(en)))
    out.append(']')
    out.append('')
    out.append('# v1 대비 변경 요약 (프로토타입 빌드·문서용)')
    out.append('CHANGES_V2 = ' + repr(diff))
    out.append('')
    V2.write_text('\n'.join(out) + '\n', encoding='utf-8')
    (HERE / 'proto_dict_v2_diff.json').write_text(json.dumps(diff, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', V2, 'T', len(T), 'CITIES', len(C), 'ATTRS', len(A), 'edits', len(diff))


if __name__ == '__main__':
    main()
