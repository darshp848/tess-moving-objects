"""Code 1 for A11. Star shape of the chip from its bright stars; least-squares fit of x, y, flux, sky; tie to Gaia DR3 (proper motion and
parallax carried to the date) by a robust quadratic correction of the header solution with a color term in BP-RP."""
import sys,json,csv,numpy as np,sep,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from astropy.time import Time
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter; from scipy.optimize import least_squares
sys.path[:0]=['/home/user/tess-moving-objects/mpc/code/a11']; import orb
S=orb.S; I=S+'shared/img/'; H=12; yy,xx=np.mgrid[-H:H+1,-H:H+1].astype(float); rr=np.hypot(xx,yy); rob=lambda v:1.4826*np.median(abs(v-np.median(v)))
class Frame:
    def __init__(s,i):
        h=fits.open(I+f'decam-{i}_image.fits'); s.h0,s.h1=h[0].header,h[-1].header; a=np.ascontiguousarray(h[-1].data.astype('f8')); s.dq=np.array(fits.open(I+f'decam-{i}_dq.fits')[-1].data); s.iv=np.array(fits.open(I+f'decam-{i}_iv.fits')[-1].data,float); s.iv[s.dq!=0]=0; s.bad=(s.iv<=0)|~np.isfinite(a); a[~np.isfinite(a)]=0
        s.a=a-sep.Background(a,mask=s.bad,bw=128,bh=128).back(); s.w=WCS(s.h1); s.f=s.h1['FWHM']; s.sat=s.h1.get('SATURATE',45000); s.n0=1/np.sqrt(np.median(s.iv[~s.bad])); s.gain=s.h1.get('GAINA',4.); s.mid=s.h0['MJD-OBS']+s.h0['EXPTIME']/172800
        s.n=rob(s.a[~s.bad][::7]); s.cov=s.n/s.n0; s.iv/=s.cov**2   # weights scaled to the real pixel scatter
    def cut(s,x,y):
        X,Y=int(np.floor(x+.5)),int(np.floor(y+.5)); ny,nx=s.a.shape; o=np.zeros((2*H+1,2*H+1)); v=o.copy(); y0,x0,y1,x1=max(0,Y-H),max(0,X-H),min(ny,Y+H+1),min(nx,X+H+1)
        if y1>y0 and x1>x0: t=np.s_[y0-Y+H:y1-Y+H,x0-X+H:x1-X+H]; o[t]=s.a[y0:y1,x0:x1]; v[t]=s.iv[y0:y1,x0:x1]
        return o,v,X,Y
def at(c,dx,dy): return map_coordinates(c,[yy-dy+H,xx-dx+H],order=3,mode='constant',prefilter=False)
def psffit(F,P,x,y,f0=None,rad=None,wid=False):
    """returns x,y,flux,eflux,ex,ey,chi2red,sky,(width factor)"""
    d,v,X,Y=F.cut(x,y); g=(rr<(rad or 1.7*F.f))&(v>0)
    if g.sum()<30: return None
    f0=f0 or max((d*(rr<F.f)).sum(),F.n*5); e=np.sqrt(1/np.where(v>0,v,1)+np.clip(at(P,x-X,y-Y),0,None)*f0/F.gain)
    def r(p):
        m=at(P,p[0],p[1]) if len(p)<5 else map_coordinates(P,[(yy-p[1])/p[4]+H,(xx-p[0])/p[4]+H],order=3,mode='constant',prefilter=False)/p[4]**2
        return ((m*p[2]*f0+p[3]*F.n-d)/e)[g]
    p0=[x-X,y-Y,1.,0.]+([1.] if wid else []); q=least_squares(r,p0,x_scale=[.1,.1,.1,1]+([.1] if wid else [])); C=np.linalg.pinv(q.jac.T@q.jac); u=np.sqrt(np.diag(C))
    return (X+q.x[0],Y+q.x[1],q.x[2]*f0,u[2]*f0,u[0],u[1],2*q.cost/(g.sum()-len(p0)),q.x[3])+((q.x[4],u[4]) if wid else ())
