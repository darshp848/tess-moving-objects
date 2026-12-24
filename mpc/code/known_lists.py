"""Isolated tracklets -> itf.npz; OrbitSift v6 and Giorgi S4, S5 positions -> pub.npz."""
import gzip, glob, csv, sys, numpy as np; from astropy.time import Time; W = '/tmp/w/known/'
def itf():
    b = gzip.open(W + 'itf.txt.gz').read(); a = np.frombuffer(b, np.uint8); nl = np.flatnonzero(a == 10); st = np.r_[0, nl[:-1] + 1]; st = st[nl - st >= 80]; R = a[st[:, None] + np.arange(80)]; n0 = len(R); R = R[~np.isin(R[:, 14], np.frombuffer(b'svrx', np.uint8))]
    def num(i, j):
        v = np.zeros(len(R)); f = np.zeros(len(R), int); dot = np.zeros(len(R), bool)
        for k in range(i, j): c = R[:, k]; d = (c >= 48) & (c <= 57); v = np.where(d, v * 10 + (c - 48.), v); f += d & dot; dot |= c == 46
        return v / 10.**f
    y, m, d = num(15, 19), num(20, 22), num(23, 32); ok = (y > 1950) & (m >= 1) & (m <= 12); R, y, m, d = R[ok], y[ok], m[ok], d[ok]; mo = ((y - 1970) * 12 + m - 1).astype('int64').astype('datetime64[M]').astype('datetime64[D]').astype(float)
    ra = 15 * (num(32, 34) + num(35, 37) / 60 + num(38, 44) / 3600); de = (num(45, 47) + num(48, 50) / 60 + num(51, 56) / 3600) * np.where(R[:, 44] == 45, -1, 1); np.savez(W + 'itf.npz', jd=2440587.5 + mo + d - 1, ra=ra, dec=de, line=np.ascontiguousarray(R).view('S80').ravel()); print('itf lines', n0, 'used', len(R))
def pub():
    N, J, A, D = [], [], [], []
    for f in glob.glob(W + 'sift/x/anc/*.psv'):
        h = None
        for l in open(f, encoding='utf8'):
            if l[0] in '#!' or not l.strip(): continue
            q = [v.strip() for v in l.rstrip('\n').split('|')]
            if 'obsTime' in q: h = q; continue
            r = dict(zip(h, q)); N.append('OrbitSift ' + (r.get('trkSub') or r.get('provID') or r.get('permID') or '?')); J.append(r['obsTime'].rstrip('Z')); A.append(float(r['ra'])); D.append(float(r['dec']))
    J = list(Time(J, scale='utc').jd); k = len(J)
    for f in ('Table_S5_linked_detections.csv', 'Table_S4_L2_astrometry.csv'):
        for r in csv.DictReader(open(W + 'giorgi/' + f)): N.append('Giorgi ' + (r['catalogue_name'] or r['fmg_name'])); J.append(float(r['mjd_mid_utc']) + 2400000.5); A.append(float(r['ra_deg'])); D.append(float(r['dec_deg']))
    np.savez(W + 'pub.npz', name=np.array(N), jd=np.array(J), ra=np.array(A), dec=np.array(D)); print('OrbitSift', k, 'Giorgi', len(N) - k)
{'itf': itf, 'pub': pub}[sys.argv[1]]()
