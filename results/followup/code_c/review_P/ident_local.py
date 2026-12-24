"""Reviewer's identity search in local lists: MPCORB, Distant, DAILY, reported-object list, ITF. Own code."""
import json, sys, gzip, os, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import eph
W = '/home/user/work/fu_review/'; KD = '/home/user/work/kd/'
src = W + 'myorbit.json'
o = json.load(open(src)); S = np.array(o['state_bary_icrf_au_aud']); T0 = o['epoch_jd_tdb']; EL = o['elements_helio_ecl_J2000']
eps = np.radians(23.4392911)
def unpack(p):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[p[0]] + int(p[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    m, d = f(p[3]), f(p[4]); a = (14 - m) // 12; y = c + 4800 - a; mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045 - 0.5
def helio_eq(a, e, i, node, peri, M, ep, jd):
    """two-body, heliocentric equatorial position at jd (arrays)"""
    n = 0.01720209895 / a**1.5; Mm = np.radians(M) + n * (jd - ep); E = Mm.copy()
    for _ in range(60): E = E - (E - e * np.sin(E) - Mm) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E)
    w, O, ii = np.radians(peri), np.radians(node), np.radians(i)
    X = (np.cos(O) * np.cos(w) - np.sin(O) * np.sin(w) * np.cos(ii)) * x + (-np.cos(O) * np.sin(w) - np.sin(O) * np.cos(w) * np.cos(ii)) * y
    Y = (np.sin(O) * np.cos(w) + np.cos(O) * np.sin(w) * np.cos(ii)) * x + (-np.sin(O) * np.sin(w) + np.cos(O) * np.cos(w) * np.cos(ii)) * y
    Z = np.sin(w) * np.sin(ii) * x + np.cos(w) * np.sin(ii) * y
    return np.stack([X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)], -1)
def sep(p, q):
    p = p / np.linalg.norm(p, axis=-1, keepdims=True); q = q / np.linalg.norm(q); return np.degrees(np.arccos(np.clip(p @ q, -1, 1)))
EPOCHS = [2457383.55, 2458368.76, 2459175.53]
f = eph.prop(S, T0, np.array(EPOCHS)); mine = [f(t)[:3] for t in EPOCHS]; sun = [eph.bpos(10, t) for t in EPOCHS]; ea = [eph.earth(t) for t in EPOCHS]
def scan(fn, label):
    op = gzip.open if fn.endswith('.gz') else open; rows = []; names = []
    with op(fn, 'rt', errors='replace') as fh:
        for l in fh:
            if len(l) < 103: continue
            try: a = float(l[92:103]); e = float(l[70:79])
            except ValueError: continue
            if a * (1 + e) < 20 or e >= 1: continue
            try: rows.append((a, e, float(l[59:68]), float(l[48:57]), float(l[37:46]), float(l[26:35]), unpack(l[20:25]))); names.append((l[:7].strip() + ' ' + l[166:194].strip(), l[8:13]))
            except Exception: continue
    r = np.array(rows); print(label, 'entries with aphelion > 20 au:', len(r)); res = []
    for k, t in enumerate(EPOCHS):
        h = helio_eq(r[:, 0], r[:, 1], r[:, 2], r[:, 3], r[:, 4], r[:, 5], r[:, 6], t)
        res.append(sep(h + sun[k] - ea[k], mine[k] - ea[k]))
    res = np.array(res); m = res.min(0); od = np.argsort(m)[:6]
    out = [dict(name=names[j][0], H=names[j][1], a=r[j, 0], e=r[j, 1], i=r[j, 2], sep_deg=[float(v) for v in res[:, j]]) for j in od]
    for x in out: print('  nearest by place: %-34s H %s a %.2f e %.3f i %.2f  sep deg %s' % (x['name'], x['H'], x['a'], x['e'], x['i'], ' '.join('%.3f' % v for v in x['sep_deg'])))
    sim = np.where((np.abs(r[:, 2] - EL['i']) < 2) & (np.abs((r[:, 3] - EL['node'] + 180) % 360 - 180) < 8))[0]
    sl = [dict(name=names[j][0], a=r[j, 0], e=r[j, 1], i=r[j, 2], node=r[j, 3], sep_deg=[float(v) for v in res[:, j]]) for j in sim]
    print('  similar plane (i within 2 deg, node within 8 deg):', len(sl))
    for x in sorted(sl, key=lambda x: min(x['sep_deg']))[:8]: print('    %-34s a %.2f e %.3f i %.2f node %.2f sep deg %s' % (x['name'], x['a'], x['e'], x['i'], x['node'], ' '.join('%.2f' % v for v in x['sep_deg'])))
    return dict(n=len(r), nearest=out, similar_plane=sorted(sl, key=lambda x: min(x['sep_deg']))[:8])
R = {}
for fn, lab in ((KD + 'mpc/MPCORB.DAT.gz', 'MPCORB'), (KD + 'mpc/Distant.txt', 'Distant'), (KD + 'mpc/DAILY.DAT', 'DAILY')):
    R[lab] = scan(fn, lab)
