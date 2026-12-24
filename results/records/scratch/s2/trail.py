from ext import *
z=np.load('ext2.npz'); A,C_,day=z['A'],z['C'],z['day']  # flux*w, w maps in frame of x0 orbit
P,Q=A.sum(0),C_.sum(0); D=np.where(Q>.3*np.median(Q),P/np.maximum(Q,1e-9),0); ok=Q>.3*np.median(Q)
def bg(D): 
    m=np.median(D[ok]); return np.where(ok,D-m,0)
D=bg(D); yy,xx=np.mgrid[-100:101,-100:101]
def kern(L,W_,pa):
    t=np.radians(pa); u=xx*np.sin(t)+yy*np.cos(t); v=xx*np.cos(t)-yy*np.sin(t); k=np.exp(-.5*(v/W_)**2-.5*(u/max(L,W_))**2); return k/np.sqrt((k**2).sum())
from scipy.signal import fftconvolve as fc
in_=(abs(xx)<70)&(abs(yy)<70)
for W_ in (1.2,2,3,5):
    for L in (1.2,3,6,10,15,25):
        if L<W_: continue
        o=[]
        for pa in range(0,180,15):
            m=fc(D,kern(L,W_,pa),'same'); sd=1.4826*np.median(abs(m[in_])); s=m/sd; c=(np.hypot(xx,yy)<8); far=in_&(np.hypot(xx,yy)>35); o.append((s[c].max(),pa,xx[c][s[c].argmax()],yy[c][s[c].argmax()],s[far].max()))
        b=max(o); print('width %.1f length %.1f: S/N %.1f PA %d at %d %d; far max (any PA) %.1f'%(W_,L,*b[:4],max(q[4] for q in o)))
        if L==W_: continue
