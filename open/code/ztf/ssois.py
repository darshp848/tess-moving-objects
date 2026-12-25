"""ZTF list from CADC SSOIS (quick, but known to miss months) for three orbits of the cloud; same rows as zl.list_ as far as SSOIS has them. Used when IRSA's search does not answer."""
import sys, os, json, time, collections, numpy as np; sys.path.insert(0, os.environ['S'] + '/wt/lead/tools/b')
import archives as A, cloud, zl
from astropy.time import Time; from astropy.coordinates import get_body_barycentric_posvel; import astropy.units as u
def elements(C, k):
    b = np.ravel(np.asarray(C.S['bary'])[k]); jd = float(np.ravel(C.S['jd'])[k if np.size(C.S['jd']) > 1 else 0]); p, v = get_body_barycentric_posvel('sun', Time(jd, format='jd', scale='tdb')); return A.state_to_elements(b[:3] - p.xyz.to_value(u.au), b[3:] - v.xyz.to_value(u.au / u.day), jd - 2400000.5 - 69.184 / 86400)
def list_(C, days, other=False):
    t = C.mjd0; X = np.array([np.r_[zl.mid(C, t + d)[2], zl.mid(C, t + d)[3]] for d in (-days, days)]).reshape(4, -1); k0 = np.argsort((X**2).sum(0) + 1e6 * (np.array(C.el['e']) > .9))[[0, 40, 400]]; out = {}
    for k in k0:
        for r in A.exposures(elements(C, k), t - days, t + days):
            if r['archive'] == 'ztf' or other: out[r['image'].split('_sciimg')[0]] = dict(name=r['image'].split('_sciimg')[0], t=r['mjd'], f=r['filt'], arch=r['archive'], exp=r['exptime'])
    return sorted(out.values(), key=lambda r: r['t'])
if __name__ == '__main__':
    for no in sys.argv[1:]:
        t0 = time.time(); C = cloud.Cloud(no, n=3000)
        try: L = list_(C, 32, True)
        except Exception as e: print(no, repr(e)[:200], flush=True); continue
        json.dump(L, open(os.environ['S'] + f'/ztf/lists/ss_{no}.json', 'w')); print(no, len(L), collections.Counter((r['arch'], r['f']) for r in L), 'nights', len({int(r['t']) for r in L if r['arch'] == 'ztf'}), '%.0fs' % (time.time() - t0), flush=True)
