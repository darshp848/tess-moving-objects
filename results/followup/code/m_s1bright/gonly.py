"""Ground places alone (39 days, no TESS): Gauss-Newton with truncated singular values from three starts; what do they predict for the middle of Sector 1?"""
from fit2 import *
R=[r for r in json.load(open(D+'out/cenF.json')) if '170924' not in r['image']]; J=[];O=[]
for r in R: t,o=obs_ground(r['mjd'],'decam'); J.append(t); O.append(o)
F=Fit(np.concatenate(J),np.vstack(O),np.array([float(r['ra']) for r in R]),np.array([float(r['dec']) for r in R]),np.array([float(np.hypot(r['err'],.1))*1.5 for r in R]))
F.F=Joint().F   # same tangent frame as the clouds; without this the start values mean nothing
z=np.load(D+'out/cloudG2.npz')['P']; sc=np.load(D+'out/cloud1.npz')['P'].std(0); ref=np.load(D+'out/cloud1.npz')['P']; print('scale',sc)
def jac(p): h=sc*1e-3; Q=np.vstack([p+np.diag(h),p-np.diag(h)]); r=F.res(Q); return ((r[:6]-r[6:])/(2e-3)).T
jd,ob,ra,de,sg=track(4.); mj=float(jd[len(jd)//2])-2400000.5; a0,d0=sky(np.load(D+'out/cloudG2.npz')['X'][:1],[mj],'geo'); cd=np.cos(np.radians(d0[0,0]))
def off(P): a,d=sky(F.state(np.atleast_2d(P)),[mj],'geo'); return (a[:,0]-a0[0,0])*cd*3600,(d[:,0]-d0[0,0])*3600
print('chi2 of orbit G2 on the ground places %.1f'%(F.res(z[:1])**2).sum())
for name,p in (('from G2',z[0].copy()),('from the S1-only orbits, median',np.median(ref,0)),('from an S1-only orbit',ref[5].copy())):
    # prior only on 1/distance and radial speed (S1-only cloud, widened 5 times); position and motion of Sector 1 are NOT used
    c0=np.median(ref,0); W=np.array([1e-6,1e-6,1e-6,1e-6,.2,.2])
    for it in range(40):
        r=F.res(p[None])[0]; A=jac(p); A2=np.vstack([A,np.diag(W)]); r2=np.r_[r,(p-c0)/sc*W]; st=-np.linalg.lstsq(A2,r2,rcond=None)[0]; f=1.; base=(r2**2).sum()
        while f>1e-4:
            q=p+f*st*sc
            if (F.res(q[None])[0]**2).sum()+(((q-c0)/sc*W)**2).sum()<base: break
            f/=2
        if f<=1e-4: break
        p=q
    A2=np.vstack([jac(p),np.diag(W)]); C=np.linalg.inv(A2.T@A2)*np.outer(sc,sc); w,v=np.linalg.eigh(C/np.outer(sc,sc)); P=p+np.random.default_rng(2).normal(size=(600,6))*np.sqrt(np.maximum(w,0))@v.T*sc; x,y=off(P); x0,y0=off(p); print(name,'chi2 ground %.1f for 12'%(F.res(p[None])**2).sum(),'| Sector 1 middle minus G2: E %.0f N %.0f, sd %.0f %.0f arcsec'%(x0[0],y0[0],x.std(),y.std()),'chi2 for 2: %.1f'%(np.array([x0[0],y0[0]])@np.linalg.inv(np.cov(x,y))@np.array([x0[0],y0[0]])))
