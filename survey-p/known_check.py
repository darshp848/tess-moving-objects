"""Which known object could each peak of a finished field be?

  python survey-p/known_check.py SECTOR CAM CCD [--dir results/part-p] [--zmin 7.5] [--no-reverse] [--reverse-all] [--random N]

Reads sSSSS_C_D.json and sSSSS_C_D_slow.json, takes every forward peak with good and z >= zmin, writes survey-p/known/sSSSS_C_D.csv and .json and
prints a summary. Data: DESKDATA (default /home/user/deskdata), made by survey-p/desk/rebuild.sh. Sources, tests and gaps: survey-p/KNOWN-DESK.md.

Classes
  KNOWN           a listed object with a sound orbit lies within 3 px at mid-sector and its speed agrees within 1.5 px/day, or an object with any orbit
                  stays within 3 px all sector, or a published position lies within 3 px; and it is bright enough (at most 1.5 mag below the peak)
  PROBABLY KNOWN  within 6 px and 1.5 px/day; or a poor orbit within 3 px at mid-sector; or one orbit joins the track to an object of a short arc (reverse test)
  CROSS           catalogued asteroids cross the track: their light, added up, is 0.3 or more of what the peak needs and 0.3 or more of the signal
                  comes at those times; or the peak shares its path with a stronger one. Such a peak is probably made of asteroid pieces
  UNEXPLAINED     none of these. `leads` lists weaker possibilities; most of them are chance. It does not mean that nobody knows the object.
px = 21 arcsec."""
import os
for v in ('OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS', 'OMP_NUM_THREADS'): os.environ.setdefault(v, '1')
import argparse, csv, json, re, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE / 'desk'))
from fieldsky import Sky, Known, DATA, vec, ang                              # noqa: E402
import core, reverse                                                         # noqa: E402
TOL, WIDE, DV, FAINT = 3., 6., 1.5, 1.5


def load(d, s, c, k):
    out = []; miss = []
    for m, f in (('fast', ''), ('slow', '_slow')):
        p = Path(d) / f's{s:04}_{c}_{k}{f}.json'
        if not p.exists(): miss.append(p.name); continue
        r = json.load(open(p)); out += [dict(h, mode=m, tref=r['tref']) for h in r['peaks']['fwd']]
    return out, miss


def vpeak(h):
    """Brightness from the pipeline; peaks without it (only the strongest are measured) get V 22.6 at z 7.5, scaled with z."""
    V = (h.get('vet') or {}).get('V'); return float(V) if V and np.isfinite(V) else 22.6 - 2.5 * np.log10(h['z'] / 7.5)


def ours(S):
    """Our own signals: orbits carried to this sector (places on the plane), and open one-sector peaks of the same chip."""
    O = json.load(open(HERE / 'desk/our_orbits.json')); t = S.tt + 2457000.; ob = core.tess(t); R = {}
    for n, o in O.items():
        g = float(np.round(o['epoch'] - core.TG) + core.TG); X = np.array(o['state'], float); X[:3] += (g - o['epoch']) * X[3:]; D = core.look(X, g, t, ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]
        if D[S.m] @ S.c > np.cos(np.radians(14)): R[n] = S.pr(D)
    L = []
    for r in csv.DictReader(open(ROOT / 'results/OBJECTS.csv')):
        for a in re.finditer(r'S(\d+) (\d)-(\d)(?: (fast|slow))? \(([\d.-]+), ([\d.-]+)\)', r['name'] + ' ' + r['tess']):
            if tuple(int(a[i]) for i in (1, 2, 3)) == S.id: L.append((r['no'], float(a[5]), float(a[6]), r['status'], r['known_check'] or r['alias']))
    return R, L


