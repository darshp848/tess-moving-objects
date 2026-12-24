import sys, json, numpy as np
sys.path.insert(0, sys.argv[1]+'/code')
from orbit import *
R=sys.argv[1]
obs=load(); G=json.load(open(R+'/orbit_ground_only.json'))
M={}
for r in json.load(open(R+'/measure_ls.json')):
    if r['own']: M[r['place_of']]=(r['ra_meas'],r['dec_meas'])
for r in json.load(open(R+'/measure_cfht.json')):
    if r['own']: M[r['place_of']]=(r['ra_meas'],r['dec_meas'])
for o in obs: o['ra'],o['dec']=M[o['name']]
x,cov,r=fit(obs,G['epoch'],np.array(G['state']))
for o,a,b in zip(obs,r[0::2],r[1::2]): print('  %-28s %+.3f %+.3f'%(o['name'],a,b))
print('my centroids: rms',round(np.sqrt(np.mean(r**2)),3),'max',round(np.abs(r).max(),3))
el,er=el_err(x,cov,G['epoch']); s=np.sqrt(np.mean(r**2))/0.1*np.sqrt(24/18)
print('elements a,e,i,node,q,r:',np.round(el,5).tolist(),'+- (0.1" assumed)',np.round(er,5).tolist(),' error scale from rms:',round(s,2))
tess={2458855.694:(np.array([2.442449999970473E-04,-4.364664717926718E-04,3.230718788861037E-05]),117.9592,40.8395),2459593.384:(np.array([1.775495979830639E-05,-7.312473618892993E-04,-3.336348727936315E-05]),122.5895,40.1618)}
for jd,(tp,ra0,de0) in tess.items():
    f=propagate(x,G['epoch'],[jd]); p=radec(f,jd,earth(jd)+tp)
    print('TESS',jd,'dE %+.2f dN %+.2f'%((p[0]-ra0)*np.cos(np.radians(de0))*3600,(p[1]-de0)*3600))
