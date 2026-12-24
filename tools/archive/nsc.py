"""NOIRLab Source Catalog DR2 exposure list (DECam, Mosaic-3, 90Prime) along the path: keeps exposures whose centre is within the field radius of the object at that time."""
import sys, json, csv, numpy as np, eph, dl
nm, of, boxes, out = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), sys.argv[4]; o = json.load(open(of)); o = o.get(nm, o); rows = []
for r0, r1, d0, d1 in boxes: rows += dl.q(f'SELECT instrument,exposure,ra,dec,mjd,filter,exptime,fwhm,depth95,depth10sig,nchips,rarms FROM nsc_dr2.exposure WHERE ra BETWEEN {r0} AND {r1} AND dec BETWEEN {d0} AND {d1}', 85, 1)
print(nm, 'exposures in the boxes', len(rows)); J = np.array([float(x['mjd']) + 2400000.5 for x in rows]); f = eph.integrate([o['state']], o['epoch'], J.min(), J.max()); ra, de = (v[0] for v in eph.sky(f, J)); keep = []
for x, a, d in zip(rows, ra, de):
    dx = (float(x['ra']) - a + 180) % 360 - 180; dx *= np.cos(np.radians(d)); dy = float(x['dec']) - d; R = {'c4d': 1.12, 'k4m': .42, 'ksb': .75}.get(x['instrument'], 1.2)
    if np.hypot(dx, dy) < R: keep.append({**x, 'pra': a, 'pdec': d, 'dx': dx, 'dy': dy})
keep.sort(key=lambda x: float(x['mjd'])); json.dump(keep, open(out, 'w'))
for x in keep: print(x['instrument'], x['exposure'], x['filter'], x['exptime'], 'mjd', x['mjd'][:11], 'depth95', x['depth95'][:5], '10sig', x['depth10sig'][:5], f"off {x['dx']:+.2f} {x['dy']:+.2f}", f"{x['pra']:.4f} {x['pdec']:.4f}")
