"""Extract the 2048-byte user data of the Mode 1 data tracks from the raw .img."""
import sys, os
folder = sys.argv[1]
img = os.path.join(folder, 'Uchuu Senkan Yamato (JP).img')
TRACKS = {'track02': ((0*60+47)*75+65, (8*60+32)*75+64), 'track16': ((28*60+3)*75+4, None)}
n = os.path.getsize(img) // 2352
with open(img, 'rb') as f:
    for name, (a, b) in TRACKS.items():
        b = b or n
        with open(os.path.join(folder, 'work', name + '.bin'), 'wb') as o:
            f.seek(a * 2352)
            for i in range(a, b):
                s = f.read(2352)
                assert s[:12] == bytes([0] + [255]*10 + [0]) and s[15] == 1, (name, i)
                o.write(s[16:2064])
        print(name, 'LBA', a, 'sectors', b - a)
