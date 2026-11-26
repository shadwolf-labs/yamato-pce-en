"""Ending card 西暦二二〇〇年九月五日 宇宙戦艦ヤマト帰還！ そして地球はもとの青さをとり戻した (after the track 7
Okita scene) -> English. The vertical text is a 13-sprite metasprite (sprite palette 1: colour 1 white, the
rest black) over the Earth. Patterns: two plane-RLE blocks of 64 cells each in program 33358 (bank $77 at
$C000: $CDF1 -> VRAM $4000, $D2E0 -> VRAM $5000; pointers set at $69F3/$6A0E, decoder $496F). Metasprite
(count word 13, then y, x, pattern, attr per entry, relative to the anchor x $60 / y $40) at bank $69 $8453.
New layout: a 192 x 96 block, six 32x64 sprites over six 32x32 ones (centred, screen y 56-151); the 13th
entry is a blank 16x16. Text is white with a black outline (colour 4), drawn horizontally."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprrle
from PIL import Image, ImageDraw, ImageFont
PROG = 33358
def boff(bank, off): return (PROG + 4 * (bank - 0x68)) * 2048 + off
SRC1 = boff(0x77, 0x0DF1); SRC2 = boff(0x77, 0x12E0)
PTR2 = boff(0x68, 0x0A0E)                    # LDA #lo / STA <$03 / LDA #hi
META = boff(0x69, 0x0453)
LINES = ['September 5, 2200', 'The Space Battleship', 'Yamato returns!', '', 'And the Earth', 'was blue once more.']
FONT = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
W, H = 192, 96
OUTLINE = False                              # the original letters are plain white too (an outline does not fit the space)
RY, RX = 56, -47                             # metasprite offsets: screen y = RY, screen x = 64 + RX (centred in the 224 x 208 picture)

def render():
    for size in range(16, 9, -1):
        f = ImageFont.truetype(FONT, size)
        if max(f.getbbox(l)[2] for l in LINES if l) <= W - 4: break
    im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
    for i, l in enumerate(LINES):
        if not l: continue
        bb = dr.textbbox((0, 0), l, font=f); asc = f.getbbox('Ag')
        x = (W - (bb[2] - bb[0])) // 2 - bb[0]; y = i * 16 + (16 - (asc[3] - asc[1])) // 2 - asc[1]
        dr.text((x, y), l, font=f, fill=255)
    g = [[im.getpixel((x, y)) >= 110 for x in range(W)] for y in range(H)]
    out = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if g[y][x]: out[y][x] = 1
            elif OUTLINE and any(0 <= y + dy < H and 0 <= x + dx < W and g[y + dy][x + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)): out[y][x] = 4
    return out, size

def apply(d):
    w1, n1 = sprrle.decode(d, SRC1, 64); w2, n2 = sprrle.decode(d, SRC2, 64)
    assert SRC1 + n1 == SRC2 and d[PTR2 + 1] == 0xE0 and d[PTR2 + 5] == 0xD2
    assert struct.unpack('<5H', d[META - 2:META + 8]) == (13, 0, 0, 0x220, 0x3181)
    words = [0] * (128 * 64)                  # cells 0-63 -> block 1, 64-127 -> block 2
    img, size = render()
    def put(cell, ox, oy):
        for yy in range(16):
            for xx in range(16):
                c = img[oy + yy][ox + xx]
                for pl in range(4):
                    if c >> pl & 1: words[cell * 64 + pl * 16 + yy] |= 1 << (15 - xx)
    ents = []
    for i in range(6):                        # row 1: 32x64, cells 8i..8i+7
        for cy in range(4):
            for cx in range(2): put(8 * i + cy * 2 + cx, 32 * i + 16 * cx, 16 * cy)
        ents.append((RY, RX + 32 * i, 0x200 + 16 * i, 0x3181))
    for i in range(6):                        # row 2: 32x32, cells 48+4i..
        for cy in range(2):
            for cx in range(2): put(48 + 4 * i + cy * 2 + cx, 32 * i + 16 * cx, 64 + 16 * cy)
        ents.append((RY + 64, RX + 32 * i, 0x200 + 2 * (48 + 4 * i), 0x1181))
    ents.append((0, 0, 0x200 + 2 * 120, 0x0081))   # blank 16x16 (cell 120 stays empty)
    e1 = sprrle.encode(words[:64 * 64], 64); e2 = sprrle.encode(words[64 * 64:], 64)
    assert sprrle.decode(e1, 0, 64)[0] == words[:4096] and sprrle.decode(e2, 0, 64)[0] == words[4096:]
    assert len(e1) + len(e2) <= n1 + n2, (len(e1), len(e2), n1, n2)
    d[SRC1:SRC1 + n1 + n2] = b'\0' * (n1 + n2)
    d[SRC1:SRC1 + len(e1)] = e1; d[SRC1 + len(e1):SRC1 + len(e1) + len(e2)] = e2
    a2 = 0xC000 + 0x0DF1 + len(e1); d[PTR2 + 1] = a2 & 0xFF; d[PTR2 + 5] = a2 >> 8
    for k, (y, x, p, at) in enumerate(ents): d[META + 8 * k:META + 8 * k + 8] = struct.pack('<4H', y & 0xFFFF, x & 0xFFFF, p, at)
    return len(e1) + len(e2), n1 + n2, size

if __name__ == '__main__':
    root = sys.argv[1]
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read())
    print(apply(d))
    img, _ = render()
    for row in img: print(''.join(' #..o'[c] for c in row))
