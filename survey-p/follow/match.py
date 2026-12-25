"""Second TESS sector for one followed peak. Box first, then the match. Nothing is sent to anyone.
    python survey-p/follow/match.py box P1 70 1-3 1-2       writes follow/P1/box_s0070.json (before the sector's result is read)
    python survey-p/follow/match.py match P1 70 1-3         reads results/part-p/s0070_1_3.json and ..._slow.json
Rule, written before the result exists: a forward peak that passes the cuts, z >= 6.5, not a known object; within 15 px of the band (the central 95% across
the cloud); speed within 0.5 px/day of an allowed orbit there; joint orbit (tools/c/link.py, three places per sector, 8 arcsec each) with
probability over 0.001, bound, 5 to 150 au; brightness ratio, after distance and phase, within a factor 1.6; fewer than 0.05 links expected by chance.
Chance: every reversed peak (velocity turned round) and every forward peak, moved by 100 to 400 px in a random direction, through the same steps.
A forward peak that links is left out of the chance count and shown apart."""
import json, os, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
os.environ.setdefault('LINK_CACHE', str(fi.W / 'linkcache')); sys.path.insert(0, str(ROOT / 'tools/c')); import link as lk
PAD, DV, ZMIN, FR, NS = 15., .5, 6.5, 1.6, 200


def bright(r, d, R): return known.vmag(0., .15, 0, r, d, R)
def box(nm, sec, chips):
    P = json.load(open(out(nm) / 'cloud.json')); C = cloud_of(P, n=12000, seed=7); S = C.tess_form(P['V']); O = orbit.Orbits(C.X, np.full(len(C.X), C.t0), C.t0 - 40, known.mids()[sec] + 40) if known.mids()[sec] > C.t0 else orbit.Orbits(C.X, np.full(len(C.X), C.t0), known.mids()[sec] - 40, C.t0 + 40)
    V0 = bright(S['el']['r'], S['delta'], S['Rsun']); B = dict(written=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), rule=__doc__.split('Rule, ')[1], sector=sec, chips={})
    for q in chips:
        c, k = map(int, q.split('-')); f = known.field(sec, c, k); w = known.wcs_of(f); ob = known.tess(sec); tm = (f['t0'] + f['t1']) / 2; X = []
        TT = np.linspace(f['t0'] + .1, f['t1'] - .1, 9)
        for t in TT: u, d, r = O.seen(t + 2457000, ob(t)); x, y = known.sky2pix(w, *known.unit2sky(u)); X.append(np.c_[x, y]); 
        u, d, r = O.seen(tm + 2457000, ob(tm)); V = P['V'] + bright(r, d, np.linalg.norm(ob(tm) - known.sun_state(tm + 2457000)[0][0])) - V0; X = np.array(X); g = (TT - tm) / ((TT - tm) ** 2).sum(); v = np.tensordot(g, X, 1)      # mean speed over the sector, as the search gives it
        on = np.isfinite(X).all((0, 2)) & (X[4] > -PAD).all(1) & (X[4] < 2048 + PAD).all(1); a = X[4][on]; v = v[on]; V = V[on]
        if on.sum() < 50: B['chips'][q] = dict(share=float(on.mean())); continue
        m = a.mean(0); U = np.linalg.svd(a - m, full_matrices=False)[2]; L, A = ((a - m) @ U.T).T; p = np.polyfit(L, A, 3); s = A - np.polyval(p, L); lo, hi = np.percentile(s, [2.5, 97.5]); sp = np.hypot(*v.T); g = np.linspace(*np.percentile(L, [1, 99]), 9); mid = m + np.c_[g, np.polyval(p, g)] @ U; keep = (s > lo) & (s < hi)
        i = np.random.default_rng(1).permutation(np.where(keep)[0])[:2500]
        B['chips'][q] = dict(share=round(float(on.mean()), 3), btjd_mid=tm, middle_of_band=mid.round(1).tolist(), width95_px=round(float(hi - lo), 1), speed_px_day_95=np.percentile(sp, [2.5, 50, 97.5]).round(2).tolist(), speed_all=[round(float(sp.min()), 2), round(float(sp.max()), 2)], V_95=np.percentile(V, [2.5, 50, 97.5]).round(2).tolist(), points_x_y_vx_vy_V=np.c_[a, v, V][i].round(2).tolist())
        log(nm, 'S%d' % sec, q, {a_: b for a_, b in B['chips'][q].items() if a_ != 'points_x_y_vx_vy_V'})
    f = out(nm) / f'box_s{sec:04}.json'; dump(f, B); f.write_text(json.dumps(B)); return B


def points(J, h):
    jd, ra, de = track(J, {k: v for k, v in h.items() if k != 'ends'}); return dict(id=f"{J['sector']}-{h['x']:.0f}-{h['y']:.0f}", sector=J['sector'], points=[[float(j), float(r), float(d), SIG] for j, r, d in zip(jd, ra, de)])


def flux_scale(Js):
    """V = V0 - 2.5 log(z0 / sqrt(weight)) from the peaks of this field that have a measured V; used for peaks below 7.5, which have none."""
    q = [h['vet']['V'] + 2.5 * np.log10(h['z0'] / np.sqrt(h['d'])) for J in Js for h in J['peaks']['fwd'] if h.get('good') and (h.get('vet') or {}).get('V')]; return (float(np.median(q)), float(np.std(q)), len(q)) if q else (None, None, 0)


