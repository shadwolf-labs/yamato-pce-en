"""Collect the Subtitle Edit transcripts (voice_clips/sceneNN_*.srt) into script/voice_ja.json."""
import os, re, json, sys
folder = sys.argv[1]; vc = os.path.join(folder, 'voice_clips')
def t(s): h, m, rest = s.split(':'); sec, ms = rest.split(','); return int(h)*3600 + int(m)*60 + int(sec) + int(ms)/1000
out = []
for fn in sorted(f for f in os.listdir(vc) if f.startswith('scene') and f.endswith('.srt')):
    txt = open(os.path.join(vc, fn), encoding='utf-8-sig').read().replace('\r', '')
    for blk in re.split(r'\n\s*\n', txt.strip()):
        ls = blk.strip().split('\n')
        if len(ls) < 3: continue
        a, b = ls[1].split(' --> ')
        out.append(dict(scene=fn[:-4], n=int(ls[0]), start=round(t(a), 3), end=round(t(b), 3), ja=' '.join(ls[2:]).strip()))
json.dump(out, open(os.path.join(folder, 'script/voice_ja.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
import collections; c = collections.Counter(x['scene'] for x in out)
print(len(out), 'lines;', sum(len(x['ja']) for x in out), 'chars'); print(dict(c))
