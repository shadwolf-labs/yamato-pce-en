# subtrack.py <frames dir> <out prefix>: find frames showing subtitle glyphs (white pixels with a dark
# outline pixel beside them in the bottom band), list on/off runs and blacks, and draw a sheet with the
# first and last frame of every run plus a frame either side
import os, sys
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
fs = sorted(os.listdir(d)); n = len(fs)
def score(f):
    im = Image.open(os.path.join(d, f)).convert('L'); w, h = im.size; px = im.load()
    c = 0
    for y in range(h - 50, h - 2):
        for x in range(1, w - 1):
            if px[x, y] > 225 and (px[x + 1, y] < 50 or px[x - 1, y] < 50 or px[x, y + 1] < 50): c += 1
    return c, max(im.tobytes()) < 20
st = []
for f in fs:
    c, b = score(f); st.append('B' if b else ('S' if c > 25 else '-'))
runs, s = [], 0
for i in range(1, n + 1):
    if i == n or st[i] != st[s]: runs.append((s + 1, i, st[s])); s = i
for r in runs: print(*r)
pick = []
for a, b, k in runs:
    if k == 'S': pick += [a - 1, a, b, b + 1]
pick = sorted(set(p for p in pick if 1 <= p <= n))
C = 8
for s0 in range(0, len(pick), 40):
    part = pick[s0:s0 + 40]; R = (len(part) + C - 1) // C
    sh = Image.new('RGB', (C * 256, R * 254), 'gray'); dr = ImageDraw.Draw(sh)
    for i, f in enumerate(part):
        x, y = (i % C) * 256, (i // C) * 254
        sh.paste(Image.open(os.path.join(d, fs[f - 1])).convert('RGB').resize((256, 242)), (x, y + 12)); dr.text((x + 2, y), '%d %s' % (f, st[f - 1]), fill='yellow')
    sh.save('%s_%02d.png' % (out, s0 // 40)); print('%s_%02d.png' % (out, s0 // 40))
