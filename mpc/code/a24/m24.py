"""Code 1 for A24. Star shape: empirical, from bright stars of the chip (cubic spline). Fit of x, y, flux, sky with the inverse variance.
Plate solution: header TPV map plus a polynomial (degree 2, or 1 with few stars) and a color term, on Gaia DR3 stars of the whole chip, moved with
proper motion and parallax to the date. Errors: artificial copies in empty places of the same image. Adapted from peak3_final/measB.py and measA.py."""
import sys,json,os,io,gzip,numpy as np,sep,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/tess-moving-objects/mpc/code'); import fetch as f
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time; from jplephem.spk import SPK
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter; from scipy.optimize import least_squares; from scipy.signal import fftconvolve
W=os.path.normpath(f.D+'../../a24')+'/'; K=SPK.open(f.D+'../de440s.bsp'); H=12; C0=1.0; PX=.263
yy,xx=np.mgrid[-H:H+1,-H:H+1].astype(float); rr=np.hypot(xx,yy); rob=lambda v:1.4826*np.median(abs(v-np.median(v)))
class Frame:
    def __init__(s,i=None,npz=None):
        if npz: z=np.load(npz); im,dq=z['im'].astype('f8'),z['dq']; s.h1=fits.Header.fromstring(str(z['h'])); s.h0=fits.Header.fromstring(str(z['h0'])); iv=None
        else:
            p=[f.D+f'{i}_{k}.fits' for k in('image','dq','iv')]; h=fits.open(p[0]); s.h0,s.h1=h[0].header,h[-1].header; im=h[-1].data.astype('f8'); dq=fits.getdata(p[1]); iv=fits.getdata(p[2]).astype('f8')
        s.bad=(dq!=0)|~np.isfinite(im); im=np.ascontiguousarray(np.where(np.isfinite(im),im,0)); b=sep.Background(im,mask=s.bad,bw=64,bh=64); s.a=im-b.back(); s.rms=b.globalrms
        if iv is None or not (iv>0).any(): iv=np.ones_like(im)/b.rms()**2
        s.iv=np.where(s.bad|(iv<=0),0.,iv); s.bad|=s.iv<=0; s.w=WCS(s.h1); s.f=float(s.h1.get('FWHM',4.)); s.sat=min(s.h1.get('SATURATE',35000),35000.); s.ivm=np.median(s.iv[s.iv>0]); s.gain=np.mean([s.h1.get('GAINA',4),s.h1.get('GAINB',4)])
        s.exp=s.h0['EXPTIME']; s.t0=Time(s.h0['DATE-OBS'],scale='utc').mjd; s.mid=s.t0+s.exp/2/86400; s.n=s.a.shape
    def cut(s,x,y):
        X,Y=int(np.floor(x+.5)),int(np.floor(y+.5))
        if X-H<0 or Y-H<0 or X+H+1>s.n[1] or Y+H+1>s.n[0]: return None
        q=np.s_[Y-H:Y+H+1,X-H:X+H+1]; return s.a[q],s.iv[q],X,Y
class PSF:
    def __init__(s,m): s.m=m; s.c=spline_filter(m,order=3)
    def at(s,dx,dy,k=1.): return map_coordinates(s.c,[(yy-dy)/k+H,(xx-dx)/k+H],order=3,mode='constant',prefilter=False)/k**2
