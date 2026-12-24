# downloads whole PS1 warps and their masks, keeps a 2400 x 2400 px (10') cut around the predicted place, deletes the rest. No measurement here.
import json,requests,time,os,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS
E=[e for e in json.load(open('/home/user/tess-moving-objects/results/archive/peak3/places.json')) if e['camera']=='PS1']
W={d['shortname']:d for d in json.load(open('ps1_hits.json'))}
def g(a):
    e,ty=a; base=e['image'].replace('.fits',''); fn=f'ps1w/{base}{"."+ty if ty else ""}.cut.fits'
    if os.path.exists(fn): return 1
    u='https://ps1images.stsci.edu'+W[e['image']]['filename'].replace('.fits',f'.{ty}.fits' if ty else '.fits'); tmp=fn+'.tmp'; err=None
    for k in range(4):
        try:
            r=requests.get(u,headers={'User-Agent':'generic-client/1.0'},timeout=(15,240))
            if r.status_code!=200: err=r.status_code; time.sleep(3); continue
            open(tmp,'wb').write(r.content); H=fits.open(tmp); k_=1 if H[0].header.get('NAXIS',0)==0 else 0; h=H[k_].header; w=WCS(h); x,y=w.all_world2pix(e['ra'],e['dec'],0); x0,y0=max(0,int(x)-1200),max(0,int(y)-1200)
            c=H[k_].data[y0:y0+2400,x0:x0+2400]; h=h.copy(); h['CRPIX1']-=x0; h['CRPIX2']-=y0; h['CUTX0'],h['CUTY0']=x0,y0; fits.PrimaryHDU(np.asarray(c,dtype=np.float32 if not ty else np.int32),h).writeto(fn,overwrite=True); H.close(); os.remove(tmp); return 1
        except Exception as x: err=type(x).__name__+str(x)[:80]
        time.sleep(3)
    print(fn,err,flush=True); return 0
if __name__=='__main__':
    E.sort(key=lambda e:-e['sn_expected']); J=[(e,t) for e in E for t in ('','mask')]; n=0; t0=time.time()
    with ThreadPoolExecutor(4) as ex:
        for i,r in enumerate(ex.map(g,J)):
            n+=r
            if i%10==9: print(i+1,n,len(J),round(time.time()-t0),flush=True)
    print('done',n,len(J))
