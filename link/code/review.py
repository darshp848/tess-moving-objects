"""Independent reviewer fit: own integrator (Sun+8 planets from de440s, barycentric), own site vectors. Not splits.py."""
import json, sys, numpy as np, warnings; warnings.filterwarnings('ignore')
from jplephem.spk import SPK
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from astropy.time import Time
from astropy.coordinates import EarthLocation, GCRS
import astropy.units as u
K = SPK.open('work/de440s.bsp'); AU = 149597870.7; C = 173.1446327
GM = {10:1.32712440041e11,1:2.2032e4,2:3.24859e5,3:4.0350323e5,4:4.2828e4,5:1.26712764e8,6:3.7940585e7,7:5.794556e6,8:6.836527e6}
k2 = {b: g/AU**3*86400**2 for b, g in GM.items()}
SITE = {'T14':(-155.4688,19.8253,4204),'695':(-111.5997,31.9640,2120),'W84':(-70.8065,-30.1690,2207),'V00':(-111.5997,31.9629,2090)}
def pos(b, t): return K[0, b].compute(t)/AU
def earth(t): return (K[0,3].compute(t)+K[3,399].compute(t))/AU
def acc(t, y):
    a = np.zeros(3)
    for b in k2: d = y[:3]-pos(b, t); a -= k2[b]*d/np.linalg.norm(d)**3
    return np.r_[y[3:], a]
def load(o):
    L = [(p['utc_mid'], p['stn'], p['ra_deg'], p['dec_deg'], p['rms_ra'], p['rms_dec'], 'old') for p in json.load(open(f'work/{o}.json'))['positions']]
    if o == 'A11': L += [(p['utc_mid'], p['stn'], p['ra_deg'], p['dec_deg'], p['rms_ra'], p['rms_dec'], 'new') for p in json.load(open('positions.json'))['A11']['positions']]
    L.sort(); return L
def prep(L):
    t = Time([q[0].rstrip('Z') for q in L], scale='utc'); ob = np.zeros((len(L), 3))
    for i, q in enumerate(L):
        lo, la, h = SITE[q[1]]; g = EarthLocation.from_geodetic(lo*u.deg, la*u.deg, h*u.m).get_gcrs(t[i]); ob[i] = g.cartesian.xyz.to_value(u.au) + earth(t.tdb.jd[i])
    return t.tdb.jd, ob
def model(p, T0, jd, ob):
    o = np.argsort(jd); ts = jd[o]; out = np.zeros((len(jd), 3))
    for sel in (ts < T0, ts >= T0):
        if not sel.any(): continue
        tt = ts[sel] if sel[0] and ts[sel][0] >= T0 else ts[sel][::-1]
        s = solve_ivp(acc, (T0, tt[-1]), p, t_eval=None, rtol=1e-11, atol=1e-13, dense_output=True)
        for i in np.where(sel)[0]:
            j = o[i]; lt = 0
            for _ in range(3): r = s.sol(jd[j]-lt)[:3]-ob[j]; lt = np.linalg.norm(r)/C
            out[j] = r/np.linalg.norm(r)
    return out
def miss(p, T0, jd, ob, L):
    m = model(p, T0, jd, ob); ra = np.degrees(np.arctan2(m[:,1], m[:,0])) % 360; de = np.degrees(np.arcsin(m[:,2]))
    return np.c_[[(q[2]-a)*np.cos(np.radians(q[3]))*3600 for q, a in zip(L, ra)], [(q[3]-d)*3600 for q, d in zip(L, de)]]
def fit(L, p0, T0):
    jd, ob = prep(L); sg = np.array([[q[4], q[5]] for q in L]); f = lambda p: (miss(p, T0, jd, ob, L)/sg).ravel()
    r = least_squares(f, p0, x_scale=[1,1,1,1e-3,1e-3,1e-3], xtol=1e-14, ftol=1e-14); return r.x, float((r.fun**2).sum()), r
if __name__ == '__main__':
    o = sys.argv[1]; d = json.load(open(f'work/{o}.json'))['orbit']; L = load(o)
    if o == 'A11': p0 = np.array(d['barycentric_icrf_state']); T0 = d['epoch_jd_tdb']
    else: p0 = np.array(d['state_barycentric_icrf_au_auday']); T0 = d['epoch_jd_tdb']
    R = {}; x, c, r = fit(L, p0, T0); jd, ob = prep(L); m = miss(x, T0, jd, ob, L); print('ALL n', len(L), 'chi2', round(c, 1), 'dof', 2*len(L)-6)
    for q, v in zip(L, m): print('  ', q[0][:16], q[1], q[6], np.round(v, 3))
    R['all'] = dict(n=len(L), chi2=c, resid=m.tolist())
    for name, sel in [('new_only', lambda q: q[6] == 'new'), ('old_only', lambda q: q[6] == 'old')] if o == 'A11' else []:
        S = [q for q in L if sel(q)]; x2, c2, _ = fit(S, x, T0); m2 = miss(x2, T0, jd, ob, L); print(name, 'n', len(S), 'chi2', round(c2, 1)); R[name] = dict(chi2=c2, miss=m2.tolist())
        for q, v in zip(L, m2):
            if not sel(q): print('   predicts', q[0][:16], q[6], np.round(v, 2))
    json.dump(R, open(f'work/review_{o}.json', 'w'))
