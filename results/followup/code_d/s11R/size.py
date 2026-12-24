import sys,pickle; sys.path.insert(0,'/home/user/tess-moving-objects')
import numpy as np
from search import followup as f
D='/home/user/data/fu/s0011_1_2_fast_224_1538/'
h,S=pickle.load(open(D+'orbit.pkl','rb')); C=f.Cloud(S,1500,-2700,2800); m=C.T0-2400000.5
print('T0 mjd',m, {k:np.shape(v) for k,v in S.items() if hasattr(v,'shape')})
for d in [-2600,-2000,-1500,-1100,-730,-365,-200,-100,-60,-30,-20,-10,-5,0,5,10,20,30,60,100,200,365,500,730,1100,1500,2000,2700]:
    a=C.middle(m+d,'decam'); b=C.middle(m+d+1/24,'decam'); U=C.at(m+d,'decam')
    print(d,[round(v,3) for v in a],'motion "/h',round((b[0]-a[0])*np.cos(np.radians(a[1]))*3600,2),round((b[1]-a[1])*3600,2),flush=True)
