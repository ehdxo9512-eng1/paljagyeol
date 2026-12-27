# -*- coding: utf-8 -*-
import hashlib, json, os, pathlib, urllib.request
W = pathlib.Path('/workspace/work/paljagyeol/ny-lang-2026-12-27'); IN = W/'inputs'
CH = '1583846102665404506'
tok = os.environ.get('DISCORD_BOT_TOKEN','').strip(); auth = tok if tok.startswith('Bot ') else 'Bot '+tok
H = {'Authorization': auth, 'User-Agent': 'DiscordBot (paljagyeol-qa, 1.0)'}
def get_msg(mid):
    req = urllib.request.Request(f'https://discord.com/api/v10/channels/{CH}/messages/{mid}', headers=H)
    with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read().decode('utf-8'))
def dl(url, dst):
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0 paljagyeol-qa'})
    with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
    dst.write_bytes(data); return data
meta = {}
for label, mid in [('v1','1586555901903642724'), ('v2','1586560871071490089')]:
    m = get_msg(mid); meta[label] = {'message_id':mid,'ts':m['timestamp'],'author':m['author']['username'],'content':m['content'],'attachments':[]}
    for a in m.get('attachments', []):
        data = dl(a['url'], IN/a['filename'])
        d = {'filename':a['filename'],'size':len(data),'md5':hashlib.md5(data).hexdigest(),'sha256':hashlib.sha256(data).hexdigest()}
        meta[label]['attachments'].append(d)
        print(label, d['filename'], d['size'], d['md5'])
(W/'discord'/'inputs_meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
