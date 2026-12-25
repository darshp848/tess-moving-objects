"""CFHT MegaCam cutouts of A13 (CADC, public), places from the known positions, entries for m1.py in $W/view.json.
usage: cfht.py ID ...            place = A13 at mid-exposure
       cfht.py CTRL:RA:DEC ID .. place = a fixed sky place (frames that serve as other nights); id gets the ending 'c'"""
import sys, os, json, time, urllib.request, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pred, prep
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
W = os.environ['W']; a = sys.argv[1:]; ctrl = a[0].startswith('CTRL') and a.pop(0)
rows = {r['name']: r for r in json.load(open('/tmp/w/q/hold_A13.json')) if r['inst'] == 'MegaPrime'}
s, f = pred.fit('A13'); vf = W + 'view.json'; View = json.load(open(vf)) if os.path.exists(vf) else {}
def one(k):
    r = rows[k]; mid = (Time(r['utc']) + float(r['exp'])/2/86400).isot
    ra, de, C = pred.at(s, f, [mid], ['T14']); p = [float(ra[0]), float(de[0])]; n = k + 'p'
    if ctrl: p = [float(x) for x in ctrl.split(':')[1:3]]; n += 'c' + (ctrl.split(':') + [''])[3]
    o = f'{W}img/{n}.fits'; u = f"https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/{k}p.fits.fz&CIRCLE={p[0]:.5f}%20{p[1]:.5f}%200.05"
    for t in range(3):
        if os.path.exists(o): break
        try: b = urllib.request.urlopen(u, timeout=90).read(); open(o + '.part', 'wb').write(b); os.replace(o + '.part', o)
        except Exception as e: err = repr(e)[:150]; time.sleep(6 * 2**t)
    return (k, n, r, p, mid, None if os.path.exists(o) else err)
with ThreadPoolExecutor(3) as ex: L = list(ex.map(one, a))
for k, n, r, p, mid, err in L:
    if err: print(k, 'FAILED', err); continue
    try: h = fits.open(f'{W}img/{n}.fits')
    except Exception as e: print(k, repr(e), open(f'{W}img/{n}.fits', 'rb').read(200)); continue
    h0 = h[0].header; best = None
    for x in h:
        if x.data is None or x.data.ndim != 2: continue
        X, Y = WCS(x.header).all_world2pix(p[0], p[1], 0); ny, nx = x.shape; e = min(X, nx-X, Y, ny-Y)
        if best is None or e > best[0]: best = (float(e), x.name, float(X), float(Y), x.shape)
    if isinstance(h0.get('SHUTOPEN'), str): a1, b1 = Time(h0['SHUTOPEN']), Time(h0['SHUTCLOS']); mid = (a1+(b1-a1)/2).isot
    err = [0, 0]
    if not ctrl: ra, de, C = pred.at(s, f, [mid], ['T14']); p = [float(ra[0]), float(de[0])]; q = np.sqrt(np.linalg.eigvalsh(C[0])); err = [float(q[1]), float(q[0])]
    print(n, mid, r['band'], h0['EXPTIME'], h0['OBJECT'], 'place %.6f %.6f' % tuple(p), 'err', np.round(err, 3), 'best chip', best, [(x.name) for x in h[1:]], flush=True)
    c = WCS(h[best[1]].header).all_pix2world(best[4][1]/2, best[4][0]/2, 0); fld = '%.1f_%.1f' % (round(p[0]*5)/5, round(p[1]*5)/5); prep.W = W
    prep.cats(fld, round(p[0]*5)/5, round(p[1]*5)/5, .3)
    v = dict(id=n, field=fld, chip=best[1], stn='T14', band=r['band'][0] if r['band'][0] in 'ugriz' else 'Ca', cfht=True, scale=.186, sat=.6*60000, mid=mid, ra=p[0], dec=p[1], err=err)
    if not ctrl: v['target'] = 'A13'
    View[n] = v
json.dump(View, open(vf, 'w'), indent=0)
