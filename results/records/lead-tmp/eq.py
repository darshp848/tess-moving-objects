import sys,json,re,numpy as np,shutil,os;sys.path.insert(0,'.')
from search import load
from datetime import datetime
from pathlib import Path
keys=load.frames(19,1,4);T=np.array([datetime.strptime(re.search(r'tess(\d{13})-',k)[1],'%Y%j%H%M%S').timestamp()/86400 for k in keys]);g=np.floor((T-T[0])*24+.25).astype(int);bins=[np.where(g==q)[0] for q in np.unique(g)]
d=Path('data/eqtest');d.mkdir(exist_ok=True);shutil.copy('data/s0019_1_4/ref.npy',d)
np.lib.format.open_memmap(d/'cube.tmp.npy',mode='w+',dtype='f2',shape=(len(bins),2048,2048)).flush()
r=load.chunk(str(d),[(b,[keys[j] for j in bins[b]]) for b in (5,100,301,302,570)])
A=np.load('data/s0019_1_4/cube.npy',mmap_mode='r');B=np.load(d/'cube.tmp.npy',mmap_mode='r');M={o['bin']:o for o in json.load(open('data/s0019_1_4/meta.json'))['bins']}
for b,o,k in r: print(b,k,np.abs(np.asarray(A[b],'f4')-np.asarray(B[b],'f4')).max(),o==M.get(b),o['btjd'] if o else None)
shutil.rmtree(d)
