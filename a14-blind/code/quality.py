"""Quality of every image. Prints and stores depth, star width, scale, share of the strip that is masked; NOT the brightness on the strip.  quality.py WORKDIR"""
from maps import *; from get_ps1 import name; from family import *; from multiprocessing import Pool
CAP = 1.0
def build(L):
    """list entries + sky track and expected magnitude"""
    F = Family(); k0 = list(F.s).index(0.); utc = [(Time(q['mjd'], format='mjd', scale='tai') + 22 / 86400).utc.isot for q in L]; jd, O = observer(utc, ['F51'] * len(L)); f = orbit(F.X[k0], F.ep, min(jd) - 1, max(jd) + 1)
    for q, j, o in zip(L, jd, O): X = f(j - .09)[0, :3]; a, b = X - bodies(j)[0], X - o; r, d = np.linalg.norm(a), np.linalg.norm(b); q.update(m=float(mag(q['band'], r, d, np.degrees(np.arccos(a @ b / r / d)))), r=r, delta=d)
    return F
def paths(fn, q): return name(fn), name(fn.split('.wrp.')[0] + f".stk.{q['band']}.unconv.fits").replace('.npz', '.%d.npz' % int(q['mjd']))
def one(a):
    q, fn, tr = a; r = dict(id=q['id'], file=fn.split('/')[-1], band=q['band'], mjd=q['mjd'], m=q['m'])
    try: I = Image(*paths(fn, q))
    except Exception as e: r['err'] = repr(e)[:100]; return r
    if I.err: r['err'] = I.err; return r
    x, y = I.wcs.all_world2pix(tr[:, 0], tr[:, 1], 0); v, sd = I.at(x, y); f = 10**(-.4 * (q['m'] - 25)) * I.scale; ns = np.isfinite(v); r.update(mid=(Time(I.h['MJD-OBS'], format='mjd', scale='tai') + I.exp / 172800).utc.isot, exp=I.exp, fwhm=round(I.fwhm, 2), nstar=I.nstar, trans=round(I.trans, 3), stack_exp=I.exps, shift=np.round(I.shift, 3).tolist(), usable=round(float(ns.mean()), 3), lim5=round(float(25 - 2.5 * np.log10(5 * np.median(sd) / I.scale)), 2), expected_sn=round(float(f / np.median(sd)), 2)); return r
if __name__ == '__main__':
    L = json.load(open(HERE + '/ps1_all.json')); F = build(L); N = F.nodes([(Time(q['mjd'], format='mjd', scale='tai') + 22 / 86400).utc.isot for q in L], 'F51', T=(0,))[0]; g = np.arange(-105, 105.1, 1); J = []
    for i, q in enumerate(L):
        tr = np.c_[CubicSpline(F.s, N[:, i, 0])(g), CubicSpline(F.s, N[:, i, 1])(g)]; J += [(q, fn, tr) for fn in q['files']]
    with Pool(4) as p: R = p.map(one, J, chunksize=2)
    json.dump(R, open(HERE + '/quality.json', 'w'), indent=0)
    for r in R: print(r['id'], '%.2f' % r['m'], r.get('err') or [r[k] for k in ('exp', 'fwhm', 'nstar', 'trans', 'stack_exp', 'shift', 'usable', 'lim5', 'expected_sn')])
    e = np.array([r.get('expected_sn', 0)**2 * r.get('usable', 0) for r in R]); print('sum of expected S/N, all: %.1f' % np.sqrt(e.sum()))
