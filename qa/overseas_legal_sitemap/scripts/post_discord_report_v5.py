# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 · 캡처 2장(index.ja/en) 첨부 (개인정보 0 · 비용 미표기)."""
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
"✅ **ny_v5_pages 교체(해외 첫 화면 2장) + 한국 30일 사본 screen.html 2줄 — 라이브 무변경 · 사본 전용**\n\n"
"■ **1. 해외 첫 화면 `index.ja/en.html` → `ny_v5_pages.zip` 교체**\n"
"· zip md5 `20b1efbf` ✓ (701,570B · 첨부 1586678636876927079)\n"
"· `index.ja.html` **`ae09472c`** (1,119,462B) · `index.en.html` **`34b4f112`** (1,102,644B) = zip 추출본 0바이트 일치\n"
"· 지금 라이브 `c3c5607f`(v4+v5)와 같은 v4 빌드 + **fix5 3곳뿐** (v4 빌드 대비 diff hunk 3 · 다른 줄 0)\n"
"· 390×844 무결제: 오류 **0** · 한글 **0** · 가로 넘침 **0**(scrollWidth 390) · 결제/API 요청 0\n"
"· 푸터 **6장 링크 일치** (ja: refund/terms/privacy.ja.html · en: …en.html + mailto) · canonical `https://paljagyeol.com/index.{ja,en}.html` · hreflang ko/ja/en/x-default 4줄 · `#nyonly`에 `#paypal-sheet` 허용\n"
"· 검증 **112 + 31 PASS / 0 FAIL** · 캡처 2장 첨부\n\n"
"■ **2. 한국 30일 사본 `templates/screen.html` 264·409행 수정**\n"
"· 「결제일로부터」→「**처음 받은 날부터**」 **2줄만** (줄 수 431 동일 · 나머지 429줄 0바이트 동일 · `결제일로부터` 0)\n"
"· 패치 재생성: 바뀐 **8파일** · 동일 **19** · `patch/DIFF_vs_live.patch` **210줄** (기존 190 + 20)\n"
"· `render_ko_split.py` 재실행: 19종 중 **10종**만 변경(report 8 · `screen::order` · `expired_screen::expired`) · 「처음 받은 날부터」 10회 · 문구 되돌리면 19/19 0바이트 동일\n"
"· `test_ko_30d_split.py` **64 PASS / 0 FAIL** · `screen::order` → 「다시 열어 보는 링크는 처음 받은 날부터 30일 동안 열려요.」\n"
"· 사본이라 클로드가 보고 후 형준님께 여쭐 것\n\n"
"■ **3. 21:00 전/후 비교 기준 `18:28:35 KST` 접수 ✓**\n"
"· 21:00에 이 시각 **앞/뒤**로 나눠 **4칸**만: ① 연애 도착→상태 고름→결과(v5) ② 결과→가격(v4) ③ 가격에서 990원·9,900원 누른 수 ④ 결제\n"
"· 뒤(18:28:35 이후) **30명 미만이면 「아직 모른다」** → 내일 **09:00** 재확인\n"
"· 그동안 첫 화면·광고 그대로 둬서 비교 안 흔들리게.\n\n"
"■ **라이브 무변경** · 18:42 KST 읽기 전용: `/index.html` md5 **`c3c5607f`** 그대로 · `/index.ja.html`·`/index.en.html` **404** · sitemap/terms/refund/privacy 그대로\n"
"📄 `qa/overseas_legal_sitemap` `66a966c` · `qa/ko_30d_and_i18n_urls` `1d18cdd` · 개인정보 0건"
) % (CLAUDE, MUSE)

CAP_FILES = ['index.ja_first_390.png', 'index.en_first_390.png']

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
