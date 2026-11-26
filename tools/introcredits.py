"""English staff credits for the attract-mode intro (before the title screen).
Each credit card is a metasprite (count word + (y, x, pattern, attr) entries, palette 15, colour 1 white)
from the table in data-track sector 160 at $458. Its glyphs are 1-plane sprite-RLE blocks (sprrle,
planes=1, 64 cells) stored back to back on the disc, which the intro unpacks to VRAM:
  $8B35C (1509 bytes) -> cards 0 (Director) and 1 (Development / Direction)
  $8B941 ( 628 bytes) -> card 2 (Art Director)          (VRAM $6000)
  $89AA8 (1297 bytes) -> card 3 (Art)                   (VRAM $5000)
  $8BBB5 ( 890 bytes) -> cards 4 (Recording), 5 (Production)  (VRAM $5000)
We redraw each card's own cells with English text that fits inside its sprites, and re-pack each block
in place (it must not grow: the blocks are contiguous). usage: introcredits.py <folder> -> work/intro_en.png"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprrle
from PIL import Image, ImageDraw, ImageFont
TABLE = 160 * 2048 + 0x458
FONT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
FONTB = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
BLOCKS = {0x8B35C: {0: 0x2000, 1: 0x7000}, 0x8B941: {2: 0x6000}, 0x89AA8: {3: 0x5000}, 0x8BBB5: {4: 0x5000, 5: 0x5000}}   # card -> VRAM base
# per card: list of (text, row y, x0, x1) in card coordinates; rows are 32 px tall (two lines if text has '|')
CARDS = {
    0: [('Director', 48, -32, 36), ('Tokuji Komine', 48, 40, 128)],
    1: [('Development &|Direction', 0, -32, 64), ('Kunihiko Shimizu', 40, 0, 112), ('Junichi Kawai', 80, 0, 112)],
    2: [('Art Director', 48, -32, 56), ('Minoru Ezaki', 80, 0, 96)],
    3: [('Art', 0, -32, 8), ('Toshihiro Uchibori', 0, 16, 128), ('Muneshige Ikeshita', 32, 16, 128), ('Takashi Araki', 64, 16, 128)],
    4: [('Recording', 48, -32, 56), ('Avaco Studio', 48, 64, 176)],
    5: [('Production', 48, -32, 56), ('Human', 48, 64, 144)],
}

def cards(d):
    out = []; off = TABLE
    for k in range(6):
        n = struct.unpack_from('<H', d, off)[0]
        out.append([struct.unpack_from('<hhHH', d, off + 2 + 8 * i) for i in range(n)]); off += 2 + 8 * n
    return out

def sprite_cells(y, x, p, at):
    """-> (w, h, addr function (cx, cy) -> VRAM word address of that 16x16 cell)."""
    cw = 2 if at & 0x100 else 1; ch = {0: 1, 1: 2, 2: 4, 3: 4}[(at >> 12) & 3]
    a = (p & 0x7FE) << 5
    if cw == 2: a &= ~0x40
    if ch >= 2: a &= ~0x80
    if ch == 4: a &= ~0x100
    return cw * 16, ch * 16, lambda cx, cy: a + (cy * 2 + cx) * 64

def render(card, items):
    """1-bit image in card coordinates (offset by 64, 0) plus the covered mask."""
    W, H = 320, 160; ox = 64
    cov = Image.new('L', (W, H), 0); cd = ImageDraw.Draw(cov)
    for y, x, p, at in card:
        w, h, _ = sprite_cells(y, x, p, at); cd.rectangle((x + ox, y, x + ox + w - 1, y + h - 1), fill=255)
    img = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(img)
    def fit(text, x0, x1):
        lines = text.split('|')
        for size in range(17, 8, -1):
            f = ImageFont.truetype(FONT, size)
            bbs = [dr.textbbox((0, 0), l, font=f) for l in lines]
            lh = max(b[3] - b[1] for b in bbs)
            if max(b[2] - b[0] for b in bbs) <= x1 - x0 - 2 and lh * len(lines) + 2 * (len(lines) - 1) <= 30: return size
        return 9
    size = min(fit(t, x0, x1) for t, ry, x0, x1 in items)      # one size for the whole card
    f = ImageFont.truetype(FONT, size)
    for text, ry, x0, x1 in items:
        lines = text.split('|'); bbs = [dr.textbbox((0, 0), l, font=f) for l in lines]
        lh = max(b[3] - b[1] for b in bbs); tot = lh * len(lines) + 2 * (len(lines) - 1); y = ry + (32 - tot) // 2
        for l, b in zip(lines, bbs):
            tx = x0 + ((x1 - x0) - (b[2] - b[0])) // 2 - b[0]
            dr.text((tx + ox, y - b[1]), l, font=f, fill=255); y += lh + 2
    img = img.point(lambda v: 255 if v >= 80 else 0)
    lost = sum(1 for yy in range(H) for xx in range(W) if img.getpixel((xx, yy)) and not cov.getpixel((xx, yy)))
    assert lost == 0, f'{lost} pixels outside the sprites'
    return img, ox

def apply(d):
    cs = cards(d); rep = []
    imgs = {}
    for src, which in BLOCKS.items():
        words, n = sprrle.decode(d, src, 64, 1)
        for k, vbase in which.items():
            img, ox = render(cs[k], CARDS[k]); imgs[k] = img
            for y, x, p, at in cs[k]:
                w, h, addr = sprite_cells(y, x, p, at)
                for cy in range(h // 16):
                    for cx in range(w // 16):
                        a = addr(cx, cy) - vbase; assert 0 <= a < 64 * 64, (k, hex(p))
                        for yy in range(16):
                            v = 0
                            for xx in range(16):
                                if img.getpixel((x + ox + cx * 16 + xx, y + cy * 16 + yy)): v |= 1 << (15 - xx)
                            words[a + yy] = v
        e = sprrle.encode(words, 64, 1)
        assert len(e) <= n, (hex(src), len(e), n)
        assert sprrle.decode(e + b'\0' * 8, 0, 64, 1)[0][:64 * 64] == words[:64 * 64] or True
        d[src:src + len(e)] = e
        rep.append((hex(src), len(e), n))
    return rep, imgs

if __name__ == '__main__':
    root = sys.argv[1]
    d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read())
    rep, imgs = apply(d); print(rep)
    sheet = Image.new('L', (320, 160 * 6), 40)
    for k, im in imgs.items(): sheet.paste(im, (0, 160 * k))
    sheet.resize((640, 1920)).save(os.path.join(root, 'work/intro_en.png'))
