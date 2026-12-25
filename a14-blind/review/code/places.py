"""Reviewer step 1: sky places of the orbit family for every exposure, and an independent check of the family.
places.py CUTDIR OUT.npz     (EPH = path of de440s.bsp)
Own parts: mid time from the header (MJD-OBS is TAI, start), own fixed-step RK4 integration of one family orbit with Sun + 8 planet systems,
own telescope place through astropy EarthLocation, own distances, phase angle and expected magnitude."""
import sys, os, json, glob, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A14 = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, A14 + '/code')
import orbit as OB, family as FA
from astropy.time import Time; from astropy.coordinates import EarthLocation; import astropy.units as u
from scipy.interpolate import CubicSpline
CUT, OUT = sys.argv[1], sys.argv[2]; K = OB.K; AU = OB.AU
L = json.load(open(A14 + '/ps1_all.json')); F = FA.Family()
def hdr(fn):
    f = CUT + '/' + fn.split('/')[-1].replace('rings.v3.skycell.', '') + '.npz'
    z = np.load(f)
    return None if 'empty' in z.files else json.loads(str(z['hd']))
mid = []; exp = []
for q in L:
    h = None
    for fn in q['files']:
        h = h or hdr(fn)
    if h is None: mid.append(Time(q['mjd'], format='mjd', scale='tai') + 22 * u.s); exp.append(np.nan); continue
    assert abs(h['MJD-OBS'] - q['mjd']) < 6e-4, (h['MJD-OBS'], q['mjd'])
    mid.append(Time(h['MJD-OBS'], format='mjd', scale='tai') + h['EXPTIME'] / 2 * u.s); exp.append(h['EXPTIME'])
T = Time(mid); utc = [t.utc.isot for t in T]
# family places (author's integrator), nodes x times, for t = -2, 0, 2 (the state is linear in t)
N = F.nodes(utc, 'F51', T=(-2, 0, 2)); P = np.array([N[t] for t in (-2, 0, 2)])        # (3, nodes, times, 3)
# ---- independent check: own integration of the node s = -20
GMs = {10: OB.GMS, 1: 4.9125001948893182e-11, 2: 7.2434523326441187e-10, 3: 8.8876924467071022e-10 + 1.0931894624024351e-11, 4: 9.5495488297258119e-11, 5: 2.8253458252257917e-7, 6: 8.4597059933762903e-8, 7: 1.2920265649682399e-8, 8: 1.5243573478851939e-8}
def acc(t, x):
    a = np.zeros(3)
    for b, gm in GMs.items(): d = K[0, b].compute(t) / AU - x; a += gm * d / np.linalg.norm(d)**3
    return a
def rk4(y, t0, t1, h=1.0):
    n = max(1, int(np.ceil(abs(t1 - t0) / h))); h = (t1 - t0) / n; t = t0
    f = lambda t, y: np.r_[y[3:], acc(t, y[:3])]
    for _ in range(n):
        k1 = f(t, y); k2 = f(t + h / 2, y + h / 2 * k1); k3 = f(t + h / 2, y + h / 2 * k2); k4 = f(t + h, y + h * k3); y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); t += h
    return y
def site(t, stn):
    lon, c, s = OB.STN[stn]; R = 6378137.; l = np.radians(lon); loc = EarthLocation.from_geocentric(c * np.cos(l) * R * u.m, c * np.sin(l) * R * u.m, s * R * u.m)
    g = loc.get_gcrs_posvel(t)[0].xyz.to_value(u.au); j = t.tdb.jd; return j, (K[0, 3].compute(j) + K[3, 399].compute(j)) / AU + g
def own(x0, times, stn):
    """astrometric ra, dec, delta, r (heliocentric), phase for a list of astropy times, one state"""
    o = np.argsort([t.tdb.jd for t in times]); out = np.zeros((len(times), 5)); y, tj = np.array(x0, float), F.ep
    order = sorted(o, key=lambda i: -times[i].tdb.jd)      # all are before the epoch: go backwards once
    for i in order:
        j, O = site(times[i], stn); y = rk4(y, tj, j - 0.12); tj = j - 0.12; r = np.linalg.norm(y[:3] - O)
        for _ in range(3): z = rk4(y, tj, j - r / OB.CL, h=0.05); D = z[:3] - O; r = np.linalg.norm(D)
        sun = K[0, 10].compute(j - r / OB.CL) / AU; hv = z[:3] - sun; rh = np.linalg.norm(hv)
        out[i] = np.degrees(np.arctan2(D[1], D[0])) % 360, np.degrees(np.arcsin(D[2] / r)), r, rh, np.degrees(np.arccos(hv @ D / rh / r))
    return out
