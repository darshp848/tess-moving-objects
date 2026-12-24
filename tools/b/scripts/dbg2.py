import sys; sys.path.insert(0,'tools/b')
import ztf_stack as Z, archives as A, numpy as np, io, re
from astropy.io import fits
rows=[x for x in A.exposures_known('2013 TC146',58700,58720) if x['archive']=='ztf']
for x in rows:
    m=re.match(r'(ztf_(\d{4})(\d{4})(\d{6})_.*)_sciimg',x['image']); b='https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s'%(m[2],m[3],m[4],m[1])
    h=[q for q in fits.open(io.BytesIO(A.get(b+'_scimrefdiffimg.fits.fz',dict(center=f"{x['ra']:.5f},{x['dec']:.5f}",size='300arcsec',gzip='false'),timeout=9,tries=6).content)) if q.data is not None][0]
    d=h.data; g=d[np.isfinite(d)]; print(m[1][4:18],x['filt'],h.header['MAGZP'],round(float(1.48*np.median(abs(g-np.median(g)))),3),round(float(g.std()),2),round(len(g)/d.size,2),h.header.get('INFOBITS'),h.header.get('STATUS'),h.header.get('NMATCHES'),round(float((g==np.median(g)).mean()),3))