def pfit(F,P,x,y,k=1.,a=None,rad=None,lim=3.,at=None):
    c=F.cut(*(at or (x,y)))   # at: middle of the stamp, if it is not the start value
    if c is None: return None
    d,v,X,Y=c; d=a if a is not None else d; g=(rr<(rad or 1.6*F.f))&(v>0)
    if g.sum()<30: return None
    f0=max((d*(rr<F.f)).sum(),20/np.sqrt(F.ivm)); m0=np.clip(P.at(x-X,y-Y),0,None)*f0; e=np.sqrt(1/np.where(v>0,v,1)+m0/F.gain+(.01*m0)**2); n=1/np.sqrt(F.ivm)
    r=lambda p:((P.at(p[0],p[1],k)*p[2]*f0+p[3]*n-d)/e)[g]
    q=least_squares(r,[x-X,y-Y,1.,0.],bounds=([x-X-lim,y-Y-lim,-20,-50],[x-X+lim,y-Y+lim,50,50]),x_scale=[.1,.1,.1,1]); C=np.linalg.pinv(q.jac.T@q.jac)
    return X+q.x[0],Y+q.x[1],q.x[2]*f0,np.sqrt(C[2,2])*f0,np.sqrt(C[0,0]),np.sqrt(C[1,1]),2*q.cost/(g.sum()-4),q.x[3]*n
def build(F,nmax=50):
    o=sep.extract(F.a,4.,err=1/np.sqrt(F.ivm),mask=F.bad,minarea=6); sn=o['flux']/(np.sqrt(np.pi)*F.f/np.sqrt(F.ivm)); r,_=sep.flux_radius(F.a,o['x'],o['y'],np.full(len(o),3*F.f),.5,normflux=o['flux']); lo=(sn>40)&(o['peak']<.6*F.sat)&(o['flag']==0)
    h=np.histogram(r[lo],bins=np.arange(.3*F.f,1.3*F.f,.12)); k=np.argmax(np.convolve(h[0],[1,1,1],'same')); r0=np.median(r[lo&(abs(r-h[1][k]-.06)<.3)]); st=lo&(abs(r-r0)<.12*r0); I=[]
    for i in np.where(st)[0]:
        q=np.hypot(o['x']-o['x'][i],o['y']-o['y'][i]); q[i]=99; c=F.cut(o['x'][i],o['y'][i])
        if c is None or q.min()<H+1 or (c[1]<=0).any(): continue
        I.append(i)
    I=sorted(I,key=lambda i:-sn[i])[:nmax]; pos=[(o['x'][i],o['y'][i]) for i in I]; s0=F.f/2.355; G=np.exp(-rr**2/2/s0**2); P=PSF(G/G.sum())
    for it in range(6):
        S=[];new=[]
        for x,y in pos:
            q=pfit(F,P,x,y)
            if q is None: continue
            x,y=q[:2]; c=F.cut(x,y)
            if c is None: continue
            new.append((x,y)); d,v,X,Y=c; S.append(map_coordinates((d-q[7])/q[2],[yy+y-Y+H,xx+x-X+H],order=3,mode='nearest'))
        S=np.array(S); m=np.median(S,0); s=rob_ax(S,m)+1e-7; w=abs(S-m)<3*s; m=(S*w).sum(0)/np.maximum(w.sum(0),1); m-=np.median(m[rr>H-1]); m*=np.clip((H-rr)/2,0,1); m/=m.sum()
        cx,cy=(m*G*xx).sum()/(m*G).sum(),(m*G*yy).sum()/(m*G).sum(); m=map_coordinates(m,[yy+2*cy+H,xx+2*cx+H],order=3); P=PSF(m/m.sum()); pos=new
    return P,o,sn,r,r0,len(pos)
def rob_ax(S,m): return 1.4826*np.median(abs(S-m),0)
def gaia(ra,dec,mjd):
    p=f.gaia(ra,dec); g=np.genfromtxt(p,delimiter=',',names=True,dtype=None,encoding=None); jd=Time(mjd,format='mjd',scale='utc').tdb.jd; E=(K[0,3].compute(jd)+K[3,399].compute(jd))/149597870.7; dt=(jd-2457389.)/365.25; a,d=np.radians(g['ra']),np.radians(g['dec']); px=np.nan_to_num(g['parallax'].astype(float))
    dE=g['pmra']*dt+px*(E[0]*np.sin(a)-E[1]*np.cos(a)); dN=g['pmdec']*dt+px*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d)); er=np.hypot(np.hypot(g['ra_error'],g['dec_error']),abs(dt)*np.hypot(g['pmra_error'],g['pmdec_error']))/1.414
    return dict(ra=g['ra']+dE/3.6e6/np.cos(d),dec=g['dec']+dN/3.6e6,e=er/1000,G=g['phot_g_mean_mag'].astype(float),col=g['bp_rp'].astype(float),ruwe=g['ruwe'].astype(float))
