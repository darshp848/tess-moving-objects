"""Step 5, amendment 3 (trial 8): moving stack of per-frame difference maps; null from wrong vectors and control boxes."""
import json, numpy as np, decam as dc
from scipy.ndimage import maximum_filter, binary_dilation, shift as ndshift
TARGET = [(750142, 'N25'), (750143, 'N25'), (750144, 'N25'), (750148, 'N25'), (750149, 'N25'), (750150, 'N25'), (750151, 'N25'), (750152, 'N25'), (750153, 'N25')]
REF = [(e, 'N25') for e in (737034, 737035, 737037, 737083, 737084, 737086, 737285, 737286, 737288)] + [(e, 'N29') for e in (741226, 741227, 741229, 741746, 741747, 741749, 742219, 742220, 742222, 742751, 742752, 742754)]
u = dc.XI * dc.ax[0] + dc.ETA * dc.ax[1]; v = dc.XI * dc.axp[0] + dc.ETA * dc.axp[1]
def load(lst):
    fr = []
    for e, c in lst:
        img, wt, meta = dc.load_exposure(e, c, shift=(0, 0))
        if meta is None: continue
        f, var, good = dc.prep(img, wt, meta); fr.append(dict(f=f, var=var, good=good, meta=meta))
    return fr
tgt = load(TARGET); ref = load(REF)
refmap = {}
for band in 'zrg':
    num = 0; den = 0
    for q in ref:
        if q['meta']['filter'] != band: continue
        n, d = dc.mf(q['f'], q['var'], q['good'], q['meta']['fwhm'] / 2.355); num = num + n; den = den + d
    refmap[band] = (num / np.maximum(den, 1e-30), 1 / np.maximum(den, 1e-30), den > 0.3 * np.median(den[den > 0]))
bright = np.zeros((dc.N, dc.N), bool)
for band in 'zrg': bright |= (refmap[band][0] > 5) & refmap[band][2]
bright = binary_dilation(bright, iterations=int(round(3 / dc.PIX)))
print('share of grid with zero weight near bright static sources', float(bright.mean()))
# per-frame difference flux maps and inverse variances
D = []; W = []; T = []
for q in tgt:
    m = q['meta']; n, d = dc.mf(q['f'], q['var'], q['good'], m['fwhm'] / 2.355); rf, rv, rok = refmap[m['filter']]
    ok = (d > 0.5 * np.median(d[d > 0])) & rok & ~bright
    diff = n / np.maximum(d, 1e-30) - rf; var = 1 / np.maximum(d, 1e-30) + rv
    D.append(np.where(ok, diff / var, 0).astype('f4')); W.append(np.where(ok, 1 / var, 0).astype('f4')); T.append((m['mjd'] + m['exptime'] / 2 / 86400 - (dc.MJD0 + 31.5 / 86400)) * 24)
T = np.array(T)
def zmap(vec):
    """vec arcsec/h (dRA*cos, dDec). object frame: grid point p corresponds to static sky p + vec*t -> sample static maps at shifted pixels."""
    num = 0; den = 0
    for k in range(len(D)):
        sx = -vec[0] * T[k] / dc.PIX; sy = vec[1] * T[k] / dc.PIX   # pixel shift of the source in the static map (x grows to the west)
        num = num + ndshift(D[k], (-sy, -sx), order=1, mode='constant'); den = den + ndshift(W[k], (-sy, -sx), order=1, mode='constant')
    z = np.where(den > 0, num / np.sqrt(np.maximum(den, 1e-30)), 0); return z, den
vp = dc.rate
z0, den0 = zmap(vp)
valid = den0 > 0.5 * np.median(den0[den0 > 0])
sp = 1.4826 * np.median(np.abs(z0[valid] - np.median(z0[valid]))); print('spread of the z map (should be near 1):', sp)
def boxes():
    out = [(0, 0)]
    for dv in range(-176, 177, 22):
        if dv != 0: out.append((0, dv))
    return out