def forced(F,P,x,y):
    """flux at a fixed place: linear fit of star shape and sky"""
    d,v,X,Y=F.cut(x,y); g=(rr<1.7*F.f)&(v>0)
    if g.sum()<30: return np.nan,np.nan
    A=np.c_[at(P,x-X,y-Y)[g],np.ones(g.sum())]; W=v[g]; C=np.linalg.inv(A.T@(A*W[:,None])); c=C@(A.T@(W*d[g])); return c[0],np.sqrt(C[0,0])
def build(F,nmax=60):
    o=sep.extract(F.a,4.,err=F.n,mask=F.bad,minarea=6); sn=o['flux']/(np.sqrt(np.pi)*F.f*F.n); r,_=sep.flux_radius(F.a,o['x'],o['y'],np.full(len(o),3*F.f),.5,normflux=o['flux']); lo=(sn>60)&(o['peak']<.6*F.sat)&(o['flag']==0)
    h=np.histogram(r[lo],bins=np.arange(.3*F.f,1.2*F.f,.12)); k=np.argmax(np.convolve(h[0],[1,1,1],'same')); r0=np.median(r[lo&(abs(r-h[1][k]-.06)<.3)]); U=[]
    for i in np.where(lo&(abs(r-r0)<.12*r0))[0]:
        q=np.hypot(o['x']-o['x'][i],o['y']-o['y'][i]); q[i]=99; m=(q<H+3)&(o['flux']>.01*o['flux'][i]); d,v,_,_=F.cut(o['x'][i],o['y'][i])
        if m.any() or (v<=0).any(): continue
        U.append(i)
    U=sorted(U,key=lambda i:-sn[i])[:nmax]; pos=[(o['x'][i],o['y'][i],o['flux'][i]) for i in U]; g0=np.exp(-rr**2/(2*(F.f/2.355)**2)); P=spline_filter(g0/g0.sum())
    for _ in range(8):
        T=[];N=[]
        for x,y,f in pos:
            q=psffit(F,P,x,y,f); 
            if q is None: continue
            x,y,f=q[:3]; N.append((x,y,f)); d,v,X,Y=F.cut(x,y); T.append(map_coordinates((d-q[7]*F.n)/f,[yy+y-Y+H,xx+x-X+H],order=3,mode='nearest'))
        T=np.array(T); m=np.median(T,0); s=1.48*np.median(abs(T-m),0)+1e-7; W=abs(T-m)<3*s; m=(T*W).sum(0)/np.maximum(W.sum(0),1); m-=np.median(m[rr>H-1]); m*=np.clip((H-rr)/2,0,1); m/=m.sum()
        cx,cy=(m*g0*xx).sum()/(m*g0).sum(),(m*g0*yy).sum()/(m*g0).sum(); m=map_coordinates(m,[yy+2*cy+H,xx+2*cx+H],order=3); m/=m.sum(); P=spline_filter(m); pos=N
    return P,o,sn,r,r0,len(pos)
def gaia(f,mjd):
    R=list(csv.DictReader(open(f))); fl=lambda v:float(v) if v not in('','null') else np.nan; g={k:np.array([fl(q[k]) for q in R]) for k in('ra','dec','ra_error','dec_error','pmra','pmdec','pmra_error','pmdec_error','parallax','ruwe','phot_g_mean_mag','bp_rp')}
    jd=Time(mjd,format='mjd',scale='utc').tdb.jd; E=orb.earth(jd); dt=(jd-2457389.)/365.25; a,d=np.radians(g['ra']),np.radians(g['dec']); px=np.nan_to_num(g['parallax'])
    g['r']=g['ra']+(g['pmra']*dt+px*(E[0]*np.sin(a)-E[1]*np.cos(a)))/3.6e6/np.cos(d); g['d']=g['dec']+(g['pmdec']*dt+px*(E[0]*np.cos(a)*np.sin(d)+E[1]*np.sin(a)*np.sin(d)-E[2]*np.cos(d)))/3.6e6
    g['e']=np.hypot(np.hypot(g['ra_error'],g['dec_error']),abs(dt)*np.hypot(g['pmra_error'],g['pmdec_error']))/1414.; return g
