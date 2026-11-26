"""Run every scene's subtitle engine in the HuC6280 simulator, frame by frame, on the patched data
track, and read the subtitles back out of the simulated VRAM (sprite patterns -> letters).
usage: sim_subs.py <project folder> <patch.sectors>   -> prints any mismatch, writes work/sim_subs.txt"""
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subs, yfont, narrowfont as NF
from sim6280 import CPU
root, patch = sys.argv[1], sys.argv[2]
lo, hi = (int(x) for x in sys.argv[3].split('-')) if len(sys.argv) > 3 else (1, 99)
d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read())
p = open(patch, 'rb').read()
for i in range(0, len(p), 2052):
    k = struct.unpack('<I', p[i:i+4])[0]; d[k*2048:(k+1)*2048] = p[i+4:i+2052]
f, _ = NF.font_bytes(); font = bytes(NF.NROWS) + f
G = {}
for c in range(0x20, yfont.LAST + 1):
    G.setdefault(tuple(font[(c - 32) * 14:(c - 31) * 14]), chr(c))
S = json.load(open(os.path.join(root, 'voice_clips/scenes.json')))
V = json.load(open(os.path.join(root, 'script/voice_subs.json'), encoding='utf-8'))
mem = bytearray(0x10000)
def banks(prog):
    return {0x87: bytearray(d[2*2048:6*2048]), 0x68: bytearray(d[prog*2048:prog*2048+8192]),
            0x69: bytearray(d[prog*2048+8192:prog*2048+16384])}
def call_target(b):
    for i in range(0x100, 0x400):
        if b[i] == 0x20 and b[i+2] >= 0x60 and b[i+2] < 0xA0 and b[i+1:i+3] != b'\x3f\xe0':
            pass
    return None
def read_text(cpu):
    lines = ['', '']
    for spr in range(subs.NSPR):
        for cell in range(4):
            w = 0x800 + (spr * 4 + cell) * 64
            rows = [cpu.vram[w + 16 + r] for r in range(16)]
            L = tuple(rows[r] >> 8 for r in range(1, 15)); R = tuple(rows[r] & 0xFF for r in range(1, 15))
            lines[cell >> 1] += G.get(L, '?') + G.get(R, '?')
    return [l.strip() for l in lines]
out = []; bad = 0; cpus = {}
calls = {}
for s in S:
    pg = s['program_sector']; b = d[pg*2048:pg*2048+16384]
    key = s['file'][:-4]
    orig = bytes(open(os.path.join(root, 'work/track02.bin'), 'rb').read()[pg*2048:pg*2048+16384]) if False else None
    calls[key] = pg
# the original voice call sites
o = open(os.path.join(root, 'work/track02.bin'), 'rb')
def site(pg):
    o.seek(pg * 2048); b = o.read(16384)
    return 0x6000 + b.index(b'\x20\x3f\xe0')
for s in S:
    key = s['file'][:-4]; pg = s['program_sector']
    if not lo <= int(key[5:7]) <= hi: continue
    cpu = CPU(mem); cpu.banks = banks(pg); cpu.mpr = [0xFF, 0xF8, 0x87, 0x68, 0x69, 0, 0, 0]
    cpu.hooks[0xE03F] = lambda c: None
    c = site(pg); tgt = cpu.rw(c + 1)
    assert cpu.rd(0x7FFA) == ord('Y') and cpu.rd(0x7FFB) == ord('S'), key
    cpu.run(tgt)
    want = [tuple(x[3]) for x in subs.timeline(V[key])]
    got = []; shown = False; frames = int(s['seconds'] * 60) + 600
    for fr in range(frames):
        cpu.steps = 0; cpu.run(0x7FFC, limit=200000)
        y = cpu.vram[0xF00 + 56 * 4]
        if y and not shown: got.append(tuple(read_text(cpu)))
        shown = bool(y)
    ok = [tuple(l for l in w) for w in want] == got
    if not ok:
        bad += 1; out.append(f'{key}: MISMATCH'); out += [f'   want {w}\n   got  {g}' for w, g in zip(want, got) if w != g]
        if len(want) != len(got): out.append(f'   counts {len(want)} {len(got)}')
    else: out.append(f'{key}: {len(got)} cues ok')
    if key.startswith('scene41') or key.startswith('scene46'): pass
open(os.path.join(root, f'work/sim_subs_{lo}-{hi}.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[-60:])); print('bad', bad)
