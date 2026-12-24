import sys,json,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); import rorb as R
J=json.load(open('/home/user/tess-moving-objects/results/followup/s7_1_3_1666_1977_orbit.json')); P=J['positions']; jd0=J['epoch_jd_tdb']; s0=np.array(J['barycentric_icrf_state'])
mjd=np.array([p['mjd_utc_middle'] for p in P]); ra=np.array([p['ra'] for p in P]); de=np.array([p['dec'] for p in P]); sg=np.array([p['sigma_arcsec'] for p in P])
# 1. worker's state through my integrator: residuals
r,d,dist=R.predict(s0,jd0,mjd)
print('worker state, my code: residuals (E,N arcsec)'); 
for k in np.argsort(mjd): print('  %.3f  %+.3f %+.3f  sigma %.2f  delta %.3f au'%(mjd[k],(r[k]-ra[k])*np.cos(np.radians(de[k]))*3600,(d[k]-de[k])*3600,sg[k],dist[k]))
print('elements helio',R.elements(s0,jd0)); print('elements bary',R.elements(s0,jd0,False))
# 2. my fit to all, start perturbed
st=s0*np.r_[1.002,0.998,1.01,1.03,0.97,1.02]; s1,c1,chi,_=R.fit(st,jd0,mjd,ra,de,sg); print('my fit all 11: chi2 %.2f'%chi,R.elements(s1,jd0))
# 3. fit only 2018-2019 (Oct 2018 - Jan 2019), predict the rest
def sub(mask,label):
    s,c,chi,_=R.fit(st,jd0,mjd[mask],ra[mask],de[mask],sg[mask]); print('\n==',label,'n',mask.sum(),'chi2 %.2f'%chi,{k:round(v,4) for k,v in R.elements(s,jd0).items()})
    # covariance of predictions by sampling
    L=np.linalg.cholesky(c+np.eye(6)*1e-30); rng=np.random.default_rng(3); r0,d0,_=R.predict(s,jd0,mjd); S=[]
    for z in rng.standard_normal((120,6)):
        rr,dd,_=R.predict(s+L@z,jd0,mjd); S.append(np.c_[(rr-r0)*np.cos(np.radians(d0))*3600,(dd-d0)*3600])
    S=np.array(S)
    for k in np.argsort(mjd):
        if mask[k]: continue
        o=np.array([(ra[k]-r0[k])*np.cos(np.radians(d0[k]))*3600,(de[k]-d0[k])*3600]); C=np.cov(S[:,k].T)+np.eye(2)*sg[k]**2; ev=np.sqrt(np.linalg.eigvalsh(C)[::-1]); chi2=o@np.linalg.inv(C)@o
        print('  predict mjd %.2f: miss E %+.2f N %+.2f = %.2f"  ellipse 1s %.2f x %.2f"  chi2(2) %.2f  = %.2f sigma-equiv'%(mjd[k],*o,np.hypot(*o),*ev,chi2,np.sqrt(chi2)))
    return s,c
m1819=(mjd>58400)&(mjd<58600); sub(m1819,'only Oct 2018 - Jan 2019')
m3=(mjd>58400)&(mjd<58430)|(np.abs(mjd-58511.21)<.1); sub(m3,'only Oct17 z/g, Nov 3, Nov 4, 28 Jan 2019 (no 27 Jan)')
sub((mjd>58000)&(mjd<58600),'2017-2019')
sub(mjd<58600,'2015-2019 (predict 2024)')
sub(mjd>58000,'2017-2024 (predict 2015)')
np.save('/home/user/data/fu/review_s7/fit_all.npy',np.r_[s1,c1.ravel()])
