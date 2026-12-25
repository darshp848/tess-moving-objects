"""S/N, brightness and free place of the best track of a sum, for every group of images (night, telescope): python groups.py C47 -> also writes $S/g96/<no>_obs.json for predict.py (groups with S/N 3 or more)."""
import sys, json, math, numpy as np, gsum, zsum, glist, cloud
no = sys.argv[1]; r = json.load(open(f'{zsum.S}res/{no}_45.json')); C = glist.make(no)
class L(gsum.Run):
    def __init__(s): s.no = no; s.C = C; s.skip = {}; s.V = C.o['V']; s.L = [q for q in json.load(open(f'{zsum.S}cut/{no}/list.json')) if abs(q['t'] - C.mjd0) < 45]; s.load(None); s.half = [a.shape[0] // 2 for a in s.A]
s = L(); O = []; assert len(s.L) == len(r['track']), (len(s.L), len(r['track']))
for f, (t, ra, de) in enumerate(r['track']):
    z = np.load(s.p(s.L[f])); H = s.half[f]; c = np.cos(np.radians(float(z['de']))); x, y = (ra - z['ra']) * c * 3600, (de - z['de']) * 3600; o = zsum.fine(s.A[f].ravel(), s.B[f].ravel(), np.array([[0, H]]), np.array([[x]]), np.array([[y]]))[0] / s.fr[f]; v = np.where(s.B[f] > 0, s.A[f] / np.sqrt(np.maximum(s.B[f] * s.fr[f], 1e-12)), 0); i, j = int(round(x)) + H, int(round(y)) + H; w = v[j - 2:j + 3, i - 2:i + 3]; q = np.unravel_index(w.argmax(), w.shape); e = np.clip(w - .5 * w[q], 0, None); yy, xx = np.mgrid[-2:3, -2:3]; e = e * (np.hypot(yy - q[0] + 2, xx - q[1] + 2) < 2.3); cx, cy = (e * xx).sum() / e.sum() + i - H, (e * yy).sum() / e.sum() + j - H; pk = float(w[q]); er = max(.2, 1.4 / max(pk, 1)); P = (float(z['ra']) + cx / 3600 / c, float(z['de']) + cy / 3600)
    one = [round(float(gsum.map_coordinates(s.iA[n], [[y + my + H], [x + mx + H]], order=1)[0] / math.sqrt(max(gsum.map_coordinates(s.iB[n], [[y + my + H], [x + mx + H]], order=1)[0], 1e-9))), 1) for n, (mx, my) in s.mem[f]]
    print(s.L[f]['name'][-32:], round(t, 5), 'S/N %.1f' % (o[0] / math.sqrt(o[1])), 'G %.2f' % (25 - 2.5 * math.log10(max(o[0], 1e-9) / o[1])), 'expected %.1f' % (10 ** (-.4 * (C.o['V'] - .2 - 25)) * math.sqrt(o[1])), 'peak %.1f at %+.1f %+.1f' % (pk, cx - x, cy - y), 'place %.6f %.6f +- %.2f' % (*P, er), 'images', one)
    if pk >= 3: O.append([t, *P, er])
json.dump(O, open(f'{zsum.S}{no}_obs.json', 'w'))
