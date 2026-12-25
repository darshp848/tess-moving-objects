"""Places of objects at the time they were observed, from three sources, for the joint-orbit test. anchors.py KNOWNDIR
 MPC    one-opposition orbits (arc in days) with a > 5.5 au: place from the catalogue orbit on the last day of the arc and at its start (at most 60 days before)
 GCT    the 11,018 published positions of arXiv 2611.14330v6 (G. Cerati)
 SKYDEX every table with time, ra, dec in the public repository, grouped by file and object name
Output anchors.npz: per object up to 6 rows t (TDB JD), unit vector, observer (heliocentric, au), error arcsec."""
import sys, os, re, gzip, glob, csv, json, datetime as dt, numpy as np
from pathlib import Path
D = Path(sys.argv[1]); sys.path.insert(0, str(D / 'd'))
from kernels import *; from jplephem.spk import SPK
S = SPK.open(str(D / 'jpl/de440s.bsp')); AU = 149597870.7; r = np.radians
B62 = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
CO = {}
for l in open(D / 'mpc/ObsCodes.html', encoding='latin1'):
    try: CO[l[:3]] = (np.radians(float(l[4:13])), float(l[13:21]), float(l[21:30]))
    except ValueError: pass
def earth(t): return (S[0, 3].compute(t) + S[3, 399].compute(t) - S[0, 10].compute(t)).T / AU      # heliocentric
def site(t, code):
    """Heliocentric place of a ground station; the precession since J2000 is left out (under 25 km)."""
    e = earth(t); c = CO.get(code)
    if c is None: return e
    a = np.radians((280.46061837 + 360.98564736629 * (t - 69.2 / 86400 - 2451545)) % 360) + c[0]; return e + np.stack([c[1] * np.cos(a), c[1] * np.sin(a), c[2] + 0 * a], -1) * 6378.137 / AU
def uv(ra, de): ra, de = r(ra), r(de); return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], -1)
def jd(s):
    s = s.strip().rstrip('Z').replace(' ', 'T')
    try: q = float(s); return q + 2400000.5 if 4e4 < q < 7e4 else q if 2.44e6 < q < 2.47e6 else None
    except ValueError: pass
    try: x = dt.datetime.fromisoformat(s[:26]); return x.toordinal() + 1721424.5 + (x.hour + x.minute / 60 + (x.second + x.microsecond / 1e6) / 3600) / 24
    except ValueError: return None
