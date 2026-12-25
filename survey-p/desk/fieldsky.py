"""One TESS CCD in one sector: tracks of peaks on the sky and every known object near the chip at the same times.
Everything is laid on one tangent plane at the centre of the chip, in units of 21 arcsec (called px here). Worker D's tool (tools/d/known.py)
supplies orbits, magnitudes, tracklets and planets; this module only makes it quick enough for a hundred peaks per field."""
import os, sys, json, functools
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT), str(ROOT / 'tools/d'), str(Path(__file__).resolve().parent)]
DATA = Path(os.environ.get('DESKDATA', '/home/user/deskdata')); os.environ.setdefault('TESS_KNOWN_CACHE', str(DATA / 'hdr')); (DATA / 'hdr').mkdir(exist_ok=True, parents=True)
from known import Known, Track, vec, ang, motion, RUN                       # noqa: E402  tools/d
from kernels import observe, _drift_all, K2, elements_to_state              # noqa: E402  tools/d
from search import geom                                                     # noqa: E402
F = 206264.806 / 21; NT = 27; R_OBJ, VMAX = 12., 24.5


def header(s, c, k):
    """WCS, first and last time. The field's own meta.json if it is still on disk, else the header of one good frame near mid-sector."""
    f = ROOT / f'data/small/s{s:04}_{c}_{k}/meta.json'
    if f.exists():
        from search import load
        m = json.load(open(f)); t = [b['btjd'] for b in m['bins']]; return load.get_wcs(m), min(t), max(t), 'meta.json'
    from search import known
    fd = known.field(s, c, k); return known.wcs_of(fd), fd['t0'], fd['t1'], 'one frame header'


