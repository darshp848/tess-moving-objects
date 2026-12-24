import json, numpy as np
H=json.load(open('data/s0019_1_4/summary_inj.json'))['fwd']; T=json.load(open('results/three/truth_s0019.json')); V=np.array([t['V'] for t in T])
def best(cut): 
    P=np.array([[h[k] for k in ('x','y','vx','vy','z')] for h in H if h['good'] or not cut]); o=[]
    for t in T: g=(np.hypot(P[:,0]-t['x'],P[:,1]-t['y'])<3)&(np.hypot(P[:,2]-t['vx'],P[:,3]-t['vy'])<.35); o.append((P[g,4].max(), *P[g][P[g,4].argmax(),:4]-[t['x'],t['y'],t['vx'],t['vy']]) if g.any() else (0,0,0,0,0))
    return np.array(o)
b=best(True); c=best(False); e=np.arange(21.5,23.01,.25)
for z in (6,6.5,7.5): print(z,[round(float((b[(V>=a)&(V<a+.25),0]>=z).mean()),2) for a in e[:-1]], 'no cuts',[round(float((c[(V>=a)&(V<a+.25),0]>=z).mean()),2) for a in e[:-1]])
k=(b[:,0]>=6)&(b[:,0]<8); print('n',k.sum(),'pos err',np.percentile(np.hypot(b[k,1],b[k,2]),[50,90,98]).round(2),'vel err',np.percentile(np.hypot(b[k,3],b[k,4]),[50,90,98]).round(3))
