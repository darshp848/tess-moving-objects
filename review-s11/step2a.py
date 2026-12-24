"""Step 2, G1 and G2: electronic ghost tests. usage: step2a.py SECTOR"""
import sys, json, pickle, numpy as np, rev, os
sec = int(sys.argv[1])
own = {11: 4, 37: 2}[sec]
d = pickle.load(open(rev.D + f'clean_s{sec}.pkl', 'rb')); r = d['r']; xb, yb = d['trk']
s1 = json.load(open(f'step1_s{sec}.json')); F = s1['flux']; spread = s1['spread']
t = r['t']
out = dict(sector=sec, flux_peak=F)
# G2: flux on each side of output edges, and in 8 time pieces
sci = xb - 44; outp = np.floor(sci / 512).astype(int)
n, ins = rev.interp(r['num'], xb, yb, r); dn, _ = rev.interp(r['den'], xb, yb, r)
sides = {}
for o in np.unique(outp[ins]):
    k = ins & (outp == o); S = n[k].sum(); Dq = dn[k].sum()
    sides['ABCD'[o]] = dict(bins=int(k.sum()), t0=float(t[k].min()), t1=float(t[k].max()), flux=float(S / Dq), err=float(spread / np.sqrt(Dq)), sn=float(S / np.sqrt(Dq) / spread))
out['G2_sides'] = sides
pieces = []
for q in np.array_split(np.where(ins)[0], 12):
    S = n[q].sum(); Dq = dn[q].sum(); pieces.append([float(t[q[0]]), float(t[q[-1]]), float(S / Dq), float(spread / np.sqrt(Dq)), float(np.mean(sci[q])), float(np.mean(r['stray'][q]))])
out['pieces_t0_t1_flux_err_scicol_strayfrac'] = pieces
# without stray-light bins
k = ins & ~r['stray']; S = n[k].sum(); Dq = dn[k].sum(); out['no_stray'] = dict(bins=int(k.sum()), z=float(S / np.sqrt(Dq) / spread), flux=float(S / Dq))
# G1: mapped tracks in all outputs of all CCDs of camera 1
def mapped_x(xraw, o2, orient):
    s = xraw - 44; o = np.floor(s / 512).astype(int); kk = s - 512 * o
    j = np.where((o % 2) == 0, kk, 511 - kk)
    j2 = j if orient == 'copied' else 511 - j
    k2 = j2 if o2 % 2 == 0 else 511 - j2
    return 44 + 512 * o2 + k2
res = []
for ccd in (1, 2, 3, 4):
    tag = f's{sec:04d}_1_{ccd}'
    if not os.path.exists(rev.D + tag + '_meta.json'): print('missing', tag); continue
    done = np.load(rev.D + tag + '_done.npy')
    if not done.all(): print('incomplete', tag); continue
    rr = rev.load_raw(tag, 0, 2136); cube = rev.sky_sub2(rr['cube']); tt = rr['t']
    xbi = np.interp(tt, t, xb); ybi = np.interp(tt, t, yb)
    for o2 in range(4):
        for orient in ('copied', 'mirrored'):
            xm = mapped_x(xbi, o2, orient); ym = ybi - rr['y0']
            same = (np.abs(xm - xbi) < 6) if ccd == own else np.zeros(len(tt), bool)
            if same.all(): continue
            f = np.full(len(tt), np.nan); raw = np.full(len(tt), np.nan)
            for b in range(len(tt)):
                xi = int(round(xm[b])); yi = int(round(ym[b]))
                if same[b] or not (2 <= yi < cube.shape[1] - 2 and 46 <= xi < 2090): continue
                lo = max(0, b - 24); hi = min(len(tt), b + 25)
                box = cube[lo:hi, yi - 2:yi + 3, xi - 2:xi + 3]
                f[b] = (cube[b, yi - 2:yi + 3, xi - 2:xi + 3] - np.median(box, axis=0)).sum(); raw[b] = cube[b, yi - 2:yi + 3, xi - 2:xi + 3].sum()
            g = np.isfinite(f)
            res.append(dict(ccd=ccd, output='ABCD'[o2], orient=orient, bins=int(g.sum()), median=float(np.nanmedian(f)), mean=float(np.nanmean(f)), p95=float(np.nanpercentile(f, 95)), max=float(np.nanmax(f)),
                            frac_above_300F=float(np.mean(f[g] > 300 * F)), frac_above_30F=float(np.mean(f[g] > 30 * F)), raw_median=float(np.nanmedian(raw)), raw_p95=float(np.nanpercentile(raw, 95)), x_mid=float(np.nanmedian(xm) - 44)))
            print(res[-1], flush=True)
    del rr, cube
out['G1'] = res
json.dump(out, open(f'step2a_s{sec}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'G1'}, indent=1))
