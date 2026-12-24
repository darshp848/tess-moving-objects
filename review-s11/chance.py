"""Step 3c: how likely is a chance link. Region of S37 allowed by S11 alone, and the density of strong unrelated peaks in the survey."""
import json, numpy as np, orb, subprocess, re, rev, warnings
from astropy.wcs import WCS; from astropy.io import fits
from scipy.spatial import ConvexHull
warnings.filterwarnings('ignore')
g = np.load('fit1_s11.npy'); s11 = json.load(open('fit1_s11.json')); t0 = s11['t0']; d11 = orb.load_normal(11); obs0 = orb.Obs(d11['geo'])(np.array([t0]))[0]
ok = (g[:, 2] < g[:, 2].min() + 6.2) & (g[:, 8] <= 1.5)
print('S11-alone grid orbits allowed (chi2 within 6.2, e <= 1.5):', int(ok.sum()), 'of', len(g))
par = np.c_[g[ok, 3:7], g[ok, 0], g[ok, 1] / orb.KMS]
d37 = orb.load_normal(37); t37 = float(np.mean(d37['t'])); geo37 = d37['geo']
P = orb.Prop(t0, t0 - 5, t37 + 5, h=4.0).run(orb.state_from(par, t0, obs0))
tt = np.array([t37 - 0.5, t37, t37 + 0.5]); ob = orb.Obs(geo37)(tt)
ra, dec, dist, rh = P.observe(tt, ob)
W = {c: WCS(fits.Header.fromstring(json.load(open(rev.D + f's0037_1_{c}_meta.json'))['hdr'], sep='\n')) for c in (1, 2, 3, 4)}
w = W[2]
xy = [w.all_world2pix(np.c_[ra[k], dec[k]], 0, quiet=True) for k in range(3)]
v = xy[2] - xy[0]
x = xy[1][:, 0] - 44; y = xy[1][:, 1]
# sky area of the allowed region (tangent plane about the actual peak)
a0, d0 = np.mean(d37['ra']), np.mean(d37['dec'])
xi = (ra[1] - a0) * np.cos(np.radians(d0)); eta = dec[1] - d0
hull = ConvexHull(np.c_[xi, eta]); area = hull.volume
on2 = (x > 0) & (x < 2047) & (y > 0) & (y < 2047)
oncam = np.zeros(len(x), bool)
for c in W:
    p = W[c].all_world2pix(np.c_[ra[1], dec[1]], 0, quiet=True); oncam |= (p[:, 0] > 44) & (p[:, 0] < 2092) & (p[:, 1] > 0) & (p[:, 1] < 2048)
el_e = g[ok, 8]; el_i = g[ok, 10]
print('allowed region at S37 mid-time: hull area sq deg', area, 'extent deg in xi', xi.min(), xi.max(), 'eta', eta.min(), eta.max())
print('share of allowed grid orbits on S37 cam1 CCD2', on2.mean(), 'on camera 1', oncam.mean())
print('speed px/day on CCD2 (those on CCD2): min, max', np.hypot(*v[on2].T).min() if on2.any() else None, np.hypot(*v[on2].T).max() if on2.any() else None)
flux37 = 0.8936 * (g[ok, 11] * g[ok, 0]) ** 2 / (rh[1] * dist[1]) ** 2  # r at S11 x delta at S11 over same at S37
print('expected S37 flux range e/s (r^-2 delta^-2):', flux37.min(), flux37.max(), 'observed 0.69')
# distance of actual S37 peak from nearest allowed-grid prediction, position and velocity
xp, yp = 375.45, 1525.48
dd = np.hypot(x - xp, y - yp); k = dd.argmin()
print('nearest grid orbit to the actual S37 peak: px', dd[k], 'its velocity', v[k], 'observed (-12.22, -0.99)', 'e', el_e[k], 'i', el_i[k], 'dist11', g[ok, 0][k])
# how velocity varies over the allowed region on the CCD: local spread among orbits landing within 100 px
near = dd < 150
print('orbits within 150 px of the peak:', int(near.sum()), 'velocity range vx', v[near, 0].min() if near.any() else None, v[near, 0].max() if near.any() else None, 'vy', v[near, 1].min() if near.any() else None, v[near, 1].max() if near.any() else None)
np.save(orb.D + 'chance_region.npy', np.c_[x, y, v, el_e, el_i, g[ok, 0], g[ok, 1], xi, eta])
out = dict(n_allowed=int(ok.sum()), area_sqdeg=float(area), xi=[float(xi.min()), float(xi.max())], eta=[float(eta.min()), float(eta.max())], share_on_ccd=float(on2.mean()), share_on_cam=float(oncam.mean()), flux37=[float(flux37.min()), float(flux37.max())], nearest_px=float(dd[k]))
# survey peak density: forward peaks with z >= 15 that pass the cuts and have no known match, over all fast-range JSON files on the survey branches
branches = [b.strip() for b in subprocess.run(['git', 'branch', '-r'], capture_output=True, text=True, cwd='/home/user/tess-moving-objects').stdout.split('\n') if 'survey-' in b]
files = {}
for b in branches:
    for f in subprocess.run(['git', 'ls-tree', '-r', '--name-only', b, 'results/'], capture_output=True, text=True, cwd='/home/user/tess-moving-objects').stdout.split('\n'):
        m = re.match(r'results/part-[a-z]/(s\d{4}_\d_\d)\.json$', f)
        if m and m.group(1) not in files: files[m.group(1)] = (b, f)
cnt = {15: 0, 20: 0, 23: 0}; cntk = {15: 0, 20: 0, 23: 0}; rev_c = {15: 0, 20: 0, 23: 0}; nf = 0; rows = []
for name, (b, f) in sorted(files.items()):
    try: d = json.loads(subprocess.run(['git', 'show', f'{b}:{f}'], capture_output=True, text=True, cwd='/home/user/tess-moving-objects').stdout)
    except Exception: continue
    if d.get('mode') != 'fast' or 'peaks' not in d: continue
    nf += 1
    for p in d['peaks'].get('fwd', []):
        if not p.get('good'): continue
        for z in cnt:
            if p['z'] >= z:
                if p.get('known'): cntk[z] += 1
                else:
                    cnt[z] += 1
                    if z == 15: rows.append((name, round(p['z'], 1), round(p['x']), round(p['y']), round(p['vx'], 2), round(p['vy'], 2)))
    for p in d['peaks'].get('rev', []):
        if p.get('good'):
            for z in rev_c:
                if p['z'] >= z: rev_c[z] += 1
print('survey fast-range fields read:', nf, '| forward good peaks without known match, z>=15/20/23:', cnt, '| with known match:', cntk, '| reversed:', rev_c)
for r in rows: print('  ', r)
out.update(fields=nf, unknown=cnt, known=cntk, reversed=rev_c, unknown_list=rows)
json.dump(out, open('chance.json', 'w'), indent=1)
