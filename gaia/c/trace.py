import sys;sys.path.insert(0,'code')
from ana2 import *
import glob
t=pd.read_pickle('why.pkl');d=load(['b1','b2']);d=d[d.sp.isin(t.index)&(d.sep<1)&d.obs];m=pd.Series(d.sp.values,index=d.tid.values);m=m[~m.index.duplicated()]
from collections import Counter
P=Counter();win=Counter();tk={}
for f in sorted(glob.glob('ga/work/ph0_v1/seeds/*.npz')):
    z=np.load(f);S=[m.reindex(z[k]).values for k in('a1','b1','a2','b2')];ok=(S[0]==S[1])&(S[1]==S[2])&(S[2]==S[3])
    for s,n in Counter(S[0][ok].astype(int)).items():P[s]+=n;win[s]+=1
t['seeds']=[P[s] for s in t.index];t['win']=[win[s] for s in t.index]
print(t.groupby('rec').seeds.describe().round(1).to_string());x=t[~t.rec];print('missed with zero seeds',(x.seeds==0).sum(),'of',len(x))
print(x[x.seeds>0].sort_values('Gp').head(15)[['name','Gp','r','vred','pv','tv','seeds','win','nbg']].round(2).to_string())
