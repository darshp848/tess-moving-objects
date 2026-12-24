"""Predictor test: Centaur (10199) Chariklo and (54598) Bienor, state from Horizons at T0, places against Horizons astrometric RA, Dec seen from DECam (W84)."""
from orb import *; import time
for obj in ('10199;','54598;'):
    r=ephem.horizons(obj,EPHEM_TYPE='VECTORS',CENTER='500@0',TLIST=str(T0),VEC_TABLE='2',REF_PLANE='FRAME',OUT_UNITS='AU-D')[0]; X=np.array([[float(v) for v in r[2:8]]])
    M=np.array([57200.,57908.4,58063.4,58350.485,58413.11,58756.53,59444.54,60646.1,61000.1]); h=ephem.horizons(obj,EPHEM_TYPE='OBSERVER',CENTER='W84',TLIST=' '.join(str(2400000.5+m) for m in M),TIME_TYPE='UT',QUANTITIES='1',ANG_FORMAT='DEG',EXTRA_PREC='YES'); a,d=sky(X,M,'decam')
    for m,l,x,y in zip(M,h,a[0],d[0]): 
        v=[float(q) for q in l if q.strip().replace('.','').replace('-','').isdigit() and '.' in q][-2:]; print(obj,m,'mine minus Horizons, arcsec E %.2f N %.2f'%((x-v[0])*np.cos(np.radians(y))*3600,(y-v[1])*3600))
