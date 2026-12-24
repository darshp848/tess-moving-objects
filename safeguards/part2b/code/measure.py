"""python measure.py NAME [plant]     one night out for one object. Reads the raw cutouts of fetch.py.
Stages: matched filter with the published loader and cuts -> set of orbits rebuilt from the earlier windows -> best S/N of the
next window over the set, displaced sets, nights removed. With "plant": planted sources (rules (a) and (b)) at three places."""
from common import *
import pickle, types
name = sys.argv[1]; PLANT = 'plant' in sys.argv[2:]; o = OBJ[name]; t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.0f}s', *a, flush=True)
SHIFT = {'A21': 1.5, 'A11': 1.5, 'A22': 0., 'A13': 0.}[name]; NORB = 3000 if name == 'A22' else 400      # as in the published tests
RING = {'A22': (15., 60.), 'A13': (25., 95.)}.get(name); NDIS = {'A22': 300, 'A13': 500}.get(name, 200)
# published sampler and forward search (survey-e, years.py), only the part after the image lists
src = open(DL + 'ref/years.py').read(); ns = dict(np=np, orbit=orbit); exec(compile(src[src.index('def sample('):src.index('def forward(')], 'years', 'exec'), ns); sample = ns['sample']
cur = threading.local(); Z.get = lambda url, *a, **k: types.SimpleNamespace(content=(cur.r['psf'] if 'psf' in url else cur.r['diff']).tobytes())


CLIP = [True]; SH = Z.shift
def one(r, inj=None):
    c = DL + f"raw/{name}_{r['image']}.npz"
    if not os.path.exists(c): return 'not fetched'
    cur.r = np.load(c)
    if not cur.r['ok']: return 'not in the archive (404)'
    try: a, b = Z.load(r, r['ra'], r['dec'], o['half'], inj)
    except Exception as e: return f'{type(e).__name__}: {e}'[:45]
    s = a / np.sqrt(np.maximum(b, 1e-12))
    if name == 'A22':
        g = b > 0
        if g.mean() < .2: return 'mostly empty'
        n = max(1.4826 * np.median(abs(s[g])), 1); m = abs(s / n) > 6
    else:
        g = b > .3 * np.median(b[b > 0]) if (b > 0).any() else b > 0
        if g.mean() < .3: return 'mostly empty'
        n = 1.48 * np.median(np.abs(s[g])); m = np.abs(s) > 5 * n
        if not (.6 if name != 'A13' else 1 / 1.6) < n < 1.6: return 'noise scale off'
    if not CLIP[0]: m = np.zeros(m.shape, bool)
    return np.where(m, 0, a / n**2).astype('f4'), np.where(m, 0, b / n**2).astype('f4')


def cutouts(rows, inj=None):
    with cf.ThreadPoolExecutor(2) as p: return list(p.map(lambda i: one(rows[i], None if inj is None else inj[i]), range(len(rows))))


def frame():
    X, e = state(name); s, v = known.sun_state(e); H, W = X[:3] - s[0], X[3:] - v[0]; ea = lambda jd: (known.eph()[0, 3].compute(jd) + known.eph()[3, 399].compute(jd)) / known.AU - known.sun_state(jd)[0][0]; j = e
    for _ in range(6): d = np.linalg.norm(H - ea(j)); j = e + d / orbit.C
    R0 = ea(j); V0 = (ea(j + .01) - ea(j - .01)) / .02; n = (H - R0) / d; E = np.cross([0, 0, 1.], n); E /= np.linalg.norm(E); Q = np.cross(n, E); w = (W - V0) / d; fr = dict(t0=j - 2457000, R0=R0, V0=V0, n=n, e=E, q=Q); return fr, np.array([0, 0, w @ E, w @ Q, np.log(d), w @ n])


def fit(S, rows, cut):
    F = f.YearFit(S, {**{r['image']: np.array(c) for r, c in zip(rows, cut)}, **{'m_' + r['image']: np.array([r['t'], r['ra'], r['dec']]) for r in rows}}); return F


GR = [(0., 0.)] if not SHIFT else [(a * .75, b * .75) for a in range(-2, 3) for b in range(-2, 3) if np.hypot(a, b) <= 2]
def table(F, off=(0., 0.)):
    """per-image sums (images, shifts, orbits) of the set that F.sums prepared"""
    q = [F.read((off[0] + a, off[1] + b)) for a, b in GR]; return np.stack([v[0] for v in q], 1), np.stack([v[1] for v in q], 1)
sn = lambda a, b: a / np.sqrt(np.maximum(b, 1e-9))


