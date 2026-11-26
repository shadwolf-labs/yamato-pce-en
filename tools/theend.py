"""Ending: the closing 完 ("The End", one BG picture after the credits) keeps its kanji and gets a small English
"The End" underneath (user: keep a touch of its Japanese heritage).
The screen is set up by the $4510 command list at program 34596 bank $68 $7055:
  03 <BAT $0020> <map $8851>   (op 3, $4D79: compressed screen map, 32 wide; words = BAT entries)
  01 <VRAM $5000> <tiles $8910> 04 00   (op 1, $4AD5: byte-plane tile RLE, 256 tiles; tiles $500-$530 used)
New tiles ($531-) and a new map are written into the program's blank (FF) space in bank $69 at $8C80- and the two
pointers in the list are pointed at them."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tilerle
from PIL import Image, ImageDraw, ImageFont
PROG = 34596; BASE = PROG * 2048
LIST = BASE + 0x1055
MAP0, TIL0 = 0x8851, 0x8910                      # in bank $69 = program offset 0x2000 + (addr - 0x8000)
FREE = 0x8C80                                     # FF space $8C6F-$9FFF in bank $69
off = lambda a: BASE + 0x2000 + (a - 0x8000)
FONT = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
TEXT = 'The End'
COL, ROW, TW, TH = 11, 22, 11, 3                  # map columns 11-21 (centred under the kanji, cols 12-20), rows 22-24

def map_decode(d, p):
    w = d[p]; p += 2; out = []
    while True:
        c = d[p]
        if c == 0xFF: return w, out, p + 1
        n = c & 0x3F
        if c & 0x40: v = d[p + 1] | d[p + 2] << 8; out += [v] * (n or 64); p += 3
        elif c & 0x80: v = d[p + 1] | d[p + 2] << 8; out += [(v + i) & 0xFFFF for i in range(n or 64)]; p += 3
        else: out += [d[p + 1 + 2 * i] | d[p + 2 + 2 * i] << 8 for i in range(n)]; p += 1 + 2 * n
def map_encode(w, words):
    o = bytearray([w, w]); i = 0
    while i < len(words):
        r = 1
        while i + r < len(words) and words[i + r] == words[i] and r < 63: r += 1
        s = 1
        while i + s < len(words) and words[i + s] == words[i] + s and s < 63: s += 1
        if r >= 3 or (r >= 2 and s < 2):
            o += bytes([0x40 | r]) + struct.pack('<H', words[i]); i += r; continue
        if s >= 2:
            o += bytes([0x80 | s]) + struct.pack('<H', words[i]); i += s; continue
        j = i; lit = []
        while j < len(words) and len(lit) < 63:
            if j + 1 < len(words) and (words[j + 1] == words[j] or words[j + 1] == words[j] + 1): break
            lit.append(words[j]); j += 1
        if not lit: lit = [words[i]]; j = i + 1
        o += bytes([len(lit)]) + b''.join(struct.pack('<H', v) for v in lit); i = j
    return bytes(o + b'\xff')

def render():
    W, H = TW * 8, TH * 8
    for size in range(22, 10, -1):
        f = ImageFont.truetype(FONT, size)
        bb = f.getbbox(TEXT)
        if bb[2] - bb[0] <= W - 4 and bb[3] - bb[1] <= H - 2: break
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    bb = dr.textbbox((0, 0), TEXT, font=f)
    dr.text(((W - (bb[2] - bb[0])) // 2 - bb[0], (H - (bb[3] - bb[1])) // 2 - bb[1]), TEXT, font=f, fill=255)
    return [[1 if im.getpixel((x, y)) >= 110 else 0 for x in range(W)] for y in range(H)], size

def apply(d):
    L = bytes(d[LIST:LIST + 13])
    assert L == bytes.fromhex('03200051880100501089040 0ff'.replace(' ', '')), L.hex()
    w, words, _ = map_decode(d, off(MAP0)); assert w == 32
    tiles, n0 = tilerle.decode(d, off(TIL0), 256, 4)
    used = max(t for t in range(256) if any(tiles[t * 16:t * 16 + 16]))
    assert used == 0x30
    px, size = render()
    nxt = used + 1
    rows = len(words) // 32
    assert rows > ROW + TH
    for ty in range(TH):
        for tx in range(TW):
            cell = [[px[ty * 8 + y][tx * 8 + x] for x in range(8)] for y in range(8)]
            k = ROW + ty; c = COL + tx
            assert words[k * 32 + c] == 0x0500, (k, c, hex(words[k * 32 + c]))
            if not any(any(r) for r in cell): continue
            for y in range(8):
                v = sum(cell[y][x] << (7 - x) for x in range(8))
                tiles[nxt * 16 + y] = v                      # colour 1 (plane 0), like the kanji
            words[k * 32 + c] = 0x0500 + nxt; nxt += 1
    newt = tilerle.encode(tiles, 256, 4); newm = map_encode(32, words)
    assert map_decode(newm, 0)[1] == words and tilerle.decode(newt, 0, 256, 4)[0] == tiles
    a_t = FREE; a_m = FREE + len(newt)
    assert a_m + len(newm) <= 0xA000
    blank = bytes(d[off(a_t):off(a_m) + len(newm)]); assert blank == b'\xff' * len(blank)
    d[off(a_t):off(a_t) + len(newt)] = newt; d[off(a_m):off(a_m) + len(newm)] = newm
    d[LIST + 3:LIST + 5] = struct.pack('<H', a_m); d[LIST + 8:LIST + 10] = struct.pack('<H', a_t)
    return (nxt - used - 1, size, len(newt), len(newm))
