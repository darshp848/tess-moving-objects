#!/usr/bin/env python
"""Independent orbit fit for a PSV (ADES) file. Made by an AI reviewer; not checked by an astronomer.
Usage: fit.py FILE.psv de440s.bsp
Model: Sun + 8 planet systems + Pluto as point masses (DE440s places), Newtonian, light time,
topocentric observer from MPC parallax constants. Nonlinear least squares for the full fit;
leave-out and shift tests use the linear model around that fit (stated in the output)."""
import sys, numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2dist
from jplephem.spk import SPK
from astropy.time import Time
from astropy.utils import iers
from astropy.coordinates import EarthLocation
import astropy.units as u
iers.conf.auto_download = False
iers.conf.iers_degraded_accuracy = 'warn'

AU = 149597870.7
GMS = 0.01720209895**2
RATIO = {1: 6023600., 2: 408523.71, 3: 328900.56, 4: 3098708., 5: 1047.3486, 6: 3497.898,
         7: 22902.98, 8: 19412.24, 9: 1.35e8}
GM = {10: GMS}; GM.update({k: GMS/v for k, v in RATIO.items()})
# MPC parallax constants: east longitude (deg), rho cos phi', rho sin phi'
STN = {'645': (254.17942, 0.841317, +0.538817), 'T14': (204.53057, 0.941714, +0.337237),
       'W84': (289.19345, 0.864981, -0.500958)}
EPOCH = 2457956.5
ARC = 206264.806

def read(fn):
    rows = []
    for l in open(fn):
        if l.startswith('|'):
            f = l.rstrip('\n').split('|')
            rows.append(dict(id=f[2], stn=f[4], t=f[5], ra=float(f[6]), dec=float(f[7]),
                             sra=float(f[8]), sdec=float(f[9])))
    return rows

class Model:
    def __init__(self, rows, bsp):
        self.k = SPK.open(bsp); self.rows = rows
        t = Time([r['t'].rstrip('Z') for r in rows], scale='utc')
        self.jd = t.tdb.jd1 + t.tdb.jd2
        self.night = np.array([int(np.floor(x - 0.5 + 0.0)) for x in t.utc.jd])  # UT date number
        obs = []
        for r, ti, jd in zip(rows, t, self.jd):
            lon, c, s = STN[r['stn']]
            R = 6378.137
            loc = EarthLocation.from_geocentric(R*c*np.cos(np.radians(lon))*u.km, R*c*np.sin(np.radians(lon))*u.km, R*s*u.km)
            g, _ = loc.get_gcrs_posvel(ti)
            e = self.k[0, 3].compute(jd) + self.k[3, 399].compute(jd)
            obs.append((e + g.xyz.to_value(u.km))/AU)
        self.obs = np.array(obs)
        self.ra = np.radians([r['ra'] for r in rows]); self.dec = np.radians([r['dec'] for r in rows])
        self.sig = np.concatenate([[r['sra'] for r in rows], [r['sdec'] for r in rows]])
    def body(self, i, jd): return self.k[0, i].compute(jd)/AU
    def rhs(self, t, y):
        a = np.zeros(3)
        for i, gm in GM.items():
            d = self.body(i, EPOCH + t) - y[:3]
            a += gm*d/np.dot(d, d)**1.5
        return np.concatenate([y[3:], a])
    def predict(self, x):
        """returns ra, dec (rad) and heliocentric distance (au) at each time"""
        dt = self.jd - EPOCH
        sols = []
        for sgn in (-1, 1):
            span = (0, sgn*(np.abs(dt[dt*sgn >= 0]).max() + 2) if np.any(dt*sgn >= 0) else sgn*2)
            sols.append(solve_ivp(self.rhs, span, x, method='DOP853', rtol=1e-11, atol=1e-13, dense_output=True).sol)
        ra = np.zeros(len(dt)); dec = np.zeros(len(dt)); rh = np.zeros(len(dt))
        for j, d in enumerate(dt):
            lt = 0.
            for _ in range(3):
                tt = d - lt
                p = (sols[0] if tt < 0 else sols[1])(tt)[:3]
                v = p - self.obs[j]; lt = np.linalg.norm(v)/173.144632674
            ra[j] = np.arctan2(v[1], v[0]) % (2*np.pi); dec[j] = np.arcsin(v[2]/np.linalg.norm(v))
            rh[j] = np.linalg.norm(p - self.body(10, EPOCH + tt))
        return ra, dec, rh
    def resid(self, x, mask=None):
        ra, dec, _ = self.predict(x)
        d = np.concatenate([(self.ra - ra)*np.cos(self.dec), self.dec - dec])*ARC
        w = d/self.sig
        return w if mask is None else w[np.concatenate([mask, mask])]

