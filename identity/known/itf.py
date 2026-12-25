"""MPC isolated tracklets of all years -> work/itf.npz (tracklet: first index, n, mean time, place, motion, magnitude) and work/itf_obs.npz (single positions)."""
import gzip, numpy as np, core
W = core.DL.parent / 'work'; b = gzip.open(core.DL / 'mpc/itf.txt.gz').read(); a = np.frombuffer(b, np.uint8); nl = np.flatnonzero(a == 10); st = np.r_[0, nl[:-1] + 1]; ln = nl - st; print('lines', len(st), 'lengths', np.unique(ln, return_counts=True)); st = st[ln >= 80]
R = np.concatenate([a[st[i:i + 500000, None] + np.arange(80)] for i in range(0, len(st), 500000)]); del a, b     # in pieces: the index table alone would take 5 GB
R = R[~np.isin(R[:, 14], np.frombuffer(b'sSvVrRxX', np.uint8))]
def num(i, j):
    """Fixed-width unsigned number with optional point and blanks."""
    v = np.zeros(len(R)); f = np.zeros(len(R), int); dot = np.zeros(len(R), bool)
    for k in range(i, j): c = R[:, k]; d = (c >= 48) & (c <= 57); v = np.where(d, v * 10 + (c - 48.), v); f += d & dot; dot |= c == 46
    return v / 10.**f
y, m, d = num(15, 19), num(20, 22), num(23, 32); ok = (y > 1950) & (m >= 1) & (m <= 12); R, y, m, d = R[ok], y[ok], m[ok], d[ok]
ym = np.array((y - 1970) * 12 + m - 1, 'datetime64[M]'.replace('datetime64[M]', 'int64')).astype('datetime64[M]').astype('datetime64[D]').astype(float); jd = 2440587.5 + ym + d - 1
ra = 15 * (num(32, 34) + num(35, 37) / 60 + num(38, 44) / 3600); dec = (num(45, 47) + num(48, 50) / 60 + num(51, 56) / 3600) * np.where(R[:, 44] == 45, -1, 1); mag = num(65, 70)
key = np.ascontiguousarray(np.c_[R[:, 5:12], R[:, 77:80]]).view('S10').ravel(); night = np.floor(jd * 1 - .2).astype(int); o = np.lexsort((jd, night, key)); key, night, jd, ra, dec, mag = (x[o] for x in (key, night, jd, ra, dec, mag))
s = np.flatnonzero(np.r_[True, (key[1:] != key[:-1]) | (jd[1:] - jd[:-1] > .5)]); e = np.r_[s[1:], len(key)] - 1; dt = (jd[e] - jd[s]) * 24
with np.errstate(all='ignore'): vx = ((ra[e] - ra[s] + 180) % 360 - 180) * np.cos(np.radians(dec[s])) * 3600 / dt; vy = (dec[e] - dec[s]) * 3600 / dt
np.savez(W / 'itf.npz', s=s, n=e - s + 1, t=(jd[s] + jd[e]) / 2, ra=(ra[s] + ((ra[e] - ra[s] + 180) % 360 - 180) / 2) % 360, dec=(dec[s] + dec[e]) / 2, vx=vx, vy=vy, dt=dt, key=key[s], mag=mag[s]); np.savez(W / 'itf_obs.npz', jd=jd, ra=ra, dec=dec, mag=mag, key=key)
print('positions', len(jd), 'tracklets', len(s), 'years', y.min(), y.max())
