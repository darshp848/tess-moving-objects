"""Reviewer step 3: sums over the strip, decoys, subsets.  sum.py MEASDIR OUT.json [clip]
clip: 'sym' (own rule: |S/N| > 5 dropped), 'author' (S/N > expected + 5 or < -5 dropped), 'none'.
height = sum(z e) / sqrt(sum(e^2)); brightness = sum(z e) / sum(e^2); z = measured S/N, e = expected S/N of A14 in that image.
Decoys A: strip moved sideways by 5..60 arcsec (112). B: another random sideways move for each night (1000).
C: the true strip, but each night slid along s by a random amount of at least 3 arcsec (1000): same pixels, coherence broken."""
import sys, os, json, numpy as np
M, OUT = sys.argv[1], sys.argv[2]; CLIP = sys.argv[3] if len(sys.argv) > 3 else 'sym'
SG = np.arange(-105, 105.01, .25); TG = np.arange(-2, 2.01, .5); OFF = np.r_[-np.arange(5, 60.1, 1.)[::-1], 0, np.arange(5, 60.1, 1.)]; i0 = int(np.argmin(abs(OFF))); S0, T0 = -22.85, .3
FIVE = {'i56224.55109', 'r56621.30487', 'r56621.31634', 'r56625.33502', 'r56625.34659'}
info = json.load(open(M + '/info.json')); use = [i for i in range(len(info)) if os.path.exists(M + '/m_%03d.npz' % i)]
ids = [info[i]['id'] for i in use]; band = np.array([info[i]['band'] for i in use]); mjd = np.array([info[i]['mjd'] for i in use]); night = mjd.astype(int); five = np.array([i in FIVE for i in ids])
season = np.round((mjd - 55530) / 365.25).astype(int) + 2010
NUM, DEN, FULL = [], [], []
for i in use:
    z = np.load(M + '/m_%03d.npz' % i); zz, e = z['z'], z['e']
    ok = (e > 0) & ((abs(zz) <= 5) if CLIP == 'sym' else ((zz < e + 5) & (zz > -5)) if CLIP == 'author' else True)
    NUM.append(np.where(ok, zz * e, 0)); DEN.append(np.where(ok, e * e, 0)); FULL.append(float(np.median(e[e > 0])**2) if (e > 0).any() else 0.)
