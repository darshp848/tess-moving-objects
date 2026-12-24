import sys, json, numpy as np
sys.path.insert(0, sys.argv[1]+'/code')
from orbit import *
R=sys.argv[1]; obs=load(); G=json.load(open(R+'/orbit_ground_only.json')); A=json.load(open('/home/user/tess-moving-objects/identity2/results/A13_orbit_final.json'))
x,cov,r=fit(obs,G['epoch'],np.array(G['state']))
for d in ['2020-01-07','2027-01-16']:
    jd=Time(d+' 00:00:00',scale='utc').tdb.jd; o=earth(jd)
    def pred(s,ep=G['epoch']):
        f=propagate(s,ep,[jd]); return np.array(radec(f,jd,o)[:2])
    p=pred(x); pa=pred(np.array(A['state']),A['epoch']); J=np.zeros((2,6))
    for k in range(6):
        dd=np.zeros(6); dd[k]=1e-5 if k<3 else 1e-8
        J[:,k]=(pred(x+dd)-pred(x-dd))/(2*dd[k])
    cd=np.cos(np.radians(p[1])); J[0]*=cd; C=J@cov@J.T*3600**2
    w=np.linalg.eigvalsh(C)
    print(d,'geocentre: ground-only minus author final: dE %+.2f dN %+.2f arcsec; ground-only 1-sigma E %.2f N %.2f (ellipse %.2f x %.2f) at 0.1" per coordinate'%((p[0]-pa[0])*cd*3600,(p[1]-pa[1])*3600,np.sqrt(C[0,0]),np.sqrt(C[1,1]),np.sqrt(w[1]),np.sqrt(w[0])))
