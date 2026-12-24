import sys,io; sys.path[:0]=['/home/user/fu/tools/b']
import archives as A
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
J=[(r,k,x) for r,x in (('c4d_190111_024313',25),('c4d_190112_024202',25)) for k in ('ooi','ood')]
J+=[(r,k,x) for r in ('c4d_151231_051817','c4d_151231_051518','c4d_170221_020236','c4d_170221_020535') for k in ('ooi',) for x in (25,)]
def one(j):
    r,k,x=j; fn=Path(f'dec/{r}_{k}_{x}.fits')
    if fn.exists(): return j,'have'
    try: b=A.get('https://datalab.noirlab.edu/svc/cutout',dict(col='',siaRef=f'{r}_{k}_VR_v1.fits.fz',extn=x,POS='85.995,11.637',SIZE='0.32,0.17'),timeout=100).content; fn.write_bytes(b); return j,len(b)
    except Exception as e: return j,str(e)[:80]
with ThreadPoolExecutor(4) as p:
    for q in p.map(one,J): print(q,flush=True)
