"""Full CCD cutouts from Data Lab. Finds the CCD from tiny cutouts."""
from common import *; from astropy.io import fits
O=D+'dec/'; os.makedirs(O,exist_ok=True); U='https://datalab.noirlab.edu/svc/cutout'
def cut(ref,ext,ra,de,size,tries=3):
    b=A.get(U,dict(col='',siaRef=ref+'.fits.fz',extn=ext,POS=f'{ra:.5f},{de:.5f}',SIZE=f'{size},{size}'),timeout=100,tries=tries).content; h=fits.open(io.BytesIO(b)); return next(q for q in h if q.data is not None and q.data.ndim==2),b
def find(ref,ra,de):
    def one(x):
        try: h=cut(ref,x,ra,de,.004,2)[0].header; return x,h['NAXIS1'],h['NAXIS2'],h.get('EXTNAME')
        except Exception as e: return x,None,str(e)[:80]
    with ThreadPoolExecutor(4) as p: r=list(p.map(one,range(1,62)))
    return [q for q in r if q[1] and q[1]>8 and q[2]>8],[q for q in r if not q[1]]
def fetch(ref,ext,ra,de,size=.28):
    for k in 'idw':
        n=re.sub(r'_oo[idw]_',f'_oo{k}_',ref); fn=O+f'{ref[:17]}_{k}_{ext}.fits'
        if os.path.exists(fn): continue
        try: q,b=cut(n,ext,ra,de,size); open(fn,'wb').write(b); print(fn,q.data.shape,q.header.get('MAGZERO'),q.header.get('FWHM'),q.header.get('SEEING'),q.header.get('EXPTIME'),flush=True)
        except Exception as e: print('fail',n,ext,str(e)[:150],flush=True)
if __name__=='__main__':
    for ref,ra,de in [('c4d_190427_053458_ooi_r_v1',229.29686,-40.95992),('c4d_190427_073504_ooi_z_v1',229.29421,-40.95983),('c4d_190605_054530_ooi_g_v1',228.06,-40.76218),('c4d_190605_060128_ooi_g_v1',228.05968,-40.76208)]:
        g,b=find(ref,ra,de); print(ref,g,'no answer',len(b),b[:1],flush=True)
        for q in g: fetch(ref,q[0],ra,de)