def stars(F,P,det,gf):
    o,sn,r,r0=det; G=gaia(gf,F.mid); ok=np.isfinite(G['pmra'])&np.isfinite(G['bp_rp'])&(G['ruwe']<1.4)&(G['phot_g_mean_mag']>15.5); gx,gy=F.w.all_world2pix(G['r'],G['d'],0,quiet=True); u=(sn>25)&(o['peak']<.7*F.sat)&(abs(r-r0)<.25*r0)&(o['flag']==0); O=[]
    for a in np.where(u)[0]:
        q=np.hypot(gx-o['x'][a],gy-o['y'][a]); j=np.nanargmin(q)
        if q[j]>5 or not ok[j]: continue
        m=psffit(F,P,o['x'][a],o['y'][a],o['flux'][a])
        if m is None or m[6]>8: continue
        X,Y=int(m[0]),int(m[1])
        if F.bad[max(0,Y-3):Y+4,max(0,X-3):X+4].any(): continue
        ra,de=F.w.all_pix2world(m[0],m[1],0); O.append(((G['r'][j]-ra)*np.cos(np.radians(de))*3600,(G['d'][j]-de)*3600,m[0],m[1],m[2]/m[3],G['bp_rp'][j],np.hypot(np.hypot(m[4],m[5])*.263/1.41,np.hypot(.010,G['e'][j])),ra,de,G['phot_g_mean_mag'][j]))
    return np.array(O)
def tie(R,x,y,c0,deg=2,cut=1e9,color=True):
    X,Y=(R[:,2]-x)/1000,(R[:,3]-y)/1000; u=np.hypot(X,Y)*1000<cut; X,Y,Q=X[u],Y[u],R[u]; A=[np.ones(len(Q)),X,Y]+([X*X,X*Y,Y*Y] if deg>1 else [])+([Q[:,5]-c0] if color else []); A=np.array(A).T; e=Q[:,6]; g=np.ones(len(Q),bool)
    for _ in range(12):
        W=1/e[g]**2; C=np.linalg.inv(A[g].T@(A[g]*W[:,None])); c=C@(A[g].T@(W[:,None]*Q[g,:2])); z=Q[:,:2]-A@c; s=[max(rob(z[g,n]/e[g]),.5) for n in(0,1)]; h=(abs(z[:,0]/e/s[0])<3.5)&(abs(z[:,1]/e/s[1])<3.5)
        if (h==g).all(): break
        g=h
    rms=np.sqrt(np.average(z[g]**2,axis=0)); sc=[np.sqrt(max(1,((z[g,n]/e[g])**2).sum()/(g.sum()-A.shape[1]))) for n in(0,1)]
    return dict(d=c[0].tolist(),tie=[float(np.sqrt(C[0,0])*s) for s in sc],rms=rms.tolist(),mad=[float(rob(z[g,n])) for n in(0,1)],n=int(g.sum()),col=c[-1].tolist() if color else [0,0],ecol=[float(np.sqrt(C[-1,-1])*s) for s in sc])
def sky(F,x,y,d):
    ra,de=map(float,F.w.all_pix2world(x,y,0)); de2=de+d[1]/3600; return ra+d[0]/3600/np.cos(np.radians(de)),de2
def empties(F,P,x0,y0,n,rng,box=900,dmin=20):
    """blank places near x0,y0 with good pixels"""
    sm=gaussian_filter(np.where(F.bad,0,F.a),F.f/2.355)*np.sqrt(4*np.pi)*F.f/2.355/F.n; O=[]
    for _ in range(60*n):
        x,y=x0+rng.uniform(-box,box),y0+rng.uniform(-box,box)
        if not(25<x<F.a.shape[1]-26 and 25<y<F.a.shape[0]-26) or np.hypot(x-x0,y-y0)<dmin: continue
        X,Y=int(x+.5),int(y+.5)
        if F.bad[Y-3:Y+4,X-3:X+4].any() or F.bad[Y-9:Y+10,X-9:X+10].sum()>10 or sm[Y-6:Y+7,X-6:X+7].max()>4.5: continue
        O.append((x,y))
        if len(O)==n: break
    return O
