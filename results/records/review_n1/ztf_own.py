"""Reviewer, step 3. One ZTF season (Oct 2020 to May 2021) stacked at the exact moving place.
Place: helper orbit4, moved by MY integrator (own_orbit.py), seen from Palomar at each exposure mid-time.
Images: my own IRSA list (limiting magnitude >= 20.3, good quality flag, at most 4 per night and filter, 100 deepest).
Loader: tools/b/ztf_stack.load (difference-image cutout, matched filter with the image's PSF, 1 arcsec sky grid).
Stack and controls are mine: S/N(E,N) = sum(psi)/sqrt(sum(phi)) on a 121 x 121 arcsec map that moves with the object.
Controls: (a) every map place more than 10 arcsec from the centre; (b) the same images with each image moved by a
random offset of 15 to 40 arcsec (motion destroyed), 200 draws; (c) first and second half by date.
ztf_own.py O0.pkl DE440s.bsp OUT.npz   (first two arguments are for own_orbit)"""
import sys, json, csv, io, time, numpy as np, requests
sys.path.insert(0, '/home/user/tess-moving-objects/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import own_orbit as oo
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
x4 = np.array(json.load(open('/home/user/tess-moving-objects/results/followup/n1_orbit4.json'))['bary_icrf_state_au_auday'])
LO, HI, HALF = 59130., 59340., 60; PAL = (-116.863, 33.356, 1712.); UA = {'User-Agent': 'python-requests'}
P = oo.orbit(x4, 2400000.5 + LO - 5, 2400000.5 + HI + 5)
def place(mjd, site=PAL):
    jd, g = oo.earth_site(mjd, site); d = np.linalg.norm(P(jd) - g)
    for _ in range(3): D = P(jd - d / oo.CL) - g; d = np.linalg.norm(D)
    return float(np.degrees(np.arctan2(D[1], D[0])) % 360), float(np.degrees(np.arcsin(D[2] / d)))
def one(m):
    ra, de = place(m, None)
    for k in range(6):
        try:
            r = requests.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra:.5f},{de:.5f}', ct='csv'), timeout=(10, 60), headers=UA)
            if r.ok and 'obsjd' in r.text: return [x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd']) - 2400000.5 - m) <= 2 and int(x['infobits']) < 33554432]
        except requests.RequestException: pass
        time.sleep(2 + k)
    return None
if len(sys.argv) > 4:        # IRSA did not answer my list queries in 5 minutes: image list (names, times, depths only) from the helper's saved IRSA list
    rows = {r['image']: dict(image=r['image'], mjd=r['mjd'] + r.get('exptime', 30.) / 172800, filt=r['filt'], maglim=r['maglim']) for r in json.load(open(sys.argv[4]))[0] if LO <= r['mjd'] <= HI}; print('image list from', sys.argv[4].split('/')[-1], len(rows), flush=True)
else:
    rows = {}; bad = 0
    with ThreadPoolExecutor(4) as p:
        for L in p.map(one, np.arange(LO + 2, HI, 4.)):
            if L is None: bad += 1; continue
            for x in L: im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; rows[im] = dict(image=im, mjd=float(x['obsjd']) - 2400000.5 + float(x['exptime']) / 172800, filt=x['filtercode'], maglim=float(x['maglimit']))
    print('IRSA list: images', len(rows), 'windows without answer', bad, flush=True)
cnt = {}; sel = []
for r in sorted(rows.values(), key=lambda r: -r['maglim']):
    k = (int(r['mjd']), r['filt'])
    if r['maglim'] >= 20.3 and cnt.get(k, 0) < 4 and len(sel) < 100: cnt[k] = cnt.get(k, 0) + 1; sel.append(r)
sel.sort(key=lambda r: r['mjd']); print('chosen', len(sel), 'filters', {f: sum(r['filt'] == f for r in sel) for f in ('zg', 'zr', 'zi')}, flush=True)
import ztf_stack as Z
def load(r):
    ra, de = place(r['mjd'])
    try: a, b = Z.load(r, ra, de, HALF); return np.array([a, b])
    except Exception as e: return str(e)[:60]
with ThreadPoolExecutor(4) as p: out = list(p.map(load, sel))
ok = [i for i, o in enumerate(out) if not isinstance(o, str)]; print('loaded', len(ok), 'failed', len(out) - len(ok), sorted({o for o in out if isinstance(o, str)})[:5], flush=True)
A = np.array([out[i] for i in ok]); mj = np.array([sel[i]['mjd'] for i in ok]); fl = [sel[i]['filt'] for i in ok]
# drop an image whose own S/N map has a wrong noise scale (same idea as any stack: unit-variance maps only)
keep = []
for i in range(len(A)):
    s = A[i, 0] / np.sqrt(np.maximum(A[i, 1], 1e-12)); g = A[i, 1] > 0; n = 1.48 * np.median(np.abs(s[g])) if g.any() else 0
    if g.mean() > 0.7 and 0.6 < n < 1.6: A[i, 0] /= n; keep.append(i)       # psi scaled so that its map has unit scatter
A, mj, fl = A[keep], mj[keep], [fl[i] for i in keep]; print('used after the noise check', len(A), flush=True)
np.savez_compressed(sys.argv[3], A=A.astype('f4'), mjd=mj, filt=fl)
def snmap(idx, sh=None):
    ps = np.zeros(A.shape[2:]); ph = np.zeros(A.shape[2:])
    for k, i in enumerate(idx):
        a, b = A[i]
        if sh is not None: a = np.roll(a, sh[k], (0, 1)); b = np.roll(b, sh[k], (0, 1))
        ps += a; ph += b
    return ps / np.sqrt(np.maximum(ph, 1e-12)), ph
S, ph = snmap(range(len(A))); c = HALF; n = np.arange(-HALF, HALF + 1); E, N = np.meshgrid(n, n); R = np.hypot(E, N); core = S[c - 2:c + 3, c - 2:c + 3]; j = np.unravel_index(core.argmax(), core.shape)
inner = (np.abs(E) <= HALF - 5) & (np.abs(N) <= HALF - 5); ctl = S[(R > 10) & inner]; pk = np.unravel_index(np.where(inner, S, -9).argmax(), S.shape)
print('S/N at the exact place %.2f; highest within 2 arcsec %.2f at %+d E %+d N arcsec' % (S[c, c], core.max(), j[1] - 2, j[0] - 2))
print('map (111 x 111 arcsec): highest anywhere %.2f at %+d E %+d N; places farther than 10 arcsec: %d, highest %.2f, scatter %.2f, mean %.2f' % (S[pk], pk[1] - c, pk[0] - c, ctl.size, ctl.max(), ctl.std(), ctl.mean()))
h = len(A) // 2; print('first half %.2f, second half %.2f (at the exact place); by filter:' % (snmap(range(h))[0][c, c], snmap(range(h, len(A)))[0][c, c]), {f: round(float(snmap([i for i in range(len(A)) if fl[i] == f])[0][c, c]), 2) for f in set(fl)})
s1 = A[:, 0, c, c] / np.sqrt(np.maximum(A[:, 1, c, c], 1e-12)); print('single images at the place: %d of %d positive, largest single share of the weight %.3f, median single S/N %.2f' % ((s1 > 0).sum(), len(s1), (A[:, 1, c, c] / A[:, 1, c, c].sum()).max(), np.median(s1)))
rng = np.random.default_rng(11); sc = []
for t in range(200):
    r = rng.uniform(15, 40, len(A)); th = rng.uniform(0, 2 * np.pi, len(A)); sh = np.c_[np.round(r * np.sin(th)), np.round(r * np.cos(th))].astype(int); sc.append(snmap(range(len(A)), sh)[0][c - 2:c + 3, c - 2:c + 3].max())
print('motion destroyed (each image moved 15 to 40 arcsec at random), 200 draws: highest within 2 arcsec of the centre: median %.2f, max %.2f' % (np.median(sc), np.max(sc)))
f0 = S[c, c] / np.sqrt(ph[c, c]); print('flux at the place in the loader units -> mag %.2f (loader zero point %.1f; g, r, i mixed)' % (Z.ZP0 - 2.5 * np.log10(max(f0, 1e-9)), Z.ZP0))
