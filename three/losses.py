import json, numpy as np
from three.evaluate import *
from three.rules import passes
T=J('true_path.json'); z=np.array(T['z']); zj=np.array(T['joint']); A=best(J('../../data/s0019_1_4/summary_inj.json')['fwd'],Tr[0]); D=J('plant.json'); l=9.5
f,_=triple(D,lambda v:passes(v,l)); f0,_=triple(D,lambda v:True); f1,_=triple(D,lambda v:v['zj']>=l); f2,_=triple(D,lambda v:passes(v,l,seg=False))
I=(zj>=l)&(z[0]>=6)&(z[1:].min(0)>=3); print('ideal',I.sum(),'found of these',(I&f).sum(),'found besides',(f&~I).sum()); c=I&~f
print('no first-sector peak of 6 after cuts',(c&(A<6)).sum(),'| peak but orbit never refined',(c&(A>=6)&~f0).sum(),'| capped joint under the line',(c&(A>=6)&f0&~f1).sum(),'| segments',(c&f2).sum(),'| other cuts',(c&(A>=6)&f1&~f2).sum())
Lp=J('planted.json')['objects']
for i in np.where(c&(A>=6)&~f0)[0]: 
    t=Tr[0][i]; d=min(D,key=lambda d:np.hypot(d['x']-t['x'],d['y']-t['y'])); print(i,'V %.2f'%V[i],'true',z[:,i],'peak %.1f'%A[i],'off %.1f px'%np.hypot(d['x']-t['x'],d['y']-t['y']),'rate %.1f delta %.0f a %.0f e %.2f'%(t['rate'],t['delta'],Lp[i]['a'],Lp[i]['e']),'nres',len(d['res']),d.get('pairs'),'frac',[round(q[i]['frac'],2) for q in Tr])