def nights(a, b, rows, Ra=None, Rb=None):
    """a, b: per image sums of the frozen track. Ra, Rb: (images, set). One entry per night."""
    ni = np.array([int(r['t']) for r in rows]); from astropy.time import Time; L = []; A0, B0 = a.sum(), b.sum(); ta, tb = (Ra.sum(0), Rb.sum(0)) if Ra is not None else (None, None)
    for k in np.unique(ni):
        m = ni == k; e = dict(night=Time(float(k), format='mjd').iso[:10], images=int(m.sum()), weight_share=round(float(b[m].sum() / B0), 4), signal_share=round(float(a[m].sum() / A0), 4), sn_night_alone=round(float(sn(a[m].sum(), b[m].sum())), 2), F=round(float(sn(A0 - a[m].sum(), B0 - b[m].sum())), 2))
        if Ra is not None: e['R'] = round(float(sn(ta - Ra[m].sum(0), tb - Rb[m].sum(0)).max()), 2)
        L.append(e)
    lo = min(L, key=lambda e: e['F']); hw = max(L, key=lambda e: e['weight_share']); hs = max(L, key=lambda e: e['signal_share'])
    return dict(sn=round(float(sn(A0, B0)), 2), r_mag=round(float(25 - 2.5 * np.log10(max(A0 / B0, 1e-6))), 2), images=len(a), nights=len(L), lowest_F=lo['F'], lowest_F_night=lo['night'], lowest_R=min((e['R'] for e in L), default=None) if Ra is not None else None, heaviest=dict(night=hw['night'], weight_share=hw['weight_share']), most_signal=dict(night=hs['night'], signal_share=hs['signal_share']), per_night=L)


def search(F, rows, off=(0., 0.)):
    a, b = table(F, off); n = len(rows); a, b = a.reshape(n, -1), b.reshape(n, -1); z = sn(a.sum(0), b.sum(0)); k = z.argmax(); return nights(a[:, k], b[:, k], rows, a, b)


def verdict(q, dis, extent):
    full, low = q['sn'], q['lowest_F']; known_ = extent <= 2 and full > dis; c = lambda v: 'Holds' if v >= 8 else 'Holds, place known' if known_ and v >= 5 and v > dis else None
    return c(low) or ('Weak' if c(full) else 'Below the floor')


def dis_places(F, seed=2):
    E, N, _ = F.EN; ext = float(max(np.abs(E).max(), np.abs(N).max())); m = F.H - 4; lo = min(6 + ext, .6 * m); hi = m
    if RING: lo, hi = RING
    g = np.random.default_rng(seed); P = []
    while len(P) < NDIS:
        q = g.uniform(-hi, hi, 2)
        if lo < np.hypot(*q) < hi: P.append(q)
    return P


L = json.load(open(DL + f'lists/{name}.json')); rows = L['rows']; pc = DL + f'cuts/{name}.pkl'; miss = sum(not os.path.exists(DL + f"raw/{name}_{r['image']}.npz") for r in rows)
if os.path.exists(pc): cut = pickle.load(open(pc, 'rb'))
else:
    cut = cutouts(rows)
    if not miss: pickle.dump(cut, open(pc, 'wb'))
drop = {}
for w in o['windows']: drop[w] = dict(listed=sum(r['win'] == w for r in rows), why={k: sum(isinstance(c, str) and c == k and r['win'] == w for r, c in zip(rows, cut)) for k in {c for c, r in zip(cut, rows) if isinstance(c, str) and r['win'] == w}})
k = [i for i, c in enumerate(cut) if not isinstance(c, str)]; ROW = [rows[i] for i in k]; CUT = [cut[i] for i in k]; WIN = np.array([r['win'] for r in ROW]); say(name, 'listed', len(rows), 'missing', miss, 'usable', len(ROW), drop)


def cap(C):                                               # A13: no image over 15% of the weight of its window
    w = np.array([np.median(c[1]) for c in C]); q = np.ones(len(w))
    for _ in range(50): c = np.minimum(1, .15 * w.sum() / np.maximum(w, 1e-9)); w = w * c; q *= c
    return [(a * x, b * x) for (a, b), x in zip(C, q.astype('f4'))]
if name == 'A13':
    for w in o['windows']:
        i = np.where(WIN == w)[0]
        for j, c in zip(i, cap([CUT[j] for j in i])): CUT[j] = c

