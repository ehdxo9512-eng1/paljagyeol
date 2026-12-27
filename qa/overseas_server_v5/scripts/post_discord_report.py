# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 + 캡처 8장 (개인정보·실제 손님 데이터 0)."""
import json
import os
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = '/workspace/work/paljagyeol/overseas-server-v5-2026-12-27'
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip(); assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'

M1 = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **해외 v5 — 수정 4건 + 사실 확인 2건 + 주문번호 한 줄 — 라이브 무변경 · 98 PASS/0 FAIL**\n\n"
"■ **1. 사실 확인 ① 30일 기준일 = 결제 완료 시각 `paid_at`**\n"
"· app.py **255행** `base = paid_at or created_at` → **259행** `(now-base) >= 30일` (라이브 207·211행 동일)\n"
"· 라이브 env `REPORT_RETENTION_DAYS=30` · 시간당 파기 db.py 645행 `COALESCE(paid_at, created_at)`\n"
"· 발송일·받은 날·첫 열람 아님 · **재발송·발송 지연에도 기준 불변(리셋 없음)**\n\n"
"■ **2. 사실 확인 ② 주문번호 두 줄 꺾임 = 가상 번호 때문**\n"
"· 실제 `payment_id` = `lt-`+16hex **19자**(라이브 9건 전부) · 코드상 최대 `pj-`+24hex **27자**\n"
"· 390px 값 폭 211px: 19자 124px · 27자 184px → **둘 다 한 줄**. v4 가상 `PAY-` 29자만 2줄이었음\n"
"· 해외 분기 `.v.oid` **12px · white-space:nowrap** 적용 → 29자도 한 줄 · 넘침 0\n\n"
"■ **3. 수정 4건**\n"
"· `report_hold` ja/en: **hold.p1 제거** → 「전액 환불」 **1회** · 하단 환불 화면 이름표 그대로 **事業者名·事業者登録番号 2행**(한글 0 · 한글 값 4행은 표기 대기로 뺌)\n"
"· `report.html` **Copy link**: `<button>` 이 UA Arial(실제 FreeSerif)을 쓰던 원인 → `.main` font-family:inherit → **Noto Sans**(#screenBtn 과 같음)\n"
"· **해외 #errBox**: 서버 한국어 대신 `report.err.retry_fail / refund_fail / regen_fail` · `render()` 뒤 표시(이전엔 바로 숨겨졌음) · 실제 클릭 6/6 PASS\n\n"
"■ **4. 검증**\n"
"· 98 PASS/0 FAIL · 390×844 캡처 8장(+오류 2): 넘침 0 · 한글 0 · 에러 0 (첨부)\n"
"· KO 회귀 **22/22 v4 와 0바이트 동일** · 바뀐 파일 4개(report.html·report_hold.html·mail_i18n.py·app.py)\n"
"· 오류 코드 표 = `qa/error_codes.json` (번호별 문구 원하면 이 코드로)\n\n"
"📄 `qa/overseas_server_v5/` (REPORT·DIFF 171줄·캡처) · **라이브 무변경**"
) % (CLAUDE, MUSE)

FILES = [
    'qa/captures/ja_report_390.png',
    'qa/captures/en_report_390.png',
    'qa/captures/ja_report_hold_city_390.png',
    'qa/captures/en_report_hold_city_390.png',
    'qa/captures/ja_report_hold_review_390.png',
    'qa/captures/en_report_hold_review_390.png',
    'qa/captures/en_report_oid27_390.png',
    'qa/captures/en_report_err_390.png',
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
           'jump_url': j.get('jump_url'), 'channel_id': CH}
    os.makedirs(W + '/discord', exist_ok=True)
    for dst in (W + '/discord/post_result.json', W + '/qa/post_result.json'):
        open(dst, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False))
finally:
    for p in opened:
        try:
            open(p, 'rb').close()
        except Exception:
            pass