def box_max(z, valid, dv):
    m = (np.abs(u) <= 105) & (np.abs(v - dv) <= 10) & valid
    if m.sum() < 0.5 * ((np.abs(u) <= 105) & (np.abs(v) <= 10)).sum(): return None
    zz = np.where(m, z, -99); k = np.argmax(zz); y, x = np.unravel_index(k, z.shape); return float(zz[y, x]), float(dc.XI[y, x]), float(dc.ETA[y, x])
tz = box_max(z0 / sp, valid, 0)
print('TARGET: largest z in the region for the predicted vector', tz, ' place of the direct look was xi -49.3 eta -8.1')
null = []
for (du, dv) in boxes()[1:]:
    b = box_max(z0 / sp, valid, dv)
    if b: null.append(('pred', dv, b[0]))
speed = np.hypot(*vp); ang0 = np.arctan2(vp[1], vp[0])
for fac in (1.0, 0.5, 2.0):
    for k in range(8):
        if fac == 1.0 and k == 0: continue
        vec = fac * speed * np.array([np.cos(ang0 + k * np.pi / 4), np.sin(ang0 + k * np.pi / 4)])
        z, den = zmap(vec); val = den > 0.5 * np.median(den[den > 0]); s = 1.4826 * np.median(np.abs(z[val] - np.median(z[val])))
        for (du, dv) in boxes():
            b = box_max(z / s, val, dv)
            if b: null.append((f'{fac}x{k * 45}deg', dv, b[0]))
    print('wrong vectors at speed factor', fac, 'done; null boxes so far', len(null), 'largest', max(n[2] for n in null), flush=True)
nz = np.array([n[2] for n in null])
p = float((nz >= tz[0]).mean()); print('null boxes', len(nz), 'share reaching the target', p, 'top null values', np.sort(nz)[-8:])
# flux and place refinement of the target peak per band in the moving frame
iy = int(round(dc.N // 2 + tz[2] / dc.PIX)); ix = int(round(dc.N // 2 - tz[1] / dc.PIX))
per = {}
for band, idx in (('z', [0, 1, 2]), ('r', [3, 4, 5]), ('g', [6, 7, 8])):
    num = 0; den = 0
    for k in idx:
        sx = -vp[0] * T[k] / dc.PIX; sy = vp[1] * T[k] / dc.PIX
        num = num + ndshift(D[k], (-sy, -sx), order=1, mode='constant'); den = den + ndshift(W[k], (-sy, -sx), order=1, mode='constant')
    per[band] = dict(flux=float(num[iy, ix] / den[iy, ix]), err=float(1 / np.sqrt(den[iy, ix])), mag=float(22.5 - 2.5 * np.log10(max(num[iy, ix] / den[iy, ix], 1e-9))))
print('per band at the peak (moving frame):', per)
# is the motion needed? z at the same place for zero motion and for the reversed vector
zs, _ = zmap(np.array([0., 0.])); zr, _ = zmap(-vp)
out = dict(target=dict(z=tz[0], xi=tz[1], eta=tz[2], u=float(tz[1] * dc.ax[0] + tz[2] * dc.ax[1]), v=float(tz[1] * dc.axp[0] + tz[2] * dc.axp[1])), n_null=int(len(nz)), p=p, p_floor=float(1 / (len(nz) + 1)), null_top=[float(x) for x in np.sort(nz)[-8:]], spread=float(sp), per_band=per,
           z_no_motion_same_place=float(zs[iy, ix] / sp), z_reversed_same_place=float(zr[iy, ix] / sp), null_list=[(a, int(b), float(c)) for a, b, c in null])
ra, de = dc.sky(tz[1], tz[2]); out['target']['ra'] = float(ra); out['target']['dec'] = float(de); out['target']['mjd'] = dc.MJD0 + 31.5 / 86400
print(json.dumps({k: v for k, v in out.items() if k != 'null_list'}))
json.dump(out, open('step5_decam3.json', 'w'), indent=1)
np.save(dc.DD + 'z_moving_pred.npy', (z0 / sp).astype('f4'))
