"""known objects with a blind phase-0 track of 5+ visits anywhere in the mission (tracks of A, B and C pooled), against G and distance"""
import sys;sys.path.insert(0,'code')
from ana2 import *
D=sys.argv[1:]
d=load(['b1','b2']);d=d[(d.kind!='comet')].copy();x=d[d.det|(d.sep<1)];m=pd.Series(x.sp.values,index=x.tid.values);m=m[~m.index.duplicated()]
best={}
for t in D:
    for f in glob.glob(t+'/*.npz'):
        z=np.load(f)
        for q,v,n,c in zip(z['tid'],z['v'],z['n'],z['chi']):
            if v<5 or n<8 or c/(2*n-6)>=1.8:continue
            k=m.reindex(q[q>0]).dropna()
            if len(k)>=4:
                s=int(k.mode()[0]);best[s]=max(best.get(s,0),int(v))
w=d[d.good&d.obs&(d.r>5.5)&(d.r<30)]
g=w.groupby('sp').agg(kind=('kind','first'),name=('full_name','first'),V=('V','median'),cross=('det','size'),det=('det','sum'),r=('r','median'));g=g[g.cross>=8]
g['Gp']=g.V-.09;g['v']=[best.get(s,0) for s in g.index];g['rec']=g.v>=5
B=[10,19,19.5,20,20.25,20.5,20.75,21,21.5]
for k,z in g.groupby('kind'):print(k);print(z.groupby(pd.cut(z.Gp,B),observed=True).agg(n=('rec','size'),rec=('rec','sum'),frac=('rec','mean')).round(2).T.to_string())
q=g[g.kind=='distant'];print(q.pivot_table(index=pd.cut(q.Gp,[10,20,20.5,20.75,21,21.5]),columns=pd.cut(q.r,[5.5,8,12,18,30]),values='rec',aggfunc=['sum','size'],observed=True).to_string())
print(q[(q.Gp<20.6)&~q.rec].round(2).to_string());g.to_csv('recov_all.csv')