fr, p0 = frame(); AS = np.pi / 648000; g = np.random.default_rng(0)
sg = {'A21': (2.7, .33, .03, 3e-5), 'A11': (3.3, .42, .03, 3e-5), 'A22': (4., 1., .08, 1.2e-4), 'A13': (3., .1, .01, 1e-5)}[name]      # start: about the errors of the TESS track
S = dict(frame=fr, t0=fr['t0'], chain=p0 + g.normal(size=(4000, 6)) * [sg[0] * AS, sg[0] * AS, sg[1] * AS, sg[1] * AS, sg[2], sg[3]], chain_z=np.zeros(4000)); FIN = dict(frame=fr, t0=fr['t0'], chain=S['chain'], chain_z=S['chain_z'])
def frozen(S0, p, rw, ct, off=(0., 0.)):
    F = fit(S0, rw, ct); x = np.linalg.solve(F.L, p - F.mu)[None]; F.sums(x, np.ones(len(rw), bool)); a, b = F.read(off); return a[:, 0], b[:, 0]


res = dict(object=name, orbit_from=o['src'], made=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), images_missing=miss, dropped=drop, windows={}); fn = OUT / f'{name}{"_planted" if PLANT else ""}.json'; ws = list(o['windows']); done = []; sets = {}
sf = DL + f'cuts/{name}_sets.pkl'
if PLANT and os.path.exists(sf): sets = pickle.load(open(sf, 'rb'))
for w in ws if not PLANT else []:
    i = np.where(WIN == w)[0]; rw, ct = [ROW[j] for j in i], [CUT[j] for j in i]; pub = o['published'][w]; a, b = frozen(FIN, p0, rw, ct); P = nights(a, b, rw); r = dict(days=o['windows'][w], published_sn=pub[0], published_images=pub[1], P_published_final_orbit_no_search=P)
    if name == 'A13':
        J = json.load(open(SCR + '/wt/identity-2/identity2/results/A13_orbit_final.json')); o2 = dict(o, state=J['state']); OBJ['A13f'] = o2; F_, xx = None, None
        X, e = np.array(J['state']), J['epoch']; jd, ob = observer([q['t'] for q in rw]); O = orbit.Orbits(X[None], np.array([e]), jd.min() - 20, max(jd.max(), e) + 20, h=4.); U = np.array([O.seen(j, v)[0][:, 0] for j, v in zip(jd, ob)]); q_ = [f.offsets(u_[:, None], z['ra'], z['dec']) for u_, z in zip(U, rw)]; Fx = fit(FIN, rw, ct); Fx.EN = np.array([q[0] for q in q_]), np.array([q[1] for q in q_]), Fx.v; a, b = Fx.read((0., 0.)); r['P2_orbit_with_single_image_nights_no_search'] = nights(a[:, 0], b[:, 0], rw); r['P2_offset_arcsec_from_P'] = [round(float(np.abs(q).max()), 2) for q in Fx.EN[:2]]
    if done:                                             # the set: orbits of the earlier windows
        F = fit(S, rw, ct); ix = np.r_[S['chain_z'].argmax(), np.random.default_rng(5).choice(len(S['chain']), NORB - 1)]; x = np.linalg.solve(F.L, (S['chain'][ix] - F.mu).T).T; F.sums(x, np.ones(len(rw), bool)); E, N, _ = F.EN; q = search(F, rw); sets[w] = (S['chain'][ix], rw)
        ext = [round(2 * float(np.percentile(np.hypot(E[j] - np.median(E[j]), N[j] - np.median(N[j])), 95)), 2) for j in range(len(rw))]; Pd = dis_places(F); dis = []
        for d in Pd: ta, tb = table(F, d); dis.append(float(sn(ta.sum(0), tb.sum(0)).max()))
        r.update(set=dict(orbits=NORB, shifts=len(GR), shift_radius_arcsec=SHIFT, extent95_arcsec_smallest_and_largest=[min(ext), max(ext)], from_windows=done.copy()), search=q, back_within_10_percent=bool(abs(q['sn'] / pub[0] - 1) <= .1), displaced=dict(n=len(dis), highest=round(max(dis), 2), median=round(float(np.median(dis)), 2), as_good=int(sum(v >= q['sn'] for v in dis))), verdict=verdict(q, max(dis), max(ext) / 2))
        say(name, w, 'images', len(rw), 'nights', q['nights'], 'S/N', q['sn'], 'published', pub, 'lowest F', q['lowest_F'], q['lowest_F_night'], 'R', q['lowest_R'], 'heaviest', q['heaviest'], q['most_signal'], 'displaced', r['displaced'], 'extent', min(ext), max(ext), r['verdict'], '| P', P['sn'], P['lowest_F'])
    else: say(name, w, 'images', len(rw), 'published', pub, 'P', P['sn'], P['lowest_F'], P['lowest_F_night'], P['heaviest'], P['most_signal'])
    if name == 'A13': say('   P2', r['P2_orbit_with_single_image_nights_no_search']['sn'], r['P2_orbit_with_single_image_nights_no_search']['lowest_F'], r['P2_offset_arcsec_from_P'])
    res['windows'][w] = r; json.dump(res, open(fn, 'w'), indent=1); done.append(w)
    if w != ws[-1]:
        i = np.where(np.isin(WIN, done))[0]; F = fit(S, [ROW[j] for j in i], [CUT[j] for j in i]); X, l, z = sample(F, np.ones(len(i), bool)); p = F.mu + X @ F.L.T; el = orbit.pack(fr, p[[l.argmax()]], np.zeros(1))['el']; say('   orbits after', done, 'S/N', round(float(z[l.argmax()]), 2), {k: round(float(v[0]), 3) for k, v in el.items()}); r['fit_after'] = dict(sn=round(float(z[l.argmax()]), 2), elements={k: round(float(v[0]), 4) for k, v in el.items()}); S = dict(S, chain=p, chain_z=l)
