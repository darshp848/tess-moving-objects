import io,json,re,sys,hashlib,time,threading,requests,warnings
import numpy as np
from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
warnings.filterwarnings('ignore')
tls=threading.local()
def inventory(sec):
 return sorted(set(re.findall(r'tess\d+-s%04d-1-2-\d+-s_ffic.fits'%sec,Path(f'acquire/s{sec}-mast.sh').read_text())))
def grab(item):
 sec,name=item
 dest=Path(f'acquire/s{sec}');dest.mkdir(exist_ok=True)
 meta=dest/(name+'.json')
 if meta.exists():return json.loads(meta.read_text())
 url=f'https://stpubdata.s3.amazonaws.com/tess/public/ffi/s{sec:04}/{name[4:8]}/{name[8:11]}/1-2/{name}'
 if not hasattr(tls,'s'):tls.s=requests.Session()
 for trial in range(3):
  try:
   res=tls.s.get(url,headers={'Range':'bytes=0-17999999'},timeout=(10,55));res.raise_for_status()
   raw=res.content
   with fits.open(io.BytesIO(raw),lazy_load_hdus=True) as hd:
    a=hd[1].header
    assert (a['CAMERA'],a['CCD'],a['SCCSA'],a['SCCED'],a['SCIROWS'],a['SCIROWE'])==(1,2,45,2092,1,2048)
    assert hd[1].fileinfo()['datLoc']+2136*2078*4<=len(raw)
    q=a['DQUALITY']
    info=dict(ffi=name,source=url,btjd=(a['TSTART']+a['TSTOP'])/2,quality=q,hash=hashlib.sha256(raw).hexdigest())
    if q==0:
     w=WCS(a).celestial
     assert w.pixel_n_dim==2
     w.wcs.crpix[0]-=44
     assert np.max(abs(w.all_world2pix(w.all_pix2world([[1024,1024]],0),0)-1024))<.1
     A=hd[1].data[:2048,44:2092].astype('f')
     assert A.shape==(2048,2048) and np.isfinite(A).mean()>.95
     info.update(npy=name+'.npy',wcs_header=w.to_header(relax=True).tostring(sep='\n'),median=float(np.nanmedian(A)))
     np.save(dest/info['npy'],A)
    meta.write_text(json.dumps(info));return info
  except Exception as e:
   if trial==2:print(name,repr(e),flush=True);return {}
   time.sleep(1+trial)
if __name__=='__main__':
 for sec in [23,19]:
  names=inventory(sec)[::6]
  print(sec,len(names),flush=True)
  test=grab((sec,names[len(names)//2]));assert test
  print(test.get('median'),test.get('quality'),flush=True)
  if 'test' in sys.argv:continue
  results=[]
  with ThreadPoolExecutor(7) as pool:
   for i,v in enumerate(pool.map(grab,[(sec,n) for n in names])):
    if v.get('npy'):results.append(v)
    if i%20==0: print(sec,i,len(results),flush=True)
  Path(f'acquire/s{sec}/manifest.json').write_text(json.dumps({'frames':results,'attempted':len(names)}))
  print('finished',sec,len(results),flush=True)