def elements(m, x):
    s = m.k[0, 10].compute_and_differentiate(EPOCH)
    r = x[:3] - s[0]/AU; v = x[3:] - s[1]/AU
    eps = np.radians(23.4392911); c, sn = np.cos(eps), np.sin(eps)
    R = np.array([[1, 0, 0], [0, c, sn], [0, -sn, c]]); r = R@r; v = R@v
    mu = GMS; h = np.cross(r, v); rn = np.linalg.norm(r)
    ev = np.cross(v, h)/mu - r/rn; e = np.linalg.norm(ev); a = 1/(2/rn - v@v/mu)
    i = np.arccos(h[2]/np.linalg.norm(h)); n = np.cross([0, 0, 1], h)
    Om = np.arctan2(n[1], n[0]) % (2*np.pi)
    w = np.arctan2(np.cross(n, ev)@h/np.linalg.norm(h), n@ev) % (2*np.pi)
    f = np.arctan2(np.cross(ev, r)@h/np.linalg.norm(h), ev@r)
    E = 2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(f/2)); M = (E - e*np.sin(E)) % (2*np.pi)
    return dict(a=a, e=e, q=a*(1-e), i=np.degrees(i), node=np.degrees(Om), argperi=np.degrees(w), M=np.degrees(M), r=rn)

def jac(m, x):
    f0 = m.predict(x); J = np.zeros((2*len(m.jd), 6)); Jr = np.zeros((len(m.jd), 6))
    for k in range(6):
        h = 1e-5 if k < 3 else 1e-8
        xp = x.copy(); xp[k] += h; xm = x.copy(); xm[k] -= h
        a = m.predict(xp); b = m.predict(xm)
        J[:, k] = np.concatenate([(a[0]-b[0])*np.cos(m.dec), a[1]-b[1]])*ARC/(2*h)
        Jr[:, k] = (a[2]-b[2])/(2*h)
    return J, Jr

