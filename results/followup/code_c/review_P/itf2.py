"""ITF again with a wider sky box (RA 2 to 32 deg, Dec -24 to 0, 2010 to 2026) and a self-test with made-up lines."""
import json, sys, gzip, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_c/review_P')
import eph
W = '/home/user/work/fu_review/'; o = json.load(open(W + 'myorbit.json')); S = np.array(o['state_bary_icrf_au_aud']); T0 = o['epoch_jd_tdb']
t = np.arange(2455200.5, 2461420.5, 1.0); f = eph.prop(S, T0, t); g = np.array([eph.radec(f, eph.earth(x), x)[:2] for x in t])
print('geocentric place 2010-01-04: %.3f %.3f ; 2026-12-24.2: %.4f %.4f' % (g[0, 0], g[0, 1], *eph.radec(f, eph.earth(2461398.7), 2461398.7)[:2]))
def parse(l):
    y, mo, dd = int(l[15:19]), int(l[20:22]), float(l[23:32])
    ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; de = (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600) * (-1 if l[44] == '-' else 1)
    a = (14 - mo) // 12; yy = y + 4800 - a; mm = mo + 12 * a - 3; jd = int(dd) + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - 0.5 + dd % 1
    return jd, ra, de
def off(l):
    jd, ra, de = parse(l); pr, pd = np.interp(jd, t, g[:, 0]), np.interp(jd, t, g[:, 1])
    return float(np.hypot((ra - pr) * np.cos(np.radians(de)), de - pd) * 3600), jd
# self-test: made-up lines on the path at three dates
def fake(jd):
    from astropy.time import Time
    pr, pd = np.interp(jd, t, g[:, 0]), np.interp(jd, t, g[:, 1]); d = Time(jd, format='jd').datetime; h = pr / 15; s = abs(pd)
    return '     TEST001  C%04d %02d %08.5f %02d %02d %06.3f-%02d %02d %05.2f         21.9 r      W84' % (d.year, d.month, d.day + (d.hour + d.minute / 60 + d.second / 3600) / 24, int(h), int(h * 60 % 60), h * 3600 % 60, int(s), int(s * 60 % 60), s * 3600 % 60)
for jd in (2457383.55, 2458368.76, 2460600.6): l = fake(jd); print('self-test', l, '-> %.1f arcsec' % off(l)[0])
n = nn = 0; hits = []
with gzip.open('/home/user/work/kd/mpc/itf.txt.gz', 'rt', errors='replace') as fh:
    for l in fh:
        n += 1
        if len(l) < 56 or l[32:34] not in ('00', '01', '02') or l[44] != '-' or l[15:17] != '20' or l[17] < '1': continue
        try: s, jd = off(l)
        except ValueError: continue
        nn += 1
        if s < 300: hits.append((s, l.rstrip()))
hits.sort(); print('ITF lines', n, '; lines since 2010 with RA 0-3 h and southern Dec:', nn, '; within 300 arcsec of the geocentric place:', len(hits), '; within 30:', sum(h[0] < 30 for h in hits))
for s, l in hits[:15]: print('  %.0f"  %s' % (s, l))
json.dump(dict(lines=n, tested=nn, within300=len(hits), nearest=hits[:30]), open(W + 'itf2.json', 'w'), indent=1)
