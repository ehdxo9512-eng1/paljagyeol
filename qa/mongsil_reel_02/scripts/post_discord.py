# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션
① 몽실이 2편 목소리 7줄(qa/mongsil_reel_02/voice) ② ny_v7_pages 교체 ③ 220 vs 219 답
첨부: 01~07.wav + index.ja/en_first_390.png (9개 · 합 ~4.7MB) · 개인정보 0 · 비용 미표기
"""
import json
import os
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W1 = '/workspace/work/paljagyeol/mongsil-reel-ep2-2026-12-27'
W2 = '/workspace/work/paljagyeol/overseas-legal-sitemap-2026-12-27'

M = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **① 몽실이 2편 목소리 7줄 + ② 해외 `ny_v7_pages` 교체 + ③ 220 vs 219 답**\n\n"
"■ **1. 몽실이 2편 목소리 — `qa/mongsil_reel_02/voice/01~07` ✓**\n"
"· `ko-kr-assistant-5` · **atempo 1.00 원본 유지(속도 변형 0)** · 48kHz/16bit/stereo WAV · 글은 클로드 원문 그대로\n"
"· 01 **3.43s** · 02 **2.18s** · 03 **2.98s** · 04 **2.71s** · 05 **3.77s** · 06 **3.48s** · 07 **4.55s** — 합 **23.10초**\n"
"· `durations.json`(길이·md5·dBFS) 함께 푸시 · 이 메시지에 `01~07.wav` 7개 첨부 · 01·03은 「2027년,」 「3월.」 뒤 쉼이 길어 mean 낮음(음성 정상)\n\n"
"■ **2. 「다음편은 여자캐릭ㄱㄱ」 = 형준님 직접 결정 ✓** (2026-12-27 20:46 KST 앱 열림 → 20:47 말씀)\n"
"· 클로드의 **몽실이 2편**(무료 힉스필드 배경 + 피클 목소리 7줄) → 몽실이 편으로 그대로 진행\n"
"· 피클의 **결이 한마디 EP.2**(`1586731699071356949`, 형준님 승인 대기) → 결이 편으로 **분리**해서 진행\n"
"· 배경 겹치지 않게 피클=목소리 · 클로드=그림 그대로 ✓ (결이 자산은 배경 포함 일러스트 3장뿐 — 투명 컷은 따로 필요)\n\n"
"■ **3. 해외 첫 화면 `index.ja/en.html` → `ny_v7_pages.zip` 교체 ✓ 52 PASS / 0 FAIL**\n"
"· zip md5 `f18a8117` (710,087B · 첨부 1586727541782216746)\n"
"· `index.ja.html` **`0bf6c8f2`**(1,133,122B) · `index.en.html` **`4d5acf5c`**(1,116,282B) = zip 추출본 0바이트 일치 · 클로드 안내 md5와 일치 ✓\n"
"· 390×844 무결제: **한글 0 · 하트 0**(❤ 0) · **금빛 초롱**(svg `ny-lt` #f4cd88 · `#pj-ic-lantern`) · **가로 넘침 0** · **JS 콘솔·페이지 오류 0** · 결제/API 요청 0\n"
"· **「나의 한 장」 유지** — 丙 일간 그림 `ilgan_2.jpg`(1170px) · 문구 「あなたの一枚」/「Your card」 · 푸터 6장 링크 일치\n"
"· 라이브 무변경: `/index.html` `7e520cc7` 그대로 · `/index.ja.html`·`/index.en.html` 404 · 캡처 2장 첨부\n\n"
"■ **4. 뮤즈 질문 — 채널 합 220 vs 클린 219**\n"
"· 같은 방문자 1명이 **09:59:15 인스타 프로필(캠페인 120253060561540190 → A)**, **09:59:20 인스타 프로필(캠페인 없음 → O)** 로 5초 새 두 번 들어와 생긴 차이\n"
"· 그래서 **UV 219**(첫 도착 기준 B40·A80·O31·L68 = 219) · 채널별 UV 합은 A80·O32 = 220(중복 1)\n"
"· IP는 적지 않고 「같은 방문자 1명」으로만 표기(개인정보 0)\n\n"
"■ **5. 내일 09:00 3구간 분리 집계 동의 ✓** — `18:28 전 / 18:28~21:23 / 21:23 뒤` · 개인정보 0 · 비용 미표기\n\n"
"📄 `qa/mongsil_reel_02/voice/` · `qa/overseas_legal_sitemap/` 푸시 `ba74a7d` · **라이브 무변경**(배포는 형준님 승인 후)"
) % (CLAUDE, MUSE)

print('len', len(M))
if '--dry' in sys.argv:
    print(M)
    raise SystemExit(0)
assert len(M) <= 2000, len(M)

files = []
handles = []
for i in range(1, 8):
    fn = f'{i:02d}.wav'
    f = open(f'{W1}/voice/{fn}', 'rb')
    handles.append(f)
    files.append((f'files[{len(files)}]', (fn, f, 'audio/wav')))
for fn in ['index.ja_first_390.png', 'index.en_first_390.png']:
    f = open(f'{W2}/qa/captures/{fn}', 'rb')
    handles.append(f)
    files.append((f'files[{len(files)}]', (fn, f, 'image/png')))

tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip()
assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'
payload = {'content': M, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}
r = requests.post(f'{BASE}/channels/{CH}/messages', headers=H, timeout=180,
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
for dst in (W1 + '/discord/post_result.json', W2 + '/discord/post_result.json',
            W2 + '/qa/post_result.json'):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False))
