"""Own ZTF stack along my own path (rule R1 in rules.txt). Reviewer's code."""
import sys,os,io,json,time,csv,numpy as np,requests,threading
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates,binary_dilation,shift as ndshift
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2'); import eph
import warnings; warnings.filterwarnings('ignore')
D='/home/user/work-r/s2/ztf/'; os.makedirs(D,exist_ok=True)
SITE=(-116.8650,33.3563,1712.); HALF=200; CUT=2*HALF+60
tls=threading.local()
def get(url,params=None,tries=5,timeout=60):
    if not hasattr(tls,'s'): tls.s=requests.Session(); tls.s.headers['User-Agent']='python-requests'
    for i in range(tries):
        try:
            r=tls.s.get(url,params=params,timeout=(10,timeout))
            if r.status_code==200: return r
            if r.status_code in(400,404): return None
        except requests.RequestException: pass
        time.sleep(2*(i+1))
    return None
class Orbit:
    def __init__(self,p,T0,jd0,jd1,S=None,tess=None):
        self.S=S or eph.Sys(jd0-5,jd1+5); self.tess=tess or eph.vectors('-95',T0-1,T0+1,'10m')
        ra,dec,d,ve,vq,vr=p; a,b=np.radians([ra,dec]); n=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); e=np.array([-np.sin(a),np.cos(a),0]); q=np.cross(n,e)
        s=np.r_[self.tess(T0)[:3]+d*n,ve*e+vq*q+vr*n]; self.sol=self.S.prop(s,T0-d/eph.C,(jd0-1,jd1+1))
    def ground(self,jd_utc,site=SITE):
        jd_utc=np.atleast_1d(jd_utc); t=eph.utc2tdb(jd_utc); ob=self.S.earth(t)[:,:3]
        if site: ob=ob+eph.site_offset(jd_utc,*site)
        return eph.observe(self.sol,t,ob)
def image_list(orb,jd0,jd1):
    f=D+f'list_{jd0:.1f}_{jd1:.1f}.json'
    if os.path.exists(f): return json.load(open(f))
    rows={}
    for day in np.arange(jd0,jd1,1.0):
        ra,dec,_=orb.ground(np.array([day+.5]))
        r=get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',dict(POS=f'{ra[0]:.5f},{dec[0]:.5f}',SIZE='0.25',ct='csv',WHERE=f'obsjd BETWEEN {day:.4f} AND {day+1:.4f}'),timeout=120)
        if r is None: print('list failed',day,flush=True); continue
        for x in csv.DictReader(io.StringIO(r.text)): rows[x['pid']]=x
    rows=sorted(rows.values(),key=lambda x:float(x['obsjd'])); json.dump(rows,open(f,'w')); return rows
def fetch(x,ra,dec):
    ffd=x['filefracday']; base='https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/ztf_%s_%06d_%s_c%02d_o_q%s'%(ffd[:4],ffd[4:8],ffd[8:],ffd,int(x['field']),x['filtercode'],int(x['ccdid']),x['qid'])
    f=D+f"{x['pid']}.npz"
    if os.path.exists(f):
        z=np.load(f,allow_pickle=True); return z['d'],z['psf'],fits.Header.fromstring(str(z['h']))
    r=get(base+'_scimrefdiffimg.fits.fz',dict(center=f'{ra:.6f},{dec:.6f}',size=f'{CUT}arcsec',gzip='false'))
    if r is None: return None
    hd=fits.open(io.BytesIO(r.content)); h=next(q for q in hd if q.data is not None and q.data.ndim==2)
    p=get(base+'_diffimgpsf.fits')
    if p is None: return None
    psf=fits.open(io.BytesIO(p.content))[0].data.astype(float)
    np.savez_compressed(f,d=h.data.astype('f4'),psf=psf,h=h.header.tostring()); return h.data.astype('f4'),psf,h.header
