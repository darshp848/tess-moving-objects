"""known detections in the final reduced files (all cuts of reduce.py), folders on this machine only"""
import sys;sys.path.insert(0,'code')
import numpy as np,pandas as pd,glob
q=pd.read_pickle('surv2.pkl');F=sorted(glob.glob('ga/work/red/rev?????.npz'));lo=int(F[0][-9:-4]);q=q[q.rev>=lo+1].copy()
tid=np.sort(np.concatenate([np.load(f)['tid'] for f in F]));i=np.searchsorted(tid,q.tid.values).clip(0,len(tid)-1);q['red']=tid[i]==q.tid.values
q['tag']=q.g>19.2     # G<20.7 used for pairs
def tab(k):g=q.groupby(k,observed=True);return g[['ok','red']].mean().round(3).assign(n=g.size()).to_string()
print(len(q),q.sp.nunique(),q[['ok','red']].mean().round(3).to_dict());print(tab('zone'));print(tab(pd.cut(q.G,[10,19,20,20.5,20.7,21])));print(tab(pd.cut(q.nbg,[-1,0,2,5,12,300])))
Gb=pd.cut(q.G,[10,19,20,20.5,21]);print(q.pivot_table(index=Gb,columns='zone',values='red',aggfunc=['mean','size'],observed=True).round(3).to_string())
