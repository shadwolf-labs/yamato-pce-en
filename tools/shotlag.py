# shotlag.py <original.avi> <build.avi>: for each cut in the original, the frame where the build shows the
# same picture (top 150 rows, no subtitles there) -> how late the build's picture runs
import sys, subprocess, numpy as np
def load(p):
    pr = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    n = len(pr) // (256 * 242); return np.frombuffer(pr[:n * 256 * 242], np.uint8).reshape(n, 242, 256)[:, 20:150, :].astype(np.int16)
A, B = load(sys.argv[1]), load(sys.argv[2])
cuts = [0] + [i for i in range(1, len(A)) if np.abs(A[i] - A[i - 1]).mean() > 25 and A[i].mean() > 8]
last = 0
for c in cuts:
    if A[c].mean() < 8: continue
    lo = max(0, c - 300); hi = min(len(B), c + 900)
    d = [np.abs(B[j] - A[c]).mean() for j in range(lo, hi)]
    j = int(np.argmin(d)) + lo
    if min(d) < 3 and j != last: print('cut at %5d (%.1f s)  build shows it at %5d  late by %4d frames (%.2f s)' % (c, c / 59.94, j, j - c, (j - c) / 59.94)); last = j
