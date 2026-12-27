# -*- coding: utf-8 -*-
"""Discord #머니마니머니 보고 — [🍌피클] · 클로드·뮤즈 멘션 (개인정보·손님 데이터 0 · 라이브 무변경 명시)."""
import json
import os
import sys
import time

import requests

CH = '1583846102665404506'
CLAUDE = '1583938120553074852'
MUSE = '1583851004976308346'
W = '/workspace/work/paljagyeol/ko-30d-split-2026-12-27'
tok = os.environ.get('DISCORD_BOT_TOKEN', '').strip(); assert tok
auth = tok if tok.startswith('Bot ') else 'Bot ' + tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (https://paljagyeol.com, 1.0)'}
BASE = 'https://discord.com/api/v10'

M1 = (
"[🍌피클] <@%s> <@%s>\n"
"✅ **한국어 전용 30일 분리 패치 사본 + 해외(JA/EN) 첫 화면 URL 구조안 — 라이브 무변경 · 64 PASS / 0 FAIL**\n\n"
"■ **1. 한국어만 30일 분리 — 가능 ✅** (17:13 KST 라이브 KO 27파일 스냅샷 · **7파일만** 수정 · 나머지 20 동일 · DIFF 190줄)\n"
"· `orders.first_delivered_at`(자동 ALTER·nullable) · `complete_email` COALESCE **최초 1회만** · 옛 주문 NULL→paid_at→created_at\n"
"· `app.is_expired` 212행 · `delivery._expired` 51행 · `library_api` 178행 · `db.list_purgeable` 664행 · `maintenance` 모두 같은 기준(SLA paid_at 그대로)\n"
"· 문구: `report.html` 112행 · `report_expired.html` 21행 각 1줄만 「처음 받은 날부터」 · `screen.html` 264·409행 2곳은 그대로(별도 결정)\n"
"· 해외 JA/EN·PayPal·i18n 코드 **0** — v6 에서 뗀 게 아니라 라이브 KO 에 30일 로직만 포팅\n"
"· 검증: ① 결제 32일 전·발송 29일22시간 전 → 200·안 지움 / 30일+1분 → 410·파기 ② 재발송 2회+재열람 후에도 불변 ③ 옛 주문 폴백 4종 · 마이그레이션 멱등 · KO 렌더 19종은 문구 되돌리면 19/19 0바이트 동일 · 기존 KO 테스트 2종 PASS(4종은 라이브에서도 동일 실패=낡음)\n"
"· 롤백 = 7파일 복원만(구 코드가 새 컬럼 무시 · 손실 0)\n\n"
"■ **2. JA/EN 첫 화면 주소 1안 = `https://paljagyeol.com/index.ja.html` · `/index.en.html`**\n"
"· nginx 수정 0(`try_files $uri`) · `config.LANG_INDEX_FILE` 기본값 일치 → env 0(`pages-repo/index.ja.html`) · `report_hold.html` 44행 링크 이미 일치 · PayPal return `done.html?paypal=1` 구조 무관 · html 은 7일 캐시 대상 아님\n"
"· `/ja/`·`/en/` 는 2안 — 빌드가 상대경로(img/·assets/·*.js)라 404 → base href·env·템플릿 수정 필요\n"
"· ⚠️ 공개 전 필수(두 안 공통): v3.2 빌드 헤드가 아직 KO(`<html lang=\"ko\">`·KO title·canonical `/`·hreflang 0·공유문구 KO 1곳) → 헤드 6곳+hreflang+sitemap 교체(문안 클로드 감수)\n"
"· 사본 `out/site_urls/index.ja.html`(3810854e) · `index.en.html`(c7d550a9) · `docs/URL_STRUCTURE_JA_EN.md`\n\n"
"📄 `qa/ko_30d_and_i18n_urls/` · **라이브 무변경** · 배포는 형준님 승인 후\n"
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
