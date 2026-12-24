"""Reviewer's ZTF stacking, part 2. Sums the per-image maps (which move with orbit B)."""
import json, numpy as np, os, sys
HALF, STEP = 40., 0.5; G = np.arange(-HALF, HALF + .01, STEP); E, N = np.meshgrid(G, G); KG = 10**(-0.4 * 0.6)
R = json.load(open('ztf_sel.json'))
def load(x):
    fn = f"ztf_maps/{x['name']}.npz"
    if not os.path.exists(fn): return None
    z = np.load(fn)
    if 'A' not in z: return None
    # FIX after the first run (15:53 UTC): some cutouts have a broken noise estimate (my depth up to 5 mag deeper than the archive's
    # limiting magnitude) and took all the weight. Keep an image only if my 5-sigma depth is within 0.6 mag of maglimit + 0.57 (the median offset).
    b = z['B'][z['B'] > 0]
    if len(b) < 0.5 * z['B'].size: return None
    l5 = 25 - 2.5 * np.log10(5 / np.sqrt(np.median(b)))
    if abs(l5 - float(x['maglimit']) - 0.57) > 0.6: return None
    return z['A'].astype('f8'), z['B'].astype('f8')
def stack(rows, shift=None):
    """shift: function jd -> (dE, dN) arcsec to re-centre on another orbit (applied by whole grid steps of 0.5")"""
    A = np.zeros(E.shape); Bm = np.zeros(E.shape); Ar = {f: np.zeros(E.shape) for f in ('zg', 'zr')}; Br = {f: np.zeros(E.shape) for f in ('zg', 'zr')}; n = 0; nights = set()
    for x in rows:
        q = load(x)
        if q is None: continue
        a, b = q
        if shift is not None:
            dE, dN = shift(x['jd']); a = np.roll(a, (-int(round(dN / STEP)), -int(round(dE / STEP))), (0, 1)); b = np.roll(b, (-int(round(dN / STEP)), -int(round(dE / STEP))), (0, 1))
        k = KG if x['filtercode'] == 'zg' else 1.
        A += k * a; Bm += k * k * b; Ar[x['filtercode']] += a; Br[x['filtercode']] += b; n += 1; nights.add(x['night'])
    return dict(A=A, B=Bm, Ar=Ar, Br=Br, n=n, nights=len(nights))
def stats(S, name, log=print):
    sn = S['A'] / np.sqrt(np.maximum(S['B'], 1e-30)); rr = np.hypot(E, N)
    def val(e0, n0):
        m = np.hypot(E - e0, N - n0) <= 1.0; return sn[m].max()
    v = val(0, 0); j = np.argmax(np.where(rr <= 1.0, sn, -9)); pe, pn = E.flat[j], N.flat[j]
    ctl = np.array([val(e0, n0) for e0 in np.arange(-37.5, 37.6, 5) for n0 in np.arange(-37.5, 37.6, 5) if np.hypot(e0, n0) > 8])
    c0 = len(G) // 2; out = dict(set=name, images=S['n'], nights=S['nights'], value=float(v), peak_E=float(pe), peak_N=float(pn), sn_at_B=float(sn[c0, c0]), controls=len(ctl), control_max=float(ctl.max()), control_median=float(np.median(ctl)), control_above=int((ctl >= v).sum()))
    for f in ('zg', 'zr'):
        b = S['Br'][f][c0, c0]
        if b > 0:
            jj = (c0 + int(round(pn / STEP)), c0 + int(round(pe / STEP))); fl = S['Ar'][f][jj] / S['Br'][f][jj]; er = 1 / np.sqrt(S['Br'][f][jj])
            out[f] = dict(flux=float(fl), err=float(er), sn=float(fl / er), mag=float(25 - 2.5 * np.log10(fl)) if fl > 0 else None, limit5=float(25 - 2.5 * np.log10(5 * er)))
    # expected value for r 22.1, g 22.9
    fr, fg = 10**(-0.4 * (22.1 - 25)), 10**(-0.4 * (22.9 - 25)); out['expected'] = float((fr * S['Br']['zr'][c0, c0] + KG * fg * S['Br']['zg'][c0, c0]) / np.sqrt(S['B'][c0, c0])) if S['B'][c0, c0] > 0 else 0.
    out['global_max'] = float(sn.max()); jg = np.argmax(sn); out['global_max_at'] = (float(E.flat[jg]), float(N.flat[jg]))
    log(json.dumps(out)); return out, sn
if __name__ == '__main__':
    sets = dict(N1=[x for x in R if not x['used'] and x['jd'] < 2460676.5], N2=[x for x in R if not x['used'] and x['jd'] >= 2460676.5], U=[x for x in R if x['used']])
    res = {}
    for k, rows in sets.items():
        S = stack(rows); res[k], sn = stats(S, k); np.save(f'ztf_sn_{k}.npy', sn.astype('f4'))
    json.dump(res, open('ztf_result.json', 'w'), indent=1)
