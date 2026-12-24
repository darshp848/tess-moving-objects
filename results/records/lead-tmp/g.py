import json,time,numpy as np,sys
sys.path.insert(0,'.')
from search.geom import *; from search.load import get_wcs
m=json.load(open('data/s0019_1_2/meta.json')); t=np.array([b['btjd'] for b in m['bins']]); w=get_wcs(m)
print(len(t),t[0],t[-1],sum(b['n'] for b in m['bins']), np.percentile([b['noise'] for b in m['bins']],[0,10,50,90,100]))
o=observer(t); tref=(t[0]+t[-1])/2
for cx,cy in [(128,128),(1024,1024),(1920,1920),(128,1920)]:
  a=time.time();T=Tile(w,cx,cy,t,o,tref)
  for c in ('fast','slow'):
    p,n=tracks(T,RANGES[c]);print(cx,cy,c,len(p),n,T.fiterr,round(T.lat,1),time.time()-a, p[:,3:].min(0),p[:,3:].max(0))
# Bienor check
import re
E=json.load(open('prior/full/known/54598.json'))['ephemeris']; print(E[0] if isinstance(E,list) else str(E)[:300])
# TESS vs geocentre
og=observer(t,who='399'); d=o(t)-og(t)
T=Tile(w,1024,1024,t,o,tref)
for D in (6,12,20,40): print(D,'TESS-geo px (after linear fit)',end=' '); a=T.path(D,.001,0.);b=T.path(D,.001,0.,R=og(t)+(o(tref)-og(tref)));q=a-b; A=np.c_[np.ones(len(t)),t-tref]; print(np.abs(q-A@np.linalg.lstsq(A,q,rcond=None)[0]).max(),np.abs(q).max())
