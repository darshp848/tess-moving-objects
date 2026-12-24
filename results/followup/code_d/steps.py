"""Refit with ZTF images, list more ZTF images, predict them (rule 5).
  python steps.py IN.pkl OUT.pkl NAME d0 d1 [d0 d1]   : cutouts for the days given, S/N on the orbits of IN.pkl against shifted places
  python steps.py --fit IN.pkl OUT.pkl NAME [NAME ..] : refit with the images of these sets (TESS + DECam + ZTF)"""
import sys, json, pickle, time
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_d')
from zs import D0, f, known, orbit
import numpy as np, refit
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u
HALF = 100


class Set_:
    """Matched-filter cutouts (1 arcsec pixels) of many images and the S/N of orbits in them."""
    def __init__(s, names):
        D = {}
        for n in names: D |= dict(np.load(D0 / f'cut_{n}.npz'))
        s.k = sorted((q[2:] for q in D if q.startswith('m_')), key=lambda q: D['m_' + q][0]); m = np.array([D['m_' + q] for q in s.k]); s.t = m[:, 0]; s.ra, s.de = m[:, 1], m[:, 2]; s.psi, s.phi = [np.array([D[q][i] for q in s.k]) for i in (0, 1)]; s.H = s.psi.shape[1] // 2; w = np.median(s.phi, axis=(1, 2)); c = np.minimum(1, .15 * w.sum() / np.maximum(w, 1e-9))[:, None, None]; s.psi, s.phi = s.psi * c, s.phi * c; s.w = np.median(s.phi, axis=(1, 2)); t = Time(s.t, format='mjd', scale='utc'); s.jd = t.tdb.jd; q = f.SITE['ztf']; s.ob = ((known.eph()[0, 3].compute(s.jd) + known.eph()[3, 399].compute(s.jd)) / known.AU).T + EarthLocation.from_geodetic(q[0] * u.deg, q[1] * u.deg, q[2] * u.m).get_gcrs_posvel(t)[0].xyz.to_value(u.au).T

    def tracks(s, S, p, h=4.):
        q = orbit.pack(S['frame'], p, np.zeros(len(p))); O = orbit.Orbits(q['bary'], q['jd'], min(s.jd.min(), q['jd'].min()) - 3 * h, max(s.jd.max(), q['jd'].max()) + 3 * h, h=h); return [np.array(v) for v in zip(*[f.offsets(O.seen(j, o)[0], a, d) for j, o, a, d in zip(s.jd, s.ob, s.ra, s.de)])]

    def sums(s, E, N, off=(0., 0.)):
        H = s.H; x, y = E + off[0] + H, N + off[1] + H; ok = (x > 0) & (x < 2 * H - 1) & (y > 0) & (y < 2 * H - 1); x, y = np.clip(x, 0, 2 * H - 1.01), np.clip(y, 0, 2 * H - 1.01); a, b = x.astype(int), y.astype(int); g, h = x - a, y - b; i = np.arange(len(E))[:, None]
        return [((1 - h) * ((1 - g) * M[i, b, a] + g * M[i, b, a + 1]) + h * ((1 - g) * M[i, b + 1, a] + g * M[i, b + 1, a + 1])) * ok for M in (s.psi, s.phi)]

    def sn(s, E, N, off=(0., 0.)): a, b = s.sums(E, N, off); return a.sum(0) / np.sqrt(np.maximum(b.sum(0), 1e-9))


