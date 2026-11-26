"""Chapter title cards: 8 sectors loaded to VRAM $0000 (BAT 64x32 at sectors B..B+1, tiles from VRAM $1000
= sectors B+4..B+7, tile number $100 = first tile). Palette 0: 0 black, 1 white, 2 light grey, 3 dark grey."""
import numpy as np
from PIL import Image
CARD_BAT = [796, 3144, 6223, 9547, 11355, 13526, 15296, 18091, 25853, 31057]
PAL = {0: (0, 0, 0), 1: (255, 255, 255), 2: (146, 146, 255), 3: (73, 73, 146), 15: (255, 255, 255)}
def rgb9(v): return (((v >> 3) & 7) * 36, ((v >> 6) & 7) * 36, (v & 7) * 36)
PAL = {0: rgb9(0), 1: rgb9(0x1FF), 2: rgb9(0x124), 3: rgb9(0x092), 15: rgb9(0x1FF)}
def tile_px(t):
    px = np.zeros((8, 8), np.uint8)
    for r in range(8):
        p0, p1, p2, p3 = t[2*r], t[2*r+1], t[16+2*r], t[16+2*r+1]
        for c in range(8):
            b = 7 - c
            px[r, c] = (p0 >> b & 1) | (p1 >> b & 1) << 1 | (p2 >> b & 1) << 2 | (p3 >> b & 1) << 3
    return px
def tile_bytes(px):
    t = bytearray(32)
    for r in range(8):
        for c in range(8):
            v = int(px[r, c]); b = 7 - c
            t[2*r] |= (v & 1) << b; t[2*r+1] |= (v >> 1 & 1) << b; t[16+2*r] |= (v >> 2 & 1) << b; t[16+2*r+1] |= (v >> 3 & 1) << b
    return bytes(t)
def decode(d, bat_sector):
    o = bat_sector * 2048; bat = [d[o + 2*i] | d[o + 2*i + 1] << 8 for i in range(64 * 32)]
    img = np.zeros((32 * 8, 32 * 8), np.uint8)
    for y in range(32):
        for x in range(32):
            w = bat[y * 64 + x]; n = w & 0x7FF
            to = (bat_sector + 4) * 2048 + (n - 0x100) * 32
            if n >= 0x100: img[y*8:y*8+8, x*8:x*8+8] = tile_px(d[to:to+32])
    return img, bat
def to_png(img, path, scale=2):
    im = Image.new('RGB', (img.shape[1], img.shape[0]))
    im.putdata([PAL.get(int(v), (255, 0, 255)) for v in img.flatten()])
    im.resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST).save(path)

# ---------------- English cards ----------------
from PIL import ImageDraw, ImageFont
FONT = '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf'
CARDS_EN = [("EPISODE 1", ["Yamato, Launch!"]),
            ("EPISODE 2", ["Warp Test:", "3 Minutes to Go"]),
            ("EPISODE 3", ["Fire the", "Wave-Motion Gun!"]),
            ("EPISODE 4", ["The Dreaded", "Reflex Cannon"], "PART 1"),
            ("EPISODE 4", ["The Dreaded", "Reflex Cannon"], "PART 2"),
            ("EPISODE 5", ["Pursuit in the", "Asteroid Belt"]),
            ("EPISODE 6", ["Domel the Tactician:", "A Terrifying Trap"]),
            ("EPISODE 7", ["Do-or-Die Battle at", "the Rainbow Nebula"]),
            ("EPISODE 8", ["Decisive Battle", "on Gamilas"]),
            ("EPISODE 9", ["Dessler's", "Counterattack"])]
def render(card, size=(256, 240)):
    head, lines = card[0], card[1]; tail = card[2] if len(card) > 2 else None
    im = Image.new('L', size, 0); dr = ImageDraw.Draw(im)
    fh = ImageFont.truetype(FONT, 16); ft = ImageFont.truetype(FONT, 22)
    def width(t, f): return dr.textlength(t, font=f)
    fs = 22
    while max(width(l, ft) for l in lines) > 244: fs -= 1; ft = ImageFont.truetype(FONT, fs)
    y = 80
    dr.text(((size[0] - width(head, fh)) / 2, y), head, font=fh, fill=255); y += 30
    for l in lines: dr.text(((size[0] - width(l, ft)) / 2, y), l, font=ft, fill=255); y += fs + 8
    if tail: y += 6; dr.text(((size[0] - width(tail, fh)) / 2, y), tail, font=fh, fill=255)
    a = np.array(im)
    q = np.zeros_like(a); q[a >= 60] = 3; q[a >= 130] = 2; q[a >= 200] = 1
    return q
def encode(q):
    """-> (bat bytes 4096, tile bytes <= 8192)"""
    tiles = [bytes(32)]; index = {bytes(32): 0}; bat = []
    for ty in range(32):
        for tx in range(64):
            if tx >= 32 or ty >= 30: bat.append(0 if tx >= 32 else 0x100); continue
            t = tile_bytes(q[ty*8:ty*8+8, tx*8:tx*8+8])
            if t not in index: index[t] = len(tiles); tiles.append(t)
            bat.append(0x100 + index[t])
    assert len(tiles) <= 256, len(tiles)
    return b''.join(w.to_bytes(2, 'little') for w in bat), b''.join(tiles)
def apply(d, o):
    n = 0
    for b, card in zip(CARD_BAT, CARDS_EN):
        q = render(card); bat, tiles = encode(q)
        # keep the original BAT's layout of the unused rows/columns (only cols 0-31, rows 0-29 change)
        ob = bytearray(o[b*2048:(b+2)*2048])
        for ty in range(30):
            for tx in range(32):
                i = (ty * 64 + tx) * 2; ob[i:i+2] = bat[i:i+2]
        d[b*2048:(b+2)*2048] = ob
        d[(b+4)*2048:(b+8)*2048] = tiles.ljust(4 * 2048, b'\0'); n += 1
    return n
