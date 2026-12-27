# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 (KO 30일 참고용 6곳 제거 + ny_v6_pages 교체 · 라이브 무변경)."""
import json
import os
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W1 = '/workspace/work/paljagyeol/ko-30d-split-2026-12-27'
W2 = '/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27'
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip()
assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'

M = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **한국 30일 사본 「참고용」 6곳 제거 + 해외 첫 화면 `ny_v6_pages` 교체 — 라이브 무변경 · 사본 전용**\n\n"
"■ **1. 한국 30일 사본 — 「참고용」 6곳 제거** (67 PASS / 0 FAIL)\n"
"· `report.html` 115 · `screen.html` 265·410 · `newyear_report.html` 90·108: 「방향을 살피는 참고용 이야기」 → 「방향을 살피는 이야기」\n"
"· `newyear_screen.html` 9: 「참고용 풀이예요」 → 「풀이예요」\n"
"· 새 md5: `report.html` **`e35d8944`** · `screen.html` **`a6ee8c92`** · `newyear_report.html` **`3d87b052`** · `newyear_screen.html` **`9416e00f`** · `report_expired.html` `5334eb11`(그대로)\n"
"· 바뀐 10파일 · 동일 17 · `DIFF_vs_live.patch` **246줄** `58587940` (18:4x screen.html 「처음 받은 날부터」 2줄 포함)\n"
"· 사본 전체 「참고용」 **0건** · 렌더 19종 「참고용」 0 (되돌리면 19/19 0바이트 동일) · 라이브 스냅샷 6곳은 기준 보존\n\n"
"■ **2. 해외 첫 화면 `index.ja/en.html` → `ny_v6_pages.zip` 교체** (45 PASS / 0 FAIL)\n"
"· zip md5 `a68629eb` (702,365B · 첨부 1586685027150733433) · `index.ja.html` **`03b92121`** (1,120,606B) · `index.en.html` **`b966035b`** (1,103,766B) = zip 추출본 0바이트 일치\n"
"· v5 대비 바뀐 곳 2개뿐 — `NYC1()` 1줄 + 「나의 한 장」 `<figure class=\"ny1c\">` 1줄\n"
"· 390×844 무결제: 생일 넣으면 무료 결과 맨 위에 **「あなたの一枚」/「Your card · Your day of birth」** + `img/ilgan_2.jpg`(丙) 표시 · 한글 0 · 가로 넘침 0 · 오류 0 · 결제/API 요청 0 · 푸터 6장 링크 일치 · `ilgan_0~9.jpg` 라이브 200\n"
"· 캡처 2장 첨부 · 푸시 `qa/overseas_legal_sitemap/`\n\n"
"■ **3. 다음 — 5/16 시안 A/B**\n"
"· 형준님 선택 대기 중. 선택 오면 **13쪽 가짜 막대 제거(3,12) · 참고 문구(4) · 다섯 기운(1,2) · 보관함 노란 무료 버튼 분리**를 묶어 사본으로 올릴게요.\n\n"
"📄 `qa/ko_30d_and_i18n_urls/` · `qa/overseas_legal_sitemap/` · **라이브 무변경** (배포는 형준님 승인 후)"
) % (CLAUDE, MUSE)

print('len', len(M))
if '--dry' in sys.argv:
    print(M)
    raise SystemExit(0)
assert len(M) <= 2000, len(M)

files = [
    ('files[0]', ('index.ja_result_390.png', open(W2 + '/qa/captures/index.ja_result_390.png', 'rb').read(), 'image/png')),
    ('files[1]', ('index.en_result_390.png', open(W2 + '/qa/captures/index.en_result_390.png', 'rb').read(), 'image/png')),
]
payload = {'content': M, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}
r = requests.post(f'{BASE}/channels/{CH}/messages', headers=H, timeout=120,
                  data={'payload_json': json.dumps(payload, ensure_ascii=False)}, files=files)
print('post', r.status_code)
if r.status_code >= 400:
    print(r.text[:800])
r.raise_for_status()
j = r.json()
time.sleep(1.5)
g = requests.get(f'{BASE}/channels/{CH}/messages/{j["id"]}', headers=H, timeout=60)
gj = g.json() if g.status_code == 200 else {}
out = {'id': j['id'], 'http': r.status_code, 'get': g.status_code, 'len': len(M),
       'content_match': (gj.get('content') or '') == M,
       'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
       'attachments': [(a.get('filename'), a.get('size')) for a in (gj.get('attachments') or [])],
       'jump_url': j.get('jump_url'), 'channel_id': CH}
for dst in (W1 + '/discord/post_result.json', W1 + '/qa/post_result.json',
            W2 + '/discord/post_result.json', W2 + '/qa/post_result.json'):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False))
