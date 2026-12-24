"""Reviewer: fetch every DECam CCD the Legacy viewer lists at a place, keep a cutout (image, dq, header)."""
import sys,re,io,gzip,time,pickle,requests,numpy as np
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
import warnings; warnings.filterwarnings('ignore')
O=Path('/home/user/data/fu/review_s7/dl'); UA={'User-Agent':'python-requests'}; H=260
def get(u,params=None,tries=4):
    for i in range(tries):
        try:
            r=requests.get(u,params=params,headers=UA,timeout=(10,120))
            if r.status_code==200: return r
            err=r.status_code
        except requests.RequestException as e: err=type(e).__name__
        time.sleep(2*(i+1))
    raise RuntimeError(f'{u} {err}')
def lst(ra,de,lay):
    t=get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer=lay)).text
    return re.findall(r'/viewer/ccd/%s/(decam-\d+-\w+)\.xhtml.*?decam (\w+) \d+.*?([\d.]+) sec.*?(c4d_\d{6}_\d{6}).*?MJD ([\d.]+)'%lay,t,re.S)
def one(a):
    tag,ra,de,lay,(ccd,band,expt,c4d,mjd)=a; fn=O/f'{tag}__{lay}__{ccd}.pkl'
    if fn.exists(): return fn.name,'have'
    try:
        b=get(f'https://www.legacysurvey.org/viewer/image-data/{lay}/{ccd}').content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
        f=fits.open(io.BytesIO(b)); h0=f[0].header; q=f[1]; w=WCS(q.header); x,y=[int(round(float(v))) for v in w.all_world2pix(ra,de,0)]
        d=q.data; ny,nx=d.shape; y0,x0=max(0,y-H),max(0,x-H); im=np.array(d[y0:y+H+1,x0:x+H+1],'f4')
        b2=get(f'https://www.legacysurvey.org/viewer/dq-data/{lay}/{ccd}').content; b2=gzip.decompress(b2) if b2[:2]==b'\x1f\x8b' else b2
        g=fits.open(io.BytesIO(b2)); dq=np.array(g[-1].data[y0:y+H+1,x0:x+H+1])
        pickle.dump(dict(tag=tag,ra=ra,de=de,lay=lay,ccd=ccd,band=band,expt=float(expt),c4d=c4d,mjd=float(mjd),im=im,dq=dq,x0=x0,y0=y0,xy=(x,y),shape=(ny,nx),hdr=q.header.tostring(),hdr0=h0.tostring()),open(fn,'wb'))
        return fn.name,'ok %s %s %s xy %d %d'%(band,c4d,expt,x,y)
    except Exception as e: return fn.name,'FAILED '+str(e)[:100]
if __name__=='__main__':
    J=[]
    for l in open(sys.argv[1]):
        if not l.strip() or l[0]=='#': continue
        tag,ra,de,lay=l.split(); ra,de=float(ra),float(de); L=lst(ra,de,lay); print(tag,lay,'exposures listed',len(L),[(q[3],q[1]) for q in L],flush=True); J+=[(tag,ra,de,lay,q) for q in L]
    with ThreadPoolExecutor(3) as p:
        for r in p.map(one,J): print(time.strftime('%H:%M:%S'),*r,flush=True)
