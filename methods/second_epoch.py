"""Where are the objects of a first-epoch CCD when TESS looks again? Geometry only, no images.

A synthetic population (a log-uniform 6-70 au, e uniform 0-0.5, inclination sin(i) exp(-i^2/2/15^2), uniform angles) is moved as
two-body orbits. For every first-epoch field of FIELDS.csv: objects on the CCD at mid-sector with 6-18 (fast) or 1-6 px/day (slow),
then the CCDs of later sectors that hold them at mid-sector. python -m methods.second_epoch"""
import search, csv, json, sys, time, numpy as np
from concurrent.futures import ThreadPoolExecutor
from search import orbit, known, fields          # orbit extends sector_days beyond Sector 55
from search.known import sky2pix, wcs_of, GMS
LATER = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '27-60').split('-')]
N = 4_000_000


def pop(n, seed=1):
    r = np.random.default_rng(seed); a = np.exp(r.uniform(np.log(6), np.log(70), n)); e = r.uniform(0, .5, n); g = np.linspace(0, np.pi / 2, 2000); p = np.sin(g) * np.exp(-np.rad2deg(g)**2 / 2 / 15**2); c = np.cumsum(p); i = np.interp(r.uniform(0, 1, n), c / c[-1], g)
    O, w, M = r.uniform(0, 2 * np.pi, (3, n)); return a, e, i, O, w, M


