"""Write a cleaned region (or a shifted control sky of it) in session A's folder format, so that A's pairs.py, link.py and
growlinks.py run on exactly the detections my linker saw. usage: export_a.py clean.npz workdir outdir [shiftseed]"""
import sys,os,numpy as np
from controls import shifted
d=dict(np.load(sys.argv[1])); W=os.path.abspath(sys.argv[2]); O=sys.argv[3]
if len(sys.argv)>4: d=shifted(d,int(sys.argv[4]))
os.makedirs(O+'/red',exist_ok=True)
for f in ('gaia_eph.npy','planets.npy','obmt_tcb.npy'):
    if not os.path.exists(f'{O}/{f}'): os.symlink(f'{W}/{f}',f'{O}/{f}')
rev=((d['tid']>>17)*204800)//21600_000_000_000; k=(rev//4)*4
for r in np.unique(k):
    m=k==r; np.savez(f'{O}/red/rev{r:05d}.npz',tid=d['tid'][m],ra=(d['ra'][m]%360).astype(np.float32),dec=d['dec'][m].astype(np.float32),g=d['g'][m])
print('folders',len(np.unique(k)),'rows',len(k))
