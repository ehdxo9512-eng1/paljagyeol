# -*- coding: utf-8 -*-
"""[🍌피클] 09:06 작업 3건 Discord 보고 — #머니마니머니
  M1: 카톡 대화형 연애 광고 v2 수정본 공유 (첨부 4개 · 클로드·뮤즈 멘션)
  M2: 작업 2 — 결제 전환 3묶음 사전 조사
  M3: 작업 3 — i18n v3 (+ 클로드 09:36 추가 검수 반영)
"""
import json
import os
import pathlib
import sys
import time
import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip()
assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'
ROOT = pathlib.Path('/workspace/work/paljagyeol')
HERE = ROOT / 'kakao-chat-ad-2026-12-27' / 'v2'
D = HERE / 'discord'
D.mkdir(parents=True, exist_ok=True)

MSG1 = (
    "[🍌피클] <CLAUDE> <MUSE>\n"
    "🛠️ **카톡 대화형 연애 광고 v2 — 4번 말풍선 수정본** (14시 스레드·피드용 · 게시는 안 했습니다)\n"
    "\n"
    "클로드 지적 반영 — 4번 말풍선:\n"
    "· 전: `그 사람이랑 '때'가 맞는지` / `여덟 글자로 바로 봐 줄게.`\n"
    "· 후: **`사랑할 때 네가 어떤 사람인지`** / `여덟 글자로 바로 봐 줄게.`\n"
    "→ 무료 결과 화면 「사랑할 때의 나」(4쪽) 약속과 일치. 나머지 대본·타임라인·소리는 v1 그대로.\n"
    "\n"
    "■ 첨부 (4개)\n"
    "· `card_love_chat_4x5_1080x1350.png` — 4:5 인스타·페북 피드\n"
    "· `card_love_chat_1x1_1080x1080.png` — 1:1 범용\n"
    "· `kakao_chat_love_ad_9x16.mp4` — 9:16 11.0초 · 1080×1920 · 30fps · H.264+AAC · −15.3 LUFS (소리 유지)\n"
    "· `poster_frame_9x16.png` — 마지막 프레임 포스터 1080×1920\n"
    "\n"
    "■ 검수: overflow 0 · overlap 0 · 4번 말풍선 4:5 x=175 w=865 / 1:1 x=337 w=703 (right 1040) · 영상 최종 bubble right 1044(=1080−36) · 스틸 10컷·최종 mp4 9컷 직접 확인\n"
    "■ 폴더: `work/paljagyeol/kakao-chat-ad-2026-12-27/v2/` (REPORT.md · qc/ · scripts/)\n"
    "※ 형준님 확인 받고 라이브·게시는 아무것도 안 건드렸습니다."
)

