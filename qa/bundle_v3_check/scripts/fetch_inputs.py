# -*- coding: utf-8 -*-
import hashlib, json, os, pathlib, urllib.request, sys
W = pathlib.Path('/workspace/work/paljagyeol/bundle-v3-check-2026-12-27'); IN = W/'inputs'
CH = '1583846102665404506'
tok = os.environ.get('DISCORD_BOT_TOKEN','').strip(); auth = tok if tok.startswith('Bot ') else 'Bot '+tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (paljagyeol-qa, 1.0)'}
def get(url):
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode('utf-8'))
def dl(url, dst):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 paljagyeol-qa'})
    with urllib.request.urlopen(req, timeout=180) as r: data = r.read()
    dst.write_bytes(data); return data
targets = {'bundle_v3':'1586577345240764447', 'lang_v3':'1586580379622580265'}
meta = {}
for label, mid in targets.items():
    m = get(f'https://discord.com/api/v10/channels/{CH}/messages/{mid}')
    meta[label] = {'message_id':mid,'ts':m['timestamp'],'author':m['author']['username'],'content':m['content'],'attachments':[]}
    print('='*10, label, mid, m['timestamp'], m['author']['username'])
    print(m['content'])
    for a in m.get('attachments', []):
        data = dl(a['url'], IN/a['filename'])
        d = {'filename':a['filename'],'size':len(data),'md5':hashlib.md5(data).hexdigest(),'sha256':hashlib.sha256(data).hexdigest()}
        meta[label]['attachments'].append(d); print('  ATTACH', d)
(W/'discord'/'inputs_meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
msgs = get(f'https://discord.com/api/v10/channels/{CH}/messages?limit=40')
out = [{'id':m['id'],'ts':m.get('timestamp'),'author':(m.get('author') or {}).get('username'),'author_id':(m.get('author') or {}).get('id'),'content':m.get('content') or '','attachments':[{'filename':a['filename'],'size':a['size'],'url':a['url']} for a in m.get('attachments',[])],'reply_to':(m.get('message_reference') or {}).get('message_id')} for m in sorted(msgs, key=lambda x:int(x['id']))]
(W/'discord'/'recent_messages.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
for m in out:
    print('-'*6, m['id'], m['ts'], m['author'], 'REPLY:'+str(m['reply_to']) if m['reply_to'] else '')
    print(m['content'][:3000])
    for a in m['attachments']: print('  ATTACH:', a['filename'], a['size'])
