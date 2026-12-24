"""From one TESS peak to a list of places to look. Read-only queries, nothing is submitted.

    python -m search.followup DIR MODE X Y OUT [step ...]      steps: orbit sectors known archives ztf dig   (default: all)

DIR is a cleaned cube with peaks_MODE_fwd.json; the hit nearest to X, Y is used. OUT is a directory; every step saves its
result there and a finished step is reused (delete its file to run it again).
 orbit     posterior of the single-sector orbit                               -> orbit.pkl, orbit.json
 sectors   every TESS CCD that holds the orbits, and the size of the region    -> sectors.json
 known     catalog objects near the path; MPC and reported orbits that pass    -> known.json
 archives  region size by date; ZTF (IRSA), CFHT and others (CADC), DECam/BASS/MzLS (Legacy viewer)   -> archives.json
 ztf       stack of ZTF difference images, rule RULE below                     -> ztf.json
 dig       Legacy Surveys exposures at the predicted places                    -> dig.json
 ztfyears  only when named, and only for an orbit good to about 1 arcmin over years (two or more TESS sectors): all ZTF
           seasons, one free orbit fitted to the first part, tested on the rest  -> ztfyears.json, ztf_orbit.pkl
A better orbit (search.joint, or a fit to ground positions) can be put in OUT/orbit.pkl; the later steps then use it.
Needs tools/b/archives.py and tools/b/ztf_stack.py. Environment: SUPP = path of worker D's supp.json, ITF = itf.txt.gz.
"""
import csv, gzip, io, json, os, pickle, re, sys, time, warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, requests
from astropy.coordinates import EarthLocation
from astropy.time import Time
import astropy.units as u
from scipy.ndimage import binary_dilation, gaussian_filter, maximum_filter
from . import known, orbit
warnings.filterwarnings('ignore')
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools' / 'b'))
RULE = 'two runs, +-16 d and +-32 d; best S/N within 10 arcsec of the allowed orbits against 168 equal regions nearby; a detection only if p < 0.01 in one run'
SITE = dict(ztf=(-116.863, 33.356, 1712), decam=(-70.8065, -30.1690, 2207), cfht=(-155.4689, 19.8253, 4204), kpno=(-111.6, 31.963, 2120))
WIN = (16., 32.)


# ------------------------------------------------------------------ positions
class Cloud:
    """Sky places of n allowed orbits, seen from a ground site, light time included."""

    def __init__(self, S, n=1000, lo=-400, hi=400, seed=0, h=4.):
        r = np.random.default_rng(seed); ch = S['chain']; k = r.choice(len(ch), min(n, len(ch)), replace=False); self.q = orbit.pack(S['frame'], ch[k], S['chain_z'][k]); self.T0 = 2457000 + S['t0']; self.O = orbit.Orbits(self.q['bary'], self.q['jd'], self.T0 + lo - 20, self.T0 + hi + 20, h=h)

    def at(self, mjd, site=None):
        t = Time(mjd, format='mjd', scale='utc'); jd = t.tdb.jd; ob = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU
        if site: s = SITE[site]; ob = ob + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au)
        return self.O.seen(jd, ob)[0]

    def middle(self, mjd, site=None):
        U = self.at(mjd, site); m = np.median(U, 1); ra, de = known.unit2sky(m / np.linalg.norm(m)); L, W = orbit.region(U); return float(ra), float(de), L * 60, W * 60      # deg, deg, arcmin, arcmin


