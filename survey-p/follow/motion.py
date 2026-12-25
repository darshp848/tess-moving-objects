"""Does the light of P4 move inside a night? All Mt Lemmon nights together. k = 0: fixed at its place at the middle of the night, k = 1: moving as the orbit says,
k = -1: moving the other way. Same images, same middle places. Light that is always there is not subtracted here; it would favour k = 0.
    python survey-p/follow/motion.py"""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
from round3 import cloud
P, C = cloud(json.load(open(out('P4r2') / 'chain.json'))['ground'], 300); Q = []
for nm in ('P4', 'P4r2'):
    L = [v for v in json.load(open(out(nm) / 'list.json'))['images'] if v['archive'] == 'G96']; pk = [pickle.load(open(f, 'rb')) for f in (fi.W / 'nights').glob(f'{nm}_0_0_g96*')]; use = {i for n in pk if isinstance(n, dict) for i in n['images']}
    for q in nights([v for v in L if v['image'] in use], C):
        # same places for the cutouts as in the first reading, so that they come from the cache
        C0 = cloud_of(json.load(open(out(nm) / 'cloud.json'))); r, d, _, _ = C0.places([v['jd'] for v in q], ['G96'] * len(q)); r0, d0 = fi.off(np.mean(r[0] + wrap(r - r[0])), d.mean(), 0, 0); I, _ = fi.load(q, r0, d0, HALF + 25); I = [m for m in I if m.zpsd < .6]; Q.append(I)
K = np.array([-2, -1.5, -1, -.5, 0, .5, 1, 1.5, 2, 3]); A = np.zeros(len(K)); B = np.zeros(len(K)); rows = []
for I in Q:
    t = np.array([m.jd for m in I]); r, d, _, _ = C.places(t, ['G96'] * len(t)); tm = t.mean(); rm, dm, _, _ = C.places([tm], ['G96']); e, n = wrap(r - rm[0]) * np.cos(np.radians(dm[0])) * 3600, (d - dm[0]) * 3600; a, b = np.zeros(len(K)), np.zeros(len(K))
    for m, x, y in zip(I, e, n):
        for j, k in enumerate(K):
            X = np.array([[k * x, k * x + 1.], [k * x, k * x + 1.]]); Y = np.array([[k * y, k * y], [k * y + 1., k * y + 1.]]); f, s = m.on(rm[0], dm[0], X, Y)
            if np.isfinite(f[0, 0]): a[j] += f[0, 0] / s ** 2; b[j] += 1 / s ** 2
    if (b > 0).all() and a[4] / np.sqrt(b[4]) < 20:      # a star lies on the place on 21 Sep 2025; that night was masked before too
        A += a; B += b; rows.append(dict(utc=Time(tm, format='jd').iso[:16], images=len(I), moves_arcsec=round(float(np.hypot(np.ptp(e), np.ptp(n))), 2), sn_fixed=round(float(a[4] / np.sqrt(b[4])), 1), sn_moving=round(float(a[6] / np.sqrt(b[6])), 1)))
S = A / np.sqrt(B); R = dict(nights=rows, k=K.tolist(), sum_sn=S.round(2).tolist(), chi2_gain_moving_over_fixed=round(float(S[6] ** 2 - S[4] ** 2), 1), chi2_gain_moving_over_backward=round(float(S[6] ** 2 - S[2] ** 2), 1)); dump(out('P4r3') / 'motion.json', R); print(json.dumps(R))
