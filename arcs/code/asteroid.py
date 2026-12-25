"""Time check: known asteroids on the same chip, JPL sb_ident (its quick first pass; the exact second pass does not answer) for the names, Horizons for the place at mid-exposure; miss along and across the motion, and the time error it means. usage: asteroid.py W ID [ID ...]"""
import os, sys, json, re; W = sys.argv[1]; os.environ['W'] = W; import numpy as np, urllib.request, urllib.parse, time, m1; from astropy.time import Time
V = json.load(open(W + 'view.json')); m1.VIEW = V; m1.BOK = {k: v['id'] for k, v in V.items() if not v.get('cfht')}; out = {}
def js(u, t=100):
    for k in range(3):
        try: return urllib.request.urlopen(u, timeout=t).read().decode()
        except Exception as e: err = e; print('   try', k, repr(e)[:90], flush=True); time.sleep(10)
    return None
for i in sys.argv[2:]:
    f = m1.prepare(i); S = f['st']; f['t'] = t = m1.tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], *np.median(S[:, :2], 0)); ny, nx = f['data'].shape; ra, de = map(float, f['wcs'].all_pix2world(nx / 2, ny / 2, 0)); d = abs(de); T = f['mid'].isot[:19].replace('T', '_')
    u = 'https://ssd-api.jpl.nasa.gov/sb_ident.api?' + urllib.parse.urlencode({'mpc-code': V[i]['stn'], 'obs-time': T, 'fov-ra-center': '%02d-%02d-%02d' % (ra//15, ra/15*60 % 60, ra/15*3600 % 60), 'fov-dec-center': ('M' if de < 0 else '') + '%02d-%02d-%02d' % (d, d*60 % 60, d*3600 % 60), 'fov-ra-hwidth': .16, 'fov-dec-hwidth': .16, 'two-pass': 'false', 'mag-required': 'true', 'vmag-lim': 21.8}); r = js(u); R = []
    names = [x[0] for x in sorted(json.loads(r).get('data_first_pass', []), key=lambda x: float(x[5])) if float(x[5]) < 9000 and x[6].strip().replace('.', '').isdigit() and float(x[6]) < 21.3][:60] if r else None; print(i, T, 'within 2.5 deg by the rough list:', names and len(names), flush=True)
    for n in names or []:
        g = re.match(r'\s*(\d+)\s', n); c = f"'{g[1]};'" if g else f"'DES={n.strip().strip('()')};'"; time.sleep(.5)
        h = js('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(dict(format='text', COMMAND=c, OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER=f"'{V[i]['stn']}'", TLIST=f"'{f['mid'].jd:.8f}' '{f['mid'].jd + 1/48:.8f}'", QUANTITIES="'1,9,36'", ANG_FORMAT='DEG', EXTRA_PREC='YES', CSV_FORMAT='YES')), 60)
        try: L = [l.split(',') for l in h[h.index('$$SOE') + 5:h.index('$$EOE')].strip().splitlines()]; a = [float(L[k][j]) for k in (0, 1) for j in (3, 4)]
        except Exception: print('   no place for', n, c); continue
        X, Y = m1.tan(a[0], a[1], f['r0'], f['d0']); x, y = [q[0] for q in m1.invert(t, X, Y, *np.median(S[:, :2], 0))]
        if not (20 < x < nx - 20 and 20 < y < ny - 20): continue
        v = np.array([(a[2] - a[0]) * np.cos(np.radians(a[1])), a[3] - a[1]]) * 3600 / 1800; rad = max(1.5 * f['fwhm'], 4); b = max(((m1.forced(f, f['psf'], x + p, y + q, rad), x + p, y + q) for p in np.arange(-6, 6.1, 1) for q in np.arange(-6, 6.1, 1)), key=lambda z: z[0] if np.isfinite(z[0]) else -9e9); q = m1.fitstar(f, f['psf'], b[1], b[2], rad)
        if q is None: continue
        A, B = m1.apply(t, q['x'], q['y']); m = np.array([A[0] - X, B[0] - Y]); sp = np.hypot(*v); sd = m1.scatter(np.array([m1.forced(f, f['psf'], p, r_, rad) for p, r_ in m1.blanks(f, x, y, 80)]))[0]; e = dict(name=n, V=L[0][5].strip(), sn=round(float(q['flux'] / sd), 1), along=round(float(m @ v / sp), 3), across=round(float((m[0] * v[1] - m[1] * v[0]) / sp), 3), speed_arcsec_per_s=round(float(sp), 5), trail_arcsec=round(float(sp * f['exp']), 2), time_error_s=round(float(m @ v / sp**2), 1), orbit_err_3sigma=[L[0][-3].strip(), L[0][-2].strip()]); R.append(e); print('  ', e, flush=True)
    out[i] = dict(mid=f['mid'].isot, names=names, measured=R)
    F = W + 'out/asteroids.json'; o = json.load(open(F)) if os.path.exists(F) else {}; o.update(out); json.dump(o, open(F, 'w'), indent=0)
