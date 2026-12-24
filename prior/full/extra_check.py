from morphology import *
from scipy.ndimage import gaussian_filter
def process(r,sec):
 p=Path('extra')/(r['x']+'_'+r['y']+'.npz')
 if not p.exists():return None
 dest,t,w,q=setup(sec);_,tt,_,_=setup(str(sec)+'_h')
 z=np.load(p);tm=z['time'].astype(float)
 use=(z['quality']==0)&np.isfinite(tm)&(np.min(abs(tm[:,None]-np.r_[t,tt]),axis=1)>.009)
 tm=tm[use];f=z['flux'][use].astype('f')
 x,y=int(r['x']),int(r['y'])
 v,d=geo(w,x//256*256,y//256*256,t)
 ix=next(int(a['idx']) for a in csv.DictReader(open(dest/'repeat.csv')) if (a['x'],a['y'],a['mode'])==(r['x'],r['y'],r['mode']))
 xy=z['center']+CubicSpline(t,d[ix])(tm)*(1 if r['mode']=='pro' else -1)
 # Spatial filter, then temporal modes from pixels away from trajectory, excluding trial-tube flux in per-pixel regressions by clipping.
 n,h,l=f.shape
 y,x=np.indices((h,l))
 outside=np.min((x[None]-xy[:,0,None,None])**2+(y[None]-xy[:,1,None,None])**2,axis=0)>16
 f-=np.nanmedian(f,axis=0)
 f=np.nan_to_num(f)
 f=gaussian_filter(f,(0,.75,.75))-gaussian_filter(f,(0,3,3))
 f-=np.median(f,axis=2,keepdims=True)
 scale=np.median(abs(f),axis=0)*1.4826
 f/=np.maximum(scale,np.median(scale)*.55)
 a=np.clip(f[:,outside],-4,4)
 u=np.linalg.eigh(a@a.T)[1][:,-10:]
 g=f.reshape(n,-1)
 g-=u@(u.T@np.clip(g,-6,6))
 g-=np.median(g,axis=0)
 g/=np.maximum(np.median(abs(g),axis=0)*1.4826,.3)
 g=np.clip(g.reshape(n,h,l),-5,5)
 g[:,scale<.01]=np.nan
 # Per-time-group aperture stack with spatial comparison tracks.
 def stat(a,b):
  offsets=np.arange(-8,9)
  X,Y=np.rint(b).astype(int).T
  ix=X[:,None,None]+offsets[None,None,:];iy=Y[:,None,None]+offsets[None,:,None]
  A=a[np.arange(len(a))[:,None,None],iy.clip(0,h-1),ix.clip(0,l-1)]
  A[(ix<2)|(ix>=l-2)|(iy<2)|(iy>=h-2)]=np.nan
  N=np.isfinite(A).sum(axis=0);S=np.nansum(A,axis=0)/np.sqrt(N.clip(1))
  S[N<.4*len(A)]=np.nan
  YY,XX=np.mgrid[-8:9,-8:9]
  off=S[XX**2+YY**2>=16]
  S=(S-np.nanmedian(off))/max(.5,1.4826*np.nanmedian(abs(off-np.nanmedian(off))))
  return S
 s=stat(g,xy)
 parts=[stat(g[j],xy[j]) for j in np.array_split(np.arange(n),4)]
 np.save(p.with_suffix('.stamp.npy'),np.array([s]+parts))
 def number(a):return round(float(a),2) if np.isfinite(a) else None
 return dict(sector=sec,x=r['x'],y=r['y'],mode=r['mode'],n=n,z=number(s[8,8]),sub=[number(a[8,8]) for a in parts],sky=[float(r['ra']),float(r['dec'])])
if __name__=='__main__':
 rows=[]
 for sec in [23,19]:
  for r in json.load(open(f's{sec}/morph.json')):
   if r['quarters']!=4 or not r['both']:continue
   result=process(r,sec)
   if result:rows.append(result);print(result['mode'],result['x'],result['z'],result['sub'],flush=True)
 Path('extra/results.json').write_text(json.dumps(rows,indent=1))