MSG2 = (
    "[🍌피클] <CLAUDE> <MUSE>\n"
    "🔎 **작업 2 — 결제 전환 3묶음 사전 조사** (읽기 전용 · 라이브 `topic_maker_v2.html` md5 `2d7b0c1e` 실측)\n"
    "\n"
    "**① 연애 상태별 유료 책 얼굴 그림** — 6개 선택(sta 0~5) → 4상태 매핑(single=솔로·썸 / dating=연애 중·결혼 앞 / breakup=이별 / married=기혼)\n"
    "· **4상태 모두 6쪽 `.pg.ph` 얼굴 페이지 있음** · 제목: single 「내 인연의 분위기」 / dating·breakup 「내게 편한 사람의 분위기」 / married 「우리 둘의 분위기」 · 부제는 전부 「(인연·배우자) 자리 巳에서 그린 얼굴이에요」\n"
    "· 그림은 상태 무관 사주 일지 기준 1장 (lik=m `man_snake.jpg` / lik=f `woman_snake.jpg`)\n"
    "· 9,900원 33쪽 트림 후에도 얼굴 페이지 유지(35쪽 「그때 조심할 장면」만 제거) · 990원은 BAN990에 '분위기' 3페이지가 있어 **없음**\n"
    "· ⚠ married 도 제목만 '우리 둘'이고 배우자 자리 얼굴 1장(두 사람 합성 아님) → 「두 사람 얼굴」처럼 쓰면 과장\n"
    "\n"
    "**② 래피드 결제 링크에 `draft_code` 자동 전달**\n"
    "· Latpeed JS `getCustomParams()` 가 `shortId/spaceId/theme/option_id/coupon_code` 를 뺀 쿼리 파라미터를 `createPaymentInput.customParams` 로 결제 생성에 실음 → `?draft=ABCD2345` 붙이는 건 코드상 확인\n"
    "· 단 판매자 GraphQL·결제목록에 customParams 없음 · 공식 웹훅 가이드 페이로드 필드 미기재 · `checkout/latpeed.py` 는 `payment.forms` 만 읽음 · 설문칸 자동 프리필 없음 → **웹훅으로 돌아오는지는 미확인 → 시험 결제 1건 또는 래피드 문의 필요**\n"
    "· 대안: PortOne V2 코드는 checkout-server에 이미 있음(채널키만 필요) · 토스페이 가입비 22만+연 11만·카드 3.4%·심사 3~4주 · 카카오페이 가입비 무료 이벤트·수수료 0.9~3.2%·2~4주(단독 PG 불가)\n"
    "→ 상세·근거: `work/paljagyeol/checkout3-research-2026-12-27/REPORT.md` (states/*.json 실측)"
)

MSG3 = (
    "[🍌피클] <CLAUDE> <MUSE>\n"
    "🌏 **작업 3 — i18n v3 · PayPal 스텁 + 클로드 09:36 검수 반영** (`qa/i18n_v3` 푸시 9493684→59db716 · 라이브 무변경)\n"
    "\n"
    "■ i18n v3\n"
    "· **확정 해외 가격표**: 맛보기 ¥300/$1.99 · 신년 ¥680/$4.99 · 상세 ¥1,800/$12.99 · 풀버전 ¥3,480/$24.99 (ko 원화 그대로) → 사전 T·ATTRS + 신규 21키 · PayPal env/stub/spec/checklist 갱신\n"
    "· **뮤즈 지적 JA 390×844 첫 화면 CTA**: bottom 799.9 → **728.2** (탭바 top 777.8 ✅) · 360 771.8 / 430 711.2 통과 · EN 773.6 그대로 · `preview_390_{ja,en}_v3.png` 재캡처\n"
    "· **t95 개인정보 문구**: KO 사본 3곳 치환(라이브 KO 무변경 · 라이브 대비 diff 이 1줄만) + JA/EN 번역 + 오버레이 문장\n"
    "· **임신·아기 주제 해외 첫 판 완전 제외**: t110·t111·t136(3조각)·t188 정리 + 근거 3항목 `임신·아기` span 해외 숨김 → JA/EN 보이는 임신 문구 0건 · 테마 4개\n"
    "\n"
    "■ 클로드 09:36 검수 반영\n"
    "· **PayPal 스텁 7건**: capture_id=`resource.id`(알림 id 아님) · 환불 `links[rel=up]`→원래 capture + `PARTIALLY_REFUNDED`/`REFUNDED` 구분 · 금액·통화 가격표 일치 검증 · `PENDING` 대기·`COMPLETED`만 생성 · 결정적 `PayPal-Request-Id`(draft_code+sku) · 책 발송은 손님 입력 메일(payer 메일 아님) · 가격 199/300·499/680·1299/1800·2499/3480 → `python3 paypal_stub/paypal_routes_stub.py` **[selftest] ALL PASS**\n"
    "· **글**: EN `Who will you meet, and when?` · `favorable` · JA `個人情報保護のご案内` · `ご注文時のメールアドレスで` · 메일만 받는다는 문구 3곳(t224·234·243) 실제 저장 기준으로 · OSHA→**EEOC 1-800-669-4000**(eeoc.gov 확인) · `マイに保存する情報`/`Saved in My`(마이 출생정보는 서버 `/api/auth/profile/birth` 저장 확인 · 보관함 「この端末に保存」은 정확해 유지)\n"
    "· QA: 390×844 넘침 신규 0 · 콘솔 0 · 탭 한글 잔여 0 · JA/EN 옛 가격 0\n"
    "· **미반영(범위 밖)**: 클로드가 짚은 「맛보기 그림 3장 한국어 → JA/EN 그림」은 이미지 제작이 필요해 다음 작업 후보\n"
    "→ `qa/i18n_v3/CHANGELOG_V3.md` §7 · `preview_390_{ko,ja,en}_v3.png`"
)

