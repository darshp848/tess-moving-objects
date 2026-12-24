"""Checks of single peaks from the files: segments, time on chip, sky track, MPC/comet cross-match along the whole track, crossing dose,
bright asteroids, planets.   TESS_KNOWN_CACHE=... python review/reversed/twopeaks.py FIELD X Y [FIELD X Y ...]   -> twopeaks.json"""
import sys, json, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import asteroids as A
from peakrows import tau
from search import known as K
from astropy.coordinates import SkyCoord, get_body
from astropy.time import Time
import astropy.units as u
PK = json.load(open('/home/user/work-r/reversed/peaks_all.json')); a = sys.argv[1:]; out = []
for i in range(0, len(a), 3):
    f, x, y = a[i], float(a[i + 1]), float(a[i + 2]); sec, cam, ccd = int(f[1:5]), int(f[6]), int(f[8])
    p = [q for q in PK if q['field'] == f and q['mode'] == 'fast' and q['dir'] == 'fwd' and abs(q['x'] - x) < 2 and abs(q['y'] - y) < 2][0]
    O = A.objects(sec, cam, ccd); t, X, Y = O['t'], O['X'], O['Y']; dt = t[1] - t[0]; ob = O['obj']; w = K.wcs_of(O['fd']); q = A.peak_path(p, t, t[0], t[-1])
    on = (q[:, 0] >= 0) & (q[:, 0] < 2048) & (q[:, 1] >= 0) & (q[:, 1] < 2048)
    r = dict(field=f, x=p['x'], y=p['y'], z=p['z'], z_before_local=p.get('z0loc'), vx=p['vx'], vy=p['vy'], speed=float(np.hypot(p['vx'], p['vy'])), delta=p['delta'], tref=p['tref'], seg=p['seg'], segd=p['segd'], ends=p['ends'], half=p['half'], chi=p['chi'], vet=p.get('vet'),
             on_chip_fraction=float(on.mean()), on_chip_btjd=[float(t[on][0]), float(t[on][-1])], sector_btjd=[float(t[0]), float(t[-1])])
    tt = [t[on][0], p['tref'], t[on][-1]]; qq = A.peak_path(p, np.array(tt), t[0], t[-1]); s = w.all_pix2world(qq, 0)
    r['sky'] = [dict(btjd=float(b), utc=Time(b + 2457000, format='jd', scale='tdb').utc.iso[:19], ra=float(c[0]), dec=float(c[1]), x=float(g[0]), y=float(g[1])) for b, c, g in zip(tt, s, qq)]
    # every catalogued object: distance to the peak path over the time both are on the chip
    L = []
    for o in ob:
        j = o['j']; d = np.hypot(X[:, j] - q[:, 0], Y[:, j] - q[:, 1]); g = np.isfinite(d) & on
        if g.sum() < 3 or np.nanmin(d[g]) > 60: continue
        k = np.nanargmin(np.where(g, d, np.nan)); L.append(dict(name=o['name'], V=round(o['V'], 2), r=round(o['r'], 2), rate=round(o['rate'], 1), a=round(o['a'], 2), min_px=round(float(np.nanmin(d[g])), 1), median_px=round(float(np.nanmedian(d[g])), 1), days_within_5px=float((d[g] < 5).sum() * dt), t_closest=round(float(t[k]), 2)))
    r['nearest_by_median'] = sorted(L, key=lambda z: z['median_px'])[:5]; r['longest_within_5px'] = sorted(L, key=lambda z: -z['days_within_5px'])[:5]
    r['slow_objects_in_field'] = sorted([dict(name=o['name'], V=round(o['V'], 2), rate=round(o['rate'], 1), r=round(o['r'], 2), frac=round(o['frac'], 2)) for o in ob if o['rate'] < 22 and o['V'] < 23], key=lambda z: z['V'])[:15]
    j = np.array([o['j'] for o in ob]); V = np.array([o['V'] for o in ob]); rate = np.array([o['rate'] for o in ob]); fm = (V < 22.5) & ~((V < 19) & (rate > 20)); d = []
    for sh in (0, 100, -100, 200, -200):
        c, ta = tau(X[:, j[fm]], Y[:, j[fm]], q, sh, 1.5, dt); d.append(float((10 ** (-.4 * (V[fm][c] - 20.5)) * ta).sum()))
    r['dose'] = d[0]; r['dose_shifted'] = d[1:]
    br = V < 17; c, ta = tau(X[:, j[br]], Y[:, j[br]], q, 0, 6., dt); r['bright_within_6px'] = [dict(name=[ob[m] for m in np.where(br)[0]][ci]['name'], V=round(float(V[br][ci]), 1), days=round(float(tv), 3)) for ci, tv in zip(c, ta) if tv > .01]
    c0 = SkyCoord(s[1][0] * u.deg, s[1][1] * u.deg); tm = Time(p['tref'] + 2457000, format='jd', scale='tdb')
    r['planets_deg'] = {b: round(float(c0.separation(SkyCoord(get_body(b, tm).ra, get_body(b, tm).dec)).deg), 1) for b in ('moon', 'mars', 'jupiter', 'saturn', 'uranus', 'neptune')}
    e = c0.barycentrictrueecliptic; r['ecl'] = [round(float(e.lon.deg), 2), round(float(e.lat.deg), 2)]; r['known_py'] = p.get('known'); r['dtool'] = p.get('dtool')
    out.append(r); print(json.dumps(r, default=float)[:6000], flush=True)
json.dump(out, open(Path(__file__).resolve().parent / 'twopeaks.json', 'w'), default=float, indent=1)
