"""Point 4: the images of 1 October 2019 and 20 November 2018 (VST) looked at again, with the first program of three-1 (imgs, tie, three_test; branch three-1) and the regions of outside.py.
  S=WORK OPEN_WORK=WORK python doubt.py FOLDER_OF_three/code outside.json OUT.json oct|vst"""
import sys, json, numpy as np; sys.path.insert(0, sys.argv[1]); import imgs, tie; from three_test import passing, plant
from scipy.ndimage import maximum_filter; from scipy.stats import chi2 as CHI2
O = json.load(open(sys.argv[2])); out = {}; mode = sys.argv[4]
def ell(M): w, U = np.linalg.eigh(np.array(M)); k = np.sqrt(CHI2.isf(.0027, 2) * w); return float(k[1]), float(k[0]), float(np.degrees(np.arctan2(U[0, 1], U[1, 1])))      # half length, half width, angle east of north
if mode == 'oct':
    g = O['regions']['c4d_191001_021333']; ra, de = g['predicted']; hl, hw, pa = ell(g['cov_total']); L = imgs.listing(ra, de); out['exposures_of_the_place'] = L; P, n = imgs.refs_for(ra, de, 58757.0936, 'i', 6); C = tie.prepare(imgs.Chip('decam-899728-S7', 25.)); refs = []
    for q in P:
        try: refs.append((q, imgs.Chip(q[0], 25.)))
        except Exception as e: print('no', q[0], repr(e)[:80])
    x, y = C.pix(ra, de)[0]; i, j = int(round(x)), int(round(y)); Z = np.nan_to_num(C.sn[j - 5:j + 6, i - 5:i + 6], nan=-9); b, a = np.unravel_index(Z.argmax(), Z.shape); m = tie.measure(C, a + i - 5, b + j - 5, 'i'); C.zp += 22.35 - m['mag']; m = tie.measure(C, a + i - 5, b + j - 5, 'i'); out['source'] = {k: (float(v) if isinstance(v, np.floating) else v) for k, v in m.items()}; out['chip'] = dict(fwhm=float(C.fwhm), gaia=C.nt, scatter=[float(v) for v in C.s], limit_i_5sigma=float(C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)))
    print(m, out['chip']); out['other_nights'] = [dict(image=q[0], band=q[1], mjd=q[2], seconds=q[3], sn_within_1arcsec=D.at(ra, de, 1.), fwhm=float(D.fwhm)) for q, D in refs]; print(*out['other_nights'], sep='\n'); D2 = [D for _, D in refs[:3]]
    pl = plant(C, 22.35); lo = pl[pl[:, 0] >= 4.5]; box = (min(.7, float(np.percentile(lo[:, 1], 2.5))), max(1.4, float(np.percentile(lo[:, 1], 97.5))), max(1.6, float(np.percentile(lo[:, 2], 95)))); out['shape_limits'] = box; ny, nx = C.a.shape
    out['regions'] = []
    for nm, h1, h2, p in (('3 sigma of prediction and place', hl, hw, pa), ('radius 0.5 arcsec', .5, .5, 0.), ('radius 1.5 arcsec', 1.5, 1.5, 0.), ('radius 5 arcsec', 5., 5., 0.)):
        rng = np.random.default_rng(11); t = any5 = same = ok = 0; N = 4000 if h1 < 2 else 1000
        while t < N:
            a, b = rng.uniform(30, nx - 30), rng.uniform(30, ny - 30)
            if np.hypot(a - x, b - y) * C.px < 6 + h1 or np.isnan(C.sn[int(b), int(a)]) or not any(D.at(*C.sky(a, b), 1.) is not None for D in D2): continue
            t += 1; s = passing(C, a, b, h1, h2, p, 22.35, D2, 'i', box); any5 += bool(s); same += any(abs(q['mag'] - 22.35) <= 1 for q in s); ok += any(q['ok'] for q in s)
        T = passing(C, x, y, h1, h2, p, 22.35, D2, 'i', box); r = dict(region=nm, half_axes=[h1, h2], area=float(np.pi * h1 * h2), moved=N, hold_any_source_sn5=any5, hold_source_within_1_mag=same, pass_all_rules=ok, at_true_place=len(T), true_place_passes=sum(bool(q['ok']) for q in T)); out['regions'].append(r); print(r, flush=True)
else:
    g = O['regions']['OMEGA.2018-11-20T01:54:31.243']; ra, de = g['predicted']; L = imgs.listing(ra, de); out['exposures_of_the_place'] = L; print(len(L), 'exposures'); R = []
    # the deepest chip of each other night and band
    by = {}
    for q in L: by.setdefault((int(q[2] - .1), q[1]), []).append(q)
    W = sorted([max(v, key=lambda q: q[3]) for v in by.values()], key=lambda q: -q[3])[:12]
    for q in W:
        try: D = imgs.Chip(q[0], 25.); R.append(dict(image=q[0], band=q[1], mjd=q[2], seconds=q[3], fwhm=float(D.fwhm), sn_within_1arcsec=D.at(ra, de, 1.), sn_within_0p5=D.at(ra, de, .5))); print(R[-1], flush=True)
        except Exception as e: print('no', q, repr(e)[:80])
    out['nights'] = R
json.dump(out, open(sys.argv[3], 'w'), indent=1, default=float)
