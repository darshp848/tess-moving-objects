from env import *
import time
meta=json.load(open(D/'meta.json')); bins=clean.groups(meta,1); T=len(bins); t0=time.time()
for n in ('N_fast.npy','D_fast.npy'): np.lib.format.open_memmap(D/n,mode='w+',dtype='i1',shape=(T,2048,2048))
np.lib.format.open_memmap(D/'norm_fast.npy',mode='w+',dtype='f4',shape=(16,16))
clean.work((str(D),1792,'fast','',bins,'cube.npy')); print(time.time()-t0,flush=True)
b=meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins],open(D/'t_fast.json','w'))
F=stack.Field(D,'fast'); T_=F.tile(768,1792); h=HIT
Q=T_.path(h['delta'],h['va'],h['vb'])
# noise unit: the same path shape at random places inside the cleaned rows
r=np.random.default_rng(1); ox=r.uniform(300,1700,9000); oy=r.uniform(1820,1862,9000); k=(np.hypot(ox-h['x'],oy-h['y'])>12)&(np.abs(ox-1038)>30); ox,oy=ox[k],oy[k]
a,b_,z=stack.score(F,Q[None,:,0]+ox[:,None],Q[None,:,1]+oy[:,None]); w=b_.sum(1); dm=.25*np.percentile(w,90); g=w>dm; m=float(np.median(z[g])); sd=1.4826*np.median(abs(z[g]-m))
a,b_,s=stack.score(F,Q[None,:,0]+h['x'],Q[None,:,1]+h['y']); print('noise mean',m,'sd',sd,'z at hit',(s-m)/sd,'raw',s,'published 27.0',Q[[0,-1]]+[h['x'],h['y']],h['ends'])
json.dump({'768_1792':dict(mean=m,sd=[sd]*5,dmin=dm,hits=[h])},open(D/'peaks_fast_fwd.json','w'))
