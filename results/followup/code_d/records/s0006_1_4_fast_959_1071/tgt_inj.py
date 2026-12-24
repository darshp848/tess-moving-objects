# injections at the target region itself, few per round so they do not overlap; and where the masks are
import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/tess-moving-objects/results/followup/code_d')
from decdiff import *
h,S=pickle.load(open(D0/'orbit.pkl','rb')); cc=np.cos(np.radians(11.6)); wn=[load(0)[2],load(1)[2]]; R=difference(); sn,G,w,zp,T,b=R
np.savez_compressed(D0/'dec'/'diff.npz',sn=sn.astype('f4'),b=b.astype('f4'))
C=orbits(S,60000,5,.05); c=[];E=[];N=[]
for t in T: ra,de,_,_=C.middle(t,'decam'); e,n=f.offsets(C.at(t,'decam'),ra,de); c.append((ra,de)); E.append(e); N.append(n)
E,N=np.array(E),np.array(N); ok=[]
for q in (0,1): x,y=w.all_world2pix(c[q][0]+E[q]/3600/cc,c[q][1]+N[q]/3600,0); ok.append(sn[np.rint(y).astype(int),np.rint(x).astype(int)]!=0)
print('orbits on usable pixels: night 1',ok[0].mean().round(3),'night 2',ok[1].mean().round(3),'both',(ok[0]&ok[1]).mean().round(3),'neither',(~ok[0]&~ok[1]).mean().round(3),flush=True)
for q,(u,nm) in enumerate(((find(sn,G,w,zp,1),'n1'),(find(sn,G,w,zp,-1),'n2'))):
    e=(u['ra']-c[q][0])*cc*3600; n=(u['de']-c[q][1])*3600; o=np.argsort(np.hypot(e,n))[:6]; print(nm,'nearest one-night sources to the middle of the region:',[(round(e[i]),round(n[i]),round(u['sn'][i],1),round(u['mag'][i],1)) for i in o],flush=True)
rng=np.random.default_rng(8)
for mag in (22.,23.,23.5):
    s=[]
    for rnd in range(3):
        k=[]                                    # orbits at least 6" apart in both nights
        for t in rng.integers(E.shape[1],size=4000):
            if all(min(np.hypot(E[q][t]-E[q][j],N[q][t]-N[q][j]) for q in (0,1))>7 for j in k): k.append(t)
            if len(k)==18: break
        P=[wn[q].all_world2pix(c[q][0]+E[q][k]/3600/cc,c[q][1]+N[q][k]/3600,0) for q in (0,1)]; r=difference([[(x,y,mag) for x,y in zip(*p)] for p in P]); u=[find(*r[:4],sg) for sg in (1,-1)]; s+=[[bool((np.hypot((u[q]['ra']-c[q][0])*cc*3600-E[q][t],(u[q]['de']-c[q][1])*3600-N[q][t])<1).any()) for q in (0,1)] for t in k]
    s=np.array(s); print('at the target, mag',mag,'n',len(s),'night 1',s[:,0].mean().round(2),'night 2',s[:,1].mean().round(2),'both',s.all(1).mean().round(2),'at least one',s.any(1).mean().round(2),flush=True)
