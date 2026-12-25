"""Known objects on a chip that was already cleaned (kept maps), the same test as the signals.  controls.py DIR SEC CAM CCD MODE"""
from part1 import *
def main(d, ch, mode, nmax=6):
    out = SC / ('p1_%d_%d_%d.json' % ch); J = json.load(open(out)); meta = json.load(open(d / 'meta.json')); cols = tuple(J['cols']); F = fld(d, mode, cols=cols); ya, yb = meta['rows']; C = {}
    L = [o for o in known.load_known(*ch) if 20.5 < o['V'] < 22.7 and o['r_au'] > 5 and o['rate_px_day'] < (18 if mode == 'fast' else 8.5) and len(o.get('track', [])) > 20 and all(ya + 12 < p[2] < yb - 12 and cols[0] + 12 < p[1] < cols[1] - 12 for p in o['track']) and o['track'][-1][0] - o['track'][0][0] > 20]; L.sort(key=lambda o: o['V'])
    for i, o in enumerate(L[:nmax]):
        try:
            tr = ctrl_track(o['desig'], o.get('type') == 'comet', FIRST[ch[0]], i); V = View(cloud.Cloud('K', n=5000, span=60, track=tr), meta); tk = np.array(o['track']); Q = V.q(F.t); T, z, ct = test(F, Q); j = T['j']; k = len(F.t) // 2; at = lambda q: np.array([np.interp(F.t[q], tk[:, 0], tk[:, 1]), np.interp(F.t[q], tk[:, 0], tk[:, 2])])
            T['miss_px'] = [round(float(np.hypot(*(Q[j][q] - at(q)))), 1) for q in (5, k, -6)]; T['V'] = round(float(vmag(flux_of(F, Q[j]))), 2); T['nearest_cloud_px'] = round(float(np.hypot(*(Q[:, k] - at(k)).T).min()), 2); C[o['desig']] = dict(name=o['name'], V=o['V'], r=o['r_au'], rate=o['rate_px_day'], mode={mode: T}); log('  control', o['name'], 'V', o['V'], 'r', o['r_au'], 'rate', o['rate_px_day'], 'found', T['best'], T['chance'], T['miss_px'], 'V', T['V'])
        except Exception as e: log('  control failed', o['desig'], repr(e)[:200])
    return C
if __name__ == '__main__':
    ch = tuple(map(int, sys.argv[2:5])); C = main(Path(sys.argv[1]), ch, sys.argv[5]); json.dump(C, open(SC / ('ctrl_%d_%d_%d.json' % ch), 'w'))
