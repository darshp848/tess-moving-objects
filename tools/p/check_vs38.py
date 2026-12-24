"""MIT Candidate-5 against 2025 VS38: the orbit of three TESS sectors carried to the dates on which 2025 VS38 was observed from the ground (JPL Horizons)."""
import sys; sys.path.insert(0,'/home/user/tess-moving-objects/tools/p')
import requests, numpy as np, third
from lite import link, ephem
t=[third.track('s0002_1_1','slow',430,931.8),third.track('s0029_1_1','slow',538.8,989),third.track('s0069_1_1','slow',1719.6,1410.6)]; q,D,P=third.cloud(t,300)
from search import orbit
k=int(round(D.t0-link.PT[0])); X=[];V=[]
for p in P: u=p[0]*D.F[0]+p[1]*D.F[1]+D.F[2]; X.append(D.o0+u/p[4]-link.PP[k,0]); V.append((p[2]*D.F[0]+p[3]*D.F[1]+p[5]*u)/p[4]-(link.PP[k+1,0]-link.PP[k-1,0])/2)
E=orbit.elements(np.array(X),np.array(V)); print('TESS-only orbit: node',round(float(E['node'][0]),2),np.percentile(E['node'][1:],[2.5,97.5]).round(2),'i',round(float(E['i'][0]),3))
g=np.array([2460994.5,2461000.5,2461005.5]); print('dates JD',g)
r=requests.get('https://ssd.jpl.nasa.gov/api/horizons.api',params=dict(format='text',COMMAND="'DES=2025 VS38;'",OBJ_DATA="'NO'",MAKE_EPHEM="'YES'",EPHEM_TYPE="'OBSERVER'",CENTER="'500@399'",TLIST="'"+"' '".join('%.5f'%(x-69.18/86400) for x in g)+"'",QUANTITIES="'1,9'",ANG_FORMAT="'DEG'",CSV_FORMAT="'YES'",EXTRA_PREC="'YES'"),timeout=60).text
R=[l.split(',') for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]; J=link.unit(np.array([float(x[3]) for x in R]),np.array([float(x[4]) for x in R])); U=np.array([link.model(p,D.F,D.o0,D.t0,g,ephem.earth(g),link.PT[0],link.PP,link.MASS) for p in P])
for i in range(3):
    c=U[0,i]; ra,de=np.degrees(np.arctan2(c[1],c[0]))%360,np.degrees(np.arcsin(c[2])); f=link.frame_at(ra,de); y=np.stack([U[1:,i]@f[0],U[1:,i]@f[1]],1)*link.AS; d=np.array([J[i]@f[0],J[i]@f[1]])/(J[i]@f[2])*link.AS; C=np.cov(y.T); w,v=np.linalg.eigh(C); print(R[i][0].strip(),'TESS orbit RA %.5f Dec %.5f'%(ra,de),'| 2025 VS38 minus orbit: E %.1f N %.1f arcsec'%tuple(d),'| 1-sigma ellipse %.1f x %.1f'%tuple(np.sqrt(w[::-1])),'| chi2 %.2f for 2'%(d@np.linalg.solve(C,d)))
