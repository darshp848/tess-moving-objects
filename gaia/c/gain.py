import sys;sys.path.insert(0,'code')
from ana2 import *
d=load(['b1','b2']);x=d[(d.kind!='comet')&(d.det|(d.sep<1))];m=pd.Series(x.sp.values,index=x.tid.values);m=m[~m.index.duplicated()];k=x.drop_duplicates('sp').set_index('sp')
def got(T):
    b={}
    for t in T:
        for f in glob.glob(t+'/*.npz'):
            z=np.load(f);c=z['chi']/(2*z['n']-6)
            for i in np.flatnonzero((z['v']>=5)&(z['n']>=8)&(c<1.8)):
                q=m.reindex(z['tid'][i][z['tid'][i]>0]).dropna()
                if len(q)>=4:s=int(q.mode()[0]);b[s]=max(b.get(s,0),int(z['v'][i]))
    return b
M=got(['ga/work/ph0/tracks']);D=got(['ga/work/dp0/tracks']);W=d.groupby('sp').r.median();G=d[d.det].groupby('sp').G.median()
dis=lambda B:{s for s in B if W[s]>7}
print('beyond 7 au: main',len(dis(M)),'deep',len(dis(D)),'both',len(dis(M)&dis(D)))
print('only deep:',[(k.full_name[s],round(W[s],1),round(G[s],2),D[s]) for s in dis(D)-dis(M)]);print('only main:',[(k.full_name[s],round(W[s],1),round(G[s],2),M[s]) for s in dis(M)-dis(D)])
