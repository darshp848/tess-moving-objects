"""Independent check with worker D's own integrator: residuals at the ground positions, and TESS pixels by sector.
orbit_places.py NAME (s6 or s7)"""
import sys, json; sys.path[:0] = ['/home/user/tess-moving-objects/tools/d', '/home/user/run']
from known import *; from kernels import kick, drift, _drift_all; from search import known as LK
from astropy.coordinates import EarthLocation; from astropy.time import Time; import astropy.units as u
AU = 149597870.7; K = Known('/home/user/data'); P = K.spk; F = '/home/user/tess-moving-objects/results/followup/'
if sys.argv[1] == 's6':
    J = json.load(open(F+'s6_1_4_960_1072.json')); st = np.array(J['orbit']['best_barycentric_icrf']); ep = J['orbit']['epoch_jd_tdb']; G = [(m, r, d, s, dict(decam=(-70.8065, -30.169, 2207), bok=(-111.6, 31.963, 2070))[k]) for m, k, r, d, s in J['ground_positions_mjd_utc_mid']]; peak = (6, 1, 4)
else:
    J = json.load(open(F+'s7_1_3_1666_1977_orbit.json')); st = np.array(J['barycentric_icrf_state']); ep = J['epoch_jd_tdb']; G = [(p['mjd_utc_middle'], p['ra'], p['dec'], p['sigma_arcsec'], (-70.8065, -30.169, 2207)) for p in J['positions']]; peak = (7, 1, 3)
gm = K2/np.array([6023682.156, 408523.7187, 328900.56, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
sun = lambda j: P[0, 10].compute(j)/AU
def plan(j): return np.stack([P[0, k].compute(j)/AU for k in range(1, 9)])-sun(j)
def helio(j):
    y = st.copy(); y[:3] -= sun(ep); y[3:] -= (sun(ep+.05)-sun(ep-.05))/.1; n = max(1, int(abs(j-ep)/4)+1); h = (j-ep)/n; t = ep
    for _ in range(n): drift(y, h/2); kick(y, plan(t+h/2), gm, h); drift(y, h/2); t += h
    return y
def seen(j, ob): return observe(helio(j)[None], 0., sun(j), ob)[0]
for m, ra, de, s, site in G:
    t = Time(m, format='mjd', scale='utc'); j = t.tdb.jd; ob = (P[0, 3].compute(j)+P[3, 399].compute(j))/AU+EarthLocation.from_geodetic(site[0]*u.deg, site[1]*u.deg, site[2]*u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
    r, d = radec(seen(j, ob)[:3]); print(t.iso[:16], 'measured minus orbit "', round((ra-r)*np.cos(np.radians(d))*3600, 2), round((de-d)*3600, 2), 'sigma', s)
for sec in map(int, sys.argv[2].split(',')):
    try: f0 = LK.field(sec, 1, 1)
    except Exception as e: print(sec, 'no header'); continue
    t = (f0['t0']+f0['t1'])/2; a, b, c = [seen(x+2457000, K.obs(x+2457000)) for x in (t-1, t, t+1)]
    for q in [(c_, d_) for c_ in range(1, 5) for d_ in range(1, 5)]:
        try: w = LK.wcs_of(LK.field(sec, *q))
        except Exception: continue
        xy = [np.array(LK.sky2pix(w, *[np.atleast_1d(v) for v in radec(o[:3])])).ravel() for o in (a, b, c)]
        if ((xy[1] > -60) & (xy[1] < 2108)).all(): print('S', sec, q, 'BTJD', round(t, 2), 'x y', xy[1].round(1), 'px/day', ((xy[2]-xy[0])/2).round(2), 'r', round(b[4], 2))
