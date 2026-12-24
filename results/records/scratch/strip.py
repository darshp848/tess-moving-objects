import sys,json,time,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import clean,prf; from pathlib import Path
d=Path(sys.argv[1]); meta=json.load(open(d/'meta.json')); bins=clean.groups(meta,1); T=len(bins)
for n in 'ND': np.lib.format.open_memmap(d/f'{n}_fast.npy',mode='w+',dtype='i1',shape=(T,2048,2048))
np.lib.format.open_memmap(d/'norm_fast.npy',mode='w+',dtype='f4',shape=(16,16)); prf.raw(19,1,2); t=time.time()
for y in (1280,): clean.work((str(d),y,'fast','',bins,'cube.npy')); print(y,time.time()-t,flush=True)
b=meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins],open(d/'t_fast.json','w'))
