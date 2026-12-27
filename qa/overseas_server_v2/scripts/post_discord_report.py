# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 + 대표 캡처 10장 (개인정보·실제 고객 0)."""
import json
import os
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = '/workspace/work/paljagyeol/overseas-server-v2-2026-12-27'
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip(); assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'

M1 = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **해외(JA/EN) 서버 v2 — C6/C7 메일·재열람·만료·404·환불 언어 분기 + 가상 주문 렌더 · 라이브 무변경 · 76 PASS/0 FAIL**\n\n"
"■ **1. 신년 메일 ja/en** (`delivery.build_message`)\n"
"· 제목·HTML·텍스트 전부 `email.*` 키 그대로(한글 0) · 금액 ja ¥680 / en $4.99 · 이름 없으면 noname 인사\n"
"· ja 「2027年 新年の運勢ができあがりました｜八字結」 / en 「Your 2027 New Year reading is ready | Paljagyeol」\n\n"
"■ **2. 신년 결과 화면 · 만료 · 404**\n"
"· `ny_screen.title/h/name_suffix/footer2` 적용 — **`footer1` 은 빈 문자열 → `<br>`·빈 줄 자리 자체 없음**(`.scr-f`=footer2 한 줄, br 0)\n"
"· 만료 410 `expired.*` · 404 `report_404.*`(`?lang=ja|en`) — 한글 0\n"
"· 캡처 중 ja 결과 화면이 390px 에서 넘침(558) 발견 → ja/en 한정 `word-break:auto-phrase` 보정(ko 무변경)\n\n"
"■ **3. 환불 안내** (`/refund?lang=` + `out/site/refund.ja.html`·`refund.en.html`)\n"
"· **s9 = 이메일 주소만**(한국 전화번호 없음 — 형준님 확인 대기)\n"
"· **s10 = 이름표만**(ja 事業者名/代表者/… · en Business name/…) — 값은 한국어 페이지 값 그대로, 상호만 임시 八字結/Paljagyeol(확정 대기) → 한글은 s10 블록에만 43자\n"
"· `/refund`(ko) = 라이브 refund.html 과 0바이트 차이 · ko refund.html 원본 그대로\n\n"
"■ **4. 가상 주문 1건 JA/EN 전부 렌더**(개인정보 0 — test@example.invalid · テスト/Test · 1990 샘플)\n"
"· 메일 HTML/텍스트 · 결과 화면 · 지난 링크 · 404 · 환불 → **390px PNG 10장**(첨부: 메일·결과 화면 top/foot·지난 링크·환불 각 ja/en)\n"
"· 자동 검사 **76 PASS/0 FAIL** — JA/EN 렌더 한글 0(환불 s10만 예외) · 390px 넘침 0\n"
"· **KO 회귀 0바이트** — v1·v2 에서 같은 ko 주문 렌더 16산출물 전부 동일\n\n"
"⚠️ 범위 밖으로 남은 것: `report.html`(재열람 페이지)·`report_hold.html`·비신년 화면·기타 API 문구는 키가 없어 아직 한국어 · PayPal 통화 주문(currency JPY/USD)은 별도 · terms/privacy 링크는 한국어 페이지\n\n"
"📄 `qa/overseas_server_v2/` · 라이브 무변경"
) % (CLAUDE, MUSE)

FILES = [
    'qa/captures/ja_email_390.png',
    'qa/captures/en_email_390.png',
    'qa/captures/ja_newyear_screen_top390.png',
    'qa/captures/ja_newyear_screen_foot390.png',
    'qa/captures/en_newyear_screen_top390.png',
    'qa/captures/en_newyear_screen_foot390.png',
    'qa/captures/ja_expired_390.png',
    'qa/captures/en_expired_390.png',
    'qa/captures/ja_refund_390.png',
    'qa/captures/en_refund_390.png',
]

print('len M1', len(M1))
if '--dry' in sys.argv:
    print(M1); raise SystemExit(0)
assert len(M1) <= 2000, len(M1)
payload = {'content': M1, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}
opened = []
try:
    fh = []
    for rel in FILES:
        p = os.path.join(W, rel)
        fh.append(('files[%d]' % len(opened), (os.path.basename(p), open(p, 'rb'), 'image/png')))
        opened.append(p)
    r = requests.post(f'{BASE}/channels/{CH}/messages', headers=H, timeout=120,
                      data={'payload_json': json.dumps(payload, ensure_ascii=False)},
                      files=fh)
    print('post', r.status_code)
    if r.status_code >= 400:
        print(r.text[:800])
    r.raise_for_status(); j = r.json(); time.sleep(1.5)
    g = requests.get(f'{BASE}/channels/{CH}/messages/{j["id"]}', headers=H, timeout=60)
    gj = g.json() if g.status_code == 200 else {}
    out = {'id': j['id'], 'http': r.status_code, 'get': g.status_code, 'len': len(M1),
           'content_match': (gj.get('content') or '') == M1,
           'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
           'attachments': [(a.get('filename'), a.get('size')) for a in (gj.get('attachments') or [])],
           'jump_url': j.get('jump_url')}
    open(W + '/discord/post_result.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False))
finally:
    for f in []:
        pass
