"""Session F, T3: NSC DR2 objects within RAD deg of each branch place, per NSC exposure night. A mover is an object whose
detections all lie in one night (deltamjd < 0.3 d) at the date of the exposure. Saves W/nsc_PEAK.json. nsc3.py PEAK"""
import sys, json, pickle, numpy as np, t8
from tap import q
pk = sys.argv[1]; S, P, rows = pickle.load(open(t8.W + f'pred_{pk}.pkl', 'rb')); RAD = 0.1; out = {}
for r in rows:
    if r.get('source') == 'ssois': continue
    key = r['branch'] + '|' + r['exposure'][:10]            # one query per branch and night
    if key in out: continue
    m = q(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,nphot,ndetg,ndetr,ndeti,ndetz,ndetvr,gmag,rmag,imag,zmag,vrmag,gerr,rerr,ierr,zerr,vrerr,fwhm,class_star,flags,asemi,bsemi FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{r['ra']},{r['dec']},{RAD})")
    out[key] = dict(ra=r['ra'], dec=r['dec'], mjd=r['mjd_mid'], objects=m); night = [x for x in m if abs(float(x['mjd']) - r['mjd_mid']) < 0.3 and float(x['deltamjd']) < 0.3]
    print(key, len(m), 'objects;', len(night), 'seen only in this night', flush=True); json.dump(out, open(t8.W + f'nsc_{pk}.json', 'w'))
