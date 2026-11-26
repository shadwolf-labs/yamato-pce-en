# make_jumps.py: one emulator save state per cutscene (work/jump/sceneNN.state).
# Each is work/jump_e009.state (paused at the BIOS CD read during CONTINUE) with the read redirected to
# that scene's program, using the game's own load request (sector, sector count) found on the disc.
# The scene is read from whatever disc is loaded, so the states work with every build.
import json, os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
# second argument 'jp': states for the original Japanese disc (from work/jp_jump_e009.state, into work/jump_jp/)
jp = len(sys.argv) > 2 and sys.argv[2] == 'jp'
S = json.load(open(os.path.join(root, 'voice_clips/scenes.json')))
img = os.path.join(root, 'Uchuu Senkan Yamato (JP).img'); T2 = 3590
f = open(img, 'rb'); d = bytearray()
for s in range(34000): f.seek((T2 + s) * 2352 + 16); d += f.read(2048)
count = {}
for m in re.finditer(rb'\xa9(.)\x8d\x55\x26\xa9(.)\x8d\x57\x26', d, re.S):
    j = m.start(); sec = (m.group(1)[0] << 8) | m.group(2)[0]
    c = re.search(rb'\xa9(.)\x8d\x4e\x26', d[j - 30:j + 40], re.S)
    if c and c.group(1)[0]: count[sec] = max(count.get(sec, 0), c.group(1)[0])
base = bytearray(open(os.path.join(root, 'work/jp_jump_e009.state' if jp else 'work/jump_e009.state'), 'rb').read())
R = base.find(bytes.fromhex('5a00680000029c06')) - 0xF8                                                     # RAM $2000 is at this file offset
assert base[R + 0xF8:R + 0x100] == bytes.fromhex('5a00680000029c06')
for i, s in enumerate(S, 1):
    p = s['program_sector']; n = count[p]
    st = bytearray(base)
    st[R + 0xF8:R + 0x100] = bytes([n, 0, 0x68, 0, 0, p >> 8, p & 0xFF, 6])
    st[R + 0x64E:R + 0x659] = bytes([n, 0, 0, 0x68, 0, 0, 0, p >> 8, 0, p & 0xFF, 6])
    open(os.path.join(root, ('work/jump_jp/' if jp else 'work/jump/') + 'scene%02d.state' % i), 'wb').write(st)
    print('scene%02d sector %5d count %3d  %4.0f s' % (i, p, n, s['seconds']))
