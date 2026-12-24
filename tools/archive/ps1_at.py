"""Pan-STARRS stack sources near one place: python ps1_at.py RA DEC RADIUS_ARCSEC (MAST catalogue of the stacks and the mean table, list only)"""
import sys, requests; ra, de, r = map(float, sys.argv[1:4])
for t in ('mean', 'stack'):
    c = dict(mean='objID,raMean,decMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag', stack='objID,raStack,decStack,gPSFMag,rPSFMag,iPSFMag,zPSFMag,nDetections')[t]
    z = requests.get(f'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/{t}.csv', params=dict(ra=ra, dec=de, radius=r / 3600, columns='[' + c + ']'), timeout=60); print(t, z.status_code); print(z.text[:1500])
