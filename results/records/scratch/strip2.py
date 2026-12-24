import sys,json,time,shutil,os,numpy as np; sys.path.insert(0,'/home/user/tess-moving-objects')
from search import clean,prf; from pathlib import Path
src,d,*rows=sys.argv[1:]; src=Path(src); d=Path(d); d.mkdir(exist_ok=True); shutil.copy(src/'meta.json',d/'meta.json')
if not (d/'cube.npy').exists(): os.symlink(src/'cube.npy',d/'cube.npy')
meta=json.load(open(d/'meta.json')); bins=clean.groups(meta,1); T=len(bins)
for n in 'ND': np.lib.format.open_memmap(d/f'{n}_fast.npy',mode='w+',dtype='i1',shape=(T,2048,2048))
np.lib.format.open_memmap(d/'norm_fast.npy',mode='w+',dtype='f4',shape=(16,16)); prf.raw(meta['sector'],meta['cam'],meta['ccd']); t=time.time()
for y in map(int,rows): clean.work((str(d),y,'fast','',bins,'cube.npy')); print(y,time.time()-t,flush=True)
b=meta['bins']; json.dump([float(np.mean([b[i]['btjd'] for i in g])) for g in bins],open(d/'t_fast.json','w'))
