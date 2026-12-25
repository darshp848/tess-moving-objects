"""Rule F2: neighbouring sectors with a small box.  part1.py [chip ...]   chip = 45,2,1  (all of common.P1 by default). Resumable per chip and signal.
Writes $S/tess/p1_<chip>.json; collect.py makes open/tess.json."""
from box import *
SEC = json.load(open(R / 'sectors.json')); TR = cloud.tracks(); log = lambda *a, flush=True: print(*a, flush=True)
FIRST = {45: 46, 46: 47, 42: 43, 43: 44, 70: 71, 44: 46}


def box_rows(ch, only=None):
    y = []
    for no, L in SEC.items():
        for b in L if isinstance(L, list) else []:
            if (b['sector'], b['cam'], b['ccd']) == ch and (not only or no in only): y.append((no, b, b['y'][0] - b['rate'][1] * 13.5, b['y'][2] + b['rate'][1] * 13.5))
    return y


def ctrl_track(desig, comet, sector, seed):
    f = known.field(sector, 1, 1); a, b = f['t0'], f['t1']; A = known.horizons(desig, comet, a, b); O = known.tess(sector); u = known.sky2unit(A[1], A[2]); tb = A[0] + (O(A[0]).T * u).sum(0) / C_; t = np.linspace(tb[0] + .3, tb[-1] - .3, 9)
    r = np.random.default_rng(seed); ra = np.interp(t, tb, np.unwrap(A[1], period=360)); de = np.interp(t, tb, A[2]); p, v = r.normal(0, 4, 2) / 3600, r.normal(0, .46, 2) / 3600; dt = t - t[4]
    return dict(no='K', name=desig, sector=sector, z=9.5, V=float(np.nanmedian(A[3])), track=dict(btjd=t.tolist(), ra=((ra + (p[0] + v[0] * dt) / np.cos(np.radians(de))) % 360).tolist(), dec=(de + p[1] + v[1] * dt).tolist()))


