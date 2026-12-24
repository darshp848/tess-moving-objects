import sys,io,json; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import load,known,orbit
import numpy as np
from astropy.io import fits
for s,c,d in ((31,1,1),(45,3,1),(48,1,3),(72,4,4)):
    K=load.frames(s,c,d); n=len(K); q=[]; T=np.array([known.key_btjd(k) for k in K])
    r=load.get(load.B+K[n//3],headers={'Range':'bytes=0-17999999'}); tot=r.headers['Content-Range']
    with fits.open(io.BytesIO(r.content),lazy_load_hdus=True) as h: H=h[1].header; print(s,c,d,'frames',n,tot,{k:H.get(k) for k in ('SCCSA','SCCED','SCIROWS','SCIROWE','NAXIS1','NAXIS2','EXPOSURE','CRMITEN','CRBLKSZ','NUM_FRM','DQUALITY','INT_TIME','CRSPOC')},'dt min',round((H['TSTOP']-H['TSTART'])*1440,2),'cadence min',np.median(np.diff(T))*1440,'span',T[0],T[-1])
    try:
        i,A,_=load.grab(K[n//3]); print('  grab ok',i['q'],None if A is None else (A.shape,float(np.median(A))))
    except Exception as e: print('  grab failed',type(e).__name__,e)
    qs=[load.grab(K[j])[0]['q'] for j in range(0,n,n//24)]; print('  DQUALITY sample',qs)
