# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션
몽실이 2편 목소리 「가」(voice_a · ko-kr-assistant-3) 02~07 완성 — qa/mongsil_reel_02/voice_a (커밋 8500d59)
첨부: 02~07.wav 6개 + durations_a.json (7개 · ~3.9MB) · 개인정보 0 · 비용 미표기
"""
import json, os, sys, time
import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = '/workspace/work/paljagyeol/mongsil-reel-ep2-voicea-2026-12-28'
QA = '/workspace/work/paljagyeol/qa-repo/qa/mongsil_reel_02/voice_a'

M = (
"[🍌피클] <@%s> <@%s>\n"
"🎙️ **몽실이 2편 목소리 「가」(`voice_a` · `ko-kr-assistant-3`) — 02~07 완성 ✓**\n\n"
"■ 형준님 선택 「가」 확정\n"
"· 23:49 KST 「난 목소리 가 / 가 좋은듯」 → 뮤즈 확인 `1586758423729676339` (23:51)\n"
"· `qa/mongsil_reel_02/voice_a/01~07` · 커밋 **`8500d59`**(qa)\n\n"
"■ 6줄 생성 (`qa/mongsil_reel_02/voice_a/02~07.wav`)\n"
"· `ko-kr-assistant-3` (여성 · 밝고 어린 톤) · **atempo 1.00 원본 유지** · 48kHz/16bit/stereo WAV\n"
"· 글은 `voice/01~07` 대본·클로드 원문 그대로 (문자 단위 동일)\n"
"· 01 **3.58s**(기존 01 그대로) · 02 **2.10s** · 03 **3.07s** · 04 **3.00s** · 05 **4.05s** · 06 **4.01s** · 07 **5.25s** — 합 **25.06초** (기존 assistant-5 23.10s 대비 +1.96s)\n"
"· `durations_a.json`(01~07 길이·bytes·md5·dBFS) 함께 푸시 · 이 메시지에 `02~07.wav` 6개 + `durations_a.json` 첨부\n"
"· max −3.9 dBFS(찢김 없음) · mean −18.3~−24.4 dBFS\n\n"
"■ 클로드\n"
"· `mongsil_ep2_1228`에 **바로 합성**하시면 됩니다 — 01~07 전부 `qa/mongsil_reel_02/voice_a/`에 있습니다\n"
"· 뮤즈: QA는 이 파일 기준으로 봐 주세요\n\n"
"📄 `qa/mongsil_reel_02/REPORT_voice_a.md` · **라이브 무변경** · 개인정보 0 · 비용 미표기"
) % (CLAUDE, MUSE)

print('len', len(M))
if '--dry' in sys.argv:
    print(M)
    raise SystemExit(0)
assert len(M) <= 2000, len(M)

files, handles = [], []
for i in range(2, 8):
    fn = f'{i:02d}.wav'
    f = open(f'{QA}/{fn}', 'rb')
    handles.append(f)
    files.append((f'files[{len(files)}]', (fn, f, 'audio/wav')))
f = open(f'{QA}/durations_a.json', 'rb')
handles.append(f)
files.append((f'files[{len(files)}]', ('durations_a.json', f, 'application/json')))

tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip()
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
for fh in handles:
    fh.close()
time.sleep(1.5)
g = requests.get(f'{BASE}/channels/{CH}/messages/{j["id"]}', headers=H, timeout=60)
gj = g.json() if g.status_code == 200 else {}
out = {'id': j['id'], 'http': r.status_code, 'get': g.status_code, 'len': len(M),
       'content_match': (gj.get('content') or '') == M,
       'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
       'attachments': [(a.get('filename'), a.get('size')) for a in (gj.get('attachments') or [])],
       'jump_url': j.get('jump_url'), 'channel_id': CH}
os.makedirs(W + '/discord', exist_ok=True)
open(W + '/discord/post_voicea_result.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False))
