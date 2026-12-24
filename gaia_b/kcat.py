"""Known-object table: every JPL small body with a > 3.7 au or e > 0.98, integrated with Sun and four planets over the
Gaia log (states every 4 days). build: kcat.py build dist_a.json dist_c.json planets26.npz kcat.npz
Use: Known(path).match(jd, U, R, tol) -> nearest known object to a list of detections (light time included)."""
import sys,json,time,numpy as np,numba as nb
K=0.01720209895; MU=K*K; AS=206264.806
def state(e,q,i,om,w,tp,t):
    i,om,w=np.radians([i,om,w]); dt=t-tp
    if abs(e-1)<1e-6: e=1-1e-6 if e<1 else 1+1e-6
    a=q/(1-e); n=K/abs(a)**1.5; M=n*dt
    if e<1:
        M=(M+np.pi)%(2*np.pi)-np.pi; lo,hi=-np.pi,np.pi
        E=M+e*np.sin(M)
        for _ in range(200):
            f=E-e*np.sin(E)-M; E1=E-f/(1-e*np.cos(E))
            if f>0: hi=E
            else: lo=E
            if not lo<E1<hi: E1=.5*(lo+hi)
            if abs(E1-E)<1e-14: E=E1;break
            E=E1
        c,s=np.cos(E),np.sin(E); x=a*(c-e);y=a*np.sqrt(1-e*e)*s; Ed=n/(1-e*c); vx=-a*s*Ed;vy=a*np.sqrt(1-e*e)*c*Ed
    else:
        H=np.arcsinh(M/e)
        for _ in range(100):
            d=(e*np.sinh(H)-H-M)/(e*np.cosh(H)-1); H-=d
            if abs(d)<1e-14: break
        c,s=np.cosh(H),np.sinh(H); x=a*(c-e);y=-a*np.sqrt(e*e-1)*s; Hd=n/(e*c-1); vx=a*s*Hd;vy=-a*np.sqrt(e*e-1)*c*Hd
    P=np.array([np.cos(w)*np.cos(om)-np.sin(w)*np.sin(om)*np.cos(i),np.cos(w)*np.sin(om)+np.sin(w)*np.cos(om)*np.cos(i),np.sin(w)*np.sin(i)])
    Q=np.array([-np.sin(w)*np.cos(om)-np.cos(w)*np.sin(om)*np.cos(i),-np.sin(w)*np.sin(om)+np.cos(w)*np.cos(om)*np.cos(i),np.cos(w)*np.sin(i)])
    return np.r_[x*P+y*Q,vx*P+vy*Q]
@nb.njit
def ppos(t,pos,o):
    f=t/2.; k=int(np.floor(f)); k=min(max(k,1),len(pos)-3); s=f-k
    w0=-s*(s-1)*(s-2)/6;w1=(s+1)*(s-1)*(s-2)/2;w2=-(s+1)*s*(s-2)/2;w3=(s+1)*s*(s-1)/6
    for p in range(5):
        for q in range(3): o[p,q]=w0*pos[k-1,p,q]+w1*pos[k,p,q]+w2*pos[k+1,p,q]+w3*pos[k+2,p,q]
@nb.njit
def ac(y,o,gm,a):
    a[:]=0.
    for p in range(5):
        x=o[p,0]-y[0];w=o[p,1]-y[1];z=o[p,2]-y[2];r2=x*x+w*w+z*z;f=gm[p]/(r2*np.sqrt(r2));a[0]+=f*x;a[1]+=f*w;a[2]+=f*z
@nb.njit
def adv(y,t,t1,pos,gm):
    o=np.empty((5,3));a1=np.empty(3);a2=np.empty(3);a3=np.empty(3);a4=np.empty(3);x=np.empty(3)
    while abs(t1-t)>1e-9:
        ppos(t,pos,o); r=np.sqrt((y[0]-o[0,0])**2+(y[1]-o[0,1])**2+(y[2]-o[0,2])**2)
        rj=min(np.sqrt((y[0]-o[1,0])**2+(y[1]-o[1,1])**2+(y[2]-o[1,2])**2)*3,99.)
        r=min(r,rj); h=4. if r>4.5 else (1. if r>2 else (.25 if r>.8 else .03)); h=min(h,abs(t1-t)); h=h if t1>t else -h
        ac(y,o,gm,a1); ppos(t+h/2,pos,o)
        for q in range(3): x[q]=y[q]+h/2*y[3+q]
        ac(x,o,gm,a2)
        for q in range(3): x[q]=y[q]+h/2*(y[3+q]+h/2*a1[q])
        ac(x,o,gm,a3); ppos(t+h,pos,o)
        for q in range(3): x[q]=y[q]+h*(y[3+q]+h/2*a2[q])
        ac(x,o,gm,a4)
        for q in range(3): y[q]+=h*y[3+q]+h*h/6*(a1[q]+a2[q]+a3[q])
        for q in range(3): y[3+q]+=h/6*(a1[q]+2*a2[q]+2*a3[q]+a4[q])
        t+=h
