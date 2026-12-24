"""Session F, T6b: ZTF difference images summed along a FIXED path. Nothing is fitted.
  target p1  : orbit F2 (TESS + three DECam nights, no ZTF), W/fit_p1_F2.pkl; only dates where its 1-sigma error < 1 arcsec
  target ck46: control 2021 CK46, places from JPL Horizons (Palomar, I41)
    ztf6.py list TARGET      image list from IRSA along the path                 -> W/ztf_TARGET_list.json
    ztf6.py cut TARGET       matched-filter cutouts, 1 arcsec grid, half 65      -> W/ztf_TARGET_cut.npz (resumable)
    ztf6.py eval TARGET      S/N at the path against shifted places, by season   -> W/ztf_TARGET_eval.json
Cuts as in worker E's rules: listed depth >= 20.0, at most 8 images per night and filter (deepest), single-image pixels
above S/N 5 left out, images with odd noise dropped (search/followup.py ztf_cutouts). Rules: s0007_1_4_336_1813_rules_F.txt T6b."""
import sys, os, io, csv, json, time, pickle, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, '/home/user/wt-s7/tools/b'); sys.path.insert(0, '/home/user/wt-s7')
import t8, fit as F
from search import known
from astropy.coordinates import EarthLocation
from astropy.time import Time
import astropy.units as u
W = t8.W; PAL = EarthLocation.from_geodetic(-116.863 * u.deg, 33.356 * u.deg, 1712 * u.m); UA = {'User-Agent': 'python-requests'}; HALF = 65


def pal(mjd):
    t = Time(mjd, format='mjd', scale='utc'); jd = t.tdb.jd; e = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU
    return dict(jd=float(jd), obs=e + PAL.get_gcrs_posvel(t)[0].xyz.to_value(u.au), ra=0, dec=0, sig=1, tag='ZTF')


class PathFit:
    def __init__(self, tag='F2', pk='p1'): self.f = pickle.load(open(W + f'fit_{pk}_{tag}.pkl', 'rb')); self.D = self.f.draw(300, seed=3); self.X = {}
    def __call__(self, mjds):
        """ra, dec, 1-sigma major axis (arcsec) at each UTC MJD seen from Palomar"""
        ob = [pal(m) for m in mjds]; P = self.f.places(np.r_[self.f.x[None], self.D], ob); out = []
        for k in range(len(mjds)):
            a, d = P[0, k]; cd = np.cos(np.radians(d)); X = np.c_[(P[1:, k, 0] - a) * cd, P[1:, k, 1] - d] * 3600; out.append((float(a), float(d), float(np.sqrt(np.linalg.eigvalsh(np.cov(X.T)).max())))); self.X[round(float(mjds[k]), 6)] = X.astype('f4')
        return out


