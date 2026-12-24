from env import *
# separate method: per-pixel running median in time on raw bins, no PCA, no matched filter code of the survey
import subprocess
from scipy.ndimage import map_coordinates
d=Path('/dev/shm/s11/raw'); m=json.load(open(d/'meta.json')); idx=np.array([b['bin'] for b in m['bins']]); t=np.array([b['btjd'] for b in m['bins']]); nz=np.array([b['noise'] for b in m['bins']]); bg=np.array([b['bg'] for b in m['bins']]); cube=np.load(d/'cube.npy',mmap_mode='r')
h,S=pickle.load(open(SC/'orbit.pkl','rb')); F=stack.Field(D,'fast'); M=orbit.Model(F,h['x'],h['y']); P=M.path(S['chain'][S['chain_z'].argmax()][None])[0]; px=np.interp(t,F.t,P[:,0]); py=np.interp(t,F.t,P[:,1])
x0,x1,y0,y1=760,1190,1780,1875; A=np.array(cube[:,y0:y1,x0:x1],'f4')[idx]; R=np.full(A.shape,np.nan,'f4')
for i in range(len(t)):
    k=np.where((np.abs(t-t[i])>.25)&(np.abs(t-t[i])<1.5))[0]            # object is 3 px away after 0.25 d
    if len(k)>=20: R[i]=A[i]-np.median(A[k],0)
sg=1.48*np.nanmedian(np.abs(R),0); q=np.arange(-7,8.); GX,GY=np.meshgrid(q,q)
def stackit(sel,ox=0,oy=0,sign=1):
    n=0;w=0
    for i in np.where(sel)[0]:
        if not np.isfinite(R[i,5,5]): continue
        X=px[i]+ox-x0+GX; Y=py[i]+oy-y0+GY; v=map_coordinates(np.clip(R[i],-5*sg,5*sg)/sg**2,[Y,X],order=1,cval=0); u=map_coordinates(1/sg**2,[Y,X],order=1,cval=0); s=1/max(nz[i],np.median(nz))**2; n=n+v*s; w=w+u*s
    I=n/w; r=np.hypot(GX,GY); return I,I[r<1.6].mean()
sets=dict(all=np.isfinite(t),orbit1=t<1610.3,orbit2=t>1610.3,quiet=bg<20)
for k in range(5): a=np.quantile(t,[k/5,(k+1)/5]); sets[f'{a[0]:.1f}-{a[1]:.1f}']=(t>=a[0])&(t<a[1]+1e-9)
rng=np.random.default_rng(3); OF=[(x,y) for x,y in np.c_[rng.uniform(-30,30,400),rng.uniform(-22,24,400)] if np.hypot(x,y)>7][:150]; res={}
for n,s in sets.items():
    I,c=stackit(s); o=np.array([stackit(s,*z)[1] for z in OF[:150 if n in('all','orbit1','orbit2','quiet') else 60]]); print(n,'bins',s.sum(),'centre',round(float(c),3),'shifted sd',round(float(o.std()),3),'S/N',round(float((c-np.median(o))/(1.48*np.median(np.abs(o-np.median(o))))),1),'highest shifted',round(float((o.max()-np.median(o))/(1.48*np.median(np.abs(o-np.median(o))))),1),flush=True); res[n]=I
np.savez(SC/'raw.npz',**res)
