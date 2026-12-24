import sys,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search.known import *
rng=np.random.default_rng(1); w=wcs_of(field(19,1,4)); K=[z for z in load_known(19,1,4) if z['type' ]=='mp' and z['src']=='mpc'] if 0 else [z for z in load_known(19,1,4) if z.get('src')!='jpl']
S=states(19);o=load_orbits();ix={a:i for i,a in enumerate(o['desig'])};T=mids()[19];O=tess(19)(T-2457000);R=[]
for z in [K[i] for i in rng.choice(len(K),25,False)]:
    A=horizons(z['desig'],False,T-2457000,T-2457000+1,'1d')
    if A is None: print('no jpl',z['desig']); continue
    i=ix[z['desig']];p=S[:3,i].astype(float);v=S[3:,i].astype(float);lt=0
    for _ in range(3): D=p-v*lt-O;lt=np.linalg.norm(D)/CLIGHT
    R.append((np.linalg.norm(np.cross(D/np.linalg.norm(D),sky2unit(A[1][0],A[2][0])))*206265,z['V']-A[3][0],z['desig']))
print('main belt own-JPL arcsec',np.round(np.percentile([r[0] for r in R],[50,90,100]),3),'dV',np.round(np.percentile([r[1] for r in R],[0,50,100]),2))
