"""Step 5, amendment 4 (trial 9): moving stack of per-frame difference maps; null from wrong vectors and control boxes."""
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
from scipy.signal import fftconvolve
def flmap(q):
    n, d = dc.mf(q['f'], q['var'], q['good'], q['meta']['fwhm'] / 2.355); return np.where(d > 0, n / np.maximum(d, 1e-30), 0)
def offset(a, b, hw=25):
    c0 = dc.N // 2; A = np.clip(a[c0 - 300:c0 + 300, c0 - 300:c0 + 300], 0, 20); B = np.clip(b[c0 - 300:c0 + 300, c0 - 300:c0 + 300], 0, 20)
    cc = fftconvolve(A, B[::-1, ::-1], mode='same'); k = cc[300 - hw:300 + hw + 1, 300 - hw:300 + hw + 1]; j = np.unravel_index(np.argmax(k), k.shape); return (j[1] - hw), (j[0] - hw)
tmap = {}
for q in tgt: tmap.setdefault(q['meta']['filter'], flmap(q))
keep = []
for q in ref:
    dx, dy = offset(tmap[q['meta']['filter']], flmap(q)); good_reg = abs(dx) <= 1 and abs(dy) <= 1
    print('reference', q['meta']['expnum'], q['meta']['filter'], 'offset px', dx, dy, 'kept' if good_reg else 'LEFT OUT', flush=True)
    if good_reg: keep.append(q)
ref = keep; print('reference frames kept', len(ref), {b: sum(1 for q in ref if q['meta']['filter'] == b) for b in 'zrg'})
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

BANDS = dict(z=[0, 1, 2], r=[3, 4, 5], g=[6, 7, 8])
def mmap(vec):
    zs = []; dens = []
    for band, idx in BANDS.items():
        num = 0; den = 0
        for k in idx:
            sx = -vec[0] * T[k] / dc.PIX; sy = vec[1] * T[k] / dc.PIX
            num = num + ndshift(D[k], (-sy, -sx), order=1, mode='constant'); den = den + ndshift(W[k], (-sy, -sx), order=1, mode='constant')
        val = den > 0.5 * np.median(den[den > 0]); z = np.where(val, num / np.sqrt(np.maximum(den, 1e-30)), -99)
        s = 1.4826 * np.median(np.abs(z[val] - np.median(z[val]))); zs.append(np.where(val, z / s, -99)); dens.append(val)
    return np.min(zs, axis=0), dens[0] & dens[1] & dens[2], zs
def boxes(): return [0] + [dv for dv in range(-176, 177, 22) if dv != 0]
full = ((np.abs(u) <= 105) & (np.abs(v) <= 10)).sum()
def box_max(m, valid, dv):
    k = (np.abs(u) <= 105) & (np.abs(v - dv) <= 10) & valid
    if k.sum() < 0.5 * full: return None
    mm = np.where(k, m, -99); j = np.argmax(mm); y, x = np.unravel_index(j, m.shape); return float(mm[y, x]), float(dc.XI[y, x]), float(dc.ETA[y, x]), y, x
vp = dc.rate
m0, val0, zs0 = mmap(vp)
tz = box_max(m0, val0, 0)
print('TARGET: largest three-band m in the region for the predicted vector', tz[:3], '| per band z at that place', [float(z[tz[3], tz[4]]) for z in zs0], '| direct look place was xi -49.3 eta -8.1', flush=True)
iyl = int(round(dc.N // 2 + (-8.122) / dc.PIX)); ixl = int(round(dc.N // 2 - (-49.256) / dc.PIX))
ml = float(m0[iyl - 2:iyl + 3, ixl - 2:ixl + 3].max()); reg = (np.abs(u) <= 105) & (np.abs(v) <= 10) & val0
from scipy.ndimage import maximum_filter
pk = (m0 == maximum_filter(m0, size=7)) & reg
print('m at the direct-look place', ml, '| local peaks in the region above it:', int((pk & (m0 > ml)).sum()), '| top five peaks in the region', np.sort(m0[pk])[-5:])
null = []
for dv in boxes()[1:]:
    b = box_max(m0, val0, dv)
    if b: null.append(('pred', dv, b[0]))
speed = np.hypot(*vp); ang0 = np.arctan2(vp[1], vp[0])
for fac in (1.0, 0.5, 2.0):
    for k in range(8):
        if fac == 1.0 and k == 0: continue
        vec = fac * speed * np.array([np.cos(ang0 + k * np.pi / 4), np.sin(ang0 + k * np.pi / 4)])
        m, val, _ = mmap(vec)
        for dv in boxes():
            b = box_max(m, val, dv)
            if b: null.append((f'{fac}x{k * 45}deg', dv, b[0]))
    print('wrong vectors at speed factor', fac, 'done; null boxes', len(null), 'largest', max(n[2] for n in null), flush=True)
nz = np.array([n[2] for n in null]); p = float((nz >= tz[0]).mean())
print('null boxes', len(nz), 'share reaching the target', p, 'top null values', np.sort(nz)[-8:])
ra, de = dc.sky(tz[1], tz[2])
out = dict(target=dict(m=tz[0], xi=tz[1], eta=tz[2], u=float(tz[1] * dc.ax[0] + tz[2] * dc.ax[1]), v=float(tz[1] * dc.axp[0] + tz[2] * dc.axp[1]), ra=float(ra), dec=float(de), mjd=dc.MJD0 + 31.5 / 86400, z_bands=[float(z[tz[3], tz[4]]) for z in zs0]),
           look_place_m=ml, n_null=int(len(nz)), p=p, p_floor=float(1 / (len(nz) + 1)), chance_after_9=float(1 - (1 - max(p, 1 / (len(nz) + 1))) ** 9), null_top=[float(x) for x in np.sort(nz)[-8:]], null_list=[(a, int(b), float(c)) for a, b, c in null])
json.dump(out, open('step5_decam5.json', 'w'), indent=1); np.save(dc.DD + 'm_moving_pred_fixed.npy', m0.astype('f4'))
print(json.dumps({k: v for k, v in out.items() if k != 'null_list'}))
