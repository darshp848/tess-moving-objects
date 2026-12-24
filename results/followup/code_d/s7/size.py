"""Size of the orbit cloud by date. No image is touched."""
import sys, pickle, numpy as np
sys.path[:0]=['/home/user/fu']
from search import followup as f
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'
h,S=pickle.load(open(D+'orbit.pkl','rb')); print('chain',S['chain'].shape,'z',np.percentile(S['chain_z'],[0,5,50,95,100]))
C=f.Cloud(S,1000,-1500,1950); m0=C.T0-2400000.5; print('mjd0',m0)
for d in (-1400,-1000,-700,-365,-180,-90,-60,-45,-32,-16,0,16,32,45,60,90,180,365,700,1000,1470):
    ra,de,L,W=C.middle(m0+d); print(d,round(ra,4),round(de,4),'len',round(L,2),"' wid",round(W,2),"'")
