"""Every orbit of the Center's file (MPCORB + daily update), carried by our own integration (Sun with inner planets, giant planets) to the added dates. all_orbits.py ORBITS POSITIONS HORIZONS OUT
Control: asteroid 81298 and 136199 Eris against JPL Horizons at each date."""
import sys, gzip, json, numpy as np, core, screen_orb as so, ours
from numba import njit, prange
@njit(parallel=True, cache=True)
def rough(q, e, i, om, w, tp, t, ob, sun, R, u):
    """Angle (deg) from u for pure ellipses; first cut only."""
    n = len(q); o = np.full(n, 999.)
    for k in prange(n):
        if not q[k] > 0: continue
        x, y, _, _ = so.kepler(q[k], e[k], t - tp[k]); co, s_, cw, sw, ci, si = np.cos(om[k]), np.sin(om[k]), np.cos(w[k]), np.sin(w[k]), np.cos(i[k]), np.sin(i[k]); a = (co * cw - s_ * sw * ci) * x + (-co * sw - s_ * cw * ci) * y; b = (s_ * cw + co * sw * ci) * x + (-s_ * sw + co * cw * ci) * y; c = sw * si * x + cw * si * y; d = 0.; g = 0.
        for m in range(3): z = R[m, 0] * a + R[m, 1] * b + R[m, 2] * c + sun[m] - ob[m]; d += z * u[m]; g += z * z
        o[k] = np.degrees(np.arccos(max(-1., min(1., d / np.sqrt(g)))))
    return o
O = json.load(open(sys.argv[1])); A = json.load(open(sys.argv[2])); HZ = json.load(open(sys.argv[3])); D = {}
for f in ('MPCORB.DAT.gz', 'DAILY.DAT'):
    for l in (gzip.open(core.DL / 'mpc' / f, 'rt', encoding='latin1') if f.endswith('gz') else open(core.DL / 'mpc' / f, encoding='latin1')):
        if len(l) < 160 or l[0] == '-': continue
        try: e, a, n = float(l[70:79]), float(l[92:103]), float(l[80:91]); ep = so.ej(l[20:25]); m = (float(l[26:35]) + 180) % 360 - 180; D[l[:7]] = (l[166:194].strip() or l[:7], a * (1 - e), e, float(l[59:68]), float(l[48:57]), float(l[37:46]), ep - m / n, ep, l[8:13].strip(), l[105], l[117:136].strip())
        except (ValueError, KeyError): continue
L = list(D.values()); del D; V = np.array([l[1:8] for l in L], float); q, e, i, om, w, tp, ep = V.T; far0 = (q / (1 - e) > 25); print('orbits', len(L), flush=True); N = []; out = dict(orbits=len(L), dates={})
idx = {nm: next(j for j, l in enumerate(L) if l[0].startswith(f'({nm})')) for nm in ('81298', '136199')}
for k in ('A36',):
    for d in sorted({p['utc_mid'] for p in A[k]['positions']}): N.append((k, d, next(p for p in A[k]['positions'] if p['utc_mid'] == d)))
for k, d, p in N:
    j0 = ours.iso(p['utc_mid']); jj = np.array([j0, j0 + 1 / 24]); ob = core.ground(jj, p['stn']); T = np.full((len(L), 3), np.nan); T[:, :2] = core.utc2tdb(jj); OB = np.full((len(L), 3, 3), np.nan); OB[:, :2] = ob
    t1 = float(T[0, 0]); g = rough(q, e, *map(np.radians, (i, om, w)), tp, t1, ob[0], core.P[int(t1 - core.TG), 0].copy(), so.Q, core.unit(p['ra_deg'], p['dec_deg'])); far = far0 | (np.array([np.hypot(*so.kepler(q[k], e[k], t1 - tp[k])[:2]) if q[k] / (1 - e[k]) > 4 and q[k] > 0 else 0 for k in range(len(q))]) > 6); z_ = g < 6; z_[list(idx.values())] = True; U = np.full((len(L), 3, 3), np.nan)
    U[z_], _ = so.places(q[z_], e[z_], *(np.radians(v[z_]) for v in (i, om, w)), tp[z_], ep[z_], T[z_], OB[z_], so.Q, core.P, core.MASS, core.TG); u = core.unit(p['ra_deg'], p['dec_deg']); F = core.frame(u); x = np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(U[:, 0] - u, axis=1) / 2, 0, 1))); y = np.where(np.isfinite(x), x, 999)
    o = O[k]; Y = core.look(np.array(o['state']), o['epoch'], core.utc2tdb(jj), ob, core.P, core.MASS); Y /= np.linalg.norm(Y, axis=1)[:, None]; mine = (Y[1] - Y[0]) @ F[:2].T * core.AS
    rec = lambda j: dict(name=L[j][0], sep_arcsec=round(float(y[j] * 3600), 1), motion=[round(float(z), 2) for z in (U[j, 1] - U[j, 0]) @ F[:2].T * core.AS], a=round(float(q[j] / (1 - e[j])), 2), H=L[j][8], U=L[j][9], arc=L[j][10])
    for_ = np.argsort(y)[:3]; H = HZ[f'{k} {d}']; c = {nm: None if not H.get(h) else round(float(np.linalg.norm(U[idx[nm], 0] - core.unit(*H[h][:2])) * core.AS), 1) for nm, h in (('81298', '81298'), ('136199', '136199 Eris'))}
    out['dates'][f'{k} {d}'] = r = dict(our_motion=[round(float(z), 2) for z in mine], within_3arcmin=[rec(j) for j in np.argsort(y)[:50] if y[j] < .05], within_15arcmin=int((y < .25).sum()), nearest=[rec(j) for j in for_], distant_1deg=[rec(j) for j in np.argsort(np.where(far, y, 999))[:8] if y[j] < 1], distant_nearest=[rec(j) for j in np.argsort(np.where(far, y, 999))[:2]], without_place=int((y > 900).sum()), control_miss_arcsec=c); json.dump(out, open(sys.argv[4], 'w'), indent=1)
    print(k, d, 'ours', r['our_motion'], 'n15', r['within_15arcmin'], [(z['name'], z['sep_arcsec'], z['motion'], 'U' + z['U'], z['arc']) for z in r['nearest'][:2]], len(r['within_3arcmin']), 'control', c, flush=True)
