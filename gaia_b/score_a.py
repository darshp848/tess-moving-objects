"""Score session A's linker on my injections. usage: score_a.py merged.npz mine.json A_trackdir"""
import sys,glob,json,numpy as np
from link import nvis
d=np.load(sys.argv[1]);ob=dict(zip(d['tid'].tolist(),d['obj'].tolist()));jd=dict(zip(d['tid'].tolist(),d['jd'].tolist()));M=json.load(open(sys.argv[2]));A={}
for f in glob.glob(sys.argv[3]+'/tracks_*.npz'):
    z=np.load(f)
    for i in range(len(z['n'])):
        t=[int(x) for x in z['tid'][i] if x>0 and int(x) in ob];o=np.array([ob[x] for x in t]);u,c=np.unique(o[o>=0],return_counts=True)
        if len(u) and c.max()>=5 and c.max()>=.7*len(t):
            k=int(u[c.argmax()]);v=nvis(np.array([jd[x] for x in t]),np.arange(len(t)));A[k]=max(A.get(k,(0,0)),(v,len(t)))
for rl,rh in ((5.5,10),(10,18),(18,30)):
    for lo,hi in ((18.5,20),(20,20.6),(20.6,20.9)):
        q=[k for k,m in enumerate(M) if rl<=m['r']<rh and lo<=m['G']<hi and m['visits']>=4 and m['kept']>=7]
        print(f"r {rl}-{rh} G {lo}-{hi}: {len(q)} with >=4 visits, >=7 detections; A {sum(k in A and A[k][0]>=4 for k in q)}  B {sum(M[k]['found']>0 for k in q)}")
print('all',len(M),'A',sum(v[0]>=4 for v in A.values()),'B',sum(m['found']>0 for m in M))
