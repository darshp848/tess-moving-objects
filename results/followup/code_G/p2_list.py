"""Exposures of all telescopes along a fitted orbit (CADC SSOIS, by elements). p2_list.py fit.json MJD0 MJD1 out.json"""
import sys, json, csv, io, time, numpy as np, p2_lib as L, p2_orb as O
from astropy.time import Time
A = L.A
f = json.load(open(sys.argv[1])); y = np.array(f['state']); t0 = f['t0']; s = O.K[0, 10].compute_and_differentiate(t0); el = A.state_to_elements(y[:3] - s[0] / O.AU, y[3:] - s[1] / O.AU, t0 - 2400000.5); print(el)
a, b = float(sys.argv[2]), float(sys.argv[3]); R = {}
for m in np.arange(a, b, 400.):
    d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d'); q = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=d(m), epoch2=d(min(b, m + 400)), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
    try: t = A.get(A.SSOIS, q, timeout=120).text
    except Exception as e: print('SSOIS failed', m, str(e)[:80]); continue
    if not t.startswith('Image'): print('SSOIS', m, t[:100]); continue
    for x in csv.DictReader(io.StringIO(t), delimiter='\t'):
        T = x['Telescope/Instrument']
        if any(k in T for k in ('ZTF', 'WISE', 'LCO', 'TESS')): continue
        R.setdefault((T, x['Image'][:17] if 'DECam' in T else x['Image']), dict(tel=T, im=x['Image'][:17] if 'DECam' in T else x['Image'], mjd=float(x['MJD']), filt=x['Filter'], exp=float(x['Exptime'] or 0), ra=float(x['Object_RA']), dec=float(x['Object_Dec'])))
    time.sleep(1)
Ls = sorted(R.values(), key=lambda r: r['mjd']); json.dump(Ls, open(sys.argv[4], 'w')); print(len(Ls))
for r in Ls: print(r['tel'][:16], r['im'], '%.4f' % r['mjd'], Time(r['mjd'], format='mjd').iso[:10], r['filt'], r['exp'])
