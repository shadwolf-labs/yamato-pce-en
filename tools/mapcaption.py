"""Scene 23 galaxy map: the map's own labels 銀河系 / バラン星 / 大マゼラン雲 (background tiles, colour 15) are
redrawn in English ("Milky Way", "Balan", "Magellanic Cloud") with a small pixel font. The map's tiles are two
background-RLE blocks (resident unpacker $4AD5/$4B7D: 4 passes of 256 tiles x 8 bytes, c<$80 literal, else repeat
c&$7F) unpacked to VRAM $1000 and $2000 from bank $6E $A000 / $B1A6 (data-track offset below); they are re-packed
in place and must not grow (the second block's address is fixed). BAT taken from a save state of the original."""
import os, sys, struct
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PAT = bytes.fromhex("017F84FF01BF87FF03DFFFF79EFF01BF90FF01F791FF18FED8F9E1D0C082")
SIZES = (4518, 4532)                         # original packed sizes of the blocks for VRAM $1000 and $2000
G = {
 'M': ["#...#","##.##","#.#.#","#.#.#","#...#","#...#","#...#"],
 'W': ["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"],
 'B': ["####.","#...#","#...#","####.","#...#","#...#","####."],
 'C': [".###.","#...#","#....","#....","#....","#...#",".###."],
 'i': ["#",".","#","#","#","#","#"],
 'l': ["#","#","#","#","#","#","#"],
 'k': ["#...","#...","#..#","#.#.","##..","#.#.","#..#"],
 'y': ["....","....","#..#","#..#","#..#","#..#",".###","...#",".##."],
 'a': ["....","....",".##.","...#",".###","#..#",".###"],
 'n': ["....","....","###.","#..#","#..#","#..#","#..#"],
 'g': ["....","....",".###","#..#","#..#","#..#",".###","...#",".##."],
 'e': ["....","....",".##.","#..#","####","#...",".###"],
 'c': ["....","....",".###","#...","#...","#...",".###"],
 'o': ["....","....",".##.","#..#","#..#","#..#",".##."],
 'u': ["....","....","#..#","#..#","#..#","#..#",".###"],
 'd': ["...#","...#",".###","#..#","#..#","#..#",".###"],
 ' ': ["..","..","..","..","..","..",".."]}
# (text, x, top, erase rect of the kanji x0, y0, x1, y1 inclusive)
LABELS = [("Milky Way", 96, 37, (95, 37, 127, 46)), ("Balan", 104, 94, (103, 93, 127, 103)),
          ("Magellanic Cloud", 20, 166, (19, 171, 66, 182))]

def text_pixels(s):
    pts = set(); x = 0
    for ch in s:
        g = G[ch]; w = len(g[0])
        for y, row in enumerate(g):
            for k, c in enumerate(row):
                if c == '#': pts.add((x + k, y))
        x += w + 1
    return pts, x - 1

def bgdecode(src, pos, tiles=256):
    planes = []; start = pos
    for p in range(4):
        out = bytearray()
        while len(out) < tiles * 8:
            c = src[pos]; pos += 1
            if c & 0x80: out += bytes([src[pos]]) * (c & 0x7F); pos += 1
            else: out += src[pos:pos + c]; pos += c
        planes.append(out[:tiles * 8])
    return planes, pos - start

def bgencode(planes):
    """Smallest packing (dynamic programming over literal chunks and runs, each up to 127)."""
    res = bytearray()
    for data in planes:
        n = len(data); INF = 1 << 30; cost = [INF] * (n + 1); how = [None] * (n + 1); cost[n] = 0
        for i in range(n - 1, -1, -1):
            k = 1
            while i + k < n and data[i + k] == data[i] and k < 127: k += 1
            for r in range(2, k + 1):
                if 2 + cost[i + r] < cost[i]: cost[i] = 2 + cost[i + r]; how[i] = ('r', r)
            for L in range(1, min(127, n - i) + 1):
                if 1 + L + cost[i + L] < cost[i]: cost[i] = 1 + L + cost[i + L]; how[i] = ('l', L)
        i = 0
        while i < n:
            t, L = how[i]
            if t == 'r': res += bytes([0x80 | L, data[i]])
            else: res += bytes([L]) + data[i:i + L]
            i += L
    return bytes(res)

def apply(d):
    off = d.find(PAT); assert off >= 0 and d.find(PAT, off + 1) < 0
    st = open(os.path.join(ROOT, 'work', 'jp23_map.state'), 'rb').read()
    bat = struct.unpack('<2048H', st[298087:298087 + 4096])
    blocks = []; pos = off
    for n in SIZES:
        planes, used = bgdecode(d, pos); assert used == n; blocks.append([bytearray(p) for p in planes]); pos += used
    def tsrc(t):                                 # (block, index) of tile t, or None
        b = (t >> 8) - 1
        return (b, t & 0xFF) if 0 <= b < 2 else None
    def get(x, y):
        t = bat[(y // 8) * 64 + x // 8] & 0x7FF; b, i = tsrc(t); yy = y % 8; bit = 7 - x % 8
        pl = blocks[b]; return sum(((pl[p][i * 8 + yy] >> bit) & 1) << p for p in range(4))
    def put(x, y, c):
        t = bat[(y // 8) * 64 + x // 8] & 0x7FF; b, i = tsrc(t); yy = y % 8; bit = 7 - x % 8
        for p in range(4):
            v = blocks[b][p][i * 8 + yy]
            blocks[b][p][i * 8 + yy] = (v | 1 << bit) if c >> p & 1 else (v & ~(1 << bit))
    # tiles touched must each appear once in the visible BAT
    cnt = {}
    for r in range(30):
        for c in range(32): t = bat[r * 64 + c] & 0x7FF; cnt[t] = cnt.get(t, 0) + 1
    for text, x0, top, (ex0, ey0, ex1, ey1) in LABELS:
        pts, w = text_pixels(text)
        X1 = max(ex1, x0 + w); Y1 = max(ey1, top + 9)
        for y in range(min(ey0, top - 1), Y1 + 1):
            for x in range(min(ex0, x0 - 1), X1 + 1):
                t = bat[(y // 8) * 64 + x // 8] & 0x7FF
                assert tsrc(t) and cnt[t] == 1, (text, x, y, hex(t), cnt.get(t))
        for y in range(ey0, ey1 + 1):                       # erase the kanji (keep the bright map lines D/E)
            for x in range(ex0, ex1 + 1):
                if get(x, y) not in (13, 14): put(x, y, 1)
        for (px, py) in pts:                                # dark outline, then the letters in colour 15
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (px + dx, py + dy) not in pts: put(x0 + px + dx, top + py + dy, 1)
        for (px, py) in pts: put(x0 + px, top + py, 15)
    pos = off; out = []
    for b, n in enumerate(SIZES):
        e = bgencode(blocks[b]); assert len(e) <= n, (b, len(e), n)
        assert bgdecode(e + b'\0' * 64, 0)[0] == [bytes(p) for p in blocks[b]]
        d[pos:pos + n] = e + b'\xff' * (n - len(e)); out.append((len(e), n)); pos += n
    return out

if __name__ == '__main__':
    d = bytearray(open(os.path.join(ROOT, 'work', 'track02.bin'), 'rb').read())
    print(apply(d))
