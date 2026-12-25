"""First program for job 2. Same as job1.py, with the two repairs of JOB1.md (central 95% to its 97.5th percentile; a neighbour must be a separate peak) and raw DECam chips.  job2.py PRED.json OUT.json"""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
import imgs, tie, final3, three_test
S = os.environ['S']; H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(sys.argv[1])); OUT = H + '/../' + (sys.argv[2] if len(sys.argv) > 2 else 'first.json')
def dq_near(C, x, y): q = C.q[int(round(y)) - 5:int(round(y)) + 6, int(round(x)) - 5:int(round(x)) + 6]; yy, xx = np.mgrid[-5:6, -5:6]; return sorted({int(v) for v in q[(np.hypot(xx, yy) <= 4) & (q != 0)]})
def near_bad(C, x, y): i, j = int(round(x)), int(round(y)); yy, xx = np.mgrid[-5:6, -5:6]; return bool(C.bad[j - 5:j + 6, i - 5:i + 6][np.hypot(xx, yy) <= 4].any())
def nearpeak(D, ra, de):
    from scipy.ndimage import maximum_filter
    x, y = D.pix([ra], [de])[0]; ny, nx = D.a.shape
    if not (20 < x < nx - 20 and 20 < y < ny - 20): return None
    i, j = int(round(x)), int(round(y)); Z = np.nan_to_num(D.sn[j - 15:j + 16, i - 15:i + 16], nan=-9); v = [float(Z[a, b]) for a, b in np.argwhere((Z == maximum_filter(Z, 5)) & (Z > 0)) if np.hypot(a - 15 + j - y, b - 15 + i - x) * D.px <= 2.0]; return round(max(v), 1) if v else 0.
def load(n, b):
    if n.startswith('decam-'): C = imgs.Chip(n); C.zp = imgs.zeropoint(C, b); tie.prepare(C, None, 60); return C
    import dec16; from astropy.time import Time                     # raw chip: overscan, gain, no flat
    ref, e = n.split('-')[0], {'N28': 59, 'N27': 58}[n.split('-')[1]]; d, m, w, h = dec16.read(ref, e); ex = float(h['EXPTIME']); mid = Time(h['MJD-OBS'], format='mjd').mjd + ex / 172800; C = tie.make(n, d, m, w, ex, mid, 25., .2626, 1., 1, 60); c = dec16.hot(d, m, C.sig); C = tie.make(n, d, m | c, w, ex, mid, 25., .2626, 1., 1, 60); C.zp = dec16.zero_g(C, 0.)[0]; C.h = dict({'MJD-OBS': h['MJD-OBS']}); return C
def one(n):
    q = P[n]; b = q['band']
    try:
        C = load(n, b); r = final3.final(C, q['ra'], q['dec'], b, 1.5 if q['hl'] <= 1.5 else q['hl'])
        if r is None: return n, dict(error='no fit', at=C.at(q['ra'], q['dec'], 1.0))
        c = np.cos(np.radians(q['dec'])); ny, nx = C.a.shape; X = np.array(C.pix(r['ra'], r['dec'])[0])
        r.update(dE=round((r['ra'] - q['ra']) * c * 3600, 3), dN=round((r['dec'] - q['dec']) * 3600, 3), edge=round(float(min(r['x'], nx - r['x'], r['y'], ny - r['y']))), flagged_within_4px=dq_near(C, *X) if hasattr(C, 'q') else (['raw mask'] if near_bad(C, *X) else []), gaia_scatter=[round(float(v), 3) for v in C.s], lim5=round(float(C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 2), nzp=getattr(C, 'nzp', None), hdr_mjd=C.h.get('MJD-OBS'), hdr_exp=C.exp)
        R, nn = imgs.refs_for(r['ra'], r['dec'], C.mjd, b, 6); o = []; sees = 0
        for k in R:
            try: D = imgs.Chip(k[0]); D.zp = imgs.zeropoint(D, k[1]); v = D.at(r['ra'], r['dec'], 1.0); m = r['mag'] - (0. if k[1] == b else 0.) ; es = 10**(-.4 * (m - D.zp)) * D.exp * D.flux1 / D.sd; o.append(dict(image=k[0], band=k[1], mjd=round(D.mjd, 3), sn=None if v is None else round(v, 1), sn_within_2arcsec=nearpeak(D, r['ra'], r['dec']), would_show_at=round(float(es), 1)))
            except Exception as x: o.append(dict(image=k[0], error=repr(x)[:80]))
            if sum(e.get('sn') is not None and e['would_show_at'] >= 5 for e in o) >= 3: break
        r['other'] = o; box = (.70, 1.40, 1.6)
        if r['sn'] < 8: q_ = three_test.plant(C, r['mag']); lo = q_[q_[:, 0] >= 4.5]; box = (min(.7, float(np.percentile(lo[:, 1], 2.5))), max(1.4, float(np.percentile(lo[:, 1], 97.5))), max(1.6, float(np.percentile(lo[:, 2], 97.5)))); 
        r['limits'] = [round(v, 2) for v in box]; deep = [e for e in o if e.get('sn') is not None and e['would_show_at'] >= 5]
        r['blend'] = any(e.get('sn_within_2arcsec') is not None and e['sn_within_2arcsec'] >= max(3.5, .1 * e['would_show_at']) for e in deep)
        T = {'S/N 5': r['sn'] >= 5, 'shape': box[0] <= r['width'] <= box[1] and r['ratio'] <= box[2], 'not fixed (two deep other nights)': len(deep) >= 2 and all(e['sn'] < 3.5 for e in deep), 'no blend': not r['blend'], 'on chip': r['edge'] >= 10, 'no flagged pixel': not r['flagged_within_4px'], '15 Gaia stars': r['n_gaia'] >= 15}
        r['tests'] = {k: bool(v) for k, v in T.items()}; r['accepted'] = all(T.values()); return n, r
    except Exception as x: import traceback; return n, dict(error=repr(x)[:200], tb=traceback.format_exc()[-400:])
if __name__ == '__main__':
    from multiprocessing import Pool; out = {}
    with Pool(2) as p:
        for n, r in p.imap_unordered(one, P): print(n, json.dumps({k: v for k, v in r.items() if k != 'tb'}), flush=True); out[n] = r; json.dump(out, open(OUT, 'w'), indent=1)
