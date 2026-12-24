# headers only: which CCD of each DECam exposure holds the predicted region
import sys,io,json,re; sys.path[:0]=['/home/user/fu','/home/user/fu/tools/b']
import archives as A, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from concurrent.futures import ThreadPoolExecutor
out={}
for x in json.load(open('ssois.json')):
    if x['archive']!='decam' or abs(x['mjd']-58478)<20: continue
    n=x['image'][:17]; ra,de=x['cra'],x['cde']; s=A.get('https://datalab.noirlab.edu/sia/calibrated_all',dict(POS=f'{ra:.5f},{de:.5f}',SIZE='0.3'),timeout=100).text; refs=sorted(set(re.findall(r'siaRef=(c4d_%s\d{4}_oo[id]_[^&]*)'%n[4:13],s))); ref=[r for r in refs if '_ooi_' in r and abs(int(r[11:17])-int(n[11:17]))<9]; print(n,round(ra,4),round(de,4),refs)
    if not ref: continue
    def g(k):
        try:
            h=next(q for q in fits.open(io.BytesIO(A.get('https://datalab.noirlab.edu/svc/cutout',dict(col='',siaRef=ref[0],extn=k,POS=f'{ra},{de}',SIZE='0.003,0.003'),timeout=60).content)) if q.data is not None).header; w=WCS(h); u,v=map(float,w.all_world2pix(ra,de,0)); return k,round(u),round(v),h.get('CRPIX1'),h['NAXIS1'],h['NAXIS2'],h.get('MJD-OBS'),h.get('EXPTIME'),h.get('MAGZERO'),h.get('FWHM')
        except Exception as e: return k,None,str(e)[:50]
    with ThreadPoolExecutor(6) as p: R=list(p.map(g,range(1,62)))
    hit=[r for r in R if r[1] is not None and -400<r[1]<2446 and -400<r[2]<4494]; print('   ',hit,'failed',sum(r[1] is None for r in R),flush=True); out[n]=dict(ref=ref[0],hit=hit,ra=ra,de=de); json.dump(out,open('sia2.json','w'))
