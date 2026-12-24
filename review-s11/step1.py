"""Step 1: is the signal real. usage: step1.py SECTOR  (11 or 37) [ctl]"""
import sys, json, numpy as np, pickle, time
import rev
from scipy.stats import chi2
CFG = {11: dict(tag='s0011_1_4', x=973.41 + 44, y=1831.58, vx=13.025, vy=1.453, ax=-0.0225, ay=-0.054, tref=1610.3393, dist=15.67, xlo=560, xhi=1500),
       37: dict(tag='s0037_1_2', x=375.45 + 44, y=1525.48, vx=-12.219, vy=-0.992, tref=2319.9393, dist=17.84, xlo=44, xhi=1000)}
def run(c, name, r=None, verbose=True):
    t0 = time.time()
    if r is None:
        r = rev.clean(rev.load_raw(c['tag'], c['xlo'], c['xhi']))
    geo = np.load(rev.D + f"tess_geo_s{c['sec']}.npy")
    par, radec, J = rev.par_term(r, c['x'], c['y'], c['dist'], geo)
    out = dict(name=name, bins=len(r['t']), frames=r['nframes'], dropped_quality=r['nq'], radec=list(map(float, radec)), par_amp_px=[float(np.ptp(par[:, 0]) / 2), float(np.ptp(par[:, 1]) / 2)])
    p0 = [c['x'], c['y'], c['vx'], c['vy'], c.get('ax', 0), c.get('ay', 0)]
    # survey start values, straight line
    x, y = rev.track(r, p0, c['tref'])
    s0 = rev.raw_sn(r, x, y)
    grid = np.arange(-2, 8.01, 0.25); res = []
    pbest = p0
    # first fit at P=1 then walk outwards from there for continuity
    order = [np.where(np.isclose(grid, 1))[0][0]]
    fits = {}
    p1, s1 = rev.fit(r, p0, c['tref'], par, 1.0)
    fits[1.0] = (p1, s1)
    cur = p1
    for P in grid[grid > 1]:
        cur, s = rev.fit(r, cur, c['tref'], par, P); fits[float(P)] = (cur, s)
    cur = p1
    for P in grid[grid < 1][::-1]:
        cur, s = rev.fit(r, cur, c['tref'], par, P); fits[float(P)] = (cur, s)
    Ps = np.array(sorted(fits)); raw = np.array([fits[P][1] for P in Ps])
    ib = raw.argmax(); Pb = Ps[ib]; pb = fits[Pb][0]
    xb, yb = rev.track(r, pb, c['tref'], par, Pb)
    spread, med, _ = rev.calib(r, xb, yb)
    z = raw / spread
    # parabola refinement of P and errors from delta(z^2)
    z2 = z ** 2; d = z2.max() - z2
    def cross(level):
        lo = Ps[(Ps <= Pb) & (d >= level)]; hi = Ps[(Ps >= Pb) & (d >= level)]
        return (float(lo.max()) if len(lo) else None, float(hi.min()) if len(hi) else None)
    k = slice(max(ib - 2, 0), ib + 3); co = np.polyfit(Ps[k], z2[k], 2)
    Pfit = -co[1] / (2 * co[0]); Perr = 1 / np.sqrt(-co[0]) if co[0] < 0 else np.nan
    out.update(z_survey_line=float(s0 / spread), spread=float(spread), null_median=float(med / spread), P_grid=Ps.tolist(), z_grid=z.tolist(), P_best=float(Pfit), P_err=float(Perr),
               P_1sig=cross(1), P_3sig=cross(9), z_best=float(z.max()), z_P0=float(z[np.isclose(Ps, 0)][0]), z_P1=float(z[np.isclose(Ps, 1)][0]), track=[float(v) for v in pb], P_used=float(Pb),
               dist_parallax=float(c['dist'] / Pfit) if Pfit > 0 else None)
    # four parts of equal on-chip time
    n, ins = rev.interp(r['num'], xb, yb, r); dn, _ = rev.interp(r['den'], xb, yb, r)
    idx = np.where(ins)[0]; parts = np.array_split(idx, 4); pf = []
    for q in parts:
        S = n[q].sum(); Dq = dn[q].sum(); pf.append((S / Dq, 1 / np.sqrt(Dq) * spread, S / np.sqrt(Dq) / spread, float(r['t'][q[0]]), float(r['t'][q[-1]])))
    pf = np.array(pf); wmean = (pf[:, 0] / pf[:, 1] ** 2).sum() / (1 / pf[:, 1] ** 2).sum(); c2 = (((pf[:, 0] - wmean) / pf[:, 1]) ** 2).sum()
    S, Dn = rev.stack(r, xb, yb)
    out.update(parts=pf.tolist(), parts_chi2=float(c2), parts_p=float(chi2.sf(c2, 3)), flux=float(S / Dn), flux_err=float(spread / np.sqrt(Dn)), bins_on=int(ins.sum()))
    # reversed track about tref
    prv = [c['x'], c['y'], -c['vx'], -c['vy'], 0, 0]
    prf, srv = rev.fit(r, prv, c['tref'], par, -1.0)
    out['z_reversed'] = float(srv / spread)
    if verbose: print(json.dumps(out, indent=None)[:3000], f'{time.time()-t0:.0f}s', flush=True)
    return out, r, par, (xb, yb)
if __name__ == '__main__':
    sec = int(sys.argv[1]); c = dict(CFG[sec], sec=sec)
    out, r, par, trk = run(c, f's{sec}')
    json.dump(out, open(f'step1_s{sec}.json', 'w'), indent=1)
    img = rev.shift_add(r, *trk); np.save(f'step1_s{sec}_stack.npy', img)
    pickle.dump(dict(r={k: v for k, v in r.items() if k not in ('cube', 'sky', 'res', 'bad')}, par=par, trk=trk), open(rev.D + f'clean_s{sec}.pkl', 'wb'), protocol=4)
    np.save(rev.D + f'res_s{sec}.npy', r['res'])
