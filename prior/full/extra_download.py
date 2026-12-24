from pathlib import Path
import sys,requests,zipfile,json,io
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
out=Path('extra');out.mkdir(exist_ok=True)
def get(r):
 p=out/(r['x']+'_'+r['y']+'.npz')
 if p.exists():return
 ra,dec=map(float,(r['ra'],r['dec']))
 sec=r['sec']
 url=f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra:.6f}&dec={dec:.6f}&x=58&y=58&sector={sec}'
 try:
  result=requests.get(url,timeout=(15,170))
  result.raise_for_status()
  with zipfile.ZipFile(io.BytesIO(result.content)) as Z:
   name=next(n for n in Z.namelist() if f's00{sec}-1-2_' in n)
   with fits.open(io.BytesIO(Z.read(name))) as h:
    a=h[1].data
    w=WCS(h[2].header).celestial
    x,y=w.all_world2pix([[ra,dec]],0)[0]
    assert abs(x-29)<3 and abs(y-29)<3
    np.savez(p,time=a['TIME'],quality=a['QUALITY'],flux=a['FLUX'],center=[x,y],url=url)
    print(p,len(a),flush=True)
 except Exception as e:print('error',p,repr(e),flush=True)
if __name__=='__main__':
 todo=[dict(r,sec=s) for s in [19,23] for r in json.load(open(f's{s}/morph.json')) if r['quarters']==4 and r['both']]
 todo.sort(key=lambda r:r['mode'],reverse=True)
 get(todo[0])
 if not list(out.glob('*.npz')):raise SystemExit(1)
 with ThreadPoolExecutor(3) as pool:list(pool.map(get,todo[1:]))

