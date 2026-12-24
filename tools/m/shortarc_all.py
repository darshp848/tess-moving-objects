"""shortarc.py for a whole table of peaks (KNOWN.csv of session K): is an unmatched peak a one-opposition object whose place along its orbit is wrong?

  cd CODE worktree; python shortarc_all.py KNOWN.csv OUT.csv [zmin] [all]          'all' also runs peaks that already have a match (a test of the method)

Each one-opposition body beyond 5 au is moved along its orbit by up to 900 days. Match: under 10 arcmin off its path, motion within
max(8 arcsec/day, 10%), written with off (arcmin) and dt (days). chance = mean number of such matches at 40 other places on the same
ecliptic latitude (0.4 to 8 deg away) x off/10 x |dt|/900, with off at least 0.3 and dt at least 30. Rule set before the first run
on other fields: "probable" below 0.003, "possible" below 0.03.
"""
import csv, gzip, sys, numpy as np
sys.path.insert(0, '.')
from search import known
zmin = float(sys.argv[3]) if len(sys.argv) > 3 else 7.5; ALL = 'all' in sys.argv; GM = known.GMS; z = np.load(known.CACHE / 'orbits.npz'); z = {k: z[k] for k in ('name', 'kind', 'H')}; EC = np.radians(23.43928)
arc = {}
for L in gzip.open(known.CACHE / 'MPCORB.DAT.gz', 'rt', errors='replace'):
    if len(L) > 195 and L[92:103].strip().replace('.', '').isdigit() and float(L[92:103]) > 5 and L[123:126].strip() in ('1', ''): arc[L[166:194].strip()] = L[127:136].strip()
rows = [q for q in csv.DictReader(open(sys.argv[1])) if float(q['z']) >= zmin and q['passed_cuts'] == '1' and q['ra'] and (ALL or not q['best_match'])]; GR = np.arange(-900, 901, 10.); out = []; isarc = np.array([str(k) in arc for k in z['name']])
print(len(rows), 'peaks,', isarc.sum(), 'one-opposition bodies', flush=True)
e2 = lambda ra, de: (np.degrees(np.arctan2(np.sin(ra) * np.cos(EC) + np.tan(de) * np.sin(EC), np.cos(ra))), np.degrees(np.arcsin(np.sin(de) * np.cos(EC) - np.cos(de) * np.sin(EC) * np.sin(ra))))
def q2(l, b): return np.degrees(np.arctan2(np.sin(l) * np.cos(EC) - np.tan(b) * np.sin(EC), np.cos(l))) % 360, np.degrees(np.arcsin(np.sin(b) * np.cos(EC) + np.cos(b) * np.sin(EC) * np.sin(l)))


