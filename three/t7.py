"""How far is the best list entry from the planted object in Sector 59?"""
import json,numpy as np
d='data/s0059_1_4/'; c=[np.load(d+f'list_slow_inj_{k}.npy',mmap_mode='r') for k in ('x','y','vx','vy','z')]; I=np.load(d+'listidx_slow_inj.npy'); T=json.load(open('results/three/truth_s0059.json')); O=[]
for t in T:
    cx,cy=int(t['x']//16),int(t['y']//16); k=np.concatenate([np.arange(I[y*128+x],I[y*128+x+1]) for y in range(max(cy-1,0),min(cy+2,128)) for x in range(max(cx-1,0),min(cx+2,128))])
    A=np.stack([a[k] for a in c],1); dx=np.hypot(A[:,0]-t['x'],A[:,1]-t['y']); dv=np.hypot(A[:,2]-t['vx'],A[:,3]-t['vy']); g=(dx<4)&(dv<.25)
    if g.any(): j=np.where(g)[0][A[g,4].argmax()]; O.append((t['V'],A[j,4],dx[j],dv[j],t['rate'], max([A[q,4] for q in np.where((dx<1.6)&(dv<.09))[0]],default=0)))
    else: O.append((t['V'],0,9,9,t['rate'],0))
O=np.array(O)
for a,b in ((2.5,3.5),(3.5,4.5),(4.5,5.5),(5.5,7),(7,12),(12,40)): k=(O[:,1]>=a)&(O[:,1]<b); print(a,b,k.sum(),'dx',np.percentile(O[k,2],[50,80,90,97]).round(2),'dv',np.percentile(O[k,3],[50,80,90,97]).round(3),'best z inside 1.6 px and 0.09',np.mean(O[k,5]/O[k,1]).round(3), (O[k,5]==0).mean().round(2))
for v in np.arange(20.25,23,.25): k=(O[:,0]>=v)&(O[:,0]<v+.25); print(v,k.sum(),'median z',np.median(O[k,1]).round(2),'slow',np.median(O[k&(O[:,4]<2.7),1]).round(1),'faster',np.median(O[k&(O[:,4]>=2.7),1]).round(1))
