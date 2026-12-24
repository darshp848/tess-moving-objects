"""A's tracks against mine on the same detections, both named with the known-object table.
usage: compare.py clean.npz my.pkl A_trackdir kcat.npz out.json      (A_trackdir may also be the ext.npz of extend.py)"""
import sys,glob,json,pickle,numpy as np
from kcat import Known
from tracklets import frame
from link import nvis
from both import ok
d=dict(np.load(sys.argv[1]));F=pickle.load(open(sys.argv[2],'rb'));K=Known(sys.argv[4]);U,R=frame(d);pos={int(t):i for i,t in enumerate(d['tid'])}
def nm(ix):
    k=np.sort(ix)[np.linspace(0,len(ix)-1,min(5,len(ix))).astype(int)];n,o,_=K.match(d['jd'][k],U[k],R[k]);return (str(n) if o<10 else None),o
A=[]
for f in sorted(glob.glob(sys.argv[3]+'/tracks_*.npz')):
    z=np.load(f)
    for i in range(len(z['n'])):
        t=z['tid'][i];ix=np.array([pos[int(x)] for x in t[t>0] if int(x) in pos]);n=int(z['n'][i]);v=nvis(d['jd'],ix);A.append((v,n,float(z['chi'][i]/max(2*n-6,1)),ix))
A.sort(key=lambda a:(-a[0],-a[1],a[2]));used=set();T=[]
for a in A:
    s=set(a[3].tolist())
    if len(s&used)>.34*len(s): continue
    used|=s;T.append(a)
def table(L):
    o={}
    for v,n,c,ix in L:
        name,off=nm(ix)
        if name: o[name]=max(o.get(name,(0,0,0)),(v,n,round(c,2)))
        elif v>=4: o.setdefault('unknown',[]).append((v,n,round(c,2)))
    return o
a=table(T);b=table([(f[1],f[0],f[2],f[7]) for f in F if ok(f)]);acc={k for k,v in a.items() if k!='unknown' and v[0]>=4 and v[1]>=7 and v[2]<2};mb=set(b)-{'unknown'}
print('A tracks >=4 visits',sum(x[0]>=4 for x in T),'known',len([k for k in a if k!='unknown' and a[k][0]>=4]),'unnamed',a.get('unknown'));print('accepted by the same rule: A',len(acc),'B',len(mb),'both',len(acc&mb));print('unnamed in B',b.get('unknown'))
print('only A',{k:a[k] for k in acc-mb});print('only B',{k:(b[k],'A has',a.get(k)) for k in mb-acc})
json.dump(dict(A={k:v for k,v in a.items()},B={k:v for k,v in b.items()}),open(sys.argv[5],'w'),default=float)