class Pub:
    def __init__(s, S):
        s.z = z = np.load(DATA / 'work/pub.npz'); t = z['t'] - 2457000.; s.j = np.flatnonzero((t > S.t0 - 1) & (t < S.t1 + 1)); s.t = t[s.j]; s.u = vec(z['ra'][s.j], z['dec'][s.j]); s.name = z['name']; s.num = z['num'][s.j]; s.obs = z['obs'][s.j]
        ok = np.flatnonzero((z['rms'] < 1) & (z['arc'] > 25)); s.X = {}; tt = S.tt + 2457000.; ob = core.tess(tt)          # orbits fitted to the published positions
        mag = np.array([np.nan] * len(s.name)); first = np.unique(z['num'], return_index=True); mag[first[0]] = z['mag'][first[1]]
        for i in ok:
            X = z['state'][i]; g = float(np.round(z['epoch'][i] - core.TG) + core.TG); D = core.look(np.array(X), g, tt, ob, core.P, core.MASS); D /= np.linalg.norm(D, axis=1)[:, None]
            if D[S.m] @ S.c > np.cos(np.radians(12)): s.X[i] = S.pr(D)
        s.k = list(s.X); s.P = np.array([s.X[i] for i in s.k]).reshape(-1, len(tt), 2); s.arc = z['arc']; s.mag = mag
    def check(s, S, p, delta):
        out = []
        if len(s.k):
            a, five, dv = S.compare(p, s.P)
            for n in np.flatnonzero((a < 40) & (dv < DV)): i = s.k[n]; out.append(dict(name=str(s.name[i]), sep_px=round(float(a[n]), 1), max_px=round(float(five[n]), 1), dv=round(float(dv[n]), 2), arc_days=round(float(s.arc[i])), mag=round(float(s.mag[i]), 1)))
        if len(s.j):
            from scipy.interpolate import CubicSpline
            q = S.up(CubicSpline(S.tt, p)(s.t)); o = np.array([S.K.obs(float(x) + 2457000.) for x in s.t]); q = q * delta + o - s.obs; q /= np.linalg.norm(q, axis=1)[:, None]; d = ang(q, s.u) * 3600 / 21          # seen from the observer
            for n in np.flatnonzero(d < 6): out.append(dict(name=str(s.name[s.num[n]]), position_px=round(float(d[n]), 1), btjd=round(float(s.t[n]), 2)))
        return out


def direct(S, p, Vp):
    a, five, dv = S.compare(p); out = []; z = S.K.z
    for n in np.flatnonzero(((a < 15) & (dv < 2)) | (five < TOL)):
        U = str(z['U'][S.i[n]]).strip(); com = S.typ[n] == 'comet'; dim = S.V[n] > Vp + FAINT and not com
        if dim and S.V[n] > Vp + 3: continue
        sure = 'known' if not dim and (five[n] < TOL or a[n] <= TOL and dv[n] <= DV and S.sound[n]) else 'probable' if not dim and dv[n] <= DV and (a[n] <= TOL or a[n] <= WIDE and S.sound[n]) else 'near'
        out.append(dict(name=str(z['name'][S.i[n]]), type=str(S.typ[n]), V=round(float(S.V[n]), 1), r=round(float(S.r[n]), 1), sep_px=round(float(a[n]), 1), max_px=round(float(five[n]), 1), dv=round(float(dv[n]), 2), U=U or '-', arc=str(S.arc[n]), ref=str(z['ref'][S.i[n]]), sure=sure))
    return sorted(out, key=lambda r: (['known', 'probable', 'near'].index(r['sure']), r['sep_px'] + 2 * r['dv']))


def seg_share(S, h, *spans):
    """Share of the peak's signal in the segments that overlap any of the time spans (segments taken as equal in time)."""
    g = np.array(h.get('seg') or [], float)
    if not len(g): return float(len(spans) > 0)
    w = np.maximum(g, 0) * np.sqrt(np.maximum(np.array(h.get('segd', np.ones(len(g))), float), 0)); e = np.linspace(S.t0, S.t1, len(g) + 1); k = np.zeros(len(g), bool)
    for a, b in spans: k |= (e[1:] > a - .2) & (e[:-1] < b + .2)
    return float(w[k].sum() / max(w.sum(), 1e-9))


