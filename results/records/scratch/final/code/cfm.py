import numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
h=fits.open('../cfht/3029596o.fits')
for q in h[1:]:
    a=q.data.astype(float); w=WCS(q.header); x,y=w.all_world2pix(202.6540636,20.32034383,0); print(q.name,a.shape,'x %.1f y %.1f'%(x,y),'median',np.median(a),'sd',1.48*np.median(abs(a-np.median(a))),a.min(),a.max(),q.header.get('OBSTYPE'),q.header.get('SUNELEV'),q.header.get('CMMTOBS'))
