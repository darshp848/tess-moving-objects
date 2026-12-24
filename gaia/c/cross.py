"""crossings of known objects through the two fields of view. Output cross/<spkid>.npy
columns: obmt(ns) fov(0/1) ra dec ac(deg) scanangle V r delta phase rate(as/h) sig3ra sig3dec tcb_jd2010"""
import sys;sys.path.insert(0,'code')
from geo import *;import numba as nb,glob,time,os
from scipy.interpolate import CubicSpline
AL=1752/206264.806
S=load();N=len(S['jd'])
@nb.njit(parallel=True,fastmath=True)
def scan(T,V,jd,P,A,C,al,zmax,w):
    "flag steps where the object is inside the AC range and crosses AL during the step"
    n=len(jd);fl=np.zeros(n,np.uint8);t0=T[0];cz=np.sin(zmax)
    for i in nb.prange(n):
        x=jd[i]-t0;k=int(x)
        if k<0 or k>=len(T)-1:continue
        f=x-k
        v0=V[k,0]*(1-f)+V[k+1,0]*f;v1=V[k,1]*(1-f)+V[k+1,1]*f;v2=V[k,2]*(1-f)+V[k+1,2]*f
        z=v0*C[i,0]+v1*C[i,1]+v2*C[i,2]
        if abs(z)>cz:continue
        c=v0*P[i,0]+v1*P[i,1]+v2*P[i,2]
        if c<.9:continue
        s=v0*A[i,0]+v1*A[i,1]+v2*A[i,2]
        a=np.arctan2(s,c)-al
        if a>=-2e-6 and a<w:fl[i]=1
    return fl
def rd(f):
    L=open(f).read();L=L[L.index('$$SOE')+6:L.index('$$EOE')].strip().split('\n');q=[]
    fl=lambda s:float(s) if s.strip() not in('','n.a.') else np.nan
    for l in L:
        c=l.split(',');q.append([fl(c[j]) for j in (3,4,5,7,9,11,12,13)])
    return np.array(q)   # ra dec V r delta phase s_ra s_dec
if __name__=='__main__':
    os.makedirs('cross',exist_ok=True)
    B=[]
    for F in '12':
        o=np.empty((3,N,3),np.float32)
        for a in range(0,N,2000000):
            for q,x in enumerate(basis(S['r'+F][a:a+2000000],S['d'+F][a:a+2000000],S['s'+F][a:a+2000000])):o[q,a:a+2000000]=x
        B.append(o)
    jd=S['jd']+2455197.5            # TCB
    tt=jd-1.550519768e-8*(jd-2443144.5)      # -> TT (to ms)
    once='once' in sys.argv;t0=time.time();n=0
    while 1:
        for f in glob.glob('hz/*.txt'):
            sp=f[3:-4];o=f'cross/{sp}.npy'
            if os.path.exists(o):continue
            try:q=rd(f)
            except ValueError:continue
            T=2456858.5+np.arange(len(q));V=uv(q[:,0],q[:,1]);cs=CubicSpline(T,V);cq=CubicSpline(T,np.nan_to_num(q[:,2:],nan=-1))
            out=[]
            for F in(0,1):
                ix=np.flatnonzero(scan(T,V,tt,B[F][0],B[F][1],B[F][2],AL,.0082,60.2*10/206264.8))
                if not len(ix):continue
                n1='12'[F];p,a,c=basis(S['r'+n1][ix],S['d'+n1][ix],S['s'+n1][ix]);j=np.minimum(ix+1,N-1);p1,a1,c1=basis(S['r'+n1][j],S['d'+n1][j],S['s'+n1][j])
                v=cs(tt[ix]);v/=np.linalg.norm(v,axis=1)[:,None]
                w=np.arccos(np.clip((p*p1).sum(1),-1,1))/(S['ob'][j]-S['ob'][ix])
                dt=(np.arctan2((v*a).sum(1),(v*p).sum(1))-AL)/w
                g=np.clip(dt/(S['ob'][j]-S['ob'][ix]),0,1)[:,None];cc=c*(1-g)+c1*g
                tx=tt[ix]+dt/86400e9;v=cs(tx);dv=cs(tx+1/24)-cs(tx-1/24);v/=np.linalg.norm(v,axis=1)[:,None]
                ra=np.degrees(np.arctan2(v[:,1],v[:,0]))%360;de=np.degrees(np.arcsin(v[:,2]))
                e=np.array(cq(tx))
                out.append(np.c_[S['ob'][ix]+dt,np.full(len(ix),F),ra,de,np.degrees(np.arcsin((v*cc).sum(1))),S['s'+n1][ix],e[:,0],e[:,1],e[:,2],e[:,3],np.linalg.norm(dv,axis=1)*206264.8/2,e[:,4],e[:,5],tx])
            x=np.concatenate(out) if out else np.zeros((0,14));x=x[np.argsort(x[:,0])];np.save(o,x);n+=1
            if n%50==1:print(n,sp,len(x),round(time.time()-t0,1),flush=True)
        if once:break
        time.sleep(20)
