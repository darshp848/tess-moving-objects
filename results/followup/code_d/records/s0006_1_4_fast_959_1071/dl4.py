# headers only: which CCD holds the predicted region?
import sys,io; sys.path[:0]=['/home/user/fu/tools/b']
import archives as A, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
def hdr(a):
    ref,x,ra,de=a
    try:
        f=fits.open(io.BytesIO(A.get('https://datalab.noirlab.edu/svc/cutout',dict(col='',siaRef=ref,extn=x,POS=f'{ra},{de}',SIZE='0.003,0.003'),timeout=90).content)); h=next(q for q in f if q.data is not None).header; w=WCS(h); return x,h.get('CCDNUM'),h.get('DETPOS'),h['NAXIS1'],h['NAXIS2'],h.get('CRPIX1'),h.get('CRPIX2'),h.get('DETSEC'),h.get('LTV1'),[round(float(v),4) for v in w.pixel_to_world_values(0,0)],h.get('EXPTIME'),h.get('MAGZERO')
    except Exception as e: return x,type(e).__name__,str(e)[:60]
for ref,ra,de in (('c4d_190111_024313_ooi_VR_v1.fits.fz',86.01249,11.59571),):
    with ThreadPoolExecutor(6) as p:
        for r in p.map(hdr,[(ref,x,ra,de) for x in range(1,62)]): print(r)