def examine(S, pub, our, H, P, n):
    h, p = H[n], P[n]; Vp = vpeak(h); K = S.K; u = S.up(p[S.m:S.m + 1])[0]; v = S.slope(p, 99.); r = dict(mode=h['mode'], z=round(h['z'], 2), x=round(h['x'], 1), y=round(h['y'], 1), V=round(Vp, 1), rate=round(float(np.hypot(*v)), 2), pa=round(float(np.degrees(np.arctan2(*S.sky(p)))) % 360, 1), delta=round(h['delta'], 1), ra=round(float(np.degrees(np.arctan2(u[1], u[0]))) % 360, 4), dec=round(float(np.degrees(np.arcsin(u[2]))), 4), btjd=round(S.tm, 2))
    r['known'] = direct(S, p, Vp); r['moves_like'] = S.kin(p); r['published'] = pub.check(S, p, h['delta'])
    R, L = our; r['ours'] = [dict(name=k, sep_px=round(float(a), 1), dv=round(float(dv), 2)) for k in R for a, _, dv in [[q[0] for q in S.compare(p, R[k][None])]] if a < 60 and dv < 2] + [dict(name=k, same_peak=True, status=st, note=nt[:80]) for k, x, y, st, nt in L if np.hypot(x - h['x'], y - h['y']) < 5]
    tr = S.dtrack(p); r['tracklets'] = K.tracklets(tr); X = S.shifted(p, Vp); r['reported'] = [q for q in X if q['list'] != 'MPC'][:6]; r['shifted'] = [q for q in X if q['list'] == 'MPC'][:6]
    names = {q['name'] for q in r['known'] if q['sure'] != 'near'}
    r['cross'] = [dict(name=str(K.z['name'][S.i[j]]), V=round(float(S.V[j]), 1), light=round(L_, 2), share_of_sector=round(f, 3), nearest_px=round(m, 1), btjd=[round(a, 1), round(b, 1)], signal_there=round(seg_share(S, h, (a, b)), 2)) for j, L_, f, a, b, m in S.crossing(p, Vp, S.X, S.V) if str(K.z['name'][S.i[j]]) not in names]
    r['cross_light'] = round(sum(q['light'] for q in r['cross']), 2); r['cross_covered'] = round(seg_share(S, h, *[q['btjd'] for q in r['cross'] if q['light'] > .2]), 2); r['cross'] = r['cross'][:5]
    r['lobe'] = []
    for j, q in enumerate(H):                                                # stronger peaks of either range that share the path
        if j == n or q['z'] <= h['z'] or np.hypot(*(P[j] - p).T).min() > 12: continue
        d = np.hypot(*(P[j] - p).T); dv = float(np.hypot(*(S.slope(P[j], 99.) - v))); f = float((d < 3.5).mean())
        if d[S.m] < 3 and dv < .8: r['lobe'].append(dict(peak=j, same=True, z=round(q['z'], 1), mode=q['mode'], share=round(f, 2)))
        elif f * q['z'] / h['z'] > .4: r['lobe'].append(dict(peak=j, same=False, z=round(q['z'], 1), mode=q['mode'], share=round(f, 2), x=round(q['x'], 1), y=round(q['y'], 1)))
    return r


def classify(r):
    k = r['known'][0] if r['known'] else None; pubk = [q for q in r['published'] if q.get('position_px', 99) < TOL or q.get('max_px', 99) < TOL]; own = [q for q in r['reported'] if q.get('own_px', 99) < 5]
    if k and k['sure'] == 'known': return 'KNOWN', f"{k['name']} ({k['type']}, V {k['V']}, {k['sep_px']} px, dv {k['dv']})"
    if pubk: return 'KNOWN', f"{pubk[0]['name']} (published position or orbit)"
    if own: return 'KNOWN', f"{own[0]['name']} (reported orbit at its own place, {own[0]['own_px']} px; {own[0]['list']})"
    o = [q for q in r['ours'] if q.get('sep_px', 99) < TOL and q['dv'] < 1]
    if o: return 'KNOWN', f"our own {o[0]['name']}"
    if k and k['sure'] == 'probable': return 'PROBABLY KNOWN', f"{k['name']} ({k['type']}, V {k['V']}, {k['sep_px']} px, dv {k['dv']}, U {k['U']})"
    if r['cross_light'] >= .3 and r['cross_covered'] >= .3: return 'CROSS', f"asteroid light {r['cross_light']} of the peak's own, {r['cross_covered']*100:.0f}% of the signal at those times: " + ', '.join(f"{q['name']} V {q['V']}" for q in r['cross'][:3] if q['light'] > .2)
    c = [q for q in r['lobe'] if not q['same']]
    if c: return 'CROSS', f"shares {c[0]['share']*100:.0f}% of its path with the {c[0]['mode']} peak z {c[0]['z']} at ({c[0]['x']:.0f}, {c[0]['y']:.0f})"
    b = [q for q in r.get('reverse', {}).get('best', []) if q['chi2'] < 16 and q['tess_max'] < 21 and q['arc_days'] >= 5]
    if b: return 'PROBABLY KNOWN', f"{b[0]['name']} (one orbit joins it: chi2 {b[0]['chi2']} for 10, arc {b[0]['arc_days']} d)"
    return 'UNEXPLAINED', ''


