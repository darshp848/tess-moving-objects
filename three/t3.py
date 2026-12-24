"""Geometry test before any later image: lists that hold only the planted truth (with small errors). Is each object found from its first-sector peak?"""
import json, time, sys, numpy as np
from three import joint3 as J
from three.plant import FIELDS, Chip
from concurrent.futures import ProcessPoolExecutor
r=np.random.default_rng(1); L=json.load(open('results/three/planted.json'))['objects']
class Fake: pass
def make():
    S=[J.Sector(FIELDS[0],'_inj')]
    for k,f in ((1,FIELDS[1]),(2,FIELDS[2])):
        s=Fake(); s.f=f; s.chip=Chip(f); s.tn=np.linspace(s.chip.t[0],s.chip.t[-1],J.NN); s.tref=s.chip.tref; x=s.tn-s.tn.mean(); s.vfit=x/(x@x); s.mid=J.CubicSpline(s.tn,np.eye(J.NN))(s.tref); r=np.random.default_rng(k)
        x=np.array([o['pos'][k] for o in L]); v=np.array([o['vel'][k] for o in L]); n=len(x); x=np.rint(x+r.normal(0,.5,x.shape)); v=v+r.uniform(-.05,.05,v.shape); c=((x[:,1]//16).astype(int)*128+(x[:,0]//16).astype(int))*64+np.clip((v[:,0]+6.4)/.2,0,63).astype(int); o=np.argsort(c); s.id=o
        s.cols=[a[o].astype('f4') for a in (x[:,0],x[:,1],v[:,0],v[:,1],10*10**(-.4*(np.array([q['Vs'][k] for q in L])-21.09)),np.full(n,30.))]; s.I=np.searchsorted(c[o],np.arange(128*128*64+1)); s.ai,s.ac=J._range(s.cols[5],s.I); S.append(s)
    return S
def one(a):
    from search import clib; clib.L.omp_set_num_threads(1)
    global SS
    if 'SS' not in globals(): SS=make()
    i,h=a; T=J.table(SS,h)
    if T is None: return i,h['z'],None,0,0
    ce=J.cells(T); c,n=J.scan(SS,T,ce,zmin=3.,zf=1.,zs=1.,top=6); p=T['scan'][0][0]; o=L[i]; ok=[]
    for q in c:
        a,b=int(q[1]),int(q[2]); P=[T['scan'][k][0][a,b,0]+q[3]*T['scan'][k][0][a,b,1]+q[4]*T['scan'][k][0][a,b,2] for k in (0,1)]; ok.append(max(np.hypot(*(P[k]-o['pos'][k+1])) for k in (0,1)))
    return i,h['z'],(min(ok) if ok else 99.),len(c),n
if __name__=='__main__':
    H=json.load(open('data/s0019_1_4/summary_inj.json'))['fwd']; Tr=json.load(open('results/three/truth_s0019.json')); J_=[]
    for h in H:
        if not h['good'] or h['z']<6: continue
        g=[i for i,t in enumerate(Tr) if np.hypot(h['x']-t['x'],h['y']-t['y'])<3 and np.hypot(h['vx']-t['vx'],h['vy']-t['vy'])<.35]
        if g: J_.append((g[0],h))
    t=time.time(); print(len(J_)); 
    with ProcessPoolExecutor(4) as p: R=list(p.map(one,J_[::int(sys.argv[1])]))
    e=np.array([x[2] if x[2] is not None else 199 for x in R]); z=np.array([x[1] for x in R]); print('seconds',time.time()-t,'found',(e<4).mean(),'none',(e==99).sum(),'no orbit',(e==199).sum(),'z<8 found',(e[z<8]<4).mean())
    for x,q in zip(R,e):
        if q>=4: o=L[x[0]]; print(x[0],round(x[1],1),round(float(q),1),x[3:],{k:round(o[k],2) for k in ('delta','a','e','i')},np.round(o['vel'][0],2))
