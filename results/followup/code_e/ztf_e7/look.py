"""Checks on the final orbit, not part of any rule: seasons, odd/even images, share of single images, picture of the stack."""
import sys; from e7 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
nm, k, out, title = sys.argv[1:5]; o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / f'stage_{k}.pkl', 'rb')); F = f.YearFit(S, dict(np.load(o / f'cut_{k}.npz'))); n = len(F.day); al = np.ones(n, bool); X = np.linalg.solve(F.L, S['chain'][S['chain_z'].argmax()] - F.mu)[None]
a, b = [v[:, 0] for v in F.sums(X, al)]; sn = lambda m: round(float(a[m].sum() / np.sqrt(b[m].sum())), 1); d = F.day; i = np.arange(n); s = a / np.sqrt(np.maximum(b, 1e-9)); edges = [-600, -33, 33, 200, 500, 870, 1300, 1700, 2100, 2500, 2900]
print(nm, 'images', n, 'S/N all', sn(al), 'odd/even', sn(i % 2 == 0), sn(i % 2 == 1), 'by days', {f'{p}..{q}': (int(m.sum()), sn(m)) for p, q in zip(edges[:-1], edges[1:]) if (m := (d >= p) & (d < q)).any()}, 'positive share', round(float((s > 0).mean()), 2), 'highest single', round(float(s.max()), 1), 'ten heaviest images carry', round(float(np.sort(b)[::-1][:10].sum() / b.sum()), 2), 'without the ten best', round(float(np.delete(a, np.argsort(-s)[:10]).sum() / np.sqrt(np.delete(b, np.argsort(-s)[:10]).sum())), 1))
g = np.arange(-20, 20.5, 1.); W_ = [(-600, 200, 'to day 200'), (200, 500, 'days 200 to 500'), (500, 3000, 'after day 500'), (-600, 3000, 'all')]; fig, ax = plt.subplots(1, 4, figsize=(12, 3.4)); Z = {t: np.empty((len(g), len(g))) for *_, t in W_}
for y, N in enumerate(g):
    for x, E in enumerate(g):
        u, v = [q[:, 0] for q in F.read((E, N))]
        for p, q, t in W_: m = (d >= p) & (d < q); Z[t][y, x] = u[m].sum() / np.sqrt(max(v[m].sum(), 1e-9))
for A, (p, q, t) in zip(ax, W_): A.imshow(Z[t][:, ::-1], origin='lower', extent=(20, -20, -20, 20), cmap='gray', vmin=-3, vmax=8); A.set_title(f'{t}: {int(((d >= p) & (d < q)).sum())} images, S/N {Z[t][20, 20]:.1f}', fontsize=9)
fig.suptitle(title + ': ZTF difference images stacked along one orbit (arcsec, north up, east left)', fontsize=10); fig.tight_layout(); fig.savefig(out, dpi=65)
c = Z['all'].copy(); yy, xx = np.meshgrid(g, g, indexing='ij'); print('  highest elsewhere, 5 to 20 arcsec away', round(float(c[np.hypot(yy, xx) > 5].max()), 1), 'lowest', round(float(c.min()), 1))
