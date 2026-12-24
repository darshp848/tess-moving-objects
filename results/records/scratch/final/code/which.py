import json,glob,gzip,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
J=json.load(open('/home/user/tess-moving-objects/results/followup/peak3_astrometry_v2.json'))['observations']
import re
X={'170316':630796,'170329_051349':634867,'170329_051504':634868,'170522':650116,'180214':721226,'180314_062626':730194,'180314_062753':730195,'210220':966793,'210601_010217':1003721,'210601_010557':1003722,'240401':1285454}
for o in J:
    if o['obscode']!='W84': continue
    e=[v for k,v in X.items() if k in o['image']][0]
    for f in sorted(glob.glob(f'/home/user/review2/dl/decam-{e}-*.fits')):
        op=gzip.open(f) if open(f,'rb').read(2)==b'\x1f\x8b' else f; h=fits.open(op); w=WCS(h[1].header); x,y=w.all_world2pix(o['ra_deg'],o['dec_deg'],0,quiet=True)
        print(o['image'],f[-20:],'x %.1f y %.1f'%(x,y),h[1].data.shape,h[1].header['CCDNUM'],h[1].header.get('FWHM'), 'sat',h[1].header.get('SATURATE'),h[0].header.get('SATURATE'),'bunit',h[0].header.get('BUNIT'),h[1].header.get('BUNIT'))