def pos(P, dt):
    a, e, i, O, w, M = P; M = (M + np.sqrt(GMS / a**3) * dt); E = M + e * np.sin(M)
    for _ in range(6): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E); cw, sw, cO, sO, ci, si = np.cos(w), np.sin(w), np.cos(O), np.sin(O), np.cos(i), np.sin(i)
    X = (cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y; Y = (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y; Z = si * sw * x + si * cw * y
    ce, se = np.cos(known.EPS), np.sin(known.EPS); return np.stack([X, ce * Y - se * Z, se * Y + ce * Z])


def sky(P, T, T0):
    R, _ = fields.earth(T); D = pos(P, T - T0) - R[:, None]; d = np.sqrt((D**2).sum(0)); return np.rad2deg(np.arctan2(D[1], D[0])) % 360, np.rad2deg(np.arcsin(D[2] / d)), d


if __name__ == '__main__':
    F = [r for r in csv.DictReader(open('FIELDS.csv')) if int(r['sector']) <= 26]; m = known.mids(); T0 = m[13]; P = pop(N); t0 = time.time()
    J = [(s, 1, k) for s in range(LATER[0], LATER[1] + 1) for k in range(1, 5)] + [(s, 2, k) for s in range(LATER[0], LATER[1] + 1) for k in range(1, 5)] + [(int(r['sector']), int(r['cam']), int(r['ccd'])) for r in F]
    with ThreadPoolExecutor(8) as p: H = dict(zip(J, p.map(lambda j: known.field(*j), J)))
    print('headers', len(H), f'{time.time()-t0:.0f} s', flush=True); W = {j: wcs_of(h) for j, h in H.items()}; res = []; A = {}
    for s in sorted({int(r['sector']) for r in F}):
        ra, dec, _ = sky(P, m[s], T0); r2, d2, _ = sky(P, m[s] + 1, T0); mu = np.hypot(((r2 - ra + 180) % 360 - 180) * np.cos(np.deg2rad(dec)), d2 - dec) * 3600 / 21
        for r in [r for r in F if int(r['sector']) == s]:
            j = (s, int(r['cam']), int(r['ccd'])); n = np.cos(np.deg2rad(dec - float(r['dec']))) > .98; n &= np.cos(np.deg2rad(ra - float(r['ra']))) > (.9 if abs(float(r['dec'])) < 60 else -2); q = np.where(n)[0]; x, y = sky2pix(W[j], ra[q], dec[q]); q = q[(x > 0) & (x < 2047) & (y > 0) & (y < 2047)]; A[j] = q, mu[q]
    print('first epoch done', f'{time.time()-t0:.0f} s', {k: len(v[0]) for k, v in list(A.items())[:3]}, flush=True); allq = np.unique(np.concatenate([v[0] for v in A.values()])); S = tuple(x[allq] for x in P); ix = {j: (np.searchsorted(allq, v[0]), v[1]) for j, v in A.items()}
    hit = {}
    for s in range(LATER[0], LATER[1] + 1):
        ra, dec, _ = sky(S, m[s], T0)
        for c in (1, 2):
            for k in range(1, 5):
                h = np.zeros(len(allq), bool); C = known.sky2unit if 0 else None; cr = H[s, c, k]['header']; near = np.where(np.sin(np.deg2rad(dec)) * np.sin(np.deg2rad(cr['CRVAL2'])) + np.cos(np.deg2rad(dec)) * np.cos(np.deg2rad(cr['CRVAL2'])) * np.cos(np.deg2rad(ra - cr['CRVAL1'])) > np.cos(np.deg2rad(20)))[0]
                if len(near): x, y = sky2pix(W[s, c, k], ra[near], dec[near]); h[near] = (x > 0) & (x < 2047) & (y > 0) & (y < 2047)
                hit[s, c, k] = h
    for j, (q, mu) in A.items():
        i, mu = ix[j]
        for lab, lo, hi in (('fast', 6, 18), ('slow', 1, 6)):
            z = i[(mu >= lo) & (mu < hi)]
            if len(z) < 50: continue
            f = sorted(((hit[k][z].mean(), k) for k in hit), reverse=True); same = [(v, k) for v, k in f if k[0] == j[0] + 26 and k[1] == j[1] and k[2] == j[2]]; c1 = {s: sum(v for v, k in f if k[0] == s and k[1] == 1) for s in {k[0] for k in hit}}
            res.append(dict(field=j, range=lab, n=len(z), same_ccd=float(same[0][0]) if same else None, best=[(round(float(v), 3), k) for v, k in f[:4]], best_sector_cam1=max((round(float(v), 3), s) for s, v in c1.items())))
    json.dump(res, open('methods/second_epoch.json', 'w'), default=int)
    import re; L = [(int(r['sector']), int(r['cam']), int(r['ccd']), r['group']) for r in csv.DictReader(open(sys.argv[2] if len(sys.argv) > 2 else 'FIELDS.csv')) if int(r['sector']) > 26]; U = np.zeros(len(allq), bool); g12 = [j for j in A if j[0] <= 13]
    for lab, lo, hi in (('fast', 6, 18), ('slow', 1, 6)):
        z = {j: ix[j][0][(ix[j][1] >= lo) & (ix[j][1] < hi)] for j in g12}; un = sorted({k[:3] for k in L}); u = np.any([hit[k] for k in un], 0)
        one = [np.mean(u[z[j]]) for j in g12]; print(f'{lab}: southern first-epoch fields {len(g12)}; share of their objects seen in ANY of the {len(un)} listed later fields: median {np.median(one):.2f}, mean {np.mean(one):.2f}, by group', {g: round(float(np.mean([np.mean(np.any([hit[k[:3]] for k in L if k[3] == g], 0)[z[j]]) for j in g12])), 2) for g in sorted({k[3] for k in L})})
        # greedy choice: which later fields bring most second looks
        cov = np.zeros(len(allq), bool); w = np.zeros(len(allq)); 
        for j in g12: w[z[j]] = 1
        out = []
        for _ in range(24): b = max((k for k in hit if k[0] <= 55), key=lambda k: w[hit[k] & ~cov].sum()); cov |= hit[b]; out.append((b, round(float((w * cov).sum() / w.sum()), 2)))
        print('  greedy order of later fields and cumulative share:', out)
    # partners of the northern first-epoch fields, best first; an object counts once per later field pair it adds
    north = [j for j in A if j[0] > 13]; w = np.zeros(len(allq)); 
    for lo, hi in ((6, 18), (1, 6)):
        z = np.concatenate([ix[j][0][(ix[j][1] >= lo) & (ix[j][1] < hi)] for j in north]); w[z] += .5 / len(z)
    cov = np.zeros(len(allq), bool); O = []
    for _ in range(40):
        b = max((k for k in hit if k[0] <= 55), key=lambda k: w[hit[k] & ~cov].sum()); cov |= hit[b]; part = sorted(((hit[b][ix[j][0]].mean(), j) for j in north), reverse=True)[:3]
        O.append((*b, round(float(w[cov].sum()), 3), ' '.join(f'{j[0]}/{j[1]}-{j[2]}:{v:.2f}' for v, j in part if v > .02)))
    c = csv.writer(open('methods/north_partners.csv', 'w')); c.writerow(['sector', 'cam', 'ccd', 'cumulative_share', 'first_epoch_fields_it_serves']); c.writerows(O); print('north, first-epoch fields', len(north), 'after 12, 24, 40 later fields', O[11][3], O[23][3], O[39][3])
    for lab in ('fast', 'slow'):
        q = [r for r in res if r['range'] == lab]; a = np.array([r['same_ccd'] for r in q if r['same_ccd'] is not None]); print(f"{lab}: {len(q)} first-epoch fields. Share seen again on the SAME CCD 26 sectors later: median {np.median(a):.2f}, max {a.max():.2f} ({len(a)} fields). Best single later CCD: median {np.median([r['best'][0][0] for r in q]):.2f}. All 4 CCDs of camera 1 in the best later sector: median {np.median([r['best_sector_cam1'][0] for r in q]):.2f}")
        for r in q[:40:4]: print('  ', r['field'], r['n'], 'same', r['same_ccd'], 'best', r['best'][:3], 'best sector', r['best_sector_cam1'])
