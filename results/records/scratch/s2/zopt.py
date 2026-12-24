# free linear-in-time + curvature shift: offset(x,y) + rate(x,y), on the zero-vr orbit; image of S/N; subpixel
from zstack import *
x=np.load('x0.npy'); R,ep,S0,A,B=loadall(float(sys.argv[1]),float(sys.argv[2]),x); n=len(R); day=np.array([r['day'] for r in R]); I=np.arange(n)
m=abs(A)/np.sqrt(np.maximum(B,1e-12))>12; A[m]=0;B[m]=0
from scipy.ndimage import shift
# grid of rates arcsec/day, full map of offsets +-25
best=[]; w=int(sys.argv[3]) if len(sys.argv)>3 else 25; M={}
for vx in np.arange(-2,2.01,.1):
    for vy in np.arange(-1.6,1.61,.1):
        P=np.zeros((2*w+1,2*w+1));Q=P.copy()
        for i in I:
            cx=int(round(vx*day[i]))+HALF; cy=int(round(vy*day[i]))+HALF; P+=A[i,cy-w:cy+w+1,cx-w:cx+w+1]; Q+=B[i,cy-w:cy+w+1,cx-w:cx+w+1]
        z=P/np.sqrt(np.maximum(Q,1e-9)); k=np.unravel_index(z.argmax(),z.shape); best.append((z[k],vx,vy,k[1]-w,k[0]-w,25-2.5*np.log10(max(P[k],1e-9)/Q[k])))
best.sort(reverse=True)
seen=[]
for b in best:
    if all(np.hypot(b[3]-s[3],b[4]-s[4])>4 for s in seen): seen.append(b); print('S/N %.2f rate %.1f %.1f off %d %d mag %.2f'%b)
    if len(seen)>7: break
