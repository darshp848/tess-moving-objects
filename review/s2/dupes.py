"""Which sectors hold two files for one frame time? Listing only (camera 1 CCD 3 as sample, plus CCD 1)."""
import sys,re,numpy as np
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2'); from strip import ls
def one(a):
    s,ccd=a
    days=[d for y in ls(f'tess/public/ffi/s{s:04}/','/') for d in ls(y,'/')]
    keys=sorted(k for d in days for k in ls(f'{d}1-{ccd}/') if k.endswith('ffic.fits'))
    T=np.array([datetime.strptime(re.search(r'tess(\d{13})-',k)[1],'%Y%j%H%M%S').timestamp() for k in keys]); d=np.diff(T)
    return s,ccd,len(keys),int((d<30).sum()),(float(np.median(d)) if len(d) else 0)
with ThreadPoolExecutor(6) as p:
    for s,ccd,n,dup,cad in p.map(one,[(s,c) for s in range(1,40) for c in (3,)]):
        print(f'sector {s:2d} cam 1 ccd {ccd}: {n} files, cadence {cad:.0f} s, pairs closer than 30 s: {dup}',flush=True)
