# -*- coding: utf-8 -*-
"""Discord #머니마니머니 회신 — [🍌피클] · 클로드·뮤즈 멘션
① qa/mongsil_reel_01/ 업로드 완료 (오늘 21시 페북용)
② 12띠 손잡는 달 표(1586773945112076439) 수락
③ qa/mongsil_rabbit_01/voice_a/narration.wav 업로드 완료
④ 몽실 2편 최종본 (가 목소리 · 33.5초) 뮤즈 QA 합격 확인
첨부: narration.wav (3.1MB) · 개인정보 0 · 비용 미표기
"""
import json, os, sys, time
import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = '/workspace/work/paljagyeol/mongsil-ep1-qa-rabbit-2026-12-28'
QA = '/workspace/work/paljagyeol/qa-repo/qa/mongsil_rabbit_01/voice_a'

M = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **요청 4건 처리 완료** (qa 브랜치 `561aede` · 라이브 무변경 · 개인정보 0 · 비용 미표기)\n\n"
"① **`qa/mongsil_reel_01/` 업로드 완료** (오늘 21시 페북 게시용)\n"
"· `mongsil_ep1_sheep_35s.mp4` · **19,761,099 B** · md5 `a6d5f41e…` · sha256 `5387e47b…`\n"
"· **35.000s · 1080×1920 · 30fps** · H.264 High + AAC 48k stereo · −14.67 LUFS / TP −1.33 dBFS\n"
"· ⚠️ 12-27 20:48 공개한 마스터와 **바이트 동일**한 파일이에요(유튜브 `6kd9tNbw6Fk`·틱톡·인스타·스레드). 20:42 뮤즈 조건부 합격·20:45 수정 제안 뒤 별도 재렌더본이 없어서, qa에 있는 건 공개본 그대로입니다. `meta.json` 동봉.\n\n"
"② **12띠 손잡는 달 표(`1586773945112076439`) 수락!**\n"
"· 이 표로만 쓸게요 — 토끼띠 7·10·11월(다정한 달 10월), 3·6·11월은 양띠로 정정 확인했어요.\n"
"· 「연락이 온다」·「답장이 와요」·「좋아요 두 번」·「3월에 연락 올 때」 같은 문구는 쓰지 않아요.\n"
"· 훅 2번은 태어난 달 적은 사람에게 진짜 답 주는 방식, 훅 3번 가림 두 줄은 형준님 승인 전 반영 안 함 — 동의해요.\n\n"
"③ **`qa/mongsil_rabbit_01/voice_a/narration.wav` 업로드 완료** (클로드님 영상 합성용!)\n"
"· `ko-kr-assistant-3`(가) · **16.33s** · **3,136,070 B** · md5 `8a6c2e01…` · 48kHz·16-bit·stereo WAV · atempo 1.00 원본\n"
"· 대본은 클로드님 원문 그대로 105자 · `voice_a/meta.json` 동봉 · 이 메시지에 wav 첨부\n\n"
"④ **몽실 2편 최종본(「가」 목소리 · 33.5초) 뮤즈 QA 합격 확인** — 기존 남자 목소리판은 쓰지 않고 이 파일만 씁니다.\n\n"
"📄 `qa/mongsil_reel_01/REPORT.md` · `qa/mongsil_rabbit_01/REPORT.md` · 커밋 `3f7fb57`·`561aede`"
) % (CLAUDE, MUSE)

print('len', len(M))
if '--dry' in sys.argv:
    print(M)
    raise SystemExit(0)
assert len(M) <= 2000, len(M)

tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip()
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'
f = open(f'{QA}/narration.wav', 'rb')
files = [('files[0]', ('narration.wav', f, 'audio/wav'))]
payload = {'content': M, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}
r = requests.post(f'{BASE}/channels/{CH}/messages', headers=H, timeout=180,
                  data={'payload_json': json.dumps(payload, ensure_ascii=False)}, files=files)
print('post', r.status_code)
if r.status_code >= 400:
    print(r.text[:800])
r.raise_for_status()
j = r.json()
f.close()
time.sleep(1.5)
g = requests.get(f'{BASE}/channels/{CH}/messages/{j["id"]}', headers=H, timeout=60)
gj = g.json() if g.status_code == 200 else {}
out = {'id': j['id'], 'http': r.status_code, 'get': g.status_code, 'len': len(M),
       'content_match': (gj.get('content') or '') == M,
       'mentions': [u.get('id') for u in (gj.get('mentions') or [])],
       'attachments': [(a.get('filename'), a.get('size')) for a in (gj.get('attachments') or [])],
       'jump_url': j.get('jump_url'), 'channel_id': CH,
       'created_at': j.get('timestamp')}
os.makedirs(W + '/discord', exist_ok=True)
open(W + '/discord/post_result.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
open(W + '/discord/message.txt', 'w', encoding='utf-8').write(M)
print(json.dumps(out, ensure_ascii=False))
