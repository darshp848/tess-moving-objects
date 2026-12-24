"""Fetch the single-CCD calibrated images (real CCD pixels, community-pipeline InstCal, served by the
Legacy Surveys viewer) and Gaia DR3 / PS1 catalogues. At most 4 requests at once, generic client name."""
import os, gzip, time, io, requests, numpy as np
D = '/home/user/work-r/s13/dl/'
UA = {'User-Agent': 'astro-research-client/1.0'}
# exposure name, filter, expnum, CCD, viewer layer  (from find_exposures.py listing; 2024 one from the DR11 CCD overlay list)
# object, exposure name, filter, expnum, CCD, viewer layer, rounded RA, Dec (rules.txt; CCDs from find_exposures.py)
IMAGES = [('p1', 'c4d_180713_035806', 'g', 754681, 'N3', 'ls-dr10', 290.0111, -38.8294), ('p1', 'c4d_180713_041303', 'r', 754688, 'N3', 'ls-dr10', 290.0111, -38.8294),
          ('p1', 'c4d_190606_084903', 'g', 862704, 'S6', 'ls-dr11', 293.8161, -38.5939), ('p1', 'c4d_191005_015224', 'i', 900668, 'N23', 'ls-dr10', 291.3033, -38.6600),
          ('p1', 'c4d_221009_024630', 'z', 1139789, 'S22', 'ls-dr11', 299.4028, -38.4072),
          ('p2', 'c4d_190517_073453', 'z', 859067, 'S24', 'ls-dr10', 293.5044, -38.9450), ('p2', 'c4d_190606_084903', 'g', 862704, 'N16', 'ls-dr11', 293.1033, -39.1300),
          ('p2', 'c4d_190623_085732', 'z', 865583, 'S19', 'ls-dr10', 292.6233, -39.2617), ('p2', 'c4d_190820_033640', 'z', 888472, 'N1', 'ls-dr10', 290.8206, -39.3661),
          ('p2', 'c4d_191005_013804', 'i', 900661, 'N7', 'ls-dr10', 290.2956, -39.0428), ('p2', 'c4d_210921_023423', 'z', 1035464, 'S29', 'ls-dr11', 296.3078, -38.3311),
          ('p2', 'c4d_221009_024232', 'z', 1139787, 'N18', 'ls-dr11', 299.1206, -37.6594), ('p2', 'c4d_240627_082800', 'z', 1306333, 'N31', 'ls-dr11', 307.1178, -36.3711),
          # extra test (rules.txt, second addendum): search centre = my own orbit's prediction, not a rounded place of G
          ('p1x', 'c4d_230617_064551', 'r', 1215273, 'S5', 'ls-dr11', 304.48344, -38.04520)]
# not reachable: p1 c4d_190808_010736 i (not in the ls-dr10 or ls-dr11 listing at the rounded place)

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
        for f in ex.map(lambda t: ccd_file(t[3], t[4], t[5]), IMAGES): print(f, os.path.getsize(f), flush=True)
