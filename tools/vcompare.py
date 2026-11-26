# vcompare.py <original.avi> <build.avi> <out prefix>: frame-by-frame comparison of the original disc and
# a build, both recorded from the same jump state. Pixels that differ but are not subtitle glyph pixels
# (white text or its black outline) are damage: game graphics our subtitles disturbed (sprite drop-out
# when a line has too many sprites, overwritten tiles). Lists damaged frame runs, sheets of them.
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw
a, b, out = sys.argv[1:4]
def frames(p):
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        x = pr.stdout.read(256 * 242 * 3)
        if len(x) < 256 * 242 * 3: break
        yield np.frombuffer(x, np.uint8).reshape(242, 256, 3)
# the build's picture runs a little late (its loads take slightly longer): each build frame is compared
# with the best-matching original frame from 30 before to 5 after
from collections import deque
GA = frames(a); A = {}; nA = [0]
def getA(j):                                  # original frames j (0-based), kept in a window of 40
    while nA[0] <= j:
        try: A[nA[0]] = next(GA)
        except StopIteration: return None
        A.pop(nA[0] - 45, None); nA[0] += 1
    return A.get(j)
dmg = []; keep = {}
for i, fb in enumerate(frames(b), 1):
    glyph = (fb.min(axis=2) > 225) | (fb.max(axis=2) < 40)
    # outline pixels next to glyphs count as glyph too
    g = glyph.copy(); g[1:] |= glyph[:-1]; g[:-1] |= glyph[1:]; g[:, 1:] |= glyph[:, :-1]; g[:, :-1] |= glyph[:, 1:]
    best = None
    for j in range(max(0, i - 31), i + 5):
        fa_ = getA(j)
        if fa_ is None: continue
        d = np.any(fa_ != fb, axis=2) & ~g; n = int(d.sum())
        if best is None or n < best[0]: best = (n, j, d)
    if best is None: break
    n, j, diff = best; fa = A[j]
    dmg.append(n)
    if n > 60 and len(keep) < 400: keep[i] = (fa.copy(), fb.copy(), diff & ~g)
runs = []; s = None
for i, n in enumerate(dmg, 1):
    if n > 60 and s is None: s = i
    if n <= 60 and s is not None: runs.append((s, i - 1)); s = None
if s: runs.append((s, len(dmg)))
print('frames', len(dmg), 'damaged runs', [(x, y, max(dmg[x - 1:y])) for x, y in runs])
pick = []
for x, y in runs: pick += [p for p in sorted({x, (x + y) // 2, y}) if p in keep]
for s0 in range(0, len(pick), 12):
    part = pick[s0:s0 + 12]
    sh = Image.new('RGB', (3 * 256 * 2, len(part) // 2 * 254 + 254), 'gray'); dr = ImageDraw.Draw(sh)
    for k, f in enumerate(part):
        fa, fb, m = keep[f]; x0 = (k % 2) * 768; y0 = (k // 2) * 254
        mm = fb.copy(); mm[m] = (255, 0, 255)
        for j, im in enumerate((fa, fb, mm)): sh.paste(Image.fromarray(im), (x0 + j * 256, y0 + 12))
        dr.text((x0 + 2, y0), 'frame %d  damage %d  (original | build | damage in pink)' % (f, dmg[f - 1]), fill='yellow')
    sh.save('%s_%02d.png' % (out, s0 // 12)); print('%s_%02d.png' % (out, s0 // 12))
