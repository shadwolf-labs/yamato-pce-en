"""English logo for the attract-mode intro: the 宇宙戦艦 / ヤマト logo shown over the ship before the
title screen is 8 sprites (32x64, palette 0, colour 1) over a 128x128 area, from a 4-plane sprite-RLE
block of 64 cells at disc offset $6CC27 (sector 217 + $527, unpacked to VRAM $7000). Planes 1-3 are
empty. We redraw it as "SPACE BATTLESHIP / YAMATO" (same font as the title screen) and re-pack it in
place; the next block follows directly, so it must not grow. usage: intrologo.py <folder>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprrle
from PIL import Image, ImageDraw, ImageFont
SRC = 0x6CC27; VBASE = 0x7000; CELLS = 64
SPR = [(0, 0, 0x380), (32, 0, 0x3A0), (64, 0, 0x3C0), (96, 0, 0x3E0),
       (0, 64, 0x390), (32, 64, 0x3B0), (64, 64, 0x3D0), (96, 64, 0x3F0)]      # (x, y, pattern), 32x64 each
FONT = '/usr/share/fonts/truetype/lato/Lato-BlackItalic.ttf'

def text_image():
    img = Image.new('L', (128, 128), 0); dr = ImageDraw.Draw(img)
    def put(text, box, size):
        x0, y0, x1, y1 = box
        while True:
            f = ImageFont.truetype(FONT, size); bb = dr.textbbox((0, 0), text, font=f)
            if bb[2] - bb[0] <= x1 - x0 and bb[3] - bb[1] <= y1 - y0: break
            size -= 1
        tx = x0 + (x1 - x0 - (bb[2] - bb[0])) // 2 - bb[0]; ty = y0 + (y1 - y0 - (bb[3] - bb[1])) // 2 - bb[1]
        dr.text((tx, ty), text, font=f, fill=255)
        return ty + bb[1], ty + bb[3]
    put('SPACE BATTLESHIP', (4, 34, 124, 48), 20)
    put('YAMATO', (2, 52, 126, 96), 60)
    return img.point(lambda v: 255 if v >= 110 else 0)

def apply(d):
    words, n = sprrle.decode(d, SRC, CELLS, 4)
    img = text_image()
    for x, y, p in SPR:
        a0 = ((p & 0x7FE) << 5) & ~0x40 & ~0x80 & ~0x100
        for cy in range(4):
            for cx in range(2):
                a = a0 + (cy * 2 + cx) * 64 - VBASE
                for k in range(64): words[a + k] = 0
                for yy in range(16):
                    v = 0
                    for xx in range(16):
                        if img.getpixel((x + cx * 16 + xx, y + cy * 16 + yy)): v |= 1 << (15 - xx)
                    words[a + yy] = v
    e = sprrle.encode(words, CELLS, 4)
    assert len(e) <= n, (len(e), n)
    assert sprrle.decode(e, 0, CELLS, 4)[0] == words
    d[SRC:SRC + len(e)] = e
    return len(e), n

if __name__ == '__main__':
    root = sys.argv[1]
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read())
    print(apply(d)); text_image().resize((512, 512)).save(os.path.join(root, 'work/intro_logo_en.png'))