# reported-object list: elements, M often missing -> distance of my object's heliocentric direction from each orbit curve, and r there
sp = json.load(open(KD + 'supp.json')); print('supp.json entries', len(sp)); out = []
hm = [m - s for m, s in zip(mine, sun)]
for x in sp:
    try: a, e, i, nd, pe = [float(x[k]) for k in ('a', 'e', 'i', 'node', 'peri')]
    except Exception: continue
    if not (e < 1 and a > 0): continue
    Mg = np.arange(0, 360, 0.05); h = helio_eq(a, e, i, nd, pe, Mg, 0.0, 0.0)
    d = [sep(h, q) for q in hm]; j = [int(np.argmin(v)) for v in d]
    rec = dict(name=x.get('name'), src=x.get('src'), a=a, e=e, i=i, node=nd, curve_sep_deg=[float(v[k]) for v, k in zip(d, j)], r_there=[float(np.linalg.norm(h[k])) for k in j], M_there=[float(Mg[k]) for k in j], M=x.get('M'), epoch=x.get('epoch'))
    if x.get('M') is not None and x.get('epoch') is not None:
        try:
            ep = float(x['epoch']); ep = ep if ep > 2400000 else ep + 2400000.5
            rec['place_sep_deg'] = [float(sep(helio_eq(a, e, i, nd, pe, np.array([float(x['M'])]), ep, t) + sun[k] - ea[k], mine[k] - ea[k])[0]) for k, t in enumerate(EPOCHS)]
        except Exception as ex: rec['place_err'] = repr(ex)[:60]
    out.append(rec)
out.sort(key=lambda r: max(r['curve_sep_deg'])); R['supp'] = dict(n=len(out), nearest_orbit_curves=out[:8])
print('  my r at the three epochs: %s' % ' '.join('%.2f' % np.linalg.norm(q) for q in hm))
for r in out[:8]: print('  %-12s %-28s a %.2f e %.3f i %.2f node %.1f curve sep %s r there %s M there %s M %s place %s' % (r['name'], str(r['src'])[:28], r['a'], r['e'], r['i'], r['node'], ' '.join('%.2f' % v for v in r['curve_sep_deg']), ' '.join('%.1f' % v for v in r['r_there']), ' '.join('%.1f' % v for v in r['M_there']), r['M'], r.get('place_sep_deg')))
pl = [r for r in out if 'place_sep_deg' in r]; pl.sort(key=lambda r: min(r['place_sep_deg'])); R['supp']['nearest_place'] = pl[:5]; print('  with M and epoch:', len(pl))
for r in pl[:5]: print('  place: %-12s a %.2f i %.2f sep %s' % (r['name'], r['a'], r['i'], ' '.join('%.2f' % v for v in r['place_sep_deg'])))
json.dump(R, open(W + 'ident_local.json', 'w'), indent=1)
# ITF: every isolated tracklet line near my orbit's place at its time
t = np.arange(2456000.5, 2461400.5, 2.0); f = eph.prop(S, T0, t); g = np.array([eph.radec(f, eph.earth(x), x)[:2] for x in t])
from astropy.time import Time
hits = []; n = 0; nn = 0
with gzip.open(KD + 'mpc/itf.txt.gz', 'rt', errors='replace') as fh:
    for l in fh:
        n += 1
        if l[32:34] not in ('00', '01') or l[44] != '-' or len(l) < 56: continue
        try:
            y, mo, dd = int(l[15:19]), int(l[20:22]), float(l[23:32]); 
            if y < 2012: continue
            ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = -(int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
        except ValueError: continue
        if not (8 < ra < 23 and -19 < de < -8): continue
        nn += 1
        a = (14 - mo) // 12; yy = y + 4800 - a; mm = mo + 12 * a - 3; jd = int(dd) + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - 0.5 + dd % 1
        pr, pd = np.interp(jd, t, g[:, 0]), np.interp(jd, t, g[:, 1])
        s = np.hypot((ra - pr) * np.cos(np.radians(de)), de - pd) * 3600
        if s < 120: hits.append((s, jd, l.rstrip()))
print('ITF lines', n, 'in the sky box since 2012:', nn, 'within 120 arcsec of the coarse place:', len(hits))
fine = []
for s, jd, l in hits:
    pr, pd, _ = eph.radec(f, eph.earth(jd + 69.2 / 86400), jd + 69.2 / 86400)
    ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = -(int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
    fine.append((float(np.hypot((ra - pr) * np.cos(np.radians(de)), de - pd) * 3600), l))
fine.sort()
for s, l in fine[:25]: print('  %.1f"  %s' % (s, l))
R['itf'] = dict(lines=n, in_box=nn, within_120=len(hits), nearest=[dict(sep_arcsec=s, line=l) for s, l in fine[:40]])
json.dump(R, open(W + 'ident_local.json', 'w'), indent=1)
