# boot_scan.py <avi>: subtitle segments, cuts and blacks; maps them to track time via the cdda_en line starts
import sys, subprocess, numpy as np, statistics
sys.path.insert(0, 'tools'); import cdda_en
p = sys.argv[1]; FPS = 59.94
P = subprocess.Popen(['ffmpeg','-loglevel','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE)
segs = []; cur = None; prev = None; events = []; i = 0; dark_run = None
while True:
    x = P.stdout.read(256*242*3)
    if len(x) < 256*242*3: break
    f = np.frombuffer(x, np.uint8).reshape(242,256,3)
    a = f[170:214].astype(int); W = (a.min(2) > 200); D = (a.max(2) < 40)
    m = W & (np.roll(D,1,1)|np.roll(D,-1,1)|np.roll(D,1,0)|np.roll(D,-1,0))
    on = m.sum() > 40
    sig = (tuple(np.nonzero(m.any(0))[0][[0,-1]]), tuple(np.nonzero(m.any(1))[0][[0,-1]])) if on else None
    if on and cur is None: cur = [i, i, sig]
    elif on and cur is not None and (abs(sig[0][0]-cur[2][0][0])>4 or abs(sig[0][1]-cur[2][0][1])>4 or abs(sig[1][0]-cur[2][1][0])>4): cur[1]=i-1; segs.append(cur); cur=[i,i,sig]
    elif not on and cur is not None: cur[1] = i-1; segs.append(cur); cur = None
    pic = f[:165].astype(np.int16); br = pic.mean()
    if br < 4:
        if dark_run is None: dark_run = i
    else:
        if dark_run is not None: events.append((dark_run, i-1, 'black')); dark_run = None
        if prev is not None and np.abs(pic-prev).mean() > 25: events.append((i, i, 'cut'))
    prev = pic; i += 1
segs = [s for s in segs if s[1]-s[0] > 8]
mg = []
for sg in segs:
    if mg and sg[2] == mg[-1][2] and sg[0] - mg[-1][1] < 40: mg[-1][1] = sg[1]
    else: mg.append(sg)
segs = mg
for sg in segs: print('seg %6.2f-%6.2f %s' % (sg[0]/FPS, sg[1]/FPS, sg[2]))
print('frames', i, 'segments', len(segs))
lines = [(5,)+l for l in cdda_en.CDDA[5]] + [(6,)+l for l in cdda_en.CDDA[6]]
segs = [(a/FPS, b/FPS) for a, b, _ in segs]
o5 = segs[0][0] - cdda_en.CDDA[5][0][0]
end5 = o5 + cdda_en.CDDA[5][-1][1]
o6 = [a for a, b in segs if a > end5 + 1][0] - cdda_en.CDDA[6][0][0]
print('origin t5 %.2f s, t6 %.2f s (rec time of track t=0)' % (o5, o6))
EV = [(e[0]/FPS, e[1]/FPS, e[2]) for e in events]
for l in lines:
    o = o5 if l[0] == 5 else o6
    sh = [(a-o, b-o) for a, b in segs if a-o < l[2]+0.2 and b-o > l[1]-0.2]
    st = min(a for a, b in sh) if sh else None; en = max(b for a, b in sh) if sh else None
    ev = [(k, round(a-o,2), round(b-o,2)) for a, b, k in EV if b-o > l[1]-1.0 and a-o < l[2]+1.0]
    cross = [e for e in ev if st is not None and ((e[0]=='cut' and st+0.05 < e[1] < en-0.05) or (e[0]=='black' and e[1] < en-0.05 and e[2] > st+0.05))]
    print('t%d plan %6.2f-%6.2f shown %s %-42s %s %s' % (l[0], l[1], l[2], ('%6.2f-%6.2f' % (st, en)) if sh else '   --   ', l[3][:42].replace('_',' '), ev, ' <-- CROSSES' if cross else ''))
