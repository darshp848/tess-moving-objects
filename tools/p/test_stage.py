"""Every pair that links in a stored run must still link with the two-stage fit, and give the same chi-square."""
import json, sys, time, numpy as np, desk, link_all as A
from desk import link
R = json.load(open(sys.argv[1])); P = R['peaks']; Q = [r for r in R['links'] if r['kind'] in ('real', 'rev')]; n = ok = 0; bad = []; T = [0, 0]
for r in Q:
    a, b = dict(P[r['na']]), dict(P[r['nb']]); S = desk.Src(a, {b['sector']: (b['line']['start'], b['line']['stop'])}, 4.1 * A.s_d(a) + .4); f = link.frame_at(b['line']['ra'], b['line']['dec']); at = A.near(S, a, S.at(b['sector'], f)); L = {k: np.atleast_1d(v) for k, v in b['line'].items()}; c = desk.chi(at, desk.precision(at, (b['line']['sigma_pos'], b['line']['sigma_rate'])), desk.obs(L, f))[0]; o = at[0][np.argsort(c)]; res = []
    for k, st in enumerate((1e30, 400.)): desk.STAGE = st; t = time.time(); q = desk.quick(S, b, o); T[k] += time.time() - t; res.append(q)
    n += 1; same = link.verdict(res[0]) == link.verdict(res[1]) and (link.verdict(res[0]) != 'LINK' or abs(res[0]['chi2'] - res[1]['chi2']) < .3); ok += same
    if not same: bad.append((r['A'], r['B'], res[0] and round(res[0]['chi2'], 1), res[1] and round(res[1]['chi2'], 1)))
print(n, 'pairs,', ok, 'the same; seconds full and two-stage', np.round(T, 1)); print(bad[:10])
