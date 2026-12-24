"""NSC DR2 objects near each predicted place. A mover leaves an object with one detection (ndet = 1) whose mjd is that exposure."""
import os, pickle, sys, numpy as np
from nsc import q
D = '/root/work/fu13/'; seen = set()
for l in open(D + 'pred.txt'):
    f = l.split(); k, im, ra, de = f[0], f[1], float(f[5]), float(f[7]); o = f'{D}obj_{k}_{im}.pkl'
    if os.path.exists(o) or (k, im[:12]) in seen: continue
    seen.add((k, im[:12]))
    try: m = q(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,nphot,ndetg,ndetr,ndeti,ndetz,ndetvr,gmag,rmag,imag,zmag,vrmag,gerr,rerr,ierr,zerr,vrerr,fwhm,class_star,flags,asemi,bsemi FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},0.14)", tries=5)
    except Exception as e: print(k, im, 'failed', str(e)[:200], flush=True); continue
    pickle.dump(m, open(o, 'wb')); print(k, im, 'objects', len(m), 'one detection', sum(int(x['ndet']) == 1 for x in m), 'of them in this exposure', sum(int(x['ndet']) == 1 and abs(float(x['mjd']) - float(f[2])) < .002 for x in m), flush=True)
