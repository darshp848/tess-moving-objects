"""Normal places from ZTF sums: the images of a time bin are summed along the best orbit, the shift of that path with the highest sum gives the place at the weighted mean time. python normal.py SIG DIRS OUT EDGES..."""
import os, sys, json, glob, math, copy, numpy as np, zsum, cloud
from search import orbit
SIG, dirs, outf = sys.argv[1], sys.argv[2].split(','), sys.argv[3]; ED = [float(x) for x in sys.argv[4:]]; S = os.environ['S'] + '/ztf/'; C = cloud.Cloud(SIG, n=3000); q = json.load(open(os.environ['R'] + f'/pred/{SIG}_orbit.json')); z = np.load(S + f'{SIG.lower()}_orbits.npz'); k = int(np.argmin(np.abs(z['bary'] - np.array(q['best_bary'])).sum(1))); C.p = z['p'][[k, k]]; C.S = orbit.pack(C.fr, C.p, np.zeros(2)); C.S['Rsun'] = 1.; C.el = C.S['el']; C.span = 0; C.reach(900)
G = np.arange(-3, 3.01, .1); gx, gy = np.meshgrid(G, G); I = []
for d in dirs:
    for f in sorted(glob.glob(f'{S}cut/{d}/ztf*.npz')):
        u = np.load(f); m = zsum.maps(f, dict(f=os.path.basename(f).split('_')[3]), None, C.o['V'] - .2)
        if isinstance(m, str): continue
        t = float(u['t']); ra, de = C.places(t, 'ztf'); x = ((ra[0] - float(u['ra']) + 180) % 360 - 180) * math.cos(math.radians(float(u['de']))) * 3600; y = (de[0] - float(u['de'])) * 3600; a, off = zsum.lay([m[0]]); b, _ = zsum.lay([m[1]]); o = zsum.fast(np.stack([a, b], -1).astype('f4'), off, (x + gx).reshape(-1, 1).astype('f4'), (y + gy).reshape(-1, 1).astype('f4')); I.append((t, o))
obs = []; print('images', len(I))
for lo, hi in zip(ED[:-1], ED[1:]):
    J = [i for i in I if lo <= i[0] < hi]
    if len(J) < 3: continue
    o = sum(i[1].astype(float) for i in J); w = np.array([np.median(i[1][:, 1]) for i in J]); t = float(np.average([i[0] for i in J], weights=w)); s = np.maximum(o[:, 0], 0) / np.sqrt(np.maximum(o[:, 1], 1e-9)); p = np.exp(s * s / 2 - (s * s / 2).max()); p /= p.sum(); dx, dy = float(p @ gx.ravel()), float(p @ gy.ravel()); e = math.sqrt((p @ (gx.ravel() - dx)**2 + p @ (gy.ravel() - dy)**2) / 2); ra, de = C.places(t, 'ztf')
    r = [round(t, 5), round(float(ra[0] + dx / 3600 / math.cos(math.radians(de[0]))), 6), round(float(de[0] + dy / 3600), 6), round(max(e, .15), 2), 'ztf']; obs.append(r); print(r, 'images', len(J), 'S/N %.1f' % s.max(), 'shift from orbit %.2f %.2f' % (dx, dy), 'r %.2f' % (25 - 2.5 * math.log10(max(o[s.argmax(), 0] / o[s.argmax(), 1], 1e-3))), 'error %.2f' % e, flush=True)
json.dump(obs, open(outf, 'w'), indent=0)