def main():
    rows = read(sys.argv[1]); m = Model(rows, sys.argv[2]); n = len(rows)
    # start: circular orbit guesses at several distances
    u0 = np.array([np.cos(m.dec)*np.cos(m.ra), np.cos(m.dec)*np.sin(m.ra), np.sin(m.dec)]).T
    i0 = np.argmin(np.abs(m.jd - EPOCH)); pole = np.cross(u0[0], u0[-1]); pole /= np.linalg.norm(pole)
    best = None
    for r in (30, 38, 46, 60, 80):
        p = m.obs[i0] + r*u0[i0]; vdir = np.cross(pole, p/np.linalg.norm(p))
        x0 = np.concatenate([p, vdir*np.sqrt(GMS/np.linalg.norm(p))])
        try:
            s = least_squares(m.resid, x0, x_scale=[1, 1, 1, 1e-3, 1e-3, 1e-3], xtol=1e-14, ftol=1e-12, gtol=1e-12, max_nfev=60)
        except Exception as ex:
            print('start', r, 'failed', ex); continue
        c = (s.fun**2).sum(); print('start r=%d chi2=%.3f nfev=%d' % (r, c, s.nfev), flush=True)
        if best is None or c < best[0]: best = (c, s.x)
        if c < 100: break
    c, x = best; w = m.resid(x); dof = 2*n - 6
    print('\nFULL FIT n=%d chi2=%.2f dof=%d chance=%.4f' % (n, c, dof, chi2dist.sf(c, dof)))
    print('state (bary ICRF au, au/d) at JD TDB %.1f:' % EPOCH, x)
    for r, a, b in zip(rows, w[:n], w[n:]):
        print('%-22s %s dRAcos=%+.3f" (%+.2fs) dDec=%+.3f" (%+.2fs)' % (r['id'], r['t'][:10], a*r['sra'], a, b*r['sdec'], b))
    el = elements(m, x); print('elements (helio ecliptic J2000):', ' '.join('%s=%.5f' % kv for kv in el.items()))
    J, Jr = jac(m, x); sig = m.sig; A = J/sig[:, None]
    cov = np.linalg.inv(A.T@A); rh = m.predict(x)[2]
    sr = np.sqrt(np.einsum('ij,jk,ik->i', Jr, cov, Jr))
    print('heliocentric distance at the times: %.3f to %.3f au; 1-sigma error up to %.4f au; 3-sigma range %.3f to %.3f au'
          % (rh.min(), rh.max(), sr.max(), (rh-3*sr).min(), (rh+3*sr).max()))
    # element errors by finite difference
    names = list(el); G = np.zeros((len(names), 6))
    for k in range(6):
        h = 1e-6 if k < 3 else 1e-9
        xp = x.copy(); xp[k] += h; e2 = elements(m, xp); G[:, k] = [(e2[q]-el[q])/h for q in names]
    print('1-sigma:', ' '.join('%s=%.5f' % (q, s) for q, s in zip(names, np.sqrt(np.diag(G@cov@G.T)))))

    nights = m.night; un = np.unique(nights)
    def lin(mask_fit, y=None):
        """linear refit using only rows in mask_fit (per observation); y = weighted residual vector"""
        y = w if y is None else y
        mm = np.concatenate([mask_fit, mask_fit]); Af = A[mm]
        C = np.linalg.inv(Af.T@Af); dx = C@Af.T@y[mm]
        return y - A@dx, C, mm
    def leave(name, out):
        fit = ~out
        if 2*fit.sum() < 7: print(name, 'too few left'); return
        rr, C, mm = lin(fit)
        chi_in = (rr[mm]**2).sum()
        P = (J@C@J.T)  # prediction covariance in arcsec
        idx = np.where(out)[0]; worst = 0; big = 0; txt = []
        for j in idx:
            S = np.array([[P[j, j], P[j, j+n]], [P[j+n, j], P[j+n, j+n]]])
            ev = np.linalg.eigvalsh(S); big = max(big, 3*np.sqrt(ev.max()))
            d = np.array([rr[j]*sig[j], rr[j+n]*sig[j+n]])
            St = S + np.diag([sig[j]**2, sig[j+n]**2]); z = np.sqrt(d@np.linalg.solve(St, d))
            txt.append('%s miss=%.2f" z=%.2f' % (rows[j]['id'], np.hypot(*d), z))
        print('%-28s chi2 of rest=%.2f (dof %d) 3-sigma prediction semi-axis=%.2f" | %s' % (name, chi_in, 2*fit.sum()-6, big, '; '.join(txt)))
    print('\nLEAVE EACH NIGHT OUT (linear model around the full fit)')
    for d in un: leave('night ' + rows[np.where(nights == d)[0][0]]['t'][:10], nights == d)
    # groups: nights with no gap over 60 days
    groups = []; cur = [un[0]]
    for d in un[1:]:
        if d - cur[-1] > 60: groups.append(cur); cur = [d]
        else: cur.append(d)
    groups.append(cur)
    def grouptest(label, use):
        print('\nGROUP RULE,', label)
        for g in groups:
            ing = np.isin(nights, g) & use
            if not ing.any(): continue
            rest = use & ~ing
            nm = rows[np.where(ing)[0][0]]['t'][:7] + ' (%d pos)' % ing.sum()
            # (a) how far can the rest alone let the group move: 3-sigma prediction semi-axis
            if 2*rest.sum() >= 7:
                _, C, _ = lin(rest); P = J@C@J.T; big = 0
                for j in np.where(ing)[0]:
                    S = np.array([[P[j, j], P[j, j+n]], [P[j+n, j], P[j+n, j+n]]]); big = max(big, 3*np.sqrt(np.linalg.eigvalsh(S).max()))
            else: big = np.inf
            # (b) shift the group 10" in 24 directions, refit, chi2 rise
            r0, _, mm = lin(use); c0 = (r0[mm]**2).sum(); rises = []
            for th in np.arange(24)*np.pi/12:
                y = w.copy(); j = np.where(ing)[0]
                y[j] += 10*np.cos(th)/sig[j]; y[j+n] += 10*np.sin(th)/sig[j+n]
                r1, _, _ = lin(use, y); rises.append((r1[mm]**2).sum() - c0)
            print('  group %-16s rest-only 3-sigma freedom=%8.2f"  min chi2 rise after 10" shift=%.1f (worst direction %d deg)' %
                  (nm, big, min(rises), 15*int(np.argmin(rises))))
    allm = np.ones(n, bool); stn = np.array([r['stn'] for r in rows])
    grouptest('all positions', allm)
    grouptest('Sloan frames left out', stn != '645')
    d2000 = np.array([r['t'].startswith('2000-09-03') for r in rows])
    grouptest('only 2000-09-03 left out', ~d2000)
    print('\nSUBSET PREDICTIONS (linear model)')
    leave('Sloan frames out', stn == '645')
    leave('2000-09-03 out', d2000)
    leave('W84 alone vs old places', stn != 'W84')
    leave('2024 out', np.array([r['t'].startswith('2024') for r in rows]))
    # nonlinear check of the hardest case: W84 alone
    mk = stn == 'W84'
    s = least_squares(lambda p: m.resid(p, mk), x, x_scale=[1, 1, 1, 1e-3, 1e-3, 1e-3], xtol=1e-14, ftol=1e-12, gtol=1e-12, max_nfev=40)
    ra, dec, _ = m.predict(s.x)
    print('\nNONLINEAR refit, W84 alone: chi2=%.2f; misses at the old places:' % (s.fun**2).sum())
    for j in np.where(~mk)[0]:
        print('  %-20s dRAcos=%+.2f" dDec=%+.2f"' % (rows[j]['id'], (m.ra[j]-ra[j])*np.cos(m.dec[j])*ARC, (m.dec[j]-dec[j])*ARC))

if __name__ == '__main__':
    main()
