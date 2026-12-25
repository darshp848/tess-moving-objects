"""Control for cfht_c2.py: known asteroids in the same four CFHT exposures (JPL places seen from CFHT, code T14 position 568), blurred to a cloud of 43 x 24 arcsec and searched blind the same way."""
import sys, os, numpy as np, requests, cfht_c2 as c, cfht_near as n; sys.path.insert(0, os.environ['S'] + '/wt/lead/tools/b'); import archives
KS = '2501142p 2501143p 2501144p 2501145p'.split(); T = [59050.5670, 59050.5680, 59050.5689, 59050.5699]
for a, V in (('591295', 22.2), ('785624', 21.8), ('514893', 21.1)):
    q = archives.jpl_radec(a, T, center='568@399'); tag = 'X' + a; [print(n.one((tag, k, q[0, 0], q[0, 1], .045))) for k in KS]
    I = c.load(tag); I = [I[k] for k in c.REF(len(I))]
    for i in I: i['fw'] = c.wh(i)
    P0 = archives.jpl_radec(a, [i['t'] for i in I], center='568@399') if False else np.array([archives.jpl_radec(a, [i['t']], center='568@399')[0] for i in I]); g = np.random.default_rng(1); e = g.normal(size=(2, 4000)) * [[43 / 3600], [24 / 3600]] + g.normal(0, 20 / 3600, (2, 1)); P = [(p[0] + e[0], p[1] + e[1]) for p in P0]
    cs = [c.cat(i) for i in I]; c.tie(cs); M, mv = c.movers(I, cs, P, (V - 1.4, V + 1.5)); print(a, 'V', q[0, 4], 'images', len(I), 'motion', mv[-1].round(2), 'found', len(M))
    for m in M: d = np.hypot((m['ra'] - P0[0, 0]) * np.cos(np.radians(m['dec'])), m['dec'] - P0[0, 1]) * 3600; print('   %.2f arcsec from JPL' % d, {k: m[k] for k in ('n', 'mag', 'snr', 'rate', 'cloud_rate', 'rms')}, flush=True)
