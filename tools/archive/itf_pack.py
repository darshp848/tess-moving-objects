"""Packs the MPC isolated tracklet file into numpy arrays: jd, ra, dec, mag, line number; the text stays for the matches."""
import gzip, numpy as np, sys, io
f, out = sys.argv[1:]; J, R, D = [], [], []; n = 0; rest = b''; g = gzip.open(f, 'rb'); txt = open(out + '.txt', 'wb')
def num(a, i, j):
    """ASCII digits in columns i..j to float; blanks give 0 weight."""
    b = a[:, i:j]; v = np.zeros(len(a)); dot = np.full(len(a), -1); s = np.zeros(len(a))
    for k in range(b.shape[1]):
        c = b[:, k]; d = (c >= 48) & (c <= 57); p = c == 46; v = np.where(d, v * 10 + (c - 48.), v); s = np.where(d & (dot >= 0), s + 1, s); dot = np.where(p, k, dot)
    return v / 10. ** s
while True:
    b = g.read(81 * 1000000)
    if not b: break
    a = np.frombuffer(b[:len(b) // 81 * 81], np.uint8).reshape(-1, 81)
    if not (a[:, 80] == 10).all(): print('line length breaks at', n, file=sys.stderr); sys.exit(1)
    y = num(a, 15, 19); m = num(a, 20, 22); d = num(a, 23, 32); yy = np.where(m <= 2, y - 1, y); mm = np.where(m <= 2, m + 12, m); A = np.floor(yy / 100); jd = np.floor(365.25 * (yy + 4716)) + np.floor(30.6001 * (mm + 1)) + d + 2 - A + np.floor(A / 4) - 1524.5
    ra = 15 * (num(a, 32, 34) + num(a, 35, 37) / 60 + num(a, 38, 44) / 3600); de = (num(a, 45, 47) + num(a, 48, 50) / 60 + num(a, 51, 56) / 3600) * np.where(a[:, 44] == 45, -1, 1); J.append(jd); R.append(ra.astype('f8')); D.append(de.astype('f8')); txt.write(b); n += len(a); print(n, flush=True)
np.savez(out + '.npz', jd=np.concatenate(J), ra=np.concatenate(R), dec=np.concatenate(D))
