"""CFHT MegaCam cutouts (public, CADC) for object places or a fixed sky place; adds them to $W/view.json for m1.py.
usage: cfht_get.py OBJ|CTRL:RA:DEC id ..."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pred, prep; from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
W = os.environ['W']; o, ids = sys.argv[1], sys.argv[2:]; ctrl = o.startswith('CTRL'); vf = W+'view.json'
rows = {q['productID']: q for f in ('at2005.json', 'near.json') if os.path.exists(W+f) for q in json.load(open(W+f))}
import w2list
for k in ids:
    if k not in rows and not ctrl: rows.update({q['productID']: q for q in w2list.q(w2list.C+f" and o.observationID='{k[:-1]}'")})
View = json.load(open(vf)) if os.path.exists(vf) else {}
if ctrl: P = {k: (float(o.split(':')[1]), float(o.split(':')[2]), None, None) for k in ids}
else:
    s, f = pred.fit(o); P = {}
    for k in ids:
        q = rows[k]; a = Time(float(q['time_bounds_lower'])+float(q['time_exposure'])/172800, format='mjd').isot; ra, de, C = pred.at(s, f, [a], ['T14']); P[k] = (float(ra[0]), float(de[0]), C[0], a)
def dl(k):
    p = W+f'img/{k}.fits'
    if not os.path.exists(p):
        b = prep.get(f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{k}.fits.fz&CIRCLE={P[k][0]:.5f}%20{P[k][1]:.5f}%200.05")
        if isinstance(b, str): return k, b
        open(p, 'wb').write(b)
    return k, 'ok'
with ThreadPoolExecutor(3) as ex: st = dict(ex.map(dl, ids))
for k in ids:
    if st[k] != 'ok': print(k, st[k]); continue
    try: h = fits.open(W+f'img/{k}.fits'); h0 = h[0].header
    except Exception as e: print(k, repr(e)); continue
    ra, de, C, mid = P[k]; best = None
    if mid:      # exact time from the header, then the place again
        a = Time(h0['SHUTOPEN'])if isinstance(h0.get('SHUTOPEN'), str) else Time(h0['DATE-OBS'].strip()+'T'+h0['UTC-OBS'].strip().zfill(11))
        mid = (a+float(h0['EXPTIME'])/172800).isot; x = pred.at(s, f, [mid], ['T14']); ra, de, C = float(x[0][0]), float(x[1][0]), x[2][0]
    info = []
    for x in h[1:]:
        if x.data is None: continue
        ny, nx = x.data.shape; a, b = map(float, WCS(x.header).all_world2pix(ra, de, 0)); e = min(a, nx-a, b, ny-b); info.append((x.name, (nx, ny), round(a), round(b)))
        if best is None or e > best[0]: best = (e, x.name)
    v = dict(id=k, field='W2' if ctrl or o == 'A32' else k, cfht=True, chip=best[1], stn='T14', band=str(h0.get('FILTER'))[:1], sat=30000, scale=.186, airmass=h0.get('AIRMASS'), mid=mid, ra=ra, dec=de)
    if not ctrl: w = np.sqrt(np.linalg.eigvalsh(C)); v.update(target=o, err=[float(w[1]), float(w[0])])
    View[k] = v; hh = h[best[1]].header
    print(k, info, 'use', best, {a: h0.get(a, hh.get(a)) for a in ('DATE-OBS', 'UTC-OBS', 'EXPTIME', 'EXPMEAS', 'SHUTOPEN', 'SHUTCLOS', 'MJD-OBS', 'FILTER', 'RUNID', 'GAIN', 'SATURATE')}, 'place %.6f %.6f' % (ra, de), v.get('err'), flush=True)
    prep.cats(v['field'], 134.868 if v['field'] == 'W2' else ra, -3.82 if v['field'] == 'W2' else de)
json.dump(View, open(vf, 'w'), indent=0)
