# -*- coding: utf-8 -*-
import hashlib, json, os, pathlib, urllib.request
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
meta={}
for label, mid in [('bundle_v2','1586574611376513076'),('lang_v3_1','1586581211541930036')]:
    m=get(f'https://discord.com/api/v10/channels/{CH}/messages/{mid}'); meta[label]={'message_id':mid,'ts':m['timestamp'],'author':m['author']['username'],'content':m['content'],'attachments':[]}
    for a in m.get('attachments',[]):
        if a['filename'].startswith('index_bundle_v2') or a['filename'].startswith('newyear_lang_v3_1'):
            data=dl(a['url'], IN/a['filename']); d={'filename':a['filename'],'size':len(data),'md5':hashlib.md5(data).hexdigest()}; meta[label]['attachments'].append(d); print(label, d)
(W/'discord'/'inputs_meta_extra.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
