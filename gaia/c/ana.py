import numpy as np,pandas as pd,glob,sys
def load(spk=None):
    R=[]
    for f in glob.glob('match/*.npz'):
        sp=int(f[6:-4]);z=np.load(f);c=z['c']
        if not len(c):continue
        d=pd.DataFrame(c,columns='ob fov ra dec ac pa V r delta phase rate sra sdec tt'.split());d['sp']=sp
        d[['nrow','nfov','nall','nfile']]=z['act'];n=z['near'];s=np.hypot(n[:,1],n[:,2])
        d['sep']=99.;d['g']=-1;d['tid']=0;d['nbg']=0;d['dx']=np.nan;d['dy']=np.nan
        for i in np.unique(n[:,0]).astype(int):
            q=np.flatnonzero(n[:,0]==i);j=q[np.argmin(s[q])]
            d.loc[i,['sep','g','dx','dy']]=s[j],n[j,3],n[j,1],n[j,2];d.loc[i,'tid']=z['tid'][j];d.loc[i,'nbg']=((s[q]>3)).sum()
        R.append(d)
    return pd.concat(R,ignore_index=True)
