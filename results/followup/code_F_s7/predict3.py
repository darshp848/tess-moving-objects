"""Session F, T3 step 1 (no pixels, no source lists): predicted place of each TNO-8 branch orbit of a peak in every DECam
exposure of NSC DR2 that can hold it. predict3.py PEAK [elements-json]   -> W/pred_PEAK.pkl, results/followup/s0007_1_4_F_pred_PEAK.json"""
import sys, json, pickle, numpy as np, cloud as c, t8
from tap import q
from search import orbit, known
from astropy.coordinates import EarthLocation
from astropy.time import Time
import astropy.units as u
W = t8.W; CTIO = EarthLocation.from_geodetic(-70.8065 * u.deg, -30.1690 * u.deg, 2207 * u.m)
LIM = dict(g=23.3, r=22.6, i=22.3, z=22.0)
def site(mjd_utc):
    """barycentric position of CTIO (au) and JD TDB"""
    t = Time(mjd_utc, format='mjd', scale='utc'); jd = t.tdb.jd; e = (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU
    return e + CTIO.get_gcrs_posvel(t)[0].xyz.to_value(u.au), jd
def exposures():
    f = W + 'nsc_exp_all.json'
    try: return json.load(open(f))
    except Exception: pass
    r = q("SELECT exposure,instrument,ra,dec,mjd,filter,exptime,depth95,depth10sig,fwhm,zpterm FROM nsc_dr2.exposure WHERE ra BETWEEN 103 AND 125 AND dec BETWEEN -4 AND 11 ORDER BY mjd"); json.dump(r, open(f, 'w')); return r
def samples(T, el, n=2000, box=t8.BOX):
    out = {}
    for b in t8.BR:
        s = T.sample(el, *b, n=3 * n, seed=5, box=box); d = s['chi'] - T.chi_lin
        if not (d <= 9.21).any(): continue
        w = np.exp(-(s['chi'] - s['chi'].min()) / 2); w[~np.isfinite(w)] = 0; k = np.random.default_rng(6).choice(len(w), n, p=w / w.sum()); out[t8.name(b)] = dict(bary=s['bary'][k], jd=s['jd'][k], el={a: v[k] for a, v in s['el'].items()}, dchi2_min=float(d.min()))
    return out
if __name__ == '__main__':
    pk = sys.argv[1]; nm, x, sec = c.PEAKS[pk]; T = t8.Track(sec, c.track(nm, x)[0]); el = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else t8.TNO8; box = el.pop('box', t8.BOX) if isinstance(el, dict) else t8.BOX
    E = [e for e in exposures() if e['instrument'] == 'c4d']; S = samples(T, el, box=box); rows = []; P = {}
    print(pk, 'branches', {b: round(s['dchi2_min'], 1) for b, s in S.items()}, 'exposures in the wide box', len(E), flush=True)
    for b, s in S.items():
        mj = np.array([float(e['mjd']) + float(e['exptime']) / 2 / 86400 for e in E]); O = orbit.Orbits(s['bary'], s['jd'], mj.min() + 2400000.5 - 8, max(mj.max() + 2400000.5, s['jd'].max()) + 8, h=4.)
        for e, m in zip(E, mj):
            ob, jd = site(m); U = O.seen(jd, ob)[0]; ra, de = known.unit2sky(U); a, d = float(np.median(ra)), float(np.median(de)); cd = np.cos(np.radians(d))
            sep = np.hypot((a - float(e['ra'])) * cd, d - float(e['dec']))
            if sep > 1.15: continue
            X = np.array([(ra - a) * cd, de - d]) * 3600; C = np.cov(X) + np.eye(2); wv = np.sqrt(np.linalg.eigvalsh(C)); d5 = float(e['depth10sig']) + 0.75; f = e['filter'][:1]
            r = dict(branch=b, exposure=e['exposure'], mjd_mid=round(float(m), 5), filter=e['filter'], exptime=float(e['exptime']), depth5=round(d5, 2), fwhm=round(float(e['fwhm']), 2), counts=bool(f in LIM and d5 >= LIM[f]), ra=round(a, 5), dec=round(d, 5), cov=[[round(float(v), 2) for v in row] for row in C], axes=[round(float(wv[1]), 1), round(float(wv[0]), 1)], area95=round(float(np.pi * 5.99 * wv[0] * wv[1])), sep_deg=round(float(sep), 3))
            rows.append(r); P[(b, e['exposure'])] = (ra.astype('f8'), de.astype('f8'))
    # exposures that CADC SSOIS lists for the branch orbits and NSC DR2 does not hold (after autumn 2019, or left out): depth unknown until pixels are read
    import os, re
    if os.path.exists(W + f'ssois_{pk}.json'):
        have = {r['exposure'][:17] for r in rows}; X = {}
        for b, v in json.load(open(W + f'ssois_{pk}.json')).items():
            for r in v['rows']:
                m = re.match(r'(c4d_\d{6}_\d{6})', r['Image'])
                if r['Telescope/Instrument'] == 'CTIO-4m/DECam' and m and m.group(1) not in have: X[m.group(1)] = (float(r['MJD']), r['Filter'], float(r['Exptime'] or 0))
        for b, s in S.items():
            mj = np.array([v[0] for v in X.values()]); O = orbit.Orbits(s['bary'], s['jd'], min(mj.min() + 2400000.5, s['jd'].min()) - 8, max(mj.max() + 2400000.5, s['jd'].max()) + 8, h=4.)
            for (k, (m, f, ex)) in X.items():
                ob, jd = site(m); U = O.seen(jd, ob)[0]; ra, de = known.unit2sky(U); a, d = float(np.median(ra)), float(np.median(de)); cd = np.cos(np.radians(d)); Xs = np.array([(ra - a) * cd, de - d]) * 3600; C = np.cov(Xs) + np.eye(2); wv = np.sqrt(np.linalg.eigvalsh(C))
                rows.append(dict(branch=b, exposure=k, mjd_mid=round(m, 5), filter=f, exptime=ex, depth5=None, fwhm=None, counts=None, ra=round(a, 5), dec=round(d, 5), cov=[[round(float(v), 2) for v in row] for row in C], axes=[round(float(wv[1]), 1), round(float(wv[0]), 1)], area95=round(float(np.pi * 5.99 * wv[0] * wv[1])), sep_deg=None, source='ssois')); P[(b, k)] = (ra.astype('f8'), de.astype('f8'))
    rows.sort(key=lambda r: (r['mjd_mid'], r['branch'])); pickle.dump((S, P, rows), open(W + f'pred_{pk}.pkl', 'wb')); json.dump(rows, open(f'/home/user/wt-s7/results/followup/s0007_1_4_F_pred_{pk}.json', 'w'), indent=0)
    ex = sorted({r['exposure'] for r in rows}); print(len(ex), 'exposures within 1.15 deg of a branch place;', len({r['exposure'] for r in rows if r['counts']}), 'deep enough')
    for r in rows:
        if r['branch'] == rows[0]['branch'] or 1: print(r['branch'], r['exposure'][:17], r['mjd_mid'], r['filter'], r['exptime'], 'd5', r['depth5'], {True: 'counts', False: 'shallow', None: 'depth-from-pixels'}[r['counts']], 'RA %.5f Dec %.5f' % (r['ra'], r['dec']), 'axes', r['axes'], 'area', r['area95'], 'off-centre', r['sep_deg'])
