# -*- coding: utf-8 -*-
import json, os, pathlib, urllib.request, sys
W = pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27')
CH = '1583846102665404506'
tok = os.environ.get('DISCORD_BOT_TOKEN','').strip()
assert tok
auth = tok if tok.startswith('Bot ') else 'Bot '+tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (paljagyeol-qa, 1.0)'}
def get(url):
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode('utf-8'))
msgs = get(f'https://discord.com/api/v10/channels/{CH}/messages?limit=60')
allm = {m['id']: m for m in msgs}
MID='1586555901903642724'
if MID not in allm:
    try:
        allm[MID]=get(f'https://discord.com/api/v10/channels/{CH}/messages/{MID}')
    except Exception as e:
        print('specific fetch err', e)
out = []
for m in sorted(allm.values(), key=lambda x: int(x['id'])):
    out.append({
      'id': m['id'], 'ts': m.get('timestamp'), 'author': (m.get('author') or {}).get('username'),
      'author_id': (m.get('author') or {}).get('id'),
      'content': m.get('content') or '',
      'attachments': [{'filename':a['filename'],'size':a['size'],'url':a['url'],'id':a.get('id')} for a in m.get('attachments',[])],
      'reply_to': (m.get('message_reference') or {}).get('message_id'),
    })
(W/'discord'/'recent_messages.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
for m in out:
    if m['id'] >= '1586545000000000000':
        print('='*8, m['id'], m['ts'], m['author'])
        print(m['content'][:2500])
        for a in m['attachments']: print('  ATTACH:', a['filename'], a['size'], a['url'][:120])
