"""Position of an SDSS catalogue source tied to Gaia DR3 with stars of the same scan. python sdssmeas.py RUN CAMCOL FIELD OBJID OUT.json"""
import sys, json, io, csv, numpy as np, sq, meas, ls1
from astropy.time import Time
run, cc, f, oid, out = sys.argv[1:]; f = int(f)
o = list(csv.DictReader(io.StringIO('\n'.join(sq.q(f"select p.ra,p.dec,p.raErr,p.decErr,p.rowc_r,p.colc_r,p.psfMag_u,p.psfMag_g,p.psfMag_r,p.psfMag_i,p.psfMag_z,p.psfMagErr_g,p.psfMagErr_r,p.psfMagErr_i,p.psfMagErr_z,p.rowv,p.colv,p.offsetRa_g,p.offsetDec_g,p.offsetRa_i,p.offsetDec_i,p.type,p.mode,f.mjd_r,f.psfWidth_r from PhotoObjAll p join Field f on f.fieldID=p.fieldID where p.objID={oid}").splitlines()[1:]))))[0]; o = {k: float(v) for k, v in o.items()}
t = np.genfromtxt(io.StringIO('\n'.join(sq.q(f"select ra,dec,psfMag_r,raErr,decErr,rowc_r+1361*(field-{f}),colc_r from PhotoObjAll where run={run} and camcol={cc} and field between {f - 1} and {f + 1} and type=6 and mode<>3 and psfMag_r between 15 and 20").splitlines()[2:])), delimiter=',')
jd = o['mjd_r'] + 2400000.5 + (o['rowc_r'] * 35.8241 / 1361 - 26.95 - 34) / 86400; yr = (jd - 2457389.) / 365.25; G = meas.gaia(round(o['ra'], 2), round(o['dec'], 2), .25); G = G[G[:, 6] < 1.4]; c = np.cos(np.radians(o['dec'])); gr = G[:, 0] + G[:, 2] * yr / 3.6e6 / c; gd = G[:, 1] + G[:, 3] * yr / 3.6e6
R = []
for s in t:
    d = np.hypot((gr - s[0]) * c, gd - s[1]) * 3600; k = np.argmin(d)
    if d[k] < 1 and np.sum(d < 4) == 1: R.append(((s[0] - gr[k]) * c * 3600, (s[1] - gd[k]) * 3600, (s[0] - o['ra']) * c * 60, (s[1] - o['dec']) * 60))
R = np.unique(np.array(R), axis=0); R = R[np.hypot(R[:, 2], R[:, 3]) < 9]; A = np.c_[np.ones(len(R)), R[:, 2:]]; k = np.ones(len(R), bool)
for _ in range(8): q = np.linalg.lstsq(A[k], R[k, :2], rcond=None)[0]; e = R[:, :2] - A @ q; sd = 1.4826 * np.median(abs(e[k]), 0); k = (abs(e) < 3 * sd).all(1)
tie = np.sqrt(np.linalg.inv(A[k].T @ A[k])[0, 0]) * e[k].std(0); r = dict(run=int(run), camcol=int(cc), field=f, objID=oid, jd=jd, utc=Time(jd, format='jd').iso, ra=o['ra'] - q[0, 0] / 3600 / c, dec=o['dec'] - q[0, 1] / 3600, offset=q[0].tolist(), n_gaia=int(k.sum()), rms_gaia=e[k].std(0).tolist(), tie_err=tie.tolist(), cen_err=[o['raErr'], o['decErr']], sig=np.sqrt(np.array([o['raErr'], o['decErr']]) ** 2 + tie ** 2 + .03 ** 2).tolist(), filt='r', mag=o['psfMag_r'], mag_err=o['psfMagErr_r'], snr=1.0857 / o['psfMagErr_r'], mags={b: [o['psfMag_' + b], o.get('psfMagErr_' + b)] for b in 'griz'}, file=f'SDSS run {run} camcol {cc} field {f}')
json.dump(r, open(out, 'w')); print({a: (np.round(b, 5).tolist() if isinstance(b, (float, list)) else b) for a, b in r.items()})