def leads(r):
    L = [f"near {q['name']} V {q['V']} {q['sep_px']} px dv {q['dv']} U {q['U']}" for q in r['known'] if q['sure'] == 'near'][:2] + [f"same peak as {q['name']} ({q['status']})" for q in r['ours'] if q.get('same_peak')]
    L += [f"tracklet {q['tracklet'].strip()} {q['sep_arcsec']} arcsec mag {q['mag']} n {q['nobs']}" for q in (r['tracklets'] or [])[:3]] + [f"{q['name']} shifted {q['shift_deg']} of {q['allowed_deg']} deg (V {q['V']}, {q['list'][:7]})" for q in [q for q in r['reported'] + r['shifted'] if abs(q['shift_deg']) < 3 and (q['list'] == 'MPC' or q['anomaly'])][:3]]
    L += [f"crossed by {q['name']} V {q['V']} (light {q['light']}, signal there {q['signal_there']})" for q in r['cross'][:2] if q['light'] > .2] + [f"reverse: {q['name']} chi2 {q['chi2']} arc {q['arc_days']} d" for q in r.get('reverse', {}).get('best', [])[:2] if q['chi2'] < 40]; return L


def backwards(S, h, p):
    k = np.linspace(0, len(S.tt) - 1, 5).astype(int); return reverse.test(reverse.places(S.tt[k], S.up(p)[k]), h['delta'], vpeak(h))


def run(K, s, c, k, d, zmin=7.5, rev=True, rev_all=False, rnd=0, out=True, log=print):
    T0 = time.time(); H, miss = load(d, s, c, k); S = Sky(K, s, c, k); pub = Pub(S); our = ours(S); P = [S.track(h, h['tref']) for h in H]; w = sorted((n for n, h in enumerate(H) if h.get('good') and h['z'] >= zmin), key=lambda n: -H[n]['z']); R = {}
    if miss: log('missing:', miss)
    log(f"S{s} {c}-{k}: {len(w)} forward peaks z >= {zmin}; {len(S.i)} catalogued objects near the chip; WCS from {S.wsrc}; BTJD {S.t0:.2f} to {S.t1:.2f}; ready after {time.time()-T0:.0f} s"); log('our own orbits within 14 deg:', sorted(our[0]) or 'none', '| published orbits near:', len(pub.k), '| published positions in this sector (all sky):', len(pub.j))
    for n in w:
        r = R[n] = examine(S, pub, our, H, P, n); r['class'], r['by'] = classify(r)
        if rev and r['class'] == 'UNEXPLAINED' and (rev_all or H[n]['z'] >= 8): r['reverse'] = backwards(S, H[n], P[n]); r['class'], r['by'] = classify(r)
    for n in w:                                                              # the same source in both ranges takes the better class
        for q in R[n]['lobe']:
            if q['same'] and q['peak'] in R and R[q['peak']]['class'] in ('KNOWN', 'PROBABLY KNOWN') and R[n]['class'] not in ('KNOWN',): R[n]['class'], R[n]['by'] = R[q['peak']]['class'], 'same source as the ' + q['mode'] + f" peak z {q['z']}: " + R[q['peak']]['by']
        k0 = R[n]['known'][0] if R[n]['known'] else None; b = [m for m in w if m != n and H[m]['z'] > H[n]['z'] and R[m]['known'] and k0 and R[m]['known'][0]['name'] == k0['name'] and R[m]['known'][0]['sure'] == 'known'] if R[n]['class'] == 'PROBABLY KNOWN' else []
        if b: R[n]['by'] += f"; the stronger peak z {H[b[0]]['z']:.1f} at ({H[b[0]]['x']:.0f}, {H[b[0]]['y']:.0f}) is the same object"
        R[n]['leads'] = leads(R[n]) if R[n]['class'] in ('UNEXPLAINED', 'PROBABLY KNOWN') else []
        kk = R[n]['known'][0]['type'] if R[n]['known'] and R[n]['known'][0]['sure'] != 'near' else None; mv = R[n]['moves_like']; tot = sum(mv.values()); R[n]['kind'] = kk or (next(iter(mv)) + '-like' if tot >= 3 and next(iter(mv.values())) >= .6 * tot else '')
    L = [R[n] for n in w]; t = S.K.planets(S.dtrack(P[w[0]])) if w else []; cnt = {q: sum(r['class'] == q for r in L) for q in ('KNOWN', 'PROBABLY KNOWN', 'CROSS', 'UNEXPLAINED')}; res = dict(sector=s, cam=c, ccd=k, zmin=zmin, counts=cnt, planets_of_strongest=t, peaks=L, seconds=round(time.time() - T0))
    if out:
        O = HERE / 'known'; O.mkdir(exist_ok=True); json.dump(res, open(O / f's{s:04}_{c}_{k}.json', 'w'), default=float)
        with open(O / f's{s:04}_{c}_{k}.csv', 'w', newline='') as f:
            W = csv.writer(f); W.writerow('range z x y ra dec btjd px_per_day pa_deg delta_fit V class kind by leads'.split())
            for r in L: W.writerow([r[q] for q in ('mode', 'z', 'x', 'y', 'ra', 'dec', 'btjd', 'rate', 'pa', 'delta', 'V', 'class', 'kind', 'by')] + ['; '.join(r['leads'])])
        for r in L: log(f"{r['mode']} z {r['z']:5.1f} ({r['x']:6.1f},{r['y']:6.1f}) RA {r['ra']:.3f} Dec {r['dec']:+.3f} {r['rate']:5.2f} px/d V {r['V']} | {r['class']} {r['by']}" + (f" | {r['kind']}" if r['class'] not in ('KNOWN',) else '') + (' | leads: ' + '; '.join(r['leads']) if r['leads'] else ''))
    log('counts', cnt, f'{time.time()-T0:.0f} s')
    S.last = L
    if rnd: res['random'] = random_tracks(S, pub, our, H, P, w, rnd, rev, log)
    return res


