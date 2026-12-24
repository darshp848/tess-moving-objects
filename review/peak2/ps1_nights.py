"""Single Pan-STARRS nights for peak 4 at the exact frozen orbit (rule T7b in rules.txt)."""
import json, os, numpy as np, ps1
W = ps1.W; P = ps1.P; Pl = json.load(open(W + 'ps1_places_peak4.json')); L = Pl['L']; ra, de = np.array(Pl['ra']), np.array(Pl['de']); Z = []
for i, x in enumerate(L):
    f = P + f"peak4_{x['file'].split('/')[-1]}.npz"; z = dict(np.load(f)) if os.path.exists(f) else {'fail': 1}
    Z.append(None if 'fail' in z or not .5 <= float(z['n']) <= 2. else z)
mjd = np.array([x['mjd'] for x in L]); night = np.floor(mjd - .4).astype(int); filt = [x['filt'] for x in L]; g = np.arange(-6, 6.01, .25); GE, GN = np.meshgrid(g, g); R = np.hypot(GE, GN); out = {}
def rd(i, r_, d_): return ps1.read(Z[i], r_, d_, filt[i])
for k in np.unique(night):
    ii = [i for i in np.where(night == k)[0] if Z[i] is not None]
    if not ii: continue
    a = np.zeros(GE.shape); b = np.zeros(GE.shape); single = []
    for i in ii:
        c = np.cos(np.radians(de[i])); p, q = rd(i, ra[i] + GE / 3600 / c, de[i] + GN / 3600); a += p; b += q; single.append(float(p[24, 24] / np.sqrt(q[24, 24])) if q[24, 24] > 0 else None)
    if b[24, 24] <= 0: continue
    S = a / np.sqrt(np.maximum(b, 1e-9)); j = np.unravel_index(S.argmax(), S.shape); s0 = S[24, 24]; s15 = S[R <= 1.5].max(); v = [s for s in single if s is not None]
    # same sky on other nights: every usable warp of another night, read at this night's places
    oa = ob = 0.; no = 0
    for i in ii:
        for m in range(len(L)):
            if Z[m] is None or night[m] == k: continue
            p, q = rd(m, np.array([ra[i]]), np.array([de[i]]))
            if q[0] > 0: oa += p[0]; ob += q[0]; no += 1
    wo = None
    if len(v) > 1:
        im = int(np.argmax([s if s is not None else -9 for s in single])); a2 = b2 = 0.
        for n_, i in enumerate(ii):
            if n_ == im: continue
            p, q = rd(i, np.array([ra[i]]), np.array([de[i]])); a2 += p[0]; b2 += q[0]
        wo = float(a2 / np.sqrt(b2)) if b2 > 0 else None
    out[int(k)] = dict(mjd=float(mjd[ii].mean()), warps=len(v), filters=''.join(filt[i] for i in ii), sn_exact=float(s0), sn_within_1p5=float(s15), map_max=float(S[j]), map_max_E=float(GE[j]), map_max_N=float(GN[j]), map_max_dist=float(R[j]), single=[None if s is None else round(s, 2) for s in single],
                       other_nights_reads=no, other_nights_sn=float(oa / np.sqrt(ob)) if ob > 0 else None, without_strongest=wo, ra=float(np.mean(ra[ii])), dec=float(np.mean(de[ii])))
    o = out[int(k)]; o['passes'] = bool(o['sn_within_1p5'] >= 5 and o['map_max_dist'] <= 2.0 and no >= 1 and o['other_nights_sn'] < 3 and ((wo is not None and wo >= 4) or max(v) < 5))
    print(k, {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in o.items()})
json.dump(out, open('t7_ps1_nights.json', 'w'), indent=1)