def stars(F,P,g,lo=15.5,hi=20.6,col=True):
    x,y=F.w.all_world2pix(g['ra'],g['dec'],0,quiet=True); c=np.isfinite(g['e'])&np.isfinite(x)&(x>H+2)&(y>H+2)&(x<F.n[1]-H-3)&(y<F.n[0]-H-3); allx,ally,aG=x[c],y[c],g['G'][c]; k=c&(g['ruwe']<1.4)&(g['G']>lo)&(g['G']<hi)&np.isfinite(g['col']); R=[]
    for j in np.where(k)[0]:
        q=np.hypot(allx-x[j],ally-y[j])
        if ((q<2.5*F.f)&(q>.01)&(aG<g['G'][j]+3)).any(): continue
        X,Y=int(round(x[j])),int(round(y[j])); b=np.s_[Y-3:Y+4,X-3:X+4]
        if F.bad[b].any() or F.a[b].max()>.6*F.sat: continue
        m=pfit(F,P,x[j],y[j])
        if m is None or m[2]/m[3]<15 or m[6]>8: continue
        a,d=F.w.all_pix2world(m[0],m[1],0); R.append(((g['ra'][j]-a)*np.cos(np.radians(d))*3600,(g['dec'][j]-d)*3600,m[0],m[1],np.sqrt(np.hypot(m[4],m[5])**2/2*PX**2+g['e'][j]**2+.008**2),g['col'][j],g['G'][j],m[2]))
    return np.array(R)
def poly(x,y,n): return np.stack([x**i*y**(k-i) for k in range(n+1) for i in range(k+1)],-1)
def tie(R,x,y,deg=None,rad=1e9,color=True):
    X,Y=(R[:,2]-x)/1000,(R[:,3]-y)/1000; u=np.hypot(X,Y)*1000<rad; Q=R[u]; X,Y=X[u],Y[u]; n=len(Q); deg=deg if deg is not None else 2 if n>=30 else 1; A=poly(X,Y,deg); A=np.c_[A,Q[:,5]-C0] if color else A; e=Q[:,4]; g=np.ones(n,bool)
    for _ in range(12):
        c=np.linalg.lstsq(A[g]/e[g,None],Q[g,:2]/e[g,None],rcond=None)[0]; z=Q[:,:2]-A@c; s=np.array([rob(z[g,k]/e[g]) for k in(0,1)]); n2=(abs(z/e[:,None])<3.5*np.maximum(s,.8)).all(1)
        if (n2==g).all(): break
        g=n2
    dof=g.sum()-A.shape[1]; c2=((z[g]/e[g,None])**2).sum(0)/dof; Ci=np.linalg.inv((A[g]/e[g,None]).T@(A[g]/e[g,None])); return dict(E=c[0,0],N=c[0,1],tie=np.sqrt(Ci[0,0]*np.maximum(1,c2)).tolist(),rms=np.sqrt((z[g]**2).sum(0)/dof).tolist(),med=[rob(z[g,k]) for k in(0,1)],n=int(g.sum()),deg=deg,color=c[-1].tolist() if color else None,color_err=np.sqrt(Ci[-1,-1]*np.maximum(1,c2)).tolist() if color else None,g=g)
