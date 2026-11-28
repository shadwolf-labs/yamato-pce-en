# flash_scan.py <avi> <o5> <o6>: anything shown in the subtitle band for under 0.25 s (blinks, fragments)
import sys, subprocess, numpy as np
p=sys.argv[1]; o5=float(sys.argv[2]); o6=float(sys.argv[3]); FPS=59.94
P=subprocess.Popen(['ffmpeg','-loglevel','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
i=0; run=None; prev=None; out=[]
while True:
    x=P.stdout.read(256*242*3)
    if len(x)<256*242*3: break
    f=np.frombuffer(x,np.uint8).reshape(242,256,3)
    a=f[170:214].astype(int); W=(a.min(2)>200); D=(a.max(2)<40)
    m=W&(np.roll(D,1,1)|np.roll(D,-1,1)|np.roll(D,1,0)|np.roll(D,-1,0))
    sig=m.sum()>15
    if sig and run is None: run=i
    if not sig and run is not None:
        if i-run<15:
            t=i/FPS; tt=('t5 %.2f'%(run/FPS-o5)) if run/FPS<o6-2 else ('t6 %.2f'%(run/FPS-o6))
            out.append('%s (%d frames)'%(tt,i-run))
        run=None
    i+=1
print('\n'.join(out) or 'none')
