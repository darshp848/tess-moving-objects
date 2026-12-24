"""Session Q. Nine curved sky places per TESS track, and orbit clouds (barycentric ICRF states, au, day, JD TDB).
Run inside a checkout of branch `linker` (its tools rebuild a track from the pushed peak lists):  python tracks.py LINKER_DIR OUT_DIR
Groups: A2..A13 and the unnamed rows of LINKS.md (L01...), known answers K1..K4."""
import sys, json, re, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
L, O = sys.argv[1:3]; os.chdir(L); sys.path[:0] = [L + '/tools/p', L]
import lite, third
from lite import link, ephem
A = {'A2': ['s17-1-3-slow-956-1607', 's43-1-2-slow-1753-329'], 'A3': ['s19-1-4-slow-72-1900', 's73-1-3-slow-1918-1537'], 'A4': ['s7-1-3-slow-1666-1977'],
     'A5': ['s7-1-4-slow-784-1742', 's34-1-4-slow-1667-1962'], 'A6': ['s6-1-4-fast-960-1072', 's33-1-3-fast-1412-169'], 'A7': ['s19-1-2-fast-848-803', 's73-1-4-fast-418-1790'],
     'A8': ['s2-1-3-fast-1545-1356'], 'A9': ['s11-1-4-fast-973-1832', 's37-1-2-fast-375-1525'], 'A10': ['s17-1-4-fast-1315-548'], 'A11': ['s18-1-3-slow-867-1974'],
     'A12': ['s1-1-3-fast-677-1697'], 'A13': ['s20-1-1-slow-1120-1824', 's47-1-1-slow-1705-1823'],
     'K1': ['s7-1-3-slow-921-1774'], 'K2': ['s7-1-3-fast-1910-1125'], 'K3': ['s1-1-4-slow-308-1154'], 'K4': ['s10-1-4-slow-1273-1886']}
used = {tuple(v) for v in A.values()}; used |= {('s23-1-2-slow-729-253', 's50-1-2-slow-1306-212'), ('s11-1-3-fast-220-582', 's39-1-4-fast-1292-144')}     # A1 done elsewhere; 2025 MT437
dup = re.compile('s17-1-3-(slow|fast)-956-1607'); n = 0
for r in open('LINKS.md'):
    m = re.match(r'\| (s\d+-\S+) \| (s\d+-\S+) \| [\d.]+, ', r)
    if m and (m[1], m[2]) not in used and not dup.match(m[1]): n += 1; A[f'L{n:02d}'] = [m[1], m[2]]
def parse(s): p = s.split('-'); return f's{int(p[0][1:]):04d}_{p[1]}_{p[2]}', p[3], float(p[4]), float(p[5])
def one(s):
    try:
        f, m, x, y = parse(s); t = third.track(f, m, x, y); h = t['h']; J = lite.collect()[f, m]['json']; l = lite.Lite(J, m); T = l.tile(h)
        q = T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']]; sky = l.w.all_pix2world(q, 0); tb = l.t + 2457000.; ts = tb - (ephem.tess(tb) * T.n).sum(1) / link.C; i = np.linspace(0, len(ts) - 1, 9).round().astype(int)
        return s, dict(t=ts[i].tolist(), ra=sky[i, 0].tolist(), dec=sky[i, 1].tolist(), z=h['z'], xy=[h['x'], h['y']], delta=h['delta'], line={k: float(v) for k, v in t['line'].items()}, V=t['V'] and float(t['V']))
    except Exception as e: return s, dict(error=repr(e))
def state(D, P):
    u = P[:, :1] * D.F[0] + P[:, 1:2] * D.F[1] + D.F[2]; r = 1 / P[:, 4:5]; k = int(round(D.t0 - link.PT[0])); return np.c_[D.o0 + r * u, r * (P[:, 2:3] * D.F[0] + P[:, 3:4] * D.F[1]) + r * P[:, 5:6] * u]
def cloud(a):
    k, tr = a; tl = [dict(id=str(i), sector=i, line=t['line']) for i, t in enumerate(tr)]
    if len(tl) == 2: q, D, P = third.cloud(tl, 1500); return k, D.t0, state(D, P), {x: float(q[x]) for x in ('chi2', 'prob', 'r', 'sigma_r', 'a', 'e', 'i', 'q')}
    D = link.Data(tl); M = np.stack([np.ones(9), D.t - D.t0], 1); P = []; rng = np.random.default_rng(1); dl = tr[0]['delta']                      # one sector: all bound orbits of the line, distance free by a factor 2 either way
    while len(P) < 3000:
        g = 1 / (dl * np.exp(rng.uniform(-.7, .7))); p = np.array([0, 0, 0, 0, g, rng.uniform(-1, 1) * np.sqrt(2 * link.GM * g) * g])
        for _ in range(3): c = np.linalg.lstsq(M, D.Y - D.pred(p), rcond=None)[0]; p[:2] += c[0]; p[2:4] += c[1]
        p[:2] += rng.normal(size=2) * tl[0]['line']['sigma_pos'] / link.AS; p[2:4] += rng.normal(size=2) * tl[0]['line']['sigma_rate'] / link.AS
        if link.elements(D, p)['e'] < 1: P.append(p)
    return k, D.t0, state(D, np.array(P)), {}
if __name__ == '__main__':
    lite.collect(); S = sorted({s for v in A.values() for s in v})
    with ProcessPoolExecutor(4) as ex:
        T = dict(ex.map(one, S)); print({s: t for s, t in T.items() if 'error' in t}); ok = {k: v for k, v in A.items() if not any('error' in T[s] for s in v)}
        json.dump(dict(groups=A, tracks=T), open(O + '/tracks.json', 'w'), indent=0); C = {}
        for k, t0, X, q in ex.map(cloud, [(k, [T[s] for s in v]) for k, v in ok.items()]): C[k] = X; C[k + '_t0'] = t0; print(k, A[k], q, flush=True)
    np.savez_compressed(O + '/clouds.npz', **C)
