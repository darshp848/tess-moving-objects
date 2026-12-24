"""Joint orbit of the S1 track (M) and the S29 track (B's link). S1: 9 places, 4 arcsec each. S29: 9 places, 6 arcsec each, plus one common shift with sd 15 arcsec per axis
(path along the chip edge). Gaussian cloud from the covariance; no wall at e = 1. Written as cloud2.npz. Extra ground places are added with add=[(mjd, site, ra, dec, sigma)]."""
from orb import *
class Joint(Fit):
    def __init__(s,add=(),s1=4.,s29=6.,shift=15.,cen=0.):
        jd,ob,ra,de,sg=track(s1); s.n1=len(jd); j=json.load(open(D+'out/track29.json')); k=np.arange(0,41,5); g=np.array(j['btjd'])[k]+2457000; r9=np.array(j['ra'])[k]; d9=np.array(j['dec'])[k]; n=link.unit(r9,d9); g=g-(ephem.tess(g)*n).sum(1)/C
        s.n2=len(g); J=[jd,g]; O=[ob,ephem.tess(g)]; Ra=[ra,r9]; De=[de,d9]; S=[sg,np.full(len(g),s29)]
        if cen: S[0]=np.hypot(S[0],0)
        for mj,site,r,d,e in add: t,o=obs_ground(mj,site); J.append(t); O.append(o); Ra.append([r]); De.append([d]); S.append([e])
        super().__init__(np.concatenate(J),np.vstack(O),np.concatenate(Ra),np.concatenate(De),np.concatenate(S)); s.shift=shift; s.s29=s29; s.na=len(add)
    def res(s,P,raw=False):
        r=super().res(P)
        if raw: return r*np.r_[s.sg,s.sg]
        m=len(s.sg); f=1/np.sqrt(1+s.n2*(s.shift/s.s29)**2)
        for a in (s.n1,m+s.n1): q=r[:,a:a+s.n2]; r[:,a:a+s.n2]=q+(f-1)*q.mean(1,keepdims=True)
        return r
def solve(F):
    z=np.load(D+'out/cloud1.npz')['P']; c=(F.res(z)**2).sum(1); b=None
    for i in np.argsort(c)[:4]:
        q=F.lm(z[i],it=60)
        if b is None or q[1]<b[1]: b=q
    return b
def draws(F,p,cov,n=1000,seed=3,widen=1.): s=np.sqrt(np.diag(cov)); w,v=np.linalg.eigh((cov+cov.T)/2/np.outer(s,s)); return np.vstack([p,p+np.random.default_rng(seed).normal(size=(n-1,6))*np.sqrt(np.maximum(w,0))@v.T*s*widen])
def region(X,mj,site): a,d=sky(X,[mj],site); r0,d0=a[0,0],d[0,0]; x=((a[:,0]-r0+180)%360-180)*np.cos(np.radians(d0))*3600; y=(d[:,0]-d0)*3600; cv=np.cov(x,y); w,v=np.linalg.eigh(cv); return r0,d0,np.sqrt(w),np.degrees(np.arctan2(v[0,1],v[1,1]))%180,cv
if __name__=='__main__':
    for name,kw in (('cloud2',{}),('tight',dict(s29=3.,shift=.01))):
        F=Joint(**kw); p,c,cov=solve(F); P=draws(F,p,cov); X=F.state(P); e=elements(X); print(name,'chi2 %.3f'%c,{k:(round(float(v[0]),3),round(float(v.std()),3)) for k,v in e.items()}); r=F.res(p,raw=True)[0]; m=len(F.sg); print(' residuals RA',r[:m].round(1),'Dec',r[m:].round(1)); np.savez(D+f'out/{name}.npz',P=P,X=X,T0=T0)
        if name=='cloud2': X2=X
    x1=np.load(D+'out/cloud1.npz')['X']
    for mj in (56200,56600,57000,57300,57600,57900,58100,58300,58320,58340,58350.485,58380,58413,58430,58500,58700,59000,59100,59300,59800,60300,60900,61300):
        q=region(X2,mj,'decam'); t=region(X,mj,'decam'); o=region(x1,mj,'decam'); a1,d1=sky(x1,[mj]); print(mj,round(q[0],4),round(q[1],4),'sd',q[2].round(1),'pa %.0f'%q[3],'| tight minus this %.1f %.1f'%(((t[0]-q[0]+180)%360-180)*np.cos(np.radians(q[1]))*3600,(t[1]-q[1])*3600),'| S1-only median minus this %.1f %.1f sd %s'%(((np.median(a1)-q[0]+180)%360-180)*np.cos(np.radians(q[1]))*3600,(np.median(d1)-q[1])*3600,o[2].round(0)))