SYN=dict(r=lambda x:-.09837+.08592*x+.1907*x*x-.1701*x**3+.02263*x**4,i=lambda x:-.293+.6404*x-.09609*x*x-.002104*x**3,g=lambda x:.2199-.6365*x-.1548*x*x+.0064*x**3,z=lambda x:-.293+.6404*x-.09609*x*x-.002104*x**3+.12*x)
def zero(R,b):
    "rough zero point from Gaia colors, only for depths, never reported as a magnitude"
    k=(R[:,5]>.6)&(R[:,5]<1.5); return float(np.median((R[:,6]-SYN[b](R[:,5])+2.5*np.log10(R[:,7]))[k]))
def sky(F,T,x,y):
    a,d=F.w.all_pix2world(x,y,0); return float(a)+T['E']/3600/np.cos(np.radians(float(d))),float(d)+T['N']/3600
def inject(F,P,x,y,flux,n=150,rad=500,seed=1,s=0.8):
    rng=np.random.default_rng(seed); o=sep.extract(F.a,1.6,err=1/np.sqrt(F.ivm),mask=F.bad,minarea=4); seg=np.c_[o['x'],o['y']]; out=[];e=[]; tr=0
    while len(out)<n and tr<6000:
        tr+=1; X,Y=x+rng.uniform(-rad,rad),y+rng.uniform(-rad,rad); c=F.cut(X,Y)
        if c is None or np.hypot(X-x,Y-y)<3*F.f or np.hypot(seg[:,0]-X,seg[:,1]-Y).min()<2*F.f: continue
        d,v,Xi,Yi=c
        if (v[rr<1.7*F.f]<=0).any(): continue
        q=pfit(F,P,X+rng.normal(0,s),Y+rng.normal(0,s),a=d+flux*P.at(X-Xi,Y-Yi),at=(X,Y))
        if q is None: continue
        out.append((q[0]-X,q[1]-Y,q[2]))
        m=P.at(X-Xi,Y-Yi); g=(rr<1.6*F.f); A=np.c_[m[g],np.ones(g.sum())]; e.append(np.linalg.lstsq(A,d[g],rcond=None)[0][0])
    return np.array(out),np.array(e)
def xy2en(F,sx,sy,cxy=0):
    c=F.w.wcs.cd if F.w.wcs.has_cd() else F.w.pixel_scale_matrix; J=np.asarray(c)*3600; S=J@np.array([[sx**2,cxy],[cxy,sy**2]])@J.T; return np.sqrt(np.diag(S))
def matched(F,P,x,y,rad_as=.5):
    "largest S/N of the star-shape filter within rad_as of (x,y); noise from the scatter of the same filter in empty places near"
    X,Y=int(round(x)),int(round(y)); h=250; q=np.s_[max(0,Y-h):Y+h+1,max(0,X-h):X+h+1]; oy,ox=max(0,Y-h),max(0,X-h); a=np.where(F.bad[q],0,F.a[q]); g=(~F.bad[q]).astype(float); m=P.m*(rr<1.6*F.f); m=m[::-1,::-1]
    n1=fftconvolve(g,np.ones_like(m)*(rr<1.6*F.f),'same'); s1=fftconvolve(a,(rr<1.6*F.f)*1.,'same'); sm=fftconvolve(g,m,'same'); s2=fftconvolve(g,m*m,'same'); fm=fftconvolve(a,m,'same'); D=n1*s2-sm**2; fl=np.where(D>.2*np.median(D),(n1*fm-sm*s1)/np.where(D>0,D,1),np.nan)
    v=fl[np.isfinite(fl)]; md=np.median(v); u=abs(v-md)<4*rob(v); sg=rob(v[u]); YY,XX=np.mgrid[oy:oy+a.shape[0],ox:ox+a.shape[1]]; near=np.hypot(XX-x,YY-y)<=rad_as/PX; ok=near&np.isfinite(fl)
    if not ok.any(): return None
    k=np.nanargmax(np.where(ok,fl,-np.inf)); return dict(sn=float((fl.flat[k]-md)/sg),noise=float(sg),flux=float(fl.flat[k]-md),bad=int(F.bad[q][near].sum()))
