"""Read Geargrafx save states taken during one scene and work out what that scene uses:
video memory (BAT, tiles it references, sprite patterns, SAT, anything that changed between
states), sprite table slots, sprite palettes, screen size, and sprites crossing the subtitle band.
usage: vram_survey.py <folder> <sceneNN>  (states: work/survey/sceneNN_*.state) -> work/survey/sceneNN.json"""
import sys, os, glob, json, struct
VRAM, VDC, SAT = 298087, 363627, 363667
def snap(path):
    s = open(path, 'rb').read()
    v = struct.unpack('<32768H', s[VRAM:VRAM + 65536]); r = struct.unpack('<20H', s[VDC:VDC + 40])
    sat = struct.unpack('<256H', s[SAT:SAT + 512]); return v, r, sat
def analyse(root, key):
    files = sorted(glob.glob(os.path.join(root, f'work/survey/{key}_*.state')), key=lambda f: int(f.rsplit('_', 1)[1].split('.')[0]))
    used = bytearray(32768); prev = None; info = {'states': len(files), 'satb': set(), 'h': set(), 'w': set(), 'cr': set(),
                                                     'maxsat': -1, 'pals': set(), 'band': 0}
    for f in files:
        v, r, sat = snap(f)
        mwr = r[9]; bw = (32, 64, 128, 128)[(mwr >> 4) & 3]; bh = 64 if mwr & 0x40 else 32
        bxr, byr = r[7] & 0x3FF, r[8] & 0x1FF
        h0 = (r[13] & 0x1FF) + 1; w0 = ((r[11] & 0x7F) + 1) * 8
        info.setdefault('scroll', set()).add((bxr, byr))
        for ry in range(byr // 8, (byr + h0 + 7) // 8 + 1):
            for rx in range(bxr // 8, (bxr + w0 + 7) // 8 + 1):
                a = (ry % bh) * bw + (rx % bw)
                used[a] = 1; t = v[a] & 0x7FF
                for k in range(t * 16, t * 16 + 16): used[k & 0x7FFF] = 1
        sb = r[19]; info['satb'].add(sb)
        for k in range(sb, sb + 256): used[k & 0x7FFF] = 1
        h = (r[13] & 0x1FF) + 1; w = ((r[11] & 0x7F) + 1) * 8
        info['h'].add(h); info['w'].add(w); info['cr'].add(r[5] & 0xC0)
        rows = [0] * 512
        for i in range(64):
            y, x, p, at = sat[i*4:i*4+4]
            y &= 0x3FF; x &= 0x3FF
            cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]
            addr = (p & 0x7FE) << 5
            if y or x or p or at:
                for k in range(addr, addr + cw * ch * 64): used[k & 0x7FFF] = 1
            if 64 - ch * 16 < y < 64 + h and 32 - cw * 16 < x < 32 + w:
                info['maxsat'] = max(info['maxsat'], i); info['pals'].add(at & 15)
                for yy in range(y - 64, y - 64 + ch * 16):
                    if 0 <= yy < 512: rows[yy] += cw
        info['band'] = max(info['band'], max(rows[h - 40:h]))
        if prev is not None:
            for k in range(32768):
                if v[k] != prev[k]: used[k] = 1
        prev = v
    free = [b for b in range(512) if not any(used[b * 64:(b + 1) * 64])]       # 64-word sprite cells
    out = {k: sorted(x) if isinstance(x, set) else x for k, x in info.items()}; out['scroll'] = sorted(info.get('scroll', []))
    out['free_cells'] = [b * 64 for b in free]; out['nfree'] = len(free)
    json.dump(out, open(os.path.join(root, f'work/survey/{key}.json'), 'w'))
    return out
if __name__ == '__main__':
    print(analyse(sys.argv[1], sys.argv[2]))
