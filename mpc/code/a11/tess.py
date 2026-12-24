"""TESS track of Sector 18 against the ground-only orbit (not fitted), seen from the spacecraft (JPL Horizons -95); then a fit with it."""
from ofit import *; from known_orbit import hz
j=json.load(open(S+'wt/survey-e/results/part-c/s0018_1_3_slow_known.json'))['fwd'][1]['track']; print({k:(v if not isinstance(v,list) else v[:3]) for k,v in j.items()})
t=np.array(j['btjd'])+2457000; keys=list(j)
v=hz(COMMAND="'-95'",EPHEM_TYPE='VECTORS',CENTER="'500@0'",TLIST=' '.join("'%.6f'"%q for q in t),TLIST_TYPE='JD',OUT_UNITS='AU-D',REF_PLANE='FRAME',CSV_FORMAT='YES',VEC_TABLE='1')
P=np.array([[float(c) for c in l.split(',')[2:5]] for l in v.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]); ra,de=np.array(j['ra']),np.array(j['dec']); f=json.load(open(S+'a11/ofit.json')); x=np.array(f['x']); q=orb.places(x,t,P,T0)[0]; cd=np.cos(np.radians(de)); dE,dN=(ra-q[:,0])*cd*3600,(de-q[:,1])*3600; print('TESS minus ground orbit E',dE.round(1),'N',dN.round(1),'mean %.1f %.1f'%(dE.mean(),dN.mean()))
ns,m,r2,d2,sE,sN=data(); jd,P2=orb.site(m); y,C,r,c2=orb.fit(x.copy(),T0,np.r_[jd,t[[0,-1]]],np.vstack([P2,P[[0,-1]]]),np.r_[r2,ra[[0,-1]]],np.r_[d2,de[[0,-1]]],np.r_[sE,10,10],np.r_[sN,10,10]); print('fit with TESS (two places, 10 arcsec each) chi2 %.2f'%c2,{k:(round(float(a),4),round(b,4)) for k,(a,b) in els(y,C,n=500).items()})
json.dump(dict(dE=dE.tolist(),dN=dN.tolist(),chi2=c2,el={k:[float(a),b] for k,(a,b) in els(y,C,n=500).items()}),open(S+'a11/tess.json','w'))