def random_tracks(S, pub, our, H, P, w, N, rev, log=print, seed=1):
    """The same peaks (motion, brightness, segments) put at random places of the chip: every match is chance."""
    g = np.random.default_rng(seed); out = []; t0 = time.time()
    for a in range(N):
        n = w[g.integers(len(w))]; h = dict(H[n]); h['x'], h['y'] = g.uniform(60, 1988, 2); h['tx'], h['ty'] = int(h['x']) // 256 * 256, int(h['y']) // 256 * 256; p = S.track(h, h['tref'])
        r = examine(S, pub, our, H + [h], P + [p], len(H)); r['class'], r['by'] = classify(r); u = r['class'] == 'UNEXPLAINED'
        if rev and u: r['reverse'] = backwards(S, h, p); r['class'], r['by'] = classify(r)
        out.append(r)
    c = {}
    for r in out: k = r['class'] + (' by reverse test' if r['class'] == 'PROBABLY KNOWN' and 'one orbit joins' in r['by'] else ''); c[k] = c.get(k, 0) + 1
    log(f'random tracks {N}:', c, 'with a tracklet', sum(bool(r['tracklets']) for r in out), 'with a shifted MPC orbit', sum(bool(r['shifted']) for r in out), 'with a shifted reported orbit', sum(bool(r['reported']) for r in out), 'with a near object', sum(any(q['sure'] == 'near' for q in r['known']) for r in out), f'{time.time()-t0:.0f} s')
    x = [r for r in S.last if r['class'] == 'KNOWN' and r['known'] and r['known'][0]['sure'] == 'known']; log('known objects that the CROSS rule alone would have taken away:', sum(r['cross_light'] >= .3 and r['cross_covered'] >= .3 for r in x), 'of', len(x))
    for r in out:
        if r['class'] in ('KNOWN', 'PROBABLY KNOWN'): log('   chance:', r['mode'], r['class'], r['by'])
    return dict(n=N, counts=c)


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('field', type=int, nargs=3); A.add_argument('--dir', default=str(ROOT / 'results/part-p')); A.add_argument('--zmin', type=float, default=7.5); A.add_argument('--no-reverse', action='store_true'); A.add_argument('--reverse-all', action='store_true'); A.add_argument('--random', type=int, default=0); a = A.parse_args()
    import fcntl; lock = open(DATA / 'lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX)      # one run at a time on this machine; a second one waits
    run(Known(DATA), *a.field, a.dir, a.zmin, not a.no_reverse, a.reverse_all, a.random)
