"""Save states of the ORIGINAL disc through one scene (work/survey/<tag>_NNN.state, every STEP frames,
the first FIRST frames before the scene clock's 0) -> work/safepairs/<sceneNN>.json: per state its time,
the pairs the scene shows or refers to (every screen position the scene scrolls to, sprites, sprite table)
and the pairs that changed since the state before. subs.py picks each cue's safe pairs from it.
usage: safesurvey.py <tag> <sceneNN> <offset seconds of state 0> <step frames>"""
import sys, glob, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vram_survey import snap
tag, key, t0, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
fs = sorted(glob.glob(f'work/survey/{tag}_*.state')); S = [snap(f) for f in fs]
scr = set((s[1][7] & 0x3FF, s[1][8] & 0x1FF) for s in S)
def pr(v, r, sat):
    u = set(); bw = (32, 64, 128, 128)[(r[9] >> 4) & 3]; bh = 64 if r[9] & 0x40 else 32
    h0 = (r[13] & 0x1FF) + 1; w0 = ((r[11] & 0x7F) + 1) * 8
    for bx, by in scr:
        for ry in range(by // 8, (by + h0 + 7) // 8 + 1):
            for rx in range(bx // 8, (bx + w0 + 7) // 8 + 1):
                a = (ry % bh) * bw + (rx % bw); u.add(a >> 7); u.add((v[a] & 0x7FF) >> 3)
    sb = r[19]; u.add((sb & 0x7FFF) >> 7); u.add(((sb + 255) & 0x7FFF) >> 7)
    for i in range(64):
        y, x, p, at = sat[i*4:i*4+4]
        if y or x or p or at:
            cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]; ad = (p & 0x7FE) << 5
            for k in range(ad, ad + cw * ch * 64, 64): u.add((k & 0x7FFF) >> 7)
    return sorted(u)
out = {'w': max(((s[1][11] & 0x7F) + 1) * 8 for s in S), 't': [round(t0 + k * step / 60, 3) for k in range(len(S))], 'ref': [pr(*s) for s in S],
       'chg': [[]] + [[p for p in range(256) if S[k][0][p*128:(p+1)*128] != S[k-1][0][p*128:(p+1)*128]] for k in range(1, len(S))],
       'zero': [[p for p in range(256) if not any(s[0][p*128:(p+1)*128])] for s in S]}
json.dump(out, open(f'work/safepairs/{key}.json', 'w')); print(key, len(S), 'states, scrolls', sorted(scr))
