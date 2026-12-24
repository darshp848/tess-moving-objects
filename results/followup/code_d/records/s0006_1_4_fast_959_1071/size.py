import sys,pickle,numpy as np; sys.path.insert(0,'/home/user/fu')
from search import followup as f
h,S=pickle.load(open('/home/user/data/fu/s0006_1_4_fast_959_1071/orbit.pkl','rb')); C=f.Cloud(S,2000,-420,420); m=C.T0-2400000.5; print('mjd0',m)
for d in (-400,-300,-200,-150,-120,-90,-60,-45,-32,-24,-16,-8,0,8,16,24,32,45,60,90,120,150,200,300,400):
    ra,de,L,W=C.middle(m+d,'ztf'); E,N=f.offsets(C.at(m+d,'ztf'),ra,de); print(d,round(ra,4),round(de,4),'len wid arcmin',round(L,3),round(W,3),'max off "',round(np.hypot(E,N).max(),1))
