"""N1: one state vector with covariance through the two blind TESS peaks (S20 1-2 and S47 1-1). No pixels read.
Usage: orbit0.py WORKDIR (holds the two peak lists)."""
import json, sys, pickle, numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects')
from search import orbit, known, geom
from astropy.time import Time
W=sys.argv[1]; C=known.CLIGHT; obs=[]; TESS_ERR=21*.35
for f,x,y in ((W+'/s0020_1_2.json',737.8,731.7),(W+'/s0047_1_1.json',1366.5,617.3)):
    d=json.load(open(f)); h=min(d['peaks']['fwd'],key=lambda h:np.hypot(h['x']-x,h['y']-y)); s,c,k=d['sector'],d['cam'],d['ccd']; fd=known.field(s,c,k); w=known.wcs_of(fd); O=known.tess(s); tref=d['tref']
    print('S',s,h['x'],h['y'],h['vx'],h['vy'],'z',h['z'],'delta',h['delta'],'u',h['u'],'tref',tref)
    t=np.linspace(tref-11,tref+11,5); x0,y0=[int(np.clip(v,0,2047))//256*256+128 for v in (h['x'],h['y'])]; tile=geom.Tile(w,x0,y0,t,geom.observer(np.linspace(tref-14,tref+14,60)),tref); P=tile.path(h['delta'],h['va'],h['vb'])+[h['x'],h['y']]
    for ti,(px,py) in zip(t,np.atleast_2d(P)):
        ra,de=[float(v) for v in w.all_pix2world([[px,py]],0)[0]]; n=known.sky2unit(ra,de).ravel(); ts=ti-O(ti)@n/C; obs.append((ts+2457000,O(ts),ra,de,TESS_ERR*np.sqrt(5/2.)))
def resid(B,ep):
    q=orbit.Orbits(B,np.full(len(B),ep),min(o[0] for o in obs)-30,max(o[0] for o in obs)+30,h=4.); out=[]
    for jd,ob,ra,de,e in obs: a,b=known.unit2sky(q.seen(jd,ob)[0]); out+=[((a-ra+180)%360-180)*np.cos(np.radians(de))*3600/e,(b-de)*3600/e]
    return np.array(out).T
ep=float(np.floor(obs[2][0])); best=None; n1,o1=known.sky2unit(*obs[0][2:4]).ravel(),obs[0]; n2,o2=known.sky2unit(*obs[4][2:4]).ravel(),obs[4]
for dist in (12.5,13.5,14,14.5,15.5):
    p1,p2=o1[1]+dist*n1,o2[1]+dist*n2; v=(p2-p1)/(o2[0]-o1[0]); x=np.r_[(p1+p2)/2,v]; sp=np.r_[np.full(3,1e-4),np.full(3,1e-7)]; lam=1.
    for _ in range(80):
        R=resid(np.vstack([x,x+np.diag(sp),x-np.diag(sp)]),ep); A=((R[1:7]-R[7:])/2).T; c=R[0]@R[0]; M=A.T@A; dx=np.linalg.solve(M+lam*np.diag(np.diag(M)),-A.T@R[0]); y=x+dx*sp; r=resid(np.vstack([y,y]),ep)[0]
        if r@r<c: x,lam=y,lam/5; done=c-r@r<1e-5
        else: lam*=6; done=lam>1e9
        if done: break
    h=known.sun_state(ep); el=orbit.elements((x[:3]-h[0][0])[None],(x[3:]-h[1][0])[None]); print('start',dist,'chi2',round(c,3),{k:round(float(v[0]),3) for k,v in el.items()})
    if best is None or c<best[0]: best=(c,x,np.linalg.inv(M)*np.outer(sp,sp),R[0])
c,x,cov,R=best; X=np.vstack([x,np.random.default_rng(1).multivariate_normal(x,cov,1999)]); h=known.sun_state(ep); el=orbit.elements(X[:,:3]-h[0][0],X[:,3:]-h[1][0]); print('residuals arcsec',(R*TESS_ERR*np.sqrt(2.5)).round(1).tolist()); E={k:[round(float(v[0]),4),round(float(v.std()),4)] for k,v in el.items()}; print(E)
q=orbit.Orbits(X,np.full(len(X),ep),2456900,2461500,h=8.); pl=[]
for d in ['2015-01-01','2016-02-01','2017-02-01','2018-01-15','2018-11-15','2019-02-01','2019-10-15','2019-12-01','2020-01-07','2020-02-15','2020-04-01','2020-11-01','2021-02-01','2021-11-01','2022-01-14','2022-03-15','2022-12-15','2023-02-01','2024-01-15','2025-01-15','2026-01-15','2026-12-24']:
    jd=Time(d).tdb.jd; ob=(known.eph()[0,3].compute(jd)+known.eph()[3,399].compute(jd))/known.AU; U,D,r=q.seen(jd,ob); a,b=known.unit2sky(U); cv=np.cov(((a-a[0]+180)%360-180)*np.cos(np.radians(b[0]))*3600,(b-b[0])*3600); w=np.sqrt(np.linalg.eigvalsh(cv)); pl.append(dict(date=d,ra=round(float(a[0]),5),dec=round(float(b[0]),5),sd_arcsec=[round(float(v),1) for v in w[::-1]],delta=round(float(D[0]),2),r=round(float(r[0]),2))); print(pl[-1])
json.dump(dict(what='two TESS peaks only, no ground data',epoch_jd_tdb=ep,bary_icrf_state_au_auday=x.tolist(),cov=cov.tolist(),chi2=float(c),tess_error_arcsec=TESS_ERR,elements_helio_j2000=E,places_geocentre=pl),open('/home/user/tess-moving-objects/results/followup/n1_orbit0.json','w'),indent=1); pickle.dump((x,cov,ep,obs),open(W+'/o0.pkl','wb'))
