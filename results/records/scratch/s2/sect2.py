from orb import *
from concurrent.futures import ThreadPoolExecutor
f=np.load('post1.npy')[:400]; M=known.mids(); O=orbits(f,J0-10,J0+2300)
S=[s for s in M if s in (31,42,43,44,45,46,70,71,72)]
def one(a):
    s,c,k=a
    try: fd=known.field(s,c,k); return a,known.wcs_of(fd)
    except Exception as e: return a,str(e)
J=[(s,c,k) for s in S for c in (1,2,3,4) for k in (1,2,3,4)]
with ThreadPoolExecutor(6) as ex: R=dict(ex.map(one,J))
for s in S:
    m=M[s]; m=m if m>1e5 else m+2457000; q=O.seen(m,earth(m)); ra,de=known.unit2sky(q[0]); o={}
    for c in (1,2,3,4):
        for k in (1,2,3,4):
            w=R[(s,c,k)]
            if isinstance(w,str): print(s,c,k,w[:60]); continue
            c0=known.sky2unit(*[np.array([v]) for v in w.all_pix2world([[1024,1024]],0)[0]])[:,0]; near=c0@q[0]>np.cos(np.radians(9)); 
            if not near.any(): continue
            xy=w.all_world2pix(np.c_[ra[near],de[near]],0,quiet=True); n=((xy>0)&(xy<2048)).all(1).sum()/len(ra); 
            if n>0: o[(c,k)]=round(float(n),3)
    print(s,Time(m,format='jd').iso[:10],'on silicon',o,'r %.2f delta %.2f'%(np.median(q[2]),np.median(q[1])),flush=True)
