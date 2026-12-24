"""Load a region, attach time and Gaia position, drop everything seen again at the same place
on another date. usage: prep.py regdir scanlawdir gaia_vec.txt out.npz"""
import sys,glob,time,numpy as np,numba as nb,pyarrow.parquet as pq
reg,sl,vec,out=sys.argv[1:5]; t0=time.time()
D=[np.load(f) for f in sorted(glob.glob(reg+'/*.npz')) if '.tmp.' not in f]
tid=np.concatenate([d['tid'] for d in D]);ra=np.concatenate([d['ra'] for d in D]).astype(float);dec=np.concatenate([d['dec'] for d in D]).astype(float)
g=np.concatenate([d['g'] for d in D]);v=np.concatenate([d['v'] for d in D]); print('rows',len(tid),'virtual',(v!=0).sum(),round(time.time()-t0),flush=True)
k=(v==0)&np.isfinite(ra); tid,ra,dec,g=tid[k],ra[k],dec[k],g[k]
# order in a zone/ra grid of 2 arcsec cells
C=2/3600.; REP=0.7/3600; DT=3*86400e9
@nb.njit(parallel=True)
def star(zone,key,ra,dec,ob,start,keys,nz,c,rep,dtm):
    n=len(ra); out=np.zeros(n,np.uint8)
    for i in nb.prange(n):
        cd=np.cos(np.radians(dec[i])); found=0
        for dz in (-1,0,1):
            z=zone[i]+dz
            if z<0 or z>=nz: continue
            lo,hi=start[z],start[z+1]
            a=lo+np.searchsorted(ra[lo:hi],ra[i]-rep/cd); 
            while a<hi and ra[a]<=ra[i]+rep/cd:
                if abs(ob[a]-ob[i])>dtm and ((ra[a]-ra[i])*cd)**2+(dec[a]-dec[i])**2<rep*rep: found=1; break
                a+=1
            if found: break
        out[i]=found
    return out
ra=(ra+180)%360-180   # box spans 0h; keep continuous
if ra.max()-ra.min()>300: ra%=360
z=np.floor((dec-dec.min())/C).astype(np.int64); o=np.lexsort((ra,z)); tid,ra,dec,g,z=tid[o],ra[o],dec[o],g[o],z[o]
nz=z.max()+1; start=np.searchsorted(z,np.arange(nz+1)); ob=(tid>>17)*204800
s=star(z,z,ra,dec,ob.astype(float),start,z,nz,C,REP,DT); print('repeat on another date',s.mean(),'left',(s==0).sum(),round(time.time()-t0),flush=True)
k=s==0; tid,ra,dec,g,ob=tid[k],ra[k],dec[k],g[k],ob[k]; o=np.argsort(tid); tid,ra,dec,g,ob=tid[o],ra[o],dec[o],g[o],ob[o]
X=[];Y=[]
for f in sorted(glob.glob(sl+'/rev*.parquet')):
    q=pq.read_table(f,columns=['obmt_time','jd_time']); X.append(q[0].to_numpy()[::30]);Y.append(q[1].to_numpy()[::30])
X=np.concatenate(X);Y=np.concatenate(Y); jd=np.interp(ob,X,Y)+2455197.5; jd-=1.550519768e-8*(jd-2443144.5)  # TCB to TDB
from scipy.interpolate import CubicSpline
L=open(vec).read(); L=L[L.index('$$SOE')+6:L.index('$$EOE')].strip().split('\n'); V=np.array([[float(x) for i,x in enumerate(l.split(',')) if i in (0,2,3,4)] for l in L])
obs=CubicSpline(V[:,0],V[:,1:])(jd); obsv=CubicSpline(V[:,0],V[:,1:])(jd,1)
np.savez(out,tid=tid,ra=ra,dec=dec,g=g,jd=jd,obs=obs,obsv=obsv); print('saved',len(tid),round(time.time()-t0))
