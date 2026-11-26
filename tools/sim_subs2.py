"""Run every scene's subtitle engine (v2) in the simulator on the patched data track, frame by frame,
with video memory preloaded from a real save state of that scene (work/survey) when there is one,
and read the subtitles back out of the simulated sprite table + video memory.
usage: sim_subs2.py <folder> <patch.sectors> [lo-hi]"""
import sys, os, json, struct, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import subs, yfont, narrowfont as NF
from sim6280 import CPU
from vram_survey import snap
root, patch = sys.argv[1], sys.argv[2]
lo, hi = (int(x) for x in sys.argv[3].split('-')) if len(sys.argv) > 3 else (1, 99)
d = bytearray(open(os.path.join(root, 'work/track02.bin'), 'rb').read()); o = bytes(d)
p = open(patch, 'rb').read()
for i in range(0, len(p), 2052):
    k = struct.unpack('<I', p[i:i+4])[0]; d[k*2048:(k+1)*2048] = p[i+4:i+2052]
f, _ = NF.font_bytes(); font = bytes(NF.NROWS) + f
G = {}
for c in range(0x20, yfont.LAST + 1): G.setdefault(tuple(font[(c - 32) * 14:(c - 31) * 14]), chr(c))
S = json.load(open(os.path.join(root, 'voice_clips/scenes.json')))
V = json.load(open(os.path.join(root, 'script/voice_subs.json'), encoding='utf-8'))
mem = bytearray(0x10000)
def site(pg):
    return 0x6000 + bytes(o[pg*2048:pg*2048+16384]).index(b'\x20\x3f\xe0')
def read_text(cpu):
    lines = [[' '] * subs.COLS, [' '] * subs.COLS]; n = 0
    sb = mem[0x2050] << 8 | mem[0x204F]
    for e in range(14):
        y, x, pat, at = (cpu.vram[sb + e*4 + k] for k in range(4))
        if not y or at != 0x018F: continue
        col = (x - 32) // 32; ln = (y - 64 - subs.Y_SCREEN) // 16; base = (pat & 0x7FE) << 5; n += 1
        for cell in range(2):
            w = base + cell * 64; rows = [cpu.vram[w + 16 + r] for r in range(16)]
            L = tuple(rows[r] >> 8 for r in range(1, 15)); R = tuple(rows[r] & 0xFF for r in range(1, 15))
            cc = col * 4 + cell * 2
            lines[ln][cc] = G.get(L, '?'); lines[ln][cc + 1] = G.get(R, '?')
    return tuple(''.join(l).strip() for l in lines), n
out = []; bad = 0; counts = subs.load_counts(bytes(o))
for s in S:
    key = s['file'][:-4]; pg = s['program_sector']
    if not lo <= int(key[5:7]) <= hi: continue
    cnt = counts[pg]
    cpu = CPU(mem); cpu.banks = {0x87: bytearray(d[2*2048:6*2048])}
    for k in range((cnt + 3) // 4): cpu.banks[0x68 + k] = bytearray(d[(pg + 4*k)*2048:(pg + 4*k + 4)*2048].ljust(8192, b'\0'))
    cpu.mpr = [0xFF, 0xF8, 0x87, 0x68, 0x69, 0x6A, 0x6B, 0]
    st = sorted(glob.glob(os.path.join(root, f'work/survey/{key[:7]}_*.state')))
    if st:
        v, r, sat = snap(st[0]); cpu.vram = list(v) + [0] * 32768
    v0 = list(cpu.vram[:32768])
    mem[0x204F] = 0; mem[0x2050] = 0x0F
    if st:
        w = open(st[0], 'rb').read()[21:21 + 8192]
        for k in (0x4E, 0x4F, 0x50): mem[0x2000 + k] = w[k]
        for k in (0xFD6, 0xFD7, 0xFD9, 0xFDA): mem[0x2000 + k] = w[k]
    for k in range(64 * 4): cpu.vram[0xF00 + k] = 0 if not st else cpu.vram[0xF00 + k]
    cpu.hooks[0xE03F] = lambda c: None
    cpu.hooks[0x40ED] = lambda c: None
    tgt = cpu.rw(site(pg) + 1)
    cpu.run(tgt)
    want = [tuple(x[3]) for x in subs.timeline(V[key])]
    bystate = {}; shown = []; got = []; prev = None; frames = int(s['seconds'] * 60) + 600; maxst = 0
    for fr in range(frames):
        ps0 = mem[subs.BSS + 6]
        cpu.steps = 0; cpu.run(0x7FFC, limit=400000); maxst = max(maxst, cpu.steps)
        bystate[ps0] = max(bystate.get(ps0, 0), cpu.steps)
        if cpu.rd(0x40ED) == 0x4C:
            cpu.steps = 0; cpu.run(cpu.rw(0x40EE), limit=400000); maxst = max(maxst, cpu.steps)
        t, n = read_text(cpu)
        if os.environ.get('DBG4') and 100 < fr < 175: print(fr, t, n, [tuple(cpu.vram[0xF00+e*4:0xF00+e*4+4]) for e in (0,1,2,3,4,58,59,60,61,62,63)])
        if os.environ.get('DBG3') and fr % 30 == 0 and 450 < fr < 1500: print(fr, n, t, )
        if os.environ.get('DBG2') and fr < 700 and fr % 5 == 0: print(fr, 'ON PS LEN K CELL', [mem[subs.BSS + k] for k in range(4, 10)], 'AQ NQ CQ', [mem[subs.BSS + k] for k in range(13, 16)], 'NADR', [mem[subs.BSS + 24 + k] for k in range(7)])
        if n and t != prev: got.append(t); shown.append(fr); (os.environ.get('DBG') and print(fr, n, t))
        prev = t if n else None
    starts = [x[1] for x in subs.timeline(V[key])]
    late = max((f - st for f, st in zip(shown, starts)), default=0)
    ok = want == got
    diff = sum(1 for i in range(32768) if not 0xF00 <= i < 0x1000 and cpu.vram[i] != v0[i]) if st else 0
    if not ok:
        bad += 1; out.append(f'{key}: MISMATCH want {len(want)} got {len(got)}')
        for w, g in zip(want, got):
            if w != g: out.append(f'   want {w}\n   got  {g}')
    else: out.append(f'{key}: {len(got)} cues ok, max instr/frame {maxst}, latest {late} frames')
    if diff: out.append(f'   VRAM not restored: {diff} words'); bad += 1
print('\n'.join(out)); print('bad', bad)
