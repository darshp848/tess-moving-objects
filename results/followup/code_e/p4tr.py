import json, sys, pickle, re, gzip, numpy as np, joint as j, nbody
from astropy.time import Time
sys.path.insert(0, '/root/work/fu13'); import p4w
def tr(key):
    o = []
    for l in gzip.open('/root/work/kd/mpc/itf.txt.gz', 'rt', encoding='latin1'):
        if key in l[:13]:
            t = Time(l[15:25].replace(' ', '-')).mjd + float('0' + l[25:32].strip()); r = 15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600); d = int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600; o.append([t, r, -d if l[44] == '-' else d, .2, key, l[77:80]])
    return sorted(o)
def off(f, o, nm):
    (ra, de), = nbody.where(f, [o[0]], 500, nbody.place_of(o))[0]; cd = np.cos(np.radians(de[0])); V = np.cov(np.array([(ra - ra[0]) * cd, de - de[0]]) * 3600) + .04 * np.eye(2); d = np.array([(o[1] - ra[0]) * cd, o[2] - de[0]]) * 3600; w = np.sqrt(np.linalg.eigvalsh(V)); print(nm, 'measured minus place E %.2f N %.2f arcsec, error axes %.2f x %.2f, chi2 %.2f' % (*d, w[1], w[0], d @ np.linalg.solve(V, d))); return d @ np.linalg.solve(V, d)
if __name__ == '__main__':
    A = tr('P111Q4l'); B = tr('P103bVE'); g = json.load(open('/root/work/fu13/p4obs.json')); t2 = j.T('s0039_1_4', 1292.0, 39); p0 = pickle.load(open('/root/work/fu13/p4two.pkl', 'rb'))['p']
    m = j.J('p4', [t2], A); f = m.fit(p0); j.show(f, m, 'two sectors + P111Q4l'); off(f, g[0], 'DECam June 10 (not used):'); off(f, B[0], '2012 tracklet:')
    m = j.J('p4', [t2], A + g); f = m.fit(f['p']); j.show(f, m, 'all'); pickle.dump({k: f[k] for k in ('p', 'C', 'chi', 'el')}, open('/root/work/fu13/p4now.pkl', 'wb')); off(f, B[0], '2012 tracklet, first:'); off(f, B[-1], '2012 tracklet, last:')
    json.dump(A + g, open('/root/work/fu13/p4obs2.json', 'w'))
    m = j.J('p4', [t2], A + g + B); f = m.fit(f['p']); j.show(f, m, 'with 2012')
