import json,sys,numpy as np
from three import joint3 as J, t3
S=t3.make(); L=t3.L; H=json.load(open('data/s0019_1_4/summary_inj.json'))['fwd']; Tr=json.load(open('results/three/truth_s0019.json'))
for i in map(int,sys.argv[1:]):
    t=Tr[i]; h=min([h for h in H if h['good']],key=lambda h:np.hypot(h['x']-t['x'],h['y']-t['y'])); T=J.table(S,h); o=L[i]; ok=np.where(T['ok'])[0]
    print(i,'peak',[round(h[k],2) for k in ('x','y','vx','vy','z','delta')],'truth',[round(t[k],2) for k in ('x','y','vx','vy')],'d',round(o['delta'],1),'grid d',T['d'][ok[[0,-1]]].round(1), 'a19',T['a19'][len(T['a19'])//2,6,6].round(1),'z19',T['z19'].max(0).max().round(1))
    k=np.abs(T['d']-o['delta']).argmin(); P=[T['scan'][s][0][k] for s in (0,1)]
    for m in (0,8,16,24,30): 
        J2=P[0][m,1:].T; mu=np.linalg.solve(J2,np.array(o['pos'][1])-P[0][m,0]); print('   vr',m,'S59',P[0][m,0].round(1),'true',np.round(o['pos'][1],1),'needs mu',mu.round(3),'S73 then',(P[1][m,0]+P[1][m,1:].T@mu).round(1),'true',np.round(o['pos'][2],1),'v59',(T['scan'][0][1][k,m]+mu).round(3),np.round(o['vel'][1],3),'v73',(T['scan'][1][1][k,m]+mu).round(3),np.round(o['vel'][2],3))
