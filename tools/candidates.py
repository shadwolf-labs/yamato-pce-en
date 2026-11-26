"""From a save state taken at a scene's voice start: 256-word VRAM blocks that are all zero and not shown
(visible BAT, its tiles, SAT, sprites) -> candidate subtitle blocks, printed as merged ranges."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell_usage import cells
u, v = cells(sys.argv[1])
blocks = [b for b in range(128) if not any(u[b*4:b*4+4]) and all(x == 0 for x in v[b*256:(b+1)*256])]
runs = []
for b in blocks:
    if runs and runs[-1][1] == b - 1: runs[-1][1] = b
    else: runs.append([b, b])
print(len(blocks), ' '.join(f'{a*256:04X}-{b*256+255:04X}' for a, b in runs))
