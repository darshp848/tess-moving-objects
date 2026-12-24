import gzip, numpy as np, json, collections
Z = np.load('cloudH.npz'); T, U = Z['T'], Z['U']; nom = U[0]
def at(t):
    i = min(max(int((t - T[0]) / 2) - 1, 0), len(T) - 4); s = (t - T[i]) / 2; w = [-(s-1)*(s-2)*(s-3)/6, s*(s-2)*(s-3)/2, -s*(s-1)*(s-3)/2, s*(s-1)*(s-2)/6]
    return sum(a * U[:, i + k] for k, a in enumerate(w))
trk = collections.defaultdict(list); n = tot = 0; dj = {}; lim = np.cos(np.radians(16))
rn = np.degrees(np.arctan2(nom[:, 1], nom[:, 0])) % 360; dn = np.degrees(np.arcsin(nom[:, 2]))
for l in gzip.open('itf.txt.gz', 'rt', encoding='latin1'):
    tot += 1; y = l[15:19]
    if y < '2010' or not y.isdigit(): continue
    k = l[15:25]
    try:
        if k not in dj: dj[k] = float((np.datetime64(k.replace(' ', '-')) - np.datetime64('2000-01-01')).astype(int) + 2451544.5)
        t = dj[k] + float('0' + l[25:32].strip())
        if not T[0] < t < T[-1]: continue
        i = int((t - T[0]) / 2); d = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56].strip() or 0) / 3600; d = -d if l[44] == '-' else d
        if abs(d - dn[i]) > 4: continue
        r = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); dr = (r - rn[i] + 180) % 360 - 180
        if abs(dr) * np.cos(np.radians(d)) > 13: continue
        trk[(l[5:12].strip(), l[77:80], k)].append((t, r, d, l[65:71].strip())); n += 1
    except (ValueError, IndexError): pass
print('lines', tot, 'kept', n, 'tracklets', len(trk), flush=True)
json.dump([[*k, v] for k, v in trk.items()], open('nearH.json', 'w'))
sh = [0.] + [s * v for v in np.arange(1, 5.6, .5) for s in (1, -1)]; H = {s: [] for s in sh}
for k, v in trk.items():
    v = sorted(v); 
    if len(v) < 2 or v[-1][0] - v[0][0] < 1e-4: continue
    m = [float(q[3][:4]) for q in v if q[3][:4].replace('.', '').isdigit()]; mg = np.median(m) if m else None
    if mg is not None and not 20.5 <= mg <= 24.5: continue
    t0, t1 = v[0][0], v[-1][0]; A, B = at(t0), at(t1); A /= np.linalg.norm(A, axis=1)[:, None]; B /= np.linalg.norm(B, axis=1)[:, None]; hr = (t1 - t0) * 24
    ra, da, rb, db = (np.degrees(np.arctan2(A[:, 1], A[:, 0])), np.degrees(np.arcsin(A[:, 2])), np.degrees(np.arctan2(B[:, 1], B[:, 0])), np.degrees(np.arcsin(B[:, 2])))
    for s in sh:
        c = np.cos(np.radians(v[0][2])); o = s / c
        x0 = ((v[0][1] + o - ra + 180) % 360 - 180) * c * 3600; y0 = (v[0][2] - da) * 3600; x1 = ((v[-1][1] + o - rb + 180) % 360 - 180) * c * 3600; y1 = (v[-1][2] - db) * 3600
        ds = np.hypot((x0 + x1) / 2, (y0 + y1) / 2); dv = np.maximum(abs(x1 - x0), abs(y1 - y0)); ok = (ds < 30) & (dv < max(1.0 * hr, 1.5))
        if ok.any(): j = int(np.argmin(np.where(ok, ds, 1e9))); H[s].append((round(t0 + 0, 4), k[0], k[1], k[2], len(v), round(hr, 2), mg, round(float(ds[j]), 1), round(float(dv[j]), 2), j))
S1 = 2460492.5
print('step 1 (July 2024 on): true', sum(h[0] > S1 for h in H[0.]), 'control', [sum(h[0] > S1 for h in H[s]) for s in sh[1:]]); print('step 2: true', sum(h[0] <= S1 for h in H[0.]), 'control', [sum(h[0] <= S1 for h in H[s]) for s in sh[1:]])
for h in sorted(H[0.]): print(h)
json.dump({str(k): v for k, v in H.items()}, open('hitsH.json', 'w'))
