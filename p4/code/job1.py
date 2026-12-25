"""First program on the seven images of job 1: final3.py of three-1 (settings unchanged) at the places of the old orbit; then the other-night check.  -> p4/first.json"""
import os, sys, json, numpy as np, warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
import imgs, tie, final3, three_test
S = os.environ['S']; H = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(S + '/pred1.json')) if len(sys.argv) < 2 else json.load(open(sys.argv[1])); OUT = H + '/../' + (sys.argv[2] if len(sys.argv) > 2 else 'first.json')
def dq_near(C, x, y): q = C.q[int(round(y)) - 5:int(round(y)) + 6, int(round(x)) - 5:int(round(x)) + 6]; yy, xx = np.mgrid[-5:6, -5:6]; return sorted({int(v) for v in q[(np.hypot(xx, yy) <= 4) & (q != 0)]})
def one(n):
    q = P[n]; b = q['band']
    try:
        C = imgs.Chip(n); C.zp = imgs.zeropoint(C, b); tie.prepare(C, None, 60); r = final3.final(C, q['ra'], q['dec'], b)
        if r is None: return n, dict(error='no fit', at=C.at(q['ra'], q['dec'], 1.0))
        c = np.cos(np.radians(q['dec'])); ny, nx = C.a.shape; X = np.array(C.pix(r['ra'], r['dec'])[0])
        r.update(dE=round((r['ra'] - q['ra']) * c * 3600, 3), dN=round((r['dec'] - q['dec']) * 3600, 3), edge=round(float(min(r['x'], nx - r['x'], r['y'], ny - r['y']))), flagged_within_4px=dq_near(C, *X), gaia_scatter=[round(float(v), 3) for v in C.s], lim5=round(float(C.zp - 2.5 * np.log10(5 * C.sd / C.flux1 / C.exp)), 2), nzp=getattr(C, 'nzp', None), hdr_mjd=C.h.get('MJD-OBS'), hdr_exp=C.exp)
        R, nn = imgs.refs_for(r['ra'], r['dec'], C.mjd, b, 6); o = []; sees = 0
        for k in R:
            try: D = imgs.Chip(k[0]); D.zp = imgs.zeropoint(D, k[1]); v = D.at(r['ra'], r['dec'], 1.0); m = r['mag'] - (0. if k[1] == b else 0.) ; es = 10**(-.4 * (m - D.zp)) * D.exp * D.flux1 / D.sd; o.append(dict(image=k[0], band=k[1], mjd=round(D.mjd, 3), sn=None if v is None else round(v, 1), sn_within_2arcsec=(lambda w: None if w is None else round(w, 1))(D.at(r['ra'], r['dec'], 1.95)), would_show_at=round(float(es), 1)))
            except Exception as x: o.append(dict(image=k[0], error=repr(x)[:80]))
            if sum(e.get('sn') is not None and e['would_show_at'] >= 5 for e in o) >= 3: break
        r['other'] = o; box = (.70, 1.40, 1.6)
        if r['sn'] < 8: q_ = three_test.plant(C, r['mag']); lo = q_[q_[:, 0] >= 4.5]; box = (min(.7, float(np.percentile(lo[:, 1], 2.5))), max(1.4, float(np.percentile(lo[:, 1], 97.5))), max(1.6, float(np.percentile(lo[:, 2], 95)))); 
        r['limits'] = [round(v, 2) for v in box]; deep = [e for e in o if e.get('sn') is not None and e['would_show_at'] >= 5]
        r['blend'] = any(e.get('sn_within_2arcsec') is not None and e['sn_within_2arcsec'] >= max(3.5, .1 * e['would_show_at']) for e in deep)
        T = {'S/N 5': r['sn'] >= 5, 'shape': box[0] <= r['width'] <= box[1] and r['ratio'] <= box[2], 'not fixed (two deep other nights)': len(deep) >= 2 and all(e['sn'] < 3.5 for e in deep), 'no blend': not r['blend'], 'on chip': r['edge'] >= 10, 'no flagged pixel': not r['flagged_within_4px'], '15 Gaia stars': r['n_gaia'] >= 15}
        r['tests'] = {k: bool(v) for k, v in T.items()}; r['accepted'] = all(T.values()); return n, r
    except Exception as x: import traceback; return n, dict(error=repr(x)[:200], tb=traceback.format_exc()[-400:])
if __name__ == '__main__':
    from multiprocessing import Pool; out = {}
    with Pool(2) as p:
        for n, r in p.imap_unordered(one, P): print(n, json.dumps({k: v for k, v in r.items() if k != 'tb'}), flush=True); out[n] = r; json.dump(out, open(OUT, 'w'), indent=1)
