"""Archive DECam exposures (Data Lab cutout service, headers only): which chip holds P4 at mid-exposure? -> S/q/hold4.json"""
import json, sys, dlraw, lists4 as l; from concurrent.futures import ThreadPoolExecutor
d = json.load(open(l.S + '/q/l4_cadc.json')); R = {}
for q in d:
    if q['collection'] == 'NOAO' and q['instrument_name'] == 'decam' and '_ooi_' in q['observationID']: R[q['observationID'][:17]] = (q['observationID'], float(q['time_bounds_lower']))
def f(x):
    ref, t = x; a, e = l.places([t + 2400000.5 + .0008], 'W84'); o, h = dlraw.chip(ref, float(a[0]), float(e[0]), 0)
    if h is None: return dict(ref=ref, error='no header')
    from astropy.time import Time
    m = Time(h['MJD-OBS'], format='mjd').mjd if 'MJD-OBS' in h else Time(h['DATE-OBS']).mjd
    return dict(ref=ref, mjd=m, exp=h.get('EXPTIME'), band=str(h.get('FILTER'))[:1], chips=o, off=round(float(((h['CRVAL1'] - a[0])**2 + (h['CRVAL2'] - e[0])**2)**.5), 2), ra=float(a[0]), dec=float(e[0]), propid=h.get('PROPID'), depth=h.get('MAGZERO'), seeing=h.get('FWHM'))
with ThreadPoolExecutor(4) as p: O = list(p.map(f, R.values()))
json.dump(O, open(l.S + '/q/hold4.json', 'w'), indent=0)
for o in O: print({k: v for k, v in o.items() if k not in ('ra', 'dec')})
