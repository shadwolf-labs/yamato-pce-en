# bandsheet.py <frames dir> <out prefix> [first last]: one tile per change of the subtitle band
# (white glyph pixels in rows 196-242) or of overall blackness, so cuts and blacks show too
import os, sys, hashlib
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
fs = sorted(os.listdir(d))
if len(sys.argv) > 4: fs = [f for f in fs if int(sys.argv[3]) <= int(f[1:5]) <= int(sys.argv[4])]
keep, last = [], None
for f in fs:
    im = Image.open(os.path.join(d, f)).convert('RGB')
    band = im.crop((0, 196, 256, 242)).tobytes()
    px = bytes(255 if min(band[i:i + 3]) > 230 else 0 for i in range(0, len(band), 3))
    black = max(im.convert('L').tobytes()) < 20
    h = (hashlib.md5(px).hexdigest(), black)
    if h != last: keep.append(f)
    last = h
print(len(keep))
W, H, C, R = 256, 242, 6, 5
for s in range(0, len(keep), C * R):
    sh = Image.new('RGB', (C * W, R * (H + 12)), 'gray'); dr = ImageDraw.Draw(sh)
    for i, f in enumerate(keep[s:s + C * R]):
        im = Image.open(os.path.join(d, f)).convert('RGB'); x, y = (i % C) * W, (i // C) * (H + 12)
        sh.paste(im, (x, y + 12)); dr.text((x + 2, y), f[1:5], fill='yellow')
    sh.save('%s_%02d.png' % (out, s // (C * R))); print('%s_%02d.png' % (out, s // (C * R)))