NUM, DEN, FULL = np.array(NUM), np.array(DEN), np.array(FULL); near = abs(SG - S0) <= 1.0; rng = np.random.default_rng(2512)
def H(n, d, full): return np.where(d > .5 * full, n / np.sqrt(np.maximum(d, 1e-9)), -9.)
def pk(h): j = np.unravel_index(h.argmax(), h.shape); return j
def analyse(sel, nb=1000, detail=False):
    full = FULL[sel].sum(); nn = sorted(set(night[sel])); NN = np.array([NUM[sel & (night == n)].sum(0) for n in nn]); DD = np.array([DEN[sel & (night == n)].sum(0) for n in nn]); n, d = NN.sum(0), DD.sum(0)
    h = H(n[i0], d[i0], full); j = pk(h); hl = np.where(near, h, -9); jl = pk(hl); D = [k for k in range(len(OFF)) if k != i0]
    A = np.array([H(n[k], d[k], full) for k in D]); a_all, a_loc = A.max(axis=(1, 2)), np.where(near, A, -9).max(axis=(1, 2)); b_all, b_loc, c_all, c_loc = [], [], [], []
    for _ in range(nb):
        p = rng.choice(D, len(nn)); x, y = NN[np.arange(len(nn)), p].sum(0), DD[np.arange(len(nn)), p].sum(0); q = H(x, y, full); b_all.append(q.max()); b_loc.append(np.where(near, q, -9).max())
        sh = rng.integers(12, len(SG) - 12, len(nn)); x = sum(np.roll(NN[k, i0], sh[k], axis=-1) for k in range(len(nn))); y = sum(np.roll(DD[k, i0], sh[k], axis=-1) for k in range(len(nn))); q = H(x, y, full); c_all.append(q.max()); c_loc.append(np.where(near, q, -9).max())
    b_all, b_loc, c_all, c_loc = map(np.array, (b_all, b_loc, c_all, c_loc)); hp, hn = float(h[j]), float(hl[jl])
    o = dict(images=int(sel.sum()), nights=len(nn), possible_height=float(np.sqrt(full)),
             peak=dict(height=hp, s=float(SG[j[1]]), t=float(TG[j[0]]), brightness=float(n[i0][j] / d[i0][j]), mag_fainter_than_expected=float(-2.5 * np.log10(max(n[i0][j] / d[i0][j], 1e-9)))),
             near_accepted=dict(height=hn, s=float(SG[jl[1]]), t=float(TG[jl[0]]), brightness=float(n[i0][jl] / max(d[i0][jl], 1e-9)), brightness_error=float(max(d[i0][jl], 1e-9)**-.5), expected_height=float(d[i0][jl]**.5)),
             decoys_reach_peak=dict(A='%d of %d' % ((a_all >= hp).sum(), len(D)), B='%d of %d' % ((b_all >= hp).sum(), nb), C='%d of %d' % ((c_all >= hp).sum(), nb)),
             decoys_reach_near_anywhere=dict(A='%d of %d' % ((a_all >= hn).sum(), len(D)), B='%d of %d' % ((b_all >= hn).sum(), nb), C='%d of %d' % ((c_all >= hn).sum(), nb)),
             decoys_reach_near_in_window=dict(A='%d of %d' % ((a_loc >= hn).sum(), len(D)), B='%d of %d' % ((b_loc >= hn).sum(), nb), C='%d of %d' % ((c_loc >= hn).sum(), nb)),
             decoy_peak_median=dict(A=float(np.median(a_all)), B=float(np.median(b_all)), C=float(np.median(c_all))), decoy_peak_top=dict(A=float(a_all.max()), B=float(b_all.max()), C=float(c_all.max())), decoy_B_1_in_200=float(np.sort(b_all)[::-1][max(nb // 200 - 1, 0)]),
             decoy_window_sd=dict(A=float(A[:, :, near].std()), B=float(np.std(b_loc))))
    if detail:
        pr = h.max(0).copy(); o['next_peaks'] = []
        for _ in range(6): m = int(pr.argmax()); o['next_peaks'].append([float(SG[m]), round(float(pr[m]), 2)]); pr[abs(SG - SG[m]) < 2] = -9
        o['profile'] = np.round(h.max(0), 2).tolist(); o['fixed_t0'] = dict(height=float(h[4].max()), s=float(SG[h[4].argmax()])); o['nights_at_near'] = [dict(night=int(nn[k]), height=round(float(NN[k, i0][jl] / np.sqrt(max(DD[k, i0][jl], 1e-9))), 2), expected=round(float(np.sqrt(DD[k, i0][jl])), 2)) for k in range(len(nn))]
        o['without_a_night'] = []
        for k in range(len(nn)):
            x, y = n[i0] - NN[k, i0], d[i0] - DD[k, i0]; q = H(x, y, full - FULL[sel & (night == nn[k])].sum()); jj = pk(q); o['without_a_night'].append(dict(night=int(nn[k]), height=round(float(q[jj]), 2), s=float(SG[jj[1]]), near=round(float(np.where(near, q, -9).max()), 2)))
    return o
out = dict(clip=CLIP, usable=len(use), listed=len(info)); order = np.argsort(mjd); odd = np.zeros(len(use), bool); odd[order[::2]] = True; rh = rng.random(len(use)) < .5; nl = sorted(set(night)); nodd = np.isin(night, nl[::2])
out['clean'] = analyse(~five, detail=True); out['all'] = analyse(five | True, detail=True); out['five'] = analyse(five, nb=300)
for sname, sel in [('season_%d' % s, season == s) for s in sorted(set(season))] + [('filter_' + b, band == b) for b in 'grizy'] + [('half_odd_exposures', odd), ('half_even_exposures', ~odd), ('half_odd_nights', nodd), ('half_even_nights', ~nodd), ('half_random_1', rh), ('half_random_2', ~rh), ('half_2010_2011', mjd < 55950), ('half_2012_2014', mjd >= 55950)]:
    s2 = sel & ~five
    if s2.sum() >= 2: out['clean_' + sname] = analyse(s2, nb=300)
jl = (int(np.argmin(abs(TG - out['clean']['near_accepted']['t']))), int(np.argmin(abs(SG - out['clean']['near_accepted']['s']))))
out['images'] = [dict(id=ids[k], accepted=bool(five[k]), sn=round(float(NUM[k, i0][jl] / np.sqrt(DEN[k, i0][jl])), 2) if DEN[k, i0][jl] > 0 else None, expected_sn=round(float(np.sqrt(DEN[k, i0][jl])), 2)) for k in order]
json.dump(out, open(OUT, 'w'), indent=1)
for k, o in out.items():
    if isinstance(o, dict): print(k, json.dumps({a: b for a, b in o.items() if a not in ('profile', 'nights_at_near', 'without_a_night')}), flush=True)