if not PLANT:
    a, b = frozen(FIN, p0, ROW, CUT); res['all_windows_published_final_orbit_no_search'] = nights(a, b, ROW); say('all', {k: v for k, v in res['all_windows_published_final_orbit_no_search'].items() if k != 'per_night'}); json.dump(res, open(fn, 'w'), indent=1); pickle.dump(sets, open(sf, 'wb')); sys.exit()

# ---------- planted sources
main = json.load(open(OUT / f'{name}.json')); gp = np.random.default_rng(77); res = dict(object=name, made=res['made'], what='sources put into the raw difference images with their own PSF; same set, same removal', tests=[])
for w, (ch, rw) in sets.items():
    q0 = main['windows'][w]['search']; F = None; H = o['half']; pl = []
    while len(pl) < 3:
        ph, rr = gp.uniform(0, 2 * np.pi), gp.uniform(30, .6 * H); c = np.array([rr * np.cos(ph), rr * np.sin(ph)])
        if all(np.hypot(*(c - d)) > 25 for d in pl): pl.append(c)
    # track of the frozen best orbit = final published orbit, moved to each place
    X, e = state(name); off = np.array(pl)
    by = {}
    for r in rw: by.setdefault(int(r['t']), []).append(r)
    hv = q0['heaviest']['night']; from astropy.time import Time; hk = next(k for k in by if Time(float(k), format='mjd').iso[:10] == hv)
    W = q0['per_night']; wsh = q0['heaviest']['weight_share']; full = q0['sn']; ma = q0['r_mag']
    for kind in ('a', 'a, cubic interpolation of the PSF', 'b', 'b without the single-image limit', 'b without the single-image limit, scaled again'):
        CLIP[0] = 'without' not in kind; Z.shift = (lambda x, d, order: SH(x, d, order=3)) if 'cubic' in kind else SH
        # (b): S/N = flux * share * sqrt(total weight) = 9; the even source of flux f0 has S/N full = f0 * sqrt(total weight)
        mag = ma if kind[0] == 'a' else ma - 2.5 * np.log10(9 / full / wsh) if 'again' not in kind else mag - 2.5 * np.log10(9 / max(np.mean([t['sn'] for t in res['tests'][-3:]]), 1))
        inj = [(mag, off) if kind[0] == 'a' or int(r['t']) == hk else None for r in rw]; ct = cutouts(rw, inj); ok = [i for i, c in enumerate(ct) if not isinstance(c, str)]; r2, c2 = [rw[i] for i in ok], [ct[i] for i in ok]
        if name == 'A13': c2 = cap(c2)
        FF = dict(frame=fr, t0=fr['t0'], chain=ch, chain_z=np.zeros(len(ch))); F = fit(FF, r2, c2); F.sums(np.linalg.solve(F.L, (ch - F.mu).T).T, np.ones(len(r2), bool)); clear = main['windows'][w]['displaced']['highest']; ext = main['windows'][w]['set']['extent95_arcsec_smallest_and_largest'][1]
        for d in pl:
            q = search(F, r2, d); v = verdict(q, clear, ext / 2); res['tests'].append(dict(window=w, kind=kind, place_arcsec_E_N=[round(float(x), 1) for x in d], r_mag=round(float(mag), 2), night=hv if kind[0] != 'a' else 'all', sn=q['sn'], lowest_F=q['lowest_F'], lowest_F_night=q['lowest_F_night'], lowest_R=q['lowest_R'], most_signal=q['most_signal'], verdict=v)); say(name, w, res['tests'][-1])
        json.dump(res, open(fn, 'w'), indent=1)
