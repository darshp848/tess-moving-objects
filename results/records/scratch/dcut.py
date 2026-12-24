S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,re,numpy as np; sys.path.insert(0,S+'tools/b'); import archives as A
from astropy.io import fits
s=lambda ra,de: A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
for x in json.load(open(S+'dec3.json')):
    t=s(x['ra'],x['dec']); L=re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t); print(x['image'],'legacy exposures at the place',len(L),sorted({l[1] for l in L})[:30],flush=True)
    try: a,w,zp=A.cut_decam(x,120); np.save(S+'dec_'+x['image'][:17],a); print('got',a.shape,w.wcs.crval,zp)
    except Exception as e: print('  ',type(e).__name__,str(e)[:150])
