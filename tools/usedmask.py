"""Video-memory pairs (128 words) a scene really uses, from save states of the ORIGINAL disc:
any pair the whole screen map or a sprite refers to in any state, the map and sprite table
themselves, and any pair whose contents change between states (the game loading a shot).
usage: usedmask.py <tag> [out.txt]   (states work/survey/<tag>_NNN.state)"""
import sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vram_survey import snap
def pairs(v, r, sat):
    u = set(); mwr = r[9]; bw = (32, 64, 128, 128)[(mwr >> 4) & 3]; bh = 64 if mwr & 0x40 else 32
    for a in range(bw * bh): u.add(a >> 7); u.add((v[a] & 0x7FF) >> 3)
    sb = r[19]
    for k in range(sb, sb + 256, 128): u.add((k & 0x7FFF) >> 7)
    for i in range(64):
        y, x, p, at = sat[i*4:i*4+4]
        if y or x or p or at:
            cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]
            addr = (p & 0x7FE) << 5
            for k in range(addr, addr + cw * ch * 64, 64): u.add((k & 0x7FFF) >> 7)
    return u
if __name__ == '__main__':
    tag = sys.argv[1]
    fs = sorted(glob.glob(f'work/survey/{tag}_*.state'))
    ref, chg, prev = set(), set(), None
    for f in fs:
        v, r, sat = snap(f); s = pairs(v, r, sat); new = s - ref; ref |= s
        c = set()
        if prev:
            c = {p for p in range(256) if v[p*128:(p+1)*128] != prev[p*128:(p+1)*128]}
        print(os.path.basename(f), 'ref', len(s), 'new', len(new), 'changed', len(c), 'mwr %02X byr %d' % (r[9], r[8] & 0x1FF))
        chg |= c; prev = v
    tot = ref | chg
    print('referenced', len(ref), 'changed', len(chg), 'union', len(tot), 'free', 256 - len(tot))
    print('free pairs', sorted(set(range(256)) - tot))
    if len(sys.argv) > 2:
        m = bytearray(64)
        for p in tot: m[p >> 2] |= 3 << (2 * (p & 3))
        open(sys.argv[2], 'w').write(m.hex(' ').upper()); print('wrote', sys.argv[2])