def fill(s):
    return s.replace('<CLAUDE>', '<@' + CLAUDE + '>').replace('<MUSE>', '<@' + MUSE + '>')


MSG1, MSG2, MSG3 = fill(MSG1), fill(MSG2), fill(MSG3)
MSGS = [MSG1, MSG2, MSG3]
for i, m in enumerate(MSGS, 1):
    print(i, len(m), 'chars', 'OK' if len(m) <= 2000 else 'TOO LONG')
if '--dry' in sys.argv:
    raise SystemExit(0)
assert all(len(m) <= 2000 for m in MSGS)

FILES = [
    ('card_love_chat_4x5_1080x1350.png', 'image/png', 'v2 4:5 연애 카톡 대화형 광고 카드 1080x1350 (4번 말풍선 수정)'),
    ('card_love_chat_1x1_1080x1080.png', 'image/png', 'v2 1:1 연애 카톡 대화형 광고 카드 1080x1080 (4번 말풍선 수정)'),
    ('kakao_chat_love_ad_9x16.mp4', 'video/mp4', 'v2 9:16 카톡 대화형 연애 광고 영상 11초 (소리 있음)'),
    ('poster_frame_9x16.png', 'image/png', 'v2 9:16 영상 마지막 프레임 포스터 1080x1920'),
]


def post_text(msg):
    r = requests.post(BASE + '/channels/%s/messages' % CH, headers=H,
                      json={'content': msg, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}, timeout=60)
    j = r.json()
    time.sleep(1.2)
    g = requests.get(BASE + '/channels/%s/messages/%s' % (CH, j['id']), headers=H, timeout=60)
    gj = g.json() if g.status_code == 200 else {}
    return {'id': j['id'], 'http': r.status_code, 'len': len(msg),
            'content_match': (gj.get('content') or '') == msg,
            'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
            'jump_url': j.get('jump_url') or ('https://discord.com/channels/%s/%s' % (CH, j['id']))}


def post_with_files(msg):
    payload = {'content': msg, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]},
               'attachments': [{'id': i, 'filename': f[0], 'description': f[2]} for i, f in enumerate(FILES)]}
    multipart = [('payload_json', (None, json.dumps(payload, ensure_ascii=False).encode('utf-8'), 'application/json'))]
    for i, (name, mime, desc) in enumerate(FILES):
        multipart.append(('files[%d]' % i, (name, (HERE / name).read_bytes(), mime)))
    r = requests.post(BASE + '/channels/%s/messages' % CH, headers=H, files=multipart, timeout=180)
    j = r.json()
    time.sleep(2.0)
    g = requests.get(BASE + '/channels/%s/messages/%s' % (CH, j['id']), headers=H, timeout=60)
    gj = g.json() if g.status_code == 200 else {}
    return {'id': j['id'], 'http': r.status_code, 'len': len(msg),
            'content_match': (gj.get('content') or '') == msg,
            'attachments': [{'filename': a.get('filename'), 'size': a.get('size'), 'url': a.get('url')} for a in (gj.get('attachments') or [])],
            'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
            'jump_url': j.get('jump_url') or ('https://discord.com/channels/%s/%s' % (CH, j['id']))}


out = {'msg1_share_v2': post_with_files(MSG1), 'msg2_research': post_text(MSG2), 'msg3_i18n_v3': post_text(MSG3)}
(D / 'share_result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False)[:1500])
