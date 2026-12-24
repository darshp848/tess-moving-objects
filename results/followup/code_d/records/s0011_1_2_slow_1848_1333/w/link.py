"""Links between leads of f and lone sources of i1: one allowed orbit through both. Control: moved regions."""
from common import *; from scipy.spatial import cKDTree
C,S=cloud(120000,-120,160,h=4.); CC=json.load(open(D+'centres.json')); tt=[CC[k][2]+45/86400 for k in ('c4d_190216_083251','c4d_190908_001759')]; REF=[(230.47977,-40.49249),(227.6,-39.88)]
Q=[np.c_[f.offsets(C.at(t,'decam'),*r)] for t,r in zip(tt,REF)]; P=np.stack(Q,1).reshape(-1,4); print('orbits',P.shape)
A=json.load(open(D+'f_lone.json')); B=json.load(open(D+'sep_lone.json')); a=np.array([(l['E'],l['N'],l['mag']) for l in A]); b=np.array([(l['E'],l['N'],l['mag'],l['ra'],l['de'],l['sn']) for l in B]); print('lone sources in f and i1',len(a),len(b))
T=cKDTree(P); T0=cKDTree(P[:,:2])
def local(y):
    d,k=T.query(y,k=200); Z=P[k]; m=Z.mean(0); U,s,V=np.linalg.svd((Z-m)/np.sqrt(200),full_matrices=False); c=V@(y-m); w=s**2/(s**2+.15**2)*c; r=y-m-V.T@w; return float(np.hypot(*r.reshape(2,2).T).max()),float((w**2/np.maximum(s**2,1e-6)).sum()),k[0]
def run(o1,o2):
    out=[]
    for i,(x,y,g) in enumerate(a):
        k=T0.query_ball_point([x-o1[0],y-o1[1]],15.)
        if len(k)<1: continue
        lo,hi=P[k,2:].min(0)-90,P[k,2:].max(0)+90
        for j,q in enumerate(b):
            u=q[0]-o2[0],q[1]-o2[1]
            if not(lo[0]<u[0]<hi[0] and lo[1]<u[1]<hi[1]) or not .3<=g-q[2]<=1.8: continue
            m,c,_=local(np.array([x-o1[0],y-o1[1],*u]))
            if m<.6 and c<25: out.append((i,j,m,c))
    return out
rng=np.random.default_rng(5); n=[]
for _ in range(200): r=rng.uniform(60,480,2); t=rng.uniform(0,2*np.pi,2); n.append(len(run((r[0]*np.cos(t[0]),r[0]*np.sin(t[0])),(r[1]*np.cos(t[1]),r[1]*np.sin(t[1])))))
n=np.array(n); print('moved regions with a link',(n>0).sum(),'of 200, links',n.sum())
g=np.random.default_rng(6); print('made-up pairs on orbits accepted',np.mean([(lambda v:v[0]<.6 and v[1]<25)(local(P[z]+g.normal(0,.1,4))) for z in g.integers(len(P),size=200)]))
r=run((0,0),(0,0)); print('TARGET links',len(r))
for i,j,m,c in r: print('  f',A[i],'\n  i1',B[j],'miss',round(m,2),'chi2 in cloud',round(c,1))