k = list(F.s).index(-20.); mine = own(F.X[k], list(T), 'F51'); d = OB.diff(mine[:, 0], mine[:, 1], P[1, k, :, 0], P[1, k, :, 1])
print('own integration against family, node s=-20, %d exposure times: largest difference %.4f arcsec, median %.4f' % (len(T), np.hypot(*d.T).max(), np.median(np.hypot(*d.T))))
# the same orbit against the measured positions of 2009 and 2018 (own integrator, own site): the s = 0 node
obs = FA.read(); to = [Time(p[1].rstrip('Z'), scale='utc') for p in obs]; k0 = list(F.s).index(0.)
for stn in ('T14', '695'):
    ii = [i for i, p in enumerate(obs) if p[0] == stn]; m = own(F.X[k0], [to[i] for i in ii], stn); r = OB.diff([obs[i][2] for i in ii], [obs[i][3] for i in ii], m[:, 0], m[:, 1])
    print(stn, len(ii), 'positions: residual rms %.3f arcsec, largest %.3f' % (np.sqrt((r**2).sum(1).mean()), np.hypot(*r.T).max()), 'r %.2f delta %.2f phase %.2f' % tuple(m[:, [3, 2, 4]].mean(0)))
    mg = [float(q[11]) for q in (l.split('|') for l in open(FA.PSV)) if len(q) > 13 and q[4] == stn and q[13] == 'Pr' and q[11]]
    print('   mean r mag %.2f (%d) -> H_r = %.2f with 0.08 mag/deg' % (np.mean(mg), len(mg), np.mean(mg) - 5 * np.log10(m[:, 3].mean() * m[:, 2].mean()) - 0.08 * m[:, 4].mean()))
# the five accepted Pan-STARRS positions against the family at s=-22.85, t=+0.3 (family places at the times of the report file)
acc5 = [l.split('|') for l in open(A14 + '/TMOA14-report-2.psv') if '|F51|' in l and l.startswith('|TMOA14')]
t5 = [q[5].rstrip('Z') for q in acc5]; N5 = F.nodes(t5, 'F51', T=(0, 1))
for i, q in enumerate(acc5):
    pl = [CubicSpline(F.s, N5[0][:, i, c] + .3 * (N5[1][:, i, c] - N5[0][:, i, c]))(-22.85) for c in (0, 1)]; r = OB.diff([float(q[6])], [float(q[7])], pl[0], pl[1])[0]
    ax = np.array(json.load(open(A14 + '/family.json'))['axis']); print('accepted', q[2][-13:], q[5], 'minus family(-22.85, 0.3): east %+.3f north %+.3f arcsec' % tuple(r))
COL = dict(g=.55, r=0., i=-.23, z=-.35, y=-.43); m = 10.00 + 5 * np.log10(mine[:, 3] * mine[:, 2]) + 0.08 * mine[:, 4] + np.array([COL[q['band']] for q in L])
np.savez(OUT, P=P, s=F.s, mag=m, mjd=np.array([q['mjd'] for q in L]), exp=np.array(exp), ids=np.array([q['id'] for q in L]), midutc=np.array(utc), rdp=mine[:, 2:])
Q = {r['id']: r for r in json.load(open(A14 + '/quality.json'))}; dm = np.array([m[i] - Q[q['id']]['m'] for i, q in enumerate(L)]); print('own expected magnitude minus author: largest %.4f' % abs(dm).max())
tm = [abs((Time(Q[q['id']]['mid']) - Time(utc[i])).sec) for i, q in enumerate(L) if 'mid' in Q[q['id']]]; print('mid time against author: largest %.2f s' % max(tm))
