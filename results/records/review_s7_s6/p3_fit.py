import numpy as np, json, sys
sys.path.insert(0,'/home/user/review7'); import orb, tess, fitgen
t0=2458479.086990625
G=[(58494.11595298666,'W84',86.0197066956001,11.598420735014606,0.05,'2019-01-11'),(58495.115533459255,'W84',85.97053589922473,11.609581273314436,0.05,'2019-01-12'),
(61028.464675,'V00',152.43658333333335,19.345788888888887,0.15,'2025-12-19'),(61028.470288,'V00',152.43652500000002,19.34591111111111,0.15,'2025-12-19'),(61028.475876,'V00',152.43645,19.346088888888886,0.15,'2025-12-19'),(61028.481461,'V00',152.43640416666668,19.346149999999998,0.15,'2025-12-19')]
s0=np.array(json.load(open('p3_their.json'))['orbit']['best_barycentric_icrf'])
print('their state against the six ground places:'); jd,ob,ra,de,sg,lb=fitgen.build(G); r=orb.resid(s0,t0,jd,ob,ra,de,1.0); print('  ',r.round(2))
s,cov=fitgen.run('p3',G,s0,t0,loo=False)
# TESS: S6 1-4 peak and S33 1-3 peak
import subprocess
for a in ['6,1,4,1479.1674,959.92,1071.87,856.0,1083.5,1062.5,1054.2','33,1,3,2214.6619,1412.19,168.74,1286.3,182.7,1540.9,148.9']:
    sec,cam,ccd,tref,x,y,x0,y0,x1,y1=map(float,a.split(',')); sec,cam,ccd=int(sec),int(cam),int(ccd)
    # end times: solve from speed of the peak; use tref +- half the span implied by ends and my predicted speed
    px,py,_,_=tess.pix(s,t0,sec,cam,ccd,[tref-0.5,tref,tref+0.5]); vx=px[2]-px[0]; vy=py[2]-py[0]
    rng=np.random.default_rng(2); D=rng.multivariate_normal(s,cov,30); q=np.array([tess.pix(d,t0,sec,cam,ccd,[tref])[:2] for d in D])[:,:,0]
    print('S%d %d-%d ground-only orbit at tref: pixel (%.2f, %.2f) +- (%.2f, %.2f), speed (%.2f, %.2f) px/day; blind peak (%.2f, %.2f); difference (%+.2f, %+.2f) px'%(sec,cam,ccd,px[1],py[1],q[:,0].std(),q[:,1].std(),vx,vy,x,y,px[1]-x,py[1]-y))
# fit without the tracklet: DECam + TESS places of both sectors (0.25 px = 5 arcsec), predict the tracklet
T=fitgen.tess_obs(6,1,4,[(1479.1674,959.92,1071.87)])+fitgen.tess_obs(33,1,3,[(2214.6619,1412.19,168.74)])
s2,c2=fitgen.run('p3_notracklet',G[:2]+T,s,t0,loo=False)
jd,ob,ra,de,sg,lb=fitgen.build(G[2:]); r=orb.resid(s2,t0,jd,ob,ra,de,1.0); rng=np.random.default_rng(3); pr=np.array([orb.resid(x,t0,jd[:1],ob[:1],ra[:1],de[:1],1.0) for x in rng.multivariate_normal(s2,c2,60)]); ev=np.sqrt(np.linalg.eigvalsh(np.cov(pr.T)))
print('tracklet predicted from DECam 2019 + two TESS places: predicted minus observed E,N arcsec',r.reshape(2,-1).T.round(1).tolist(),' 1-sigma region %.1f x %.1f arcsec'%(ev[1],ev[0]))
