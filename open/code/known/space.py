"""Tracklets measured from spacecraft (the other programs treat them as seen from the Earth's centre) against the tight orbits: like motion and within the error plus 12 arcmin. space.py KNOWNDIR TRACKS.json WORKDIR"""
import sys; from tight import *
Q = np.load(D / 'itf_all.npz'); key = Q['key']; code = np.array([str(k)[7:10] for k in key]); w = np.flatnonzero(~np.isin(code, list(A.CO))); print('tracklets from places without ground coordinates', len(w), dict(zip(*np.unique(code[w], return_counts=True)))); qt = Q['t'][w]; qu = A.uv(Q['ra'][w], Q['dec'][w]); vx, vy, qm = Q['vx'][w], Q['vy'][w], Q['mag'][w]; key = key[w]
P = json.load(open(D / 'pin.json')); O = []
for no in ('C44', 'C25', 'C35', 'C39'): O.append((no, dict(tab=tables(np.array(P[no]['helio_state'])[None], P[no]['epoch'])), P[no]['error_arcmin']))
for no, nm in (('C28', 'A36'), ('C17', 'A33'), ('C73', 'A34'), ('C76', 'A35')): O.append((no, orbit_of(no, nm), None))
EN = A.earth(DAYS)
for no, o, er in O:
    c, u = where(o, DAYS, EN); j = np.clip((qt - DAYS[0]).astype(int), 0, len(DAYS) - 2); f = (qt - DAYS[j])[:, None]; s = np.linalg.norm(qu - c[j] * (1 - f) - c[j + 1] * f, axis=1) * AS / 60; v = unit2(c[j][:, None], c[j + 1][:, None])[:, 0]; yr = (qt - 2451545) / 365.25 + 2000
    e = np.interp(yr, [float(y) for y in er], list(er.values())) if er else np.interp(qt, DAYS, np.sqrt((off(c, u, c)[0]**2).sum(-1).mean(1))) / 60; k = np.flatnonzero((s < 4 * e + 12) & (np.hypot(vx - v[:, 0], vy - v[:, 1]) < .25 * np.hypot(*v.T) + 15)); k = k[np.argsort(s[k])][:6]
    print(no, 'near', int((s < 4 * e + 12).sum()), [(str(key[z]), 'mag %.1f' % qm[z], 'off %.1f of %.1f arcmin' % (s[z], e[z]), 'motion %.0f %.0f expected %.0f %.0f' % (vx[z], vy[z], *v[z])) for z in k], flush=True)