CLIP=5.
CF={'zg':0.5,'zr':0.,'zi':-0.2}
def filt(d,psf,h,x,ra,dec,inj=None):
    """psi, phi on a 1 arcsec grid of offsets (east, north) from (ra, dec). Flux unit: r-band ZP 25."""
    d=d.astype(float).copy(); psf=psf/psf.sum(); w=WCS(h); zp=float(h['MAGZP']); s=10**(0.4*(zp-25-CF[x['filtercode']]))
    if inj is not None:
        mag,dE,dN=inj; px,py=w.all_world2pix([[ra+dE/3600/np.cos(np.radians(dec)),dec+dN/3600]],0)[0]; ix,iy=int(round(px)),int(round(py)); H=psf.shape[0]//2
        if H<ix<d.shape[1]-H-1 and H<iy<d.shape[0]-H-1: d[iy-H:iy+H+1,ix-H:ix+H+1]+=10**(-0.4*(mag-25))*s*ndshift(psf,(py-iy,px-ix),order=1)
    bad=~np.isfinite(d); med=np.nanmedian(d); sd=1.4826*np.nanmedian(abs(d-med))
    if not np.isfinite(sd) or sd<=0 or bad.mean()>.5: return None
    bad|=abs(d-med)>30*sd; d=np.where(bad,0,d-med)/s; var=(sd/s)**2; wt=(~bad)/var
    k=psf[::-1,::-1]; psi=fftconvolve(d*wt,k,'same'); phi=np.clip(fftconvolve(wt,k*k,'same'),0,None)
    s1=psi/np.sqrt(np.maximum(phi,1e-30)); hot=binary_dilation(abs(s1)>CLIP,iterations=3)|(phi<.5*np.median(phi))     # single-image outliers: star residue, cosmic rays, edges
    psi[hot]=0; phi[hot]=0
    g=np.arange(-HALF,HALF+1.); E,N=np.meshgrid(g,g)
    X,Y=w.all_world2pix(ra+E/3600/np.cos(np.radians(dec)),dec+N/3600,0)
    P=[map_coordinates(q,[Y,X],order=1,cval=0) for q in (psi,phi)]
    m5=25-2.5*np.log10(5/np.sqrt(np.median(phi[phi>0]))) if (phi>0).any() else 0
    return P[0].astype('f4'),P[1].astype('f4'),m5
def run(orb,rows,inj=None,tag='nom',verbose=True):
    jd=np.array([float(x['obsjd'])+15/86400 for x in rows]); ra,dec,dist=orb.ground(jd)
    def one(i):
        try:
            z=fetch(rows[i],ra[i],dec[i])
            if z is None: return 'no cutout'
            r=filt(*z,rows[i],ra[i],dec[i],inj)
            return r if r is not None else 'blank'
        except Exception as e: return f'{type(e).__name__}: {e}'[:80]
    with ThreadPoolExecutor(6) as ex: out=list(ex.map(one,range(len(rows))))
    ok=[i for i,o in enumerate(out) if not isinstance(o,str) and 18.5<o[2]<22.5]
    if verbose: print('depths of the rest:',sorted(round(float(o[2]),1) for o in out if not isinstance(o,str) and not 18.5<o[2]<22.5)[:60])
    if verbose:
        print(len(rows),'listed',len(ok),'used; failures:',{o for o in out if isinstance(o,str)},'too shallow or odd:',sum(1 for o in out if not isinstance(o,str))-len(ok),flush=True)
    return ok,[out[i] for i in ok],jd,ra,dec,dist
def snmap(P,sel=None,dx=None,dy=None):
    n=2*HALF+1; a=np.zeros((n,n)); b=np.zeros((n,n))
    for j,(psi,phi,_) in enumerate(P):
        if sel is not None and not sel[j]: continue
        if dx is not None: psi=np.roll(psi,(-int(round(dy[j])),-int(round(dx[j]))),(0,1)); phi=np.roll(phi,(-int(round(dy[j])),-int(round(dx[j]))),(0,1))
        a+=psi; b+=phi
    return a/np.sqrt(np.maximum(b,1e-30)),a/np.maximum(b,1e-30),b
def report(sn,flux,name):
    g=np.arange(-HALF,HALF+1); E,N=np.meshgrid(g,g); R=np.hypot(E,N)
    m=np.where(R<=25,sn,-99); k=np.unravel_index(m.argmax(),m.shape); ctrl=[]
    for cy in range(-150,151,50):
        for cx in range(-150,151,50):
            if cx==0 and cy==0: continue
            q=np.where(np.hypot(E-cx,N-cy)<=25,sn,-99); ctrl.append(q.max())
    f=flux[k]; mag=25-2.5*np.log10(f) if f>0 else 99
    print(f'{name}: max S/N within 25" = {sn[k]:.1f} at {E[k]:+d}" E {N[k]:+d}" N (dist {R[k]:.1f}", PA {np.degrees(np.arctan2(E[k],N[k]))%360:.0f}); r mag {mag:.2f}; S/N at prediction {sn[HALF,HALF]:.1f}; controls: max {max(ctrl):.1f}, median {np.median(ctrl):.1f}, n {len(ctrl)}',flush=True)
    return dict(name=name,sn=float(sn[k]),E=int(E[k]),N=int(N[k]),mag=float(mag),at_pred=float(sn[HALF,HALF]),ctrl_max=float(max(ctrl)),ctrl_med=float(np.median(ctrl)))
