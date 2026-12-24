import sys,json,re,numpy as np; sys.path.insert(0,'/home/user/review2'); import eph
from astropy.time import Time
L=json.load(open('../dat/nsa.json')); x=np.load('/home/user/review2/state_b.npy'); C=np.load('/home/user/review2/cov_b.npy')
E={}
for l in L:
    if l['obstype'] not in('object','','sky') : pass
    try: t=Time(l['date_obs'][:26]).mjd
    except Exception: continue
    k=(l['instrument'][:5].lower(),round(t,4)); E.setdefault(k,[]).append((l,t))
ks=list(E); mj=np.array([E[k][0][1]+float(E[k][0][0]['exptime'])/2/86400 for k in ks]); print(len(ks))
u=np.unique(np.round(mj,2)); p,cov=eph.eph(u,nsamp=0,x=x,cov=C); ra=np.interp(mj,u,p[:,0]); de=np.interp(mj,u,p[:,1])
out=[]
for k,m,r,d in zip(ks,mj,ra,de):
    l=E[k][0][0]; dx=(float(l['ra_j2000'])-r)*np.cos(np.radians(d)); dy=float(l['dec_j2000'])-d; off=np.hypot(dx,dy); lim=1.3 if 'decam' in k[0] else .75
    if off<lim: out.append((m,k[0],off,dx,dy,l['filter'],l['exptime'],r,d,l['telescope'][:9],l['propid'],sorted({q[0]['fileref'] for q in E[k]})))
out.sort(key=lambda o:o[0]); json.dump(out,open('../dat/cover.json','w'))
for o in out: print(Time(o[0],format='mjd').iso[:19],o[1],o[9],'off %.2f'%o[2],o[5],o[6],'%.4f %.4f'%(o[7],o[8]),o[11][0],len(o[11]))
