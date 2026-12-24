"""Known minor planets on a CCD by calculation, their mean pixel rates, and a generous cross-match with the peaks.

  TESS_KNOWN_CACHE=/home/user/work-r/reversed/cache python review/reversed/asteroids.py SECTOR CAM CCD [...]

Reused from the survey (loader only): search/known.py reads MPCORB.DAT (downloaded 24 Dec 2026) and carries every orbit to the
middle of the sector (n-body), and gives the WCS of a mid-sector frame and the JPL position of TESS (-95).
Computed here: the path over the sector (two-body about the Sun from the mid-sector state, light time applied),
pixel positions every 0.25 day, mean rate while on the chip, V, and the match with the peaks.
A peak's path is a parabola through its first, middle and last position (`ends`, x, y in the field JSON).
Output: /home/user/work-r/reversed/ast/<field>.json (all objects on chip with rate < 32 px/day) and a printed summary.
"""
import sys, json, os, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from search import known as K
OUT = Path('/home/user/work-r/reversed/ast'); OUT.mkdir(exist_ok=True)
GM = K.GMS


def kepler(P, V, dt):
    """Two-body step with f and g functions (universal variable, elliptic and hyperbolic). P, V (3, n) heliocentric; dt scalar."""
    r0 = np.linalg.norm(P, axis=0); v2 = (V * V).sum(0); rv = (P * V).sum(0); al = 2 / r0 - v2 / GM; sm = np.sqrt(GM)
    x = sm * dt * al
    x = np.where(al > 1e-9, x, sm * dt / r0)
    for _ in range(40):
        z = al * x * x; za = np.abs(z) + 1e-300; sq = np.sqrt(za)
        C = np.where(z > 1e-8, (1 - np.cos(sq)) / za, np.where(z < -1e-8, (np.cosh(sq) - 1) / za, .5 - z / 24))
        S = np.where(z > 1e-8, (sq - np.sin(sq)) / sq ** 3, np.where(z < -1e-8, (np.sinh(sq) - sq) / sq ** 3, 1 / 6 - z / 120))
        F = rv / sm * x * x * C + (1 - al * r0) * x ** 3 * S + r0 * x - sm * dt
        dF = rv / sm * x * (1 - z * S) + (1 - al * r0) * x * x * C + r0
        x = x - F / dF
    z = al * x * x; za = np.abs(z) + 1e-300; sq = np.sqrt(za)
    C = np.where(z > 1e-8, (1 - np.cos(sq)) / za, np.where(z < -1e-8, (np.cosh(sq) - 1) / za, .5 - z / 24))
    S = np.where(z > 1e-8, (sq - np.sin(sq)) / sq ** 3, np.where(z < -1e-8, (np.sinh(sq) - sq) / sq ** 3, 1 / 6 - z / 120))
    f = 1 - x * x / r0 * C; g = dt - x ** 3 / sm * S
    return f * P + g * V


def objects(sec, cam, ccd, step=.25):
    fd = K.field(sec, cam, ccd); w = K.wcs_of(fd); T = K.mids()[sec]; O = K.tess(sec); o = K.load_orbits(); S = np.asarray(K.states(sec, log=lambda *a, **k: None), float)
    t = np.arange(fd['t0'], fd['t1'] + 1e-6, step); tm = T - 2457000
    sun, sv = K.sun_state(T); sun, sv = sun[0], sv[0]
    c = K.sky2unit(*np.array(w.all_pix2world(1023.5, 1023.5, 0))); D = S[:3] - O(tm)[:, None]; d = np.linalg.norm(D, axis=0)
    k = np.where(np.arccos(np.clip(c @ D / d, -1, 1)) < np.deg2rad(16))[0]
    P0 = S[:3, k] - sun[:, None]; V0 = S[3:, k] - sv[:, None]
    X = np.full((len(t), len(k)), np.nan); Y = X.copy(); R = np.empty_like(X); DL = np.empty_like(X)
    for i, ti in enumerate(t):
        st = K.sun_state(ti + 2457000)[0][0]      # the Sun moves a little about the barycentre: use its place at each time
        obs = O(ti)[:, None]; p = kepler(P0, V0, ti - tm) + sun[:, None] + sv[:, None] * (ti - tm)
        for _ in range(2):
            dd = np.linalg.norm(p - obs, axis=0); p = kepler(P0, V0, ti - tm - dd / K.CLIGHT) + sun[:, None] + sv[:, None] * (ti - tm)
        u = (p - obs); dd = np.linalg.norm(u, axis=0); ra = np.rad2deg(np.arctan2(u[1], u[0])) % 360; dec = np.rad2deg(np.arcsin(u[2] / dd))
        X[i], Y[i] = K.sky2pix(w, ra, dec); R[i] = np.linalg.norm(p - st[:, None], axis=0); DL[i] = dd
    on = (X >= 0) & (X < 2048) & (Y >= 0) & (Y < 2048); res = []; Rs = np.linalg.norm(O(tm) - sun)
    for j in np.where(on.sum(0) >= 3)[0]:
        g = on[:, j]; cx = np.polyfit(t[g], X[g, j], 1); cy = np.polyfit(t[g], Y[g, j], 1); sp = np.hypot(np.gradient(X[:, j], t), np.gradient(Y[:, j], t))[g]
        h = len(t) // 2; i = k[j]; a = 1 / (2 / np.linalg.norm(P0[:, j]) - (V0[:, j] ** 2).sum() / GM)
        res.append(dict(name=str(o['name'][i]), desig=str(o['desig'][i]), H=float(o['H'][i]), a=float(a), V=float(K.vmag(o['H'][i], o['G'][i], o['kind'][i], R[h, j], DL[h, j], Rs)), r=float(R[h, j]), delta=float(DL[h, j]),
                        frac=float(g.mean()), rate=float(np.hypot(cx[0], cy[0])), vx=float(cx[0]), vy=float(cy[0]), smin=float(sp.min()), smax=float(sp.max()), j=int(j)))
    return dict(t=t, X=X, Y=Y, on=on, obj=res, tref=None, fd=fd)


