"""Downloads chips (image, mask, weight) from the Legacy Surveys viewer, Gaia DR3 and Pan-STARRS catalogs, computes the topocentric place at mid-exposure from the OLD positions, and adds the frames to $W/view.json for m1.py.
usage: prep.py OBJ camera-EXPNUM-CCD ...      (chips must be in /tmp/w/q/cand.json)     prep.py CTRL:RA:DEC same...  for frames that serve as 'other nights'"""
import sys, os, json, gzip, time, requests, numpy as np, pred
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.time import Time; from astropy.wcs import WCS
W = os.environ.get('W', '/tmp/w/m/'); H = {'User-Agent': 'python-astro-client/1.0'}; V = 'https://www.legacysurvey.org/viewer/'
def get(u, p=None, post=None, n=4, t=100):
    e = None
    for k in range(n):
        try:
            r = requests.post(u, data=post, headers=H, timeout=t) if post else requests.get(u, params=p, headers=H, timeout=t)
            if r.status_code == 200: return r.content
            e = f'HTTP {r.status_code}'
            if r.status_code in (400, 404, 500): break
        except Exception as x: e = repr(x)[:100]
        time.sleep(5 * 2 ** k)
    return e
def chip(i):
    for lay in ('ls-dr11', 'ls-dr10', 'ls-dr9'):
        ok = True
        for k, nm in (('image', 'image'), ('dq', 'dq'), ('iv', 'iv')):
            f = f'{W}img/{i}_{k}.fits'
            if os.path.exists(f): continue
            b = get(f'{V}{nm}-data/{lay}/{i}')
            if isinstance(b, str) or len(b) < 3000: ok = False; err = b if isinstance(b, str) else b[:80]; break
            b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; open(f + '.part', 'wb').write(b); os.replace(f + '.part', f)
        if ok: return i, lay
    return i, 'FAIL ' + str(err)
def cats(n, ra, dec, r=.24):
    f = W + f'cat/gaia_{n}.csv'
    if not os.path.exists(f):
        q = f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaia_dr3.gaia_source WHERE 't'=q3c_radial_query(ra,dec,{ra:.4f},{dec:.4f},{r})"; b = get('https://datalab.noirlab.edu/tap/sync', post=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, MAXREC=200000), t=60)     # Data Lab's copy of Gaia DR3; the ESA archive answered 429 (too many requests) at 00:43 UTC and is left alone
        if isinstance(b, bytes) and b[:9] == b'source_id': open(f, 'wb').write(b)
        else: print('gaia failed', n, b[:80])
    f = W + f'cat/ps1_{n}.csv'; c = 'raMean,decMean,nDetections,qualityFlag,' + ','.join(f'{x}MeanPSFMag,{x}MeanPSFMagErr,{x}MeanPSFMagNpt,{x}MeanKronMag' for x in 'griz')
    if not os.path.exists(f):
        b = get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', {'ra': ra, 'dec': dec, 'radius': r, 'nDetections.gte': 5, 'rMeanPSFMag.lt': 21, 'rMeanPSFMag.gt': 14, 'pagesize': 20000, 'columns': '[' + c + ']'}) if dec > -30.5 else b''
        open(f, 'wb').write(b if isinstance(b, bytes) and b[:6] == b'raMean' else c.encode() + b'\n')
if __name__ == '__main__':
    o, ids = sys.argv[1], sys.argv[2:]; ctrl = o.startswith('CTRL')
    with ThreadPoolExecutor(4) as ex: lay = dict(ex.map(chip, ids))
    vf = W + 'view.json'; View = json.load(open(vf)) if os.path.exists(vf) else {}; fld = {}
    if not ctrl: s, f = pred.fit(o)
    for i in ids:
        if lay[i].startswith('FAIL'): print(i, lay[i]); continue
        h = fits.open(f'{W}img/{i}_image.fits'); h0, h1 = h[0].header, h[1].header; g = lambda k: h1.get(k, h0.get(k)); w = WCS(h1); ny, nx = h[1].data.shape; cr, cd = map(float, w.all_pix2world(nx / 2, ny / 2, 0)); mid = (Time(g('DATE-OBS')) + float(g('EXPTIME')) / 2 / 86400).isot; stn = 'W84' if i.startswith('decam') else '695'
        v = dict(id=i, field=f'{i}', chip=i.split('-')[-1], stn=stn, band=g('FILTER').strip()[:2].strip(), gain=float(g('GAINA') or 4.) if stn == 'W84' else 1., scale=.262 if stn == 'W84' else .2585 if i.startswith('mos') else .454, persec=False, lay=lay[i], sat=.6 * float(g('SATURATE') or g('SATURATA') or 40000), airmass=g('AIRMASS'), mid=mid)
        if ctrl: v.update(ra=float(o.split(':')[1]), dec=float(o.split(':')[2]))
        else:
            ra, de, C = pred.at(s, f, [mid], [stn]); e = np.sqrt(np.linalg.eigvalsh(C[0])); v.update(target=o, ra=float(ra[0]), dec=float(de[0]), err=[float(e[1]), float(e[0])]); x, y = w.all_world2pix(ra[0], de[0], 0); q = fits.getdata(f'{W}img/{i}_dq.fits', 1); a, b = int(round(float(x))), int(round(float(y))); print(i, lay[i], mid[:19], v['band'], 'place %.6f %.6f' % (ra[0], de[0]), 'err', np.round(e[::-1], 2), 'xy %.0f %.0f of %d %d' % (x, y, nx, ny), 'mask codes', sorted(set(q[max(0, b-5):b+6, max(0, a-5):a+6].ravel().tolist())), 'gain', v['gain'], 'sat', v['sat'], flush=True)
        cats(i, cr, cd); View[i] = v
        old = json.load(open(vf)) if os.path.exists(vf) else {}; old[i] = v; json.dump(old, open(vf + '.new', 'w'), indent=0); os.replace(vf + '.new', vf)      # saved after every frame; another run may have added some
