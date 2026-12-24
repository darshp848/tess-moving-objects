from orb import *
jd,ob,ra,de,sg=track(4.); F=Fit(jd,ob,ra,de,sg); print('btjd sc',jd-2457000)
best=None
for d in (9,11.7,14):
    for f in (-.5,0,.5):
        p=np.array([0,0,-190/AS,-118/AS,1/d,f*np.sqrt(2*GM/d)/d]); A=np.c_[np.ones(9),jd-T0]
        try: q=F.lm(p,prior=1/(np.sqrt(2*GM/11.7)/11.7))
        except Exception as e: print(e); continue
        if best is None or q[1]<best[1]: best=q
        print(d,f,round(q[1],4),'rho',1/q[0][4],'+-',np.sqrt(q[2][4,4])/q[0][4]**2,{k:round(float(v[0]),3) for k,v in elements(F.state(q[0])).items()})
p,c,cov=best; print('residuals arcsec',(F.res(p)[0]*4).round(2))
P=cloud(F,p,800); X=F.state(P); np.savez(D+'out/cloud1.npz',P=P,X=X,T0=T0); e=elements(X)
for k,v in e.items(): print(k,np.percentile(v,[2.5,16,50,84,97.5]).round(3))
r=F.res(P)*4; print('spread of cloud at the TESS times, arcsec',r.std(0).round(2))
for mj in (58300,58310,58320,58325,58330,58340,58346,58350,58360,58370,58380,58400,58430,58700,58000):
    a,d=sky(X,[mj]); r0,d0=np.median(a),np.median(d); x=(a[:,0]-r0)*np.cos(np.radians(d0))*3600; y=(d[:,0]-d0)*3600; s=np.sqrt(np.linalg.eigvalsh(np.cov(x,y))); print(mj,round(r0,4),round(d0,4),'sd arcsec minor, major',s.round(1))
