"""Rule 14: all archive nights together along common orbits (one orbit for every night). Orbits: four TESS sectors and 23 May 2018, no February 2019 place."""
import sys; sys.argv = [sys.argv[0]]
import ap; ap.MK = (1., 1.25)
from mf import *
from cl14 import Cloud14
OUT = Path('/home/user/tess-moving-objects/results/followup'); J0 = json.load(open(OUT / 's11_all_epochs_orbit.json'))['and 2026']; C = Cloud14(J0['state'], J0['cov'], n=3000); W = 3.; A0 = .27; CAP = .54
R = json.load(open(SC / 'dec_all.json')); SKIP = ('180523', '190215', '190227')
fr = [dict(ref=r['ref'], band=r['band'], mjd=r['mjd'], night=r['ref'][4:10], src='D') for r in R if r['ref'][4:10] != '180523'] + [dict(ref='31.890', band='r', mjd=58555.39218, src='V', night='VST190313'), dict(ref='32.044', band='g', mjd=58560.38992, src='V', night='VST190318')]
p = SC / 'm14.pkl'
if p.exists(): M = pickle.load(open(p, 'rb'))
else:
    M = []
    for r in fr:
        ra, de, *_ = C.middle(r['mjd'], 'decam'); 
        try: F = Frame(vst(SC / 'vst' / f"IMG.{r['ref']}.fits", ra, de) if r['src'] == 'V' else decam(r['ref'], ra, de), ra, de, r['band'])
        except Exception as e: print('  ', r['ref'], r['band'], 'failed', type(e).__name__, str(e)[:80], flush=True); continue
        A = amp(F, W, 10**(-.4 * (EXP[r['band']] - 22.5))); q = (np.abs(F.X) < 110) & (np.abs(F.Y) < 110) & np.isfinite(A); md = np.median(A[q]); M.append((r, (A - md).astype('f4'), float(1.48 * np.median(np.abs(A[q] - md))), ra, de)); print('loaded', r['night'], r['ref'], r['band'], 'sigma(A)', round(M[-1][2], 3), flush=True)
    pickle.dump(M, open(p, 'wb'))
EN = [f.offsets(C.at(m[0]['mjd'], 'decam'), m[3], m[4]) for m in M]; nights = sorted({m[0]['night'] for m in M}); main = [n for n in nights if n not in SKIP]
JIT = [(a, b) for a in (-.6, 0, .6) for b in (-.6, 0, .6)]
def night(n, ox=0., oy=0.):
    """A and its error for every orbit, frames of one night summed; NaN where masked."""
    num = den = 0
    for m, (E, N) in zip(M, EN):
        if m[0]['night'] != n: continue
        A = m[1]; i = np.clip(np.rint((E + ox + HALF) / PX).astype(int), 0, A.shape[1] - 1); j = np.clip(np.rint((N + oy + HALF) / PX).astype(int), 0, A.shape[0] - 1); v = A[j, i]; g = np.isfinite(v); num = num + np.where(g, v, 0) / m[2]**2; den = den + g / m[2]**2
    return num, den
def total(P):
    """Joint S/N of every orbit; the amplitude of one night is cut at +-CAP."""
    num = sum(np.clip(a / np.maximum(b, 1e-9), -CAP, CAP) * b for a, b in P); den = sum(b for _, b in P); return np.where(den > .4 * full, num / np.sqrt(np.maximum(den, 1e-9)), -9)
sig = {n: 1 / np.sqrt(sum(1 / m[2]**2 for m in M if m[0]['night'] == n)) for n in nights}
def run(use, nc=2000, seed=14):
    global full
    full = sum(1 / sig[n]**2 for n in use); P = {n: night(n) for n in use}; z = total(P.values()); k = int(z.argmax()); rng = np.random.default_rng(seed); c = []
    for _ in range(nc):
        Q = []
        for n in use: a, b = rng.uniform(15, 80), rng.uniform(0, 2 * np.pi); Q.append(night(n, a * np.cos(b), a * np.sin(b)))
        c.append(total(Q).max())
    c = np.array(c); return dict(z=round(float(z[k]), 2), p=float((1 + (c >= z[k]).sum()) / (1 + nc)), controls=[round(float(v), 2) for v in np.percentile(c, [50, 95, 99, 100])], expected=round(A0 * np.sqrt(full), 1), orbit=k, A={n: (round(float(P[n][0][k] / max(P[n][1][k], 1e-9)), 2), round(float(1 / np.sqrt(max(P[n][1][k], 1e-9))), 2)) for n in use}), P
if __name__ == '__main__':
    out = {}; print('nights', {n: (sum(m[0]['night'] == n for m in M), round(A0 / sig[n], 1)) for n in nights}, flush=True); out['joint'], P = run(main); print('JOINT', json.dumps(out['joint']), flush=True)
    b = max(main, key=lambda n: out['joint']['A'][n][0] / out['joint']['A'][n][1]); out['without ' + b], _ = run([n for n in main if n != b]); print('WITHOUT STRONGEST', b, json.dumps(out['without ' + b]), flush=True)
    for n in main:       # leave one out: orbit from the other nights (best joint sum), then this night at that place, 1 arcsec free, against 2000 shifted places
        if A0 / sig[n] < 4: continue
        o = [q for q in main if q != n]; full = sum(1 / sig[q]**2 for q in o); k = int(total([P[q] for q in o]).argmax()); v = lambda ox, oy: max((lambda a, b: a[k] / np.sqrt(b[k]) if b[k] > .4 / sig[n]**2 else -9)(*night(n, ox + a, oy + b)) for a, b in JIT); z = v(0, 0); rng = np.random.default_rng(15); c = []
        while len(c) < 2000:
            a, b = rng.uniform(10, 90), rng.uniform(0, 2 * np.pi); q = v(a * np.cos(b), a * np.sin(b))
            if q > -9: c.append(q)
        out['left out ' + n] = dict(z=round(float(z), 2), expected=round(A0 / sig[n], 1), p=float((1 + (np.array(c) >= z).sum()) / 2001)); print('LEFT OUT', n, out['left out ' + n], flush=True)
    k = out['joint']['orbit']; cloud = C; out['February at the joint orbit'] = {n: [round(float(v), 2) for v in (night(n)[0][k] / max(night(n)[1][k], 1e-9), 1 / np.sqrt(max(night(n)[1][k], 1e-9)))] for n in ('190215', '190227') if n in nights}; print('FEBRUARY', out['February at the joint orbit']); json.dump(out, open(OUT / 's11_rule14.json', 'w'), indent=1)
