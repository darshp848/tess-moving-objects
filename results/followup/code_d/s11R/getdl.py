"""Full DECam CCDs (image, mask) at the predicted places from the open Data Lab cutout service. Header facts only."""
import sys,io; sys.path[:0]=['/home/user/tess-moving-objects/tools/b']
import archives as A; from pathlib import Path; from astropy.io import fits; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor
import warnings; warnings.filterwarnings('ignore')
D=Path('/home/user/data/fu/s0011_1_2_fast_224_1538/dec'); U='https://datalab.noirlab.edu/svc/cutout'
def cut(ref,ext,ra,de,size=.002,tries=3):
    b=A.get(U,dict(col='',siaRef=ref+'.fits.fz',extn=ext,POS=f'{ra:.5f},{de:.5f}',SIZE=f'{size},{size}'),timeout=120,tries=tries).content; return next(q for q in fits.open(io.BytesIO(b)) if q.data is not None)
def one(a):
    ref,e,ra,de=a
    try: q=cut(ref,e,ra,de,tries=2)
    except Exception as x: return e,str(x)[:60]
    X,Y=map(float,WCS(q.header).all_world2pix(ra,de,0)); return e,(q.data.shape,round(X),round(Y),q.header.get('EXTNAME'))
if __name__=='__main__':
    ref,ra,de=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); exts=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(1,62)
    with ThreadPoolExecutor(4) as p: R=list(p.map(one,[(ref,e,ra,de) for e in exts]))
    on=[r for r in R if isinstance(r[1],tuple) and -5<r[1][1]<2051 and -5<r[1][2]<4100]; print(ref,'answers',sum(isinstance(r[1],tuple) for r in R),'errors',{str(r[1]) for r in R if isinstance(r[1],str)},'on',on,flush=True)
    for e,_ in on:
        for t in ('_ooi_','_ood_'): q=cut(ref.replace('_ooi_',t),e,ra,de); fits.PrimaryHDU(q.data,q.header).writeto(D/f"{ref[:17]}{t}{e}.fits",overwrite=True)
        q=fits.open(D/f'{ref[:17]}_ooi_{e}.fits')[0]; print('  ',q.data.shape,{k:q.header.get(k) for k in('EXTNAME','MAGZERO','FWHM','EXPTIME','FILTER','MJD-OBS','SKYNOISE','PROPID')},flush=True)