def test(s, S, n=4000, nshift=300, lim=60, seed=5):
    rng = np.random.default_rng(seed); ch = S['chain']; E, N = s.tracks(S, ch[rng.choice(len(ch), min(n, len(ch)), replace=False)]); R = max(np.percentile(np.abs(E), 99.5), np.percentile(np.abs(N), 99.5)); lim = min(lim, s.H - R - 3); o3 = [(x * .75, y * .75) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y <= 4]; print('spread of the orbits, 99.5%, arcsec', round(float(R), 1), 'shifts up to', round(float(lim), 1), flush=True); assert lim > 25
    def best(o): return max((float((z := s.sn(E, N, (o[0] + a, o[1] + b))).max()), int(z.argmax()), (a, b)) for a, b in o3)
    v, k, off = best((0, 0)); c = []
    while len(c) < nshift:
        o = rng.uniform(-lim, lim, 2)
        if np.hypot(*o) > max(8, min(15, lim / 2)): c.append(best(o)[0])
    c = np.array(c); a, b = s.sums(E[:, [k]], N[:, [k]], off); a, b = a[:, 0], b[:, 0]; fl = np.array([q.split('_')[3] for q in s.k]); zp = dict(zg=.5, zr=0., zi=-.2)
    return dict(images=len(s.k), days=[round(float(s.t.min() - S['t0'] - 56999.5), 1), round(float(s.t.max() - S['t0'] - 56999.5), 1)], sn=round(v, 2), offset=off, shifted_median=round(float(np.median(c)), 2), shifted_max=round(float(c.max()), 2), p=round(float((1 + (c >= v).sum()) / (1 + len(c))), 4), positive_share=round(float((a[b > 0] > 0).mean()), 2), largest_weight=round(float((b / b.sum()).max()), 3), mags={q: [int((fl == q).sum()), round(float(25 + zp[q] - 2.5 * np.log10(max(a[fl == q].sum() / b[fl == q].sum(), 1e-6))), 2), round(float(a[fl == q].sum() / np.sqrt(b[fl == q].sum())), 1)] for q in sorted(set(fl))}, best_single=round(float((a / np.sqrt(np.maximum(b, 1e-9))).max()), 1))


def main():
    a = sys.argv[1:]
    if a[0] == '--fit':
        a = [x for x in a if not x.startswith('ground')]
        S0 = pickle.load(open(D0 / 'orbit.pkl', 'rb'))[1]; h, S = pickle.load(open(D0 / a[1], 'rb')); s = Set_(a[3:]); obs = json.load(open(D0 / (sys.argv.pop() if sys.argv[-1].startswith('ground') else 'ground.json'))); z = lambda p: s.sn(*s.tracks(S0, p)); rng = np.random.default_rng(3); c = S['chain'][rng.choice(len(S['chain']), min(60000, len(S['chain'])), replace=False)]; v = np.concatenate([z(c[k:k + 4000]) for k in range(0, len(c), 4000)]); w = np.exp(np.maximum(v, 0)**2 / 2 - v.max()**2 / 2); print('best S/N on the old orbits', v.max().round(2), 'effective number', (w.sum()**2 / (w**2).sum()).round(1), flush=True); st = c[np.argsort(-v)[:64]] if (w.sum()**2 / (w**2).sum()) < 20 else c[rng.choice(len(c), 64, p=w / w.sum())]
        R = refit.fit(S0, obs, steps=1000, ztf=z, start=st); v = z(R['chain'][-2000:]); print('S/N after the fit', v.max().round(2)); pickle.dump((h, R), open(D0 / a[2], 'wb')); C = f.Cloud(R, 1000, -600, 2700); m = C.T0 - 2400000.5; [print(d, [round(q, 5) for q in C.middle(m + d, 'ztf')], flush=True) for d in (-400, -140, -45, 0, 45, 135, 250, 365, 500, 1000, 1500, 2000)]; return
    h, S = pickle.load(open(D0 / a[0], 'rb')); nm = a[1]; days = [float(x) for x in a[2:]]; lf = D0 / f'list_{nm}.json'; C = f.Cloud(S, 1500, min(days) - 30, max(days) + 30)
    if not lf.exists():
        L = []
        for d0, d1 in zip(days[::2], days[1::2]): l, bad = f.ztf_years(C, first=d0, last=d1); L += [r for r in l if d0 <= r['day'] <= d1]; print('list', d0, d1, len(l), 'no answer', bad, flush=True)
        json.dump(L, open(lf, 'w'))
    L = json.load(open(lf)); L = sorted(sorted(L, key=lambda r: -r['maglim'])[:260], key=lambda r: r['mjd']); D = f.ztf_cutouts(C, L, D0 / f'cut_{nm}.npz', half=HALF, minlim=19.8); s = Set_([nm]); print('images', len(s.k), 'of', len(L), 'depth5', round(float(25 - 2.5 * np.log10(5 / np.sqrt(s.w.sum()))), 2), flush=True)
    if nm != 'near': r = test(s, S); print(json.dumps(r), flush=True); (D0 / f'test_{nm}.json').write_text(json.dumps(r, indent=1))


if __name__ == '__main__': main()
