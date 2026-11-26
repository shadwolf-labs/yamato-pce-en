# contact.py <frames dir> <out prefix> : every distinct frame (md5) on 6x5 labelled sheets
import sys, os, hashlib
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
fs = sorted(f for f in os.listdir(d) if f.endswith('.png'))
keep, last = [], None
for f in fs:
    h = hashlib.md5(open(os.path.join(d, f), 'rb').read()).hexdigest()
    if h != last: keep.append(f)
    last = h
print('distinct', len(keep), 'of', len(fs))
W, H, C, R = 256, 242, 6, 5
for s in range(0, len(keep), C * R):
    sh = Image.new('RGB', (C * W, R * (H + 12)), 'gray')
    dr = ImageDraw.Draw(sh)
    for i, f in enumerate(keep[s:s + C * R]):
        im = Image.open(os.path.join(d, f)).convert('RGB').resize((W, H))
        x, y = (i % C) * W, (i // C) * (H + 12)
        sh.paste(im, (x, y + 12)); dr.text((x + 2, y), f[1:5], fill='yellow')
    sh.save('%s_%02d.png' % (out, s // (C * R)))
    print('%s_%02d.png' % (out, s // (C * R)))
