"""Whole chips of the two VR nights from the public Data Lab cutout service (extension numbers found by trial): 2015 ooi/ood/oow extension 40 = N10; raw 2016 extension 5 = N2, 45 = N10."""
import requests,sys,io,time,os
from astropy.io import fits; from astropy.wcs import WCS
H={'User-Agent':'python-astro-client/1.0'}; D=os.path.dirname(os.path.abspath(__file__))+'/vr/'; os.makedirs(D,exist_ok=True)
def get(n,suf,e,ra,de,size='0.02,0.02'):
    for k in range(3):
        try:
            r=requests.get('https://datalab.noirlab.edu/svc/cutout',params=dict(col='',siaRef=f'{n}_{suf}.fits.fz',extn=e,POS=f'{ra},{de}',SIZE=size),headers=H,timeout=(20,200))
            if r.status_code==200: return r.content
        except Exception as x: print(repr(x)[:80])
        time.sleep(3+5*k)
import json,warnings; warnings.filterwarnings("ignore")
def chip(n,suf,want,order,ra,de):
    for e in order:
        b=get(n,suf,e,ra,de)
        if b is None: continue
        h=fits.open(io.BytesIO(b)); k=[x for x in h if x.data is not None][0]; nm=k.header.get('EXTNAME'); x,y=WCS(k.header).all_world2pix(ra,de,0,quiet=True); print(n,suf,e,nm,k.data.shape,float(x),float(y),len(h),flush=True)
        if nm.strip()==want: open(D+f'{n}_{suf}_{want}.fits' if k.data.shape[0]>4000 else D+f'{n}_{suf}_{want}_cut.fits','wb').write(b); return e
