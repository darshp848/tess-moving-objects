"""List every known object that could cause a TESS track.

  known.py DATADIR tracks.json [out.json]

tracks.json: list of {"id":..., "btjd":[...], "ra":[...], "dec":[...]} with positions in degrees along the
track (two or more; three or more over the sector are better, because apparent paths curve), or
{"id", "btjd": t0, "ra", "dec", "rate_px": px/day, "pa": deg east of north, "t0", "t1"} for a straight track.
Optional: "tol_px" (default 3), "sky": false to skip the web cross-check.

Result classes, in order of weight:
  MATCH      stays within tol_px of the track at the start, middle and end
  NEAR       within 15 px in the middle, rate within 2 px/day and direction within 20 deg
  WEAK       distant object with a poor orbit; an along-orbit shift allowed by its uncertainty fits the track
  REPORTED   orbit from a recent list of objects that may have no designation (supplement.py) fits the track
  CROSS      brighter than V=17 and crosses the track within 3 px (can leave residual light)
  ITF        unlinked MPC tracklet on the track with the same motion (not a known object, but a detection)
"""
import json, sys, time, functools
from pathlib import Path
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from kernels import observe, _drift_all, K2
PX = 21.0
RUN = [1, 4.4, 19.6, 86.5, 382, 1692, 7488, 33121, 146502, 648000]   # MPC U code: arcsec per decade, upper edge
def vec(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(d)*np.cos(r), np.cos(d)*np.sin(r), np.sin(d)], -1)
def ang(u, v): return 2*np.degrees(np.arcsin(np.clip(np.linalg.norm(u-v, axis=-1)/2, 0, 1)))
def radec(u): return np.degrees(np.arctan2(u[..., 1], u[..., 0]))%360, np.degrees(np.arcsin(np.clip(u[..., 2], -1, 1)))
def motion(u0, u1, dt):
    """px/day and position angle at the mean of two unit vectors."""
    m = u0+u1; m = m/np.linalg.norm(m, axis=-1, keepdims=True); r, d = map(np.radians, radec(m))
    E = np.stack([-np.sin(r), np.cos(r), 0*r], -1); N = np.stack([-np.sin(d)*np.cos(r), -np.sin(d)*np.sin(r), np.cos(d)], -1)
    x = ((u1-u0)*E).sum(-1); y = ((u1-u0)*N).sum(-1)
    return np.degrees(np.hypot(x, y))*3600/PX/dt, np.degrees(np.arctan2(x, y))%360

class Track:
    def __init__(s, d):
        s.d = d; s.id = d.get('id'); s.tol = d.get('tol_px', 3.)
        if 'rate_px' in d:
            t0 = d['btjd']; s.t0, s.t1 = d.get('t0', t0-12.5), d.get('t1', t0+12.5)
            u = vec(d['ra'], d['dec']); r, k = np.radians(d['ra']), np.radians(d['dec']); p = np.radians(d['pa'])
            w = np.sin(p)*np.array([-np.sin(r), np.cos(r), 0])+np.cos(p)*np.array([-np.sin(k)*np.cos(r), -np.sin(k)*np.sin(r), np.cos(k)])
            v = np.radians(d['rate_px']*PX/3600)
            s.f = lambda t: np.cos(v*(np.atleast_1d(t)-t0))[:, None]*u+np.sin(v*(np.atleast_1d(t)-t0))[:, None]*w
        else:
            t = np.array(d['btjd'], float); U = vec(np.array(d['ra'], float), np.array(d['dec'], float))
            s.t0, s.t1 = t.min(), t.max(); tm = (s.t0+s.t1)/2
            if len(np.unique(t)) >= 4:
                from scipy.interpolate import CubicSpline
                o = np.argsort(t); k = np.unique(t[o], return_index=True)[1]; c = CubicSpline(t[o][k], U[o][k])
                s.f = lambda x: (lambda w: w/np.linalg.norm(w, axis=1, keepdims=True))(c(np.atleast_1d(x)))
            else:
                P = np.polyfit(t-tm, U, min(2, len(t)-1))
                s.f = lambda x: (lambda w: w/np.linalg.norm(w, axis=1, keepdims=True))(sum(p*(np.atleast_1d(x)[:, None]-tm)**(len(P)-1-i) for i, p in enumerate(P)))
        s.tm = (s.t0+s.t1)/2; s.rate, s.pa = motion(*s.f([s.tm-1, s.tm+1]), 2.)