class Sky:
    def __init__(s, K, sec, cam, ccd):
        s.K, s.id = K, (sec, cam, ccd); s.w, s.t0, s.t1, s.wsrc = header(sec, cam, ccd); s.tm = (s.t0 + s.t1) / 2; s.tt = np.linspace(s.t0, s.t1, NT); s.m = NT // 2
        c = vec(*s.w.all_pix2world([[1023.5, 1023.5]], 0)[0]); s.c = c; s.E = np.array([-c[1], c[0], 0]) / np.hypot(c[0], c[1]); s.N = np.cross(c, s.E); s._tile = {}
        s.obs = lambda t: np.squeeze(np.array([K.obs(float(x) + 2457000.) - K.sun(float(x) + 2457000.) for x in np.atleast_1d(t)]))
        o = K.look(s.tm); z = K.z; near = np.flatnonzero((o[:, :3] @ c > np.cos(np.radians(R_OBJ))) & (o[:, 3] > 0)); V = K.mag(o[near], near, s.tm); com = z['kind'][near] == 'C'
        k = ~(V > VMAX) | com & ~(V > 27); s.i = near[k]; s.V = V[k]; s.r = o[s.i, 4]; s.X = np.stack([s.pr(K.look(t, s.i)[:, :3]) for t in s.tt], 1).astype(np.float32); s.v = s.slope(s.X, 6.)
        q, a, e = z['q'][s.i], z['a'][s.i], z['e'][s.i]; com = z['kind'][s.i] == 'C'
        s.typ = np.select([com, q < 1.3, (a > 0) & (a < 3.7), (a > 0) & (a < 4.3), (a > 4.85) & (a < 5.55) & (e < .3), (a > 0) & (a < 4.85), (a < 30) & (a > 0)], ['comet', 'near-Earth', 'main belt', 'Hilda', 'Jupiter Trojan', 'main belt', 'Centaur'], 'TNO'); s.typ[(s.typ == 'Centaur') & (q < 5.2)] = 'Jupiter-crossing'
        U = z['U'][s.i]; s.arc = z['arc'][s.i]; s.sound = np.isin(U, list('012345')) & (np.char.find(s.arc, 'days') < 0) | com
        with np.errstate(all='ignore'): s.V = np.where(np.isfinite(s.V), s.V, 99.)

    def pr(s, u): d = u @ s.c; return np.stack([u @ s.E / d, u @ s.N / d], -1) * F
    def up(s, p): u = s.c + (p[..., :1] * s.E + p[..., 1:] * s.N) / F; return u / np.linalg.norm(u, axis=-1, keepdims=True)
    def slope(s, X, hw):
        w = np.abs(s.tt - s.tm) <= hw; t = s.tt[w] - s.tm; t = t - t.mean(); return (X[..., w, :] * t[:, None]).sum(-2) / (t * t).sum()

    def sky(s, p):
        """Motion east, north (radians per step) at mid-sector."""
        u = s.up(p); m, d = u[s.m], u[s.m + 1] - u[s.m - 1]; e = np.array([-m[1], m[0], 0]) / np.hypot(m[0], m[1]); return d @ e, d @ np.cross(m, e)

    def track(s, h, tref):
        """Peak -> places on the plane at s.tt."""
        if 'tx' in h: cx, cy = h['tx'] + 128, h['ty'] + 128
        else: cx, cy = [int(np.clip(h[k], 0, 2047)) // 256 * 256 + 128 for k in 'xy']
        T = s._tile.get((cx, cy, tref)) or s._tile.setdefault((cx, cy, tref), geom.Tile(s.w, cx, cy, s.tt, s.obs, tref))
        q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; w = s.w.all_pix2world(q, 0); return s.pr(vec(w[:, 0], w[:, 1]))

    def dtrack(s, p):
        """The same track in the form worker D's functions take."""
        u = s.up(p); return Track(dict(btjd=s.tt.tolist(), ra=np.degrees(np.arctan2(u[:, 1], u[:, 0])).tolist(), dec=np.degrees(np.arcsin(u[:, 2])).tolist()))

    # -- direct comparison -------------------------------------------------------------------------------------------------
    def compare(s, p, X=None):
        """sep at mid-sector, largest of five times, smallest speed difference (whole sector, +-3 d, +-6 d)."""
        d = (s.X if X is None else X) - p.astype(np.float32); a = np.hypot(d[..., 0], d[..., 1]); dv = np.min([np.hypot(*np.moveaxis(s.slope(d, h), -1, 0)) for h in (3, 6, 99)], 0)
        return a[:, s.m], a[:, [0, NT // 4, s.m, 3 * NT // 4, NT - 1]].max(1), dv

    def crossing(s, p, Vp, X, V):
        """How much of the light of each brighter object falls on the track: share of the sector within reach, times brightness ratio.
        Returns index, light, share of the sector, times (BTJD) of the crossing."""
        d = X - p.astype(np.float32); c = np.flatnonzero((np.hypot(d[..., 0], d[..., 1]).min(1) < 45) & (V < Vp + 1.))
        out = []; t = np.arange(s.t0, s.t1, .04)
        if not len(c): return out
        D = CubicSpline(s.tt, d[c], axis=1)(t); R = np.hypot(D[..., 0], D[..., 1]); reach = 2 + .6 * np.maximum(0, 16 - V[c]); w = R < reach[:, None]; f = w.mean(1); L = f * 10**(-.4 * (V[c] - Vp))
        for j in np.flatnonzero(L > .1): x = t[w[j]]; out.append((int(c[j]), float(L[j]), float(f[j]), float(x.min()), float(x.max()), float(R[j].min())))
        return sorted(out, key=lambda q: -q[1])

    def kin(s, p, rad=600, dv=1.2):
        """Which kinds of catalogued object (V < 22) within 3.5 degrees move like this track?"""
        v = s.slope(p, 6.); k = (np.hypot(*(s.X[:, s.m] - p[s.m]).T) < rad) & (np.hypot(*(s.v - v).T) < dv) & (s.V < 22); n, c = np.unique(s.typ[k], return_counts=True); return dict(sorted(zip(n.tolist(), c.tolist()), key=lambda q: -q[1]))

    # -- orbits moved along themselves ----------------------------------------------------------------------------------------
    def state_at(s, S0, sh, t):
        st = np.array(S0, float); _drift_all(st, np.asarray(sh, float)); jt = t + 2457000.; g = s.K.z['tj'][s.K.grid(s.tm + 2457000.)[0]]; return observe(st, jt - g, s.K.sun(jt), s.K.obs(jt))
    def group(s, S0, lim, ns):
        r = np.linalg.norm(S0[:, :3], axis=1); w = np.degrees(np.linalg.norm(np.cross(S0[:, :3], S0[:, 3:]), axis=1) / r**2); T = lim / w; full = lim > 100
        if full.any(): T[full] = np.pi / np.sqrt(K2) * (1 / (2 / r[full] - (S0[full, 3:]**2).sum(1) / K2))**1.5
        k = full | (ang(s.state_at(S0, np.zeros(len(S0)), s.tm)[:, :3], s.c) < lim + 9.5); k = np.flatnonzero(k); S0, T, lim, w = S0[k], T[k], lim[k], w[k]
        U = np.stack([s.state_at(S0, f * T, s.tm)[:, :3] for f in np.linspace(-1, 1, ns)], 1).astype(np.float32); return dict(k=k, S0=S0, T=T, lim=lim, w=w, U=U, ns=ns)
    @functools.cached_property
    def slides(s):
        """Same objects and limits as Known.weak in tools/d: distant MPC orbits by U code, reported orbits 2 degrees, whole orbit without anomaly."""
        K = s.K; z = K.z; jd = s.tm + 2457000.; k, S = K.grid(jd); idx = K.dist; Un = np.array([int(u) if u.isdigit() else -1 for u in z['U'][idx]])
        lim = np.where(Un >= 0, np.array(RUN)[Un] * np.maximum(np.abs(z['ep'][idx] - jd) / 365.25, 3) / 10 * 3 / 3600, 30.); lim = np.minimum(np.where(z['kind'][idx] == 'C', [1. if K.long[n] else 30. for n in idx], lim), 30.); b = lim * 3600 > 30
        G = [dict(s.group(np.array(S[idx[b]], float), lim[b], 81), src='mpc', idx=idx[b])]
        if K.supp is not None:
            B, lim, Hs, rec = K.supp; St = np.array([y for y, _ in B]); _drift_all(St, np.array([z['tj'][k] - ep if ep else 0. for _, ep in B]))
            for m, ns in ((lim < 100, 81), (lim > 100, 3001)): j = np.flatnonzero(m); G.append(dict(s.group(St[j], lim[j], ns), src='rep', idx=j))
        return G
    def shifted(s, p, Vp, loose=(1., 8.)):
        """Poor and reported orbits, shifted within their limits, that pass the track at mid-sector with its rate and direction."""
        P = s.up(p); u = P[s.m]; rate, pa = motion(P[s.m - 1], P[s.m + 1], s.tt[s.m + 1] - s.tt[s.m - 1]); out = []; K = s.K; z = K.z
        for G in s.slides:
            c = G['U'] @ u.astype(np.float32); b = c.argmax(1); d = np.degrees(np.arccos(np.minimum(c.max(1), 1))); full = G['lim'] > 100; ns = G['ns']
            j = np.flatnonzero(d < np.where(full, 3., G['lim'] * 2 / (ns - 1) * 1.2 + .2))
            if not len(j): continue
            T, S0 = G['T'][j], G['S0'][j]; bs = np.linspace(-1, 1, ns)[b[j]] * T; best = ang(s.state_at(S0, bs, s.tm)[:, :3], u); step = 2 * T / (ns - 1)
            for _ in range(9):
                c0 = bs.copy()
                for f in (-.67, -.33, .33, .67): sh = np.clip(c0 + f * step, -T, T); e = ang(s.state_at(S0, sh, s.tm)[:, :3], u); q = e < best; best[q] = e[q]; bs[q] = sh[q]
                step = step / 2.2
            q = best * 3600 / 21 < np.where((G['lim'][j] >= 5) & ~full[j], 60, 15); j, S0, bs, best = j[q], S0[q], bs[q], best[q]
            if not len(j): continue
            o = s.state_at(S0, bs, s.tm); ra, a = motion(s.state_at(S0, bs, s.tm - 1)[:, :3], s.state_at(S0, bs, s.tm + 1)[:, :3], 2.); dp = np.abs((a - pa + 180) % 360 - 180); own = None
            for n in np.flatnonzero((np.abs(ra - rate) < loose[0]) & (dp < loose[1])):
                i = int(G['idx'][G['k'][j[n]]]); sh = float(bs[n] * G['w'][j[n]]); r = dict(shift_deg=round(sh, 3), allowed_deg=round(float(G['lim'][j[n]]), 3), off_px=round(float(best[n] * 3600 / 21), 1), r=round(float(o[n, 4]), 1))
                if G['src'] == 'mpc': r.update(name=str(z['name'][i]), V=float(K.mag(o[n][None], np.array([i]), s.tm)[0]), U=str(z['U'][i]).strip(), arc=str(z['arc'][i]), list='MPC')
                else:
                    c = K.supp[3][i]; r.update(name=c['name'], V=float((c['H'] or np.nan) + 5 * np.log10(o[n, 3] * o[n, 4])), U='', arc='', list=c['src'], mpc=c['mpc'], anomaly=c['M'] is not None)
                    if r['anomaly']: r['own_px'] = round(float(ang(s.state_at(S0[n:n + 1], np.zeros(1), s.tm)[0, :3], u) * 3600 / 21), 1)
                if not r['V'] > min(24., Vp + 2): out.append(dict(r, V=round(r['V'], 1)))
        return sorted(out, key=lambda r: abs(r['shift_deg']) / max(r['allowed_deg'], 1e-3))
