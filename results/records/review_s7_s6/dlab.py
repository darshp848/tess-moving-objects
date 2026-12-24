"""DECam cutouts from the NOIRLab Data Lab cutout service (public, no login). python dlab.py TAG ref1,ra,dec ref2,ra,dec"""
import numpy as np, sys, io, os, time, json, requests, warnings
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
U='https://datalab.noirlab.edu/svc/cutout'; UA={'User-Agent':'research-script/1.0'}; os.makedirs('dl',exist_ok=True)
def cut(ref,ext,ra,de,size,tries=3):
    for k in range(tries):
        try:
            r=requests.get(U,params=dict(col='',siaRef=ref+'.fits.fz',extn=ext,POS='%.6f,%.6f'%(ra,de),SIZE='%s,%s'%(size,size)),headers=UA,timeout=90)
            if r.status_code==200 and r.content[:6]==b'SIMPLE':
                f=fits.open(io.BytesIO(r.content)); return next(q for q in f if q.data is not None),r.content
        except Exception: pass
        time.sleep(1+2*k)
    return None,None
ORDER=[21,25,20,22,15,16,14,26,27,9,10,11,19,23,24,28,29,30,31,32,33]+[x for x in range(1,62) if x not in (21,25,20,22,15,16,14,26,27,9,10,11,19,23,24,28,29,30,31,32,33)]
def find(ref,ra,de,first=None):
    """the service returns the whole CCD of the extension asked for; try extensions one at a time until the WCS holds the place"""
    tried=0
    for x in ([first] if first else [])+ORDER:
        h,_=cut(ref,x,ra,de,0.002,2); tried+=1
        if h is None: continue
        px=WCS(h.header).all_world2pix(ra,de,0)
        if 0<px[0]<h.header['NAXIS1'] and 0<px[1]<h.header['NAXIS2']: return [x],[tried]
        # use the offset to jump: CCDs are 2046 x 4094 px; no map of the mosaic here, so go on in order
    return [],[tried]
def get(ref,ra,de,size=0.07):
    out={}
    for kind in ('ooi','ood'):
        rf=ref.replace('_ooi_','_%s_'%kind); f='dl/%s_%.4f.fits'%(rf,ra)
        if not os.path.exists(f):
            if kind=='ooi':
                ex,na=find(rf,ra,de); print(rf,'extensions holding the place',ex,'no answer',len(na),flush=True)
                if not ex: return None
                out['ext']=ex[0]; json.dump(ex,open('dl/%s_%.4f.ext'%(ref,ra),'w'))
            ext=json.load(open('dl/%s_%.4f.ext'%(ref,ra)))[0]
            h,b=cut(rf,ext,ra,de,size)
            if b is None: print('no',kind); continue
            open(f,'wb').write(b)
        h=[q for q in fits.open(f) if q.data is not None][0]; out[kind]=(np.array(h.data,float),h.header)
    return out
if __name__=='__main__':
    for a in sys.argv[2:]:
        ref,ra,de=a.split(','); o=get(ref,float(ra),float(de))
        if o and 'ooi' in o:
            d,h=o['ooi']; print(ref,d.shape,{k:h.get(k) for k in ('FWHM','MAGZERO','EXPTIME','MJD-OBS','FILTER','CCDNUM','EXTNAME','DETPOS','GAINA','SKYBRITE','BUNIT')},'mask' if 'ood' in o else 'no mask')