class Known:
    loose = (1., 8.)          # px/day and degrees, for along-orbit fits
    def __init__(s, D):
        s.D = D = Path(D); z = np.load(D/'objects.npz'); s.z = {k: z[k] for k in z.files}
        s.S = np.load(D/'states.npy', mmap_mode='r'); s.T = np.load(D/'tess.npy')
        from jplephem.spk import SPK
        s.spk = SPK.open(str(D/'jpl/de440s.bsp')); s.itf = dict(np.load(D/'itf.npz')) if (D/'itf.npz').exists() else None
        q, a = s.z['q'], s.z['a']; s.dist = np.flatnonzero((q > 4) | (((a > 4.6) | (a < 0)) & (s.z['kind'] == 'C')) | (a > 5.5))
        s._g = {}
    @functools.lru_cache(100000)
    def sun(s, jd): return s.spk[0, 10].compute(jd)/149597870.7
    @functools.lru_cache(100000)
    def obs(s, jd): return np.array([np.interp(jd, s.T[:, 0], s.T[:, k]) for k in (1, 2, 3)])
    def grid(s, jd):
        k = int(np.argmin(np.abs(s.z['tj']-jd)))
        if k not in s._g: s._g = {k: np.array(s.S[k], float)}
        return k, s._g[k]
    def look(s, t, idx=None, st=None):
        jd = t+2457000.; k, S = s.grid(jd)
        S = S if idx is None else S[idx]
        if st is not None: S = st
        return observe(S, jd-s.z['tj'][k], s.sun(jd), s.obs(jd))
    def mag(s, o, i, t):
        H, G = s.z['H'][i], s.z['G'][i]; R = np.linalg.norm(s.obs(t+2457000.)-s.sun(t+2457000.))
        d, r = o[:, 3], o[:, 4]
        ph = np.arccos(np.clip((d*d+r*r-R*R)/(2*d*r), -1, 1)); tn = np.tan(ph/2)
        A = (1-G)*np.exp(-3.33*tn**.63)+G*np.exp(-1.87*tn**1.22)
        com = s.z['kind'][i] == 'C'
        with np.errstate(all='ignore'): return np.where(com, H+5*np.log10(d)+np.nan_to_num(G, nan=10)*np.log10(r), H+5*np.log10(r*d)-2.5*np.log10(A))
    def row(s, c, i, V, o, **k):
        z = s.z
        return dict(cls=c, name=str(z['name'][i]), V=round(float(V), 1), r=round(float(o[4]), 2), a=round(float(z['a'][i]), 2), U=str(z['U'][i]), ref=str(z['ref'][i]), arc=str(z['arc'][i]), **k)
    def check(s, tr):
        tr = tr if isinstance(tr, Track) else Track(tr); out = []
        tt = np.array([tr.t0, (tr.t0+tr.tm)/2, tr.tm, (tr.tm+tr.t1)/2, tr.t1]); P = tr.f(tt)
        o = s.look(tr.tm); span = tr.t1-tr.t0
        i = np.flatnonzero((o[:, :3]@P[2] > np.cos(np.radians(12))) & (o[:, 3] > 0)); om = o[i]
        V = s.mag(om, i, tr.tm); sep = ang(om[:, :3], P[2])*3600/PX
        O = [s.look(t, i)[:, :3] for t in tt]
        S5 = np.stack([ang(a, b)*3600/PX for a, b in zip(O, P)], 1)
        ra, pa = motion(s.look(tr.tm-1, i)[:, :3], s.look(tr.tm+1, i)[:, :3], 2.)
        dp = np.abs((pa-tr.pa+180)%360-180); seen = set()
        for j in np.flatnonzero((sep < 15) & (np.abs(ra-tr.rate) < 2) & (dp < 20) | (S5.max(1) < tr.tol)):
            m = S5[j].max() < tr.tol; seen.add(i[j])
            out.append(s.row('MATCH' if m else 'NEAR', i[j], V[j], om[j], sep_px=np.round(S5[j], 2).tolist(), rate=round(float(ra[j]), 2), pa=round(float(pa[j]), 1)))
        # bright crossers, every 0.1 day
        b = np.flatnonzero(V < 17)
        if len(b):
            t = np.arange(tr.t0, tr.t1, .1); Q = tr.f(t)
            m = np.stack([ang(s.look(x, i[b])[:, :3], q)*3600/PX for x, q in zip(t, Q)], 1)
            for j in np.flatnonzero(m.min(1) < 3):
                if i[b[j]] in seen: continue
                w = m[j] < 3
                out.append(s.row('CROSS', i[b[j]], V[b[j]], om[b[j]], min_px=round(float(m[j].min()), 2), btjd=round(float(t[m[j].argmin()]), 2), days_within_3px=round(float(w.sum()*.1), 1)))
        out += s.weak(tr, P[2], seen)
        out = [o for o in out if not (o['cls'] in ('WEAK', 'REPORTED') and o['V'] > 24)]      # 2 mag below the TESS limit
        out.sort(key=lambda r: ['MATCH', 'NEAR', 'WEAK', 'REPORTED', 'CROSS'].index(r['cls']))
        return dict(id=tr.id, rate_px=round(float(tr.rate), 3), pa=round(float(tr.pa), 1), btjd=[tr.t0, tr.t1], objects=out,
                    itf=s.tracklets(tr), planets=s.planets(tr))
    def weak(s, tr, p, seen):
        """Shift poorly known distant orbits along themselves to the point nearest the track."""
        jd = tr.tm+2457000.; k, S = s.grid(jd); idx = s.dist; z = s.z
        yrs = np.abs(z['ep'][idx]-jd)/365.25
        Un = np.array([int(u) if u.isdigit() else -1 for u in z['U'][idx]])
        lim = np.where(Un >= 0, np.array(RUN)[Un]*np.maximum(yrs, 3)/10*3/3600, 30.)     # degrees, 3 x runoff
        com = s.z['kind'][idx] == 'C'       # comets carry no U code: use the length of the observed arc
        lim = np.where(com, [1. if s.long[n] else 30. for n in idx], lim)
        lim = np.minimum(lim, 30.); keep = (lim*3600 > 30) & ~(s.mag(s.look(tr.tm, idx), idx, tr.tm) > 24.5)     # fainter ones are dropped at the end anyway
        idx, lim = idx[keep], lim[keep]; S0 = S[idx]
        out = [s.row('WEAK', idx[h['j']], s.mag(h['o'][None], idx[[h['j']]], tr.tm)[0], h['o'], **h['info']) for h in s.slide(tr, p, S0, lim) if idx[h['j']] not in seen]
        if s.supp is None: return out
        # reported objects without a designation: 2 deg slack if the anomaly is known, the whole orbit if not
        B, lim, Hs, rec = s.supp; St = np.zeros((len(B), 6)); g = z['tj'][k]
        for n, (y, _) in enumerate(B): St[n] = y
        _drift_all(St, np.array([g-ep if ep else 0. for _, ep in B]))
        for m in (lim < 100, lim > 100):
            w = np.flatnonzero(m)
            for h in s.slide(tr, p, St[w], lim[w], 81 if lim[w[0]] < 100 else 3001):
                c, o = rec[w[h['j']]], h['o']; V = (c['H'] or np.nan)+5*np.log10(o[3]*o[4])
                out.append(dict(cls='REPORTED', name=c['name'], designation=c['mpc'], V=round(float(V), 1), r=round(float(o[4]), 2), a=c['a'], src=c['src'], anomaly_known=c['M'] is not None, **h['info']))
        return out
    @functools.cached_property
    def long(s):
        from datetime import date
        out = np.zeros(len(s.z['q']), bool)
        for n in np.flatnonzero(s.z['kind'] == 'C'):
            try: a, b = s.z['arc'][n].split('..'); out[n] = (date.fromisoformat(b)-date.fromisoformat(a)).days > 60
            except ValueError: pass
        return out
    @functools.cached_property
    def supp(s):
        from kernels import elements_to_state, K2
        f = s.D/'supp.json'
        if not f.exists(): return None
        R = json.load(open(f)); g = lambda k: np.array([float(r[k] or 0) for r in R]); a, e = g('a'), g('e'); M = (np.radians(g('M'))+np.pi)%(2*np.pi)-np.pi
        Y = elements_to_state(a*(1-e), e, np.radians(g('i')), np.radians(g('node')), np.radians(g('peri')), M/np.sqrt(K2)*a**1.5)
        return [(y, r['epoch'] if r['M'] is not None else None) for y, r in zip(Y, R)], np.array([2. if r['M'] is not None else 180. for r in R]), g('H'), R
    def slide(s, tr, p, S0, lim, ns=81):
        """Move states along their own orbits by up to +-lim degrees and keep those that then fit position, rate and direction."""
        jd = tr.tm+2457000.; r = np.linalg.norm(S0[:, :3], axis=1)
        w = np.degrees(np.linalg.norm(np.cross(S0[:, :3], S0[:, 3:]), axis=1)/r**2); T = lim/w     # days
        full = lim > 100
        if full.any(): T[full] = np.pi/np.sqrt(K2)*(1/(2/r[full]-(S0[full, 3:]**2).sum(1)/K2))**1.5
        def at(j, sh, t):
            st = S0[j].copy(); _drift_all(st, sh); jt = t+2457000.; g = s.z['tj'][s.grid(jd)[0]]
            return observe(st, jt-g, s.sun(jt), s.obs(jt))
        j = np.flatnonzero(full | (ang(at(np.arange(len(S0)), np.zeros(len(S0)), tr.tm)[:, :3], p) < lim+1)); out = []
        best = np.full(len(S0), 1e9); bs = np.zeros(len(S0))
        if not len(j): return out
        for f in np.linspace(-1, 1, ns):
            sh = f*T[j]; d = ang(at(j, sh, tr.tm)[:, :3], p); b = d < best[j]; best[j[b]] = d[b]; bs[j[b]] = sh[b]
        j = j[best[j] < np.where(full[j], 3., lim[j]*2/(ns-1)*1.2+.2)]; step = 2*T[j]/(ns-1)
        for _ in range(9):
            c0 = bs[j].copy()
            for f in (-.67, -.33, .33, .67):
                sh = np.clip(c0+f*step, -T[j], T[j]); d = ang(at(j, sh, tr.tm)[:, :3], p); b = d < best[j]; best[j[b]] = d[b]; bs[j[b]] = sh[b]
            step = step/2.2
        j = j[best[j]*3600/PX < np.where((lim[j] >= 5) & ~full[j], 60, 15)]     # wide for one-month arcs
        if not len(j): return out
        o = at(j, bs[j], tr.tm); ra, pa = motion(at(j, bs[j], tr.tm-1)[:, :3], at(j, bs[j], tr.tm+1)[:, :3], 2.); dp = np.abs((pa-tr.pa+180)%360-180)
        for n in np.flatnonzero((np.abs(ra-tr.rate) < s.loose[0]) & (dp < s.loose[1])):
            out.append(dict(j=int(j[n]), o=o[n], info=dict(shift_deg=round(float(bs[j[n]]*w[j[n]]), 3), allowed_deg=round(float(lim[j[n]]), 3), off_px=round(float(best[j[n]]*3600/PX), 1), rate=round(float(ra[n]), 2), pa=round(float(pa[n]), 1))))
        return out
    def tracklets(s, tr):
        """Unlinked tracklets near the track. 120 arcsec allows for the TESS to Earth parallax beyond about 5 au."""
        if s.itf is None: return None
        z = s.itf; t = z['t']-2457000.; i = np.flatnonzero((t > tr.t0-3) & (t < tr.t1+3))
        if not len(i): return []
        u = vec(z['ra'][i], z['dec'][i]); i = i[ang(u, tr.f([tr.tm])[0]) < 5]
        if not len(i): return []
        Q = tr.f(t[i]); d = ang(vec(z['ra'][i], z['dec'][i]), Q)*3600
        a, b = tr.f(t[i]-.5), tr.f(t[i]+.5); rate, pa = motion(a, b, 1.)
        x, y = rate*PX*np.sin(np.radians(pa)), rate*PX*np.cos(np.radians(pa))
        err = np.where(z['dt'][i] > 0, .6/np.maximum(z['dt'][i], .003), 1e9); dv = np.hypot(z['vx'][i]-x, z['vy'][i]-y)
        g = (d < 120) & (dv < np.hypot(err, 40+.15*rate*PX)) & (z['dt'][i] > .01) & (z['dt'][i] < 1)
        return [dict(tracklet=str(z['key'][k]), btjd=round(float(t[k]), 3), sep_arcsec=round(float(d[n]), 1), mag=round(float(z['mag'][k]), 1), nobs=int(z['n'][k]),
                     rate_px=round(float(np.hypot(z['vx'][k], z['vy'][k])/PX), 2)) for n, k in zip(np.flatnonzero(g), i[g])]
    def planets(s, tr):
        """Planets within 12 deg; then every moon from Horizons."""
        jd = tr.tm+2457000.; o = s.obs(jd); p = tr.f([tr.tm])[0]; out = []
        for k, n in ((4, 'Mars'), (5, 'Jupiter'), (6, 'Saturn'), (7, 'Uranus'), (8, 'Neptune'), (9, 'Pluto')):
            u = s.spk[0, k].compute(jd)/149597870.7-o; u /= np.linalg.norm(u); d = float(ang(u, p))
            if d < 12: out.append(dict(planet=n, sep_deg=round(d, 2), moons=s.moons(k, tr) if k > 4 and d < 6 else 'not near enough'))
        return out
    @functools.cached_property
    def moonlist(s):
        f = s.D/'moons.json'
        if not f.exists():
            t = horizons(COMMAND="'MB'"); import re
            f.write_text(json.dumps(sorted({int(m) for m in re.findall(r'^\s+(\d{3,5})\s', t, re.M) if 500 < int(m) < 1000 or 50000 < int(m) < 99999})))
        return json.loads(f.read_text())
    def moons(s, k, tr):
        ids = [m for m in s.moonlist if (m//100 == k and m < 1000 and m%100 != 99) or m//1000 == 10*k+5]
        jd = [tr.t0+2457000., tr.tm+2457000., tr.t1+2457000.]
        def one(m):
            f = s.D/'moon_cache'/f'{m}_{tr.tm:.1f}_{tr.t0:.1f}.json'; f.parent.mkdir(exist_ok=True)
            if f.exists(): return json.loads(f.read_text())
            t = horizons(COMMAND=f"'{m}'", OBJ_DATA='NO', MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@-95'", TLIST=' '.join(f"'{x}'" for x in jd), TIME_TYPE='TT', QUANTITIES="'1,9'", CSV_FORMAT='YES', ANG_FORMAT='DEG')
            if '$$SOE' not in t: return [m, None]
            L = [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
            v = [m, [float(l[3]) for l in L], [float(l[4]) for l in L], L[1][5].strip()]; f.write_text(json.dumps(v)); return v
        with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, ids))
        P = tr.f([tr.t0, tr.tm, tr.t1]); hit = []; fail = [r[0] for r in R if r[1] is None]
        for r in R:
            if r[1] is None: continue
            d = ang(vec(np.array(r[1]), np.array(r[2])), P)*3600/PX
            if d.max() < 40: hit.append(dict(moon=r[0], sep_px=np.round(d, 1).tolist(), V=r[3]))
        return dict(checked=len(ids)-len(fail), no_ephemeris=fail, close=hit)
def horizons(**p):
    import requests
    for k in range(4):
        try:
            r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='json', **p), timeout=60)
            if r.ok: return r.json().get('result', '')
        except (requests.RequestException, ValueError): pass
        time.sleep(1+2*k)
    return ''
