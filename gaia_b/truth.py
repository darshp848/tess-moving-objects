"""Known objects against the linker, for checking only.
For every known object at 5.3-31 au that has detections on its track: detections in the list, after the clump cut, in tracklets, linked."""
import sys,pickle,json,numpy as np,numba as nb
from kcat import Known
from tracklets import frame,crossings
S=sys.argv[1]; tag=sys.argv[2]; linkf=sys.argv[3]
p=dict(np.load(f'{S}/out/p{tag}.npz')); c=dict(np.load(f'{S}/out/c{tag}.npz')); q=np.load(f'{S}/out/t{tag}.npz'); F=pickle.load(open(linkf,'rb')); K=Known(f'{S}/dl/kcat.npz')
U,R=frame(p); jd=p['jd']; cs,ce=crossings(jd); ct=np.array([np.median(jd[a:b]) for a,b in zip(cs,ce)]); Rc=np.array([R[(a+b)//2] for a,b in zip(cs,ce)])
from scipy.spatial import cKDTree
o=np.concatenate([a+np.argsort(U[a:b,2]) for a,b in zip(cs,ce)]); Z=U[o,2]
@nb.njit(parallel=True)
def hits(tab,t00,ct,Rc,cs,ce,Uo,Z,Ro,jdo,tol):
    out=-np.ones((len(tab),160),np.int64); rr=np.zeros(len(tab))
    for i in nb.prange(len(tab)):
        m=0;x=np.empty(3)
        for c in range(len(ct)):
            f0=(ct[c]-t00)/4.;k=min(max(int(np.floor(f0)),0),tab.shape[1]-2);s=f0-k; r2=0.;h2=0.
            for q in range(3): 
                x[q]=tab[i,k,q]*(1-s)+tab[i,k+1,q]*s; h2+=x[q]**2; x[q]-=Rc[c,q]; r2+=x[q]**2
            if h2<5.3**2 or h2>31.5**2: continue
            d=np.sqrt(r2); u2=x[2]/d; mid=(cs[c]+ce[c])//2
            if (x[0]*Uo[mid,0]+x[1]*Uo[mid,1]+x[2]*Uo[mid,2])/d<.94: continue
            rr[i]=np.sqrt(h2); a=cs[c]+np.searchsorted(Z[cs[c]:ce[c]],u2-1.2e-3);b=cs[c]+np.searchsorted(Z[cs[c]:ce[c]],u2+1.2e-3)
            for j in range(a,b):
                if abs(Uo[j,0]-x[0]/d)>1.5e-3 or abs(Uo[j,1]-x[1]/d)>1.5e-3: continue
                tau=d/173.1446; y=np.empty(3); f=(jdo[j]-tau-t00)/4.;k=int(np.floor(f));k=min(max(k,0),tab.shape[1]-2);s=f-k; e=0.;n2=0.
                for q in range(3):
                    y[q]=(2*s**3-3*s**2+1)*tab[i,k,q]+(s**3-2*s**2+s)*4*tab[i,k,3+q]+(3*s**2-2*s**3)*tab[i,k+1,q]+(s**3-s**2)*4*tab[i,k+1,3+q]-Ro[j,q]; n2+=y[q]**2
                for q in range(3): e+=(y[q]/np.sqrt(n2)-Uo[j,q])**2
                if e<tol*tol and m<160: out[i,m]=j;m+=1
    return out,rr
H,rr=hits(K.tab,K.t00,ct,Rc,cs,ce,np.ascontiguousarray(U[o]),Z,np.ascontiguousarray(R[o]),jd[o],8/206265.)
tidc=set(c['tid'].tolist()); inT=set(c['tid'][np.r_[q['i'],q['j']]].tolist()); L=[set(c['tid'][f[7]].tolist()) for f in F]
rows=[]
for i in np.where((H>=0).sum(1)>=2)[0]:
    h=o[H[i][H[i]>=0]]; t=p['tid'][h]; g=21-np.median(p['g'][h])/64; tm=np.sort(jd[h]); nv=1+int((np.diff(tm)>3).sum())
    nc=sum(x in tidc for x in t.tolist()); kt=[x for x in t.tolist() if x in inT]; w=np.sort([jd[z] for z,x in zip(h,t.tolist()) if x in inT]); tv=(1+int((np.diff(w)>3).sum())) if len(w) else 0
    b=max([(len(l&set(t.tolist())),a) for a,l in enumerate(L)],default=(0,-1)); rows.append(dict(name=str(K.name[i]),r=round(float(rr[i]),1),G=round(float(g),2),n=len(h),visits=nv,kept=nc,in_tracklets=len(kt),tracklet_visits=tv,linked=b[0],link_vis=F[b[1]][1] if b[0]>=3 else 0,link_n=F[b[1]][0] if b[0]>=3 else 0))
rows=[r for r in rows if r['visits']>=2 or r['n']>=3]; rows.sort(key=lambda r:(-(r['r']>5.9),r['G'])); json.dump(rows,open(sys.argv[4],'w'),indent=0)
print('objects with >=2 visits or >=3 detections',len(rows))
for r in rows: 
    if r['r']>5.9: print(r)
T=[r for r in rows if r['r']<=5.9]
for lo,hi in ((14,19),(19,20),(20,20.5),(20.5,21)):
    for nm,cut in (('visits>=3',lambda r:r['visits']>=3),('tracklets in >=2 visits',lambda r:r['tracklet_visits']>=2 and r['visits']>=3)):
        s=[r for r in T if lo<=r['G']<hi and cut(r)]; print(f"Trojan range G {lo}-{hi} {nm}: {len(s)}, linked >=3 visits {sum(r['link_vis']>=3 for r in s)}")
