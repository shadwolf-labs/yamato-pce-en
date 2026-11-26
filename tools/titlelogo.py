"""English title logo. The 宇宙戦艦 / ヤマト logo is made of 18 white sprites (palette 4: colour 1 white,
colours 2.. black) whose patterns are stored raw in data-track sectors 568-575 (= VRAM $6000-$7FFF).
We redraw those patterns with "SPACE BATTLESHIP" / "YAMATO" (white, black outline), keeping the
sprite layout the title program sets up.  usage: titlelogo.py <folder>  -> work/title_logo_en.png"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
SECTOR = 568; VBASE = 0x6000
# SAT entries 0-17 as the title screen sets them: (y, x, pattern, attr)
SAT = [(80, 64, 768, 12676), (80, 96, 800, 12676), (80, 128, 832, 12676), (80, 160, 864, 12676), (144, 64, 784, 12676),
       (144, 96, 816, 12676), (144, 128, 848, 12676), (144, 160, 880, 12676), (80, 192, 896, 12676), (144, 192, 912, 12676),
       (144, 224, 944, 12676), (160, 256, 980, 132), (176, 256, 984, 4228), (112, 224, 936, 4228), (208, 112, 928, 4484),
       (208, 160, 960, 388), (208, 192, 992, 132), (208, 208, 968, 388)]
FONT = '/usr/share/fonts/truetype/lato/Lato-BlackItalic.ttf'

def sprites():
    """-> list of (screen x, y, w, h, cell address function)."""
    out = []
    for y, x, p, at in SAT:
        cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]
        base = (p & 0x7FE) << 5
        if cw == 2: base &= ~0x40
        if ch >= 2: base &= ~0x80
        if ch == 4: base &= ~0x100
        out.append((x - 32, y - 64, cw, ch, base))
    return out

def cell_addr(base, cw, cx, cy): return base + (cy * 2 + cx) * 64   # pattern bit 0 = column, bit 1+ = row

def text_image():
    W, H = 256, 240
    img = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(img)
    def put(text, box, size):
        x0, y0, x1, y1 = box
        while True:
            f = ImageFont.truetype(FONT, size); bb = dr.textbbox((0, 0), text, font=f)
            if bb[2] - bb[0] <= x1 - x0 - 2 and bb[3] - bb[1] <= y1 - y0 - 2: break
            size -= 1
        tx = x0 + (x1 - x0 - (bb[2] - bb[0])) // 2 - bb[0]; ty = y0 + (y1 - y0 - (bb[3] - bb[1])) // 2 - bb[1]
        dr.text((tx, ty), text, font=f, fill=255)
    put('SPACE BATTLESHIP', (34, 57, 190, 81), 26)
    put('YAMATO', (34, 65, 222, 131), 80)
    g = img.point(lambda v: 255 if v >= 110 else 0)
    # 1-pixel black outline (colour 2) around the white text (colour 1)
    out = Image.new('L', (W, H), 0); px = out.load(); gp = g.load()
    for y in range(H):
        for x in range(W):
            if gp[x, y]: px[x, y] = 1
            elif any(0 <= x + dx < W and 0 <= y + dy < H and gp[x + dx, y + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                px[x, y] = 2
    return out

def apply(d):
    """Patch a bytearray copy of the data track; returns pixels drawn."""
    img = text_image(); ip = img.load()
    o = SECTOR * 2048
    vr = [d[o + 2 * i] | d[o + 2 * i + 1] << 8 for i in range(8192)]
    covered = set(); n = 0
    for x, y, cw, ch, base in sprites():
        for cy in range(ch):
            for cx in range(cw):
                a = cell_addr(base, cw, cx, cy) - VBASE
                for k in range(64): vr[a + k] = 0
                for yy in range(16):
                    for xx in range(16):
                        X, Y = x + cx * 16 + xx, y + cy * 16 + yy
                        c = ip[X, Y] if 0 <= X < 256 and 0 <= Y < 240 else 0
                        covered.add((X, Y))
                        for pl in range(4):
                            if c >> pl & 1: vr[a + pl * 16 + yy] |= 1 << (15 - xx)
                        n += c > 0
    for i, w in enumerate(vr): d[o + 2 * i] = w & 0xFF; d[o + 2 * i + 1] = w >> 8
    missing = sum(1 for yy in range(240) for xx in range(256) if ip[xx, yy] and (xx, yy) not in covered)
    assert missing == 0, f'{missing} text pixels fall outside the logo sprites'
    return n

if __name__ == '__main__':
    root = sys.argv[1]
    img = text_image(); prev = Image.new('RGB', (256, 240), (30, 30, 70)); pp = prev.load(); ip = img.load()
    cov = set()
    for x, y, cw, ch, base in sprites():
        for yy in range(ch * 16):
            for xx in range(cw * 16): cov.add((x + xx, y + yy))
    for (X, Y) in cov:
        if 0 <= X < 256 and 0 <= Y < 240: pp[X, Y] = (50, 50, 110)
    for y in range(240):
        for x in range(256):
            if ip[x, y] == 1: pp[x, y] = (255, 255, 255)
            elif ip[x, y] == 2: pp[x, y] = (0, 0, 0)
    prev.resize((512, 480), Image.NEAREST).save(os.path.join(root, 'work/title_logo_en.png'))
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read()); print('pixels', apply(d))