for sec in sorted({int(q['field'][1:5]) for q in rows}):
    if not (known.CACHE / f'state_s{sec:04}.npy').exists(): print('sector', sec, 'skipped: orbits not integrated here', flush=True); continue
    try: S = np.asarray(known.states(sec)); T0 = known.mids()[sec]; O = known.tess(sec)
    except Exception as x: print('sector', sec, 'skipped:', str(x)[:100], flush=True); continue
    sun = np.concatenate([k.ravel() for k in known.sun_state(T0)]); P = S[:3] - sun[:3, None]; V = S[3:] - sun[3:, None]; r = np.linalg.norm(P, axis=0); a = 1 / (2 / r - (V ** 2).sum(0) / GM)
    f = np.where((r > 5) & (a > 5) & (z['kind'] != 1) & isarc)[0]; nm = z['name'][f]; H = z['H'][f]; P, V, a, r = P[:, f], V[:, f], a[f], r[f]
    n = np.sqrt(GM / a ** 3); h = np.cross(P.T, V.T).T; ev = np.cross(V.T, h.T).T / GM - P / r; e = np.linalg.norm(ev, axis=0); A = ev / e; B = np.cross(h.T, A.T).T; B /= np.linalg.norm(B, axis=0); E0 = np.arctan2((P * V).sum(0) / np.sqrt(GM * a), 1 - r / a); M0 = E0 - e * np.sin(E0)
    Q = [q for q in rows if int(q['field'][1:5]) == sec]; tr = np.median([float(q['btjd']) for q in Q]); o = [O(t).ravel() - sun[:3] for t in (tr - .5, tr + .5, tr)]; ST = []
    for g in GR:
        M = M0 + n * g; E = M + e * np.sin(M)
        for _ in range(12): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        c, s = np.cos(E), np.sin(E); b = np.sqrt(1 - e ** 2); X = a * ((c - e) * A + b * s * B); W = a * n / (1 - e * c) * (-s * A + b * c * B); K = []
        for oo, t in zip(o, (tr - .5, tr + .5, tr)): Y = X + W * (t + 2457000 - T0); d = np.linalg.norm(Y - oo[:, None], axis=0); U = Y - W * d / known.CLIGHT - oo[:, None]; K.append(known.unit2sky(U / np.linalg.norm(U, axis=0)) + (d,))
        ST.append((K[2][0], K[2][1], ((K[1][0] - K[0][0] + 180) % 360 - 180) * np.cos(np.radians(K[2][1])) * 3600, (K[1][1] - K[0][1]) * 3600, K[2][2], np.linalg.norm(X, axis=0)))
    ALLB = [np.array(k) for k in zip(*ST)]; LAT = e2(np.radians(ALLB[0]), np.radians(ALLB[1]))[1]

    def match(ra, de, mv, t):
        x = ((RA - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 60 + MX * (t - tr) / 60; y = (DE - de) * 60 + MY * (t - tr) / 60; g, i = np.where((np.hypot(x, y) < 25) & (np.hypot(MX - mv[0], MY - mv[1]) < max(8, .1 * np.hypot(*mv)))); best = {}
        for g, i in zip(g, i):
            sp = np.hypot(MX[g, i], MY[g, i]); u = MX[g, i] / sp, MY[g, i] / sp; al = x[g, i] * u[0] + y[g, i] * u[1]; cr = abs(x[g, i] * u[1] - y[g, i] * u[0])
            if abs(al) < 20 and cr < 10 and (i not in best or cr + abs(al) < best[i][0]): best[i] = (cr + abs(al), cr, g)
        return best
    for q in Q:
        ra, de, t = float(q['ra']), float(q['dec']), float(q['btjd']); sp = float(q['speed_px_day']) * 21.; pa = np.radians(float(q['pa_deg'])); mv = sp * np.sin(pa), sp * np.cos(pa); l, b = e2(np.radians(ra), np.radians(de)); near = np.where((np.abs(LAT - b) < .8).any(0))[0]; RA, DE, MX, MY, DD, RR = [k[:, near] for k in ALLB]; lam = np.mean([len(match(*q2(np.radians(l + k / max(np.cos(np.radians(b)), .2)), np.radians(b)), mv, t)) for k in np.r_[-20:0, 1:21] * .4])
        for i, (_, cr, g) in match(ra, de, mv, t).items():
            ch = lam * max(cr, .3) / 10 * max(abs(GR[g]), 30) / 900; out.append([q['field'], q['range'], q['x'], q['y'], q['z'], q['best_match'], nm[near[i]], arc[str(nm[near[i]])], int(GR[g]), round(cr, 2), round(float(MX[g, i]), 1), round(float(MY[g, i]), 1), round(mv[0], 1), round(mv[1], 1), round(float(DD[g, i]), 1), q['delta_fit_au'], round(float(H[near[i]] + 5 * np.log10(DD[g, i] * RR[g, i])), 1), round(lam, 2), f'{ch:.4f}', 'probable' if ch < .003 else 'possible' if ch < .03 else 'chance level'])
    print('sector', sec, len(Q), 'peaks', flush=True)
with open(sys.argv[2], 'w', newline='') as fo:
    w = csv.writer(fo); w.writerow('field range x y z listed_match body arc moved_days off_path_arcmin body_mx body_my peak_mx peak_my body_au fit_au body_V places_mean chance verdict'.split()); w.writerows(sorted(out, key=lambda r: float(r[-2])))
print('wrote', len(out), 'matches')
