"""Refinement on planted objects: Sector 59 stands in for both later sectors. Is the S/N on the true path reached?"""
import json, time, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from three import joint3 as J, run
F=[(19,1,4),(59,1,4),(59,1,4)]; L=json.load(open('results/three/planted.json'))['objects']; T1=json.load(open('results/three/truth_s0059.json')); T0=json.load(open('results/three/truth_s0019.json'))
def init():
    from search import clib; clib.L.omp_set_num_threads(1); run.W['S']=[J.Sector(f,'_inj') for f in F]
def one(a):
    i,h=a; S=run.W['S']; q=run.one((h,[None],8.2)); o=L[i]; orb=J.orbit.Orbits(np.array([o['state']]),np.array([o['jd']]),2458700,2460000,h=8.); N=S[1].chip.nodes(orb,S[1].tn); zt=[]
    for dx in (-.3,0,.3):
        for dy in (-.3,0,.3): zt.append(S[1].z(N+[dx,dy])[0][0])
    t=T1[i]; best=None
    for v in q['res']:
        p=v['places'][1]; d=np.hypot(p['xy'][0]-t['x'],p['xy'][1]-t['y']); 
        if d<3 and (best is None or v['zj']>best['zj']): best=v
    return i,o['V'],h['z'],max(zt),(best['z'][1],best['zj'],best['chi'],best['bound'],best['forward'],best['segchi']) if best else None,len(q['res']),q['seconds'],max([v['zj'] for v in q['res'] if v is not best],default=0)
if __name__=='__main__':
    H=run.peaks('_inj'); A=[]
    for h in H:
        g=[i for i,t in enumerate(T0) if np.hypot(h['x']-t['x'],h['y']-t['y'])<3 and np.hypot(h['vx']-t['vx'],h['vy']-t['vy'])<.35]
        if g and h['z']<9: A.append((g[0],h))
    A=A[::int(sys.argv[1])]; t=time.time()
    with ProcessPoolExecutor(4,initializer=init) as p: R=list(p.map(one,A))
    print(len(R),'seconds',time.time()-t,'median per peak',np.median([r[6] for r in R]))
    for r in R: print(r[0],'V %.2f z19 %.1f true-path z59 %.1f'%r[1:4], 'found z59 %.1f joint %.1f chi %.1f bound %.2f fwd %.2f'%r[4][:5] if r[4] else 'NOT FOUND', r[4][5][0] if r[4] else '','others',r[5],round(r[7],1))
