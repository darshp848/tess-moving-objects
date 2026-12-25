"""Catalogued single detections (NSC DR2, table meas) at the exact place of an object in every exposure that may hold it. usage: nscmeas.py OBJ [--new]"""
import sys, json, csv, io, numpy as np, pred; from datalab import q; from concurrent.futures import ThreadPoolExecutor; from astropy.time import Time
o = sys.argv[1]; E = json.load(open(f'/tmp/w/q/nsc_{o}.json')); s, f = pred.fit(o, '--new' in sys.argv); mid = [Time(float(e['mjd']) + float(e['exptime']) / 172800, format='mjd').isot for e in E]; stn = [dict(c4d='W84', k4m='695', ksb='695')[e['instrument']] for e in E]; ra, de, C = pred.at(s, f, mid, stn)
def one(i):
    t = q(f"select exposure,ccdnum,filter,mjd,x,y,ra,raerr,dec,decerr,mag_auto,magerr_auto,mag_aper2,magerr_aper2,fwhm,class_star,flags from nsc_dr2.meas where 't'=q3c_radial_query(ra,dec,{ra[i]:.6f},{de[i]:.6f},0.0009) and mjd between {float(E[i]['mjd'])-.0005} and {float(E[i]['mjd'])+.0005}", 60, 2)
    if not t.startswith('exposure'): return dict(E[i], error=t[:80].replace('\n', ' '))
    L = [dict(r, miss=[round((float(r['ra']) - ra[i]) * np.cos(np.radians(de[i])) * 3600, 3), round((float(r['dec']) - de[i]) * 3600, 3)]) for r in csv.DictReader(io.StringIO(t))]; return dict(E[i], mid=mid[i], pra=float(ra[i]), pdec=float(de[i]), err=np.sqrt(np.linalg.eigvalsh(C[i])).tolist(), meas=L)
with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, range(len(E))))
json.dump(R, open(f'/tmp/w/q/nscmeas_{o}.json', 'w'), indent=0)
for r in sorted(R, key=lambda r: float(r['mjd'])): print(Time(float(r['mjd']), format='mjd').isot[:16], r['exposure'], r['filter'], r['exptime'], 'lim95', r['depth95'][:5], r.get('error') or [(m['ccdnum'], m['miss'], 'mag', m['mag_auto'][:5], m['magerr_auto'][:4], 'fw', m['fwhm'][:4], m['flags']) for m in r['meas']])