def test(h, J, T, B, P, k0):
    """Which steps a peak passes: 0 none, 1 box, 2 speed, 3 orbit, 4 brightness."""
    A = B['np']; d = np.hypot(A[:, 0] - h['x'], A[:, 1] - h['y']); m = d < PAD + 4      # 4 px: half the spacing of the stored points at most
    if not (d < PAD).any() and not m.any(): return 0, None
    if d.min() > PAD: return 0, None
    if np.abs(np.hypot(*A[m, 2:4].T) - np.hypot(h['vx'], h['vy'])).min() > DV: return 1, None
    r = lk.fit([T, points(J, h)])
    if lk.verdict(r) != 'LINK': return 2, r
    V = (h.get('vet') or {}).get('V') or (k0 - 2.5 * np.log10(h['z0'] / np.sqrt(h['d'])) if k0 else None); r['V'] = V
    if V is None: return 3, r
    # brightness expected in this sector from the one orbit
    E = float(np.median(A[m, 4])); r['V_expected'] = E; r['flux_ratio'] = float(10 ** (.4 * (E - (V - .45)))); return (4 if 1 / FR <= r['flux_ratio'] <= FR else 3), r


def match(nm, sec, q, files=None, ns=NS):
    P = json.load(open(out(nm) / 'cloud.json')); B = json.load(open(out(nm) / f'box_s{sec:04}.json'))['chips'][q]; B['np'] = np.array(B['points_x_y_vx_vy_V']); c, k = q.split('-'); files = files or [ROOT / f'results/part-p/s{sec:04}_{c}_{k}{m}.json' for m in ('', '_slow')]; Js = [json.load(open(f)) for f in files if Path(f).exists()]; T = dict(id=nm, sector=P['sector'], points=[[j, r, d, SIG] for j, r, d in zip(*[P['tess'][a] for a in ('jd', 'ra', 'dec')])])
    if not Js: raise SystemExit('no result yet')
    k0, sd, n0 = flux_scale(Js); R = dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), signal=nm, sector=sec, chip=q, files=[Path(f).name for f in files if Path(f).exists()], brightness_scale=dict(peaks=n0, scatter=sd), in_box=[]); H = [(J, h, s) for J in Js for s in ('fwd', 'rev') for h in J['peaks'].get(s, []) if h.get('good') and h['z'] >= ZMIN and not h.get('known')]
    for J, h, s in H:
        if s == 'fwd':
            g, r = test(h, J, T, B, P, k0)
            if g: R['in_box'].append(dict(x=h['x'], y=h['y'], vx=h['vx'], vy=h['vy'], z=h['z'], range=J['mode'], passes=['', 'box', 'speed', 'orbit', 'all'][g], **({a: r[a] for a in ('prob', 'chi2', 'a', 'e', 'i', 'q', 'r', 'V', 'V_expected', 'flux_ratio') if a in r} if r else {})))
    rg = np.random.default_rng(3); cnt = {}
    own = {(q['x'], q['y']) for q in R['in_box'] if q['passes'] == 'all'}      # a peak that links is no measure of chance: it has the right speed. Counted apart
    for s in ('fwd', 'rev', 'the_links_themselves'):
        n = np.zeros(5); K = [(J, h) for J, h, t in H if t == ('rev' if s == 'rev' else 'fwd') and (s == 'rev' or ((h['x'], h['y']) in own) == (s != 'fwd'))]
        for J, h in K:
            for i in range(ns):
                for _ in range(20):
                    a, d = rg.uniform(0, 2 * np.pi), rg.uniform(100, 400); x, y = h['x'] + d * np.cos(a), h['y'] + d * np.sin(a)
                    if 0 < x < 2047 and 0 < y < 2047: break
                n[test(dict(h, x=x, y=y), J, T, B, P, k0)[0]] += 1
        cnt[s] = dict(peaks=len(K), tries=int(n.sum()), expected_in_box=round(float(n[1:].sum() / ns), 4), expected_and_speed=round(float(n[2:].sum() / ns), 4), expected_and_orbit=round(float(n[3:].sum() / ns), 4), expected_all=round(float(n[4] / ns), 4))
    cnt['reversed_at_their_own_place'] = [dict(x=h['x'], y=h['y'], z=h['z'], step=test(h, J, T, B, P, k0)[0]) for J, h, s in H if s == 'rev' and test(h, J, T, B, P, k0)[0]]
    R['chance'] = cnt; e = max(cnt['fwd']['expected_all'], cnt['rev']['expected_all']); R['chance_links_expected'] = e; R['links'] = [h for h in R['in_box'] if h['passes'] == 'all'] if e < .05 else []; R['verdict'] = 'linked candidate: ask for a second program and a reviewer' if R['links'] else 'no link' if e < .05 else 'no result: too many chance links'
    if not n0: R['verdict'] += ' (no brightness test possible)'
    dump(out(nm) / f'match_s{sec:04}_{c}_{k}.json', R); print(json.dumps(R, indent=1, default=float)); return R


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'box': box(a[1], int(a[2]), a[3:])
    else: match(a[1], int(a[2]), a[3])