def flux_of(F, Q1, off=(0, 0)):
    a, b = raw(F, Q1[None], off); G = np.load(F.d / f'norm_{F.mode}.npy'); x, y = np.nanmedian(Q1, 0); g = float(G[int(np.clip(y, 0, 2047)) // 128, int(np.clip(x, 0, 2047)) // 128]); return float(a[0] / max(b[0], 1e-3) / np.sqrt(g))


def run(ch):
    B = box_rows(ch, os.environ.get('ONLY', '').split() or None); ya, yb = min(b[2] for b in B) - 110, max(b[3] for b in B) + 110; ya, yb = max(0, int(ya // 128 * 128)), min(2048, int(-(-yb // 128) * 128))
    while yb - ya < 640: ya, yb = max(0, ya - 128), min(2048, yb + 128)
    out = SC / ('p1_%d_%d_%d.json' % ch); J = json.load(open(out)) if out.exists() else dict(chip=ch, rows=[ya, yb], signals={}, controls={})
    log('CHIP', ch, 'rows', ya, yb, [b[0] for b in B])
    # known objects that will be treated like the signals: the nearest to the boxes in columns
    L = [o for o in known.load_known(*ch) if 20.5 < o['V'] < 22.7 and o['r_au'] > 5 and o['rate_px_day'] < 18 and len(o.get('track', [])) > 20 and all(ya + 12 < p[2] < yb - 12 and 12 < p[1] < 2036 for p in o['track']) and o['track'][-1][0] - o['track'][0][0] > 20]
    ca, cb = min(b[1]['x'][0] - b[1]['rate'][1] * 13 for b in B) - 200, max(b[1]['x'][2] + b[1]['rate'][1] * 13 for b in B) + 200; ex = lambda o: (min(p[1] for p in o['track']) - 60, max(p[1] for p in o['track']) + 60)
    L = [o for o in L if o['V'] < 22.6]; L.sort(key=lambda o: max(ca - ex(o)[0], ex(o)[1] - cb, 0) + 300 * max(0, o['V'] - 21.8)); L = L[:6]
    for o in L[:3]: ca, cb = min(ca, ex(o)[0]), max(cb, ex(o)[1])
    ca, cb = max(0, int(ca // 128 * 128)), min(2048, int(-(-cb // 128) * 128)); cols = (ca, cb); L = [o for o in L if ex(o)[0] > ca - 60 and ex(o)[1] < cb + 60]; log('columns', cols, 'controls', [(o['desig'], o['V'], o['r_au'], o['rate_px_day']) for o in L])
    d = load_rows(*ch, ya, yb, log=log, cols=cols); meta = json.load(open(d / 'meta.json')); ya, yb = meta['rows']
    MD = sorted({'fast' if b[1]['rate'][1] > 8.5 else 'slow' for b in B}); J['cols'] = cols       # 1 h bins only where the box moves faster than 8.5 px/day (set before looking)
    for m in MD:
        if not (d / f'ok_{m}').exists(): clean_rows(d, m, log=log, cols=cols); (d / f'ok_{m}').touch()
    FF = {m: fld(d, m, cols=cols) for m in MD}; planted = []; todo = []; pick = lambda rate: 'fast' if rate > 8.5 and 'fast' in FF else 'slow' if 'slow' in FF else 'fast'
    for no, b, _, _ in B:
        Cl = cloud.Cloud(no, n=5000, span=60); V = View(Cl, meta); V2pred = float(b['V'][1]); fl1 = float(flux(V2pred)); r = dict(box=dict(x=b['x'], y=b['y'], rate=b['rate'][1]), V_first=Cl.o['V'], V_pred=V2pred, mode={})
        for m, F in [(pick(b['rate'][1]), FF[pick(b['rate'][1])])]:
            Q = V.q(F.t); T, z, ct = test(F, Q); j = T['j']; f = flux_of(F, Q[j]); ra, de = V.w.all_pix2world([Q[j][len(F.t) // 2]], 0)[0]
            T.update(x=round(float(Q[j][len(F.t) // 2, 0]), 1), y=round(float(Q[j][len(F.t) // 2, 1]), 1), btjd=round(float(F.t[len(F.t) // 2]), 3), ra=round(float(ra), 4), dec=round(float(de), 4), V=round(float(vmag(f)), 2), flux_ratio=round(f / fl1, 2), a=round(float(Cl.el['a'][j]), 1), e=round(float(Cl.el['e'][j]), 3), i=round(float(Cl.el['i'][j]), 1), r=round(float(Cl.el['r'][j]), 1), state=dict(jd=float(Cl.S['jd'][j]), bary=Cl.S['bary'][j].tolist())); r['mode'][m] = T
        log(no, {m: (T['best'], T['chance'], T['moved_pct_5_50_95_max'], T['good'], T['V']) for m, T in r['mode'].items()}); J['signals'][no] = r; todo.append((no, V, V2pred)); json.dump(J, open(out, 'w'))
    for i, o in enumerate(L[:8]):
        try:
            tr = ctrl_track(o['desig'], o.get('type') == 'comet', FIRST[ch[0]], i); Cl = cloud.Cloud('K', n=5000, span=60, track=tr); V = View(Cl, meta); c = dict(name=o['name'], V=o['V'], r=o['r_au'], rate=o['rate_px_day'], mode={}); tk = np.array(o['track'])
            for m, F in [(pick(o['rate_px_day']), FF[pick(o['rate_px_day'])])]:
                Q = V.q(F.t); T, z, ct = test(F, Q); j = T['j']; k = len(F.t) // 2; mi = [float(np.hypot(*(Q[j][q] - [np.interp(F.t[q], tk[:, 0], tk[:, 1]), np.interp(F.t[q], tk[:, 0], tk[:, 2])]))) for q in (5, k, -6)]; T['miss_px'] = np.round(mi, 1).tolist(); T['V'] = round(float(vmag(flux_of(F, Q[j]))), 2); T['nearest_cloud_px'] = round(float(np.hypot(*(Q[:, k] - [np.interp(F.t[k], tk[:, 0], tk[:, 1]), np.interp(F.t[k], tk[:, 0], tk[:, 2])]).T).min()), 2); c['mode'][m] = T
            J['controls'][o['desig']] = c; log('  control', o['name'], o['V'], o['r_au'], o['rate_px_day'], {m: (T['best'], T['chance'], T['miss_px'], T['V']) for m, T in c['mode'].items()})
        except Exception as e: log('  control failed', o['desig'], repr(e)[:200])
        json.dump(J, open(out, 'w'))
    # planted copies: all signals of the chip in one go, then clean again
    P = []; r = np.random.default_rng(9)
    for no, V, vp in todo:
        Cl2 = cloud.Cloud(no, n=200, seed=77, span=60); V2 = View(Cl2, meta); F = FF[list(J['signals'][no]['mode'])[0]]; O = offsets(F, V.q(F.t), 600, 3, 25, (260, 130)); keep = []
        for o in O:
            if len(keep) < 48 and all(np.hypot(*(V.mid + o - p[5])) > 16 for p in P if p[0]) : keep.append(o); k = int(r.integers(200)); P.append((no, k, o, V2, vp + (.5 if len(keep) % 2 else 0.), V.mid + o))
    log('planting', len(P)); old = plant(d, [((lambda t, k=k, o=o, V2=V2: V2.q(t, k) + o), float(flux(vp))) for no, k, o, V2, vp, _ in P]); 
    for m in MD:
        clean_rows(d, m, '_inj', log=log, cols=cols); F = fld(d, m, '_inj', cols)
        for no, V, vp in todo:
            if m not in J['signals'][no]['mode']: continue
            T = J['signals'][no]['mode'][m]; Q = V.q(F.t); res = []
            for n_, k, o, V2, pv, _ in P:
                if n_ != no: continue
                z = (zr(*raw(F, Q, o), T['lim']) - T['m']) / T['sd']; j = int(np.nanargmax(z)) if np.isfinite(z).any() else 0; q = Q[j] + o; tq = V2.q(F.t, k) + o; h = len(F.t) // 2; z0 = (zr(*raw(FF[m], Q, o), T['lim']) - T['m']) / T['sd']; res.append((round(float(np.nan_to_num(z[j])), 2), round(float(np.hypot(*(q[h] - tq[h]))), 1), round(float(np.nanmax(np.nan_to_num(z0))), 2), pv))
            T['planted'] = {}
            for nm, pv in (('same_flux', vp), ('half_mag_fainter', vp + .5)):
                e = [q for q in res if abs(q[3] - pv) < .01]; T['planted'][nm] = dict(V=round(pv, 2), n=len(e), found5=sum(q[0] >= 5 and q[1] < 3 for q in e), median=round(float(np.median([q[0] for q in e])), 2) if e else None, higher_than_observed=sum(q[0] > T['best'] for q in e), all=[q[:3] for q in e]); log('  planted', no, m, nm, {k: v for k, v in T['planted'][nm].items() if k != 'all'})
        for a in 'ND': (d / f'{a}_{m}_inj.npy').unlink()
        json.dump(J, open(out, 'w'))
    unplant(d, old); J['done'] = True; json.dump(J, open(out, 'w'))


if __name__ == '__main__':
    for a in ([tuple(map(int, x.split(','))) for x in sys.argv[1:]] or P1):
        if (SC / 'STOP1').exists() and not os.environ.get('GO'): break
        f = SC / ('p1_%d_%d_%d.json' % a)
        if f.exists() and json.load(open(f)).get('done'): continue
        t = time.time()
        try: run(a)
        except Exception: import traceback; traceback.print_exc()
        log('chip', a, f'{time.time()-t:.0f}s'); import shutil; dd = DATA / ('s%04d_%d_%d' % a)
        if not os.environ.get('KEEP'): shutil.rmtree(dd, ignore_errors=True)
