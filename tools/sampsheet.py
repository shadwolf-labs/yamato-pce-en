# sampsheet.py <avi> <every N frames> <out.png>: one tile every N frames
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
p, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 242, 256, 3)
idx = list(range(0, len(fr), n)); C = 10; R = (len(idx) + C - 1) // C
sh = Image.new('RGB', (C * 256, R * 254), 'gray'); d = ImageDraw.Draw(sh)
for k, i in enumerate(idx):
    x, y = (k % C) * 256, (k // C) * 254; sh.paste(Image.fromarray(fr[i]), (x, y + 12)); d.text((x + 2, y), str(i + 1), fill='yellow')
sh.save(out)
