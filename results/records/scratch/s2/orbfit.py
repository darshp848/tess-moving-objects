# orbit posterior from ZTF pixels + TESS track (sigma tsig arcsec, common offset allowed by tsig)
from zstack import *
def prep(lo,hi,x,soft=0.,half=HALF):
    R,ep,S0,A,B=loadall(lo,hi,x); m=abs(A)/np.sqrt(np.maximum(B,1e-12))>12; A[m]=0;B[m]=0
    return R,ep,S0,A,B
class ZT:
    def __init__(s,R,ep,S0,A,B): s.R,s.ep,s.S0,s.A,s.B=R,ep,S0,A,B; s.cd=np.cos(np.radians(S0[:,1]))[:,None]; s.I=np.arange(len(R))[:,None]; s.H=A.shape[1]//2
    def pq(s,p,h=4.):
        q=sky(p,s.ep,h); X=((q[:,0]-s.S0[:,:1]+180)%360-180)*s.cd*3600+s.H; Y=(q[:,1]-s.S0[:,1:])*3600+s.H; ok=(X>=0)&(X<=2*s.H-1)&(Y>=0)&(Y<=2*s.H-1); X=np.clip(X,0,2*s.H-1.01);Y=np.clip(Y,0,2*s.H-1.01); i,j=X.astype(int),Y.astype(int); u,v=X-i,Y-j; o=[]
        for M in (s.A,s.B): o.append(((M[s.I,j,i]*(1-u)*(1-v)+M[s.I,j,i+1]*u*(1-v)+M[s.I,j+1,i]*(1-u)*v+M[s.I,j+1,i+1]*u*v)*ok))
        return o
    def z(s,p,h=4.): a,b=s.pq(p,h); return a.sum(0)/np.sqrt(np.maximum(b.sum(0),1e-9))
def mc(lp,P,steps,burn,rng):
    W_=len(P); H=W_//2; l=lp(P); ch=[];lc=[]
    for s in range(steps):
        for A,B in ((slice(0,H),slice(H,W_)),(slice(H,W_),slice(0,H))):
            a_,b_=P[A],P[B]
            if s%2: j=np.argsort(rng.random((H,H)),1)[:,:2]; N=a_+rng.choice([1.,.6,.3],(H,1))*(b_[j[:,0]]-b_[j[:,1]])+rng.normal(size=(H,6))*SC*3e-3; lq=0
            else: g=(rng.random(H)+1)**2/2; o=b_[rng.integers(H,size=H)]; N=o+g[:,None]*(a_-o); lq=5*np.log(g)
            nl=lp(N); y=np.log(rng.random(H))<nl+lq-l[A]; P[A]=np.where(y[:,None],N,a_); l[A]=np.where(y,nl,l[A])
        if s>=burn: ch.append(P.copy());lc.append(l.copy())
        if s==burn//2: k=np.argsort(l)[:W_//4]; j=np.argsort(l)[-W_//2:]; P[k]=P[rng.choice(j,len(k))]; l[k]=lp(P[k])
    return np.array(ch).reshape(-1,6),np.array(lc).ravel()
def tprior(tsig):
    ep=[obs(d[0],d[4]) for d in TR]; D=[(d[0],d[1],d[2],tsig,'tess') for d in TR]
    def f(p):
        X,V=helio(p); r=np.linalg.norm(X,axis=1); ve2=2*GM/r; o=np.full(len(p),-np.inf); g=((V**2).sum(1)<ve2)&(p[:,4]>0)&(p[:,4]<5)
        if g.any(): o[g]=-.5*(res(p[g],D,ep,4.)**2).sum(0)+3*np.log(np.exp(p[g,4])/np.sqrt(ve2[g]))
        return o
    return f
if __name__=='__main__':
    lo,hi,ts,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; x=np.load('x0.npy'); Z=ZT(*prep(lo,hi,x)); T=tprior(ts); rng=np.random.default_rng(1)
    f=np.load('post0.npy'); c=f.mean(0); wide=c+(f-c)*ts/4.
    def lp(p):
        o=T(p); g=np.isfinite(o)
        if g.any(): o[g]+=np.maximum(Z.z(p[g]),0)**2/2
        return o
    q=wide[rng.choice(len(wide),6000)]; l=lp(q); w=np.where(np.isfinite(l),l,-1e9); w=np.exp((w-w.max())/3); P=q[rng.choice(len(q),64,p=w/w.sum())]+rng.normal(size=(64,6))*SC*.03
    ch,lc=mc(lp,P,1500,500,rng); np.save(out,ch[rng.choice(len(ch),4000,replace=False)]); b=ch[lc.argmax()]; np.save(out+'_best.npy',b); s=ch[rng.choice(len(ch),500)]
    print('best z %.2f, median z %.2f, TESS chi2 at best %.1f (sigma %g)'%(Z.z(b[None])[0],np.median(Z.z(s)),(res(b[None],[(d[0],d[1],d[2],ts,'tess') for d in TR],[obs(d[0],'tess') for d in TR],4.)**2).sum(),ts))
    for k_,v in el(s).items(): print(k_,np.percentile(v,[2.5,16,50,84,97.5]).round(3))
    rr=res(b[None],[(d[0],d[1],d[2],1.,'tess') for d in TR],[obs(d[0],'tess') for d in TR],4.)[:,0]; print('TESS model-meas arcsec E',rr[:9].round(1),'N',rr[9:].round(1))
