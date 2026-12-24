import sys;sys.path.insert(0,'code');sys.path.insert(0,'gn/gaia')
import numpy as np,glob,pandas as pd,geom as M
k=pd.read_csv('/home/user/tess-moving-objects/gaia/c/known-detections.csv.gz',usecols=['tid','full_name'])
for P in sys.argv[1:]:
    seen=set()
    for f in sorted(glob.glob(f'ga/work/ph{P}/tracks/*.npz')):
        z=np.load(f)
        for i in np.flatnonzero(z['s']>14):
            t=z['tid'][i];t=t[t>0];q=tuple(sorted(t))
            if q in seen:continue
            seen.add(q);h=k[k.tid.isin(t)];print(P,f[-9:-4],'v',z['v'][i],'n',len(t),'score %.1f chi2/dof %.1f'%(z['s'][i],z['chi'][i]/(2*len(t)-6)),'days',np.sort(M.tid_time(t)).round(1).tolist()[:14],'known',list(h.full_name.unique()[:2]),len(h),'r %.1f'%(1/z['p'][i][2]))
