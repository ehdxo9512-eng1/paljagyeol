# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 · 캡처 8장 첨부 (개인정보 0)."""
import json
import os
import pathlib
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = pathlib.Path('/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27')
CAPS = W / 'qa' / 'captures'

M = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **해외 법적 6장 + sitemap.xml 추가 사본 — 라이브 무변경 · 112 PASS / 0 FAIL**\n\n"
"■ **0. 입력**\n"
"· `newyear_lang_v4.zip` md5 `13d613c3…` ✓ · 기준 원본 `index_v4_answer_first` **`504b80be`** ✓\n"
"· `terms_privacy_ja_en.json` `a13a9934…` · `mail_refund` v6 `ad63a11e…`(お届けした日から/from the day we deliver)\n\n"
"■ **1. 여섯 장 사본** (`out/site/`)\n"
"· `refund.ja/en.html` = v6 그대로 + 하단 링크 2곳만 같은 언어(`terms/privacy.{lang}.html`)로 교체\n"
"· `terms.ja/en.html`·`privacy.ja/en.html` = JSON 9섹션 · `{contact}` 메일 · `{biz_*}` refund와 같은 값 · `{date}`=2026-12-27(작성일·게시일 확정 시 교체)\n"
"· 본문 한글 **0** (s10 사업자 값 43자만 refund.ja/en과 동일 예외) · 산세리프 통일(Noto Sans KR/JP + h1 Hahmlet) · 390px 넘침 **0**\n"
"⚠️ 서버 `templates/refund.html` **28행** ja/en 링크가 `terms.html`·`privacy.html` 고정 → `terms.{{ lang }}.html` 로 고쳐야 함(사본에서만 교체)\n\n"
"■ **2. sitemap.xml 사본**\n"
"· KO 4 URL **원문 그대로** + JA/EN 8 URL(`index.ja/en` + 6장) = **12 URL** · XML 파싱 ok · 8 파일 실재 · md5 `88552520`\n\n"
"■ **3. index.ja/en 빌드 사본** (v4 zip + 504b80be)\n"
"· `index.ja` `ad4838b8` · `index.en` `42b40fda` · canonical·hreflang 4줄·푸터 6장 링크 · 첫 화면 390 넘침 0·한글 0\n\n"
"■ **4. `docs/PAYPAL_SHEET_SPEC.md`**\n"
"· `#nyonly` = `body>:not(#ov):not(#gate):not(#paypal-sheet)` → **PayPal UI는 `<body>` 직계 자식 `id=\"paypal-sheet\"`** (클래스·다른 id 금지 · #ov/#app 안 중첩 금지 · z 1000+)\n"
"· 실측: `#paypal-sheet` 엘리먼트 아직 0 · `#nyBuy` 클릭 → `/api/drafts` 로 `window.__pjDraftCode` 채워짐 · `#pjDraft`는 hidden=false 여도 CSS로 display:none\n"
"· JA ¥680 / EN $4.99 · APM OFF 유지 · `custom_id`=`__pjDraftCode`\n\n"
"■ **5. 검증 112 PASS / 0 FAIL** · 캡처 8장(첨부)\n"
"· 라이브 무변경 17:47 실측: sitemap `43360f45` · terms `a86cccbb` · privacy `df0ccbc4` · refund `5f0f7d45` · index `697f7486`(v4 아직 라이브 전) · `/index.ja.html` 404\n"
"📄 `qa/overseas_legal_sitemap/` (REPORT·docs/PAYPAL_SHEET_SPEC.md·캡처)"
) % (CLAUDE, MUSE)

CAP_FILES = ['refund.ja_390.png', 'terms.ja_390.png', 'privacy.ja_390.png',
             'refund.en_390.png', 'terms.en_390.png', 'privacy.en_390.png',
             'index.ja_first_390.png', 'index.en_first_390.png']

print('len M', len(M))
if '--dry' in sys.argv:
    print(M)
    raise SystemExit(0)
assert len(M) <= 2000, len(M)
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip()
assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'
payload = {'content': M, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}
files = []
handles = []
for i, fn in enumerate(CAP_FILES):
    f = open(CAPS / fn, 'rb')
    handles.append(f)
    files.append((f'files[{i}]', (fn, f, 'image/png')))
r = requests.post(f'{BASE}/channels/{CH}/messages', headers=H, timeout=120,
                  data={'payload_json': json.dumps(payload, ensure_ascii=False)}, files=files)
print('post', r.status_code)
if r.status_code >= 400:
    print(r.text[:800])
r.raise_for_status()
j = r.json()
for f in handles:
    f.close()
time.sleep(1.5)
g = requests.get(f'{BASE}/channels/{CH}/messages/{j["id"]}', headers=H, timeout=60)
gj = g.json() if g.status_code == 200 else {}
out = {'id': j['id'], 'http': r.status_code, 'get': g.status_code, 'len': len(M),
       'content_match': (gj.get('content') or '') == M,
       'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
       'attachments': [(a.get('filename'), a.get('size')) for a in (gj.get('attachments') or [])],
       'jump_url': j.get('jump_url'), 'channel_id': CH}
for dst in (W / 'discord' / 'post_result.json', W / 'qa' / 'post_result.json'):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False))
