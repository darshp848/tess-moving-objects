import numpy as np, json, sys
sys.path.insert(0,'/home/user/review7'); import orb, tess, fitgen
from astropy.time import Time
T=json.load(open('p1_their.json')); t0=T['epoch_jd_tdb']; s0=np.array(T['barycentric_icrf_state'])
G=sorted([(p['mjd_utc_middle'],'W84',p['ra'],p['dec'],p['sigma_arcsec'],Time(p['mjd_utc_middle']-0.5,format='mjd').iso[:10]) for p in T['positions']])
s,cov=fitgen.run('p1',G,s0,t0,loo=True)
sec,cam,ccd,tref,x,y=7,1,3,1503.8927,1665.99,1976.85
px,py,_,_=tess.pix(s,t0,sec,cam,ccd,[1491.63,tref,1516.08]); rng=np.random.default_rng(2); q=np.array([tess.pix(d,t0,sec,cam,ccd,[tref])[:2] for d in rng.multivariate_normal(s,cov,30)])[:,:,0]
print('S7 1-3 ground-only orbit at tref: pixel (%.2f, %.2f) +- (%.2f, %.2f); blind peak (%.2f, %.2f); difference (%+.2f, %+.2f) px; ends predicted (%.1f, %.1f) (%.1f, %.1f), peak ends (1620.3, 1974.6) (1712.0, 1976.7)'%(px[1],py[1],q[:,0].std(),q[:,1].std(),x,y,px[1]-x,py[1]-y,px[0],py[0],px[2],py[2]))
# without the two January 2019 nights (the pair with the magnitude jump)
G2=[g for g in G if not g[5].startswith('2019-01')]; s2,c2=fitgen.run('p1_noJan2019',G2,s,t0,loo=False)
jd,ob,ra,de,sg,lb=fitgen.build([g for g in G if g[5].startswith('2019-01')]); r=orb.resid(s2,t0,jd,ob,ra,de,1.0); print('January 2019 places against the orbit without them (pred - obs, E N arcsec):',r.reshape(2,-1).T.round(2).tolist())
for sc_,cm,cc,tr in [(34,1,4,2241.4436),(61,1,4,2975.51)]:
    try:
        px,py,a,d=tess.pix(s,t0,sc_,cm,cc,[tr]); print('S%d %d-%d place at BTJD %.1f: pixel (%.1f, %.1f), sky %.4f %.4f'%(sc_,cm,cc,tr,px[0],py[0],a[0],d[0]))
    except Exception as e: print('S%d'%sc_,'failed',str(e)[:100])
