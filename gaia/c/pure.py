"""purity of tracks that hold 4+ rows of a known object which stays beyond 5.4 au all mission: share of rows that are its own"""
import sys;sys.path.insert(0,'code')
from ana2 import *
d=load(['b1','b2']);rm=d.groupby('sp').r.min();cr=np.load('m2/b2.npy')
d=d[d.det|(d.sep<1)];m=pd.Series(d.sp.values,index=d.tid.values);m=m[~m.index.duplicated()]
import os
full={}
def rmin(sp):
    if sp not in full:x=np.load(f'cross/{sp}.npy');full[sp]=x[:,7].min()
    return full[sp]
for TR in sys.argv[1:]:
    n=0;bad=[];oth=0;vis=[]
    for f in glob.glob(TR+'/*.npz'):
        z=np.load(f)
        for t,v,c in zip(z['tid'],z['v'],z['chi']):
            t=t[t>0];k=m.reindex(t);kk=k.dropna()
            if len(kk)<4 or v<5:continue
            sp=int(kk.mode()[0])
            if rmin(sp)<5.4:continue
            n+=1;vis.append(v);oth+=(kk!=sp).any();x=(k!=sp).sum()
            if x:bad.append((sp,len(t),int(x),int(v)))
    print(TR,'tracks',n,'median visits',np.median(vis),'with rows of another known object',oth,'with any row not its own',len(bad),'rows',sum(b[2] for b in bad));print(bad[:12])
