"""known objects recovered by the blind tracks of this share. Tracks without a known row are neither printed nor counted."""
import sys;sys.path.insert(0,'code')
from ana2 import *
import glob
TR=sys.argv[1];T1,T2=float(sys.argv[2]),float(sys.argv[3])
d=load(['b1','b2']);d=d[(d.kind!='comet')&d.good&d.obs&(d.r>5.5)].copy();d['day']=d.tt-2457900
x=d[d.det];m=pd.Series(x.sp.values,index=x.tid.values);m=m[~m.index.duplicated()]
best={};mix=0;nt=0
for f in glob.glob(TR+'/*.npz'):
    z=np.load(f)
    for t,v,c,s in zip(z['tid'],z['v'],z['chi'],z['s']):
        t=t[t>0];k=m.reindex(t).dropna()
        if len(k)<4:continue
        nt+=1;sp=k.astype(int).mode()[0];pure=(k==sp).all();own=(k==sp).sum()/len(t);mix+=(own<.8)
        a=best.get(sp);best[sp]=max(a or (0,0,0),(int(v),own,len(t)))
w=d[(d.day>T1-45)&(d.day<T2+45)]
g=w.groupby('sp').agg(kind=('kind','first'),name=('full_name','first'),V=('V','median'),cross=('det','size'),det=('det','sum'),r=('r','median'))
def vis(z):t=np.sort(z.tt[z.det].values);return 0 if not len(t) else 1+int((np.diff(t)>.6).sum())
g['vis']=w.groupby('sp').apply(vis,include_groups=False);g['Gp']=g.V-.09;g['tv']=[best.get(s,(0,0,0))[0] for s in g.index]
g['rec']=g.tv>=5
print('tracks with 4+ known rows',nt,'under 80% one object',mix)
B=[10,19,19.5,20,20.25,20.5,20.75,21,21.5]
for k,z in g.groupby('kind'):print(k);q=z.groupby(pd.cut(z.Gp,B),observed=True);print(q.agg(n=('rec','size'),recovered=('rec','sum'),frac=('rec','mean'),any_track=('tv',lambda s:(s>0).mean()),det=('det','median'),visits=('vis','median')).round(2).to_string())
g.to_csv('recov_known.csv')
print(g[(g.kind=='distant')&(g.Gp<20.6)&~g.rec].round(2).to_string())
