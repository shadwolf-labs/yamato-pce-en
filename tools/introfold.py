"""English fold-in for the attract-mode intro logo. Before the 宇宙戦艦 / ヤマト logo settles over the
ship (intrologo.py, VRAM $7000) it swings up from flat in 6 pre-drawn frames: 4 sprite-RLE blocks of 64
cells each at disc $6B877/$6BDE0/$6C2E9/$6C72F (scene code at bank $68 $69C3-$6A62 unpacks them to VRAM
$3000/$4000/$5000/$6000). Every frame row is a copy of one row of the full logo (bottom-anchored, x 48-175,
y 56-183); ROWS below records that mapping, measured against the Japanese frames. We redraw each frame
from the English logo already packed at $6CC27 by intrologo.py (so run after it) and re-pack each block in
place; all four get smaller. Cells $6000/$6040/$6400/$6440/$6800 are star sprites and are left alone."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprrle
SRCS = [0x6B877, 0x6BDE0, 0x6C2E9, 0x6C72F, 0x6CC27]
LOGO = 0x6CC27
XS = [0x50, 0x70, 0x90, 0xB0]
# per frame: list of (SAT y, first pattern word, attr) for the 4 columns (pattern +$20 per column)
FR = [[(0xd8, 0x180, 0x1180)],
      [(0xb8, 0x190, 0x3180)],
      [(0xb8, 0x188, 0x1180), (0xd8, 0x200, 0x1180)],
      [(0xa8, 0x20c, 0x180), (0xb8, 0x210, 0x3180)],
      [(0x98, 0x288, 0x1180), (0xb8, 0x290, 0x3180)],
      [(0x88, 0x304, 0x180), (0x98, 0x308, 0x1180), (0xb8, 0x310, 0x3180)]]
FINAL = [(0x78, 0x380, 0x3180), (0xb8, 0x390, 0x3180)]
ROWS = [(100, [9, 15, 19, 21, 26, 32, 38, 39, 46, 48, 51, 57, 60, 67, 68, 76, 78, 80, 86, 90, 97, 98, 104, 108, 110, 116, 120, 127]), (80, [9, 10, 15, 17, 19, 21, 25, 27, 29, 32, 35, 38, 39, 40, 46, 47, 48, 51, 55, 57, 59, 60, 65, 67, 68, 70, 76, 77, 78, 80, 85, 86, 89, 90, 93, 97, 98, 99, 104, 106, 108, 110, 114, 116, 117, 120, 121, 127]), (64, [9, 10, 11, 15, 17, 19, 20, 21, 25, 26, 28, 31, 32, 35, 36, 38, 39, 40, 41, 46, 47, 48, 49, 51, 55, 57, 58, 59, 60, 65, 66, 67, 68, 70, 71, 76, 77, 78, 79, 80, 85, 86, 87, 89, 90, 93, 96, 97, 98, 99, 101, 104, 106, 108, 109, 110, 114, 116, 117, 118, 120, 121, 124, 127]), (52, [9, 10, 11, 15, 16, 17, 19, 20, 21, 22, 26, 27, 28, 29, 30, 32, 35, 36, 38, 39, 40, 41, 44, 46, 47, 48, 49, 51, 52, 55, 57, 58, 59, 60, 61, 65, 66, 67, 68, 70, 71, 72, 76, 77, 78, 79, 80, 82, 85, 86, 87, 89, 90, 91, 93, 96, 97, 98, 99, 101, 102, 104, 106, 108, 109, 110, 111, 114, 116, 117, 118, 120, 121, 122, 124, 127]), (40, [9, 10, 11, 13, 15, 16, 17, 19, 20, 21, 22, 25, 26, 27, 28, 29, 30, 32, 33, 35, 36, 38, 39, 40, 41, 42, 44, 46, 47, 48, 49, 51, 52, 53, 55, 57, 58, 59, 60, 61, 63, 65, 66, 67, 68, 70, 71, 72, 73, 76, 77, 78, 79, 80, 82, 83, 85, 86, 87, 89, 90, 91, 92, 93, 96, 97, 98, 99, 101, 102, 103, 104, 106, 108, 109, 110, 111, 112, 114, 116, 117, 118, 120, 121, 122, 123, 124, 127]), (28, [9, 10, 11, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 38, 39, 40, 41, 42, 44, 45, 46, 47, 48, 49, 51, 52, 53, 54, 55, 57, 58, 59, 60, 61, 63, 64, 65, 66, 67, 68, 70, 71, 72, 73, 74, 76, 77, 78, 79, 80, 82, 83, 84, 85, 86, 87, 89, 90, 91, 92, 93, 95, 96, 97, 98, 99, 101, 102, 103, 104, 105, 106, 108, 109, 110, 111, 112, 114, 115, 116, 117, 118, 120, 121, 122, 123, 124, 125, 127])]

def cells(fr):
    out = []
    for y, p0, at in fr:
        for i, x in enumerate(XS):
            p = p0 + i * 0x20
            cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]
            base = (p & 0x7FE) << 5
            if cw == 2: base &= ~0x40
            if ch >= 2: base &= ~0x80
            if ch == 4: base &= ~0x100
            for cy in range(ch):
                for cx in range(cw):
                    out.append((x - 80 + cx * 16, y - 120 + cy * 16, base + (cy * 2 + cx) * 64))
    return out

def pix(V, a, x, y):
    return sum(((V[a + pl * 16 + y] >> (15 - x)) & 1) << pl for pl in range(4))

def apply(d):
    V = [0] * 0x8000
    for b in range(4):
        w, n = sprrle.decode(d, SRCS[b], 64, 4)
        assert SRCS[b] + n == SRCS[b + 1], 'fold block %d moved' % b
        V[0x3000 + b * 0x1000:0x4000 + b * 0x1000] = w
    V[0x7000:0x8000] = sprrle.decode(d, LOGO, 64, 4)[0]
    full = [[0] * 128 for _ in range(128)]
    for sx, sy, a in cells(FINAL):
        for yy in range(16):
            for xx in range(16): full[sy + yy][sx + xx] = pix(V, a, xx, yy)
    for f, fr in enumerate(FR):
        r0, src = ROWS[f]
        for sx, sy, a in cells(fr):
            for k in range(64): V[a + k] = 0
            for yy in range(16):
                r = sy + yy - r0
                if not 0 <= r < len(src): continue
                row = full[src[r]]
                for xx in range(16):
                    c = row[sx + xx]
                    for pl in range(4):
                        if c >> pl & 1: V[a + pl * 16 + yy] |= 1 << (15 - xx)
    sizes = []
    for b in range(4):
        w = V[0x3000 + b * 0x1000:0x4000 + b * 0x1000]
        e = sprrle.encode(w, 64, 4)
        assert len(e) <= SRCS[b + 1] - SRCS[b], (b, len(e))
        assert sprrle.decode(e, 0, 64, 4)[0] == w
        d[SRCS[b]:SRCS[b] + len(e)] = e
        sizes.append(len(e))
    return sizes