@nb.njit(parallel=True)
def table(S,t0,n0,n,pos,gm):
    out=np.empty((len(S),n,6),np.float64)
    for i in nb.prange(len(S)):
        T0=4.*n0; Tm=4.*(n0+n-1); y=S[i].copy(); t=t0[i]
        if t>=Tm:
            adv(y,t,Tm,pos,gm)
            for k in range(n-1,-1,-1):
                out[i,k]=y
                if k: adv(y,4.*(n0+k),4.*(n0+k-1),pos,gm)
        elif t<=T0:
            adv(y,t,T0,pos,gm)
            for k in range(n):
                out[i,k]=y
                if k<n-1: adv(y,4.*(n0+k),4.*(n0+k+1),pos,gm)
        else:
            m=int(np.floor(t/4.))-n0; z=y.copy(); adv(z,t,4.*(n0+m),pos,gm)
            for k in range(m,-1,-1):
                out[i,k]=z
                if k: adv(z,4.*(n0+k),4.*(n0+k-1),pos,gm)
            z=y.copy(); adv(z,t,4.*(n0+m+1),pos,gm)
            for k in range(m+1,n):
                out[i,k]=z
                if k<n-1: adv(z,4.*(n0+k),4.*(n0+k+1),pos,gm)
    return out
@nb.njit(parallel=True)
def near(tab,t00,jd,U,R):
    """largest offset (arcsec) of each known object from the detections"""
    N=len(tab); out=np.empty(N)
    for i in nb.prange(N):
        w=0.; x=np.empty(3)
        for d in range(len(jd)):
            tau=0.
            for it in range(3):
                f=(jd[d]-tau-t00)/4.;k=min(max(int(np.floor(f)),0),tab.shape[1]-2);s=f-k
                r2=0.
                for q in range(3):
                    x[q]=(2*s**3-3*s**2+1)*tab[i,k,q]+(s**3-2*s**2+s)*4*tab[i,k,3+q]+(3*s**2-2*s**3)*tab[i,k+1,q]+(s**3-s**2)*4*tab[i,k+1,3+q]-R[d,q]; r2+=x[q]**2
                r=np.sqrt(r2); tau=r/173.144633
            e=0.
            for q in range(3): e+=(x[q]/r-U[d,q])**2
            e=np.sqrt(e)*AS
            w=max(w,e if np.isfinite(e) else 1e9)
            if w>7200: break
        out[i]=w
    return out
class Known:
    def __init__(s,p):
        z=np.load(p,allow_pickle=True); s.tab=z['tab'];s.t00=float(z['t00']);s.name=z['name'];s.H=z['H']; ok=(np.abs(s.tab)<1e3).all((1,2)); s.tab=s.tab[ok];s.name=s.name[ok];s.H=s.H[ok]; print('known objects usable',ok.sum(),'dropped',(~ok).sum())
    def match(s,jd,U,R): 
        o=near(s.tab,s.t00,jd,U,R); i=int(np.nanargmin(o)); return s.name[i],float(o[i]),i
if __name__=='__main__':
    t=time.time(); pl=np.load(sys.argv[4]); tp0=float(pl['t0']);pos=np.ascontiguousarray(pl['pos']);gm=pl['gm'].copy(); gm[0]=MU*(1+1/328900.56+1/408523.7+1/3098708+1/6023600); S=[];T=[];N=[];H=[]; Tend=2.*(len(pos)-3)
    seen=set()
    for f in sys.argv[2:4]:
        d=json.load(open(f)); 
        for r in d['data']:
            if any(r[k] is None for k in range(1,8)): continue
            e,q,i,om,w,tp,ep=map(float,r[1:8]); te=min(max(ep,tp0+4),tp0+Tend)
            sv=state(e,q,i,om,w,tp,te); o=np.empty((5,3)); ppos(te-tp0,pos,o); o2=np.empty((5,3));ppos(te-tp0+.5,pos,o2);o1=np.empty((5,3));ppos(te-tp0-.5,pos,o1)
            sv[:3]+=o[0]; sv[3:]+=(o2-o1)[0]; S.append(sv);T.append(te-tp0);N.append(r[0].strip());H.append(float(r[8]) if r[8] else np.nan)
    S=np.array(S);n0=int(np.floor((2456855-tp0)/4)); n=int(np.ceil((2458890-tp0)/4))-n0
    tab=table(S,np.array(T),n0,n,pos,gm); np.savez(sys.argv[5],tab=tab,t00=tp0+4*n0,name=np.array(N,dtype=object),H=np.array(H)); print('objects',len(N),'bad',(~np.isfinite(tab)).any((1,2)).sum(),round(time.time()-t),'s')
