"""MPC isolated tracklets of 2010 to today, read in pieces to save memory.   itf_all.py DATADIR
  itf_all.npz  all of them;   itf.npz  those from July 2018 on, the file that known_check.py (tools/d) reads. Reading follows identity2/code/itf.py.
Per tracklet: designation and station, first position (JD TT), motion in arcsec per day (RA times cos Dec), length in days, number, mean magnitude."""
import gzip, sys, numpy as np
from pathlib import Path
D = Path(sys.argv[1]); parts = []; rest = b''
def num(R, i, j):
    v = np.zeros(len(R)); f = np.zeros(len(R), int); dot = np.zeros(len(R), bool)
    for k in range(i, j): c = R[:, k]; d = (c >= 48) & (c <= 57); v = np.where(d, v * 10 + (c - 48.), v); f += d & dot; dot |= c == 46
    return v / 10.**f
def piece(b):
    a = np.frombuffer(b, np.uint8); nl = np.flatnonzero(a == 10); st = np.r_[0, nl[:-1] + 1]; st = st[nl - st >= 80]; R = a[st[:, None] + np.arange(80)]; R = R[~np.isin(R[:, 14], np.frombuffer(b'sSvVrRxX', np.uint8))]
    y, m, d = num(R, 15, 19), num(R, 20, 22), num(R, 23, 32); ok = (y >= 2010) & (y < 2027) & (m >= 1) & (m <= 12); R, y, m, d = R[ok], y[ok], m[ok], d[ok]
    jd = 2440587.5 + ((y - 1970) * 12 + m - 1).astype('int64').astype('datetime64[M]').astype('datetime64[D]').astype(float) + d - 1 + 69.2 / 86400
    ra = 15 * (num(R, 32, 34) + num(R, 35, 37) / 60 + num(R, 38, 44) / 3600); de = (num(R, 45, 47) + num(R, 48, 50) / 60 + num(R, 51, 56) / 3600) * np.where(R[:, 44] == 45, -1, 1); mg = num(R, 65, 70); mg[mg == 0] = np.nan
    parts.append((np.ascontiguousarray(np.c_[R[:, 5:12], R[:, 77:80]]).view('S10').ravel(), jd, ra, de, mg.astype('f4')))
with gzip.open(D / 'mpc/itf.txt.gz') as f:
    while c := f.read(1 << 25): c = rest + c; k = c.rfind(b'\n') + 1; rest = c[k:]; piece(c[:k])
key, jd, ra, de, mg = (np.concatenate(x) for x in zip(*parts)); del parts; o = np.lexsort((jd, key)); key, jd, ra, de, mg = (x[o] for x in (key, jd, ra, de, mg)); del o
s = np.flatnonzero(np.r_[True, (key[1:] != key[:-1]) | (jd[1:] - jd[:-1] > .5)]); e = np.r_[s[1:], len(key)] - 1; dt = jd[e] - jd[s]; ok = np.isfinite(mg); cs, cn = np.r_[0, np.cumsum(np.where(ok, mg, 0).astype(float))], np.r_[0, np.cumsum(ok)]
with np.errstate(all='ignore'): vx = ((ra[e] - ra[s] + 180) % 360 - 180) * np.cos(np.radians(de[s])) * 3600 / dt; vy = (de[e] - de[s]) * 3600 / dt; mag = (cs[e + 1] - cs[s]) / (cn[e + 1] - cn[s])
r = dict(key=key[s].astype('U10'), t=jd[s], ra=ra[s], dec=de[s], vx=vx, vy=vy, dt=dt, n=e - s + 1, mag=mag); print('positions', len(jd), 'tracklets', len(s)); y = ((r['t'] - 2451544.5) / 365.25 + 2000).astype(int); print({int(a): int(b) for a, b in zip(*np.unique(y, return_counts=True))})
np.savez(D / 'itf_all.npz', **r); k = r['t'] > 2458300; np.savez(D / 'itf_new.npz', **{a: b[k] for a, b in r.items()}); (D / 'itf_new.npz').rename(D / 'itf.npz'); print('from July 2018', int(k.sum()))
