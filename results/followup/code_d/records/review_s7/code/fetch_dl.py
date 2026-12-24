"""Reviewer: Data Lab cutout service -> same cutout format as fetch.py.  fetch_dl.py tag ref ext ra dec"""
import sys,io,time,pickle,requests,numpy as np; from astropy.io import fits; from astropy.wcs import WCS
import warnings; warnings.filterwarnings('ignore')
O='/home/user/data/fu/review_s7/dl/'; H=260
def cut(ref,ext,ra,de):
    for i in range(4):
        try:
            r=requests.get('https://datalab.noirlab.edu/svc/cutout',params=dict(col='',siaRef=ref+'.fits.fz',extn=ext,POS=f'{ra:.5f},{de:.5f}',SIZE='0.045,0.045'),headers={'User-Agent':'python-requests'},timeout=(10,150))
            if r.status_code==200: f=fits.open(io.BytesIO(r.content)); return next(q for q in f if q.data is not None)
            err=r.status_code
        except Exception as e: err=type(e).__name__
        time.sleep(3)
    raise RuntimeError(f'{ref} {err}')
a=sys.argv[1:]
for tag,ref,ext,ra,de in zip(a[::5],a[1::5],a[2::5],a[3::5],a[4::5]):
    ra,de=float(ra),float(de)
    try:
        q=cut(ref,ext,ra,de); w=WCS(q.header); x,y=[int(round(float(v))) for v in w.all_world2pix(ra,de,0)]; d=q.data; y0,x0=max(0,y-H),max(0,x-H); im=np.array(d[y0:y+H+1,x0:x+H+1],'f4')
        g=cut(ref.replace('_ooi_','_ood_'),ext,ra,de); dq=np.array(g.data[y0:y+H+1,x0:x+H+1]); h=q.header
        t=h.get('DATE-OBS'); from astropy.time import Time
        pickle.dump(dict(tag=tag,ra=ra,de=de,lay='datalab',ccd=f'{ref}-{ext}',band=str(h.get('FILTER','?')).split()[0],expt=float(h.get('EXPTIME',0)),c4d=ref[:17],mjd=float(h.get('MJD-OBS',0)),im=im,dq=dq,x0=x0,y0=y0,xy=(x,y),shape=d.shape,hdr=h.tostring(),hdr0=h.tostring()),open(O+f'{tag}__datalab__{ref}-{ext}.pkl','wb'))
        print(tag,ref,ext,'ok shape',d.shape,'xy',x,y,{k:h.get(k) for k in ('FWHM','MAGZERO','EXPTIME','MJD-OBS','FILTER')},flush=True)
    except Exception as e: print(tag,ref,ext,'FAILED',str(e)[:150],flush=True)
