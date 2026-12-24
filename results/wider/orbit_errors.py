"""Orbit errors against truth: the test at the end of PLAN.md in this folder.

    python results/wider/orbit_errors.py RECORDS.pkl WORKDIR [out.json]

RECORDS.pkl: saved field records of all branches, {(sector, cam, ccd, mode): (group, branch, path, record)}.
Choices PLAN.md leaves open, written here before the first fit:
 - Object list: MPCORB U 0-2 and 2 or more oppositions. Comets have no U there and are left out.
 - Peaks: forward, 'good', z >= 7.5, matched to the object in the record. One peak per sector, the highest z.
   Three or more sectors: the two with the highest z.
 - Fit: link.fit() of origin/methods as it is, with the errors of from_peak.py (6 arcsec, 1 arcsec/day).
   Every fit counts, also one that the tool's verdict() would not call a link.
 - Bin times are not in the records: 41 equal steps, centred on tref, over the length of the sector.
 - Formal error: covariance of the fit (with the tool's weak prior) carried linearly to the sky. The number is
   |sky offset| / sqrt(var_east + var_north). The Mahalanobis distance is stored as a second measure.
 - Place seen from the Earth's centre, for the fit and for Horizons: TESS has no ephemeris that far ahead.
   The planet table of the tool is made longer for this; nothing else in the tool is changed.
 - Alphabetical: plain string order of the MPC name. Objects 1, 3, 5... set k; objects 2, 4, 6... test it.
Added at 17:28 UTC, AFTER the result of the above (variant "methods") was seen: variant "tools_c", the corrected
from_peak.py of tools/c. It builds the path in the frame of the search tile and uses errors measured on injections
(4 arcsec, 0.5 arcsec/day for z 7.5 to 12; 3 and 0.3 above). link.py is the same. This is a second look.
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ[v] = '1'
import gzip, json, pickle, re, subprocess, sys, time, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from search import known, geom
YEARS = (1, 3, 7); TOOL = 'origin/methods'


def tool(work):
    d = work / 'linktool'; d.mkdir(parents=True, exist_ok=True); (work / 'cache').mkdir(exist_ok=True); os.environ['LINK_CACHE'] = str(work / 'cache')
    for f in ('ephem.py', 'link.py'):
        s = subprocess.run(['git', 'show', f'{TOOL}:methods/linktool/{f}'], capture_output=True, text=True, cwd=ROOT, check=True).stdout
        if f == 'ephem.py':
            for a, b in (('T1 + 60, 1.0)', 'T1 + 2400, 1.0)'), ('np.arange(T0, T1 + .1, 0.25)', 'np.arange(T0, T1 + 2340, 0.25)')):
                assert s.count(a) == 1; s = s.replace(a, b)
        (d / f).write_text(s)
    b = work / 'cache' / 'de440s.bsp'
    if not b.exists(): b.symlink_to(known.CACHE / 'de440s.bsp')
    sys.path.insert(0, str(d)); import ephem, link
    return ephem, link


def select(recs):
    M = {}
    for l in gzip.open(known.CACHE / 'MPCORB.DAT.gz', 'rt', errors='ignore'):
        if len(l) >= 194: M[re.sub(r'\s+', ' ', l[166:194].strip())] = (l[105:106].strip(), l[123:126].strip(), l[127:136].strip())
    best = {}
    for k, (g, b, p, r) in recs.items():
        for h in r['peaks']['fwd']:
            if not (h['good'] and h['z'] >= 7.5): continue
            for q in h.get('known', []):
                d = best.setdefault(q['name'], {})
                if k[0] not in d or h['z'] > d[k[0]]['z']: d[k[0]] = dict(h, key=k, tref=r['tref'], group=g)
    out = {}
    for n in sorted(best):
        m = M.get(n)
        if len(best[n]) < 2 or not m or m[0] not in ('0', '1', '2') or int(m[1] or 0) < 2: continue
        two = sorted(best[n].values(), key=lambda h: -h['z'])[:2]
        out[n] = dict(U=int(m[0]), opp=int(m[1]), arc=m[2], peaks=sorted(two, key=lambda h: h['tref']))
    return out


def track(h, link, ephem, variant):
    """As from_peak.convert, with bin times rebuilt."""
    s, c, ccd, mode = h['key']; fd = known.field(s, c, ccd); w = known.wcs_of(fd)
    half = (fd['t1'] - fd['t0']) / 2; t = h['tref'] + np.linspace(-half, half, 41)
    helio = lambda x: ephem.tess(np.atleast_1d(x) + 2457000.) - np.stack([np.interp(np.atleast_1d(x) + 2457000., ephem.PT, ephem.PP[:, 0, i]) for i in range(3)], 1)
    cx, cy, sig = (h['x'], h['y'], (6., 1.)) if variant == 'methods' else (h['tx'] + 128, h['ty'] + 128, (4., .5) if h['z'] < 12 else (3., .3))
    T = geom.Tile(w, cx, cy, t, lambda x: helio(x)[0] if np.ndim(x) == 0 else helio(x), h['tref'])
    q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]
    sk = w.all_pix2world(q, 0); u = link.unit(sk[:, 0], sk[:, 1])
    tb = t + 2457000.; ts = tb - (ephem.tess(tb) * T.n).sum(1) / link.C
    f = link.frame_at(*sk[20]); y = link.plane(u, f); g = np.linspace(ts[0], ts[-1], link.NLINE)
    yg = np.stack([np.interp(g, ts, y[:, i]) for i in (0, 1)], 1); k = np.polyfit(g - g.mean(), yg, 1)
    v = f[2] + k[1] @ f[:2]; v /= np.linalg.norm(v)
    return dict(id=f's{s}-{c}-{ccd}', sector=s, line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(v[1], v[0])) % 360), dec=float(np.degrees(np.arcsin(v[2]))),
                rate_ra=float(k[0][0] * link.AS), rate_dec=float(k[0][1] * link.AS), sigma_pos=sig[0], sigma_rate=sig[1])), float(np.abs(q[[0, -1]] - np.array(h['ends'])).max())


def _hz(desig, a, b, step, center):
    """known.horizons with another observer place: only CENTER of its query is replaced."""
    g = dict(known.horizons.__globals__); get0 = known.get
    g['get'] = lambda url, q, **k: get0(url, dict(q, CENTER=f"'{center}'"), **k)
    return types.FunctionType(known.horizons.__code__, g, 'horizons', known.horizons.__defaults__)(desig, False, a, b, step)


def one(name, o, ephem, link, variant):
    TR, ends = zip(*[track(h, link, ephem, variant) for h in o['peaks']]); TR = list(TR); AS = link.AS
    f = link.fit(TR)
    if f is None: return dict(name=name, fail='no fit')
    D = link.Data(TR); p = np.array(f['par']); r0 = D.res(p); I = np.eye(6) * link.STEP
    J = np.stack([(D.res(p + I[k]) - r0) / link.STEP[k] for k in range(6)], 1); cov = np.linalg.pinv(J.T @ J)
    A = o['truth']; t = A[0] + 2457000.; obs = ephem.earth(t)
    m = lambda p: link.model(p, D.F, D.o0, D.t0, t, obs, link.PT[0], link.PP, link.MASS)
    U = m(p); dU = [(m(p + I[k]) - U) / link.STEP[k] for k in range(6)]; off = {}
    for i, y in ((0, 1), (1, 3), (3, 7)):
        F = link.frame_at(np.degrees(np.arctan2(U[i, 1], U[i, 0])), np.degrees(np.arcsin(U[i, 2]))); G = np.stack([F[:2] @ d[i] for d in dU], 1)
        S = G @ cov @ G.T * AS ** 2; e = link.plane(link.unit(A[1, i:i + 1], A[2, i:i + 1]), F)[0] * AS
        off[y] = dict(offset_arcsec=round(float(np.hypot(*e)), 1), formal_arcsec=round(float(np.sqrt(np.trace(S))), 1), ratio=round(float(np.hypot(*e) / np.sqrt(np.trace(S))), 4),
                      mahalanobis=round(float(np.sqrt(e @ np.linalg.solve(S, e))), 3))
    tk = []
    for T, B in zip(TR, o['sector_truth']):                  # how good the two input lines really are
        L = T['line']; F = link.frame_at(L['ra'], L['dec']); y = link.plane(link.unit(B[1], B[2]), F) * AS; x = B[0] + 2457000. - (L['start'] + L['stop']) / 2; k = np.polyfit(x, y, 1)
        tk.append(dict(pos_arcsec=[round(float(-v), 2) for v in k[1]], rate_arcsec_day=[round(float(a - b), 3) for a, b in zip((L['rate_ra'], L['rate_dec']), k[0])]))
    return dict(name=name, U=o['U'], opp=o['opp'], sectors=[h['key'][0] for h in o['peaks']], modes=[h['key'][3] for h in o['peaks']], z=[round(h['z'], 1) for h in o['peaks']],
                verdict=link.verdict(f), chi2=round(f['chi2'], 2), dof=f['dof'], r_fit=round(f['r'], 2), sigma_r=round(f['sigma_r'], 2), r_true=round(float(o['sector_truth'][0][4].mean()), 2), a=round(f['a'], 1), e=round(f['e'], 3), track_minus_truth=tk, path_end_diff_px=[round(x, 2) for x in ends], years=off)


def main():
    recs = pickle.load(open(sys.argv[1], 'rb')); work = Path(sys.argv[2]).resolve(); ephem, link = tool(work); O = select(recs); names = list(O)
    print(len(names), 'objects', time.strftime('%H:%M:%S'), flush=True)
    keys = sorted({h['key'][:3] for o in O.values() for h in o['peaks']}); print(len(keys), 'headers', flush=True)
    known.sector_days()
    with ThreadPoolExecutor(2) as ex: fds = dict(zip(keys, ex.map(lambda k: known.field(*k), keys)))
    print('headers done', time.strftime('%H:%M:%S'), flush=True)
    orb = known.load_orbits(); des = dict(zip(orb['name'].tolist(), orb['desig'].tolist())); del orb; hf = work / 'horizons.pkl'; HZ = pickle.load(open(hf, 'rb')) if hf.exists() else {}
    jobs = []
    for n, o in O.items():
        t = o['peaks'][1]['tref']; jobs.append((n, 'far', (t + 365.25, t + 7 * 365.25, '3'), '500@399'))
        for i, h in enumerate(o['peaks']):
            fd = fds[h['key'][:3]]; half = (fd['t1'] - fd['t0']) / 2; jobs.append((n, i, (h['tref'] - half, h['tref'] + half, '8'), '500@-95'))
    todo = [j for j in jobs if j[:2] not in HZ]
    with ThreadPoolExecutor(3) as ex:
        for i, (j, A) in enumerate(zip(todo, ex.map(lambda j: _hz(des[j[0]], *j[2], j[3]), todo))):
            HZ[j[:2]] = A
            if i % 30 == 0: print('Horizons', i, len(todo), time.strftime('%H:%M:%S'), flush=True); pickle.dump(HZ, open(hf, 'wb'))
    pickle.dump(HZ, open(hf, 'wb'))
    for n in names: O[n]['truth'] = HZ[n, 'far']; O[n]['sector_truth'] = [HZ[n, 0], HZ[n, 1]]
    V = {v: judge(v, O, ephem, link) for v in ('methods', 'tools_c')}
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).with_suffix('.json')
    out.write_text('{"summary": ' + json.dumps({v: x[0] for v, x in V.items()}, indent=1) + ',\n"objects": {' + ',\n'.join(f'"{v}": [\n' + ',\n'.join(json.dumps(z) for z in x[1]) + '\n]' for v, x in V.items()) + '}}\n')


def judge(variant, O, ephem, link):
    res = []; names = list(O)
    for i, n in enumerate(names):
        x = dict(name=n, fail='no Horizons answer') if any(z is None for z in (O[n]['truth'], *O[n]['sector_truth'])) else one(n, O[n], ephem, link, variant)
        x['half'] = 'k' if i % 2 == 0 else 'test'; res.append(x)
    ok = [x for x in res if 'years' in x]; pick = lambda half, m='ratio', ys=YEARS: np.array([x['years'][y][m] for x in ok if x['half'] == half for y in ys])
    k = float(np.quantile(pick('k'), .68)); fr = float((pick('test') <= k).mean()); nt = sum(x['half'] == 'test' for x in ok)
    km = float(np.quantile(pick('k', 'mahalanobis'), .68))
    S = dict(objects=len(names), failed=[x for x in res if 'fail' in x], n_k_half=sum(x['half'] == 'k' for x in ok), n_test_half=nt, k=round(k, 3), test_fraction=round(fr, 4),
             result='no test' if nt < 6 else 'pass' if .55 <= fr <= .80 else 'fail',
             per_year={y: dict(k_half_68=round(float(np.quantile(pick('k', ys=(y,)), .68)), 3), test_fraction=round(float((pick('test', ys=(y,)) <= k).mean()), 3),
                               median_offset_arcsec=float(np.median([x['years'][y]['offset_arcsec'] for x in ok])), median_formal_arcsec=float(np.median([x['years'][y]['formal_arcsec'] for x in ok]))) for y in YEARS},
             second_measure_mahalanobis=dict(k=round(km, 3), test_fraction=round(float((pick('test', 'mahalanobis') <= km).mean()), 4)), verdicts={v: sum(x['verdict'] == v for x in ok) for v in {x['verdict'] for x in ok}})
    print(variant, json.dumps(S, indent=1), flush=True); return S, res


if __name__ == '__main__': main()
