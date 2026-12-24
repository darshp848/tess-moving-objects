"""Gaia DR3 and Pan-STARRS DR2 mean catalogs for a field. usage: cats.py NAME RA DEC RADIUS_DEG"""
import sys, requests
n, ra, dec, r = sys.argv[1], *map(float, sys.argv[2:5]); W = '/tmp/w/m/cat/'
q = f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,pmra_error,pmdec_error,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra:.4f},{dec:.4f},{r}))"
t = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, MAXREC=200000), timeout=90); open(W + f'gaia_{n}.csv', 'wb').write(t.content); print('gaia', t.status_code, t.text.count('\n'))
c = 'raMean,decMean,nDetections,qualityFlag,' + ','.join(f'{x}MeanPSFMag,{x}MeanPSFMagErr,{x}MeanPSFMagNpt,{x}MeanKronMag' for x in 'griz')
t = requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', params={'ra': ra, 'dec': dec, 'radius': r, 'nDetections.gte': 8, 'rMeanPSFMag.lt': 21, 'rMeanPSFMag.gt': 14, 'pagesize': 20000, 'columns': '[' + c + ']'}, timeout=90); open(W + f'ps1_{n}.csv', 'wb').write(t.content); print('ps1', t.status_code, t.text.count('\n'))
