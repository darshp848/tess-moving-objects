"""Same sky, other time: images taken 365.25 d before / after a date, read at the object's place of that date (orbit_fit2.json)."""
import numpy as np, lib, json
F = 10 ** (-.4 * (22.09 - 25)); out = {}
for s in ('yr-1', 'yr+1'):
    Z = np.load(lib.W + f'ex_fit2_{s}.npz'); M = Z['map']; C = Z['ctl']; a, b = M[:, 0].sum(0), M[:, 1].sum(0); S = a / np.sqrt(np.maximum(b, 1e-9)); g = np.arange(-10, 10.01, .25); R = np.hypot(*np.meshgrid(g, g))
    ca, cb = C[:, 0, :, 3, 3].sum(0), C[:, 1, :, 3, 3].sum(0); ok = cb > .5 * b[40, 40]; cs = (ca / np.sqrt(np.maximum(cb, 1e-9)))[ok]; sa, sb = Z['scr'][:, 0].sum(0), Z['scr'][:, 1].sum(0); ss = (sa / np.sqrt(np.maximum(sb, 1e-9)))[sb > .5 * b[40, 40]]
    sea = np.floor((Z['t'] - 2451545 - 182) / 365.25).astype(int) + 2000
    out[s] = dict(images=int(len(M)), expected_if_a_fixed_source_were_there=float(F * np.sqrt(b[40, 40])), A_exact=float(S[40, 40]), B_within_1p5=float(S[R <= 1.5].max()), max_within_10=float(S.max()), controls_n=int(ok.sum()), controls_mean=float(cs.mean()), controls_sd=float(cs.std()), controls_max=float(cs.max()), scrambled_sd=float(ss.std()), scrambled_max=float(ss.max()),
                  seasons={str(int(k)): [int((sea == k).sum()), round(float(M[sea == k, 0, 40, 40].sum() / np.sqrt(M[sea == k, 1, 40, 40].sum())), 2), round(float(F * np.sqrt(M[sea == k, 1, 40, 40].sum())), 1)] for k in np.unique(sea)})
    print(s, out[s])
json.dump(out, open('result_same_sky_other_year.json', 'w'), indent=1)
