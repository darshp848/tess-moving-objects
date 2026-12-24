"""DECam cutouts from the open NOIRLab Data Lab cutout service. Finds the CCD that holds a place, then loads image, mask and weight."""
import sys,io,numpy as np,time
from pathlib import Path
sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import archives as A; from astropy.io import fits; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor; import warnings; warnings.filterwarnings('ignore')
O=Path('/home/user/data/fu/s0007_1_3_slow_1666_1976/dec'); U='https://datalab.noirlab.edu/svc/cutout'
def cut(ref,ext,ra,de,size,tries=3):
    b=A.get(U,dict(col='',siaRef=ref+'.fits.fz',extn=ext,POS=f'{ra:.5f},{de:.5f}',SIZE=f'{size},{size}'),timeout=90,tries=tries).content; f=fits.open(io.BytesIO(b)); return next(q for q in f if q.data is not None)
def find(ref,ra,de):
    """Extension whose CCD (2046 x 4094) holds the place, from the WCS of tiny cutouts."""
    def one(x):
        try: h=cut(ref,x,ra,de,.002,2).header
        except Exception as e: return x,None
        # position in the full CCD: the cutout header keeps LTV or shifted CRPIX, so use the size of the overlap
        return x,(h['NAXIS1'],h['NAXIS2'],h.get('EXTNAME'),h.get('CCDNUM'))
    with ThreadPoolExecutor(4) as p: return list(p.map(one,range(1,62)))
if __name__=='__main__':
    for ref,ra,de in (('c4d_190127_042247_ooi_i_vx',120.66728,2.81379),('c4d_190128_050202_ooi_i_v1',120.64521,2.81851)):
        r=find(ref,ra,de); print(ref,[q for q in r if q[1] and q[1][0]>8 and q[1][1]>8],'no answer',[q[0] for q in r if q[1] is None])