def offsets(U, ra, de):
    a, d = known.unit2sky(U); return ((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600, (d - de) * 3600


# ------------------------------------------------------------------ known objects
def known_step(F, h, S, log=print):
    m = F.meta; out = dict(chip=[{k: z[k] for k in ('name', 'desig', 'V', 'sep_px', 'dv')} for z in known.match(m['sector'], m['cam'], m['ccd'], F.tref, h['x'], h['y'], h['vx'], h['vy'], tol_px=60, tol_v=3)])
    T0 = 2457000 + S['t0']; ob = known.tess(m['sector']); o, ov = ob(S['t0']), ob(S['t0'], 1); s, sv = [z[0] for z in known.sun_state(T0)]; c = S['bary'].mean(0); U0 = c[:3] - o; U0 /= np.linalg.norm(U0); PX = 206265 / 21; rate = np.hypot(h['vx'], h['vy']); rows = []
    with gzip.open(known.cached('MPCORB.DAT.gz', 'https://www.minorplanetcenter.net/iau/MPCORB/MPCORB.DAT.gz'), 'rt', encoding='latin1') as f:
        for l in f:
            if l.startswith('-----'): break
        D = '0123456789ABCDEFGHIJKLMNOPQRSTUV'
        for l in f:
            try: M, w, O, i, e, a = [float(l[p:q]) for p, q in ((26, 35), (37, 46), (48, 57), (59, 68), (70, 79), (92, 103))]
            except ValueError: continue
            if a * (1 + e) < 4.5: continue
            y = {'I': 18, 'J': 19, 'K': 20}[l[20]]; jd = (np.datetime64(f'{y}{l[21:23]}-{D.index(l[23]):02}-{D.index(l[24]):02}') - np.datetime64('2000-01-01')).astype(int) + 2451544.5; rows.append((l[166:194].strip() or l[:7], l[105], a, e, i, O, w, M, jd, l[8:13].strip()))
    if os.environ.get('SUPP'): rows += [(r['name'] + ' (reported)', '?', r['a'], r['e'], r['i'], r['node'], r['peri'], r['M'] if r['M'] is not None and r['epoch'] else np.nan, r['epoch'] or 0, r['H']) for r in json.load(open(os.environ['SUPP'])) if None not in (r['a'], r['e'], r['i'], r['node'], r['peri'])]
    A = np.array([r[2:9] for r in rows], float).T; a, e, i, O, w, M, jd = A; R = np.deg2rad
    def sky(M, j):
        p, v = known.kepler_state(a[j] * (1 - e[j]), e[j], M, R(i[j]), R(O[j]), R(w[j])); D = p + s[:, None] - o[:, None]; d = np.linalg.norm(D, axis=0); U = D / d; W = v + sv[:, None] - ov[:, None]; return np.rad2deg(np.arccos(np.clip(U0 @ U, -1, 1))), np.linalg.norm(W - (W * U).sum(0) * U, axis=0) / d * PX, d
    ok = np.where(np.isfinite(M))[0]; sp, mu, d = sky(R(M[ok]) + np.sqrt(known.GMS / a[ok]**3) * (T0 - jd[ok]), ok); g = np.where((sp < 2) & (np.abs(mu - rate) < max(3, .5 * rate)))[0]
    out['near'] = [dict(name=rows[ok[k]][0], U=rows[ok[k]][1], H=rows[ok[k]][9], sep_deg=round(float(sp[k]), 2), rate=round(float(mu[k]), 1), d=round(float(d[k]), 1), a=a[ok[k]], e=e[ok[k]], i=i[ok[k]]) for k in g[np.argsort(sp[g])]][:20]
    # poor orbits and orbits without a place along them: any place on the orbit that fits position and speed
    poor = [k for k, r in enumerate(rows) if r[1] in '6789 ?' or not np.isfinite(M[k])]; hit = []
    for k in poor:
        sp, mu, d = sky(np.linspace(0, 2 * np.pi, 1500), np.full(1500, k)); q = sp.argmin()
        if sp[q] < 1 and abs(mu[q] - rate) < .15 * rate + .2: hit.append(dict(name=rows[k][0], U=rows[k][1], H=rows[k][9], sep_deg=round(float(sp[q]), 2), rate=round(float(mu[q]), 1), d=round(float(d[q]), 1), a=a[k], e=e[k], i=i[k]))
    out['poor_orbit_passes'] = hit[:40]; out['checked'] = dict(orbits=len(rows), poor=len(poor), supplement=bool(os.environ.get('SUPP')))
    if os.environ.get('ITF'): out['itf'] = tracklets(S, os.environ['ITF'])
    return out


def tracklets(S, path, days=60, tol=300):
    C_ = Cloud(S, 300, -days - 5, days + 5); mj0 = C_.T0 - 2400000.5; keys = {str(np.datetime64('1858-11-17') + int(mj0 + d)).replace('-', ' '): int(mj0 + d) for d in range(-days, days + 1)}; hit = []; n = 0; cache = {}
    with gzip.open(path, 'rt', encoding='latin1') as f:
        for l in f:
            j = keys.get(l[15:25])
            if j is None: continue
            try: t = j + float('0' + l[25:32].strip()); ra = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); de = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600
            except ValueError: continue
            n += 1; de = -de if l[44] == '-' else de; q = round(t * 4) / 4
            if q not in cache: cache[q] = C_.at(q)
            x = known.sky2unit(ra, de); s = np.rad2deg(np.linalg.norm(cache[q] - x[:, None], axis=0)).min() * 3600
            if s < tol: hit.append((round(float(s)), l[5:12], round(t, 4), l[65:71].strip(), l[77:80]))
    return dict(observations=n, near=sorted(hit)[:20])


# ------------------------------------------------------------------ image lists
def ztf_list(C, days, log=print):
    """Exposures from the IRSA image search itself. CADC SSOIS misses whole months."""
    out = {}; mj0 = C.T0 - 2400000.5; bad = []
    for d in np.arange(-days + 5, days + .1, 10):
        ra, de, _, _ = C.middle(mj0 + d, 'ztf')
        for k in range(10):
            try:
                r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra:.5f},{de:.5f}', ct='csv'), timeout=(10, 60))
                if r.ok and 'obsjd' in r.text: break
            except requests.RequestException: pass
            time.sleep(2 + k)
        else: bad.append(float(d)); continue
        for x in csv.DictReader(io.StringIO(r.text)):
            j = float(x['obsjd']) - 2400000.5
            if abs(j - mj0 - d) <= 5.01 and abs(j - mj0) <= days and int(x['infobits']) < 33554432: im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im] = dict(archive='ztf', image=im, mjd=j, day=j - mj0, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
    if bad: log('  ZTF list incomplete, no answer for days', bad, flush=True)
    return sorted(out.values(), key=lambda r: r['mjd']), bad


def cadc_list(C, days, log=print):
    """Exposures at CADC (CFHT, Gemini, Subaru and others) whose outline holds part of the orbits."""
    from matplotlib.path import Path as Poly
    mj0 = C.T0 - 2400000.5; out = []; bad = []
    def one(d):
        U = C.at(mj0 + d); m = U.mean(1); m /= np.linalg.norm(m); ra, de = known.unit2sky(m); r = min(20., np.rad2deg(np.arccos(np.clip(m @ U, -1, 1))).max() + 1.6)
        Q = f"SELECT o.collection,o.instrument_name,o.observationID,p.energy_bandpassName,p.time_bounds_lower,p.time_exposure,p.dataRelease,p.position_bounds FROM caom2.Observation AS o JOIN caom2.Plane AS p ON o.obsID=p.obsID WHERE INTERSECTS(CIRCLE('ICRS',{ra:.4f},{de:.4f},{r:.3f}),p.position_bounds)=1 AND p.time_bounds_lower BETWEEN {mj0+d-5} AND {mj0+d+5} AND o.collection NOT IN ('TESS','NEOSSAT') AND p.time_exposure>=20"
        try: return list(csv.DictReader(io.StringIO(known.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', dict(LANG='ADQL', FORMAT='csv', QUERY=Q), tries=3, timeout=90).text)))
        except Exception: bad.append(float(d)); return []
    with ThreadPoolExecutor(4) as p: R = [x for l in p.map(one, np.arange(-days + 5, days, 10)) for x in l]
    seen = set()
    for x in R:
        if x['observationID'] in seen: continue
        v = [float(z) for z in re.findall(r'[-+]?\d+\.?\d*(?:[eE][-+]?\d+)?', x['position_bounds'] or '')]
        if len(v) < 6: continue
        seen.add(x['observationID']); t = float(x['time_bounds_lower']); U = C.at(t); p = np.array(v[:len(v) // 2 * 2]).reshape(-1, 2); c = known.sky2unit(p[:, 0], p[:, 1]); m = c.mean(1); m /= np.linalg.norm(m); e = np.cross([0, 0, 1.], m); e /= np.linalg.norm(e); q = np.cross(m, e); pr = lambda s: np.c_[s.T @ e, s.T @ q] / np.maximum(s.T @ m, .05)[:, None]; f = float((Poly(pr(c)).contains_points(pr(U)) & (U.T @ m > .5)).mean())
        if f > .02: out.append(dict(archive=x['collection'], image=x['observationID'], instrument=x['instrument_name'], filt=x['energy_bandpassName'], mjd=t, day=t - mj0, exptime=float(x['time_exposure']), public=x['dataRelease'][:10], share=round(f, 3)))
    if bad: log('  CADC list incomplete, no answer for days', bad, flush=True)
    return sorted(out, key=lambda r: r['mjd']), bad


def legacy_at(ra, de, layer='ls-dr10'):
    """CCDs in the Legacy Surveys viewer at one place: (ccd name, date text). The page gives HTTP 500 outside the survey
    footprint (all places tried in the Milky Way), so a list of `no_answer` days there most likely means no coverage."""
    import archives as A
    t = A.get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer)).text
    return sorted(set(re.findall(r'/viewer/ccd/%s/([\w-]+)\.xhtml.*?(c4d_\d{6}_\d{6}|ksb_\d{6}_\d{6}|k4m_\d{6}_\d{6})' % re.escape(layer), t)))


def legacy_list(C, maxlen=6., step=10., span=1500, log=print):
    """Legacy Surveys exposures taken while the predicted place was near them. Region shorter than maxlen arcmin."""
    out = {}; mj0 = C.T0 - 2400000.5; bad = []; days = [d for d in np.arange(-span, span + 1, step) if C.middle(mj0 + d)[2] < maxlen]
    if not days: return [], bad, days
    seen = {}
    for lay in ('ls-dr10', 'ls-dr9-north'):
        for d in days:
            ra, de, _, _ = C.middle(mj0 + d); key = (lay, round(ra, 1), round(de, 1))
            if key not in seen:
                try: seen[key] = legacy_at(ra, de, lay)
                except Exception: seen[key] = []; bad.append((lay, float(d)))
            for ccd, ref in seen[key]:
                t = Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
                if abs(t - mj0 - d) <= step / 2 + 1: out[ref] = dict(archive='legacy', layer=lay, image=ref, ccd=ccd, mjd=t, day=t - mj0)
    return sorted(out.values(), key=lambda r: r['mjd']), bad, [min(days), max(days)]


# ------------------------------------------------------------------ ZTF stack
def ztf_stack(C, rows, REG=10, INN=140, inject=(), nmax=90, seed=9, log=print, night=4, clip=None):
    """Matched-filter stack of difference images along every allowed orbit. Images are dropped when their noise scale is off
    (0.6 to 1.6 of the expected one; nearly blank cutouts gave a false p of 0.006 on peak 3) and no image may carry more
    than 15% of the weight. The control is the same search at 168 places nearby."""
    import ztf_stack as Z
    # at most `night` images per night and filter, deepest first: some fields have a night with 165 repeat exposures, where star
    # residues stay in place and the 90 deepest images all came from that night (2018 RW137: wrong place at S/N 31)
    k, q = {}, []
    for r in sorted(rows, key=lambda r: -r['maglim']):
        n = (int(r['mjd']), r['filt']); k[n] = k.get(n, 0) + 1
        if k[n] <= night: q.append(r)
    rows = sorted(q, key=lambda r: r['mjd'])
    if len(rows) > nmax: rows = sorted(sorted(rows, key=lambda r: -r['maglim'])[:nmax], key=lambda r: r['mjd'])
    z = []
    for r in rows:
        t = r['mjd'] + r['exptime'] / 2 / 86400; ra, de, L, _ = C.middle(t, 'ztf'); E, N = offsets(C.at(t, 'ztf'), ra, de); z.append(dict(r, ra=ra, dec=de, E=E, N=N))
    if len(z) < 3: return dict(images=len(z), note='fewer than 3 images')
    pad = int(max(np.abs(np.r_[r['E'], r['N']]).max() for r in z)) + 3
    if pad > 300: return dict(images=len(z), note=f'region too large ({pad} arcsec)')
    def one(r):
        try: return Z.load(r, r['ra'], r['dec'], INN + pad)
        except Exception as e: return str(e)[:60]
    psi, phi, ok, why = [], [], [], []
    with ThreadPoolExecutor(4) as p:
        for r, q in zip(z, p.map(one, z)):
            if isinstance(q, str): why.append(q); continue
            a, b = q; s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
            if g.mean() < .3: why.append('mostly blank'); continue
            n = 1.48 * np.median(np.abs(s[g]))
            if not .6 < n < 1.6: why.append(f'noise scale {n:.2f}'); continue
            m = np.abs(s) > 8 * n
            if clip: a = np.where(np.abs(s) > clip * n, np.sign(s) * clip * n * np.sqrt(b), a)        # limits the vote of one image, for faint targets
            psi.append(np.where(m, 0, a / n**2).astype('f4')); phi.append(np.where(m, 0, b / n**2).astype('f4')); ok.append(r)
    n = len(ok)
    if n < 3: return dict(images=n, note='fewer than 3 usable images', dropped=why)
    w = np.array([np.median(b) for b in phi]); f = np.minimum(1, .15 * w.sum() / w) if n > 7 else np.ones(n); psi, phi = np.array(psi) * f[:, None, None].astype('f4'), np.array(phi) * f[:, None, None].astype('f4')
    P = np.unique(np.c_[np.array([np.rint(np.rint(r['E'] / 1.5) * 1.5) for r in ok]).T, np.array([np.rint(np.rint(r['N'] / 1.5) * 1.5) for r in ok]).T].astype(np.int64), axis=0); sx, sy = np.ascontiguousarray(P[:, :n]), np.ascontiguousarray(P[:, n:]); sn, bt = Z.stack(psi, phi, sx, sy, pad); c = sn.shape[0] // 2; k = np.arange(-REG, REG + 1); yy, xx = np.meshgrid(k, k, indexing='ij'); dk = xx**2 + yy**2 <= REG**2; best = {}
    for j in range(-(INN // (2 * REG)) + 1, INN // (2 * REG)):
        for i in range(-(INN // (2 * REG)) + 1, INN // (2 * REG)): y, x = c + 2 * REG * j, c + 2 * REG * i; q = np.where(dk, sn[y - REG:y + REG + 1, x - REG:x + REG + 1], -99); m = np.unravel_index(q.argmax(), q.shape); best[i, j] = float(q[m]), y - REG + m[0], x - REG + m[1]
    on = best.pop((0, 0)); off = np.array([b[0] for b in best.values()]); pv = lambda v: float((1 + (off >= v).sum()) / (1 + len(off))); T = bt[on[1], on[2]]; q = np.arange(n); a = psi[q, on[1] + pad + sy[T], on[2] + pad + sx[T]]; b = phi[q, on[1] + pad + sy[T], on[2] + pad + sx[T]]
    out = dict(images=n, filters={k: sum(r['filt'] == k for r in ok) for k in ('zg', 'zr', 'zi')}, tracks=len(P), sn=round(on[0], 2), off_median=round(float(np.median(off)), 2), off_max=round(float(off.max()), 2), p=round(pv(on[0]), 4), offset=[int(on[2] - c), int(on[1] - c)], r_mag=round(float(25 - 2.5 * np.log10(max(a.sum() / max(b.sum(), 1e-9), 1e-9))), 2), depth5=round(float(25 - 2.5 * np.log10(5 / np.sqrt(max(np.median(phi.sum(0)), 1e-9)))), 2), dropped=why)
    rng = np.random.default_rng(seed); H = psi.shape[1] // 2; w_ = REG + 3 + pad; gy, gx = np.mgrid[-w_:w_ + 1, -w_:w_ + 1]; out['injected'] = {}
    for mag in inject:                                        # sources along random allowed orbits at empty places, Gaussian shape
        res = []
        while len(res) < 25:
            y, x = rng.integers(-(INN - REG - 5), INN - REG - 4, 2)
            if np.hypot(y, x) < 25: continue
            t = rng.integers(len(P)); dy, dx = rng.uniform(-5, 5, 2); A_ = psi[:, H + y - w_:H + y + w_ + 1, H + x - w_:H + x + w_ + 1].copy(); B_ = phi[:, H + y - w_:H + y + w_ + 1, H + x - w_:H + x + w_ + 1].copy()
            for i in range(n): A_[i] += 10**(.4 * (25 - mag)) * B_[i] * np.exp(-((gy - dy - sy[t, i])**2 + (gx - dx - sx[t, i])**2) / 2.9).astype('f4')
            s = Z.stack(A_, B_, sx, sy, pad)[0]; m = s.shape[0] // 2; res.append(np.where(dk, s[m - REG:m + REG + 1, m - REG:m + REG + 1], -99).max())
        out['injected'][str(mag)] = dict(median_sn=round(float(np.median(res)), 1), found=round(float(np.mean([pv(v) < .01 for v in res])), 2))
    return out


# ------------------------------------------------------------------ all ZTF seasons on one orbit (this confirmed peak 4)
def ztf_years(C, first=-560, last=1900, log=print):
    """IRSA exposure list for every 8th day with more than 75 deg to the Sun. About 10 minutes."""
    mj0 = C.T0 - 2400000.5; pos = []; out = {}; bad = []
    for d in np.arange(max(first, 58200 - mj0), last, 8.):
        ra, de, _, _ = C.middle(mj0 + d); s = known.sun_state(C.T0 + d)[0][0] - known.eph()[0, 3].compute(C.T0 + d) / known.AU
        if known.sky2unit(ra, de) @ s / np.linalg.norm(s) < np.cos(np.deg2rad(75)): pos.append((d, ra, de))
    def one(a):
        for k in range(8):
            try:
                r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{a[1]:.5f},{a[2]:.5f}', ct='csv'), timeout=(10, 60))
                if r.ok and 'obsjd' in r.text: return a[0], [x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd']) - 2400000.5 - mj0 - a[0]) <= 4.01 and int(x['infobits']) < 33554432]
            except requests.RequestException: pass
            time.sleep(2 + k)
        return a[0], None
    with ThreadPoolExecutor(5) as p:
        for i, (d, L) in enumerate(p.map(one, pos)):
            if L is None: bad.append(float(d)); continue
            for x in L: j = float(x['obsjd']) - 2400000.5; im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im] = dict(image=im, mjd=j, day=j - mj0, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
            if i % 20 == 0: log(f'  ZTF list {i}/{len(pos)}, {len(out)} images', flush=True)
    return sorted(out.values(), key=lambda r: r['mjd']), bad


def ztf_cutouts(C, rows, fn, half=65, minlim=20.3, log=print):
    """Matched-filter cutouts (1 arcsec pixels) at the middle of the predicted region. Cached in fn, resumable."""
    import ztf_stack as Z
    D = dict(np.load(fn)) if Path(fn).exists() else {}; todo = [r for r in rows if r['maglim'] > minlim and r['image'] not in D]
    def one(r):
        t = r['mjd'] + r['exptime'] / 2 / 86400; ra, de, _, _ = C.middle(t, 'ztf')
        try: a, b = Z.load(r, ra, de, half)
        except Exception: return r, None
        s = a / np.sqrt(np.maximum(b, 1e-12)); g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
        if g.mean() < .3: return r, None
        n = 1.48 * np.median(np.abs(s[g])); m = np.abs(s) > 8 * n; return r, (np.array([np.where(m, 0, a / n**2), np.where(m, 0, b / n**2)], 'f4'), np.array([t, ra, de])) if .6 < n < 1.6 else None
    with ThreadPoolExecutor(5) as p:
        for i, (r, q) in enumerate(p.map(one, todo)):
            D[r['image']] = np.zeros(1) if q is None else q[0]
            if q is not None: D['m_' + r['image']] = q[1]
            if i % 100 == 99: np.savez(fn, **D); log(f'  cutouts {i+1}/{len(todo)}', flush=True)
    np.savez(fn, **D); return D


class YearFit:
    def __init__(self, S, D):
        k = sorted((q[2:] for q in D if q.startswith('m_')), key=lambda q: D['m_' + q][0]); m = np.array([D['m_' + q] for q in k]); t = Time(m[:, 0], format='mjd', scale='utc'); jd = t.tdb.jd; s = SITE['ztf']
        ob = ((known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU).T + EarthLocation.from_geodetic(s[0] * u.deg, s[1] * u.deg, s[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T
        self.k = k; self.v = dict(jd=jd, ob=ob, ra=m[:, 1], de=m[:, 2], psi=np.array([D[q][0] for q in k]), phi=np.array([D[q][1] for q in k])); self.fr = S['frame']; self.day = jd - 2457000 - S['t0']; self.H = self.v['psi'].shape[1] // 2; self.mu = np.median(S['chain'], 0); self.L = np.linalg.cholesky(np.cov(S['chain'].T))

    def sums(self, X, use, off=(0., 0.)):
        """Matched-filter sums (images, orbits) for orbits mu + L X."""
        w = {a: b[use] for a, b in self.v.items()}; p = self.mu + X @ self.L.T; q = orbit.pack(self.fr, p, np.zeros(len(p))); O = orbit.Orbits(q['bary'], q['jd'], min(w['jd'].min(), q['jd'].min()) - 20, max(w['jd'].max(), q['jd'].max()) + 20, h=8.); n = len(w['jd']); E = np.empty((n, len(p))); N = E.copy(); H = self.H
        for i in range(n): E[i], N[i] = offsets(O.seen(w['jd'][i], w['ob'][i])[0], w['ra'][i], w['de'][i])
        self.EN = E, N, w; return self.read(off)

    def read(self, off):
        E, N, w = self.EN; H = self.H; x, y = E + off[0] + H, N + off[1] + H; ok = (x > 0) & (x < 2 * H - 1) & (y > 0) & (y < 2 * H - 1); x, y = np.clip(x, 0, 2 * H - 1.01), np.clip(y, 0, 2 * H - 1.01); a, b = x.astype(int), y.astype(int); f, g = x - a, y - b; i = np.arange(len(E))[:, None]
        return [((1 - g) * ((1 - f) * M[i, b, a] + f * M[i, b, a + 1]) + g * ((1 - f) * M[i, b + 1, a] + f * M[i, b + 1, a + 1])) * ok for M in (w['psi'], w['phi'])]

    def sn(self, off): a, b = self.read(off); return a.sum(0) / np.sqrt(np.maximum(b.sum(0), 1e-9))

    def fit(self, use, steps=200, seed=1, log=print):
        rng = np.random.default_rng(seed)
        def lp(X): a, b = self.sums(X, use); z = a.sum(0) / np.sqrt(np.maximum(b.sum(0), 1e-9)); return np.maximum(z, 0)**2 / 2 - .045 * (X**2).sum(1), z      # TESS prior, widened about three times
        X = rng.normal(size=(6000, 6)) * 1.6; l, z = [np.concatenate(v) for v in zip(*[lp(X[k:k + 1500]) for k in range(0, 6000, 1500)])]; k = np.argsort(-l)[:96]; X, l, z = X[k], l[k], z[k]
        for s in range(steps):
            for a, b in ((slice(0, 48), slice(48, None)), (slice(48, None), slice(0, 48))):
                A, B = X[a], X[b]; m = len(A)
                if s % 3 == 2: j = np.argsort(rng.random((m, len(B))), 1)[:, :2]; Y = A + rng.choice([1., .7, .35], (m, 1)) * (B[j[:, 0]] - B[j[:, 1]]); lq = 0.
                else: g = (rng.random(m) + 1)**2 / 2; o = B[rng.integers(len(B), size=m)]; Y = o + g[:, None] * (A - o); lq = 5 * np.log(g)
                nl, nz = lp(Y); y = np.log(rng.random(m)) < nl + lq - l[a]; X[a] = np.where(y[:, None], Y, A); l[a] = np.where(y, nl, l[a]); z[a] = np.where(y, nz, z[a])
            if s < steps // 2 and s % 20 == 19:                # walkers left behind restart near good ones
                g = np.argsort(-l)[:24]; b = np.where(l < l.max() - 25)[0]
                if len(b): X[b] = X[rng.choice(g, len(b))] + rng.normal(size=(len(b), 6)) * .02; l[b], z[b] = lp(X[b])
        return X[np.argsort(-l)], float(z[l.argmax()])


def ztf_years_test(S, D, split=None, log=print):
    """Fit the first part (to day `split`; default: the first 60% of the weight), predict the rest, then fit everything."""
    F = YearFit(S, D); w = np.median(F.v['phi'], axis=(1, 2)); split = split if split is not None else float(F.day[np.searchsorted(np.cumsum(w), .6 * w.sum())]); a = F.day < split; rng = np.random.default_rng(2); out = dict(images=len(F.day), split_day=split); X, z = F.fit(a, log=log); F.sums(X[:1], a); sh = [F.sn((x, y))[0] for x in range(-42, 43, 3) for y in range(-42, 43, 3) if 8 < np.hypot(x, y) < 43]; out['first'] = dict(images=int(a.sum()), sn=round(z, 2), shifted_max=round(float(max(sh)), 2))
    F.sums(X[:1], ~a); G = [(x * .5, y * .5) for x in range(-3, 4) for y in range(-3, 4) if np.hypot(x, y) <= 3]; g = lambda o: max(F.sn((o[0] + x, o[1] + y))[0] for x, y in G); s = g((0, 0)); c = []
    while len(c) < 200:
        o = rng.uniform(-42, 42, 2)
        if 6 < np.hypot(*o) < 44: c.append(g(o))
    c = np.array(c); out['predicted'] = dict(images=int((~a).sum()), sn=round(float(s), 2), shifted_median=round(float(np.median(c)), 2), shifted_max=round(float(c.max()), 2), p=round(float((1 + (c >= s).sum()) / 201), 4)); X, z = F.fit(np.ones(len(a), bool), log=log); p = F.mu + X @ F.L.T; q = orbit.pack(F.fr, p, np.zeros(len(p))); u_, v = F.sums(X[:1], np.ones(len(a), bool)); fl = np.array([k.split('_')[3] for k in F.k])
    out['all'] = dict(sn=round(z, 2), elements={k: [round(float(v_[0]), 5), round(float(v_.std()), 5)] for k, v_ in q['el'].items()}, epoch_jd_tdb=float(q['jd'][0]), barycentric_icrf_state=q['bary'][0].tolist(), mags={k: [int((fl == k).sum()), round(float(25 + dict(zg=.5, zr=0., zi=-.2)[k] - 2.5 * np.log10(max(u_[fl == k].sum() / v[fl == k].sum(), 1e-6))), 2)] for k in sorted(set(fl))}); return out, p


# ------------------------------------------------------------------ Legacy Surveys exposures
def ccd_image(name, layer, cache):
    import archives as A
    from astropy.io import fits
    from astropy.wcs import WCS
    f = Path(cache) / f'{name}.fits'
    if not f.exists(): b = A.get(f'https://www.legacysurvey.org/viewer/image-data/{layer}/{name}', timeout=90).content; f.parent.mkdir(exist_ok=True, parents=True); f.write_bytes(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
    h = fits.open(f)[-1]; return h.data, WCS(h.header)


def snmap(a, w, ra, de, half):
    x, y = [int(round(float(v))) for v in w.all_world2pix(ra, de, 0)]; y0, x0 = max(0, y - half), max(0, x - half); s = np.array(a[y0:max(0, y + half + 1), x0:max(0, x + half + 1)], float)
    if min(s.shape) < 60: return None
    bad = ~np.isfinite(s) | (s == 0); s = np.where(bad, 0, s - np.median(s[~bad]) if (~bad).any() else 0); G = gaussian_filter(s, 1.7); sd = 1.48 * np.median(np.abs(G[~bad] - np.median(G[~bad]))) if (~bad).sum() > 999 else np.inf; yy, xx = np.indices(s.shape); r, d = w.all_pix2world(xx + x0, yy + y0, 0); return G / sd, r, d


def dig(C, rows, cache, maxhalf=200, nother=12, log=print):
    """For each exposure: sources of S/N >= 5 inside the 95% region that are below 3.5 at the same place on every other night,
    and how often the same test passes at 50 shifted places. At least three other nights are needed. In one image a source
    can be a cosmic ray or an asteroid: ask for a second night on the same orbit."""
    out = []
    for r in rows:
        try:
            site = 'decam' if r['image'].startswith('c4d') else 'kpno'; ra, de, L, W = C.middle(r['mjd'] + 45 / 86400, site); E, N = offsets(C.at(r['mjd'] + 45 / 86400, site), ra, de); near = legacy_at(ra, de, r['layer']); me = [q for q in near if q[1] == r['image']]
            if not me: out.append(dict(r, note='place not on a CCD of this exposure')); continue
            half = int(min(maxhalf, max(150, np.percentile(np.hypot(E, N), 97) / .262 + 60))); q = snmap(*ccd_image(me[0][0], r['layer'], cache), ra, de, half)
            if q is None: out.append(dict(r, note='edge')); continue
            sn, R, D = q; c = np.cos(np.radians(de)); X, Y = (R - ra) * c * 3600, (D - de) * 3600; inside = np.zeros(sn.shape, bool); px = [np.unravel_index(np.argmin((X - e)**2 + (Y - n)**2), X.shape) for e, n in zip(E[:300], N[:300]) if abs(e) < X.max() and abs(n) < Y.max()]
            for a in px: inside[a] = 1
            inside = binary_dilation(inside, iterations=5); ot = []
            for n_, ref in [q for q in near if q[1][4:10] != r['image'][4:10]][:nother]:
                try: m = snmap(*ccd_image(n_, r['layer'], cache), ra, de, half + 10)
                except Exception: continue
                if m is not None: ot.append(m)
            pk = []
            for a, b in zip(*np.where((sn == maximum_filter(sn, 7)) & (sn >= 5))):
                v = [m[0][g].max() for m in ot if (g := np.hypot((m[1] - R[a, b]) * c, m[2] - D[a, b]) * 3600 < .6).any()]
                if len(v) >= 3 and max(v) < 3.5: pk.append((a, b, float(sn[a, b]), float(max(v)), len(v)))
            rng = np.random.default_rng(1); cnt = 0
            for _ in range(50): dy, dx = rng.integers(-half // 2, half // 2, 2); cnt += any(0 <= a - dy < sn.shape[0] and 0 <= b - dx < sn.shape[1] and inside[a - dy, b - dx] for a, b, *_ in pk)
            hits = [dict(ra=float(R[a, b]), dec=float(D[a, b]), E=round(float(X[a, b]), 2), N=round(float(Y[a, b]), 2), sn=round(s, 1), other_nights_max=round(o, 1), other_images=n) for a, b, s, o, n in pk if inside[a, b]]
            out.append(dict(r, pred=[ra, de], region_arcmin=[round(L, 2), round(W, 2)], other_images=len(ot), transients_in_cutout=len(pk), hits=hits, shifted_places_passing=f'{cnt}/50'))
        except Exception as e: out.append(dict(r, note=f'{type(e).__name__}: {str(e)[:80]}'))
        log('  ', {k: out[-1].get(k) for k in ('image', 'day', 'region_arcmin', 'other_images', 'hits', 'shifted_places_passing', 'note') if out[-1].get(k) is not None}, flush=True)
    return out


# ------------------------------------------------------------------ driver
def run(d, mode, x, y, out, steps=(), log=print):
    from .clib import L
    from .stack import Field
    L.omp_set_num_threads(1); out = Path(out); out.mkdir(parents=True, exist_ok=True); steps = steps or ('orbit', 'sectors', 'known', 'archives', 'ztf', 'dig'); F = None
    def save(n, v): (out / f'{n}.json').write_text(json.dumps(v, indent=1, default=float)); return v
    have = lambda n: (out / f'{n}.json').exists()
    if not (out / 'orbit.pkl').exists():
        F = Field(d, mode); J = json.load(open(F.d / f'peaks_{mode}_fwd.json')); h = min((q for v in J.values() for q in v['hits']), key=lambda q: np.hypot(q['x'] - x, q['y'] - y)); assert np.hypot(h['x'] - x, h['y'] - y) < 3, 'no hit there'
        S = orbit.posterior(F, h, n=1000, steps=1500 if mode == 'fast' else 3000, log=log); pickle.dump((h, S), open(out / 'orbit.pkl', 'wb')); e = S['el']; save('orbit', dict(hit=h, summary=S['summary'], backward_share=float((e['i'] > 90).mean()), share_e_below_06=float((e['e'] < .6).mean())))
        log(json.dumps(S['summary']), flush=True)
    h, S = pickle.load(open(out / 'orbit.pkl', 'rb'))
    if 'sectors' in steps and not have('sectors'): save('sectors', orbit.predict(S, V=h.get('V', 22.), log=log))
    if 'known' in steps and not have('known'): log('known', json.dumps(save('known', known_step(F or Field(d, mode), h, S)), default=float)[:3000], flush=True)
    C = Cloud(S, lo=-650 if 'ztfyears' in steps else -1550, hi=1950) if {'archives', 'ztf', 'dig', 'ztfyears'} & set(steps) else None
    if 'archives' in steps and not have('archives'):
        mj0 = C.T0 - 2400000.5; size = {str(k): [round(v, 4) for v in C.middle(mj0 + k)] for k in (-365, -180, -90, -60, -32, -16, 0, 16, 32, 60, 90, 180, 365)}; z, b1 = ztf_list(C, 45, log); c, b2 = cadc_list(C, 200, log); l, b3, dd = legacy_list(C, log=log)
        save('archives', dict(mjd0=mj0, region=size, ztf=z, cadc=c, legacy=l, legacy_days=dd, no_answer=dict(ztf=b1, cadc=b2, legacy=b3))); log('ZTF', len(z), 'CADC', len(c), [(r['instrument'], r['filt'], round(r['day']), r['share']) for r in c][:20], 'Legacy', [(r['image'], round(r['day'])) for r in l], 'region arcmin by day', {k: v[2:] for k, v in size.items()}, flush=True)
    if 'ztf' in steps and not have('ztf'):
        A = json.load(open(out / 'archives.json')); D = Cloud(S, 8000, -60, 60, seed=3, h=2.); r = dict(rule=RULE)
        for w in WIN: r[f'{w:.0f}d'] = ztf_stack(D, [q for q in A['ztf'] if abs(q['day']) <= w], inject=(21.3, 21.6, 21.9, 22.2)); log(f'ZTF +-{w:.0f} d', json.dumps(r[f'{w:.0f}d']), flush=True)
        r['detection'] = any(v.get('p', 1) < .01 for v in r.values() if isinstance(v, dict)); save('ztf', r)
    if 'dig' in steps and not have('dig'): A = json.load(open(out / 'archives.json')); save('dig', dig(C, A['legacy'], out / 'ccd', log=log))
    if 'ztfyears' in steps and not have('ztfyears'):
        f = out / 'ztf_years_list.json'
        if not f.exists(): L, bad = ztf_years(C, log=log); f.write_text(json.dumps(L)); log('ZTF images', len(L), 'no answer for days', bad, flush=True)
        r, p = ztf_years_test(S, ztf_cutouts(C, json.load(open(f)), out / 'ztf_cut.npz', log=log), log=log); pickle.dump(p, open(out / 'ztf_orbit.pkl', 'wb')); save('ztfyears', r); log(json.dumps(r), flush=True)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]; run(a[0], a[1], float(a[2]), float(a[3]), a[4], tuple(a[5:]))
