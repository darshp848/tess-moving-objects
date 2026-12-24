"""Chance that two noise peaks from two sectors link. python -m methods.chance_links SA,CAM,CCD SB,CAM,CCD NPAIRS MODE [SIGPOS SIGRATE]
Noise peaks: a random track of the search grid of a random tile (that is where noise maxima come from), random pixel."""
import search, json, os, sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'linktool'))
from search import geom, known, orbit


class Fake:
    """Field with the real WCS and sector dates and the time sampling of Sector 19."""
    def __init__(self, s, c, k, mode):
        h = known.field(s, c, k); t = np.array(json.load(open('data/s0019_1_2/t_fast.json'))); t = t - t.mean(); half = (h['t1'] - h['t0']) / 2; self.t = t / abs(t).max() * half + (h['t0'] + h['t1']) / 2
        if mode == 'slow': self.t = self.t[1::3]
        self.meta = dict(sector=s, cam=c, ccd=k); self.w = known.wcs_of(h); self.obs = geom.observer(self.t); self.tref = float((self.t[0] + self.t[-1]) / 2); self.mode = mode


def draw(F, n, seed, sigma):
    import from_peak
    r = np.random.default_rng(seed); out = []
    while len(out) < n:
        x0, y0 = r.integers(0, 8, 2) * 256; T = geom.Tile(F.w, x0 + 128, y0 + 128, F.t, F.obs, F.tref); par, _ = geom.tracks(T, geom.RANGES[F.mode])
        for j in r.choice(len(par), max(1, n // 24)):
            q = T.path(*par[j, :3]) + r.uniform(0, 256, 2) - 128 + [x0 + 128, y0 + 128]; out.append(line(F, T, q, sigma, len(out)))
    return out[:n]


def line(F, T, q, sigma, i):
    import ephem, link
    s = F.w.all_pix2world(q, 0); tb = F.t + 2457000.; ts = tb - (ephem.tess(tb) * T.n).sum(1) / link.C; m = len(ts) // 2; f = link.frame_at(*s[m]); y = link.plane(link.unit(s[:, 0], s[:, 1]), f)
    g = np.linspace(ts[0], ts[-1], link.NLINE); yg = np.stack([np.interp(g, ts, y[:, a]) for a in (0, 1)], 1); k = np.polyfit(g - g.mean(), yg, 1); w = f[2] + k[1] @ f[:2]; w /= np.linalg.norm(w)
    return dict(id=f"{F.meta['sector']}-{i}", sector=F.meta['sector'], line=dict(start=ts[0], stop=ts[-1], ra=float(np.degrees(np.arctan2(w[1], w[0])) % 360), dec=float(np.degrees(np.arcsin(w[2]))), rate_ra=float(k[0][0] * link.AS), rate_dec=float(k[0][1] * link.AS), sigma_pos=sigma[0], sigma_rate=sigma[1]))


def one(p):
    import link
    f = link.fit(list(p)); return link.verdict(f), (None if f is None else {k: f[k] for k in ('prob', 'r', 'a', 'e', 'i', 'q')})


if __name__ == '__main__':
    A, B = [tuple(map(int, a.split(','))) for a in sys.argv[1:3]]; n = int(sys.argv[3]); mode = sys.argv[4]; sg = tuple(map(float, sys.argv[5:7])) or (6., 1.); m = int(np.ceil(np.sqrt(n)))
    a, b = draw(Fake(*A, mode), m, 1, sg), draw(Fake(*B, mode), m, 2, sg); P = [(x, y) for x in a for y in b][:n]; t0 = time.time()
    with ProcessPoolExecutor(int(os.environ.get("NP", 4))) as p: R = list(p.map(one, P, chunksize=20))
    L = [r[1] for r in R if r[0] == 'LINK']; import collections
    print(A, B, mode, 'errors', sg, 'pairs', len(P), 'links', len(L), 'rate %.5f' % (len(L) / len(P)), 'of them e<0.7 and i<45:', sum(l['e'] < .7 and l['i'] < 45 for l in L), dict(collections.Counter(r[0] for r in R)), f'{time.time()-t0:.0f} s')
