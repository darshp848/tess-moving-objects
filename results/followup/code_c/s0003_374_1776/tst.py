import orb,sys,re,json,os,gzip,numpy as np,archives as A,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter,maximum_filter
from scipy.optimize import least_squares; from concurrent.futures import ThreadPoolExecutor
S=orb.W
def ccd(c):
    f=S+f'ccd/{c}.fits'
    if not os.path.exists(f):
        b=A.get(f'https://www.legacysurvey.org/viewer/image-data/ls-dr10/{c}',timeout=120).content; b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
        open(f+'.t','wb').write(b); os.rename(f+'.t',f)
    h=fits.open(f)[-1]; return np.array(h.data,'f4'),WCS(h.header)
def lst(ra,de):
    t=A.get('https://www.legacysurvey.org/viewer/exposures/',dict(ra=f'{ra:.5f}',dec=f'{de:.5f}',layer='ls-dr10')).text
    out=[]
    for m in re.finditer(r'CCD\s*<a[^>]*?/viewer/ccd/ls-dr10/(decam-\d+-\w+)\.xhtml.*?observed',t,re.S):
        k=re.search(r'c4d_\d{6}_\d{6}',m.group(0)); b=re.search(r'decam\s+(\w)\s+\d+',re.sub('<[^>]*>',' ',m.group(0)));
        if k: out.append((m.group(1),k.group(0),b.group(1) if b else '?'))
    return sorted(set(out))
def bgsub(a,n=128):
    bad=~np.isfinite(a)|(a==0); a=np.where(bad,np.nan,a); b=np.zeros_like(a)
    for y in range(0,a.shape[0],n):
        for x in range(0,a.shape[1],n):
            q=a[y:y+n,x:x+n]; b[y:y+n,x:x+n]=np.nanmedian(q) if np.isfinite(q).any() else 0
    return np.where(bad,0,a-b),bad
_m={}
def snmap(c):
    if c not in _m:
        if len(_m)>5: _m.clip if 0 else _m.pop(next(iter(_m)))
        a,w=ccd(c); a,bad=bgsub(a); G=gaussian_filter(a,1.7); sd=1.48*np.median(abs(G[~bad])); G[bad]=0; _m[c]=((G/sd).astype('f4'),w,a.astype('f4'),bad,sd)
    return _m[c]
def fitpsf(a,x,y,n=10,sx=None):
    X,Y=int(round(x)),int(round(y)); s=a[Y-n:Y+n+1,X-n:X+n+1].astype(float) if min(X,Y)>=n else np.zeros(0)
    if s.shape!=(2*n+1,2*n+1): return None
    yy,xx=np.mgrid[-n:n+1,-n:n+1]; e=1.48*np.median(abs(s-np.median(s)))
    if e==0: return None
    m=lambda p:p[0]*(1+((xx-p[1])**2+(yy-p[2])**2)/p[3]**2/3)**-3+p[4]
    q=[max(s[n-1:n+2,n-1:n+2].max()-np.median(s),e),x-X,y-Y,2.2,np.median(s)]
    r=least_squares(lambda p:((m(p)-s)/np.sqrt(e**2+np.maximum(s-np.median(s),0)*.25)).ravel(),q,x_scale=np.maximum(np.abs(q),.3),loss='soft_l1')
    return X+r.x[1],Y+r.x[2],abs(r.x[3]),r.x[0],np.sqrt(np.diag(np.linalg.pinv(r.jac.T@r.jac)))
