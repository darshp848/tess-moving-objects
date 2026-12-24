import numpy as np,glob,pandas as pd
k=pd.read_csv('/home/user/tess-moving-objects/gaia/c/known-detections.csv.gz',usecols=['tid']);k=np.sort(k.tid.values)
for P in(180,60,300,120,240,0):
    F=sorted(glob.glob(f'ga/work/vs{P}/tracks/*.npz'));K=set();R=[]
    for f in F:
        z=np.load(f);y=np.load(f.replace('/vs','/ph'));o={tuple(sorted(t[t>0])):s for t,s in zip(y['tid'],y['s'])}
        for v,s,c,n,t in zip(z['v'],z['s'],z['chi'],z['n'],z['tid']):
            t=t[t>0]
            if P==0 and np.isin(t,k).sum()<4:continue
            q=tuple(sorted(t))
            if q in K:continue
            K.add(q);R.append((v,s,o.get(q,np.nan),c/(2*n-6),n))
    R=pd.DataFrame(R,columns=['v','s1','s','c','n']);R['vb']=R.v.clip(upper=8)
    print('phase',P,'windows',len(F),'links',len(R));print(R.groupby('vb').agg(n=('v','size'),old_max=('s','max'),new_med=('s1','median'),new_p10=('s1',lambda x:x.quantile(.1)),new_max=('s1','max'),new_max_chi18=('s1',lambda x:x[R.loc[x.index].c<1.8].max())).round(1).to_string())
    if P:print('  new score over 3,5,7,9,11:',[int((R.s1>x).sum()) for x in(3,5,7,9,11)])
    else:print('  5+ visits, 8+ rows, chi<1.8:',len(q5:=R[(R.v>=5)&(R.n>=8)&(R.c<1.8)]),'new score below 5,8,10,12,15,20:',[int((q5.s1<x).sum()) for x in(5,8,10,12,15,20)],'old score below 20:',int((q5.s<20).sum()))
