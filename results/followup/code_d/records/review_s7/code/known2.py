import sys,numpy as np; sys.path.insert(0,'/home/user/data/fu/review_s7/code'); import rorb as R
from astropy.time import Time
exec(open('/home/user/data/fu/review_s7/code/known.py').read().split("for fn in (")[0])
F=np.load(W+'fit_all.npy'); s=F[:6]; jd0=2458503.668566018; mj=np.arange(49720,61500,30.); sol=R.integ(s,jd0,mj+2400000.5); ra0,de0,_=R.predict(s,jd0,mj,'geo',sol)
rows=mpcorb('/home/user/data/mpc/MPCORB.DAT.gz'); pol=lambda i,O: np.array([np.sin(np.radians(i))*np.sin(np.radians(O)),-np.sin(np.radians(i))*np.cos(np.radians(O)),np.cos(np.radians(i))]); p0=pol(ME['i'],ME['node'])
c=[(float(np.degrees(np.arccos(np.clip(pol(r[5],r[4])@p0,-1,1)))),r) for r in rows]; c=sorted([x for x in c if x[0]<3.0],key=lambda x:x[0]); print('MPCORB orbits with the pole within 3 deg of this orbit:',len(c))
S=np.array([sep(*kepler_radec([r for d,r in c],m+2400000.5)[:2],ra0[k],de0[k]) for k,m in enumerate(mj)])   # time x object
yr=Time(mj,format='mjd').decimalyear
for j,(d,r) in enumerate(c):
    k=S[:,j].argmin(); print(f'  {r[0]:22s} pole {d:.2f} deg, a {r[7]:6.2f} e {r[6]:.3f} i {r[5]:.2f} node {r[4]:.2f}: nearest to this orbit {S[k,j]:6.2f} deg in {yr[k]:.1f}; in 2003.0 {S[np.argmin(abs(yr-2003)),j]:.1f}, 2015.0 {S[np.argmin(abs(yr-2015)),j]:.1f}, 2019.05 {S[np.argmin(abs(yr-2019.05)),j]:.1f}, 2026.9 {S[np.argmin(abs(yr-2026.9)),j]:.1f} deg')
Sa=np.array([sep(*kepler_radec(rows,m+2400000.5)[:2],ra0[k],de0[k]) for k,m in enumerate(mj[::4])]); j=np.unravel_index(Sa.argmin(),Sa.shape); mn=Sa.min(0); o=np.argsort(mn)[:6]
print('all',len(rows),'distant orbits, nearest approach on the sky to this orbit 1995-2027 (two-body, 120-day steps):',[(rows[k][0],'%.2f deg'%mn[k],'a %.1f i %.1f'%(rows[k][7],rows[k][5])) for k in o])
