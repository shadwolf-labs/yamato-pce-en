# capscan.py <avi> ... : frames where the original's "地球(の)滅亡まであと N日" caption is on screen
# (template: its first two glyphs, in the caption colour), as runs of frame numbers
import sys, subprocess, numpy as np
T = np.load('work/cap_tpl.npy'); n = T.sum(); th, tw = T.shape
for p in sys.argv[1:]:
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    hits = []; i = 0
    while True:
        x = pr.stdout.read(256 * 242 * 3)
        if len(x) < 256 * 242 * 3: break
        i += 1
        if i % 5: continue
        a = np.frombuffer(x, np.uint8).reshape(242, 256, 3).astype(np.int16)
        m = np.abs(a - (218, 182, 218)).sum(2) < 30
        best = 0
        ys, xs = np.where(m[100:240, :])
        if len(ys) < n * 0.8: continue
        for y0 in range(100, 240 - th):
            row = m[y0:y0 + th]
            if row.sum() < n * 0.8: continue
            for x0 in range(0, 256 - tw):
                s = (row[:, x0:x0 + tw] & T).sum()
                if s > best: best = s
        if best >= n * 0.9: hits.append(i)
    runs = []; s = None
    for h in hits:
        if s is None or h - prev > 10: 
            if s is not None: runs.append((s, prev))
            s = h
        prev = h
    if s is not None: runs.append((s, prev))
    print(p, 'caption frames:', runs, flush=True)
