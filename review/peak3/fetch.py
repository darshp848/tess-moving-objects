"""Fetch the single-CCD calibrated images (real CCD pixels, community-pipeline InstCal, served by the
Legacy Surveys viewer) and Gaia DR3 / PS1 catalogues. At most 4 requests at once, generic client name."""
import os, gzip, time, io, requests, numpy as np
D = '/home/user/work-r/peak3/dl/'
UA = {'User-Agent': 'astro-research-client/1.0'}
# exposure name, filter, expnum, CCD, viewer layer  (from find_exposures.py listing; 2024 one from the DR11 CCD overlay list)
IMAGES = [('c4d_170316_070319', 'z', 630796, 'N5', 'ls-dr10'), ('c4d_170329_051349', 'g', 634867, 'N6', 'ls-dr10'),
          ('c4d_170329_051504', 'r', 634868, 'N6', 'ls-dr10'), ('c4d_170522_013310', 'g', 650116, 'S3', 'ls-dr10'),
          ('c4d_180214_080406', 'r', 721226, 'S4', 'ls-dr10'), ('c4d_180314_062626', 'r', 730194, 'S14', 'ls-dr10'),
          ('c4d_180314_062753', 'g', 730195, 'S14', 'ls-dr10'), ('c4d_210220_090216', 'i', 966793, 'N21', 'ls-dr10'),
          ('c4d_210601_010217', 'i', 1003721, 'N18', 'ls-dr10'), ('c4d_210601_010557', 'i', 1003722, 'S3', 'ls-dr10'),
          ('(2024-04-01, name not in header)', 'i', 1285454, 'N21', 'ls-dr11')]

def get(url, params=None, timeout=180, tries=4):
    err = None
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=timeout)
            if r.status_code == 200: return r
            err = r.status_code
        except Exception as e: err = e
        time.sleep(4 * (k + 1))
    raise RuntimeError(f'{url} failed: {err}')

def ccd_file(expnum, ccd, layer='ls-dr10'):
    f = D + f'decam-{expnum}-{ccd}.fits'
    if not os.path.exists(f):
        b = get(f'https://www.legacysurvey.org/viewer/image-data/{layer}/decam-{expnum}-{ccd}').content
        if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
        open(f + '.part', 'wb').write(b); os.rename(f + '.part', f)
    return f

def tap_csv(url, query, cache, tries=3):
    f = D + cache
    if not os.path.exists(f):
        err = None
        for k in range(tries):
            try:
                r = requests.post(url, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=query), headers=UA, timeout=180)
                if r.status_code == 200 and len(r.text) > 20: open(f, 'w').write(r.text); break
                err = r.status_code
            except Exception as e: err = e
            time.sleep(10 * (k + 1))
        else: raise RuntimeError(f'TAP failed {err}')
    return np.genfromtxt(f, delimiter=',', names=True, dtype=None, encoding='utf-8')

GAIA_SOURCE = {}
def gaia(ra, dec, rad, tag):
    """Gaia DR3 gaia_source (epoch 2016.0). First the ESA archive; if it does not answer (it gave 503 at times),
    the copy of the same table at NOIRLab Data Lab (gaia_dr3.gaia_source). VizieR was unavailable during this work."""
    cols = "source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,phot_g_mean_mag,bp_rp,ruwe,astrometric_params_solved"
    fd = D + f'gaiadl_{tag}.csv'
    if not os.path.exists(fd):
        try:
            q = f"SELECT {cols} FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.5f},{dec:.5f},{rad:.4f}))"
            t = tap_csv('https://gea.esac.esa.int/tap-server/tap/sync', q, f'gaia_{tag}.csv'); GAIA_SOURCE[tag] = 'gea.esac.esa.int TAP, gaiadr3.gaia_source'; return t
        except RuntimeError as e:
            print('ESA Gaia archive did not answer (%s); using the Data Lab copy of Gaia DR3' % e, flush=True)
    q = f"SELECT {cols} FROM gaia_dr3.gaia_source WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra:.5f},{dec:.5f},{rad:.4f})"
    t = tap_csv('https://datalab.noirlab.edu/tap/sync', q, f'gaiadl_{tag}.csv'); GAIA_SOURCE[tag] = 'datalab.noirlab.edu TAP, gaia_dr3.gaia_source (copy of Gaia DR3)'
    return t

def lsdr10(ra, dec, rad, tag):
    """Legacy Surveys DR10 tractor catalogue, point sources (type PSF), DECam g r i z AB magnitudes, from NOIRLab Data Lab TAP.
    (VizieR, for PS1, answered "Page unavailable" at the time of this work, so PS1 was not used.)"""
    q = ("SELECT ra,dec,mag_g,mag_r,mag_i,mag_z FROM ls_dr10.tractor "
         f"WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra:.5f},{dec:.5f},{rad:.4f}) AND type='PSF'")
    return tap_csv('https://datalab.noirlab.edu/tap/sync', q, f'ls10_{tag}.csv')

if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for f in ex.map(lambda t: ccd_file(t[2], t[3], t[4]), IMAGES): print(f, os.path.getsize(f), flush=True)
