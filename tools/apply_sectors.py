"""Apply a .sectors patch (records: u32 data-track sector index + 2048 bytes) to a copy of the Yamato disc.
Each patched sector is written to track 2 and, when the backup copy on track 16 matched the original,
to track 16 as well. Resume-safe: finishes a partial copy, patching is idempotent.
usage: apply_sectors.py <project folder> <patch.sectors> <test name>"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cdsector
T2, T16 = (0*60+47)*75+65, (28*60+3)*75+4
folder, patch, name = sys.argv[1], sys.argv[2], sys.argv[3]
src = os.path.join(folder, 'Uchuu Senkan Yamato (JP).img')
outdir = os.path.join(folder, f'test_{name}'); os.makedirs(outdir, exist_ok=True)
out = os.path.join(outdir, f'Yamato_test{name}.img')
total = os.path.getsize(src); have = os.path.getsize(out) if os.path.exists(out) else 0
with open(src, 'rb') as fi, open(out, 'ab') as fo:
    fi.seek(have)
    while True:
        b = fi.read(8 << 20)
        if not b: break
        fo.write(b)
assert os.path.getsize(out) == total
p = open(patch, 'rb').read(); n = m = 0
with open(src, 'rb') as fo_, open(out, 'r+b') as f:
    for i in range(0, len(p), 2052):
        k = struct.unpack('<I', p[i:i+4])[0]; data = p[i+4:i+2052]
        fo_.seek((T2 + k) * 2352); orig2 = fo_.read(2352)
        fo_.seek((T16 + k) * 2352); orig16 = fo_.read(2352)
        targets = [T2 + k] + ([T16 + k] if orig16[16:2064] == orig2[16:2064] else [])
        for lba in targets:
            f.seek(lba * 2352); s = bytearray(f.read(2352))
            assert s[:12] == bytes([0] + [255]*10 + [0])
            s[16:2064] = data; f.seek(lba * 2352); f.write(cdsector.fix_mode1(s)); m += 1
        n += 1
c = open(os.path.join(folder, 'Uchuu Senkan Yamato (JP).cue'), encoding='latin-1').read()
c = c.split('\nREM DISC HASHES')[0].replace('Uchuu Senkan Yamato (JP).img', os.path.basename(out))
open(os.path.join(outdir, f'Yamato_test{name}.cue'), 'w').write(c + '\n')
print(name, 'patched', n, 'sectors (', m, 'writes incl. track 16 copies )')