def skybot(tr, rad=.03):
    """Independent list from IMCCE SkyBoT, seen from TESS (code C57), at three times. None means the service failed."""
    import requests
    out = {}
    for t in (tr.t0+.5, tr.tm, tr.t1-.5):
        ra, dec = radec(tr.f([t])[0])
        for k in range(4):
            try:
                r = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', timeout=20, params={'-ep': t+2457000-69.2/86400, '-ra': float(ra), '-dec': float(dec), '-rd': rad, '-mime': 'text', '-output': 'object', '-loc': 'C57', '-filter': 0})
                if r.status_code == 204: break          # empty field
                if r.ok and '# Flag: 1' in r.text:
                    for l in r.text.splitlines():
                        c = [x.strip() for x in l.split('|')]
                        if len(c) >= 8 and not l.startswith('#'): out.setdefault(c[1], []).append(dict(btjd=round(t, 1), sep_px=round(float(c[7])/PX, 1), V=c[5], cls=c[4]))
                    break
            except requests.RequestException: pass
            time.sleep(1+2*k)
        else: return None
    return {n: v for n, v in out.items() if len(v) >= 2}
if __name__ == '__main__':
    K = Known(sys.argv[1]); R = []
    for d in json.load(open(sys.argv[2])):
        tr = Track(d); r = K.check(tr)
        if d.get('sky', True): r['skybot'] = skybot(tr)
        R.append(r); print(json.dumps(r))
    if len(sys.argv) > 3: json.dump(R, open(sys.argv[3], 'w'), indent=1)
