"""chance links of the control skies, against the limit of protocol entry 2 (5 visits, 8 rows, score 20), before extend.py"""
import numpy as np,glob,sys
for P in sys.argv[1:]:
    V=[];S=[];C=[];N=[];K=set();
    for f in sorted(glob.glob(f'ga/work/ph{P}/tracks/*.npz')):
        z=np.load(f)
        for v,s,c,n,t in zip(z['v'],z['s'],z['chi'],z['n'],z['tid']):
            k=tuple(sorted(t[t>0]))
            if k in K:continue
            K.add(k);V.append(v);S.append(s);C.append(c/(2*n-6));N.append(n)
    V,S,C,N=map(np.array,(V,S,C,N));h={int(v):int((V==v).sum()) for v in np.unique(V)}
    print(f'phase {P}: links',h,'| best score by visits',{v:round(float(S[V==v].max()),1) for v in h},'| 5+ visits and 8+ rows',int(((V>=5)&(N>=8)).sum()),'| pass score 20',int(((V>=5)&(N>=8)&(S>=20)).sum()),'| links with score over 5,8,11,14',[int((S>x).sum()) for x in(5,8,11,14)])
