import sys,json,numpy as np
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
from ztf import *
o=json.load(open('/home/user/tess-moving-objects/review/s2/tess_orbit.json')); T0=o['T0']; JM=2458367.82; jd0,jd1=JM-16,JM+16
S=eph.Sys(jd0-10,jd1+10); orb=Orbit(o['p'],T0,jd0,jd1,S)
rows=image_list(orb,jd0,jd1); print(len(rows),'images listed',flush=True)
ok,P,jd,ra,dec,dist=run(orb,rows)
np.save(D+'used.npy',np.array(ok)); res=[]
print('filters',{f:sum(1 for i in ok if rows[i]['filtercode']==f) for f in('zg','zr','zi')},'nights',len({rows[i]['nid'] for i in ok}),'median 5-sigma depth',np.median([p[2] for p in P]))
sn,fl,b=snmap(P); np.save(D+'sn_nom.npy',sn.astype('f4')); np.save(D+'fl_nom.npy',fl.astype('f4')); res.append(report(sn,fl,'nominal orbit, all images'))
fid=np.array([rows[i]['filtercode'] for i in ok]); t=jd[ok]
for nm,sel in (('g only',fid=='zg'),('r only',fid=='zr'),('before mid-sector',t<JM),('after mid-sector',t>=JM),('odd images',np.arange(len(ok))%2==1),('even images',np.arange(len(ok))%2==0)):
    s2,f2,_=snmap(P,sel); res.append(report(s2,f2,nm+f' ({sel.sum()})'))
# other orbits: shift each image by the difference of predictions
for nm,p in [('vr %+.1f vesc'%float(k),v) for k,v in o['family'].items() if abs(float(k)) in(0.3,)]:
    o2=Orbit(p,T0,jd0,jd1,S); r2,d2,_=o2.ground(jd[ok]); dx=(r2-ra[ok])*np.cos(np.radians(dec[ok]))*3600; dy=(d2-dec[ok])*3600
    print(nm,'shift range arcsec',dx.min(),dx.max(),dy.min(),dy.max()); s2,f2,_=snmap(P,None,dx,dy); res.append(report(s2,f2,nm))
json.dump(dict(results=res,n=len(ok),jd=list(map(float,t)),ra=list(map(float,ra[ok])),dec=list(map(float,dec[ok])),dist=list(map(float,dist[ok])),pid=[rows[i]['pid'] for i in ok]),open('/home/user/tess-moving-objects/review/s2/ztf_result.json','w'),indent=1)
