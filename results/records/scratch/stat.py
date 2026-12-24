S='/tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/'
import sys,json,re,io,gzip,numpy as np; sys.path.insert(0,S+'tools/b'); import archives as A
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter; import warnings; warnings.filterwarnings('ignore')
from concurrent.futures import ThreadPoolExecutor
P=dict(jun=(198.80092,22.69745),febA=(200.53780,22.16714),febB=(200.53772,22.16663))
def job(a):
    nm,ra,de,ccd,ref=a
    try:
        b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{ccd}',timeout=90).content; h=fits.open(io.BytesIO(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b))[-1]; w=WCS(h.header); x,y=map(float,w.all_world2pix(ra,de,0)); a_=h.data; n=60; x0,y0=int(round(x)),int(round(y))
        if not(n<x0<a_.shape[1]-n and n<y0<a_.shape[0]-n): return nm,ref,ccd,'edge'
        s=np.nan_to_num(a_[y0-n:y0+n+1,x0-n:x0+n+1].astype(float)); s-=np.median(s); G=gaussian_filter(s,1.7); sd=1.48*np.median(abs(G-np.median(G))); q=G[n-2:n+3,n-2:n+3]; return nm,ref,ccd,'S/N at place %.1f, best within 2 px %.1f'%(G[n,n]/sd,q.max()/sd),s[n-12:n+13,n-12:n+13]/(1.48*np.median(abs(s)))
    except Exception as e: return nm,ref,ccd,type(e).__name__+str(e)[:60]
J=[]
for nm,(ra,de) in P.items():
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
    J+=[(nm,ra,de,c,r) for c,r in re.findall(r'/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?(c4d_\d{6}_\d{6})',t)]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(job,J))
for r in R: print(*r[:4])
np.save(S+'stamps.npy',np.array([r[4] for r in R if len(r)>4])); json.dump([r[:2] for r in R if len(r)>4],open(S+'stamps.json','w'))