def peak_path(p, t, t0, t1):
    """Parabola through first, middle (tref) and last position of the peak."""
    tt = np.array([t0, p['tref'], t1]); P = np.array([p['ends'][0], [p['x'], p['y']], p['ends'][1]])
    return np.stack([np.polyval(np.polyfit(tt, P[:, i], 2), t) for i in (0, 1)], 1)


def run(sec, cam, ccd, peaks):
    name = f's{sec:04}_{cam}_{ccd}'; A = objects(sec, cam, ccd); t, X, Y, on = A['t'], A['X'], A['Y'], A['on']; ob = [o for o in A['obj'] if o['rate'] < 32]
    cls = lambda o: 'trojan' if 4.9 < o['a'] < 5.5 else 'hilda' if 3.7 < o['a'] < 4.2 else 'mainbelt' if o['a'] <= 3.7 else 'cybele' if o['a'] < 4.9 else 'distant'
    for o in ob: o['cls'] = cls(o)
    cnt = {}
    for lab, lo, hi in (('slow 1-6', 1, 6), ('fast 6-18', 6, 18), ('edge 18-22', 18, 22), ('22-32', 22, 32)):
        q = [o for o in ob if lo <= o['rate'] < hi and o['frac'] >= .5]
        cnt[lab] = dict(n=len(q), V215=sum(o['V'] < 21.5 for o in q), V225=sum(o['V'] < 22.5 for o in q), by_class={c: sum(o['cls'] == c and o['V'] < 21.5 for o in q) for c in ('mainbelt', 'hilda', 'cybele', 'trojan', 'distant')})
    # match
    M = []; tm = t.mean()
    for p in peaks:
        if p['field'] != name: continue
        q = peak_path(p, t, t[0], t[-1])
        for shift in (0, 100):       # 100 px shift along y: chance rate
            best = None
            for o in ob:
                if o['V'] > 23.5: continue
                j = o['j']; s = np.hypot(X[:, j] - q[:, 0], Y[:, j] - q[:, 1] - shift); g = np.isfinite(s) & on[:, j]
                if not g.any() or np.nanmin(s[g]) > 12: continue
                days5 = float((s[g] < 5).sum() * (t[1] - t[0])); med = float(np.nanmedian(s[g])); i = np.nanargmin(np.where(g, s, np.nan))
                va = np.array([np.gradient(X[:, j], t)[i], np.gradient(Y[:, j], t)[i]]); vp = np.gradient(q, t, axis=0)[i]; dv = float(np.hypot(*(va - vp)))
                kind = 'SAME' if med < 10 and days5 >= 5 else 'PART' if days5 >= 1.5 and dv < 4 else None
                if kind and (best is None or days5 > best['days5']):
                    best = dict(kind=kind, name=o['name'], desig=o['desig'], V=round(o['V'], 2), cls=o['cls'], r=round(o['r'], 2), rate=round(o['rate'], 2), frac=round(o['frac'], 2), days5=days5, med=round(med, 1), dmin=round(float(np.nanmin(s[g])), 1), dv=round(dv, 2), t_close=round(float(t[i]), 1))
            if best: M.append(dict(field=name, mode=p['mode'], dir=p['dir'], x=p['x'], y=p['y'], z=p['z'], good=p['good'], is_known=p['is_known'], speed=float(np.hypot(p['vx'], p['vy'])), shift=shift, **best))
    json.dump(dict(field=name, count=cnt, objects=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()} for o in ob if o['rate'] < 22 and o['V'] < 23.5], match=M), open(OUT / f'{name}.json', 'w'))
    print(name, json.dumps(cnt)); return M


if __name__ == '__main__':
    P = json.load(open('/home/user/work-r/reversed/peaks.json')); a = list(map(int, sys.argv[1:]))
    for i in range(0, len(a), 3):
        try: run(*a[i:i + 3], P)
        except Exception as e:
            import traceback; traceback.print_exc()
