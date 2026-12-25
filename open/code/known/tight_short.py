"""Short-arc orbits and comets near the predicted place on their own last day: joint orbit with the ground places and the track. tight_short.py KNOWNDIR TRACKS.json WORKDIR (after tight.py)"""
import sys; from tight import *
TL, UL, RL, NL, IL, EL = lists(); out = {}; EN = A.earth(DAYS); short = np.array(['days' in str(i) or str(i).startswith('comet') for i in IL]); print('short-arc orbits and comet dates', short.sum())
rg = np.random.default_rng(9); mv = [(0., 0.)] + [(s * np.cos(a), s * np.sin(a)) for s, a in zip(rg.uniform(1, 4, 12), rg.uniform(0, 2 * np.pi, 12))]
for no, nm in (('C73', 'A34'), ('C17', 'A33'), ('C76', 'A35')):
    o = orbit_of(no, nm); c, u = where(o, DAYS, EN); x, _ = off(c, u, c); sd = np.sqrt((x**2).sum(-1).mean(1)); i = np.clip(np.round(TL - DAYS[0] - .5).astype(int), 0, len(DAYS) - 2); cc = (c[i] + c[i + 1]) / 2; cnt = []
    for a, e in mv:
        k = np.flatnonzero(short & (np.linalg.norm(shifted(UL, a, e) - cc, axis=1) * AS < 4 * sd[i] + 120)); L = []
        for z in k:
            w = str(IL[z]); el = EL[z]; tl = TL[z]; s_ = 1. if not w.startswith('comet') or w[17:].split()[0].endswith(mpcdate(tl)) else -1.; sp = min(max(int(w.split()[1]) - 1, 1), 30) if 'days' in w else 15; Y = elements_to_state(el[0], el[1], *np.radians(el[2:5]), el[5]); ts = np.array([tl, tl - s_ * sp]); P_ = own(np.repeat(Y, 2, 0), np.array([el[6]] * 2), ts, T, gm, G0, np.array([el[0]] * 2)); E3 = A.earth(ts); d = P_[:, :3] - E3; dl = np.linalg.norm(d, axis=1); d = d - P_[:, 3:] * (dl / C)[:, None]; v = shifted(d / np.linalg.norm(d, axis=1)[:, None], a, e); r = joint(o, np.c_[ts, v, E3, [2., 2.]]); L.append((r['chi2'], r['p'], str(NL[z]), w, mpcdate(tl), 'off %.1f arcmin' % (np.linalg.norm(v[0] - cc[z]) * AS / 60), 'a %.1f i %.1f r %.1f' % (el[0] / (1 - el[1]) if el[1] < 1 else 0, el[2], RL[z])))
        L.sort(); cnt.append((len(L), sum(l[1] > .001 for l in L)))
        if not a and not e: print(no, 'tried', len(L), L[:5], flush=True); out[no] = dict(tried=len(L), best=L[:8])
    print('  moved: tried, fit', cnt[1:], flush=True); out[no]['moved'] = cnt[1:]
json.dump(out, open(D / 'tight_short.json', 'w'), indent=0, default=str)
