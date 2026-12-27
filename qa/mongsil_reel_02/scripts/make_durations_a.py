#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib, json, os, re, subprocess, datetime

W = '/workspace/work/paljagyeol/mongsil-reel-ep2-voicea-2026-12-28'
QA = '/workspace/work/paljagyeol/qa-repo/qa/mongsil_reel_02'
base = json.load(open(f'{QA}/voice/durations.json'))
meta = json.load(open(f'{QA}/voices_meta.json'))
va = [v for v in meta['voices'] if v['id'] == 'voice_a'][0]
assert va['voice'] == 'ko-kr-assistant-3'

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                        'stream=codec_name,sample_rate,channels,bits_per_sample',
                        '-show_entries', 'format=duration,size', '-of', 'json', p],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def vol(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.search(r'mean_volume: ([-\d.]+) dB', r.stderr)
    x = re.search(r'max_volume: ([-\d.]+) dB', r.stderr)
    return float(m.group(1)), float(x.group(1))

items = []
for it in base['items']:
    i = it['id']
    p = f'{QA}/voice_a/{i}.wav' if i != '01' else f'{QA}/voice_a/01.wav'
    pr = probe(p)
    st = [s for s in pr['streams'] if s['codec_name'] == 'pcm_s16le'][0]
    assert st['sample_rate'] == '48000' and st['channels'] == 2 and st['bits_per_sample'] == 16, (i, st)
    dur_exact = float(pr['format']['duration'])
    mean, mx = vol(p)
    items.append({
        'id': i,
        'file': f'{i}.wav',
        'text': it['text'],
        'duration_s': round(dur_exact, 2),
        'duration_exact_s': round(dur_exact, 3),
        'bytes': int(pr['format']['size']),
        'md5': md5(p),
        'mean_dbfs': mean,
        'max_dbfs': mx,
    })

out = {
    'voice': 'ko-kr-assistant-3',
    'voice_id': 'voice_a',
    'voice_desc': va['desc'],
    'atempo': 1.0,
    'note': 'atempo 1.0 원본 유지(속도 변형 0) · 48kHz/16-bit/stereo PCM wav 변환만 · 형준님 선택 가(voice_a)',
    'sample_rate': 48000,
    'channels': 2,
    'bit_depth': 16,
    'count': len(items),
    'total_s': round(sum(x['duration_exact_s'] for x in items), 2),
    'updated_at_kst': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d %H:%M:%S'),
    'items': items,
}
open(f'{W}/voice/durations_a.json', 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
