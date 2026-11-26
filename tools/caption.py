"""Scene 1 location caption 冥王星ガミラス前線基地 -> "Gamilas Forward Base, Pluto".
The caption is a 6-sprite metasprite (5 x 32x16 + 1 x 16x16, sprite palette 1, colour 1 white) whose
patterns ($7800-$7CFF) are part of the plane-RLE sprite block scene 1 unpacks to VRAM $7000-$7FFF
(64 cells) from bank $79 offset $0BFB (data-track sector 736 + $BFB). We redraw those cells (white,
outline in colour 3), re-pack the block in place, and move the caption to the top of the screen so it
does not collide with the voice subtitles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprrle
from PIL import Image, ImageDraw, ImageFont
SRC = 736 * 2048 + 0xBFB; CELLS = 64; VBASE = 0x7000
SPR = [(0, 0x7800, 2), (32, 0x7880, 2), (64, 0x7900, 2), (96, 0x7980, 2), (128, 0x7C00, 2), (160, 0x7C80, 1)]
META = 672 * 2048 + 0x61D            # 6 entries (y, x, pattern, attr) of the caption metasprite (bank $69 $861D)
NEW_Y = (16 - 128) & 0xFFFF          # anchor y is 128: screen y 16
TEXT = 'Gamilas Forward Base, Pluto'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def render():
    W = 176
    for size in range(13, 7, -1):
        f = ImageFont.truetype(FONT, size); im = Image.new('L', (W * 4, 64), 0); dr = ImageDraw.Draw(im)
        bb = dr.textbbox((0, 0), TEXT, font=f)
        if bb[2] - bb[0] <= W - 4: break
    im = Image.new('L', (W, 16), 0); dr = ImageDraw.Draw(im)
    x = (W - (bb[2] - bb[0])) // 2 - bb[0]; y = (16 - (bb[3] - bb[1])) // 2 - bb[1]
    dr.text((x, y), TEXT, font=f, fill=255)
    g = [[im.getpixel((xx, yy)) >= 120 for xx in range(W)] for yy in range(16)]
    out = [[0] * W for _ in range(16)]
    for yy in range(16):
        for xx in range(W):
            if g[yy][xx]: out[yy][xx] = 1
            elif any(0 <= yy + dy < 16 and 0 <= xx + dx < W and g[yy + dy][xx + dx] for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                out[yy][xx] = 3
    return out, size

def apply(d):
    words, n = sprrle.decode(d, SRC, CELLS)
    img, size = render()
    for x, base, cw in SPR:
        for cx in range(cw):
            a = base + cx * 64 - VBASE
            for k in range(64): words[a + k] = 0
            for yy in range(16):
                for xx in range(16):
                    c = img[yy][x + cx * 16 + xx]
                    for pl in range(4):
                        if c >> pl & 1: words[a + pl * 16 + yy] |= 1 << (15 - xx)
    e = sprrle.encode(words, CELLS)
    room = n
    while d[SRC + room] == 0xFF and room < n + 512: room += 1          # FF padding after the block
    assert len(e) <= room - 16, (len(e), n, room)
    d[SRC:SRC + n] = b'\xff' * n; d[SRC:SRC + len(e)] = e
    for i in range(6):
        o = META + i * 8; assert d[o] == 0x30 and d[o + 1] == 0
        d[o] = NEW_Y & 0xFF; d[o + 1] = NEW_Y >> 8
    return len(e), n, size

if __name__ == '__main__':
    root = sys.argv[1]
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read())
    print(apply(d))
    img, _ = render()
    for row in img: print(''.join(' #.o'[c] for c in row))
