"""Predicted place and region at the DECam exposures."""
import sys,pickle,numpy as np
sys.path[:0]=['/home/user/fu']
from search import followup as f; from astropy.time import Time
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'; h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,4000,-110,60,h=2.); m0=C.T0-2400000.5
for d,n in ((-97.01,'181015z'),(-95.07,'181017g'),(-95.02,'181017z'),(-78.07,'181103z'),(-77.12,'181104r'),(6.80,'190127i'),(7.82,'190128i')):
    ra,de,L,W=C.middle(m0+d,'decam'); E,N=f.offsets(C.at(m0+d,'decam'),ra,de); a,b=f.offsets(C.at(m0+d+1,'decam'),ra,de); print(n,'RA %.5f Dec %.5f'%(ra,de),"region %.2f' x %.2f'"%(L,W),'E',np.percentile(E,[2.5,97.5]).round(1),'N',np.percentile(N,[2.5,97.5]).round(1),'motion"/h E',(np.percentile(a-E,[2.5,50,97.5])/24).round(2),'N',(np.percentile(b-N,[2.5,50,97.5])/24).round(2))
