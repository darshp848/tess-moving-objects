"""Cut 24 x 24 arcsec frames from public archive images. Same steps for every frame; nothing is masked, smoothed or retouched.
Set SKYDEX_CACHE to a folder for the downloads."""
import os,re,time,gzip,json,threading,requests,numpy as np,warnings
warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
from PIL import Image
D=os.environ.get('SKYDEX_CACHE','cache')+'/'; os.makedirs(D,exist_ok=True)
H={'User-Agent':'python-astro-client/1.0'}; V='https://www.legacysurvey.org/viewer/'; SEM=threading.Semaphore(4)
N=512; WIDTH=24.0; LO,HI=-2.0,8.0     # black/white limits in units of the image's own noise per pixel
RX=re.compile(r'CCD (\S+) (\S+) (\d+) (\w+) , ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\) \(\S*?/([\w.]+?)\.fits\S* \[\d+\]\) \(observed (\S+) @ ([\d:.]+) = MJD ([\d.]+)')
def get(u,p=None,n=4):
    e=None
    for k in range(n):
        try:
            with SEM: r=requests.get(u,params=p,headers=H,timeout=(20,240))
            if r.status_code==200: return r.content
            e=f'HTTP {r.status_code}'
            if r.status_code in (400,404,500): break      # the viewer has no such layer/image here
        except Exception as x: e=repr(x)[:200]
        time.sleep(5+10*k)
    raise RuntimeError(e+' '+u)
def exposures(ra,dec,layers):
    f=D+'list_%.4f_%.4f.json'%(ra,dec)
    if os.path.exists(f): return json.load(open(f))
    L={}
    for lay in layers:
        try: t=get(V+'exposures/',dict(ra='%.6f'%ra,dec='%.6f'%dec,layer=lay)).decode()
        except RuntimeError as e: print('no list',lay,e); continue
        s=re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',t))
        for m in RX.finditer(s):
            g=m.groups(); L.setdefault(g[2],dict(cam=g[0],filt=g[1],expnum=g[2],ccd=g[3],exptime=float(g[4]),x=int(g[5]),y=int(g[6]),file=g[7],start=g[8]+'T'+g[9],mjd=float(g[10]),lay=lay,id=f'{g[0]}-{g[2]}-{g[3]}'))
    L=list(L.values()); json.dump(L,open(f,'w')); return L
def load(lay,i):
    f=D+i+'.fits'
    if not os.path.exists(f):
        b=get(V+f'image-data/{lay}/{i}'); b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b
        open(f+'.t','wb').write(b); os.replace(f+'.t',f)
    for h in fits.open(f):
        if h.data is not None and h.data.ndim==2: return h.data.astype(float),h.header,WCS(h.header)
def grid(ra,dec,n=N,width=WIDTH):
    """sky coordinates of the pixel centres: North up, East left (tangent plane)"""
    w=WCS(naxis=2); w.wcs.ctype=['RA---TAN','DEC--TAN']; w.wcs.crval=[ra,dec]; w.wcs.crpix=[(n+1)/2]*2; s=width/n/3600; w.wcs.cdelt=[-s,s]
    y,x=np.mgrid[0:n,0:n]; r,d=w.all_pix2world(x,n-1-y,0); return r,d
def noise(a,x,y,r=150):
    c=a[max(0,int(y)-r):int(y)+r,max(0,int(x)-r):int(x)+r]; c=c[np.isfinite(c)&(c!=0)]
    for _ in range(8): m=np.median(c); s=1.4826*np.median(abs(c-m)); c=c[abs(c-m)<3*s]
    return m,c.std()/0.9866
def cut(a,w,ra,dec,shift=(0,0)):
    """shift: arcsec E,N to add to the header sky map (only for images whose header is off)"""
    r,d=grid(ra,dec); r=r-shift[0]/3600/np.cos(np.radians(dec)); d=d-shift[1]/3600
    x,y=w.all_world2pix(r,d,0,quiet=True); m,s=noise(a,x.mean(),y.mean())
    b=np.where(np.isfinite(a),a,m)
    v=map_coordinates(b,[y,x],order=3,mode='constant',cval=m)
    out=(x<-.5)|(y<-.5)|(x>a.shape[1]-.5)|(y>a.shape[0]-.5)
    q=(v-m)/s; g=np.clip(255*(HI-q)/(HI-LO),0,255); g[out]=128     # dark sources on light sky
    return g.round().astype('uint8'),dict(sky=float(m),noise=float(s),off_chip=float(out.mean()))
def save(g,f):
    Image.fromarray(g).convert('L').save(f,'WEBP',quality=82,method=6); return os.path.getsize(f)
def measure(a,w,ra,dec,shift=(0,0),fw=1.2,rad=1.5):
    """Gaussian-window centroid near the place: offset E,N (arcsec) and aperture S/N there; also S/N at the place itself"""
    x0,y0=w.all_world2pix(ra-shift[0]/3600/np.cos(np.radians(dec)),dec-shift[1]/3600,0); x0,y0=float(x0),float(y0); m,s=noise(a,x0,y0)
    ps=np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))*3600; sg=fw/2.355/ps; Y,X=np.indices(a.shape); 
    sl=(slice(max(0,int(y0-30)),int(y0+31)),slice(max(0,int(x0-30)),int(x0+31))); A=np.nan_to_num(a[sl]-m); X=X[sl];Y=Y[sl]
    def sn(x,y): p=np.exp(-((X-x)**2+(Y-y)**2)/2/sg**2); return (A*p).sum()/np.sqrt((p*p).sum())/s
    R=np.arange(-rad/ps,rad/ps+.01,.25); b=max((sn(x0+i,y0+j),i,j) for i in R for j in R if np.hypot(i,j)<=rad/ps); x,y=x0+b[1],y0+b[2]
    for _ in range(30):
        p=A*np.exp(-((X-x)**2+(Y-y)**2)/2/sg**2); t=p.sum()
        if t<=0: break
        x+=np.clip(2*((X-x)*p).sum()/t,-.5,.5); y+=np.clip(2*((Y-y)*p).sum()/t,-.5,.5)
    r,d=w.all_pix2world(x,y,0); r=r+shift[0]/3600/np.cos(np.radians(dec)); d=d+shift[1]/3600
    return dict(dE=round(float((r-ra)*3600*np.cos(np.radians(dec))),2),dN=round(float((d-dec)*3600),2),sn_peak=round(float(b[0]),1),sn_place=round(float(sn(x0,y0)),1),scale=round(float(ps),3))