class PathHorizons:
    def __init__(self, name='2021 CK46'): self.name = name; self.c = {}
    def __call__(self, mjds):
        todo = [m for m in mjds if round(m, 5) not in self.c]
        for i in range(0, len(todo), 40):
            tl = ','.join(f'{m + 2400000.5:.6f}' for m in todo[i:i + 40])
            for k in range(6):
                try:
                    t = requests.get(known.HZ, params=dict(format='text', COMMAND=f"'{self.name};'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'I41@399'", TLIST=f"'{tl}'", QUANTITIES="'1'", CSV_FORMAT="'YES'", ANG_FORMAT="'DEG'", TIME_TYPE="'UT'"), timeout=90, headers=UA).text
                    if '$$SOE' in t: break
                except requests.RequestException: pass
                time.sleep(3 + 2 * k)
            rows = [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
            for m, r in zip(todo[i:i + 40], rows): self.c[round(m, 5)] = (float(r[3]), float(r[4]), 0.1)
        return [self.c[round(m, 5)] for m in mjds]


WIDE = float(os.environ.get('WIDE', 1.0))          # largest 1-sigma path error (arcsec) for a date to be used
def path_of(target): return PathFit(os.environ.get('FITTAG', 'F2')) if target.startswith('p1') else PathFit('G', 'p2') if target.startswith('p2') else PathHorizons()


def lister(target, lo=58200., hi=61000., step=6.):
    P = path_of(target); fn = W + f'ztf_{target}_list.json'; have = json.load(open(fn)) if os.path.exists(fn) else dict(days=[], images={}, no_answer=[], skipped_wide=[])
    print('path ...', flush=True)
    days = [d for d in np.arange(lo, hi, step) if not any(abs(d - x) < .1 for x in have['days'] + have['skipped_wide'])]; pl = P(days) if days else []; todo = []
    for d, (ra, de, sg) in zip(days, pl):
        s = known.sun_state(d + 2400000.5)[0][0] - known.eph()[0, 3].compute(d + 2400000.5) / known.AU
        if known.sky2unit(ra, de) @ s / np.linalg.norm(s) > np.cos(np.deg2rad(60)): have['days'].append(float(d)); continue           # too close to the Sun
        if sg >= WIDE or (target == 'p1c' and 58740 < d < 58970) or (target == 'p2c' and sg < 1.0): have['skipped_wide'].append(float(d)); continue
        todo.append((d, ra, de))
    print('dates to ask', len(todo), 'too wide', len(have['skipped_wide']), flush=True)
    def one(a):
        for k in range(6):
            try:
                r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{a[1]:.5f},{a[2]:.5f}', ct='csv', WHERE=f'obsjd>{a[0] - step / 2 + 2400000.5:.4f} AND obsjd<{a[0] + step / 2 + 2400000.5:.4f}'), timeout=(10, 60), headers=UA)
                if r.ok and 'obsjd' in r.text: return a[0], [x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd']) - 2400000.5 - a[0]) <= step / 2 + .01 and int(x['infobits']) < 33554432]
            except requests.RequestException: pass
            time.sleep(2 + 2 * k)
        return a[0], None
    with ThreadPoolExecutor(int(os.environ.get('NL', 4))) as p:
        for i, (d, L) in enumerate(p.map(one, todo)):
            if L is None: have['no_answer'].append(float(d)); continue
            have['days'].append(float(d))
            for x in L: j = float(x['obsjd']) - 2400000.5; im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; have['images'][im] = dict(image=im, mjd=j, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
            if i % 40 == 39: json.dump(have, open(fn, 'w')); print('  list', i + 1, '/', len(todo), 'images', len(have['images']), flush=True)
    json.dump(have, open(fn, 'w')); print(target, 'days answered', len(have['days']), 'skipped (error >= 1 arcsec)', len(have['skipped_wide']), 'no answer', len(have['no_answer']), 'images', len(have['images']))


def thin(rows, n=8, minlim=20.0):
    g = {}; [g.setdefault((int(r['mjd']), r['filt']), []).append(r) for r in rows if r['maglim'] >= minlim]
    return sorted((r for v in g.values() for r in sorted(v, key=lambda r: -r['maglim'])[:n]), key=lambda r: r['mjd'])


def cut(target):
    import ztf_stack as Z
    P = path_of(target); L = json.load(open(W + f'ztf_{target}_list.json')); rows = thin(L['images'].values()); fn = W + f'ztf_{target}_cut.npz'; D = dict(np.load(fn)) if os.path.exists(fn) else {}
    todo = [r for r in rows if r['image'] not in D]; pl = P([r['mjd'] + r['exptime'] / 172800 for r in todo]) if todo else []; print(target, 'listed', len(L['images']), 'after the cut per night', len(rows), 'to load', len(todo), flush=True)
    def one(a):
        r, (ra, de, sg) = a
        try: A, B = Z.load(r, ra, de, HALF)
        except Exception as e: return r, None, str(e)[:60]
        s = A / np.sqrt(np.maximum(B, 1e-12)); g = B > .3 * np.median(B[B > 0]) if (B > 0).any() else B > 0
        if g.mean() < .3: return r, None, 'mostly masked'
        n = 1.48 * np.median(np.abs(s[g])); m = np.abs(s) > 5 * n
        if not .6 < n < 1.6: return r, None, 'odd noise %.2f' % n
        return r, (np.array([np.where(m, 0, A / n**2), np.where(m, 0, B / n**2)], 'f4'), np.array([r['mjd'] + r['exptime'] / 172800, ra, de, sg])), ''
    with ThreadPoolExecutor(int(os.environ.get('NT', 4))) as p:
        for i, (r, q, why) in enumerate(p.map(one, zip(todo, pl))):
            D[r['image']] = np.zeros(1) if q is None else q[0]
            if q is not None:
                D['m_' + r['image']] = q[1]
                if hasattr(P, 'X'): D['x_' + r['image']] = P.X[round(float(q[1][0]), 6)]
            else: D['w_' + r['image']] = np.array(why)
            if i % 50 == 49: np.savez(fn, **D); print('  cutouts', i + 1, '/', len(todo), time.ctime(), flush=True)
    np.savez(fn, **D); print('done', sum(1 for k in D if k.startswith('m_')), 'usable of', len(rows))


def stat(A, B, off=(0, 0)):
    """highest S/N within 1.5 arcsec (3 x 3 grid points of 1 arcsec) of the path shifted by off (east, north arcsec)"""
    c = HALF; y, x = c + off[1], c + off[0]; a = A[y - 1:y + 2, x - 1:x + 2]; b = B[y - 1:y + 2, x - 1:x + 2]; return float((a / np.sqrt(np.maximum(b, 1e-9))).max())


def evaluate(target, nshift=400, seed=5):
    D = dict(np.load(W + f'ztf_{target}_cut.npz', allow_pickle=True)); K = sorted(k[2:] for k in D if k.startswith('m_')); M = np.array([D['m_' + k] for k in K]); mjd = M[:, 0]; filt = np.array([k.split('_')[3] for k in K])
    why = {}
    for k in D:
        if k.startswith('w_'): w = str(D[k]).split(' ')[0]; why[w] = why.get(w, 0) + 1
    seasons = {}
    for i, m in enumerate(mjd): y = Time(m + 180, format='mjd').datetime.year; seasons.setdefault(f'{y-1}-{str(y)[2:]}', []).append(i)       # season = July to June
    rng = np.random.default_rng(seed); offs = []
    while len(offs) < nshift:
        o = rng.integers(-60, 61, 2)
        if 6 <= np.hypot(*o) <= 60 and abs(o[0]) <= HALF - 3 and abs(o[1]) <= HALF - 3: offs.append((int(o[0]), int(o[1])))
    def run(ix, label):
        A = sum(D[K[i]][0].astype('f8') for i in ix); B = sum(D[K[i]][1].astype('f8') for i in ix); s = stat(A, B); c = np.array([stat(A, B, o) for o in offs]); e = float(A[HALF, HALF] / np.sqrt(max(B[HALF, HALF], 1e-9))); w = np.array([D[K[i]][1][HALF, HALF] for i in ix], 'f8')
        mags = {}
        for f, z in (('zg', 0.5), ('zr', 0.), ('zi', -.2)):
            j = [i for i in ix if filt[i] == f]
            if j: a = sum(float(D[K[i]][0][HALF, HALF]) for i in j); b = sum(float(D[K[i]][1][HALF, HALF]) for i in j); mags[f] = [len(j), round(a / np.sqrt(max(b, 1e-9)), 1), round(float(25 + z - 2.5 * np.log10(max(a / max(b, 1e-9), 1e-6))), 2)]
        r = dict(label=label, images=len(ix), mjd=[round(float(mjd[ix].min()), 1), round(float(mjd[ix].max()), 1)], sn=round(s, 2), sn_exact_place=round(e, 2), shifted_n=len(c), shifted_median=round(float(np.median(c)), 2), shifted_max=round(float(c.max()), 2), p=round(float((1 + (c >= s).sum()) / (len(c) + 1)), 4), heaviest_image_share=round(float(w.max() / max(w.sum(), 1e-9)), 3), by_filter_n_sn_mag=mags, max_path_sigma_arcsec=round(float(M[ix, 3].max()), 2))
        print(json.dumps(r), flush=True); return r, (A / np.sqrt(np.maximum(B, 1e-9))).astype('f4')
    out = dict(target=target, usable=len(K), not_usable=why, seasons=[]); maps = {}
    for s in sorted(seasons):
        if len(seasons[s]) >= 5: r, m = run(np.array(seasons[s]), s); out['seasons'].append(r); maps[s] = m
    out['all'], maps['all'] = run(np.arange(len(K)), 'all'); json.dump(out, open(W + f'ztf_{target}_eval.json', 'w'), indent=1); np.savez(W + f'ztf_{target}_maps.npz', **maps); return out


def evaluate_c(target, nshift=200, seed=6, minimg=15):
    """T6c: highest S/N over the drawn orbits (each with rigid moves of up to 1 arcsec), against the same orbits moved together."""
    D = dict(np.load(W + f'ztf_{target}_cut.npz', allow_pickle=True)); K = sorted(k[2:] for k in D if k.startswith('m_')); M = np.array([D['m_' + k] for k in K]); mjd = M[:, 0]; filt = np.array([k.split('_')[3] for k in K]); seasons = {}
    for i, m in enumerate(mjd): y = Time(m + 180, format='mjd').datetime.year; seasons.setdefault(f'{y-1}-{str(y)[2:]}', []).append(i)
    out = dict(target=target, usable=len(K), seasons=[]); rng = np.random.default_rng(seed); c = HALF
    for s in sorted(seasons):
        ix = seasons[s]
        if len(ix) < minimg: out['seasons'].append(dict(label=s, images=len(ix), note='fewer than %d usable images, not tested' % minimg)); continue
        X = np.array([D['x_' + K[i]] for i in ix]); XI = np.round(X).astype(int); reach = float(np.abs(X).max()); A = np.array([D[K[i]][0] for i in ix], 'f8'); B = np.array([D[K[i]][1] for i in ix], 'f8'); n = np.arange(len(ix))[:, None]
        def stat(o):
            best = -9.; bk = None
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy = np.clip(c + XI[:, :, 1] + o[1] + dy, 0, 2 * c); xx = np.clip(c + XI[:, :, 0] + o[0] + dx, 0, 2 * c); z = A[n, yy, xx].sum(0) / np.sqrt(np.maximum(B[n, yy, xx].sum(0), 1e-9)); k = int(z.argmax())
                    if z[k] > best: best = float(z[k]); bk = (k, dx, dy)
            return best, bk
        s0, bk = stat((0, 0)); lo = reach + 8; offs = []
        while len(offs) < nshift:
            o = rng.integers(-55, 56, 2)
            if lo <= np.hypot(*o) <= 55 and np.abs(o).max() + reach + 2 < c: offs.append((int(o[0]), int(o[1])))
        ctl = np.array([stat(o)[0] for o in offs]); e = float(A[:, c, c].sum() / np.sqrt(max(B[:, c, c].sum(), 1e-9))); k = bk[0]; mags = {}
        for f, zc in (('zg', 0.5), ('zr', 0.), ('zi', -.2)):
            j = np.array([q for q, i in enumerate(ix) if filt[i] == f], int)
            if len(j): yy = np.clip(c + XI[j, k, 1] + bk[2], 0, 2 * c); xx = np.clip(c + XI[j, k, 0] + bk[1], 0, 2 * c); a = A[j, yy, xx].sum(); b = B[j, yy, xx].sum(); mags[f] = [int(len(j)), round(float(a / np.sqrt(max(b, 1e-9))), 1), round(float(25 + zc - 2.5 * np.log10(max(a / max(b, 1e-9), 1e-6))), 2)]
        r = dict(label=s, images=len(ix), mjd=[round(float(mjd[ix].min()), 1), round(float(mjd[ix].max()), 1)], sn=round(s0, 2), sn_on_F2_path_itself=round(e, 2), best_orbit_offset_arcsec=[round(float(np.median(X[:, k, 0])), 1), round(float(np.median(X[:, k, 1])), 1)], widest_offset_arcsec=round(reach, 1), max_path_sigma_arcsec=round(float(M[ix, 3].max()), 2), shifted_n=len(ctl), shift_range_arcsec=[round(lo, 1), 55], shifted_median=round(float(np.median(ctl)), 2), shifted_max=round(float(ctl.max()), 2), p=round(float((1 + (ctl >= s0).sum()) / (len(ctl) + 1)), 4), by_filter_n_sn_mag=mags)
        r['passes'] = bool(s0 >= 5 and s0 > ctl.max()); out['seasons'].append(r); print(json.dumps(r), flush=True)
    json.dump(out, open(W + f'ztf_{target}_evalc.json', 'w'), indent=1); return out


if __name__ == '__main__':
    cmd, target = sys.argv[1:3]
    if cmd == 'list': lister(target)
    if cmd == 'cut': cut(target)
    if cmd == 'eval': evaluate(target)
    if cmd == 'evalc': evaluate_c(target)
