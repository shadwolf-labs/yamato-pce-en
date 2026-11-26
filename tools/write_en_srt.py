"""Write voice_clips/<scene>.en.srt from script/voice_ja.json + tools/voice_en.py.
'||' in an English line splits one transcribed line into parts, timed by length. Also writes
script/voice_subs.json (the timed English cues the in-game subtitle engine uses)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_en as V
folder = sys.argv[1]
v = json.load(open(os.path.join(folder, 'script/voice_ja.json'), encoding='utf-8'))
def ts(t): ms = int(round(t * 1000)); return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
cues = {}
for x in v:
    en = V.E[(int(x['scene'][5:7]), x['n'])]
    rt = getattr(V, 'RETIME', {}).get((int(x['scene'][5:7]), x['n']))
    if rt: x = dict(x, start=rt[0], end=rt[1])
    if not en: continue
    lag = lambda t: getattr(V, 'LAG', {}).get((int(x['scene'][5:7]), round(t, 2)), 0)
    if en in getattr(V, 'TIMED', {}):
        for t0, t1, w in V.TIMED[en]:
            c = dict(start=round(t0, 3), end=round(t1, 3), en=w, ja=x['ja'])
            if lag(t0): c['lag'] = lag(t0)
            cues.setdefault(x['scene'], []).append(c)
        continue
    parts = [p.strip() for p in en.split('||')]; tot = sum(len(p) for p in parts); t = x['start']
    for p in parts:
        dur = (x['end'] - x['start']) * len(p) / tot
        c = dict(start=round(t, 3), end=round(t + dur, 3), en=p, ja=x['ja'])
        if lag(t): c['lag'] = lag(t)
        cues.setdefault(x['scene'], []).append(c); t += dur
for sc, cs in cues.items():
    with open(os.path.join(folder, 'voice_clips', sc + '.en.srt'), 'w', encoding='utf-8') as f:
        for i, c in enumerate(cs, 1): f.write(f"{i}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['en']}\n\n")
json.dump(cues, open(os.path.join(folder, 'script/voice_subs.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(cues), 'scenes', sum(len(c) for c in cues.values()), 'cues', 'max len', max(len(c['en']) for cs in cues.values() for c in cs))
