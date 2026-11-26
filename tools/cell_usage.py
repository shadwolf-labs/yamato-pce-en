"""Per save state: which 64-word VRAM cells are in use (visible BAT, tiles it shows, SAT, sprite patterns)."""
import struct, sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vram_survey import snap
def cells(path):
    v, r, sat = snap(path); used = bytearray(512)
    mwr = r[9]; bw = (32, 64, 128, 128)[(mwr >> 4) & 3]; bh = 64 if mwr & 0x40 else 32
    bxr, byr = r[7] & 0x3FF, r[8] & 0x1FF; h = (r[13] & 0x1FF) + 1; w = ((r[11] & 0x7F) + 1) * 8
    for ry in range(byr // 8, (byr + h + 7) // 8 + 1):
        for rx in range(bxr // 8, (bxr + w + 7) // 8 + 1):
            a = (ry % bh) * bw + (rx % bw); used[a >> 6] = 1; t = v[a] & 0x7FF; used[(t * 16) >> 6] = 1
    for k in range(r[19], r[19] + 256, 64): used[(k >> 6) & 511] = 1
    for i in range(64):
        y, x, p, at = sat[i*4:i*4+4]
        if not (y or x or p or at): continue
        cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]
        for k in range(cw * ch): used[(((p & 0x7FE) >> 1) + k) & 511] = 1
    return used, v
if __name__ == '__main__':
    files = sys.argv[1:]
    inter = None
    for f in files:
        u, v = cells(f)
        zero = [all(x == 0 for x in v[c*64:(c+1)*64]) for c in range(512)]
        print(os.path.basename(f), 'used', sum(u), 'free', 512 - sum(u))
        inter = [not a for a in u] if inter is None else [i and not a for i, a in zip(inter, u)]
    print('free in all:', [hex(c*64) for c in range(512) if inter[c]])
