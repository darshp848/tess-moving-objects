from gpu import *
from scipy.ndimage import gaussian_filter,uniform_filter
from concurrent.futures import ThreadPoolExecutor
def read(sec,hold=False):
 folder=Path('acquire')/('s'+str(sec))
 rows=json.loads((folder/('holdout.json' if hold else 'manifest.json')).read_text())['frames']
 rows=sorted(rows,key=lambda a:a['btjd'])
 assert len(rows)>=(50 if hold else 105) and len({u['btjd'] for u in rows})==len(rows)
 return folder,rows
def pre(sec,hold=False):
 dest=Path('s'+str(sec)+('_h' if hold else ''));dest.mkdir(exist_ok=True)
 folder,rows=read(sec,hold)
 n=len(rows)
 dt=np.array([u['btjd'] for u in rows])
 f=np.lib.format.open_memmap(dest/'hp.npy',mode='w+',shape=(n,2048,2048),dtype='f')
 def clean(k):
  a=np.load(folder/rows[k]['npy'])
  a[~np.isfinite(a)]=rows[k]['median']
  f[k]=gaussian_filter(a,.76)-uniform_filter(a,11)
 with ThreadPoolExecutor(3) as pool:
  for k,_ in enumerate(pool.map(clean,range(n))):
   if k%40==0:print('filtered',sec,k,flush=True)
 f.flush()
 def stats(A):
  center=cp.median(A,axis=0)
  sd=1.4826*cp.median(cp.abs(A-center),axis=0)
  return center,sd
 sub=cp.asarray(np.ascontiguousarray(f[:,::16,::16]))
 sc=cp.median(cp.abs(sub-cp.median(sub,axis=0)).reshape(n,-1),axis=1).get()*1.4826
 ok=(sc<2.7*np.median(sc))&(sc>.3*np.median(sc))
 keep=np.where(ok)[0]
 print('noise',np.percentile(sc,[0,50,99]),len(keep),flush=True)
 assert len(keep)>(45 if hold else 80)
 scale=cp.asarray(sc[ok])[:,None,None]
 t=dt[ok]
 of=np.lib.format.open_memmap(dest/'q.npy',mode='w+',shape=(len(t),2048,2048),dtype='i1')
 for i in range(0,2048,64):
  g=cp.asarray(f[keep,i:i+64,:])
  base=cp.median(g,axis=0)
  g=(g-base)/scale
  g-=cp.median(g,axis=2,keepdims=True)
  # Center on a running reference with a central gap. Robust clipped means.
  u=cp.clip(g,-3,3)
  c=cp.concatenate([cp.zeros_like(u[:1]),cp.cumsum(u,axis=0)],axis=0)
  a,b,d,e=[np.searchsorted(t,t+z) for z in [-3.1,-1.4,1.4,3.1]]
  ref=(c[b]-c[a]+c[e]-c[d])/cp.asarray(np.maximum(1,b-a+e-d).astype('f'))[:,None,None]
  g-=ref
  center,sd=stats(g)
  g=(g-center)/cp.maximum(sd,.62)
  value=cp.where((sd>4.5)|(sd<.12)|~cp.isfinite(g),-128,cp.rint(cp.clip(g,-5,5)*20))
  of[:,i:i+64]=value.astype('i1').get()
  del g,base,u,c,ref,center,sd,value
 of.flush()
 (dest/'frames.json').write_text(json.dumps([rows[k] for k in keep]))
 print('prepared',sec,of.shape,flush=True)
if __name__=='__main__':pre(int(sys.argv[1]),'hold' in sys.argv)


