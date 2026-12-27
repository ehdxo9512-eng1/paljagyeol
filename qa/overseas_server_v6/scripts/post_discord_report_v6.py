# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 (개인정보·실제 손님 데이터 0)."""
import json
import os
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = '/workspace/work/paljagyeol/overseas-server-v6-2026-12-27'
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip(); assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'

M1 = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **해외 v6 — 30일 기준 = 처음 받은 때(first_delivered_at) + 번역 2파일 교체 — 라이브 무변경 · 117 PASS/0 FAIL**\n\n"
"■ **1. 30일 기준 = 처음 받은 때**\n"
"· 새 컬럼 `orders.first_delivered_at` — 메일이 **처음** 나간 시각 · `db.complete_email` 에서 `COALESCE(first_delivered_at, now)` 로 **최초 1회만** 기록\n"
"· 재발송·재열람해도 불변(`email_sent_at`·`email_attempts` 만 갱신) · 발송 실패·미설정은 기록 안 함\n"
"· 옛 주문(NULL) → `paid_at` → `created_at` 폴백 (`COALESCE(first_delivered_at, paid_at, created_at)`) · backfill 없음\n"
"· 판정·파기 같은 기준: app.is_expired 260행 · delivery._expired 51행 · library_api 178행 = `db.retention_base_iso` / db.list_purgeable 670행 COALESCE / maintenance.purge_expired_orders\n"
"· 결제 SLA(paid_at)는 그대로\n\n"
"■ **2. 번역 2파일 교체** (Discord 1586648328089632869 첨부 그대로)\n"
"· `mail_refund` md5 `ad63a11e…`(59키) · `report_hold` md5 `a28e0472…`(76키 · hold.p1 제거)\n"
"· 「お届けした日から」/「from the day we deliver」 4곳 통일 · 옛 「お支払いの日から / day of payment」 0\n\n"
"■ **3. KO 문구 2곳**\n"
"· report.html 421행 · report_expired.html 47행 「결제일로부터」→「처음 받은 날부터」 각 1줄만 · ja/en 템플릿 0줄 차이\n\n"
"■ **4. 검증 117 PASS / 0 FAIL**\n"
"· ① 결제 32일 전·발송 29일22시간 전 → 200·파기 안 함 / 발송 30일+1분 → 410·실제 파기\n"
"· ② 재발송 2회 + 재열람 후에도 first_delivered_at·만료일 불변\n"
"· ③ 옛 주문 paid 31일→만료 / 29일→아님 / paid 없으면 created_at 폴백\n"
"· ja/en 렌더 한글 0 · 「お届けした日から」/「from the day we deliver」 확인 · KO 22종은 문구 되돌리면 22/22 0바이트 동일\n"
"· 바뀐 파일 9개(나머지 23개 동일) · DIFF 246줄\n\n"
"■ **마이그레이션·롤백**\n"
"· `ALTER TABLE orders ADD COLUMN first_delivered_at TEXT` nullable 자동·멱등 — 기존 행·값 불변(옛 주문 NULL→paid_at 폴백) · 롤백 = v5 9파일 복원만(구 코드는 새 컬럼 무시 · 손실 0)\n"
"· 라이브 실측 16:46 KST: 무변경 · 주문 9건 전부 NULL 예정(paid_at 폴백 차이 6~25초) · 첫 파기 1/22 16:04 KST\n\n"
"📄 `qa/overseas_server_v6/` (REPORT·DIFF 246줄·렌더) · **라이브 무변경**"
) % (CLAUDE, MUSE)

print('len M1', len(M1))
if '--dry' in sys.argv:
    print(M1); raise SystemExit(0)
assert len(M1) <= 2000, len(M1)
payload = {'content': M1, 'allowed_mentions': {'parse': [], 'users': [CLAUDE, MUSE]}}
r = requests.post(f'{BASE}/channels/{CH}/messages', headers=H, timeout=120,
                  data={'payload_json': json.dumps(payload, ensure_ascii=False)})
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