OUT = []                                       # name, source, info, rows (t, ux, uy, uz, ox, oy, oz, err), distance if known
def mpc():
    rows = []
    for l in gzip.open(D / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
        if len(l) < 202 or 'days' not in l[127:136]: continue
        try:
            e, a = float(l[70:79]), float(l[92:103])
            if not a > 5.5 or e >= 1: continue
            p = l[20:25]; ep = dt.date({'I': 18, 'J': 19, 'K': 20}[p[0]] * 100 + int(p[1:3]), B62[p[3]], B62[p[4]]).toordinal() + 1721424.5
            rows.append((l[166:194].strip(), ep, dt.datetime.strptime(l[194:202], '%Y%m%d').date().toordinal() + 1721425., float(l[26:35]), e, float(l[37:46]), float(l[48:57]), float(l[59:68]), a, int(l[127:131]), l[8:13].strip()))
        except (ValueError, KeyError): continue
    g = lambda k: np.array([x[k] for x in rows]); a, e, ep, tl, arc = g(8), g(4), g(1), g(2), g(9)
    Y = elements_to_state(a * (1 - e), e, r(g(7)), r(g(6)), r(g(5)), ((r(g(3)) + np.pi) % (2 * np.pi) - np.pi) / (np.sqrt(K2) / a**1.5))
    lo, hi = int(min(ep.min(), tl.min()) - 90), int(max(ep.max(), tl.max()) + 60); g0 = lo + .5; T, gm = planets(lo, hi); of = np.round(ep - g0) - (ep - g0)
    for i in np.flatnonzero(np.abs(of) > 1e-9): drift(Y[i], of[i])
    b = np.clip(arc - 1, 1, 60); ti = np.round(np.stack([tl, tl - b / 2, tl - b]) - g0).astype(int); days = np.unique(ti); O = propagate(Y, ep + of, g0, .5, T, gm, days, np.full(len(Y), 4, np.int64)); n = len(rows)
    for i in range(n):
        R = []
        for q in range(3):
            k = np.searchsorted(days, ti[q, i]); t = g0 + days[k]; y = O[k, i].astype(float); o = earth(t); d0 = np.linalg.norm(y[:3] - o); drift(y, -d0 / C); d = y[:3] - o; dl = np.linalg.norm(d); R.append((t, *(d / dl), *o, 1.5))
        OUT.append((rows[i][0], 'MPC', 'arc %d d H %s' % (arc[i], rows[i][10]), sorted(set(R)), dl))
def planets(lo, hi):
    tt = lo + .5 + np.arange(2 * (hi - lo) + 1) * .5; seg = lambda x, y: S[x, y].compute(tt).T / AU; sun = seg(0, 10); emb = seg(0, 3)
    return np.stack([seg(0, 1), seg(0, 2), emb + seg(3, 399), emb + seg(3, 301), *[seg(0, k) for k in (4, 5, 6, 7, 8)]], 1) - sun[:, None], K2 / np.array([6023682.156, 408523.7187, 332946.0487, 27068703.2, 3098703.59, 1047.348625, 3497.9018, 22902.95, 19412.26])
def add(G, src):
    for (f, n), v in G.items():
        v = sorted(set(v)); t = np.array([x[0] for x in v]); p = np.array([x[1:3] for x in v], float)
        if t[-1] - t[0] < .02 or len(v) > 400: continue
        u = uv(*p.T)
        if np.linalg.norm(u - u[0], axis=1).max() * 206265 < 3: continue                    # does not move
        k = np.unique(np.round(np.linspace(0, len(v) - 1, 6)).astype(int)); OUT.append((n, src, f, [(t[j] + 69.2 / 86400, *u[j], *site(t[j] + 69.2 / 86400, v[j][3]), 1.) for j in k], 0.))
TI = ('obstime', 'utc_mid', 'mid_utc', 'mjd_mid_utc', 'mjd_mid', 'time_utc', 'date_utc', 'obs_time', 'utc', 'mjd_utc', 'mjd', 'jd_utc', 'jd', 'epoch_utc'); RA = ('ra', 'ra_deg', 'radeg', 'ra_obs', 'ra_j2000', 'ra_meas', 'ra_obs_deg'); DE = ('dec', 'dec_deg', 'decdeg', 'dec_obs', 'dec_j2000', 'de', 'dec_meas', 'dec_obs_deg')
ID = ('trksub', 'provid', 'permid', 'object', 'obj', 'id', 'name', 'label', 'target', 'candidate', 'desig', 'designation', 'track', 'link', 'trk', 'trkid', 'code'); ST = ('stn', 'station', 'obscode', 'mpc_code', 'site', 'code')
def table(t, d, f, G):
    h = None
    for l in t.split('\n'):
        v = [x.strip().strip('"') for x in l.split(d)]; lo = [x.lower() for x in v]; pick = lambda S_: next((lo.index(s) for s in S_ if s in lo), None); q = pick(TI), pick(RA), pick(DE)
        if None not in q: h = (*q, pick(ID), pick(ST)); continue
        if h is None or len(v) <= max(h[:3]): continue
        try: a, b = float(v[h[1]]), float(v[h[2]])
        except ValueError: continue
        j = jd(v[h[0]])
        if j is None or not (0 <= a < 360.01 and abs(b) <= 90) or j < 2451545: continue
        G.setdefault((f, v[h[3]] if h[3] is not None and h[3] < len(v) else ''), []).append((j, a, b, v[h[4]] if h[4] is not None and h[4] < len(v) else ''))
if __name__ == '__main__':
    mpc(); n0 = len(OUT); G = {}
    for f in sorted(glob.glob(str(D / 'gct/x/anc/*.psv'))): table(open(f, errors='replace').read(), '|', 'OrbitSift', G)
    print('GCT objects', len(G), 'positions', sum(map(len, G.values()))); add(G, 'GCT'); n1 = len(OUT); G = {}; nf = 0; A = str(D / 'skydex/findings')
    for f in glob.glob(A + '/**/*', recursive=True):
        if not re.search(r'\.(csv|psv|tsv)$', f) or os.path.getsize(f) > 3e7: continue
        nf += 1; table(open(f, errors='replace').read(), '|' if f.endswith('psv') else '\t' if f.endswith('tsv') else ',', f[len(A) + 1:], G)
    print('SkyDex tables read', nf, 'groups', len(G), 'positions', sum(map(len, G.values()))); add(G, 'SKYDEX'); print('MPC', n0, 'GCT', n1 - n0, 'SKYDEX', len(OUT) - n1)
    P = np.full((len(OUT), 6, 8), np.nan)
    for i, o in enumerate(OUT): P[i, :len(o[3])] = o[3]
    np.savez(D / 'anchors.npz', P=P, name=np.array([o[0] for o in OUT]), src=np.array([o[1] for o in OUT]), info=np.array([o[2] for o in OUT]), dist=np.array([o[4] for o in OUT]))
