# Independent PS1 warp check. Own code; no project tool is used.
import json, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage, signal, optimize
warnings.simplefilter('ignore')
INP='/tmp/claude-0/s/710951617327/scratchpad/chk/input.json'
WORK='/tmp/claude-0/s/710951617327/scratchpad/chk/work/'
PRED={'s17':{'g':22.87,'r':21.94,'i':21.55,'z':21.35},'p4':{'g':22.95,'r':22.35,'i':22.10,'z':21.95}}
PX=0.25
def nights():
    d=json.load(open(INP)); out={}
    for e in d: out.setdefault((e['object'],e['night']),[]).append(e)
    return out
def gauss2(X,a,x0,y0,s,b):
    x,y=X; return a*np.exp(-((x-x0)**2+(y-y0)**2)/(2*s*s))+b
def fitg(st,s0=2.0):
    n=st.shape[0]//2; yy,xx=np.mgrid[-n:n+1,-n:n+1]
    ok=np.isfinite(st)
    if ok.sum()<st.size*0.8: return None
    try:
        p,_=optimize.curve_fit(gauss2,(xx[ok],yy[ok]),st[ok],p0=[np.nanmax(st),0,0,s0,0],maxfev=400)
    except Exception: return None
    return p  # a,x0,y0,sigma,b
def kern(fw):
    s=fw/2.3548; n=int(np.ceil(3.5*s)); yy,xx=np.mgrid[-n:n+1,-n:n+1]
    P=np.exp(-(xx**2+yy**2)/(2*s*s)); return P/P.sum()
def background(img,good,B=50):
    ny,nx=img.shape; Ny,Nx=-(-ny//B)*B,-(-nx//B)*B
    a=np.full((Ny,Nx),np.nan); a[:ny,:nx]=np.where(good,img,np.nan)
    c=a.reshape(Ny//B,B,Nx//B,B).transpose(0,2,1,3).reshape(Ny//B,Nx//B,B*B)
    cnt=np.isfinite(c).sum(axis=2)
    med=np.nanmedian(np.where(cnt[:,:,None]>0,c,0.0),axis=2); med[cnt<200]=np.nan
    fill=np.nanmedian(med) if np.isfinite(med).any() else 0.0
    med=np.where(np.isfinite(med),med,fill)
    med=ndimage.median_filter(med,3)
    return ndimage.zoom(med,B,order=1,mode='nearest')[:ny,:nx]
def load(e):
    hd=fits.open(e['image'])[0]; h=hd.header; img=hd.data.astype('f8')
    m=fits.open(e['mask'])[0].data
    bad=~np.isfinite(img)|(((m&0x3F7F)!=0)&(m!=0x40))
    good=~bad; img=np.where(good,img,0.0)
    bg=background(img,good); img=np.where(good,img-bg,0.0)
    v=img[good]; sig=1.4826*np.median(np.abs(v-np.median(v))) if v.size else np.nan
    w=WCS(h)
    return dict(img=img,good=good,sig=sig,h=h,w=w,e=e,zp=h['FPA.ZP']+2.5*np.log10(h['EXPTIME']),
                lin=('BSOFTEN' not in h), mjd=h['MJD-OBS'],exptime=h['EXPTIME'])
def stars(D,nmax=60):
    img,good,sig=D['img'],D['good'],D['sig']
    sm=ndimage.gaussian_filter(img,2.0)
    mx=(sm==ndimage.maximum_filter(sm,25))&(sm>12*sig)
    near_bad=ndimage.uniform_filter((~good).astype('f4'),17)>0.0
    ys,xs=np.nonzero(mx&~near_bad)
    o=np.argsort(-sm[ys,xs]); out=[]
    for j in o[:nmax*2]:
        y,x=ys[j],xs[j]
        if y<12 or x<12 or y>img.shape[0]-13 or x>img.shape[1]-13: continue
        p=fitg(img[y-10:y+11,x-10:x+11])
        if p is None or p[3]<0.8 or p[3]>6 or abs(p[1])>3 or abs(p[2])>3: continue
        out.append((x+p[1],y+p[2],2.3548*abs(p[3]),p[0]))
        if len(out)>=nmax: break
    return np.array(out).reshape(-1,4)
def mf(D,fw):
    P=kern(fw)
    num=signal.fftconvolve(D['img']*D['good'],P,mode='same')
    den=signal.fftconvolve(D['good'].astype('f8'),P*P,mode='same')
    cov=den/(P*P).sum(); den=np.maximum(den,1e-9)
    s0=num/np.sqrt(den); ok=cov>0.95
    sc=1.4826*np.median(np.abs(s0[ok]-np.median(s0[ok]))) if ok.sum()>1000 else np.nan
    flux=num/den; err=sc/np.sqrt(den)
    return flux,err,cov,sc
def inject(D,xs,ys,flux,fw):
    s=fw/2.3548; n=int(np.ceil(4*s)); img=D['img']
    for x,y in zip(xs,ys):
        xi,yi=int(round(x)),int(round(y))
        if xi<n or yi<n or xi>=img.shape[1]-n or yi>=img.shape[0]-n: continue
        yy,xx=np.mgrid[yi-n:yi+n+1,xi-n:xi+n+1]
        g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*s*s)); g*=flux/g.sum()
        img[yi-n:yi+n+1,xi-n:xi+n+1]+=g*D['good'][yi-n:yi+n+1,xi-n:xi+n+1]
def ellipse(cov,pad=0.3,chi2=5.991):
    C=np.array(cov); ev,evec=np.linalg.eigh(C)   # axes in (E,N)
    semi=np.sqrt(ev*chi2)+pad
    return semi,evec
def in_ell(dE,dN,semi,evec):
    u=dE*evec[0,0]+dN*evec[1,0]; v=dE*evec[0,1]+dN*evec[1,1]
    return (u/semi[0])**2+(v/semi[1])**2<=1.0

def fitg0(st,s0=2.0):
    # circular Gaussian, background fixed at zero (the maps are background-subtracted)
    n=st.shape[0]//2; yy,xx=np.mgrid[-n:n+1,-n:n+1]
    f=lambda X,a,x0,y0,s: gauss2(X,a,x0,y0,s,0.0)
    try: p,_=optimize.curve_fit(f,(xx.ravel(),yy.ravel()),st.ravel(),p0=[st[n,n],0,0,s0],maxfev=400)
    except Exception: return None
    return p
