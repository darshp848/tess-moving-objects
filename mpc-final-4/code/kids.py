"""KiDS DR5's own source list of the stack of 20 November 2018 (ESO archive, public): its source against the orbit from the file WITHOUT the VST night; how crowded that list is; the other nights.
  SPLITS=.. SPLITS_CACHE=.. python kids.py NOVST.psv FOLDER_OF_LISTS OUT.json"""
import sys, os, json, math, numpy as np; from astropy.io import fits
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import run_splits as R; S = R.S
P = R.read(sys.argv[1]); s = R.make(P); p, c0, cov = s.fit(); D = sys.argv[2]; O = dict(note='orbit without the VST night')
def at(utc):
    t = S.Obj([utc], ['X11'], [0.], [0.], [1.], [1.], t0=s.t0); u = S.model(p, s.F, s.o0, s.k0, t.jd, t.obs, S.PT, S.PP, S.MASS)[0]; return math.degrees(math.atan2(u[1], u[0])) % 360, math.degrees(math.asin(u[2]))
def cat(f): t = next(x for x in fits.open(f'{D}/{f}.fits') if hasattr(x, 'columns')); return t.data
def near(d, ra, de, r): x = (d['ALPHA_J2000'] - ra) * np.cos(np.radians(de)) * 3600; y = (d['DELTA_J2000'] - de) * 3600; k = np.where(np.hypot(x, y) < r)[0]; return sorted([dict(arcsec=float(np.hypot(x[j], y[j])), east=float(x[j]), north=float(y[j]), mag=float(d['MAG_AUTO'][j]), err=float(d['MAGERR_AUTO'][j]), fwhm_px=float(d['FWHM_IMAGE'][j]), flags=int(d['FLAGS'][j])) for j in k], key=lambda q: q['arcsec'])
N = cat('277'); mids = ['2018-11-20T01:56:31Z', '2018-11-20T02:01:16Z', '2018-11-20T02:06:00Z', '2018-11-20T02:10:44Z', '2018-11-20T02:15:28Z']
O['source_minus_orbit'] = {m[11:19]: near(N, *at(m), 3.) for m in mids}; ra, de = at(mids[2]); O['predicted_middle_of_stack'] = [ra, de]
O['other_lists_within_3_arcsec'] = {k: near(cat(f), ra, de, 3.) for k, f in (('i 17 April 2014', '276'), ('r September 2016', '272'), ('g September 2016', '268'))}
M = cat('276'); G = cat('272'); rng = np.random.default_rng(3); n = 20000; a = rng.uniform(ra - .3, ra + .3, n); d = rng.uniform(de - .3, de + .3, n)
from scipy.spatial import cKDTree
xy = lambda a, d: np.c_[(a - ra) * np.cos(np.radians(de)), d - de] * 3600
g = (N['FLAGS'] < 4) & (abs(N['MAG_AUTO'] - 22.35) < 1); X = xy(N['ALPHA_J2000'][g], N['DELTA_J2000'][g]); T14, T16 = cKDTree(xy(M['ALPHA_J2000'], M['DELTA_J2000'])), cKDTree(xy(G['ALPHA_J2000'], G['DELTA_J2000'])); al = (T14.query(X)[0] > 1) & (T16.query(X)[0] > 1); tr = cKDTree(X[al]); q = xy(a, d); O['moved_places'] = dict(n=n, radius_arcsec=.5, with_source_within_1_mag=int((cKDTree(X).query(q)[0] < .5).sum()), and_absent_in_2014_i_and_2016_r=int((tr.query(q)[0] < .5).sum()), sources_within_1_mag=int(g.sum()), of_them_absent_in_both=int(al.sum()))
# offset of the list against Gaia is not tested; the stars of the 2016 r list serve as a check
b = (N['MAG_AUTO'] < 20) & (N['CLASS_STAR'] > .9); B = xy(N['ALPHA_J2000'][b], N['DELTA_J2000'][b]); r, j = T16.query(B); k = r < .5; v = B[k] - xy(G['ALPHA_J2000'], G['DELTA_J2000'])[j[k]]; O['stars_2018i_minus_2016r'] = dict(n=int(k.sum()), median=np.median(v, 0).tolist(), scatter=(1.4826 * np.median(abs(v - np.median(v, 0)), 0)).tolist())
json.dump(O, open(sys.argv[3], 'w'), indent=1); print(json.dumps(O))
