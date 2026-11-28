# vs_jp.py <ours.avi> <jp.avi> [n]: frames of ours (picture rows 0-165, subtitle band excluded) with no close JP frame within +-90
import sys, subprocess, numpy as np
FPS=59.94
def load(p, n):
    P=subprocess.Popen(['ffmpeg','-loglevel','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    fr=[]
    while len(fr)<n:
        x=P.stdout.read(256*242*3)
        if len(x)<256*242*3: break
        a=np.frombuffer(x,np.uint8).reshape(242,256,3)
        fr.append(a[:165:2,::2].astype(np.int16))
    P.kill(); return fr
n=int(sys.argv[3]) if len(sys.argv)>3 else 7000
A=load(sys.argv[1],n); B=load(sys.argv[2],n)
bad=[]
for i,a in enumerate(A):
    lo=max(0,i-90); hi=min(len(B),i+90)
    best=min(np.abs(a-B[j]).mean() for j in range(lo,hi,1))
    if best>6: bad.append((i,round(best,1)))
print('frames',len(A),'unmatched',len(bad))
g=[];
for i,b in bad:
    if g and i-g[-1][1]<=3: g[-1][1]=i; g[-1][2]=max(g[-1][2],b)
    else: g.append([i,i,b])
for s,e,b in g: print('  %d-%d (rec %.2f-%.2f s) worst %.1f'%(s,e,s/FPS,e/FPS,b))
